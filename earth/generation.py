"""Stage 4D.2 acceptance cases, not a dispatch or plant engineering model."""
from math import isfinite

from pilot import missing, missing_by_scope


def hydro_hour(*, inflow_m3, turbine_limit_m3, kwh_per_m3, capacity_m3=0, opening_m3=0,
               requested_m3=0, minimum_m3=0):
    """Natural water only, fixed net yield and one downstream gauge before diversions."""
    values = (inflow_m3, turbine_limit_m3, kwh_per_m3, capacity_m3, opening_m3,
              requested_m3, minimum_m3)
    if not all(isfinite(n) and n >= 0 for n in values) or opening_m3 > capacity_m3:
        raise ValueError('Invalid natural-flow balance or starting storage')
    water = opening_m3 + inflow_m3
    # A run-of-river site cannot hold back inflow. At a reservoir, unplanned
    # overflow bypasses the turbine rather than earning an automatic energy credit.
    scheduled = water if not capacity_m3 else min(water, max(requested_m3, minimum_m3))
    through = min(scheduled, turbine_limit_m3)
    spill = max(0, water - scheduled - capacity_m3)
    downstream = scheduled + spill
    return {'closing_m3': water - downstream, 'turbine_m3': through,
            'bypass_m3': scheduled - through, 'spill_m3': spill,
            'downstream_m3': downstream, 'shortfall_m3': max(0, minimum_m3 - downstream),
            'generated_kwh': through * kwh_per_m3}


def geothermal_blockers(catalogue, project, *, site_accepted=None, design_accepted=None):
    """None means no evidence; False means assessed but rejected, not missing."""
    if project not in {'earth.geothermal-field', 'earth.geothermal-pilot', 'earth.geothermal-replication'}:
        raise ValueError(f'Unsupported geothermal project: {project}')
    if any(value is not None and not isinstance(value, bool) for value in (site_accepted, design_accepted)):
        raise ValueError('Expected an assessment of True, False or None')
    site = 'earth.geothermal-site-evidence'
    design = 'earth.geothermal-evidence'
    available = {'site': {site} if site_accepted is not None else set(),
                 'region': {design} if design_accepted is not None else set()}
    reasons = missing_by_scope(catalogue, project, 'start', available)
    if site_accepted is False:
        reasons.append('site rejected')
    if project == 'earth.geothermal-replication' and design_accepted is False:
        reasons.append('design rejected')
    return reasons


def station_after(catalogue, project, site):
    """Apply one completed project to one station's conditions, not the regional fleet."""
    if project not in {'earth.nuclear-build', 'earth.nuclear-renewal', 'earth.nuclear-retirement'}:
        raise ValueError(f'Unsupported station project: {project}')
    if missing(catalogue, project, 'start', site, 'site'):
        raise ValueError('An existing station is required')
    if project == 'earth.nuclear-build' and 'earth.nuclear-station' in site:
        raise ValueError('Use a separate site record for a new station')
    result = set(site)
    for edge in catalogue['relationships']:
        if edge['from'] != project or edge['phase'] != 'commission':
            continue
        if edge['type'] == 'produces':
            result.add(edge['target'])
        elif edge['type'] == 'retires':
            result.discard(edge['target'])
            result.discard('earth.nuclear-licence')
    return result
