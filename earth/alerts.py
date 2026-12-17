"""Illustrative forecast-to-assistance replay, not emergency guidance."""

from dataclasses import dataclass

from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Group:
    """Disjoint residents in allocation order; channels are accessible to this group."""
    name: str
    people: int
    channels: tuple[str, ...]
    delivery_min: float | None  # None: no usable payment or collection route
    action_min: float
    wage_loss: float

    def __post_init__(self):
        if not self.name or type(self.people) is not int or self.people <= 0:
            raise ValueError('Expected a named group with whole residents')
        _nonnegative(self.action_min, self.wage_loss)
        if self.delivery_min is not None:
            _nonnegative(self.delivery_min)


def respond(catalogue, region, groups, *, forecasts, threshold, occurred, channels,
            approval_min, budget, grant):
    """Trigger once at the first crossing. Minutes count back from a common deadline."""
    groups = tuple(groups)
    if not groups or len({g.name for g in groups}) != len(groups):
        raise ValueError('Expected distinct population groups')
    if type(occurred) is not bool or type(budget) is not int or type(grant) is not int or grant <= 0:
        raise ValueError('Expected an observed outcome and whole monetary units')
    _nonnegative(threshold, approval_min, budget, *channels.values())
    if threshold > 1:
        raise ValueError('Threshold exceeds one')
    trigger = previous = None
    for lead, probability in forecasts:
        _nonnegative(lead, probability)
        if probability > 1 or (previous is not None and lead >= previous):
            raise ValueError('Expected chronological, unique forecasts with probabilities in [0, 1]')
        if trigger is None and probability >= threshold:
            trigger = lead
        previous = lead

    blockers = missing(catalogue, 'earth.aid-release', 'operate', region, 'region')
    remaining = budget
    rows = {}
    for group in groups:
        delay = min((channels[c] for c in group.channels if c in channels), default=None)
        notice = trigger - delay if trigger is not None and delay is not None else None
        reached = group.people if notice is not None and notice >= 0 else 0
        usable = None
        paid = 0
        if reached and not blockers and group.delivery_min is not None:
            # Authorisation and outreach start together. Delivery waits for both.
            usable = trigger - max(approval_min, delay) - group.delivery_min
            if usable >= 0:
                paid = min(reached, remaining // grant)
                remaining -= paid * grant
        timely = paid if paid and usable >= group.action_min else 0
        rows[group.name] = dict(notice_lead_min=notice, reached=reached, paid=paid,
                                help_lead_min=usable if paid else None, timely=timely,
                                lost_wages=reached * group.wage_loss)

    def total(field):
        return sum(row[field] for row in rows.values())

    population = sum(g.people for g in groups)
    return dict(trigger_lead_min=trigger, missed=occurred and trigger is None,
                false_alarm=not occurred and trigger is not None, blockers=blockers,
                groups=rows, reached=total('reached'), unreached=population - total('reached'),
                paid=total('paid'), timely=total('timely'), lost_wages=total('lost_wages'),
                unmet=population - total('timely') if occurred else 0,
                spent=budget - remaining, remaining=remaining)
