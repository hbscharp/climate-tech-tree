"""4D.11i: allocate rental work, then follow the building and its original tenant separately."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Period:
    rent: float
    bill: float
    energy_kwh: float
    operating_kg: float
    uncomfortable_h: int  # occupied hours outside the agreed comfort band

    def __post_init__(self):
        _nonnegative(*vars(self).values())
        if type(self.uncomfortable_h) is not int:
            raise ValueError('Expected whole occupied hours')

    @property
    def housing(self):
        return self.rent + self.bill


@dataclass(frozen=True)
class Application:
    before: Period
    tenant_budget: float  # available for rent and energy per period
    cost: float
    owner_cash: float
    grant: float
    advance: float  # interest-free principal, repayable on sale
    owner_approved: bool
    tenant_agreed: bool

    def __post_init__(self):
        _nonnegative(self.tenant_budget, self.cost, self.owner_cash, self.grant, self.advance)
        if not self.cost or self.grant + self.advance > self.cost:
            raise ValueError('Support cannot exceed a positive work cost')
        if type(self.owner_approved) is not bool or type(self.tenant_agreed) is not bool:
            raise ValueError('Record owner authority and tenant agreement separately')


@dataclass(frozen=True)
class FollowUp:
    property_after: Period
    passed: bool
    stayed: bool
    moved_to: Period | None = None  # missing follow-up is not a zero-cost home
    sale_cash: float | None = None  # None means unsold; zero is a sale with no recoverable cash

    def __post_init__(self):
        if type(self.passed) is not bool or type(self.stayed) is not bool:
            raise ValueError('Expected inspection and original occupancy outcomes')
        if self.stayed and self.moved_to is not None:
            raise ValueError('The same household cannot occupy both homes')
        if self.sale_cash is not None:
            _nonnegative(self.sale_cash)


def schedule(catalogue, region, applications, *, priority, crews, inspections,
             grant_budget, advance_budget, rent_cap=None):
    """Reserve one work and inspection slot per accepted dwelling, before seeing outcomes."""
    blockers = missing(catalogue, 'earth.rental-programme', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    _nonnegative(grant_budget, advance_budget)
    if rent_cap is not None:
        _nonnegative(rent_cap)
    if any(type(n) is not int or n < 0 for n in (crews, inspections)):
        raise ValueError('Expected whole nonnegative delivery slots')
    priority = tuple(priority)
    if not applications or len(priority) != len(applications) or set(priority) != applications.keys():
        raise ValueError('Prioritise each dwelling once')
    selected, deferred = {}, {}
    for key in priority:
        app = applications[key]
        if not app.owner_approved:
            deferred[key] = 'owner authority'
        elif not app.tenant_agreed:
            deferred[key] = 'tenant agreement'
        elif app.owner_cash < app.cost - app.grant - app.advance:
            deferred[key] = 'owner cash'
        elif app.grant > grant_budget:
            deferred[key] = 'grant budget'
        elif app.advance > advance_budget:
            deferred[key] = 'credit limit'
        elif len(selected) >= crews:
            deferred[key] = 'crew'
        elif len(selected) >= inspections:
            deferred[key] = 'inspection'
        else:
            selected[key] = app
            grant_budget -= app.grant
            advance_budget -= app.advance
    return dict(blockers=[], selected=selected, deferred=deferred, rent_cap=rent_cap,
                grants_left=grant_budget, credit_left=advance_budget)


def review(plan, results):
    """Review installed orders over a matched period. A failed test still consumes resources."""
    if plan['blockers'] or plan['selected'].keys() != results.keys():
        raise ValueError('Require a follow-up for each and only each funded job')
    rows = {}
    for key, app in plan['selected'].items():
        outcome = results[key]
        old, building = app.before, outcome.property_after
        resident = building if outcome.stayed else outcome.moved_to
        increase = building.rent - old.rent
        cap = plan['rent_cap']
        due = app.advance if outcome.sale_cash is not None else 0
        recovered = min(due, outcome.sale_cash) if due else 0
        rows[key] = dict(passed=outcome.passed, stayed=outcome.stayed,
                         owner_contribution=app.cost - app.grant - app.advance,
                         grant=app.grant, advance=app.advance, recovered=recovered,
                         not_yet_due=app.advance - due, overdue=due - recovered,
                         rent_increase=increase, excess_rent=max(0, increase - cap) if cap is not None else 0,
                         bill_saving=old.bill - building.bill, energy_saved_kwh=old.energy_kwh - building.energy_kwh,
                         operating_kg_saved=old.operating_kg - building.operating_kg,
                         housing_before=old.housing, housing_after=resident.housing if resident else None,
                         tenant_change=resident.housing - old.housing if resident else None,
                         arrears_before=max(0, old.housing - app.tenant_budget),
                         arrears_after=max(0, resident.housing - app.tenant_budget) if resident else None,
                         comfort_hours_gained=old.uncomfortable_h - resident.uncomfortable_h if resident else None)
    totals = {name: fsum(row[name] for row in rows.values()) for name in
              ('owner_contribution', 'grant', 'advance', 'recovered', 'not_yet_due', 'overdue',
               'energy_saved_kwh', 'operating_kg_saved')}
    return dict(homes=rows, installed=len(rows), passed=sum(r['passed'] for r in rows.values()),
                retained=sum(r['stayed'] for r in rows.values()),
                unknown={k for k, r in rows.items() if r['housing_after'] is None},
                breaches={k for k, r in rows.items() if r['excess_rent']}, **totals)
