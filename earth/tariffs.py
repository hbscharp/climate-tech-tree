"""4D.11f: settle a common period of hourly household meters without redispatching the grid."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class MeterHour:
    imported: float  # kWh at the customer meter during this one-hour interval
    local: float = 0  # onsite supply serving load, not gross generation
    exported: float = 0
    unserved: float = 0
    online: bool = True

    def __post_init__(self):
        _nonnegative(self.imported, self.local, self.exported, self.unserved)
        if type(self.online) is not bool or (not self.online and (self.imported or self.exported)):
            raise ValueError('Offline meters cannot exchange electricity')
        if self.imported and self.exported:
            raise ValueError('Use one net direction per meter hour')

    @classmethod
    def from_grid(cls, hour, row):
        """One dedicated bus from reliability.assess, without shared loads or exports."""
        gap = fsum(row['critical_unserved_kwh'].values()) + row['ordinary_unserved_kwh']
        served = fsum(row['critical_served_kwh'].values()) + hour.ordinary_kw - row['ordinary_unserved_kwh']
        if served + 1e-9 < row['import_kwh'] or hour.grid_online != (row['mode'] == 'connected'):
            raise ValueError('Expected a matched grid hour and dispatch result')
        return cls(row['import_kwh'], max(0, served - row['import_kwh']),
                   unserved=gap, online=row['mode'] == 'connected')


@dataclass(frozen=True)
class Household:
    hours: tuple[MeterHour, ...]
    cash: float  # available for this bill after other commitments
    connected: bool = True

    def __post_init__(self):
        _nonnegative(self.cash)
        if not self.hours or type(self.connected) is not bool:
            raise ValueError('Expected a connection status and hourly observations')
        if not self.connected and any(h.online for h in self.hours):
            raise ValueError('Unconnected households cannot have live grid service')


@dataclass(frozen=True)
class Tariff:
    usage: tuple[float, ...]  # network credits per imported kWh, by hour
    fixed: float = 0  # once per connected account per period
    peak: float = 0  # credits per kW of individual maximum import

    def __post_init__(self):
        _nonnegative(self.fixed, self.peak, *self.usage)


def settle(catalogue, region, homes, tariff, *, energy_price, export_price,
           operations, maintenance, public_payment=0):
    """Pass energy costs and export proceeds through at the same rates as the market."""
    blockers = missing(catalogue, 'earth.utility-settlement', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    _nonnegative(energy_price, export_price, operations, maintenance, public_payment)
    if not homes or any(len(home.hours) != len(tariff.usage) for home in homes.values()):
        raise ValueError('Match all household readings to the same tariff hours')
    accounts = {}
    for key, home in homes.items():
        hours = home.hours
        imports = fsum(h.imported for h in hours)
        exports = fsum(h.exported for h in hours)
        peak_kw = max(h.imported for h in hours)
        fixed = tariff.fixed if home.connected else 0
        usage = fsum(h.imported * rate for h, rate in zip(hours, tariff.usage))
        demand = peak_kw * tariff.peak
        network = fixed + usage + demand
        energy = imports * energy_price - exports * export_price
        bill = network + energy
        paid = min(home.cash, max(0, bill))
        accounts[key] = dict(connected=home.connected, imported_kwh=imports, exported_kwh=exports,
                             local_kwh=fsum(h.local for h in hours), peak_kw=peak_kw,
                             unserved_kwh=fsum(h.unserved for h in hours),
                             outage_hours=sum(not h.online for h in hours) if home.connected else 0,
                             fixed=fixed, usage=usage, demand=demand, network=network, energy=energy,
                             bill=bill, paid=paid, payout=max(0, -bill), arrears=max(0, bill - paid))

    def total(field):
        return fsum(a[field] for a in accounts.values())

    # Market settlement and essential operations precede discretionary maintenance spending.
    cash = total('paid') - total('payout') + public_payment - total('energy')
    available = min(maintenance, max(0, cash - operations))
    coincident = max(fsum(h.hours[i].imported for h in homes.values()) for i in range(len(tariff.usage)))
    return dict(accounts=accounts, network_billed=total('network'), arrears=total('arrears'),
                collected=total('paid'), payouts=total('payout'), energy_settlement=total('energy'),
                public_payment=public_payment, network_cash=cash, maintenance_funded=available,
                maintenance_gap=maintenance - available, balance=cash - operations - maintenance,
                coincident_import_kw=coincident, imported_kwh=total('imported_kwh'),
                unserved_kwh=total('unserved_kwh'), outage_household_hours=total('outage_hours'),
                unconnected={k for k, h in homes.items() if not h.connected})
