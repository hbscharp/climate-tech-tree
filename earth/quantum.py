"""4D.10g: independent field and materials trials using supplied observations."""

from dataclasses import dataclass
from math import fsum

from computing import Measurement, meter
from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Survey:
    priority: tuple[str, ...]
    cost: float
    closure_days: float

    def __post_init__(self):
        _nonnegative(self.cost, self.closure_days)
        if len(set(self.priority)) != len(self.priority):
            raise ValueError('Duplicate inspection target')


def surveys(catalogue, region, findings, conventional, assisted, *, budget, slots,
            inspection_cost, inspection_days):
    """Replay two plans on one street register. Only the audit sees unvisited findings."""
    _nonnegative(budget, inspection_cost, inspection_days)
    if type(slots) is not int or slots < 0 or not findings:
        raise ValueError('Expected streets and a whole number of inspection slots')
    if any(v not in ('hazard', 'clear', 'unknown') for v in findings.values()):
        raise ValueError('Use explicit inspection outcomes')
    blockers = missing(catalogue, 'earth.subsurface-trial', 'start', region, 'region')
    if blockers:
        return dict(blockers=blockers)

    def dispatch(plan):
        if not set(plan.priority) <= findings.keys():
            raise ValueError('Street outside the register')
        if plan.cost > budget:
            return dict(blockers=['survey budget'])
        count = 0
        while count < min(slots, len(plan.priority)) and plan.cost + (count + 1) * inspection_cost <= budget:
            count += 1
        return dict(blockers=[], flagged=plan.priority, inspected=plan.priority[:count],
                    cost=plan.cost + count * inspection_cost,
                    closure_days=plan.closure_days + count * inspection_days)

    plans = dict(conventional=dispatch(conventional), assisted=dispatch(assisted))
    hazards = {k for k, v in findings.items() if v == 'hazard'}
    unknown = {k for k, v in findings.items() if v == 'unknown'}
    for plan in plans.values():
        if not plan['blockers']:
            visited = set(plan['inspected'])
            plan.update(confirmed=visited & hazards, clear=visited - hazards - unknown,
                        unresolved=(findings.keys() - visited) | unknown,
                        audit_missed=hazards - visited, audit_unknown=unknown.copy())
    return dict(blockers=[], **plans)


@dataclass(frozen=True)
class Batch:
    attempts: dict[str, tuple[Measurement, ...]]
    idle_kwh: float
    staff_hours: float

    def __post_init__(self):
        _nonnegative(self.idle_kwh, self.staff_hours)
        if not self.attempts or not all(self.attempts.values()):
            raise ValueError('Record at least one attempt per material, including failures')


def _submission(runs):
    """Sequential attempts per material; only the final submitted result is graded."""
    return Measurement(fsum(r.processing_kwh for r in runs), fsum(r.transfer_kwh for r in runs),
                       fsum(r.cooling_kwh for r in runs), fsum(r.water_m3 for r in runs),
                       sum(r.delay_min for r in runs), runs[-1].quality)


def benchmark(catalogue, region, site, conventional, experimental, *, hourly_rate,
              min_quality, deadline_min, electricity_kwh, water_m3, kg_co2e_kwh, price_kwh):
    """Compare operating costs only for two feasible, complete reference workloads."""
    _nonnegative(hourly_rate)
    materials = conventional.attempts.keys()
    if materials != experimental.attempts.keys():
        raise ValueError('Match material IDs')
    blockers = missing(catalogue, 'earth.simulation-trial', 'start', region, 'region')
    if blockers:
        return dict(blockers=blockers, cost_saving=None)

    def evaluate(name, batch):
        jobs = {k: _submission(runs) for k, runs in batch.attempts.items()}
        result = meter(catalogue, region, site, jobs, fleet=name, idle_kwh=batch.idle_kwh,
                       min_quality=min_quality, deadline_min=deadline_min,
                       electricity_kwh=electricity_kwh, water_m3=water_m3,
                       kg_co2e_kwh=kg_co2e_kwh, price_kwh=price_kwh)
        if result['blockers']:
            return dict(blockers=result['blockers'], required_kwh=result['kwh'],
                        required_water_m3=result['water_m3'])
        staff_cost = hourly_rate * batch.staff_hours
        return dict(**result, attempts=sum(map(len, batch.attempts.values())),
                    staff_hours=batch.staff_hours, staff_cost=staff_cost,
                    operating_cost=result['cost'] + staff_cost)

    base = evaluate('conventional', conventional)
    trial = evaluate('experimental', experimental)
    blockers = base['blockers'] + trial['blockers']
    saving = None
    if not blockers and base['accepted'] == trial['accepted'] == materials:
        saving = base['operating_cost'] - trial['operating_cost']
    return dict(blockers=blockers, conventional=base, experimental=trial, cost_saving=saving)
