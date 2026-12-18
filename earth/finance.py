"""4D.11d: commit a development portfolio, then settle one common maturity in local credits."""

from dataclasses import dataclass
from math import fsum, isclose

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Offer:
    instrument: str
    amount: float  # local funding gap at origination, not total project cost
    rate: float = 0  # simple annual interest
    foreign: bool = False
    share: float = 0  # guaranteed share of unpaid principal

    def __post_init__(self):
        _nonnegative(self.amount, self.rate, self.share)
        if self.instrument not in ('investment', 'grant', 'loan', 'guarantee') or not self.amount:
            raise ValueError('Expected an instrument and positive funding gap')
        if type(self.foreign) is not bool or self.share > 1 or (self.share > 0) != (self.instrument == 'guarantee'):
            raise ValueError('Only a guarantee takes a positive loss share up to one')
        if self.instrument in ('investment', 'grant') and (self.rate or self.foreign):
            raise ValueError('Non-debt instruments have no loan terms')


@dataclass(frozen=True)
class Outcome:
    drawn: bool
    functioning: bool
    without_support: bool  # functioning under the matched alternative
    available: float = 0  # borrower cash after operations, in local credits at maturity

    def __post_init__(self):
        _nonnegative(self.available)
        if not all(type(v) is bool for v in (self.drawn, self.functioning, self.without_support)):
            raise ValueError('Supply explicit draw, delivery and baseline records')


def commit(catalogue, region, offers, *, capital, guarantee_limit, private_limit, years=1):
    """Screen the whole package before exposing any new funding to a project queue."""
    _nonnegative(capital, guarantee_limit, private_limit)
    if not offers or not all(offers) or type(years) is not int or years < 1:
        raise ValueError('Expected named projects and a positive whole term')
    blockers = missing(catalogue, 'earth.development-funding', 'operate', region, 'region')
    kinds = {o.instrument for o in offers.values()}
    for kind, authority in [('loan', 'earth.public-finance'), ('guarantee', 'earth.credit-guarantee')]:
        if kind in kinds and authority not in region:
            blockers.append(authority)
    cash = fsum(o.amount for o in offers.values() if o.instrument != 'guarantee')
    private = fsum(o.amount for o in offers.values() if o.instrument == 'guarantee')
    exposure = fsum(o.amount * o.share for o in offers.values())
    if cash > capital:
        blockers.append('public cash')
    if private > private_limit:
        blockers.append('private lending')
    if exposure > guarantee_limit:
        blockers.append('guarantee authority')
    return dict(blockers=blockers, offers=dict(offers), years=years, capital=capital,
                cash_required=cash, private_required=private, exposure=exposure,
                approved={} if blockers else {k: o.amount for k, o in offers.items()})


def settle(plan, outcomes, *, fx_ratio=1, neighbours=None):
    """One bullet payment. FX ratio = closing / opening local price of foreign currency."""
    _nonnegative(fx_ratio)
    if not fx_ratio or plan['blockers'] or outcomes.keys() != plan['approved'].keys():
        raise ValueError('Require a positive exchange ratio and one outcome per approved project')
    rows = {}
    for key, outcome in outcomes.items():
        offer = plan['offers'][key]
        amount = offer.amount if outcome.drawn else 0
        debt = offer.instrument in ('loan', 'guarantee')
        if outcome.available and not (amount and debt):
            raise ValueError('Only drawn debt takes repayment cash')
        principal = amount * (fx_ratio if offer.foreign else 1) if debt else 0
        interest = principal * offer.rate * plan['years']
        due = principal + interest
        if outcome.available >= due or isclose(outcome.available, due, rel_tol=1e-12):
            paid_interest, paid_principal = interest, principal
        else:
            paid_interest = min(interest, outcome.available)
            paid_principal = outcome.available - paid_interest
        loss = principal - paid_principal
        # Guarantee is capped in local currency at origination, even for foreign loans.
        call = min(loss, amount) * offer.share
        rows[key] = dict(instrument=offer.instrument, drawn=amount, functioning=outcome.functioning,
                         due=due, paid=paid_interest + paid_principal,
                         unpaid_interest=interest - paid_interest, principal_loss=loss, call=call)

    def drawn(kind):
        return fsum(r['drawn'] for r in rows.values() if r['instrument'] == kind)

    grants, investment, loans = map(drawn, ('grant', 'investment', 'loan'))
    # Simultaneous calls arrive before public loan repayments. Share scarce cash pro rata.
    liquid = max(0, plan['capital'] - grants - investment - loans)
    calls = fsum(r['call'] for r in rows.values())
    fraction = min(1, liquid / calls) if calls else 0
    for row in rows.values():
        row['payout'] = row['call'] * fraction
        row['unpaid_call'] = row['call'] - row['payout']
    public = [r for r in rows.values() if r['instrument'] == 'loan']
    private = [r for r in rows.values() if r['instrument'] == 'guarantee']
    received = fsum(r['paid'] for r in public)
    payouts = min(calls, liquid)
    # Unfunded neighbours can lose a shared installer slot even when every funded job succeeds.
    neighbours = {} if neighbours is None else neighbours
    if outcomes.keys() & neighbours.keys() or any(o.drawn or o.available for o in neighbours.values()):
        raise ValueError('Neighbours must be distinct and outside the funding portfolio')
    district = {**outcomes, **neighbours}
    functioning = {k for k, o in district.items() if o.functioning}
    baseline = {k for k, o in district.items() if o.without_support}
    return dict(projects=rows, grants=grants, investment=investment, public_loans=loans,
                private_loans=drawn('guarantee'), public_repayments=received,
                public_principal_loss=fsum(r['principal_loss'] for r in public),
                private_principal_gap=fsum(r['principal_loss'] - r['payout'] for r in private),
                calls=calls, payouts=payouts, unpaid_calls=calls - payouts,
                closing_cash=liquid - payouts + received,
                defaults={k for k, r in rows.items() if r['principal_loss'] or r['unpaid_interest']},
                functioning=functioning, net_change=len(functioning) - len(baseline),
                additional=functioning - baseline, displaced=baseline - functioning)
