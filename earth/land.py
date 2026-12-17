"""C10–C13: compare physical stocks and atmospheric flows over matched horizons."""

from dataclasses import dataclass

from flexibility import _check_site
from storage import _nonnegative
from transition import storage_route


CO2_PER_C = 44 / 12


@dataclass(frozen=True)
class Pools:
    live_c: float
    soil_c: float
    dead_c: float = 0

    def __post_init__(self):
        _nonnegative(self.live_c, self.soil_c, self.dead_c)

    @property
    def total_c(self):
        return self.live_c + self.soil_c + self.dead_c


def landscape(opening, *, growth_c, soil_gain_c, soil_limit_c, mortality_c=0,
              burned_c=0, decay_c=0, soil_loss_c=0):
    """Tonnes C. Net new soil inputs exclude transfers from the modelled live pool.

    Decay affects opening dead wood only. Newly killed, unburnt wood carries forward.
    """
    _nonnegative(growth_c, soil_gain_c, soil_limit_c, mortality_c, burned_c, decay_c, soil_loss_c)
    gain = min(soil_gain_c, max(0, soil_limit_c - opening.soil_c))
    if (burned_c > mortality_c or mortality_c > opening.live_c + growth_c
            or decay_c > opening.dead_c or soil_loss_c > opening.soil_c + gain):
        raise ValueError('Disturbance exceeds the available carbon pool')
    closing = Pools(opening.live_c + growth_c - mortality_c, opening.soil_c + gain - soil_loss_c,
                    opening.dead_c - decay_c + (mortality_c - burned_c))
    return dict(closing=closing, uptake_c=growth_c + gain, released_c=burned_c + decay_c + soil_loss_c,
                net_co2_t=(opening.total_c - closing.total_c) * CO2_PER_C)


def compare(*, actual_co2_t, baseline_co2_t, displaced_co2_t=0):
    """Positive flows are emissions. Count only improvement below zero as extra drawdown."""
    _nonnegative(abs(actual_co2_t), abs(baseline_co2_t), displaced_co2_t)
    actual = actual_co2_t + displaced_co2_t
    return dict(actual_co2_t=actual, baseline_co2_t=baseline_co2_t, benefit_co2_t=baseline_co2_t - actual,
                avoided_co2_t=max(0, baseline_co2_t - max(0, actual)),
                additional_drawdown_co2_t=max(0, min(0, baseline_co2_t) - actual))


def wetland(*, drained_oxidation_c, oxidation_c, accumulation_c, drained_ch4_kg, ch4_kg):
    """Peat CO₂ exchange in tonnes C; methane from a separate recent-carbon pool in kg."""
    _nonnegative(drained_oxidation_c, oxidation_c, accumulation_c, drained_ch4_kg, ch4_kg)
    balance = compare(actual_co2_t=(oxidation_c - accumulation_c) * CO2_PER_C,
                      baseline_co2_t=drained_oxidation_c * CO2_PER_C)
    return balance | dict(oxidation_change_c=oxidation_c - drained_oxidation_c,
                          methane_kg=ch4_kg, methane_change_kg=ch4_kg - drained_ch4_kg)


def biomass(catalogue, site, farm, *, char_feed_t, energy_feed_t, carbon_fraction,
            char_product_t, char_carbon_fraction, persistent_fraction, alternative_retained_c,
            opening_live_c, standing_harvest_c, regrowth_c, baseline_growth_c, supply_co2_t, route=None):
    """One horizon starting immediately before harvest. No prior uptake is booked again.

    Char uses residues only. Energy can also use standing carbon that the baseline leaves
    in place. Unretained feed carbon returns as CO₂ by the horizon in both pathways.
    """
    surplus = farm['unallocated_residues_t']
    _nonnegative(surplus, char_feed_t, energy_feed_t, carbon_fraction, char_product_t,
                 char_carbon_fraction, persistent_fraction, alternative_retained_c,
                 opening_live_c, standing_harvest_c, regrowth_c, baseline_growth_c, supply_co2_t)
    if max(carbon_fraction, char_carbon_fraction, persistent_fraction) > 1:
        raise ValueError('Invalid composition or persistence')
    residues = char_feed_t + energy_feed_t
    residue_c = residues * carbon_fraction
    char_c = char_product_t * char_carbon_fraction
    if standing_harvest_c > opening_live_c:
        raise ValueError('Harvest exceeds opening live carbon')
    if (residues > surplus or char_product_t > char_feed_t or char_c > char_feed_t * carbon_fraction
            or alternative_retained_c > residue_c):
        raise ValueError('Overallocated residue or carbon')
    if char_feed_t:
        _check_site(catalogue, 'earth.biochar', site)
    retained_c = char_c * persistent_fraction
    combustion = (energy_feed_t * carbon_fraction + standing_harvest_c) * CO2_PER_C
    storage = None
    stored = 0
    if route is not None:
        _check_site(catalogue, 'earth.bioenergy-capture', site)
        if route['separated_t'] > combustion:
            raise ValueError('Separated CO2 exceeds biogenic combustion')
        storage = storage_route(catalogue, site, **route)
        stored = storage['retained_t']
    char_return = (char_feed_t * carbon_fraction - retained_c) * CO2_PER_C
    actual = char_return + combustion - stored + supply_co2_t - regrowth_c * CO2_PER_C
    baseline = (residue_c - alternative_retained_c - baseline_growth_c) * CO2_PER_C
    return compare(actual_co2_t=actual, baseline_co2_t=baseline) | dict(
        closing_live_c=opening_live_c - standing_harvest_c + regrowth_c,
        unused_residues_t=surplus - residues, retained_char_c=retained_c, char_return_co2_t=char_return,
        combustion_co2_t=combustion, storage=storage, regrowth_co2_t=regrowth_c * CO2_PER_C)
