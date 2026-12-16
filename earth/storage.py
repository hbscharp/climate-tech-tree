"""One electricity store, one bus, consecutive one-hour intervals (Stage 4D.3a)."""
from dataclasses import dataclass
from math import isfinite

from pilot import missing


def _nonnegative(*values):
    if not all(isfinite(value) and value >= 0 for value in values):
        raise ValueError('Expected finite nonnegative power and energy')


@dataclass(frozen=True)
class Store:
    operation: str
    capacity_kwh: float
    charge_kw: float
    discharge_kw: float
    round_trip_efficiency: float

    def __post_init__(self):
        if self.operation not in {'earth.battery-dispatch', 'earth.pumped-dispatch'}:
            raise ValueError('Unsupported electricity storage operation')
        _nonnegative(self.capacity_kwh, self.charge_kw, self.discharge_kw)
        if not 0 < self.round_trip_efficiency <= 1:
            raise ValueError('Round-trip efficiency must be in (0, 1]')


@dataclass(frozen=True)
class Hour:
    supply_kw: float
    demand_kw: float
    reserve_kw: float = 0
    reserve_kwh: float = 0
    call_reserve: bool = False

    def __post_init__(self):
        _nonnegative(self.supply_kw, self.demand_kw, self.reserve_kw, self.reserve_kwh)
        if not isinstance(self.call_reserve, bool):
            raise ValueError('Reserve call must be a boolean')


def dispatch_hours(catalogue, available, store, hours, *, opening_kwh=0):
    """Serve demand directly, then charge surplus or dispatch against the residual.

    Inventory is deliverable electricity. Book all round-trip losses at charging,
    including for pumped storage. No natural inflow enters this account.
    Pass None for the no-storage comparison.
    """
    _nonnegative(opening_kwh)
    if store is None:
        capacity, charge_kw, discharge_kw, efficiency = 0, 0, 0, 1
    else:
        blockers = missing(catalogue, store.operation, 'operate', available, 'site')
        if blockers:
            raise ValueError('Unavailable storage: ' + '; '.join(blockers))
        capacity, charge_kw, discharge_kw = store.capacity_kwh, store.charge_kw, store.discharge_kw
        efficiency = store.round_trip_efficiency
    if opening_kwh > capacity:
        raise ValueError('Opening energy exceeds storage capacity')

    stored = opening_kwh
    records = []
    for hour in hours:
        if hour.reserve_kw > discharge_kw or hour.reserve_kwh > capacity:
            raise ValueError('Reserve exceeds installed power or energy capacity')
        direct = min(hour.supply_kw, hour.demand_kw)
        surplus = hour.supply_kw - direct
        deficit = hour.demand_kw - direct
        # For one-hour steps a constant kW limit is numerically the kWh limit.
        charge = min(surplus, charge_kw, (capacity - stored) / efficiency)
        gain = min(capacity - stored, charge * efficiency)
        power = discharge_kw
        energy = stored
        if not hour.call_reserve:
            power -= hour.reserve_kw
            energy = max(0, energy - hour.reserve_kwh)
        delivered = min(deficit, power, energy)
        closing = stored - delivered + gain
        records.append({
            'opening_kwh': stored, 'direct_kwh': direct, 'charge_kwh': charge,
            'loss_kwh': charge - gain, 'discharge_kwh': delivered, 'closing_kwh': closing,
            'curtailed_kwh': surplus - charge, 'unserved_kwh': deficit - delivered,
            'reserve_gap_kwh': max(0, hour.reserve_kwh - closing),
        })
        stored = closing
    return records
