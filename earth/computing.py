"""4D.10f: meter alternative forecast workloads over the same reporting period."""

from dataclasses import dataclass
from math import fsum

from forecasting import Run
from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Measurement:
    processing_kwh: float
    transfer_kwh: float  # memory, communications and signal conversion
    cooling_kwh: float
    water_m3: float  # direct consumptive cooling use, not gross circulation
    delay_min: int
    quality: float | None  # higher is better on the agreed benchmark; None means failed

    def __post_init__(self):
        _nonnegative(self.processing_kwh, self.transfer_kwh, self.cooling_kwh, self.water_m3)
        if type(self.delay_min) is not int or self.delay_min < 0:
            raise ValueError('Expected whole nonnegative minutes')
        if self.quality is not None and not 0 <= self.quality <= 1:
            raise ValueError('Invalid quality score')


@dataclass(frozen=True)
class Upgrade:
    purchase_cost: float
    retirement_cost: float
    manufacturing_kg_co2e: float
    retirement_kg_co2e: float

    def __post_init__(self):
        _nonnegative(*vars(self).values())


def meter(catalogue, region, site, jobs, *, fleet, idle_kwh, min_quality, deadline_min,
          electricity_kwh, water_m3, kg_co2e_kwh, price_kwh, upgrade=None):
    """One fleet configuration, one attempt per task ID. Limits screen the full proposal.

    A blocked proposal reports required resources, not a partially executed batch.
    Idle energy excludes all active components and is shared across attempts once.
    """
    if not jobs or not fleet or not 0 <= min_quality <= 1 or type(deadline_min) is not int or deadline_min < 0:
        raise ValueError('Expected a named fleet, tasks, quality floor and deadline')
    _nonnegative(idle_kwh, electricity_kwh, water_m3, kg_co2e_kwh, price_kwh)
    blockers = missing(catalogue, 'earth.compute-trial', 'start', region, 'region')
    blockers += missing(catalogue, 'earth.computing-service', 'operate', site, 'site')
    if upgrade is not None:
        blockers += missing(catalogue, 'earth.compute-upgrade', 'start', region, 'region')
    status = {}
    per_run = {}
    for key, job in jobs.items():
        if job.quality is None:
            status[key] = 'failed'
        elif job.quality < min_quality:
            status[key] = 'quality'
        elif job.delay_min > deadline_min:
            status[key] = 'late'
        else:
            status[key] = 'accepted'
        per_run[key] = job.processing_kwh + job.transfer_kwh + job.cooling_kwh + idle_kwh / len(jobs)
    accepted = {k for k, v in status.items() if v == 'accepted'}
    total = fsum(per_run.values())
    water = fsum(job.water_m3 for job in jobs.values())
    if total > electricity_kwh:
        blockers.append('electricity')
    if water > water_m3:
        blockers.append('cooling water')
    equipment = upgrade if upgrade is not None else Upgrade(0, 0, 0, 0)
    operating = total * kg_co2e_kwh
    return dict(fleet=fleet, criteria=(min_quality, deadline_min), blockers=blockers,
                status=status, accepted=accepted, per_run_kwh=per_run,
                delays={k: job.delay_min for k, job in jobs.items()},
                kwh=total, kwh_per_accepted=total / len(accepted) if accepted else None,
                water_m3=water, electricity_cost=total * price_kwh, equipment=equipment,
                cost=total * price_kwh + equipment.purchase_cost + equipment.retirement_cost,
                operating_kg_co2e=operating,
                total_kg_co2e=operating + equipment.manufacturing_kg_co2e + equipment.retirement_kg_co2e)


def rebound(retained, efficient, expanded):
    """Fraction of fixed-output energy savings taken back by additional workload."""
    plans = (retained, efficient, expanded)
    if any(p['blockers'] for p in plans) or len({p['criteria'] for p in plans}) != 1:
        raise ValueError('Require feasible alternatives with common acceptance criteria')
    if (not retained['accepted'] or retained['accepted'] != efficient['accepted']
            or retained['status'].keys() != efficient['status'].keys()
            or not efficient['accepted'] <= expanded['accepted']
            or not efficient['status'].keys() <= expanded['status'].keys()
            or efficient['fleet'] != expanded['fleet']):
        raise ValueError('Match original tasks and accepted outputs before expanding the same technology')
    saving = retained['kwh'] - efficient['kwh']
    extra = expanded['kwh'] - efficient['kwh']
    return dict(fixed_saving_kwh=saving, extra_kwh=extra, net_saving_kwh=saving - extra,
                fraction=extra / saving if saving > 0 else None)


def forecasts(plan, probabilities):
    """Supply 4D.10c runs instead of adding the facility meter to forecast energy again."""
    if plan['blockers'] or probabilities.keys() != plan['status'].keys():
        raise ValueError('Expected one probability or explicit failure per feasible attempt')
    result = {}
    for key, status in plan['status'].items():
        p = probabilities[key]
        if (p is None) != (status == 'failed'):
            raise ValueError('Forecast availability must agree with the measured run')
        # Procurement cutoffs are not the emergency trigger: replay actual outputs and times.
        result[key] = Run(p, plan['delays'][key], plan['per_run_kwh'][key])
    return result
