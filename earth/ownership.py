"""4D.11g: finance one project, then distribute one period of metered sales."""

from dataclasses import dataclass
from math import fsum, isclose

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Participant:
    kind: str  # household, municipality or external investor
    cash: float  # available for this subscription and subsequent capital call
    request: float = 0
    eligible: bool = True

    def __post_init__(self):
        _nonnegative(self.cash, self.request)
        if self.kind not in ('household', 'municipality', 'external') or type(self.eligible) is not bool:
            raise ValueError('Specify participant type and entry eligibility')


def form(catalogue, region, participants, *, capital, minimum, overrun=0):
    """Screen an all-equity proposal. No forced subscriptions or silent backstops."""
    _nonnegative(capital, minimum, overrun)
    if not capital or not all(participants) or not any(p.kind == 'household' for p in participants.values()):
        raise ValueError('Expected positive capital and a named resident population')
    blockers = missing(catalogue, 'earth.ownership-review', 'operate', region, 'region')
    if any(p.kind == 'household' and p.request for p in participants.values()):
        for gate in ('earth.community-finance', 'earth.community-governance'):
            if gate not in region:
                blockers.append(gate)
    if blockers:
        return dict(blockers=blockers)
    excluded, accepted = {}, {}
    for key, p in participants.items():
        if not p.request:
            continue
        if not p.eligible:
            excluded[key] = 'eligibility'
        elif p.kind == 'household' and p.request < minimum:
            excluded[key] = 'minimum'
        elif p.cash < p.request:
            excluded[key] = 'cash'
        else:
            accepted[key] = p.request
    total = fsum(accepted.values())
    if not isclose(total, capital, rel_tol=1e-12):
        return dict(blockers=['underfunded' if total < capital else 'oversubscribed'],
                    excluded=excluded, capital_gap=capital - total)
    shares = {k: accepted.get(k, 0) / total for k in participants}
    calls = {k: share * overrun for k, share in shares.items()}
    shortfalls = {k: p.request + calls[k] - p.cash for k, p in participants.items()
                  if k in accepted and p.request + calls[k] > p.cash}
    return dict(blockers=['overrun'] if shortfalls else [], participants=dict(participants),
                excluded=excluded, shares=shares, calls=calls, shortfalls=shortfalls,
                members={k for k in accepted if participants[k].kind == 'household'})


def distribute(plan, *, delivered_kwh, price_kwh, operating_cost, reserve_target,
               benefit_share=0, ballots=None, tariff_accounts=None):
    """A standing fund or a proposal needing a majority of all eligible resident votes.

    Ballot keys are voting rights, not capital weights. None within the roll means abstention.
    """
    if plan['blockers']:
        raise ValueError('Resolve funding before distribution')
    _nonnegative(delivered_kwh, price_kwh, operating_cost, reserve_target)
    if not 0 <= benefit_share <= 1:
        raise ValueError('Invalid community fund fraction')
    people = plan['participants']
    homes = {k for k, p in people.items() if p.kind == 'household'}
    if tariff_accounts is not None and tariff_accounts.keys() != homes:
        raise ValueError('Match every resident, including non-members, to one tariff account')
    approved = True
    if ballots is not None:
        if (not ballots or not ballots.keys() <= homes or
                any(v is not None and type(v) is not bool for v in ballots.values())):
            raise ValueError('Expected a resident voting roll and explicit votes or abstentions')
        approved = sum(v is True for v in ballots.values()) * 2 > len(ballots)
    sales = delivered_kwh * price_kwh
    available = max(0, sales - operating_cost)
    reserve = min(available, reserve_target)
    surplus = available - reserve
    fund = surplus * benefit_share if approved else 0
    accounts = {}
    for key, p in people.items():
        dividend = (surplus - fund) * plan['shares'][key]
        benefit = fund / len(homes) if key in homes else 0
        row = dict(dividend=dividend, benefit=benefit, received=dividend + benefit,
                   vote_right=ballots is not None and key in ballots, call=plan['calls'][key])
        if tariff_accounts is not None and key in homes:
            meter = tariff_accounts[key]
            row.update(bill=meter['bill'], unserved_kwh=meter['unserved_kwh'],
                       outage_hours=meter['outage_hours'], bill_less_income=meter['bill'] - row['received'])
        accounts[key] = row
    household_income = fsum(accounts[k]['received'] for k in homes)
    municipal = fsum(accounts[k]['dividend'] for k, p in people.items() if p.kind == 'municipality')
    external = fsum(accounts[k]['dividend'] for k, p in people.items() if p.kind == 'external')
    return dict(accounts=accounts, sales=sales, operating_gap=max(0, operating_cost - sales),
                reserved=reserve, reserve_gap=reserve_target - reserve, distributable=surplus,
                fund=fund, approved=approved, household_income=household_income, municipal=municipal,
                local_income=household_income + municipal, external_income=external)
