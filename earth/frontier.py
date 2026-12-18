"""4D.10i: service continuity and a separate, hypothetical electricity study."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import Hour, Store, _nonnegative, dispatch_hours


def coverage(required, primary, fallback):
    """Sets of usable services by period, after local access and quality checks."""
    services = {'observation', 'communication', 'navigation'}
    if not required or required.keys() != primary.keys() or primary.keys() != fallback.keys():
        raise ValueError('Supply explicit coverage for every period')
    records = {}
    for period, need in required.items():
        main, spare = primary[period], fallback[period]
        if not (need | main | spare) <= services:
            raise ValueError('Unknown service')
        gap = need - main
        records[period] = dict(primary=need & main, fallback=gap & spare, missing=gap - spare)
    return records


@dataclass(frozen=True)
class Portfolio:
    source_kw: tuple[float, ...]  # before delivery losses; zero during outages
    efficiency: float
    delay_hours: int
    cost: float  # allocated lifecycle totals excluding dispatched backup
    kg_co2e: float
    store: Store | None = None

    def __post_init__(self):
        _nonnegative(self.cost, self.kg_co2e, *self.source_kw)
        if not 0 <= self.efficiency <= 1:
            raise ValueError('Invalid end-to-end delivery efficiency')
        if type(self.delay_hours) is not int or self.delay_hours < 0:
            raise ValueError('Expected whole nonnegative construction hours')


@dataclass(frozen=True)
class Stewardship:
    debris_plan: bool
    disposal_funded: bool
    provision: float  # incremental cost outside the portfolio estimate

    def __post_init__(self):
        _nonnegative(self.provision)
        if type(self.debris_plan) is not bool or type(self.disposal_funded) is not bool:
            raise ValueError('Expected explicit orbital commitments')


def study(catalogue, region, site, demand_kw, terrestrial, orbital, stewardship, *,
          backup_kw, backup_cost_mwh, backup_kg_co2e_mwh):
    """Replay alternatives, never additive assets. Backup follows storage at the load bus."""
    _nonnegative(*demand_kw, *backup_kw, backup_cost_mwh, backup_kg_co2e_mwh)
    if not fsum(demand_kw) or any(len(series) != len(demand_kw) for series in
                                (backup_kw, terrestrial.source_kw, orbital.source_kw)):
        raise ValueError('Match all hourly profiles to a positive service requirement')
    blockers = missing(catalogue, 'earth.frontier-energy-study', 'start', region, 'region')
    if blockers:
        return dict(blockers=blockers)

    def replay(plan, provision=0):
        source = [0 if i < plan.delay_hours else kw for i, kw in enumerate(plan.source_kw)]
        hours = [Hour(kw * plan.efficiency, load) for kw, load in zip(source, demand_kw)]
        rows = dispatch_hours(catalogue, site, plan.store, hours)
        clean = [r['direct_kwh'] + r['discharge_kwh'] for r in rows]
        backup = [min(limit, r['unserved_kwh']) for limit, r in zip(backup_kw, rows)]
        gaps = [r['unserved_kwh'] - b for r, b in zip(rows, backup)]
        backup_mwh = fsum(backup) / 1000
        delivered = fsum(clean + backup) / 1000
        cost = plan.cost + provision + backup_mwh * backup_cost_mwh
        emissions = plan.kg_co2e + backup_mwh * backup_kg_co2e_mwh
        return dict(clean_kwh=clean, backup_mwh=backup_mwh, delivered_mwh=delivered,
                    unserved_kwh=gaps, shortage_hours=sum(g > load * 1e-12 for g, load in zip(gaps, demand_kw)),
                    delivery_loss_kwh=fsum(source) * (1 - plan.efficiency),
                    storage_loss_kwh=fsum(r['loss_kwh'] for r in rows),
                    curtailed_kwh=fsum(r['curtailed_kwh'] for r in rows),
                    closing_kwh=rows[-1]['closing_kwh'], cost=cost, kg_co2e=emissions,
                    cost_mwh=cost / delivered if delivered else None,
                    kg_co2e_mwh=emissions / delivered if delivered else None)

    land = replay(terrestrial)
    space = replay(orbital, stewardship.provision)
    matched = not (land['shortage_hours'] or space['shortage_hours'])
    duties = []
    if not stewardship.debris_plan:
        duties.append('debris mitigation')
    if not stewardship.disposal_funded:
        duties.append('funded disposal')
    return dict(blockers=[], terrestrial=land, orbital=space, outstanding=duties,
                matched=matched, forgone_clean_mwh=fsum(land['clean_kwh'][:orbital.delay_hours]) / 1000,
                orbital_premium_mwh=space['cost_mwh'] - land['cost_mwh'] if matched and not duties else None)
