"""Seasonal staple mass, verified redistribution and district food access fixtures."""

from dataclasses import dataclass

from flexibility import _check_site
from freight import _count, deliveries
from storage import _nonnegative


def harvest(catalogue, site, *, harvested_kg, seed_kg, feed_kg, fuel_kg, exports_kg,
            storage_loss, deposit_kg, distribution_loss):
    """One commodity. Set aside non-market uses before storage; deposit surviving stock."""
    _check_site(catalogue, 'earth.food-preservation', site)
    _nonnegative(harvested_kg, seed_kg, feed_kg, fuel_kg, exports_kg, storage_loss,
                 deposit_kg, distribution_loss)
    intake = harvested_kg - (seed_kg + feed_kg + fuel_kg + exports_kg)
    if intake < 0 or max(storage_loss, distribution_loss) > 1:
        raise ValueError('Invalid allocation or loss fraction')
    spoiled = intake * storage_loss
    dispatched = intake - spoiled - deposit_kg
    if dispatched < 0:
        raise ValueError('Reserve deposit exceeds surviving stock')
    lost = dispatched * distribution_loss
    return dict(seed_kg=seed_kg, feed_kg=feed_kg, fuel_kg=fuel_kg, exports_kg=exports_kg,
                storage_loss_kg=spoiled, deposit_kg=deposit_kg, distribution_loss_kg=lost,
                delivered_kg=dispatched - lost)


def redistribute(catalogue, site, manifest, departure, *, surplus_kg, rejected_kg, unit_kg,
                 deadline, chilled):
    """One inspected surplus lot. Quarantine failed receipts; never recycle them implicitly."""
    _check_site(catalogue, 'earth.food-redistribution', site)
    _count(surplus_kg, rejected_kg)
    trip = deliveries(manifest, departure, unit_kg=unit_kg, deadline=deadline, chilled=chilled)
    units = trip['units']
    if rejected_kg + sum(units.values()) * unit_kg > surplus_kg:
        raise ValueError('Manifest exceeds inspected surplus')
    donated = units['accepted'] * unit_kg
    held = (units['late'] + units['unverified']) * unit_kg
    return dict(donated_kg=donated, held_kg=held, rejected_kg=rejected_kg,
                unassigned_kg=surplus_kg - rejected_kg - donated - held)


def rotate(lots, *, day, request_kg, route_kg, authorised, deposit_kg=0, expiry=None):
    """One local commodity. Keys are exclusive expiry days. Restock after dispatch."""
    _count(day, *lots.keys())
    _nonnegative(request_kg, route_kg, deposit_kg, *lots.values())
    if not isinstance(authorised, bool):
        raise ValueError('Expected a release decision')
    if deposit_kg and (type(expiry) is not int or expiry <= day):
        raise ValueError('Missing or expired replenishment')
    target = min(request_kg, route_kg) if authorised else 0
    expired = released = 0
    closing = {}
    for end, kg in sorted(lots.items()):
        if end <= day:
            expired += kg
            continue
        used = min(kg, target - released)
        released += used
        if kg > used:
            closing[end] = kg - used
    if deposit_kg:
        closing[expiry] = closing.get(expiry, 0) + deposit_kg
    return dict(expired_kg=expired, released_kg=released, unmet_kg=request_kg - released,
                closing_kg=closing)


@dataclass(frozen=True)
class Portion:
    price: int
    energy: int
    protein: int
    micronutrient: int

    def __post_init__(self):
        _count(self.price, self.energy, self.protein, self.micronutrient)


@dataclass(frozen=True)
class Order:
    days: int
    basket: dict  # Portions bought per day, including kitchen waste.
    waste: dict
    cash: int
    support: int
    preparation: int  # Daily non-food costs, paid from cash only.
    reachable: bool


def access(foods, stock, orders):
    """Allocate whole proposed daily baskets in request order, not an optimal diet."""
    if stock.keys() != foods.keys():
        raise ValueError('Expected one inventory per food')
    _count(*stock.values())
    remaining = stock.copy()
    results = {}
    for name, order in orders.items():
        basket, waste = order.basket, order.waste
        _count(order.days, order.cash, order.support, order.preparation, *basket.values(), *waste.values())
        if (not isinstance(order.reachable, bool) or not basket or not all(basket.values())
                or not waste.keys() <= basket.keys() <= foods.keys()
                or any(q > basket[k] for k, q in waste.items())):
            raise ValueError('Invalid basket, kitchen waste or route')
        price = sum(foods[k].price * q for k, q in basket.items())
        cost = price + order.preparation
        affordable = order.days
        if cost:
            affordable = min(affordable, (order.cash + order.support) // cost)
        if order.preparation:
            affordable = min(affordable, order.cash // order.preparation)
        available = min(remaining[k] // q for k, q in basket.items()) if order.reachable else 0
        bought = min(affordable, available)
        for k, q in basket.items():
            remaining[k] -= bought * q
        scores = {metric: sum(getattr(foods[k], metric) * (q - waste.get(k, 0))
                              for k, q in basket.items())
                  for metric in ('energy', 'protein', 'micronutrient')}
        # Illustrative points per daily target, not nutritional reference values.
        adequate = bought if min(scores.values()) >= 100 else 0
        subsidy = min(order.support, bought * price)
        results[name] = dict(purchased_days=bought, adequate_days=adequate, daily_scores=scores,
                             unmet_days=order.days - adequate, support_used=subsidy,
                             cash_spent=bought * cost - subsidy,
                             waste_portions={k: bought * q for k, q in waste.items()})
    return dict(households=results, remaining=remaining)
