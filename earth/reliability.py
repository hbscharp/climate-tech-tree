"""Stage 4D.3c: one community bus, one optional store and one import corridor."""
from dataclasses import dataclass
from math import fsum

from pilot import missing, transfer_hour
from storage import Hour, _nonnegative, dispatch_hours


def commission_island(catalogue, site, *, passed):
    """Return a new qualification record after a first test or reassessment."""
    if not isinstance(passed, bool):
        raise ValueError('Expected an explicit site test result')
    blockers = missing(catalogue, 'earth.microgrid', 'commission', site, 'site')
    if blockers:
        raise ValueError('Missing commissioning conditions: ' + '; '.join(blockers))
    result = set(site)
    if passed:
        result.add('earth.islanding')
    else:
        result.discard('earth.islanding')
    return result


@dataclass(frozen=True)
class GridHour:
    local_kw: float
    critical_kw: dict
    grid_online: bool
    ordinary_kw: float = 0
    surplus_kw: float = 0
    corridor_kw: float = 0
    loss_fraction: float = 0
    reference_online: bool = True
    reserve_kw: float = 0
    reserve_kwh: float = 0
    call_reserve: bool = False

    def __post_init__(self):
        _nonnegative(self.local_kw, self.ordinary_kw, self.surplus_kw, self.corridor_kw,
                     self.reserve_kw, self.reserve_kwh, *self.critical_kw.values())
        if not 0 <= self.loss_fraction < 1:
            raise ValueError('Invalid transfer loss fraction')
        if not all(isinstance(flag, bool) for flag in (self.grid_online, self.reference_online, self.call_reserve)):
            raise ValueError('Expected explicit grid, reference and reserve status')
        if self.call_reserve and self.grid_online:
            raise ValueError('This pilot permits reserve calls only for isolated critical loads')


def assess(catalogue, site, region, hours, *, priority, store=None, opening_kwh=0):
    """Serve critical loads in declared order, shedding ordinary loads during isolation.

    Local supply first, then net imports for connected demand, then storage.
    The site qualification is inherited or tested; reference availability can change hourly.
    """
    priority = tuple(priority)
    if not priority or len(set(priority)) != len(priority):
        raise ValueError('Expected a nonempty list of distinct critical services')
    qualified = not missing(catalogue, 'earth.backup', 'operate', site, 'site')
    records = []
    totals = {name: {'unserved_kwh': 0, 'shortage_hours': 0, 'longest_hours': 0} for name in priority}
    streak = dict.fromkeys(priority, 0)
    stored = opening_kwh
    for hour in hours:
        if hour.critical_kw.keys() != totals.keys():
            raise ValueError('Every hour must account for exactly the prioritised services')
        connected = hour.grid_online
        live = connected or (qualified and hour.reference_online)
        critical = fsum(hour.critical_kw.values())
        demand = critical + (hour.ordinary_kw if connected else 0)
        local = hour.local_kw if live else 0
        transfer = transfer_hour(catalogue, region, surplus_kw=hour.surplus_kw,
                                 corridor_kw=hour.corridor_kw if connected else 0,
                                 demand_kw=max(0, demand - local), loss_fraction=hour.loss_fraction)
        # A dead bus cannot charge or discharge. Pass zero dispatch demand so that
        # the storage record still carries its inventory and reserve gap forward.
        step = Hour(local + transfer['received_kwh'], demand if live else 0,
                    hour.reserve_kw, hour.reserve_kwh, hour.call_reserve)
        balance, = dispatch_hours(catalogue, site, store, [step], opening_kwh=stored)
        stored = balance['closing_kwh']
        remaining = balance['direct_kwh'] + balance['discharge_kwh']
        delivered = {}
        unmet = {}
        for name in priority:
            requested = hour.critical_kw[name]
            served = min(remaining, requested)
            delivered[name] = served
            remaining -= served
            gap = requested - served
            unmet[name] = gap
            stats = totals[name]
            stats['unserved_kwh'] += gap
            if gap > 1e-9:
                stats['shortage_hours'] += 1
                streak[name] += 1
                stats['longest_hours'] = max(stats['longest_hours'], streak[name])
            else:
                streak[name] = 0
        records.append({'mode': 'connected' if connected else 'island' if live else 'offline',
                        'import_kwh': transfer['received_kwh'], 'line_loss_kwh': transfer['lost_kwh'],
                        'unused_local_kwh': hour.local_kw - local + balance['curtailed_kwh'],
                        'charge_kwh': balance['charge_kwh'], 'discharge_kwh': balance['discharge_kwh'],
                        'storage_loss_kwh': balance['loss_kwh'], 'closing_kwh': stored,
                        'reserve_gap_kwh': balance['reserve_gap_kwh'], 'critical_served_kwh': delivered,
                        'critical_unserved_kwh': unmet,
                        'ordinary_unserved_kwh': max(0, hour.ordinary_kw - remaining)})
    if not records:
        raise ValueError('No hours to assess')
    return {'hours': records, 'services': totals, 'closing_kwh': stored,
            'critical_unserved_kwh': fsum(stats['unserved_kwh'] for stats in totals.values()),
            'ordinary_unserved_kwh': fsum(row['ordinary_unserved_kwh'] for row in records),
            'critical_shortage_hours': sum(any(gap > 1e-9 for gap in row['critical_unserved_kwh'].values())
                                           for row in records)}
