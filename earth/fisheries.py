"""E7: one small-scale fishing household, a nursery and a receiving ground."""

from dataclasses import dataclass, replace

from food import access
from freight import _count
from habitat import missing_field_team
from pilot import missing_by_scope
from storage import _nonnegative


@dataclass(frozen=True)
class Survey:
    spawning_kg: float
    juveniles: int
    young_adults: int
    old_adults: int

    def __post_init__(self):
        _nonnegative(self.spawning_kg)
        _count(self.juveniles, self.young_adults, self.old_adults)

    def age_shares(self):
        counts = (self.juveniles, self.young_adults, self.old_adults)
        total = sum(counts)
        return tuple(n / total for n in counts) if total else None


def closure(catalogue, available, *, agreed, nursery_days, outside_days, patrol_days,
            work_days, wage, funds, access_days=None):
    """One patrol day covers one planned nursery boat-day. Uncovered effort stays.

    Covered crews take funded alternative work first, then move outside.
    Work days are agreed slots, not new jobs inferred from a designation.
    For one boat using one landing, a supplied season limits both grounds together.
    """
    _count(nursery_days, outside_days, patrol_days, work_days, wage, funds)
    if type(agreed) is not bool or not wage:
        raise ValueError('Expected explicit fisher agreement and positive daily wage')
    action = 'earth.harvest-rules'
    missing = missing_by_scope(catalogue, action, 'operate', {'region': available.get('region', ())})
    missing.extend(missing_field_team(catalogue, action, available))
    covered = min(nursery_days, patrol_days) if agreed and not missing else 0
    retired = min(covered, work_days, funds // wage)
    moved = covered - retired
    if access_days is not None:
        _count(access_days)
        if nursery_days + outside_days - retired > access_days:
            raise ValueError('Planned fishing exceeds seasonal landing access; revise the effort plan')
    return dict(missing=missing, agreed=agreed, patrol_used=covered, patrol_left=patrol_days - covered,
                nursery_days=nursery_days - covered, outside_days=outside_days + moved,
                displaced_days=moved, retired_days=retired, work_income=retired * wage,
                funds_left=funds - retired * wage)


def observe(plan, opening, closing, *, nursery_kg, outside_kg, exports_kg, net_per_kg,
            foods, pantry, orders, fisher):
    """Attach matched stock samples and recorded landings, not predicted recovery.

    A buyer pays net proceeds on all landings. Each non-exported kg supplies one
    local household fish portion. Orders start with cash excluding this season's earnings.
    """
    _count(nursery_kg, outside_kg, exports_kg, net_per_kg)
    catch = nursery_kg + outside_kg
    if exports_kg > catch or 'fish' in pantry or fisher not in orders:
        raise ValueError('Expected feasible exports, non-fish pantry and a fishing household')
    if (nursery_kg and not plan['nursery_days']) or (outside_kg and not plan['outside_days']):
        raise ValueError('Landings require fishing effort on that ground')
    days = plan['nursery_days'] + plan['outside_days']
    income = catch * net_per_kg + plan['work_income']
    buyers = orders.copy()
    buyers[fisher] = replace(orders[fisher], cash=orders[fisher].cash + income)
    local = catch - exports_kg
    return dict(fishing_days=days, catch_kg=catch, kg_per_day=catch / days if days else None,
                opening_spawning_kg=opening.spawning_kg, opening_age_shares=opening.age_shares(),
                spawning_kg=closing.spawning_kg if closing is not None else None,
                age_shares=closing.age_shares() if closing is not None else None,
                income=income, local_kg=local, diet=access(foods, pantry | {'fish': local}, buyers))
