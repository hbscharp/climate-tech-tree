"""E4: annual collection coverage and independent decisions about assisted relocation."""

from dataclasses import dataclass
from math import isfinite

from habitat import missing_field_team
from pilot import missing_by_scope


@dataclass(frozen=True)
class Holding:
    origin: str
    failure_group: str  # stores sharing a hazard or essential service count as one backup location
    method: str
    consent: bool
    viable: bool | None
    annual_cost: float
    curator_days: int

    def __post_init__(self):
        if not self.origin or not self.failure_group or self.method not in ('seed', 'living'):
            raise ValueError('Expected documented origin, failure group and collection method')
        if type(self.consent) is not bool or (self.viable is not None and type(self.viable) is not bool):
            raise ValueError('Expected explicit consent and a viability finding or unknown')
        if not isfinite(self.annual_cost) or self.annual_cost < 0 or type(self.curator_days) is not int or self.curator_days <= 0:
            raise ValueError('Invalid collection costs or curator days')


def curate(catalogue, available, origins, holdings, *, seed_storable, funds, curator_days):
    """One species, one season. Only monitored viable holdings contribute confirmed coverage."""
    if type(seed_storable) is not bool or not origins:
        raise ValueError('Specify the storage assessment and source populations')
    if not isfinite(funds) or funds < 0 or type(curator_days) is not int or curator_days < 0:
        raise ValueError('Invalid curation resources')
    groups = {origin: set() for origin in origins}
    status = {}
    action = 'earth.collection-care'
    staff = missing_field_team(catalogue, action, available)
    for key, lot in holdings.items():
        if lot.origin not in groups:
            raise ValueError('Unrecognised source population')
        scope = {'region': available.get('region', ()), 'site': available.get('site', {}).get(key, ())}
        gates = missing_by_scope(catalogue, action, 'operate', scope) + staff
        if not lot.consent:
            status[key] = 'consent unresolved'
        elif lot.method == 'seed' and not seed_storable:
            status[key] = 'ordinary seed storage unsuitable'
        elif gates:
            status[key] = 'missing: ' + ', '.join(gates)
        elif lot.annual_cost > funds or lot.curator_days > curator_days:
            status[key] = 'insufficient resources'
        else:
            funds -= lot.annual_cost
            curator_days -= lot.curator_days
            if lot.viable is True:
                groups[lot.origin].add(lot.failure_group)
                status[key] = 'viable'
            else:
                status[key] = 'untested' if lot.viable is None else 'not viable'
    represented = {key for key, locations in groups.items() if locations}
    return dict(status=status, represented=represented, unconfirmed=groups.keys() - represented,
                backed_up={key for key, locations in groups.items() if len(locations) > 1},
                funds=funds, curator_days=curator_days)


def decide(catalogue, available, *, requested, origin_agreed, recipient_agreed, risk_cleared, monitoring_funded):
    """Screen a proposed move only. Permission never implies movement or recovery."""
    if type(requested) is not bool:
        raise ValueError('Choose whether to propose relocation')
    if not requested:
        return dict(decision='declined', blockers=[])
    scope = {key: available.get(key, ()) for key in ('region', 'site')}
    blockers = missing_by_scope(catalogue, 'earth.assisted-relocation', 'start', scope)
    for name, finding in [('source consent', origin_agreed), ('recipient consent', recipient_agreed),
                          ('independent ecological clearance', risk_cleared), ('follow-up funding', monitoring_funded)]:
        if finding is not None and type(finding) is not bool:
            raise ValueError('Expected an explicit finding or unknown')
        if finding is not True:
            blockers.append(name)
    return dict(decision='deferred' if blockers else 'eligible', blockers=blockers)
