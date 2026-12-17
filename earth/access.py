"""Stage 4D.5a: allocate complete visits against one day's fixed departures."""
from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Leg:
    origin: str
    destination: str
    depart: int
    arrive: int
    km: float
    seats: int
    meter_kwh_km: float | None  # None for unpowered travel.
    operation: str | None = None  # None for private cars.
    fare: float = 0
    step_free: bool = True

    def __post_init__(self):
        _nonnegative(self.km, self.fare)
        if self.meter_kwh_km is not None:
            _nonnegative(self.meter_kwh_km)
        if not 0 <= self.depart < self.arrive <= 1440 or type(self.seats) is not int or self.seats < 0:
            raise ValueError('Invalid departure, arrival or seat count')
        if self.operation not in {None, 'earth.walk-wheel', 'earth.cycle-travel', 'earth.bus-service',
                                  'earth.passenger-rail', 'earth.bookable-transport'}:
            raise ValueError('Unsupported travel operation')
        if self.meter_kwh_km is None and self.operation not in {'earth.walk-wheel', 'earth.cycle-travel'}:
            raise ValueError('Expected an explicit meter rate for vehicle movements')
        if not isinstance(self.step_free, bool):
            raise ValueError('Expected explicit access status')


@dataclass(frozen=True)
class Visit:
    home: str
    destination: str
    start: int
    finish: int
    budget: float
    options: tuple  # Ordered pairs of outward and return leg-ID sequences.
    confirmed: bool = True
    step_free_needed: bool = False
    entrance_step_free: bool = True
    party: int = 1  # Includes accompanying carers, not additional appointments.
    max_minutes: int = 30
    transfer_minutes: int = 0

    def __post_init__(self):
        _nonnegative(self.budget, self.max_minutes, self.transfer_minutes)
        if not 0 <= self.start < self.finish <= 1440 or type(self.party) is not int or self.party < 1:
            raise ValueError('Invalid visit time or party size')
        if not all(isinstance(x, bool) for x in (self.confirmed, self.step_free_needed, self.entrance_step_free)):
            raise ValueError('Expected explicit appointment and access status')


def _barrier(visit, outward, back, legs, free):
    if not outward or not back:
        return 'incomplete journey'
    for route, origin, destination in ((outward, visit.home, visit.destination),
                                       (back, visit.destination, visit.home)):
        if legs[route[0]].origin != origin or legs[route[-1]].destination != destination:
            return 'wrong endpoint'
        for first, second in zip(route, route[1:]):
            if legs[first].destination != legs[second].origin:
                return 'disconnected route'
            if legs[first].arrive + visit.transfer_minutes > legs[second].depart:
                return 'missed connection'
    if legs[outward[-1]].arrive > visit.start or legs[back[0]].depart < visit.finish:
        return 'appointment conflict'
    if max(visit.start - legs[outward[0]].depart, legs[back[-1]].arrive - visit.finish) > visit.max_minutes:
        return 'travel time'
    ids = (*outward, *back)
    if visit.step_free_needed and any(not legs[i].step_free for i in ids):
        return 'inaccessible route'
    if fsum(legs[i].fare for i in ids) * visit.party > visit.budget:
        return 'fare'
    if any(i not in free for i in ids):
        return 'service unavailable'
    if any(free[i] < visit.party for i in ids):
        return 'seats'
    return None


def audit_day(catalogue, region, legs, visits, *, shared_places=None):
    """One purpose per resident ID. First feasible option in request order, not an optimiser.

    Leg IDs identify scheduled movements, not individual passengers. Regional fleet
    and path slots are assumed rostered. Optionally reserve staffed places at one
    shared event together with the outward and return seats.
    """
    if shared_places is not None:
        if type(shared_places) is not int or shared_places < 0:
            raise ValueError('Expected whole nonnegative places')
        if len({(v.destination, v.start, v.finish) for v in visits.values()}) > 1:
            raise ValueError('Shared places require one destination and visit window')
    running = {None}
    for op in {leg.operation for leg in legs.values()} - {None}:
        reserved = {edge['target'] for edge in catalogue['relationships']
                    if edge['from'] == op and edge['type'] == 'reserves' and edge['phase'] == 'operate'}
        if reserved <= region and not missing(catalogue, op, 'operate', region, 'region'):
            running.add(op)
    free = {key: leg.seats for key, leg in legs.items() if leg.operation in running}
    booked, refused = {}, {}
    for person, visit in visits.items():
        if not visit.confirmed:
            refused[person] = ('no appointment',)
            continue
        if visit.step_free_needed and not visit.entrance_step_free:
            refused[person] = ('entrance',)
            continue
        if shared_places is not None and visit.party > shared_places:
            refused[person] = ('staffed places',)
            continue
        reasons = []
        for outward, back in visit.options:
            if any(i not in legs for i in (*outward, *back)):
                raise ValueError('Unknown scheduled leg')
            barrier = _barrier(visit, outward, back, legs, free)
            if barrier:
                reasons.append(barrier)
                continue
            booked[person] = (*outward, *back)
            if shared_places is not None:
                shared_places -= visit.party
            for i in booked[person]:
                free[i] -= visit.party
            break
        else:
            refused[person] = tuple(reasons) or ('no route',)
    vehicles = [i for i in free if legs[i].meter_kwh_km is not None]
    return {'booked': booked, 'refused': refused, 'free_seats': free,
            'passenger_km': fsum(legs[i].km * (legs[i].seats - free[i]) for i in free),
            'vehicle_km': fsum(legs[i].km for i in vehicles),
            'empty_km': fsum(legs[i].km for i in vehicles if free[i] == legs[i].seats),
            'meter_kwh': fsum(legs[i].km * legs[i].meter_kwh_km for i in vehicles)}


def flat_recharge(meter_kwh, hours, spare_kw):
    """Aggregate screening only: one common window, sufficient plugs, meter-side energy."""
    _nonnegative(meter_kwh, hours, spare_kw)
    if not hours:
        raise ValueError('Expected a positive charging window')
    return {'kw': meter_kwh / hours, 'shortfall_kwh': max(0, meter_kwh - hours * spare_kw)}
