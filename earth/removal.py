"""Illustrative CO₂ flows, shared storage and vintage-specific custody."""

from dataclasses import dataclass

from flexibility import _check_site
from storage import _nonnegative
from transition import storage_route


@dataclass(frozen=True)
class Inputs:
    power_mwh: float
    heat_mwh: float
    water_m3: float
    sorbent_kg: float


def extract(catalogue, site, *, nameplate_t, available, per_t, destination_t,
            fuel_t, supply_co2_per_t):
    """One contactor design. Reserved fuel demand returns to air in the same period."""
    _nonnegative(nameplate_t, destination_t, fuel_t, supply_co2_per_t,
                 *vars(available).values(), *vars(per_t).values())
    if not all(vars(per_t).values()):
        raise ValueError('This design requires all four inputs')
    limits = [getattr(available, k) / rate for k, rate in vars(per_t).items()]
    gross = min(nameplate_t, destination_t + fuel_t, *limits)
    if gross:
        _check_site(catalogue, 'earth.air-capture', site)
    fuel = min(fuel_t, gross)
    used = Inputs(**{k: gross * rate for k, rate in vars(per_t).items()})
    return dict(gross_t=gross, fuel_return_t=fuel, separated_t=gross - fuel,
                used=used, supply_t=gross * supply_co2_per_t)


@dataclass(frozen=True)
class Lot:
    project: str
    origin: str
    year: int
    pool: str
    retained_t: float
    verified_t: float
    supply_t: float

    def __post_init__(self):
        _nonnegative(self.retained_t, self.verified_t, self.supply_t)
        if (not self.project or not self.pool or not isinstance(self.year, int)
                or self.origin not in ('air', 'industrial', 'biogenic')
                or self.verified_t > self.retained_t):
            raise ValueError('Invalid storage identity or verification')

    @property
    def key(self):
        return self.project, self.origin, self.year, self.pool

    @property
    def eligible_t(self):
        # Biogenic additionality needs a separate land comparison.
        return max(0, self.verified_t - self.supply_t) if self.origin == 'air' else 0


def mineral(catalogue, site, *, project, origin, year, pool, capacity_t, reacted_t,
            retained_t, verified_t, contaminated, grinding_t, freight_t, monitoring_t):
    """Measured CO₂ only; all burdens expressed as incurred tonnes CO₂."""
    _check_site(catalogue, 'earth.mineral-binding', site)
    _nonnegative(capacity_t, reacted_t, grinding_t, freight_t, monitoring_t)
    if not retained_t <= reacted_t <= capacity_t or (contaminated and verified_t):
        raise ValueError('Inconsistent reaction or unsafe site certification')
    return Lot(project, origin, year, pool, retained_t, verified_t,
               grinding_t + freight_t + monitoring_t)


@dataclass(frozen=True)
class Stream:
    project: str
    origin: str
    separated_t: float
    loss_fraction: float
    verified_t: float
    supply_t: float


def hub(catalogue, site, streams, *, year, pool, transport_t, injection_t, remaining_t):
    """One period in priority order. Gas is already separated; no buffer or redispatch."""
    _nonnegative(transport_t, injection_t, remaining_t)
    rows = {}
    for stream in streams:
        route = storage_route(catalogue, site, separated_t=stream.separated_t,
                              transport_t=transport_t, loss_fraction=stream.loss_fraction,
                              injection_t=injection_t, remaining_t=remaining_t,
                              released_t=0, verified_t=stream.verified_t)
        lot = Lot(stream.project, stream.origin, year, pool, route['retained_t'],
                  stream.verified_t, stream.supply_t)
        if lot.key in rows:
            raise ValueError('Duplicate delivery')
        rows[lot.key] = route | dict(lot=lot, shortfall_t=stream.separated_t - lot.retained_t)
        transport_t -= route['shipped_t']
        injection_t -= route['injected_t']
        remaining_t = route['remaining_t']
    return dict(rows=rows, transport_t=transport_t, injection_t=injection_t, remaining_t=remaining_t)


class Registry:
    """One audited issuance per lot. Retiring a claim never ends custody."""
    def __init__(self):
        self.records = {}
        self.releases = {}
        self.year = None

    def _advance(self, year):
        if not isinstance(year, int) or (self.year is not None and year < self.year):
            raise ValueError('Events must be chronological')
        self.year = year

    def register(self, lot, owner, *, reserve, issue_t=0):
        _nonnegative(reserve, issue_t)
        if lot.key in self.records or not owner or issue_t > lot.eligible_t:
            raise ValueError('Duplicate, unassigned or unsupported claim')
        self._advance(lot.year)
        self.records[lot.key] = dict(lot=lot, owner=owner, reserve=reserve,
                                     retained_t=lot.retained_t, issued_t=issue_t,
                                     retired_t=0, replacement_t=0)

    def retire(self, key, year, tonnes):
        row = self.records[key]
        _nonnegative(tonnes)
        if row['retired_t'] + tonnes > row['issued_t'] - row['replacement_t']:
            raise ValueError('Insufficient backed claims')
        self._advance(year)
        row['retired_t'] += tonnes

    def transfer(self, key, year, successor):
        row = self.records[key]
        self._advance(year)
        row['owner'] = successor or None  # unresolved insolvency

    def release(self, key, year, event, tonnes, *, repair_cost=0):
        row = self.records[key]
        _nonnegative(tonnes, repair_cost)
        if not event or event in self.releases or tonnes > row['retained_t']:
            raise ValueError('Invalid or duplicate release')
        self._advance(year)
        row['retained_t'] -= tonnes
        lot = row['lot']
        # Conservative rule: deduct losses from verified stock before uncertain stock.
        backed = max(0, lot.eligible_t - (lot.retained_t - row['retained_t']))
        row['replacement_t'] = max(0, row['issued_t'] - backed)
        paid = min(repair_cost, row['reserve'])
        row['reserve'] -= paid
        self.releases[event] = dict(key=key, year=year, emitted_t=tonnes, owner=row['owner'],
                                    paid=paid, unfunded=repair_cost - paid)
        return self.releases[event]
