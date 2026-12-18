"""4D.10h: annual fellowship renewals, urgent modelling and independent method checks."""

from dataclasses import dataclass

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Cohort:
    # Each incumbent supervises one distinct student. A lapse ends this placement.
    fellows: frozenset[str]
    years: int = 0
    graduates: frozenset[str] = frozenset()  # indexed by supervisor

    def __post_init__(self):
        if type(self.years) is not int or self.years < 0 or not self.graduates <= self.fellows:
            raise ValueError('Invalid cohort history')
        if self.graduates and self.years < 2:
            raise ValueError('Training requires two funded years')


def renew(catalogue, region, cohort, *, retain, passed, requests, base_slots, extra_slots,
          budget, fellowship_cost, slot_cost):
    """One annual allocation. Supplied base slots exclude this discretionary budget."""
    _nonnegative(budget, fellowship_cost, slot_cost)
    if any(type(n) is not int or n < 0 for n in (base_slots, extra_slots)):
        raise ValueError('Expected whole nonnegative modelling slots')
    if len(requests) != len(set(requests)):
        raise ValueError('Duplicate request')
    retain = frozenset(retain)
    passed = frozenset(passed)
    if not retain <= cohort.fellows:
        raise ValueError('Renewals cannot rehire departed staff')
    if not passed <= retain - cohort.graduates or (passed and cohort.years < 1):
        raise ValueError('Expected a new assessment pass after two consecutive funded years')
    blockers = missing(catalogue, 'earth.open-research', 'start', region, 'region') if retain else []
    cost = len(retain) * fellowship_cost + extra_slots * slot_cost
    if cost > budget:
        blockers.append('budget')
    if blockers:
        return dict(blockers=blockers)
    next_cohort = Cohort(retain, cohort.years + 1 if retain else 0,
                         (cohort.graduates & retain) | passed)
    capacity = base_slots + extra_slots
    return dict(blockers=[], cohort=next_cohort, departed=cohort.fellows - retain,
                completed=passed, cost=cost, remaining=budget - cost,
                served=requests[:capacity], unfilled=requests[capacity:])


@dataclass(frozen=True)
class Check:
    author: str
    reviewer: str
    domain: str
    verified: bool

    def __post_init__(self):
        if not self.author or not self.reviewer or not self.domain or type(self.verified) is not bool:
            raise ValueError('Expected named teams, tested domain and check outcome')
        if self.author == self.reviewer:
            raise ValueError('Require an independent reviewer')


def review(catalogue, region, checks, uses):
    """Audit a supplied archive, including previous grants. Uses are (method, team, domain)."""
    blockers = missing(catalogue, 'earth.method-check', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    verified = {key: check.domain for key, check in checks.items() if check.verified}
    reused = set()
    for key, team, domain in uses:
        if key not in checks or not team:
            raise ValueError('Expected a recorded method and named user')
        if key in verified and verified[key] == domain and team != checks[key].author:
            reused.add(key)
    return dict(blockers=[], verified=verified, reused=reused)
