"""Illustrative one-corridor evacuation with a shared, pre-cleared reception site."""

from dataclasses import dataclass

from flexibility import _check_site
from pilot import missing


def _counts(*values):
    if any(type(n) is not int or n < 0 for n in values):
        raise ValueError('Expected whole nonnegative counts or minutes')


@dataclass(frozen=True)
class Vehicle:
    driver: str  # trained and rostered for the whole window
    seats: int
    supported: int  # subset of seats, after equipment clearances

    def __post_init__(self):
        _counts(self.seats, self.supported)
        if not self.driver or not self.seats or self.supported > self.seats:
            raise ValueError('Invalid vehicle assignment')


@dataclass(frozen=True)
class Group:
    name: str
    people: int
    supported: bool
    ready_min: int | None  # elapsed since trigger; None means not reached or not ready

    def __post_init__(self):
        _counts(self.people)
        if self.ready_min is not None:
            _counts(self.ready_min)
        if not self.name or type(self.supported) is not bool:
            raise ValueError('Expected a named group and explicit boarding needs')


@dataclass(frozen=True)
class Shelter:
    """Each limit is in people for the same stay, net of existing commitments."""
    places: int
    staffed: int
    water: int
    sanitation: int
    power: int
    supported: int  # accessible places with required care and medicines

    def __post_init__(self):
        _counts(*vars(self).values())
        if self.supported > self.places:
            raise ValueError('Supported places must be included in physical capacity')

    @property
    def usable(self):
        return min(self.places, self.staffed, self.water, self.sanitation, self.power)


def evacuate(catalogue, region, site, groups, fleet, shelter, *, ordinary_duty, lead_min,
             mobilisation_min, cycle_min, closure_early_min=0, carer_per_supported=False):
    """Reserve ordinary duties first. Complete trips include reception and turnaround."""
    _counts(lead_min, mobilisation_min, cycle_min, closure_early_min)
    groups = tuple(groups)
    if not cycle_min or type(carer_per_supported) is not bool:
        raise ValueError('Expected positive cycle time and explicit carer policy')
    if not groups or len({g.name for g in groups}) != len(groups):
        raise ValueError('Expected distinct population groups')
    if not set(ordinary_duty) <= fleet.keys() or len(set(ordinary_duty)) != len(ordinary_duty):
        raise ValueError('Unknown or multiply booked vehicle')
    if len({v.driver for v in fleet.values()}) != len(fleet):
        raise ValueError('Driver rostered on multiple vehicles')
    reserved = {edge['target'] for edge in catalogue['relationships']
                if edge['from'] == 'earth.evacuation' and edge['type'] == 'reserves'
                and edge['phase'] == 'operate'}
    available = {key: v for key, v in fleet.items() if key not in ordinary_duty}
    if not reserved <= region or missing(catalogue, 'earth.evacuation', 'operate', region, 'region'):
        available = {}
    slots = max(0, (lead_min - closure_early_min - mobilisation_min) // cycle_min)
    free = shelter.usable
    accessible = min(free, shelter.supported)
    if free and slots and available:
        _check_site(catalogue, 'earth.temporary-shelter', site)
    arrived = {g.name: 0 for g in groups}
    trips = []
    party = 1 + int(carer_per_supported)
    for slot in range(slots):
        if not free or not available:
            break
        start = mobilisation_min + slot * cycle_min
        ready = [g for g in groups if g.ready_min is not None and g.ready_min <= start]
        seats = {key: v.seats for key, v in available.items()}
        for supported in (True, False):
            for key, vehicle in available.items():
                size = party if supported else 1
                limit = min(free // size, seats[key] // size)
                if supported:
                    limit = min(limit, accessible, vehicle.supported)
                for group in ready:
                    if group.supported != supported or not limit:
                        continue
                    count = min(limit, group.people - arrived[group.name])
                    if not count:
                        continue
                    arrived[group.name] += count
                    limit -= count
                    seats[key] -= count * size
                    free -= count * size
                    if supported:
                        accessible -= count
                    accessible = min(accessible, free)
                    trips.append(dict(vehicle=key, group=group.name, residents=count,
                                      carers=count * (size - 1), complete_min=start + cycle_min))
    exposed = {g.name: g.people - arrived[g.name] for g in groups}
    return dict(slots=slots, vehicles=tuple(available), trips=trips, arrived=arrived,
                exposed=exposed, still_exposed=sum(exposed.values()), free_places=free,
                free_supported=accessible, carers=sum(t['carers'] for t in trips))
