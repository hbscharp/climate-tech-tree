"""E8: seasonal reef care and matched observations, not a coral response model."""

from dataclasses import dataclass, fields
from math import isfinite

from habitat import missing_field_team
from pilot import missing_by_scope


@dataclass(frozen=True)
class Work:
    action: str
    cost: float
    team_days: int
    trial_m2: float = 0

    def __post_init__(self):
        if self.action not in ('protect', 'runoff', 'trial'):
            raise ValueError('Unknown reef action')
        if not isfinite(self.cost) or self.cost < 0 or type(self.team_days) is not int or self.team_days <= 0:
            raise ValueError('Invalid seasonal cost or team days')
        if not isfinite(self.trial_m2) or self.trial_m2 < 0 or (self.action == 'trial') != bool(self.trial_m2):
            raise ValueError('Only restoration trials need a positive footprint')


def maintain(catalogue, available, proposals, *, funds, team_days, trial_m2=0, started=()):
    """Allocate one season in priority order. Started sites still need fresh operating resources."""
    if any(not isfinite(x) or x < 0 for x in (funds, trial_m2)) or type(team_days) is not int or team_days < 0:
        raise ValueError('Invalid seasonal resources')
    staff = missing_field_team(catalogue, 'earth.reef-heat', available)
    started = set(started)
    active = {}
    status = {}
    for site, job in proposals.items():
        scope = {'site': available.get('site', {}).get(site, ()), 'region': available.get('region', ())}
        gates = [] if site in started else missing_by_scope(catalogue, 'earth.reef-protection', 'start', scope)
        if gates or staff:
            status[site] = 'missing: ' + ', '.join(gates + staff)
        elif job.cost > funds or job.team_days > team_days or job.trial_m2 > trial_m2:
            status[site] = 'insufficient resources'
        else:
            funds -= job.cost
            team_days -= job.team_days
            trial_m2 -= job.trial_m2
            started.add(site)
            active[site] = job
            status[site] = 'active'
    return dict(started=started, active=active, status=status, funds=funds,
                team_days=team_days, trial_m2=trial_m2)


@dataclass(frozen=True)
class Survey:
    """Same footprint and survey effort; composition is a field assemblage classification."""
    cover_pct: float | None
    composition: str | None
    recruits_m2: float | None
    relief_cm: float | None
    fish_species: int | None
    fishing_income: float | None  # gross, same households and real currency per season
    turbidity_ntu: float | None
    historic_feasible: bool | None = None  # independent assessment for this planning horizon

    def __post_init__(self):
        if self.cover_pct is not None and not 0 <= self.cover_pct <= 100:
            raise ValueError('Invalid percent cover')
        if self.composition is not None and not self.composition.strip():
            raise ValueError('Use None for unclassified composition')
        for value in (self.recruits_m2, self.relief_cm, self.fishing_income, self.turbidity_ntu):
            if value is not None and (not isfinite(value) or value < 0):
                raise ValueError('Expected nonnegative observations')
        if self.fish_species is not None and (type(self.fish_species) is not int or self.fish_species < 0):
            raise ValueError('Expected a species count')
        if self.historic_feasible is not None and type(self.historic_feasible) is not bool:
            raise ValueError('Expected an explicit feasibility assessment')


@dataclass(frozen=True)
class Round:
    """One shared exposure interval followed by matched managed and comparison surveys."""
    year: int
    peak_c: float | None
    ph: float | None
    heatwave: bool | None  # observed event, not inferred from peak temperature alone
    managed: Survey | None
    comparison: Survey | None

    def __post_init__(self):
        if type(self.year) is not int or (self.peak_c is not None and not isfinite(self.peak_c)):
            raise ValueError('Invalid year or temperature')
        if self.ph is not None and not 0 <= self.ph <= 14:
            raise ValueError('Invalid marine pH')
        if self.heatwave is not None and type(self.heatwave) is not bool:
            raise ValueError('Expected an observed event flag or None')


def compare(opening, rounds):
    """Compare with a common historic survey. Prior round is the pre-event check.

    Supply consecutive intervals, including unsurveyed ones. A deficit at the last
    check is not proof of uninterrupted decline between visits.
    """
    previous = opening
    previous_year = None
    seen_heat = False
    history = {}
    for row in rounds:
        if previous_year is not None and row.year <= previous_year:
            raise ValueError('Expected ordered, distinct survey years')
        previous_year = row.year
        before = None
        if seen_heat and row.heatwave and previous is not None:
            if previous.cover_pct is not None and opening.cover_pct is not None:
                before = previous.cover_pct < opening.cover_pct
        managed, control = row.managed, row.comparison
        gaps = {}
        for field in fields(Survey):
            if field.name in ('composition', 'historic_feasible'):
                continue
            a = getattr(managed, field.name, None)
            b = getattr(control, field.name, None)
            gaps[field.name] = None if a is None or b is None else a - b
        composition = getattr(managed, 'composition', None)
        historic = None if None in (composition, opening.composition) else composition == opening.composition
        history[row.year] = dict(observation=row, repeat_below_opening_cover=before,
                                 historic_composition=historic, managed_minus_comparison=gaps)
        seen_heat = seen_heat or row.heatwave is True
        previous = managed
    return history
