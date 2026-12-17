"""Climate evidence fixtures, not a climate emulator or operational forecast."""

from dataclasses import dataclass
from math import fsum, isfinite
from statistics import mean

from storage import _nonnegative
from water_services import catchment


def anomalies(records, *, reference, evaluation):
    """Four equal-weight seasonal means per year on a common instrument basis."""
    reference, evaluation = tuple(reference), tuple(evaluation)
    if not reference or not evaluation or any(len(set(w)) != len(w) for w in (reference, evaluation)):
        raise ValueError('Expected two nonempty windows without duplicate years')
    annual, gaps = {}, {}
    for year in sorted(set(reference) | set(evaluation)):
        seasons = records.get(year, (None,) * 4)
        if len(seasons) != 4 or any(x is not None and not isfinite(x) for x in seasons):
            raise ValueError('Expected four seasonal readings or explicit gaps')
        missing = tuple(i for i, x in enumerate(seasons, 1) if x is None)
        if missing:
            gaps[year] = missing
        else:
            annual[year] = mean(seasons)
    baseline = mean(annual[y] for y in reference) if all(y in annual for y in reference) else None
    delta = {y: annual[y] - baseline if baseline is not None and y in annual else None for y in evaluation}
    return dict(baseline_c=baseline, gaps=gaps, annual_c=delta,
                period_c=mean(delta.values()) if None not in delta.values() else None)


@dataclass(frozen=True)
class Flux:
    """Annual global estimate and published one-sigma uncertainty, both in GtC/year."""
    value: float
    sigma: float

    def __post_init__(self):
        if not isfinite(self.value):
            raise ValueError('Expected a finite signed flux')
        _nonnegative(self.sigma)


def carbon_balance(*, fossil, land_use, atmosphere, ocean, land):
    """Positive sink values mean uptake. Do not assume independent errors or force closure."""
    sources = fossil.value + land_use.value
    residual = fsum([fossil.value, land_use.value, -atmosphere.value, -ocean.value, -land.value])
    return dict(inputs_gtc=sources, residual_gtc=residual,
                airborne_fraction=atmosphere.value / sources if sources > 0 else None,
                estimates=dict(fossil=fossil, land_use=land_use, atmosphere=atmosphere, ocean=ocean, land=land))


def evaluate_runs(observations, runs, *, realised_forcing):
    """Compare archived (version, forcing) series on one common set of observed years."""
    if not runs or not observations:
        raise ValueError('Expected archived runs and observations')
    years = [y for y, value in observations.items() if value is not None]
    if not years or not all(isfinite(observations[y]) for y in years):
        raise ValueError('No usable observations or invalid reading')
    scores = {}
    for (version, forcing), series in runs.items():
        if not all(y in series and isfinite(series[y]) for y in years):
            raise ValueError('Run does not cover the common evaluation years')
        errors = [series[y] - observations[y] for y in years]
        scores[version, forcing] = dict(matched=forcing == realised_forcing,
                                        bias_c=mean(errors), mae_c=mean(map(abs, errors)))
    return dict(years=years, missing=len(observations) - len(years), scores=scores)


def attribution(factual, counterfactual, *, threshold):
    """Empirical exceedance frequencies for one event definition, not pathway weights."""
    if not isfinite(threshold):
        raise ValueError('Invalid event threshold')

    def sample(values):
        if not values or not all(map(isfinite, values)):
            raise ValueError('Expected a complete nonempty event sample')
        hits = sum(x >= threshold for x in values)
        return dict(events=hits, members=len(values), frequency=hits / len(values))

    actual, alternate = sample(factual), sample(counterfactual)
    p, q = actual['frequency'], alternate['frequency']
    return dict(factual=actual, counterfactual=alternate, difference=p - q, risk_ratio=p / q if q else None)


def water_outlook(catalogue, site, sequences, *, release_m3, authorised, lead_hours, required_hours):
    """Replay one pre-storm decision across named runoff sequences from identical full stores."""
    _nonnegative(release_m3, lead_hours, required_hours)
    if release_m3 > 100 or not isinstance(authorised, bool) or not sequences:
        raise ValueError('Invalid operating plan or missing scenarios')
    released = release_m3 if authorised and lead_hours >= required_hours else 0
    results = {}
    for name, runoff in sequences.items():
        if len(runoff) != 2:
            raise ValueError('Expected two periods for every scenario')
        opening = 100 - released
        shortage = spill = bypass = 0
        for volume in runoff:
            row = catchment(catalogue, site, capacity_m3=100, opening_m3=opening, runoff_m3=volume,
                            capture_limit_m3=100, evaporation_m3=5, claims={'essential': 40})
            opening = row['closing_m3']
            shortage += row['unmet_m3']['essential']
            spill += row['spill_m3']
            bypass += row['bypass_m3']
        results[name] = dict(shortage_m3=shortage, spill_m3=spill, bypass_m3=bypass, closing_m3=opening)
    return dict(released_m3=released, scenarios=results)
