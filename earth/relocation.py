"""A9: one voluntary relocation phase and a matched household follow-up."""

from dataclasses import dataclass

from access import audit_day
from pilot import missing_by_scope
from storage import _nonnegative


def _counts(*values):
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError('Expected nonnegative whole counts')


def _flags(*values):
    if any(type(x) is not bool for x in values):
        raise ValueError('Expected explicit status flags')


@dataclass(frozen=True)
class Household:
    people: int
    pupils: int
    tenure: str
    host: bool = False
    step_free: bool = False
    support_needed: int = 0  # agreed one-time minimum, including moving costs

    def __post_init__(self):
        _counts(self.people, self.pupils, self.support_needed)
        _flags(self.host, self.step_free)
        if not self.people or self.pupils > self.people or not self.tenure:
            raise ValueError('Invalid household composition or tenure')


@dataclass(frozen=True)
class Home:
    places: int
    permanent: bool
    secure: bool
    step_free: bool
    serviced: bool

    def __post_init__(self):
        _counts(self.places)
        _flags(self.permanent, self.secure, self.step_free, self.serviced)


@dataclass(frozen=True)
class Offer:
    home: str
    decision: str
    support: int
    ready: bool  # household and move team ready to complete the transfer this phase

    def __post_init__(self):
        _counts(self.support)
        _flags(self.ready)
        if self.decision not in ('accept', 'decline', 'appeal', 'pending'):
            raise ValueError('Unknown response to offer')


def phase(catalogue, available, households, homes, offers, *, school_places, clinic_places, funds):
    """Reserve host enrolments first. Complete whole households in declared offer order."""
    _counts(school_places, clinic_places, funds)
    if not households or not offers.keys() <= households.keys():
        raise ValueError('Expected a roster covering every offer')
    gates = missing_by_scope(catalogue, 'earth.voluntary-move', 'operate',
                             {scope: available.get(scope, ()) for scope in ('region', 'site')})
    hosts = [h for h in households.values() if h.host]
    schools = school_places - sum(h.pupils for h in hosts)
    clinics = clinic_places - sum(h.people for h in hosts)
    status = {key: 'host' if h.host else 'no offer' for key, h in households.items()}
    occupied = {}
    remaining = funds
    for key, offer in offers.items():
        h = households[key]
        if h.host or offer.home not in homes:
            raise ValueError('Invalid relocation recipient or unknown property')
        home = homes[offer.home]
        if offer.decision != 'accept':
            status[key] = offer.decision
        elif gates:
            status[key] = 'programme blocked'
        elif not offer.ready:
            status[key] = 'not ready'
        elif not (home.permanent and home.secure and home.serviced):
            status[key] = 'unsuitable tenure or services'
        elif home.places < h.people or (h.step_free and not home.step_free):
            status[key] = 'unsuitable dwelling'
        elif offer.home in occupied:
            status[key] = 'already occupied'
        elif offer.support < h.support_needed or offer.support > remaining:
            status[key] = 'unfunded'
        elif h.pupils > max(0, schools) or h.people > max(0, clinics):
            status[key] = 'service capacity'
        else:
            occupied[offer.home] = key
            remaining -= offer.support
            schools -= h.pupils
            clinics -= h.people
            status[key] = 'moved'
    return dict(status=status, occupied=occupied, blockers=gates, spent=funds - remaining,
                funds=remaining, school_free=max(0, schools), clinic_free=max(0, clinics),
                host_school_gap=max(0, -schools), host_clinic_gap=max(0, -clinics),
                moved_people=sum(households[key].people for key in occupied.values()))


def clinic_trips(catalogue, region, legs, visits):
    """One representative clinic visit per household. Include waiting, not appointment time."""
    travel = audit_day(catalogue, region, legs, visits)
    minutes = dict.fromkeys(visits)
    for key, route in travel['booked'].items():
        visit = visits[key]
        minutes[key] = (visit.start - legs[route[0]].depart + legs[route[-1]].arrive - visit.finish)
    return minutes


@dataclass(frozen=True)
class FollowUp:
    housing_cost: float
    income: float  # same period as housing cost; excludes one-time support
    employed: bool
    ties_kept: bool
    exposed: bool  # any assessed hazard, not just the original one
    school_access: bool
    clinic_min: int | None  # None means no viable round trip

    def __post_init__(self):
        _nonnegative(self.housing_cost, self.income)
        _flags(self.employed, self.ties_kept, self.exposed, self.school_access)
        if self.clinic_min is not None:
            _counts(self.clinic_min)


def review(households, result, before, after):
    """No household drops out of the comparison merely because it declined or could not move."""
    if not households.keys() == result['status'].keys() == before.keys() == after.keys():
        raise ValueError('Expected matched observations for movers, residents staying and hosts')
    rows = {}
    population = dict(movers=0, staying=0, hosts=0)
    moved_out_of_exposure = 0
    for key, h in households.items():
        old, new = before[key], after[key]
        moved = result['status'][key] == 'moved'
        group = 'hosts' if h.host else 'movers' if moved else 'staying'
        population[group] += h.people
        if moved and old.exposed and not new.exposed:
            moved_out_of_exposure += h.people
        travel_change = None
        if old.clinic_min is not None and new.clinic_min is not None:
            travel_change = new.clinic_min - old.clinic_min
        rows[key] = dict(group=group, tenure=h.tenure, status=result['status'][key],
                         before=old, after=new, clinic_change_min=travel_change,
                         housing_change=new.housing_cost - old.housing_cost,
                         residual_income_change=(new.income - new.housing_cost) - (old.income - old.housing_cost),
                         lost_job=old.employed and not new.employed, lost_ties=old.ties_kept and not new.ties_kept,
                         clinic_min=new.clinic_min, lost_clinic=old.clinic_min is not None and new.clinic_min is None,
                         school_gap=h.pupils if not new.school_access else 0, exposed=new.exposed)
    return dict(rows=rows, population=population, moved_out_of_exposure=moved_out_of_exposure)
