"""Regional construction starts and independent one-hour school snapshots."""
from math import isfinite

from validate import load, validate, validate_school


def missing(catalogue, action, phase, available, scope):
    return missing_by_scope(catalogue, action, phase, {scope: available})


def missing_by_scope(catalogue, action, phase, available):
    """Check each gate against its own scope; a route needs all its members."""
    reasons = []
    for edge in catalogue['relationships']:
        if edge['from'] != action or edge['phase'] != phase:
            continue
        verb = edge['type']
        if verb not in {'requires', 'alternative'}:
            continue
        scope = edge['scope']
        if scope not in available:
            raise ValueError(f'Unsupported pilot scope for {action}: {scope}')
        routes = edge['routes'] if verb == 'alternative' else [[edge['target']]]
        deficits = [set(route) - set(available[scope]) for route in routes]
        if all(deficits):
            reasons.append(' or '.join(' + '.join(sorted(ids)) for ids in deficits))
    return reasons


def starts(catalogue, scenario):
    region = scenario['region']
    free = region['capacity'].copy()
    results = {}
    for request in scenario['requests']:
        action = request['project']
        if action not in {'earth.install-pv', 'earth.utility-pv', 'earth.onshore-wind', 'earth.offshore-wind'}:
            raise ValueError(f'Unsupported pilot project: {action}')
        reasons = missing(catalogue, action, 'start', region['available'], 'region')
        reasons.extend(flag for flag in ('funded', 'suitable', 'permitted') if not request[flag])
        reservations = set()
        for edge in catalogue['relationships']:
            if edge['from'] != action or edge['phase'] != 'start':
                continue
            if edge['type'] == 'consumes' or (edge['type'] == 'reserves' and edge['scope'] != 'region'):
                raise ValueError(f'Unsupported pilot resource rule for {action}: {edge["type"]} at {edge["scope"]}')
            if edge['type'] == 'reserves':
                reservations.add(edge['target'])
        busy = sorted(key for key in reservations if free.get(key, 0) < 1)
        if reasons:
            status = 'blocked: ' + '; '.join(reasons)
        elif busy:
            status = 'waiting: ' + ', '.join(busy)
        else:
            for key in reservations:
                free[key] -= 1
            status = 'started'
        results[request['site']] = status
    return results


def transfer_hour(catalogue, available, *, surplus_kw, corridor_kw, demand_kw, loss_fraction):
    """One directed link; surplus and headroom are sending-end limits, demand is net."""
    limits = (surplus_kw, corridor_kw, demand_kw)
    if not all(isfinite(kw) and kw >= 0 for kw in limits) or not 0 <= loss_fraction < 1:
        raise ValueError('Expected nonnegative power and a loss fraction in [0, 1)')
    blocked = missing(catalogue, 'earth.power-transfer', 'operate', available, 'region')
    efficiency = 1 - loss_fraction
    sent = 0 if blocked else min(surplus_kw, corridor_kw, demand_kw / efficiency)
    received = min(demand_kw, sent * efficiency)
    return {'blocked': blocked, 'sent_kwh': sent, 'received_kwh': received,
            'lost_kwh': sent - received, 'unserved_kwh': demand_kw - received}


def dispatch(catalogue, site):
    """One lossless hour. Grid imports and battery charging are outside this fixture."""
    online = site['grid_online']
    island = not missing(catalogue, 'earth.backup', 'operate', site['qualified'], 'site')
    pv, load = site['available_kw'], site['load_kw']
    local = min(pv, load) if online or island else 0
    export = min(pv - local, site['contract_kw'], site['feeder_kw']) if online else 0
    remaining = load - local
    batteries = site['batteries']
    if not set(site['aggregate']) <= batteries.keys():
        raise ValueError('Unknown battery in aggregation')
    stored = {}
    unused = {}
    for key, pack in batteries.items():
        limit = min(pack['stored_kwh'], pack['discharge_kw'])
        used = min(remaining, limit) if island and not online else 0
        stored[key] = pack['stored_kwh'] - used
        unused[key] = limit - used
        remaining -= used
    return {
        'local_kwh': load - remaining, 'export_kwh': export,
        'unused_pv_kwh': pv - local - export, 'unserved_by_site_kwh': remaining,
        'stored_kwh': stored,
        'installed_discharge_kw': sum(pack['discharge_kw'] for pack in batteries.values()),
        'aggregate_spare_kw': sum(unused[key] for key in set(site['aggregate'])) if online else 0,
    }


if __name__ == '__main__':
    catalogue = load('catalogue.json')
    scenario = load('school.json')
    validate_school(scenario, validate(catalogue))
    print('Installation requests:', starts(catalogue, scenario))
    for name, changes in scenario['intervals'].items():
        print(name, dispatch(catalogue, scenario['commissioned'] | changes))
