"""4D.11a: first-year carbon charge and household retrofit package at fixed heating service."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Home:
    tonnes: float
    cash: float
    authorised: bool
    covered: float = 1  # share after exemptions
    collection: float = 1  # share of assessed charge paid this year
    channel: str | None = 'bank'

    def __post_init__(self):
        _nonnegative(self.tonnes, self.cash)
        if not 0 <= self.covered <= 1 or not 0 <= self.collection <= 1:
            raise ValueError('Expected coverage and collection fractions')
        if type(self.authorised) is not bool or self.channel not in ('bank', 'offline', None):
            raise ValueError('Expected explicit work authority and a known dividend route')


@dataclass(frozen=True)
class Work:
    after_tonnes: float
    cost: float
    grant: float
    fuel_saving: float

    def __post_init__(self):
        _nonnegative(self.after_tonnes, self.cost, self.grant, self.fuel_saving)
        if self.grant > self.cost:
            raise ValueError('Grant exceeds work cost')


def package(catalogue, region, homes, orders, *, slots, rate, dividend=None, outside_limit=0):
    """Screen an ordered programme. Outside funding is a ceiling, not automatic revenue."""
    _nonnegative(rate, outside_limit)
    if dividend is not None:
        _nonnegative(dividend)
    if not homes or not orders.keys() <= homes.keys() or type(slots) is not int or slots < 0:
        raise ValueError('Expected registered homes and whole nonnegative slots')
    blockers = missing(catalogue, 'earth.levy-collection', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    selected = {}
    deferred = {}
    for key, work in orders.items():
        home = homes[key]
        if not home.authorised:
            deferred[key] = 'authority'
        elif home.cash < work.cost - work.grant:
            deferred[key] = 'upfront cash'
        elif len(selected) >= slots:
            deferred[key] = 'crew'
        else:
            selected[key] = work

    tonnes = {k: selected[k].after_tonnes if k in selected else h.tonnes for k, h in homes.items()}
    covered = {k: t * homes[k].covered for k, t in tonnes.items()}
    assessed = {k: t * rate for k, t in covered.items()}
    paid = {k: charge * homes[k].collection for k, charge in assessed.items()}
    receipts = fsum(paid.values())
    grants = fsum(w.grant for w in selected.values())
    if dividend is None:
        dividend = max(0, receipts - grants) / len(homes)
        balance = min(0, receipts - grants)
    else:
        balance = receipts - grants - dividend * len(homes)
    shortfall = max(0, -balance)
    # The collection above supplies the ledger; never add a second set of receipts.
    blockers = missing(catalogue, 'earth.revenue-return', 'operate',
                       set(region) | {'earth.levy-ledger'}, 'region')
    if shortfall > outside_limit + 1e-9:
        blockers.append('outside funding')
    if blockers:
        return dict(blockers=blockers, required_outside=shortfall)

    accounts = {}
    for key, home in homes.items():
        work = selected.get(key)
        contribution = work.cost - work.grant if work else 0
        saving = work.fuel_saving if work else 0
        received = dividend if home.channel is not None else 0
        accounts[key] = dict(tonnes=tonnes[key], assessed=assessed[key], paid=paid[key],
                             arrears=assessed[key] - paid[key], contribution=contribution,
                             fuel_saving=saving, received=received, pending=dividend - received,
                             spending_change=paid[key] + contribution - saving - received)
    return dict(blockers=[], completed=tuple(selected), deferred=deferred, accounts=accounts,
                tonnes=fsum(tonnes.values()), covered_tonnes=fsum(covered.values()),
                assessed=fsum(assessed.values()), receipts=receipts, grants=grants,
                dividend=dividend, distributed=fsum(a['received'] for a in accounts.values()),
                reserved=fsum(a['pending'] for a in accounts.values()), outside=shortfall,
                surplus=max(0, balance), resource_cost=fsum(w.cost - w.fuel_saving for w in selected.values()))
