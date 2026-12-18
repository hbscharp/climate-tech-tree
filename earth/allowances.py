"""4D.11b: annual settlement of one regional CO2 scheme, one source per account."""

from dataclasses import dataclass
from math import fsum

from emissions import inventory
from pilot import missing
from storage import _nonnegative


def _units(*quantities):
    if any(type(q) is not int or q < 0 for q in quantities):
        raise ValueError('Expected whole nonnegative allowances')


@dataclass(frozen=True)
class Allocation:
    free: int = 0
    auctioned: int = 0
    retire: int = 0  # additional cancellation after mandatory surrender

    def __post_init__(self):
        _units(self.free, self.auctioned, self.retire)


@dataclass(frozen=True)
class Trade:
    reference: str
    seller: str
    buyer: str
    units: int
    price: float

    def __post_init__(self):
        _units(self.units)
        _nonnegative(self.price)
        if not self.reference or not self.units or self.seller == self.buyer:
            raise ValueError('Expected a named transfer between distinct accounts')


def settle(catalogue, region, sources, allocations, *, year, vintage, cap, auction_price,
           trades=(), banking=True, previous=None):
    """Replay executed trades, not bids. Only new awards count against this year's cap."""
    blockers = missing(catalogue, 'earth.allowance-registry', 'operate', region, 'region')
    if blockers:
        return dict(blockers=blockers)
    _units(cap)
    _nonnegative(auction_price)
    if type(banking) is not bool:
        raise ValueError('Specify whether unused units may carry forward')
    sources = tuple(sources)
    record = inventory(year, vintage, sources)
    area = sources[0].region
    if record['gaps'] or any(s.region != area or s.gas != 'CO2' or s.verified_removal for s in sources):
        raise ValueError('Require complete direct CO2 observations in one region, without offsets')
    if any(isinstance(s.tonnes, bool) or s.tonnes != int(s.tonnes) for s in sources):
        raise ValueError('This fixture requires whole measured tonnes; do not round away emissions')
    tonnes = {s.key: int(s.tonnes) for s in sources}
    if tonnes.keys() != allocations.keys():
        raise ValueError('Record an allocation, including zero, for every covered source')
    prior = {}
    if previous is not None:
        if (previous['blockers'] or previous['year'] != year - 1 or previous['area'] != area
                or previous['accounts'].keys() != tonnes.keys()):
            raise ValueError('Use the preceding settlement for the same region and accounts')
        prior = previous['accounts']

    free = sum(a.free for a in allocations.values())
    auctioned = sum(a.auctioned for a in allocations.values())
    if free + auctioned > cap:
        raise ValueError('Free and auctioned awards exceed the issuance cap')
    opening = {k: prior[k]['bank'] if prior else 0 for k in tonnes}
    holdings = {k: opening[k] + a.free + a.auctioned for k, a in allocations.items()}
    private = {k: [] for k in tonnes}
    references = set()
    for trade in trades:
        if trade.reference in references or trade.seller not in holdings or trade.buyer not in holdings:
            raise ValueError('Duplicate transfer or unknown account')
        if trade.units > holdings[trade.seller]:
            raise ValueError('Seller cannot borrow against later receipts')
        references.add(trade.reference)
        holdings[trade.seller] -= trade.units
        holdings[trade.buyer] += trade.units
        payment = trade.units * trade.price
        private[trade.seller].append(-payment)
        private[trade.buyer].append(payment)

    accounts = {}
    for key, award in allocations.items():
        overdue = prior[key]['shortfall'] if prior else 0
        due = overdue + tonnes[key]
        surrendered = min(due, holdings[key])
        unused = holdings[key] - surrendered - award.retire
        if unused < 0:
            raise ValueError('Cannot retire allowances already sold or needed for surrender')
        accounts[key] = dict(opening=opening[key], free=award.free, auctioned=award.auctioned,
                             net_bought=holdings[key] - opening[key] - award.free - award.auctioned,
                             cash_cost=award.auctioned * auction_price + fsum(private[key]),
                             tonnes=tonnes[key], overdue=overdue, surrendered=surrendered,
                             shortfall=due - surrendered, retired=award.retire,
                             bank=unused if banking else 0, expired=0 if banking else unused)
    totals = {field: sum(row[field] for row in accounts.values()) for field in
              ('opening', 'surrendered', 'shortfall', 'retired', 'bank', 'expired')}
    return dict(blockers=[], year=year, area=area, inventory=record, accounts=accounts,
                tonnes=record['gross_t']['CO2'], issued=free + auctioned, unissued=cap - free - auctioned,
                auction_revenue=auctioned * auction_price, **totals)
