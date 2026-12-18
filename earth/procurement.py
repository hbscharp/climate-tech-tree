"""4D.11e: one bond ledger and an independent replay of annual steel purchases."""

from dataclasses import dataclass
from math import fsum

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Use:
    allocation: float
    drawn: float
    refinance: bool = False
    new_mw: float = 0
    baseline_new_mw: float = 0

    def __post_init__(self):
        _nonnegative(self.allocation, self.drawn, self.new_mw, self.baseline_new_mw)
        if type(self.refinance) is not bool or self.drawn > self.allocation:
            raise ValueError('Specify use and stay within the project allocation')
        if self.refinance and (self.new_mw or self.baseline_new_mw):
            raise ValueError('Existing assets are not new commissioning')
        if not self.drawn and self.new_mw:
            raise ValueError('Cannot attribute commissioning to undrawn proceeds')


def bond(catalogue, region, uses, *, principal, rate, years):
    """Annual fixed coupon and one redemption; uses are cumulative at the review date."""
    blockers = missing(catalogue, 'earth.bond-issue', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    _nonnegative(principal, rate)
    if not principal or type(years) is not int or years < 1 or not all(uses):
        raise ValueError('Expected positive debt and term, with named uses')
    allocated = fsum(u.allocation for u in uses.values())
    if allocated > principal:
        raise ValueError('Allocations exceed proceeds')
    refinancing = fsum(u.drawn for u in uses.values() if u.refinance)
    works = fsum(u.drawn for u in uses.values() if not u.refinance)
    coupon = principal * rate
    return dict(blockers=[], principal=principal, unallocated=principal - allocated,
                refinancing=refinancing, works=works, unspent=principal - refinancing - works,
                debt_service=[coupon] * (years - 1) + [coupon + principal],
                new_mw=fsum(u.new_mw for u in uses.values()),
                net_new_mw=fsum(u.new_mw - u.baseline_new_mw for u in uses.values()))


@dataclass(frozen=True)
class Bid:
    price_t: float
    indexed_share: float
    qualified: bool

    def __post_init__(self):
        _nonnegative(self.price_t)
        if not 0 <= self.indexed_share <= 1 or type(self.qualified) is not bool:
            raise ValueError('Expected index share and explicit qualification')

    def price(self, index):
        return self.price_t * (1 - self.indexed_share + self.indexed_share * index)


def award(catalogue, region, bids, *, years, minimum_t, ceiling_t, max_co2e_t, reference_index=1):
    """One lot, one winner. Freeze the evaluation scenario before actual deliveries."""
    blockers = missing(catalogue, 'earth.procurement', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    _nonnegative(minimum_t, ceiling_t, max_co2e_t, reference_index)
    if (type(years) is not int or years < 1 or not ceiling_t or minimum_t > ceiling_t
            or not reference_index or not all(bids)):
        raise ValueError('Expected named bids and consistent annual terms')
    prices = {k: v.price(reference_index) for k, v in bids.items() if v.qualified}
    if not prices:
        return dict(blockers=['no qualified bid'])
    supplier = min(prices, key=lambda k: (prices[k], k))
    return dict(blockers=[], supplier=supplier, bid=bids[supplier], evaluated=prices,
                years=years, minimum_t=minimum_t, ceiling_t=ceiling_t, max_co2e_t=max_co2e_t)


@dataclass(frozen=True)
class Delivery:
    reference: str
    supplier: str
    need_t: float
    index: float
    offered_t: float
    on_time: bool
    quality: bool
    co2e_t: float | None  # comparable lifecycle tonnes CO2e per tonne, None if unverified

    def __post_init__(self):
        _nonnegative(self.need_t, self.index, self.offered_t)
        if self.co2e_t is not None:
            _nonnegative(self.co2e_t)
        if not self.reference or not self.supplier or not self.index:
            raise ValueError('Expected named delivery, supplier and positive price index')
        if type(self.on_time) is not bool or type(self.quality) is not bool:
            raise ValueError('Require explicit timing and quality checks')


def review(contracts, histories):
    """One unique delivery record per lot per elapsed year. No backlog or substitution."""
    if not contracts or contracts.keys() != histories.keys() or len({len(h) for h in histories.values()}) != 1:
        raise ValueError('Review every lot over the same elapsed years')
    seen, records, by_supplier = set(), {}, {}
    remaining = 0
    for key, contract in contracts.items():
        history = histories[key]
        if contract['blockers'] or len(history) > contract['years']:
            raise ValueError('Expected an awarded contract within its term')
        supplier = contract['supplier']
        remaining += (contract['years'] - len(history)) * contract['minimum_t']
        records[key] = []
        for d in history:
            if d.reference in seen or d.supplier != supplier:
                raise ValueError('Duplicate delivery or wrong supplier')
            seen.add(d.reference)
            order = min(contract['ceiling_t'], max(d.need_t, contract['minimum_t']))
            if d.offered_t > order:
                raise ValueError('Report only quantities tendered against this order')
            if not d.on_time:
                status = 'late'
            elif not d.quality:
                status = 'quality'
            elif d.co2e_t is None:
                status = 'unverified'
            elif d.co2e_t > contract['max_co2e_t']:
                status = 'intensity'
            else:
                status = 'eligible'
            accepted = d.offered_t if status == 'eligible' else 0
            useful = min(accepted, d.need_t)
            price = contract['bid'].price(d.index)
            by_supplier[supplier] = by_supplier.get(supplier, 0) + accepted
            records[key].append(dict(status=status, ordered_t=order, accepted_t=accepted,
                                     rejected_t=d.offered_t - accepted, undelivered_t=order - d.offered_t,
                                     useful_t=useful, surplus_t=accepted - useful, unmet_t=d.need_t - useful,
                                     price_t=price, invoice=price * accepted,
                                     accepted_co2e=accepted * d.co2e_t if accepted else 0))
    rows = [row for history in records.values() for row in history]
    totals = {field: fsum(r[field] for r in rows) for field in
              ('ordered_t', 'accepted_t', 'rejected_t', 'undelivered_t', 'useful_t', 'surplus_t',
               'unmet_t', 'invoice', 'accepted_co2e')}
    total = totals['accepted_t']
    return dict(records=records, remaining_minimum_t=remaining, accepted_by_supplier=by_supplier,
                largest_share=max(by_supplier.values()) / total if total else None, **totals)
