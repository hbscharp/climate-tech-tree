"""Stage 4D.6a: screen one public works order at equivalent structural service."""
from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


# Stage 3D illustrative MWh and non-electric t CO2e per accepted tonne.
# The hydrogen route already includes electrolysis and electric melting.
FACTORS = {'reuse': (.1, .05), 'scrap': (.5, .1), 'hydrogen': (3.5, .2), 'conventional': (.2, 2)}


@dataclass(frozen=True)
class Lot:
    key: str
    tonnes: float
    route: str
    qualified: bool

    def __post_init__(self):
        _nonnegative(self.tonnes)
        if not self.key or self.route not in {'reuse', 'scrap'} or not isinstance(self.qualified, bool):
            raise ValueError('Expected a named lot with an explicit route and qualification')


def steel_plan(catalogue, site, lots, *, demand_t, scrap_yield, hydrogen_share, grid_kg_mwh,
               power_mwh, furnace_t, conventional_t, hydrogen_t):
    """Screen a proposal, not a dispatch. Capacities are net of existing commitments.

    Furnace capacity is accepted output, not gross charge. Hydrogen capacity is
    tonnes of primary product supported by the allocated reductant and plant.
    """
    _nonnegative(demand_t, grid_kg_mwh, power_mwh, furnace_t, conventional_t, hydrogen_t)
    if not 0 < scrap_yield <= 1 or not 0 <= hydrogen_share <= 1:
        raise ValueError('Invalid scrap yield or hydrogen share')
    inventory = {}
    for lot in lots:
        if lot.key in inventory:
            raise ValueError('Duplicate material lot: ' + lot.key)
        inventory[lot.key] = lot
    available = {route: fsum(lot.tonnes for lot in inventory.values() if lot.qualified and lot.route == route)
                 for route in ('reuse', 'scrap')}
    reuse = min(demand_t, available['reuse'])
    scrap = min(demand_t - reuse, available['scrap'] * scrap_yield)
    feed = min(available['scrap'], scrap / scrap_yield)
    primary = demand_t - reuse - scrap
    hydrogen = primary * hydrogen_share
    product = dict(reuse=reuse, scrap=scrap, hydrogen=hydrogen, conventional=primary - hydrogen)
    power = fsum(t * FACTORS[route][0] for route, t in product.items())
    other = fsum(t * FACTORS[route][1] for route, t in product.items())
    blockers = set()
    for tonnes, action in ((reuse, 'earth.refit-members'), (scrap, 'earth.sort-scrap'),
                           (hydrogen, 'earth.hydrogen-iron'), (scrap + hydrogen, 'earth.steel-heat')):
        if tonnes:
            blockers.update(missing(catalogue, action, 'operate', site, 'site'))
            blockers.update(edge['target'] for edge in catalogue['relationships']
                            if edge['from'] == action and edge['type'] == 'reserves' and edge['target'] not in site)
    gaps = {'power_mwh': max(0, power - power_mwh), 'furnace_t': max(0, scrap + hydrogen - furnace_t),
            'hydrogen_t': max(0, hydrogen - hydrogen_t),
            'conventional_t': max(0, product['conventional'] - conventional_t)}
    return {'feasible': not blockers and not any(gap > 1e-9 for gap in gaps.values()),
            'blockers': sorted(blockers), 'shortfall': gaps, 'proposed_t': product,
            'unqualified_t': fsum(lot.tonnes for lot in inventory.values() if not lot.qualified),
            'unused_reuse_t': available['reuse'] - reuse, 'unused_scrap_t': available['scrap'] - feed,
            'scrap_feed_t': feed, 'residue_t': feed - scrap, 'primary_t': primary,
            'power_mwh': power, 'other_co2e_t': other, 'total_co2e_t': other + power * grid_kg_mwh / 1000}
