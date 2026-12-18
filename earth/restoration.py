"""E3: seasonal restoration work and independent, repeated field observations."""

from dataclasses import dataclass
from math import isfinite

from habitat import missing_field_team
from pilot import missing_by_scope


@dataclass(frozen=True)
class Site:
    habitat: str  # native reference, not current land cover
    area_ha: float
    access_agreed: bool
    seed_source: bool
    unresolved: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.habitat or not isfinite(self.area_ha) or self.area_ha <= 0:
            raise ValueError('Expected a reference habitat and positive area')
        if type(self.access_agreed) is not bool or type(self.seed_source) is not bool:
            raise ValueError('Confirm access and seed availability explicitly')


@dataclass(frozen=True)
class Work:
    cost: float
    field_days: int
    plants: int = 0
    stock_kind: str | None = None

    def __post_init__(self):
        if not isfinite(self.cost) or self.cost < 0 or type(self.field_days) is not int or self.field_days <= 0:
            raise ValueError('Invalid cost or field days')
        if type(self.plants) is not int or self.plants < 0 or bool(self.plants) != bool(self.stock_kind):
            raise ValueError('Specify native stock only for a positive planting count')


def restore(catalogue, available, sites, proposals, *, funds, field_days, stock, aftercare=()):
    """One season, one proposal per parcel. Stock is qualified locally by reference habitat."""
    if not isfinite(funds) or funds < 0 or type(field_days) is not int or field_days < 0:
        raise ValueError('Invalid available resources')
    stock = dict(stock)
    if any(type(n) is not int or n < 0 for n in stock.values()):
        raise ValueError('Expected whole nonnegative nursery stocks')
    aftercare = set(aftercare)
    if not (aftercare | proposals.keys()) <= sites.keys():
        raise ValueError('Unknown restoration site')
    staff = missing_field_team(catalogue, 'earth.regeneration', available)
    treated = {}
    status = {}
    for key, job in proposals.items():
        site = sites[key]
        scope = {'site': available.get('site', {}).get(key, ()), 'region': available.get('region', ())}
        gates = missing_by_scope(catalogue, 'earth.regeneration', 'operate', scope) + staff
        if job.plants:
            gates += missing_by_scope(catalogue, 'earth.native-restoration', 'start', scope)
        if not site.access_agreed:
            status[key] = 'access unresolved'
        elif gates:
            status[key] = 'missing: ' + ', '.join(sorted(set(gates)))
        elif site.unresolved:
            status[key] = 'address first: ' + ', '.join(site.unresolved)
        elif job.plants and job.stock_kind != site.habitat:
            status[key] = 'incompatible reference habitat'
        elif not job.plants and key not in aftercare and not site.seed_source:
            status[key] = 'no natural seed source'
        elif job.plants > stock.get(site.habitat, 0):
            status[key] = 'insufficient native stock'
        elif job.cost > funds or job.field_days > field_days:
            status[key] = 'insufficient resources'
        else:
            funds -= job.cost
            field_days -= job.field_days
            if job.plants:
                stock[site.habitat] -= job.plants
            treated[key] = job.plants
            status[key] = 'planting' if job.plants else 'aftercare' if key in aftercare else 'regeneration'
    return dict(status=status, planted=treated, treated_ha=sum(sites[k].area_ha for k in treated),
                funds=funds, field_days=field_days, stock=stock)


@dataclass(frozen=True)
class Survey:
    year: int
    habitat: str
    native_share: float | None
    recruits_per_ha: float | None
    infiltration_mm_h: float | None
    survivors: int | None = None

    def __post_init__(self):
        if type(self.year) is not int or not self.habitat:
            raise ValueError('Expected a dated habitat survey')
        if self.native_share is not None and not 0 <= self.native_share <= 1:
            raise ValueError('Invalid native fraction')
        for value in (self.recruits_per_ha, self.infiltration_mm_h):
            if value is not None and (not isfinite(value) or value < 0):
                raise ValueError('Invalid recruitment or infiltration')
        if self.survivors is not None and (type(self.survivors) is not int or self.survivors < 0):
            raise ValueError('Expected a whole nonnegative survivor count')


def compare(opening, rounds, reference, *, planted):
    """One marked planting cohort; natural recruits never enter its survival numerator."""
    if type(planted) is not int or planted < 0 or opening.survivors is not None:
        raise ValueError('Expected a pre-treatment baseline and a nonnegative cohort')
    previous = opening
    remaining = planted
    survival = {}
    for survey in rounds:
        if survey.year <= previous.year or survey.habitat != opening.habitat:
            raise ValueError('Expected successive surveys of the same habitat')
        if survey.survivors is not None:
            if not planted or survey.survivors > remaining:
                raise ValueError('Survivors must belong to the original planted cohort')
            remaining = survey.survivors
        survival[survey.year] = None if survey.survivors is None else remaining / planted
        previous = survey
    if not survival or reference.year != previous.year or reference.habitat != opening.habitat:
        raise ValueError('Match the reference to the final survey year and habitat')

    def difference(a, b):
        return None if a is None or b is None else a - b

    result = {'survival': survival}
    for metric in ('native_share', 'recruits_per_ha', 'infiltration_mm_h'):
        value = getattr(previous, metric)
        result[metric] = dict(observed=value, change=difference(value, getattr(opening, metric)),
                              reference_gap=difference(getattr(reference, metric), value))
    return result
