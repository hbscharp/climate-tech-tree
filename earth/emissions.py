"""C5–C6: direct source inventories, dated CO₂ ledgers and conditional pathways."""

from dataclasses import dataclass
from datetime import date
from math import fsum, isclose, isfinite, sqrt

from pilot import missing
from storage import _nonnegative


REFRIGERANTS = frozenset({'HFC-32', 'HFC-134a'})
GASES = REFRIGERANTS | {'CO2', 'CH4', 'N2O'}


@dataclass(frozen=True)
class Source:
    key: str
    region: str
    gas: str
    tonnes: float | None
    shares: dict  # Final consumer region -> share of this source, including embodied trade.
    verified_removal: bool = False


def inventory(year, vintage, sources):
    """One reporting boundary and year. Include unmeasured registered sources as None."""
    if type(year) is not int or not isinstance(vintage, date) or vintage.year < year:
        raise ValueError('Invalid inventory year or vintage')
    seen, gaps = set(), set()
    territorial, consumption, totals, gross, removed = {}, {}, {}, {}, {}
    for source in sources:
        gas = source.gas
        identity = (source.key, gas)
        if not source.key or not source.region or identity in seen or gas not in GASES:
            raise ValueError('Missing or repeated source or unsupported gas')
        seen.add(identity)
        if not isinstance(source.verified_removal, bool) or (source.verified_removal and gas != 'CO2'):
            raise ValueError('Only verified anthropogenic CO2 removals may reduce this ledger')
        _nonnegative(*source.shares.values())
        if not all(source.shares) or not isclose(fsum(source.shares.values()), 1, rel_tol=1e-12):
            raise ValueError('Allocate each direct source exactly once')
        if source.tonnes is None:
            gaps.add(identity)
            continue
        _nonnegative(source.tonnes)
        flows = removed if source.verified_removal else gross
        flows[gas] = flows.get(gas, 0) + source.tonnes
        mass = -source.tonnes if source.verified_removal else source.tonnes
        key = (source.region, gas)
        territorial[key] = territorial.get(key, 0) + mass
        totals[gas] = totals.get(gas, 0) + mass
        for region, share in source.shares.items():
            key = (region, gas)
            consumption[key] = consumption.get(key, 0) + share * mass
    if not seen:
        raise ValueError('Empty inventory')
    return dict(year=year, vintage=vintage, territorial_t=territorial, consumption_t=consumption,
                gross_t=gross, removed_t=removed, net_t=totals, gaps=gaps)


@dataclass(frozen=True)
class Budget:
    vintage: date
    start_year: int  # Balance at the beginning of this calendar year.
    remaining_t_co2: float
    warming_c: float
    likelihood: float
    non_co2_path: str

    def __post_init__(self):
        if (not isinstance(self.vintage, date) or type(self.start_year) is not int
                or not isfinite(self.remaining_t_co2) or not isfinite(self.warming_c)
                or self.warming_c <= 0 or not 0 < self.likelihood <= 1 or not self.non_co2_path.strip()):
            raise ValueError('Expected a dated conditional CO2 estimate')


def reconcile(catalogue, available, previous, updated, reports):
    """Roll forward actual annual net tonnes once, then isolate a like-for-like revision."""
    blockers = missing(catalogue, 'earth.budget-ledger', 'operate', available, 'global')
    if blockers:
        raise ValueError('Missing ledger evidence: ' + '; '.join(blockers))
    if (updated.vintage <= previous.vintage or updated.start_year < previous.start_year
            or previous.warming_c != updated.warming_c or previous.likelihood != updated.likelihood
            or previous.non_co2_path != updated.non_co2_path):
        raise ValueError('Compare successive estimates under the same climate assumptions')
    annual = {}
    for report in reports:
        year = report['year']
        if (year in annual or report['vintage'] > updated.vintage or year >= updated.vintage.year
                or 'CO2' not in report['net_t'] or any(gas == 'CO2' for _, gas in report['gaps'])):
            raise ValueError('Expected one complete, available CO2 inventory per elapsed year')
        annual[year] = report['net_t']['CO2']
    if set(annual) != set(range(previous.start_year, updated.start_year)):
        raise ValueError('Inventories must cover exactly the elapsed years')
    spent = fsum(annual.values())
    carried = previous.remaining_t_co2 - spent
    return dict(spent_t_co2=spent, carried_t_co2=carried, revision_t_co2=updated.remaining_t_co2 - carried,
                remaining_t_co2=updated.remaining_t_co2)


def pathway(budget, rates_t_co2_year):
    """Integrate linear net rates between dated knots. This never posts projected removals."""
    points = sorted(rates_t_co2_year.items())
    if (len(points) < 2 or points[0][0] != budget.start_year
            or any(type(year) is not int or not isfinite(rate) for year, rate in points)):
        raise ValueError('Expected finite rates starting at the budget boundary')
    limit = budget.remaining_t_co2
    cumulative = peak = years_over = 0
    for (start, a), (end, b) in zip(points, points[1:]):
        # Split at zero rate: cumulative emissions can peak between milestones.
        span = end - start
        segments = [(span, a, b)]
        if a * b < 0:
            split = span * a / (a - b)
            segments = [(split, a, 0), (span - split, 0, b)]
        for duration, left, right in segments:
            closing = cumulative + duration * (left + right) / 2
            peak = max(peak, closing)
            if min(cumulative, closing) > limit:
                years_over += duration
            elif max(cumulative, closing) > limit:
                # On a monotone segment, solve the integrated rate for the crossing time.
                distance = abs(limit - cumulative)
                slope = (abs(right) - abs(left)) / duration
                speed = sqrt(max(0, left * left + 2 * slope * distance))
                crossing = 2 * distance / (abs(left) + speed) if distance else 0
                years_over += duration - crossing if closing > limit else crossing
            cumulative = closing
    return dict(final_rate_t_co2_year=points[-1][1], cumulative_t_co2=cumulative,
                remaining_t_co2=limit - cumulative, peak_excess_t_co2=max(0, peak - limit),
                years_over_budget=years_over)
