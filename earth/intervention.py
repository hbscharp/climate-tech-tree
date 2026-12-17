"""Review a hypothetical model study, not a deployment or a climate emulator."""

from dataclasses import dataclass
from math import isfinite

from pilot import missing_by_scope


@dataclass(frozen=True)
class Outlook:
    temperature_c: float  # anomaly against a common reference
    rain_mm: float       # seasonal total
    sea_level_cm: float  # relative to a fixed local datum
    surface_ph: float

    def __post_init__(self):
        if not all(map(isfinite, vars(self).values())) or self.rain_mm < 0:
            raise ValueError('Expected complete, finite regional data and nonnegative rainfall')


def review(catalogue, available, *, affected, votes, authorised, disclosed, independent,
           stop_requested=False):
    """One review round. Recheck consent before continuing; silence is not assent."""
    regions = frozenset(affected)
    if not regions or not all(regions) or not votes.keys() <= regions:
        raise ValueError('Expected an explicit affected population and matching representatives')
    if any(type(flag) is not bool for flag in (authorised, disclosed, independent, stop_requested)):
        raise ValueError('Expected explicit review findings')
    if not set(votes.values()) <= {'consent', 'revise', 'decline'}:
        raise ValueError('Unknown research decision')
    pending = regions - votes.keys()
    blockers = {}
    for region in sorted(regions):
        scoped = {'global': available.get('global', ()),
                  'region': available.get('region', {}).get(region, ())}
        reasons = missing_by_scope(catalogue, 'earth.solar-intervention-study', 'start', scoped)
        if reasons:
            blockers[region] = reasons
    if stop_requested:
        status = 'stopped'
    elif 'decline' in votes.values():
        status = 'declined'
    elif 'revise' in votes.values():
        status = 'renegotiate'
    elif blockers or pending or not (authorised and disclosed and independent):
        status = 'pending'
    else:
        status = 'study only'
    return dict(status=status, affected=regions, pending=pending, blockers=blockers,
                votes=dict(votes), authorised=authorised, disclosed=disclosed, independent=independent)


def compare(decision, *, start, end, reference, continued, terminated):
    """Compare paired regional snapshots under a single externally fixed emissions path."""
    if decision['status'] != 'study only':
        raise ValueError('Study not cleared for this round')
    if type(start) is not int or type(end) is not int or end <= start:
        raise ValueError('Expected a positive study interval')
    cases = (reference, continued, terminated)
    if any(case.keys() != decision['affected'] for case in cases):
        raise ValueError('Every case must cover all affected regions')
    results = {}
    for region in sorted(decision['affected']):
        base, keep, stop = (case[region] for case in cases)
        if any(series.keys() != {start, end} for series in (base, keep, stop)):
            raise ValueError('Expected matched start and end dates')
        if keep[start] != stop[start]:
            raise ValueError('Continuation and termination must branch from the same state')
        rates = {name: (series[end].temperature_c - series[start].temperature_c) * 10 / (end - start)
                 for name, series in [('reference', base), ('continued', keep), ('terminated', stop)]}
        results[region] = dict(
            warming_c_decade=rates,
            continued_minus_reference_c=keep[end].temperature_c - base[end].temperature_c,
            continued_minus_reference_mm=keep[end].rain_mm - base[end].rain_mm,
            terminated_minus_continued_c=stop[end].temperature_c - keep[end].temperature_c,
            continued_sea_change_cm=keep[end].sea_level_cm - keep[start].sea_level_cm,
            continued_ph_change=keep[end].surface_ph - keep[start].surface_ph)
    return results
