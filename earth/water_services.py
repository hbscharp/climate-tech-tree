"""District water service comparisons. Volumes in m³, electricity in kWh."""

from flexibility import _check_site
from storage import _nonnegative


def potable(catalogue, site, *, source_m3, treatment_m3, demand_m3, leakage,
            quality_passed, pressure_ok, unbilled_m3=0):
    """Audit one connected district. A failure invalidates service, not measured flow."""
    _check_site(catalogue, 'earth.potable-service', site)
    _nonnegative(source_m3, treatment_m3, demand_m3, leakage, unbilled_m3)
    if leakage >= 1 or not all(isinstance(v, bool) for v in (quality_passed, pressure_ok)):
        raise ValueError('Invalid mains loss or verification status')
    withdrawn = min(source_m3, treatment_m3, demand_m3 / (1 - leakage))
    delivered = min(demand_m3, withdrawn * (1 - leakage))
    if unbilled_m3 > delivered:
        raise ValueError('Billing discrepancy exceeds actual delivery')
    verified = delivered if quality_passed and pressure_ok else 0
    return dict(withdrawn_m3=withdrawn, leaked_m3=withdrawn - delivered, delivered_m3=delivered,
                billed_m3=delivered - unbilled_m3, verified_m3=verified, unmet_m3=demand_m3 - verified)


def effluent(catalogue, site, *, collected_m3, residual_m3, reuse_demand_m3,
             link_limit_m3, reuse_passed, discharge_passed):
    """One treated batch. Reuse and receiving-water standards are independent."""
    _nonnegative(collected_m3, residual_m3, reuse_demand_m3, link_limit_m3)
    if residual_m3 > collected_m3 or not all(isinstance(v, bool) for v in (reuse_passed, discharge_passed)):
        raise ValueError('Invalid treatment partition or quality decision')
    product = collected_m3 - residual_m3
    reused = min(product, reuse_demand_m3, link_limit_m3) if reuse_passed else 0
    if reused:
        _check_site(catalogue, 'earth.water-reuse', site)
    remaining = product - reused
    return dict(residual_m3=residual_m3, reused_m3=reused,
                river_return_m3=remaining if discharge_passed else 0,
                held_m3=0 if discharge_passed else remaining)


def desalination(catalogue, site, hours, *, capacity_m3_h, recovery, kwh_m3,
                 intake_m3_h, brine_m3_h, tank_m3, opening_m3=0):
    """Hourly (allocated electricity, product demand) pairs. No backlog or product dumping."""
    _check_site(catalogue, 'earth.desalinate', site)
    _nonnegative(capacity_m3_h, kwh_m3, intake_m3_h, brine_m3_h, tank_m3, opening_m3)
    if not 0 < recovery < 1 or not kwh_m3 or opening_m3 > tank_m3:
        raise ValueError('Invalid seawater recovery, energy intensity or initial stock')
    brine_per_product = (1 - recovery) / recovery
    limit = min(capacity_m3_h, intake_m3_h * recovery, brine_m3_h / brine_per_product)
    stored = opening_m3
    rows = []
    for offer, demand in hours:
        _nonnegative(offer, demand)
        product = min(limit, offer / kwh_m3, demand + (tank_m3 - stored))
        brine = product * brine_per_product
        used = min(offer, product * kwh_m3)
        supplied = min(demand, stored + product)
        stored = min(tank_m3, stored + product - supplied)
        rows.append(dict(intake_m3=product + brine, product_m3=product, brine_m3=brine,
                         used_kwh=used, unused_kwh=offer - used, supplied_m3=supplied,
                         unmet_m3=demand - supplied, closing_m3=stored))
    if not rows:
        raise ValueError('Expected at least one hour')
    return rows


def catchment(catalogue, site, *, capacity_m3, opening_m3, runoff_m3, capture_limit_m3,
              evaporation_m3, claims):
    """Storm first, then evaporation and ordered withdrawals. Same-period bypass and spill
    reach the environmental gauge, but are unavailable to users drawing from the tank.
    """
    _check_site(catalogue, 'earth.rain-harvest', site)
    _nonnegative(capacity_m3, opening_m3, runoff_m3, capture_limit_m3, evaporation_m3, *claims.values())
    if opening_m3 > capacity_m3 or not claims.keys() <= {'environment', 'essential', 'farm', 'industry'}:
        raise ValueError('Invalid opening storage or allocation claim')
    intercepted = min(runoff_m3, capture_limit_m3)
    bypass = runoff_m3 - intercepted
    captured = min(intercepted, capacity_m3 - opening_m3)
    spill = intercepted - captured
    stored = opening_m3 + captured
    evaporated = min(stored, evaporation_m3)
    stored -= evaporated
    gauge = bypass + spill
    releases, unmet = {}, {}
    for name, requested in claims.items():
        need = max(0, requested - gauge) if name == 'environment' else requested
        releases[name] = min(stored, need)
        stored -= releases[name]
        unmet[name] = need - releases[name]
        if name == 'environment':
            gauge += releases[name]
    return dict(bypass_m3=bypass, spill_m3=spill, captured_m3=captured, evaporated_m3=evaporated,
                releases_m3=releases, unmet_m3=unmet, gauge_m3=gauge, closing_m3=stored,
                headroom_m3=capacity_m3 - stored)
