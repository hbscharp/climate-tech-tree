"""4D.10e: replay one pump crew against alternate preventive work orders."""

from dataclasses import dataclass
from math import isfinite

from pilot import missing
from recovery import Crew, continuity


def _whole(value):
    return type(value) is int and value >= 0


@dataclass(frozen=True)
class Pump:
    part: str
    fault_h: int | None = None  # first hour an inspection could detect the defect
    failure_h: int | None = None  # breakdown without successful preventive work

    def __post_init__(self):
        if not self.part:
            raise ValueError('Specify a compatible part')
        if self.fault_h is None and self.failure_h is None:
            return
        if not _whole(self.fault_h) or not _whole(self.failure_h) or self.fault_h > self.failure_h:
            raise ValueError('Expected a defect no later than breakdown')


@dataclass(frozen=True)
class Policy:
    mode: str
    calls: dict  # asset -> first scheduled visit or alarm hour; None means monitored but quiet
    overhead: float = 0  # allocated monitoring, sensor replacement and computing costs this shift

    def __post_init__(self):
        if self.mode not in ('reactive', 'scheduled', 'condition', 'predictive'):
            raise ValueError('Unknown maintenance strategy')
        if self.mode == 'reactive' and self.calls:
            raise ValueError('Reactive work starts only after breakdown')
        if any(h is not None and not _whole(h) for h in self.calls.values()):
            raise ValueError('Invalid call time')
        if not isfinite(self.overhead) or self.overhead < 0:
            raise ValueError('Invalid overhead')


def replay(catalogue, region, pumps, policy, *, crew: Crew, spares, horizon_h, visit_h,
           repair_h, hourly_cost, part_cost):
    """One potential defect and one preventive request per pump. No preemption.

    Call times are supplied decisions, not derived from the hidden failure schedule.
    At each hour choose a feasible breakdown first, then the oldest pending call.
    Input order breaks ties. Inspect only after committing the crew to the trip.
    """
    if not pumps or not policy.calls.keys() <= pumps.keys():
        raise ValueError('Expected known pumps')
    if not all(_whole(h) and h for h in (horizon_h, visit_h, repair_h)):
        raise ValueError('Expected positive whole durations')
    if not all(_whole(n) for n in spares.values()) or not all(isfinite(x) and x >= 0 for x in (hourly_cost, part_cost)):
        raise ValueError('Invalid spare stock or costs')
    monitored = policy.mode in ('condition', 'predictive')
    actions = ['earth.service-repair']
    if policy.mode != 'reactive':
        actions.append('earth.maintenance-schedule')
    if monitored:
        actions.append('earth.condition-monitoring')
    for action in actions:
        gates = missing(catalogue, action, 'operate', region, 'region')
        if gates:
            raise ValueError('Missing: ' + ', '.join(gates))
    reserved = {edge['target'] for edge in catalogue['relationships']
                if edge['from'] in actions and edge['type'] == 'reserves' and edge['phase'] == 'operate'}
    ready = crew.ready_h if (reserved <= region and crew.skill == 'pump' and
                             (not crew.mutual_aid or 'earth.mutual-aid' in region)) else None
    stock = dict(spares)
    calls = dict(policy.calls)
    jobs = []
    prevented, failed, repaired = set(), {}, {}
    profiles = {k: [] for k in pumps}
    busy = None
    for hour in range(horizon_h):
        for key, pump in pumps.items():
            if pump.failure_h == hour and key not in prevented:
                failed[key] = hour
                calls.pop(key, None)
        if ready is not None and hour >= ready:
            busy = None
            emergencies = [k for k in failed if k not in repaired and stock.get(pumps[k].part, 0)]
            due = [k for k in pumps if calls.get(k) is not None and calls[k] <= hour]
            if emergencies or due:
                busy = emergencies[0] if emergencies else min(due, key=calls.get)
                pump = pumps[busy]
                emergency = bool(emergencies)
                ready = hour + (repair_h if emergency else visit_h)
                requested = failed[busy] if emergency else calls.pop(busy)
                if pump.fault_h is None or pump.fault_h > hour:
                    kind = 'false callout' if monitored else 'clear inspection'
                elif not stock.get(pump.part, 0):
                    kind = 'no spare'
                else:
                    stock[pump.part] -= 1
                    if emergency:
                        kind = 'repair'
                        repaired[busy] = ready
                    else:
                        # Isolating a defective unit with its part averts the breakdown,
                        # but the unit stays offline until the visit ends.
                        kind = 'preventive'
                        prevented.add(busy)
                jobs.append(dict(asset=busy, kind=kind, start_h=hour, finish_h=ready, wait_h=hour-requested))
        for key in pumps:
            profiles[key].append(key != busy and (key not in failed or repaired.get(key, horizon_h + 1) <= hour))

    crew_h = sum(min(horizon_h, j['finish_h']) - j['start_h'] for j in jobs)
    parts = sum(spares.values()) - sum(stock.values())
    missed = {k for k, h in failed.items() if policy.calls.get(k) is None or policy.calls[k] >= h}
    return dict(jobs=jobs, profiles={k: tuple(v) for k, v in profiles.items()}, spares=stock,
                crew_h=crew_h, cost=policy.overhead + crew_h * hourly_cost + parts * part_cost,
                prevented=prevented, failures=failed, repairs=repaired,
                unresolved={k for k in failed if repaired.get(k, horizon_h+1) > horizon_h},
                false_callouts=sum(j['kind'] == 'false callout' for j in jobs),
                unmonitored=pumps.keys() - policy.calls.keys() if monitored else set(),
                missed=missed if monitored else None)


def service(profiles, districts):
    """One common hourly profile per asset; districts are disjoint household groups."""
    if not profiles or not districts:
        raise ValueError('Expected asset profiles and districts')
    horizon_h = len(next(iter(profiles.values())))
    rows = {}
    lost = 0
    for name, (households, routes, limit_h) in districts.items():
        if not _whole(households) or not households:
            raise ValueError('Expected positive household counts')
        row = continuity({}, profiles, routes=routes, horizon_h=horizon_h, tolerated_h=limit_h)
        rows[name] = row
        lost += households * row['interrupted_h']
    return dict(districts=rows, household_hours=lost)
