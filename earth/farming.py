"""Seasonal field comparisons. All nutrient masses are kg of element, not product."""

from dataclasses import dataclass

from flexibility import _check_site
from storage import _nonnegative


@dataclass(frozen=True)
class Sowing:
    requested_ha: float
    timely_seed_kg: float
    seed_kg_ha: float
    edible_t_ha: float
    minimum_mm: float
    fixed_n_kg_ha: float = 0


def planting(lots, *, land_ha, belt_ha, moisture_mm, cover_use_mm):
    """One field and window. Local yields are supplied for this season, not predicted."""
    _nonnegative(land_ha, belt_ha, moisture_mm, cover_use_mm)
    if belt_ha + sum(lot.requested_ha for lot in lots.values()) > land_ha:
        raise ValueError('Crop and belt allocations overlap')
    if cover_use_mm > moisture_mm:
        raise ValueError('Cover water use exceeds the field budget')
    remaining = moisture_mm - cover_use_mm
    planted, unused = {}, {}
    for name, lot in lots.items():
        _nonnegative(lot.requested_ha, lot.timely_seed_kg, lot.seed_kg_ha,
                     lot.edible_t_ha, lot.minimum_mm, lot.fixed_n_kg_ha)
        if not lot.seed_kg_ha:
            raise ValueError('Expected positive seeding rate')
        area = min(lot.requested_ha, lot.timely_seed_kg / lot.seed_kg_ha)
        planted[name] = area if remaining >= lot.minimum_mm else 0
        unused[name] = max(0, lot.timely_seed_kg - planted[name] * lot.seed_kg_ha)
    return dict(planted_ha=planted, unused_seed_kg=unused, planting_mm=remaining,
                unplanted_ha=land_ha - belt_ha - sum(planted.values()),
                fixed_n=sum(area * lots[name].fixed_n_kg_ha for name, area in planted.items()),
                edible_t=sum(area * lots[name].edible_t_ha for name, area in planted.items()))


def recovery(catalogue, site, *, input_kg, residual_kg, loss_kg, approved, delivery_limit_kg):
    """Partition one assayed element at origin. Unreleased concentrate stays on site."""
    _check_site(catalogue, 'earth.nutrient-recovery', site)
    _nonnegative(input_kg, residual_kg, loss_kg, delivery_limit_kg)
    if not isinstance(approved, bool) or residual_kg + loss_kg > input_kg:
        raise ValueError('Invalid release decision or overdrawn nutrient source')
    recovered = input_kg - (residual_kg + loss_kg)
    delivered = min(recovered, delivery_limit_kg) if approved else 0
    return dict(residual_kg=residual_kg, loss_kg=loss_kg, held_kg=recovered - delivered,
                delivered_kg=delivered)


def field_budget(ammonia, crop, *, opening_n, opening_p, applied_nh3, recovered_n,
                 recovered_p, harvest_n, harvest_p, nitrate_n, ammonia_n, nitrous_n, runoff_p):
    """Check an observed or proposed season, not a yield response or a fertiliser prescription."""
    fixed_n = crop['fixed_n']
    delivered = ammonia['supplied_kg'].get('farms', 0)
    _nonnegative(delivered, opening_n, opening_p, applied_nh3, fixed_n, recovered_n,
                 recovered_p, harvest_n, harvest_p, nitrate_n, ammonia_n, nitrous_n, runoff_p)
    if applied_nh3 > delivered:
        raise ValueError('Application exceeds farm delivery')
    fertiliser_n = applied_nh3 * 14 / 17
    inputs_n = fertiliser_n + fixed_n + recovered_n
    loss_n = nitrate_n + ammonia_n + nitrous_n
    closing_n = opening_n + inputs_n - harvest_n - loss_n
    closing_p = opening_p + recovered_p - harvest_p - runoff_p
    if min(closing_n, closing_p) < -1e-9:
        raise ValueError('Harvest and losses exceed available N or P')
    return dict(unused_nh3=delivered - applied_nh3, fertiliser_n=fertiliser_n,
                surplus_n=inputs_n - harvest_n, surplus_p=recovered_p - harvest_p,
                nitrate_n=nitrate_n, ammonia_n=ammonia_n, nitrous_n=nitrous_n,
                loss_n=loss_n, closing_n=max(0, closing_n), closing_p=max(0, closing_p))
