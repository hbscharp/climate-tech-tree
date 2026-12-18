"""4D.10c: matched binary forecasts and alternative seasonal assistance budgets."""

from dataclasses import dataclass
from math import isfinite
from statistics import mean

from alerts import Group, respond
from pilot import missing


@dataclass(frozen=True)
class Case:
    district: str
    period: str
    occurred: bool
    input_lead_min: int  # common archived input snapshot, minutes before the event deadline
    groups: tuple[Group, ...]

    def __post_init__(self):
        if not self.district or not self.period or type(self.occurred) is not bool or not self.groups:
            raise ValueError('Expected a district, period, verified outcome and population')
        if type(self.input_lead_min) is not int or self.input_lead_min < 0:
            raise ValueError('Expected whole nonnegative minutes to the deadline')


@dataclass(frozen=True)
class Run:
    probability: float | None  # None records a failed run, not a prediction of no event
    delay_min: int  # elapsed from common input cutoff through delivery to the local service
    kwh: float

    def __post_init__(self):
        if self.probability is not None and not 0 <= self.probability <= 1:
            raise ValueError('Invalid event probability')
        if type(self.delay_min) is not int or self.delay_min < 0 or not isfinite(self.kwh) or self.kwh < 0:
            raise ValueError('Invalid delivery delay or metered energy')


def blend(first, second):
    """Two parallel runs for one case, equal weights and no fallback or extra processing."""
    values = (first.probability, second.probability)
    return Run(None if None in values else mean(values), max(first.delay_min, second.delay_min),
               first.kwh + second.kwh)


def _summary(rows):
    rows = tuple(rows)
    errors = [r['error'] for r in rows if r['error'] is not None]
    return dict(cases=len(rows), scored=len(errors), brier=mean(errors) if errors else None,
                failed=sum(r['status'] == 'failed' for r in rows),
                expired=sum(r['status'] == 'expired' for r in rows),
                kwh=sum(r['kwh'] for r in rows),
                missed=sum(r['aid']['missed'] for r in rows),
                false_alarms=sum(r['aid']['false_alarm'] for r in rows),
                false_alarm_spend=sum(r['aid']['spent'] for r in rows if r['aid']['false_alarm']),
                lost_wages=sum(r['aid']['lost_wages'] for r in rows),
                spent=sum(r['aid']['spent'] for r in rows),
                timely=sum(r['aid']['timely'] for r in rows if r['occurred']),
                unmet=sum(r['aid']['unmet'] for r in rows))


def trial(catalogue, region, cases, methods, *, threshold, channels, approval_min, budget, grant):
    """Cases are keyed in decision order. Each method supplies one run per case ID.

    Methods are alternatives, not simultaneous draws on a real fund. Probability
    scores use the intersection of in-time outputs; service outcomes use every case.
    """
    gates = missing(catalogue, 'earth.forecast-trial', 'start', region, 'region')
    gates += missing(catalogue, 'earth.forecast-replay', 'operate', region, 'region')
    if gates:
        raise ValueError('Missing: ' + ', '.join(sorted(set(gates))))
    if not cases or len(methods) < 2 or any(runs.keys() != cases.keys() for runs in methods.values()):
        raise ValueError('Match all case IDs across at least two methods; mark failed runs explicitly')
    common = {key for key, case in cases.items()
              if all(runs[key].probability is not None and runs[key].delay_min <= case.input_lead_min
                     for runs in methods.values())}
    results = {}
    for name, runs in methods.items():
        remaining = budget
        rows = {}
        districts, periods = {}, {}
        for key, case in cases.items():
            run = runs[key]
            lead = case.input_lead_min - run.delay_min
            status = 'failed' if run.probability is None else 'expired' if lead < 0 else 'issued'
            forecasts = [(lead, run.probability)] if status == 'issued' else []
            aid = respond(catalogue, region, case.groups, forecasts=forecasts, threshold=threshold,
                          occurred=case.occurred, channels=channels, approval_min=approval_min,
                          budget=remaining, grant=grant)
            remaining = aid['remaining']
            error = (run.probability - int(case.occurred)) ** 2 if key in common else None
            row = dict(status=status, lead_min=lead if forecasts else None, occurred=case.occurred,
                       error=error, kwh=run.kwh, aid=aid)
            rows[key] = row
            districts.setdefault(case.district, []).append(row)
            periods.setdefault(case.period, []).append(row)
        results[name] = dict(rows=rows, remaining=remaining, total=_summary(rows.values()),
                             districts={k: _summary(v) for k, v in districts.items()},
                             periods={k: _summary(v) for k, v in periods.items()})
    return results
