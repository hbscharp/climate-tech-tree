"""Stage 4D.3b: independent service balances and one-hour fleet dispatch."""
from dataclasses import dataclass, replace
from math import fsum, isclose, isfinite

from pilot import missing
from storage import Hour, Store, _nonnegative, dispatch_hours


def _check_site(catalogue, operation, available):
    blockers = missing(catalogue, operation, 'operate', available, 'site')
    if blockers:
        raise ValueError('Unavailable service: ' + '; '.join(blockers))


def thermal_hour(catalogue, available, *, opening_kwh_th, capacity_kwh_th, electric_offer_kwh,
                 cop, loss_fraction, store_c, required_c, demand_kwh_th, cooling=False):
    """One fixed temperature store. Apply standing losses, serve, then refill for later."""
    _check_site(catalogue, 'earth.thermal-dispatch', available)
    _nonnegative(opening_kwh_th, capacity_kwh_th, electric_offer_kwh, demand_kwh_th)
    if opening_kwh_th > capacity_kwh_th or not 0 <= loss_fraction <= 1:
        raise ValueError('Invalid thermal inventory or loss fraction')
    if not all(map(isfinite, (store_c, required_c, cop))) or cop <= 0:
        raise ValueError('Expected finite temperatures and positive COP')
    loss = opening_kwh_th * loss_fraction
    remaining = opening_kwh_th - loss
    compatible = store_c <= required_c if cooling else store_c >= required_c
    served = min(remaining, demand_kwh_th) if compatible else 0
    remaining -= served
    gain = min(capacity_kwh_th - remaining, electric_offer_kwh * cop)
    return {'served_kwh_th': served, 'unserved_kwh_th': demand_kwh_th - served,
            'loss_kwh_th': loss, 'electric_used_kwh': gain / cop,
            'closing_kwh_th': remaining + gain}


def hydrogen_balance(catalogue, available, *, opening_kwh_h2, capacity_kwh_h2, electric_offer_kwh,
                     storage_efficiency, withdrawals_kwh_h2, power_efficiency):
    """Allocate one fuel stock on a common energy basis. Reject overbooked plans."""
    uses = {'earth.iron-reduction', 'earth.ammonia-synthesis', 'earth.carbon-synthesis', 'earth.hydrogen-power'}
    if not withdrawals_kwh_h2.keys() <= uses:
        raise ValueError('Unknown hydrogen use')
    _nonnegative(opening_kwh_h2, capacity_kwh_h2, electric_offer_kwh, *withdrawals_kwh_h2.values())
    if opening_kwh_h2 > capacity_kwh_h2 or not 0 < storage_efficiency <= 1 or not 0 < power_efficiency <= 1:
        raise ValueError('Invalid hydrogen inventory or efficiency')
    if 'earth.hydrogen-reserve' not in available:
        raise ValueError('Unavailable service: earth.hydrogen-reserve')
    fuel_for_power = withdrawals_kwh_h2.get('earth.hydrogen-power', 0)
    if fuel_for_power:
        _check_site(catalogue, 'earth.hydrogen-power', available)
    gain = min(capacity_kwh_h2 - opening_kwh_h2, electric_offer_kwh * storage_efficiency)
    fuel = opening_kwh_h2 + gain
    allocated = fsum(withdrawals_kwh_h2.values())
    if allocated > fuel and not isclose(allocated, fuel, rel_tol=1e-12):
        raise ValueError('Hydrogen allocations exceed available fuel')
    used = min(electric_offer_kwh, gain / storage_efficiency)
    return {'electric_used_kwh': used, 'stored_gain_kwh_h2': gain,
            'industrial_kwh_h2': allocated - fuel_for_power,
            'electric_output_kwh': fuel_for_power * power_efficiency,
            'closing_kwh_h2': max(0, fuel - allocated)}


def reschedule(hours, *, baseline_kw, proposed_kw, release, deadline, max_kw, feeder_kw, consent):
    """Replace one metered job already included in demand. Window is [release, deadline)."""
    if consent is not True:
        raise ValueError('No consent to shift demand')
    if not (len(hours) == len(baseline_kw) == len(proposed_kw)) or not 0 <= release < deadline <= len(hours):
        raise ValueError('Invalid schedule or window')
    _nonnegative(max_kw, feeder_kw, *baseline_kw, *proposed_kw)
    if not isclose(fsum(baseline_kw), fsum(proposed_kw), rel_tol=1e-12):
        raise ValueError('Shift must preserve job energy')
    result = []
    for i, (hour, old, new) in enumerate(zip(hours, baseline_kw, proposed_kw)):
        if (old or new) and not release <= i < deadline:
            raise ValueError('Job outside service window')
        if old > hour.demand_kw or max(old, new) > max_kw:
            raise ValueError('Invalid baseline or job power')
        demand = hour.demand_kw - old + new
        if demand > feeder_kw:
            raise ValueError('Rescheduled load exceeds feeder limit')
        result.append(replace(hour, demand_kw=demand))
    return result


@dataclass(frozen=True)
class Battery:
    store: Store
    stored_kwh: float
    reserve_kw: float = 0
    reserve_kwh: float = 0

    def __post_init__(self):
        _nonnegative(self.stored_kwh, self.reserve_kw, self.reserve_kwh)
        if self.store.operation != 'earth.battery-dispatch' or self.stored_kwh > self.store.capacity_kwh:
            raise ValueError('Invalid battery or inventory')
        if self.reserve_kw > self.store.discharge_kw or self.reserve_kwh > self.store.capacity_kwh:
            raise ValueError('Reserve exceeds battery rating')


def aggregate_hour(catalogue, assets, enrolled, *, request_kw, feeder_kw, opted_out=()):
    """One online feeder, battery-only response in enrolment order, no extra fleet stock."""
    _nonnegative(request_kw, feeder_kw)
    active = dict.fromkeys(enrolled)
    if not active.keys() <= assets.keys():
        raise ValueError('Unknown battery in aggregation')
    if any(not isinstance(assets[key], Battery) for key in active):
        raise ValueError('Only stationary batteries can enter this aggregation')
    excluded = set(opted_out)
    remaining = min(request_kw, feeder_kw)
    updated = assets.copy()
    deliveries = {}
    for key in active:
        if key in excluded:
            continue
        pack = assets[key]
        hour = Hour(0, remaining, pack.reserve_kw, pack.reserve_kwh)
        row, = dispatch_hours(catalogue, {'earth.battery'}, pack.store, [hour], opening_kwh=pack.stored_kwh)
        deliveries[key] = row['discharge_kwh']
        updated[key] = replace(pack, stored_kwh=row['closing_kwh'])
        remaining = row['unserved_kwh']
    delivered = fsum(deliveries.values())
    return {'assets': updated, 'by_asset_kwh': deliveries, 'delivered_kwh': delivered,
            'unserved_kwh': max(0, request_kw - delivered)}
