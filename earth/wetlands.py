"""E5: choose one catchment priority; assess function independently of works."""

from dataclasses import dataclass
from math import isfinite

from habitat import missing_field_team
from pilot import missing_by_scope


@dataclass(frozen=True)
class Review:
    access_agreed: bool  # affected landholders for the selected proposal
    monitoring_funded: bool
    intact_upstream: bool | None = None
    pollution_controlled: bool | None = None
    passage_needed: bool | None = None
    # None: not assessed. Empty: flood protection, power, supply, peat etc. cleared.
    unresolved_services: tuple[str, ...] | None = None

    def __post_init__(self):
        if type(self.access_agreed) is not bool or type(self.monitoring_funded) is not bool:
            raise ValueError('Confirm agreements and monitoring explicitly')
        for finding in (self.intact_upstream, self.pollution_controlled, self.passage_needed):
            if finding is not None and type(finding) is not bool:
                raise ValueError('Expected a finding or missing evidence')
        services = self.unresolved_services
        if services is not None and (not isinstance(services, tuple) or not all(services)):
            raise ValueError('List outstanding barrier services by name')


def choose(catalogue, available, review, priority, *, funds, cost):
    """One proposal, all-in cost including monitoring. Only reconnection changes a barrier."""
    if priority not in ('reconnect', 'protect', 'quality'):
        raise ValueError('Unknown wetland priority')
    if any(not isfinite(x) or x < 0 for x in (funds, cost)):
        raise ValueError('Invalid budget or proposal cost')
    blockers = []
    if not review.access_agreed:
        blockers.append('landholder agreement')
    if not review.monitoring_funded:
        blockers.append('seasonal monitoring')
    if cost > funds:
        blockers.append('insufficient funds')
    if priority == 'protect' and review.intact_upstream is not True:
        blockers.append('confirm intact upstream wetland')
    if priority == 'quality' and review.pollution_controlled is not False:
        blockers.append('identify upstream pollution problem')
    if priority == 'reconnect':
        action = 'earth.river-connectivity'
        scope = {key: available.get(key, ()) for key in ('site', 'region')}
        blockers.extend(missing_by_scope(catalogue, action, 'start', scope))
        blockers.extend(missing_field_team(catalogue, action, scope, 'start'))
        if review.passage_needed is not True:
            blockers.append('demonstrate movement barrier')
        if review.pollution_controlled is not True:
            blockers.append('verify upstream pollution control')
        if review.unresolved_services is None:
            blockers.append('assess barrier services')
        else:
            blockers.extend(review.unresolved_services)
    return dict(started=None if blockers else priority, blockers=blockers,
                funds=funds if blockers else funds - cost)


@dataclass(frozen=True)
class Survey:
    """Matched 90-day windows; season is the local window number within a year."""
    year: int
    season: int
    inundated_days: int | None
    native_share: float | None
    nitrogen_in_kg: float | None
    nitrogen_out_kg: float | None
    downstream_peak_m: float | None  # flood.exposure()['peak_m'] for a matched event

    def __post_init__(self):
        if type(self.year) is not int or type(self.season) is not int or not 1 <= self.season <= 4:
            raise ValueError('Expected a year and season 1–4')
        days = self.inundated_days
        if days is not None and (type(days) is not int or not 0 <= days <= 90):
            raise ValueError('Invalid inundation duration')
        if self.native_share is not None and not 0 <= self.native_share <= 1:
            raise ValueError('Invalid native fraction')
        for value in (self.nitrogen_in_kg, self.nitrogen_out_kg, self.downstream_peak_m):
            if value is not None and (not isfinite(value) or value < 0):
                raise ValueError('Invalid nitrogen load or flood depth')

    @property
    def net_retained_kg(self):
        # Apparent retention includes temporary storage; prior stores can be exported.
        if self.nitrogen_in_kg is None or self.nitrogen_out_kg is None:
            return None
        return self.nitrogen_in_kg - self.nitrogen_out_kg


def compare(degraded, rounds, intact):
    """Repeat one seasonal window across years at comparable sites and forcing.

    Raw differences, not benefit scores: more inundation need not be better.
    Use a separate series per season, with a contemporaneous intact reference.
    """
    references = {}
    for survey in intact:
        if survey.season != degraded.season or survey.year in references:
            raise ValueError('Expected distinct intact years in the same season')
        references[survey.year] = survey
    previous = degraded.year
    rows = {}
    for survey in rounds:
        if survey.season != degraded.season or survey.year <= previous:
            raise ValueError('Repeat the baseline season in increasing years')
        previous = survey.year
        reference = references.get(survey.year)
        row = {}
        for metric in ('inundated_days', 'native_share', 'net_retained_kg', 'downstream_peak_m'):
            value = getattr(survey, metric)
            opening = getattr(degraded, metric)
            target = getattr(reference, metric, None)
            row[metric] = dict(observed=value,
                               change=None if value is None or opening is None else value - opening,
                               reference_gap=None if value is None or target is None else target - value)
        rows[survey.year] = row
    if len(rows) < 2:
        raise ValueError('Expected at least two follow-up windows')
    return rows
