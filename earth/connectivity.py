"""E2: maintain physical links once; assess each species and climate separately."""

from collections import deque
from dataclasses import dataclass
from math import isfinite

from habitat import missing_field_team
from pilot import missing_by_scope


@dataclass(frozen=True)
class Link:
    a: str
    b: str
    gap_m: float
    access_agreed: bool
    annual_cost: float
    field_days: int

    def __post_init__(self):
        if not self.a or not self.b or self.a == self.b:
            raise ValueError('Expected distinct endpoints')
        if not isfinite(self.gap_m) or self.gap_m < 0:
            raise ValueError('Expected a finite nonnegative gap')
        if type(self.access_agreed) is not bool or not isfinite(self.annual_cost) or self.annual_cost < 0:
            raise ValueError('Expected explicit access and nonnegative upkeep')
        if type(self.field_days) is not int or self.field_days <= 0:
            raise ValueError('Expected positive whole field days')


def maintain(catalogue, available, links, priorities, *, funds, field_days):
    """Allocate the remaining regional budget to commissioned links in priority order."""
    if not isfinite(funds) or funds < 0 or type(field_days) is not int or field_days < 0:
        raise ValueError('Invalid maintenance resources')
    action = 'earth.passage-care'
    staff = missing_field_team(catalogue, action, available)
    status = {}
    active = {}
    for key in priorities:
        if key in status or key not in links:
            raise ValueError('Duplicate or unknown link')
        link = links[key]
        scope = {'site': available.get('site', {}).get(key, ()), 'region': available.get('region', ())}
        gates = missing_by_scope(catalogue, action, 'operate', scope) + staff
        if not link.access_agreed:
            status[key] = 'access unresolved'
        elif gates:
            status[key] = 'missing: ' + ', '.join(gates)
        elif link.field_days > field_days or link.annual_cost > funds:
            status[key] = 'insufficient resources'
        else:
            funds -= link.annual_cost
            field_days -= link.field_days
            active[key] = link
            status[key] = 'maintained'
    return dict(active=active, status=status, funds=funds, field_days=field_days)


def routes(sites, active, *, source, max_gap_m, stopovers, breeding, blocked=()):
    """Minimum legs to each potential destination for one species at one horizon."""
    sites = set(sites)
    stopovers, breeding, blocked = set(stopovers), set(breeding), set(blocked)
    if not ({source} | stopovers | breeding) <= sites or not blocked <= active.keys():
        raise ValueError('Unknown habitat site or barrier on an unlisted passage')
    if not isfinite(max_gap_m) or max_gap_m < 0:
        raise ValueError('Invalid gap tolerance')
    neighbours = {site: set() for site in sites}
    for key, link in active.items():
        if link.a not in sites or link.b not in sites:
            raise ValueError('Passage leaves the landscape')
        if key not in blocked and link.gap_m <= max_gap_m:
            neighbours[link.a].add(link.b)
            neighbours[link.b].add(link.a)

    legs = {source: 0}
    queue = deque([source])
    while queue:
        site = queue.popleft()
        for other in neighbours[site] - legs.keys():
            legs[other] = legs[site] + 1
            # Reaching a site does not mean it can support a further journey.
            if other in stopovers:
                queue.append(other)
    del legs[source]
    return dict(legs=legs, potential_breeding=breeding.intersection(legs))


@dataclass(frozen=True)
class Census:
    year: int
    crossings: int | None
    occupied: bool | None
    recruits: int | None
    heterozygosity: float | None
    traffic_deaths: int | None

    def __post_init__(self):
        if type(self.year) is not int or (self.occupied is not None and type(self.occupied) is not bool):
            raise ValueError('Invalid survey year or occupancy')
        for count in (self.crossings, self.recruits, self.traffic_deaths):
            if count is not None and (type(count) is not int or count < 0):
                raise ValueError('Expected whole nonnegative counts or unknown')
        if self.heterozygosity is not None and not 0 <= self.heterozygosity <= 1:
            raise ValueError('Expected a diversity fraction in [0, 1]')


def follow_up(records):
    """Matched surveys for one species and destination, independent of predicted routes."""
    records = tuple(records)
    if not records or any(a.year >= b.year for a, b in zip(records, records[1:])):
        raise ValueError('Expected one or more consecutive survey rounds in date order')
    first, last = records[0].heterozygosity, records[-1].heterozygosity
    change = None if len(records) < 2 or first is None or last is None else last - first
    return dict(crossings=tuple(r.crossings for r in records),
                occupancy=tuple(r.occupied for r in records),
                recruitment=tuple(None if r.recruits is None else r.recruits > 0 for r in records),
                traffic_deaths=tuple(r.traffic_deaths for r in records),
                diversity_change=change)
