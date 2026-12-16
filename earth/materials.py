"""Stage 4D.6b: concrete service, joint clinker supply and retired pack recovery."""
from dataclasses import dataclass
from math import ceil, fsum

from flexibility import _check_site
from storage import _nonnegative


def kiln_balance(*, decomposed_carbonate_t, heat_mwh, heat_kg_co2e_mwh):
    """Rounded pure CaCO3 balance. No capture or credit for later carbonation."""
    _nonnegative(decomposed_carbonate_t, heat_mwh, heat_kg_co2e_mwh)
    process = decomposed_carbonate_t * .44
    energy = heat_mwh * heat_kg_co2e_mwh / 1000
    return {'lime_t': decomposed_carbonate_t - process, 'process_co2_t': process,
            'heat_co2e_t': energy, 'total_co2e_t': process + energy}


def concrete_plan(catalogue, site, *, volume_m3, binder_kg_m3, clinker_fraction, life_years,
                  horizon_years, qualified, substitutes_t, recovered_t, virgin_capacity_t):
    """One approved recipe, full replacements, programme-wide supply limits."""
    _check_site(catalogue, 'earth.concrete-service', site)
    _nonnegative(volume_m3, binder_kg_m3, life_years, horizon_years, substitutes_t,
                 recovered_t, virgin_capacity_t)
    if not life_years or not horizon_years or not 0 <= clinker_fraction <= 1:
        raise ValueError('Invalid design life, horizon or clinker fraction')
    if not isinstance(qualified, bool):
        raise ValueError('Expected explicit exposure qualification')
    placements = ceil(horizon_years / life_years)
    binder = volume_m3 * binder_kg_m3 * placements / 1000
    clinker = binder * clinker_fraction
    substitute = binder - clinker
    recovered = min(recovered_t, clinker)
    virgin = clinker - recovered
    gaps = {'substitutes_t': max(0, substitute - substitutes_t),
            'virgin_t': max(0, virgin - virgin_capacity_t)}
    return {'feasible': qualified and not any(gap > 1e-9 for gap in gaps.values()),
            'placements': placements, 'binder_t': binder, 'clinker_t': clinker,
            'substitutes_t': substitute, 'recovered_t': recovered, 'unused_recovered_t': recovered_t - recovered,
            'virgin_t': virgin, 'shortfall': gaps}


def joint_clinker(catalogue, site, steel, *, completed_scrap_t, clean_paste_t, flux_t_per_steel_t,
                  slag_t_per_paste_t, qualified_fraction, road_slag_t, incremental_mwh_t):
    """Screen one mill campaign; slag yield is a supplied process ratio, not pure paste mass."""
    _check_site(catalogue, 'earth.joint-clinker', site)
    _nonnegative(completed_scrap_t, clean_paste_t, flux_t_per_steel_t, slag_t_per_paste_t,
                 road_slag_t, incremental_mwh_t)
    if not 0 <= qualified_fraction <= 1:
        raise ValueError('Invalid slag qualification fraction')
    if not steel['feasible'] or completed_scrap_t > steel['proposed_t']['scrap']:
        raise ValueError('Expected completed compatible heats within a feasible steel plan')
    paste = min(clean_paste_t, completed_scrap_t * flux_t_per_steel_t)
    slag = paste * slag_t_per_paste_t
    if road_slag_t > slag:
        raise ValueError('Road allocation exceeds slag output')
    # Road use takes priority; assay only the remaining stream for clinker.
    remaining = slag - road_slag_t
    qualified = remaining * qualified_fraction
    return {'paste_used_t': paste, 'unused_paste_t': clean_paste_t - paste, 'slag_t': slag,
            'road_slag_t': road_slag_t, 'clinker_t': qualified, 'off_grade_t': remaining - qualified,
            'additional_mwh': remaining * incremental_mwh_t}


def conductor_comparison(*, original_kg, original_loss_kwh, resistivity_ratio, density_ratio,
                         area_ratio, joints_passed):
    """Candidate relative to incumbent at equal length, current profile and temperature."""
    _nonnegative(original_kg, original_loss_kwh, resistivity_ratio, density_ratio, area_ratio)
    if not min(resistivity_ratio, density_ratio, area_ratio) or not isinstance(joints_passed, bool):
        raise ValueError('Expected positive material ratios and an explicit joint test')
    # R = resistivity * length / area. Joint losses are outside this bulk comparison.
    return {'mass_kg': original_kg * density_ratio * area_ratio,
            'loss_kwh': original_loss_kwh * resistivity_ratio / area_ratio,
            'meets_loss_and_joint_checks': joints_passed and area_ratio >= resistivity_ratio}


@dataclass(frozen=True)
class Metal:
    contained_kg: float
    recovery: float
    qualified_fraction: float

    def __post_init__(self):
        _nonnegative(self.contained_kg)
        if not 0 <= self.recovery <= 1 or not 0 <= self.qualified_fraction <= 1:
            raise ValueError('Invalid recovery or grade fraction')


def recover_packs(catalogue, site, assets, assays, *, capacity_kg):
    """Process whole packs in request order against capacity for tracked metal input.

    assays maps pack ID to {metal: Metal}. Use the returned registry next time.
    """
    _check_site(catalogue, 'earth.nonferrous-recovery', site)
    _nonnegative(capacity_kg)
    remaining = capacity_kg
    registry = assets.copy()
    streams, waiting = {}, []
    for key, assay in assays.items():
        if registry.get(key) != 'recycling':
            raise ValueError(f'Pack not awaiting recycling: {key}')
        mass = fsum(m.contained_kg for m in assay.values())
        if not mass:
            raise ValueError('No assayed metal')
        if mass > remaining:
            waiting.append(key)
            continue
        remaining -= mass
        registry[key] = 'processed'
        for name, metal in assay.items():
            row = streams.setdefault(name, dict(input_kg=0, qualified_kg=0, off_grade_kg=0, loss_kg=0))
            recovered = metal.contained_kg * metal.recovery
            accepted = recovered * metal.qualified_fraction
            row['input_kg'] += metal.contained_kg
            row['qualified_kg'] += accepted
            row['off_grade_kg'] += recovered - accepted
            row['loss_kg'] += metal.contained_kg - recovered
    return {'assets': registry, 'streams': streams, 'waiting': waiting, 'unused_capacity_kg': remaining}
