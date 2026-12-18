"""4D.11h: prepaid essential electricity, accessible enrolment and finite emergency supply."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from recovery import continuity
from storage import _nonnegative


@dataclass(frozen=True)
class Need:
    income: float
    cash: float  # available for electricity before this transfer
    basic_kwh: float  # per hour
    grid_kwh: tuple[float, ...] | None  # preallocated purchase limits; None means no account
    medical_kwh: float = 0  # additional continuous hourly requirement
    channel: str | None = 'online'
    payment_hour: int | None = 0  # None means unresolved after enrolment
    reachable: bool = True  # separate physical route for emergency provision

    def __post_init__(self):
        _nonnegative(self.income, self.cash, self.basic_kwh, self.medical_kwh)
        if not self.basic_kwh + self.medical_kwh or type(self.reachable) is not bool:
            raise ValueError('Expected positive hourly need and explicit physical access')
        if self.grid_kwh is not None:
            _nonnegative(*self.grid_kwh)
        if self.channel not in ('online', 'offline', None):
            raise ValueError('Expected an enrolment route or explicit exclusion')
        if self.payment_hour is not None and (type(self.payment_hour) is not int or self.payment_hour < 0):
            raise ValueError('Expected a nonnegative payment hour or an unresolved claim')


def protect(catalogue, region, homes, *, priority, prices, emergency_kwh, allowance, budget,
            slots, case_cost=0, cutoff=None, supplement=0, offline=True):
    """One cash award per eligible home. Reserve all entitlements before processing cases.

    Emergency supplies are separately provisioned and expire each hour. Dispatch to any
    reachable resident in the declared order, irrespective of income or enrolment.
    """
    priority = tuple(priority)
    if not homes or set(priority) != homes.keys() or len(priority) != len(homes):
        raise ValueError('Prioritise every resident once, including unregistered households')
    if type(slots) is not int or slots < 0 or type(offline) is not bool:
        raise ValueError('Expected whole case slots and explicit offline access')
    _nonnegative(allowance, supplement, budget, case_cost, *prices, *emergency_kwh)
    if cutoff is not None:
        _nonnegative(cutoff)
    horizon = len(prices)
    if not horizon or not all(prices) or len(emergency_kwh) != horizon or any(
            h.grid_kwh is not None and len(h.grid_kwh) != horizon for h in homes.values()):
        raise ValueError('Match all hours to positive prepaid prices')
    blockers = missing(catalogue, 'earth.benefit-delivery', 'operate', region, 'region')
    if (allowance or supplement) and 'earth.payment-access' not in region:
        blockers.append('earth.payment-access')
    if any(emergency_kwh) and 'earth.emergency-supply' not in region:
        blockers.append('earth.emergency-supply')
    if blockers:
        return dict(blockers=blockers)

    claims = {}
    processed = 0
    for key in priority:
        home = homes[key]
        eligible = cutoff is None or home.income <= cutoff
        award = allowance + (supplement if home.medical_kwh else 0) if eligible else 0
        paid = 0
        if not eligible:
            status = 'income'
        elif not award:
            status = 'no award'
        elif home.channel is None or (home.channel == 'offline' and not offline):
            status = 'no route'
        elif processed >= slots:
            status = 'queue'
        else:
            processed += 1
            if home.payment_hour is None or home.payment_hour >= horizon:
                status = 'pending'
            else:
                paid = award
                status = 'on time' if home.payment_hour == 0 else 'late'
        claims[key] = dict(eligible=eligible, status=status, award=award, paid=paid)
    promised = fsum(c['award'] for c in claims.values())
    administration = processed * case_cost
    if promised + administration > budget:
        return dict(blockers=['budget'], required=promised + administration)

    remaining = list(emergency_kwh)
    for key in priority:
        home, claim = homes[key], claims[key]
        cash = home.cash
        need = home.basic_kwh + home.medical_kwh
        hours = []
        for i, price in enumerate(prices):
            if i == home.payment_hour:
                cash += claim['paid']
            limit = home.grid_kwh[i] if home.grid_kwh is not None else 0
            available = min(limit, need)
            bought = min(available, cash / price)
            cash = max(0, cash - bought * price)
            direct = min(need - bought, remaining[i]) if home.reachable else 0
            remaining[i] -= direct
            served = bought + direct
            hours.append(dict(bought_kwh=bought, direct_kwh=direct, unmet_kwh=max(0, need - served),
                              supply_gap_before_direct=need - available, cash_gap_before_direct=available - bought,
                              medical_powered=served + 1e-9 >= home.medical_kwh,
                              complete=served + 1e-9 >= need))
        medical = None
        if home.medical_kwh:
            medical = continuity({}, {'power': tuple(r['medical_powered'] for r in hours)},
                                 routes=[('power',)], horizon_h=horizon, tolerated_h=0)
        claim.update(hours=hours, cash_left=cash, medical=medical, registered=home.grid_kwh is not None,
                     complete_hours=sum(r['complete'] for r in hours),
                     unmet_kwh=fsum(r['unmet_kwh'] for r in hours))
    paid = fsum(c['paid'] for c in claims.values())
    return dict(blockers=[], households=claims, promised=promised, paid=paid, reserved=promised - paid,
                administration=administration, uncommitted=budget - promised - administration,
                timely=fsum(c['paid'] for c in claims.values() if c['status'] == 'on time'),
                unused_emergency_kwh=tuple(remaining), direct_kwh=fsum(emergency_kwh) - fsum(remaining),
                medical_interrupted_hours=sum(c['medical']['interrupted_h'] for c in claims.values() if c['medical']),
                complete_hours=sum(c['complete_hours'] for c in claims.values()),
                unmet_kwh=fsum(c['unmet_kwh'] for c in claims.values()))
