"""Illustrative process-carbon ledger and annual industrial conversion scenarios."""

from flexibility import _check_site
from storage import _nonnegative


def capture_chain(catalogue, site, kiln, *, fraction, separator_t, power_mwh, water_m3,
                  mwh_t, water_m3_t, grid_kg_mwh, transport_t, loss_fraction,
                  injection_t, remaining_t, released_t, verified_t):
    """One dedicated route, no buffers or utilisation. Unaccepted gas vents this period."""
    generated = kiln['process_co2_t']
    baseline = kiln['total_co2e_t']
    _nonnegative(generated, baseline, fraction, separator_t, power_mwh, water_m3, mwh_t,
                 water_m3_t, grid_kg_mwh, transport_t, loss_fraction, injection_t,
                 remaining_t, released_t, verified_t)
    if baseline < generated or fraction > 1 or loss_fraction > 1 or not mwh_t or not water_m3_t:
        raise ValueError('Invalid kiln baseline, separation, loss or utility requirement')
    separated = min(generated * fraction, separator_t, power_mwh / mwh_t, water_m3 / water_m3_t)
    if separated:
        _check_site(catalogue, 'earth.process-capture', site)
    route = storage_route(catalogue, site, separated_t=separated, transport_t=transport_t,
                          loss_fraction=loss_fraction, injection_t=injection_t, remaining_t=remaining_t,
                          released_t=released_t, verified_t=verified_t)
    retained = route['retained_t']
    energy = separated * mwh_t
    penalty = energy * grid_kg_mwh / 1000
    return route | dict(generated_t=generated, bypass_t=generated - separated,
                        power_mwh=energy, water_m3=separated * water_m3_t,
                        penalty_co2e_t=penalty, total_co2e_t=baseline - retained + penalty,
                        avoided_co2e_t=retained - penalty, verified_net_co2e_t=verified_t - penalty,
                        removal_t=0)


def storage_route(catalogue, site, *, separated_t, transport_t, loss_fraction, injection_t,
                  remaining_t, released_t, verified_t):
    """One metered CO₂ stream with no buffer. Origin determines accounting upstream."""
    _nonnegative(separated_t, transport_t, loss_fraction, injection_t, remaining_t, released_t, verified_t)
    if loss_fraction > 1:
        raise ValueError('Invalid transport loss')
    shipped = min(separated_t, transport_t)
    received = shipped * (1 - loss_fraction)
    injected = min(received, injection_t, remaining_t)
    retained = injected - released_t
    if verified_t > retained:
        raise ValueError('Releases exceed injection or verification exceeds retained carbon')
    for operation, mass in [('carbon-transport', shipped),
                            ('geological-storage', injected)]:
        if mass:
            _check_site(catalogue, 'earth.' + operation, site)
    return dict(separated_t=separated_t, source_vent_t=separated_t - shipped,
                shipped_t=shipped, transit_loss_t=shipped - received,
                received_t=received, destination_vent_t=received - injected, injected_t=injected,
                remaining_t=remaining_t - injected, released_t=released_t, retained_t=retained,
                verified_t=verified_t)


def conversion(catalogue, site, *, years, orders_t, old_last, qualified_year, grid_year,
               new_capacity_t, import_limit_t, replacement_fraction):
    """One workforce, annual orders, no backlog. Year 1 is the first trading year."""
    if any(type(y) is not int or y < 1 for y in (years, qualified_year, grid_year)):
        raise ValueError('Expected positive whole years')
    if type(old_last) is not int or old_last < 0:
        raise ValueError('Expected last operating year or zero for an already closed line')
    _nonnegative(orders_t, new_capacity_t, import_limit_t, replacement_fraction)
    if not orders_t or replacement_fraction > 1:
        raise ValueError('Expected positive orders and at most full income replacement')
    rows = []
    for year in range(1, years + 1):
        new = min(orders_t, new_capacity_t) if year >= max(qualified_year, grid_year) else 0
        if new:
            _check_site(catalogue, 'earth.replacement-output', site)
        old = orders_t - new if year <= old_last else 0
        imports = min(import_limit_t, orders_t - new - old)
        local = old + new
        # Invented factors per delivered tonne, with equal labour intensity on both lines.
        rows.append(dict(old_t=old, new_t=new, local_t=local, imports_t=imports,
                         missed_t=orders_t - local - imports, co2e_t=2 * old + .4 * new + 1.4 * imports,
                         workforce_years_lost=1 - local / orders_t, wages=100 * local,
                         income_support=100 * (orders_t - local) * replacement_fraction,
                         municipal_receipts=10 * local))
    return {'annual': rows, 'total': {key: sum(row[key] for row in rows) for key in rows[0]}}
