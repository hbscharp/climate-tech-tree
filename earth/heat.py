"""Illustrative heat exposure and service hours, not medical limits or health predictions."""

from dataclasses import dataclass

from access import audit_day
from cooling import temperatures
from pilot import missing
from storage import _nonnegative


def _flags(values, length):
    if len(values) != length or any(type(value) is not bool for value in values):
        raise ValueError('Expected one explicit status per hour')


def shift(catalogue, region, *, schedule, work_risk, rest_risk, wage, paid_rest):
    """One worker. Local assessments already reflect workload, humidity and shade."""
    _nonnegative(wage)
    if not schedule or type(paid_rest) is not bool or not set(schedule) <= {'work', 'rest', 'off'}:
        raise ValueError('Expected explicit work, recovery and off-duty hours')
    _flags(work_risk, len(schedule))
    _flags(rest_risk, len(schedule))
    worked = schedule.count('work')
    rest = schedule.count('rest')
    if paid_rest and rest and missing(catalogue, 'earth.paid-recovery', 'operate', region, 'region'):
        raise ValueError('Paid recovery requires a labour agreement in this scenario')
    unsafe_work = sum(risk for state, risk in zip(schedule, work_risk) if state == 'work')
    unsafe_rest = sum(risk for state, risk in zip(schedule, rest_risk) if state == 'rest')
    compensation = rest * wage if paid_rest else 0
    return dict(worked_h=worked, rest_h=rest, unsafe_work_h=unsafe_work, unsafe_rest_h=unsafe_rest,
                recovery_pay=compensation, earnings=worked * wage + compensation,
                lost_wages=rest * wage - compensation)


@dataclass(frozen=True)
class Resident:
    reached: bool
    home_risk: tuple[bool, ...]
    home_care_gap: tuple[bool, ...] | None = None  # None: no continuous powered aid needed


def refuge(catalogue, region, site, *, zone, opening_c, hours, start_min, destination,
           staffed_places, care_power, residents, legs, visits):
    """One fixed visit window. Reserve places before travel; replay actual hourly conditions."""
    n = len(hours)
    if (not n or not residents or type(start_min) is not int or not 0 <= start_min <= 1440 - 60*n
            or not destination or not visits.keys() <= residents.keys()):
        raise ValueError('Expected a single-day window and known residents')
    if len(staffed_places) != n or any(type(x) is not int or x < 0 for x in staffed_places):
        raise ValueError('Expected staffed places by hour')
    _flags(care_power, n)
    for person in residents.values():
        _flags(person.home_risk, n)
        if type(person.reached) is not bool:
            raise ValueError('Expected explicit contact status')
        if person.home_care_gap is not None:
            _flags(person.home_care_gap, n)
    for visit in visits.values():
        if (visit.destination != destination or visit.start != start_min
                or visit.finish != start_min + 60*n):
            raise ValueError('Trip must serve the same refuge and full visit window')

    room = temperatures(catalogue, site, 'earth.refuge', zone, hours, opening_c=opening_c)
    # Book only parties that can stay together for the whole visit. A failed trip
    # must not consume places that another party could use.
    free = min(staffed_places) if not missing(catalogue, 'earth.refuge', 'operate', site, 'site') else 0
    requests = {}
    refused = {}
    for key, person in residents.items():
        if not person.reached:
            refused[key] = ('not reached',)
        elif key not in visits:
            refused[key] = ('no trip',)
        elif not all(hour.reachable for hour in hours):
            refused[key] = ('site inaccessible',)
        else:
            requests[key] = visits[key]
    travel = audit_day(catalogue, region, legs, requests, shared_places=free)
    bookings = travel['booked']
    refused.update(travel['refused'])
    free -= sum(visits[key].party for key in bookings)
    hot_hours = sum(h['above_limit'] for h in room)

    rows = {}
    for key, person in residents.items():
        attending = key in bookings
        unsafe = hot_hours if attending else sum(person.home_risk)
        gap = 0
        if person.home_care_gap is not None:
            gap = care_power.count(False) if attending else sum(person.home_care_gap)
        rows[key] = dict(attending=attending, unsafe_h=unsafe, interrupted_care_h=gap)
    return dict(people=rows, refused=refused, free_places=free, room=room,
                unsafe_person_h=sum(r['unsafe_h'] for r in rows.values()),
                interrupted_care_h=sum(r['interrupted_care_h'] for r in rows.values()))
