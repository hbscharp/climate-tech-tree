"""4D.11c: one pre-winter inspection and corrective-work round for registered heaters."""

from dataclasses import dataclass
from math import fsum, isclose

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Reading:
    demand_kwh_th: float
    served_kwh_th: float
    input_kwh: float
    operating_kg: float

    def __post_init__(self):
        _nonnegative(*vars(self).values())
        if not self.demand_kwh_th or self.served_kwh_th > self.demand_kwh_th:
            raise ValueError('Expected positive heat demand and no excess delivery')

    @classmethod
    def electric(cls, rows, kg_per_kwh):
        """Use a heating.heat_hours trace instead of a second estimate of electric load."""
        _nonnegative(kg_per_kwh)
        rows = tuple(rows)
        served = fsum(r['served_kwh_th'] for r in rows)
        gap = fsum(r['unserved_kwh_th'] for r in rows)
        energy = fsum(r['electric_kwh'] for r in rows)
        return cls(served + gap, served, energy, energy * kg_per_kwh)


@dataclass(frozen=True)
class Heater:
    installed: int
    life: int
    restricted: bool
    reading: Reading

    def __post_init__(self):
        if type(self.installed) is not int or type(self.life) is not int or self.life <= 0:
            raise ValueError('Expected installation year and positive whole service life')
        if type(self.restricted) is not bool:
            raise ValueError('Identify whether the equipment belongs to the restricted class')

    @property
    def end(self):
        return self.installed + self.life


@dataclass(frozen=True)
class Remedy:
    heater: Heater
    cost: float
    funds: float  # site-specific, not a shared treasury balance
    embodied_kg: float
    conversion: bool = False

    def __post_init__(self):
        _nonnegative(self.cost, self.funds, self.embodied_kg)
        if type(self.conversion) is not bool:
            raise ValueError('Specify conversion or replacement')


def enforce(catalogue, region, stock, orders, *, year, deadline, rule, priority, inspections,
            installers, exceptions=None, limit_kg_kwh_th=None, shutdown=False):
    """Inspect in priority order, then process eligible remedies in order of application.

    Unresolved operating breaches continue unless an explicit stop order is enforced.
    Natural end of life is a hard physical stop in this fixture, even under relief.
    """
    blockers = missing(catalogue, 'earth.heating-enforcement', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    if rule not in ('sales', 'retirement', 'performance') or type(shutdown) is not bool:
        raise ValueError('Unknown rule or shutdown instruction')
    if (rule == 'performance') != (limit_kg_kwh_th is not None):
        raise ValueError('Specify an intensity limit only for performance rules')
    if limit_kg_kwh_th is not None:
        _nonnegative(limit_kg_kwh_th)
    if any(type(v) is not int for v in (year, deadline, inspections, installers)) or min(inspections, installers) < 0:
        raise ValueError('Expected whole years and nonnegative inspection and installation slots')
    exceptions = {} if exceptions is None else exceptions
    priority = tuple(priority)
    if not stock or len(priority) != len(stock) or set(priority) != stock.keys():
        raise ValueError('Prioritise every registered heater exactly once')
    if not (orders.keys() | exceptions.keys()) <= stock.keys():
        raise ValueError('Unknown home')
    for start, end in exceptions.values():
        if type(start) is not int or type(end) is not int or start >= end:
            raise ValueError('Expected a dated, finite exception')

    def fails(heater):
        if rule != 'performance':
            return heater.restricted
        r = heater.reading
        return not r.served_kwh_th or r.operating_kg > limit_kg_kwh_th * r.served_kwh_th

    active = year >= deadline
    inspected = []
    status = {}
    for key in priority:
        old = stock[key]
        if old.installed > year:
            raise ValueError('Future heater in opening stock')
        if year >= old.end:
            status[key] = 'expired'
        elif not active or rule == 'sales':
            status[key] = 'not subject'
        elif key in exceptions and exceptions[key][0] <= year < exceptions[key][1]:
            status[key] = 'exempt'
        elif len(inspected) >= inspections:
            status[key] = 'unchecked'
        else:
            inspected.append(key)
            status[key] = 'breach' if fails(old) else 'pass'

    completed, deferred = {}, {}
    for key, work in orders.items():
        old, new = stock[key], work.heater
        if not isclose(old.reading.demand_kwh_th, new.reading.demand_kwh_th):
            raise ValueError('Match the same heating requirement before and after work')
        if work.conversion:
            if (new.installed, new.life) != (old.installed, old.life) or year >= old.end:
                raise ValueError('Conversion retains the original unexpired service life')
        elif new.installed != year:
            raise ValueError('Replacement must enter service this year')
        if status[key] not in ('expired', 'breach'):
            deferred[key] = 'no corrective order'
        elif active and rule != 'performance' and new.restricted:
            deferred[key] = 'restricted equipment'
        elif work.funds < work.cost:
            deferred[key] = 'funding'
        elif len(completed) >= installers:
            deferred[key] = 'installer'
        else:
            completed[key] = work

    homes = {}
    for key, old in stock.items():
        work = completed.get(key)
        current = work.heater if work else old
        result = status[key]
        if work:
            result = 'breach' if active and rule == 'performance' and fails(current) else 'pass'
        stopped = result == 'expired' or (result == 'breach' and shutdown)
        reading = current.reading if not stopped else Reading(old.reading.demand_kwh_th, 0, 0, 0)
        homes[key] = dict(initial=status[key], result=result, heater=current, stopped=stopped,
                          stranded_years=old.end - year if work and not work.conversion and year < old.end else 0,
                          unserved_kwh_th=reading.demand_kwh_th - reading.served_kwh_th,
                          input_kwh=reading.input_kwh, operating_kg=reading.operating_kg)
    return dict(blockers=[], homes=homes, inspected=tuple(inspected), completed=tuple(completed), deferred=deferred,
                cost=fsum(w.cost for w in completed.values()), embodied_kg=fsum(w.embodied_kg for w in completed.values()),
                operating_kg=fsum(h['operating_kg'] for h in homes.values()),
                unserved_kwh_th=fsum(h['unserved_kwh_th'] for h in homes.values()))
