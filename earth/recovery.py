"""A10: repair dispatch and service continuity following one shared disruption."""

from dataclasses import dataclass

from reliability import assess


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError('Expected a whole nonnegative count or hour')


@dataclass(frozen=True)
class Crew:
    skill: str
    ready_h: int | None  # Includes travel; None means committed elsewhere.
    mutual_aid: bool = False

    def __post_init__(self):
        if not self.skill or type(self.mutual_aid) is not bool:
            raise ValueError('Expected a qualified crew and explicit aid status')
        if self.ready_h is not None:
            _count(self.ready_h)


@dataclass(frozen=True)
class Job:
    skill: str
    part: str
    duration_h: int
    access_h: int | None = 0  # Earliest safe access by any available route.

    def __post_init__(self):
        _count(self.duration_h)
        if not self.duration_h or not self.skill or not self.part:
            raise ValueError('Expected a positive repair time, skill and compatible part')
        if self.access_h is not None:
            _count(self.access_h)


def dispatch(catalogue, region, jobs, crews, spares):
    """First feasible job in priority order at each event. One part and crew per job."""
    stock = dict(spares)
    for count in stock.values():
        _count(count)
    required = {edge['target'] for edge in catalogue['relationships']
                if edge['from'] == 'earth.service-repair' and edge['type'] == 'reserves'
                and edge['phase'] == 'operate'}
    free = {key: crew.ready_h for key, crew in crews.items()
            if required <= region and crew.ready_h is not None
            and (not crew.mutual_aid or 'earth.mutual-aid' in region)}
    pending = dict(jobs)
    schedule = {}
    restored = dict.fromkeys(jobs)
    while pending:
        # Compare earliest starts before priority: a blocked job cannot reserve a crew.
        best = None
        for key, job in pending.items():
            if job.access_h is None or not stock.get(job.part, 0):
                continue
            for name, ready in free.items():
                if crews[name].skill != job.skill:
                    continue
                start = max(ready, job.access_h)
                if best is None or start < best[0]:
                    best = start, key, name
        if best is None:
            break
        start, key, name = best
        job = pending.pop(key)
        stock[job.part] -= 1
        free[name] = restored[key] = start + job.duration_h
        schedule[key] = dict(crew=name, start_h=start, finish_h=restored[key])
    return dict(schedule=schedule, restored=restored, pending=tuple(pending), spares=stock)


def _check_routes(routes, keys):
    if not routes or any(not path or not set(path) <= keys for path in routes):
        raise ValueError('Expected complete, named service routes')


def households(restored, districts, *, horizon_h):
    """One service per disjoint household group. None means no known restoration."""
    _count(horizon_h)
    if not districts or not horizon_h:
        raise ValueError('Expected districts and a positive reporting window')
    for hour in restored.values():
        if hour is not None:
            _count(hour)
    waits = {}
    lost = outstanding = 0
    for name, (count, routes) in districts.items():
        _count(count)
        if not count:
            raise ValueError('Empty district')
        _check_routes(routes, restored.keys())
        # A route needs all of its components; the first complete route suffices.
        wait = min((max(restored[k] for k in path) for path in routes
                    if all(restored[k] is not None for k in path)), default=None)
        if wait is None or wait > horizon_h:
            outstanding += count
            wait = None
        waits[name] = wait
        lost += count * (horizon_h if wait is None else wait)
    return dict(waits_h=waits, household_hours=lost, outstanding=outstanding,
                final_h=None if outstanding else max(waits.values()))


def power_profiles(catalogue, site, region, hours, *, priority, store=None, opening_kwh=0):
    """Dispatch once for all loads. A partially served critical load fails this check."""
    report = assess(catalogue, site, region, hours, priority=priority, store=store, opening_kwh=opening_kwh)
    return {load: tuple(row['critical_unserved_kwh'][load] <= 1e-9 for row in report['hours'])
            for load in report['services']}


def continuity(restored, profiles, *, routes, horizon_h, tolerated_h):
    """Check the longest consecutive interruption against a service-specific tolerance."""
    _count(horizon_h)
    _count(tolerated_h)
    if not horizon_h or restored.keys() & profiles.keys():
        raise ValueError('Expected a positive horizon and one provider per component')
    _check_routes(routes, restored.keys() | profiles.keys())
    for hour in restored.values():
        if hour is not None:
            _count(hour)
    for series in profiles.values():
        if len(series) != horizon_h or any(type(x) is not bool for x in series):
            raise ValueError('Expected explicit hourly service status over the same window')
    available = []
    streak = longest = 0
    for hour in range(horizon_h):
        live = {k for k, finish in restored.items() if finish is not None and finish <= hour}
        live.update(k for k, series in profiles.items() if series[hour])
        served = any(all(k in live for k in path) for path in routes)
        available.append(served)
        streak = 0 if served else streak + 1
        longest = max(longest, streak)
    return dict(available=tuple(available), interrupted_h=available.count(False),
                longest_h=longest, breached=longest > tolerated_h)
