"""E1: annual stewardship commitments and matched habitat surveys on disjoint parcels."""

from dataclasses import dataclass

from pilot import missing_by_scope
from storage import _nonnegative


@dataclass(frozen=True)
class Patch:
    kind: str
    area_ha: float
    opening_ha: float  # area meeting this habitat's condition test
    reference_ha: float  # comparable reference, not a no-action prediction

    def __post_init__(self):
        _nonnegative(self.area_ha, self.opening_ha, self.reference_ha)
        if not self.kind or not self.area_ha or max(self.opening_ha, self.reference_ha) > self.area_ha:
            raise ValueError('Invalid habitat or area outside parcel')


@dataclass(frozen=True)
class Terms:
    authorised: bool
    access_agreed: bool
    compensation: float
    annual_cost: float
    field_days: int

    def __post_init__(self):
        if type(self.authorised) is not bool or type(self.access_agreed) is not bool:
            raise ValueError('Expected explicit community authority and access terms')
        _nonnegative(self.compensation, self.annual_cost)
        if type(self.field_days) is not int or self.field_days <= 0:
            raise ValueError('Expected positive whole field days')


def missing_field_team(catalogue, action, available, phase='operate'):
    reserved = {edge['target'] for edge in catalogue['relationships']
                if edge['from'] == action and edge['type'] == 'reserves'
                and edge['phase'] == phase and edge['scope'] == 'region'}
    return sorted(reserved.difference(available.get('region', ())))


def steward(catalogue, available, patches, proposals, *, enrolled=(), funds, field_days):
    """One year in proposal order. Existing designations can persist without active care."""
    _nonnegative(funds)
    if type(field_days) is not int or field_days < 0:
        raise ValueError('Expected whole available field days')
    designated = set(enrolled)
    if not patches or not (designated | proposals.keys()) <= patches.keys():
        raise ValueError('Unknown parcel or empty landscape')
    missing_staff = missing_field_team(catalogue, 'earth.habitat-care', available)
    active = set()
    status = {key: 'not scheduled' for key in designated}
    compensation = operating = 0
    for key, terms in proposals.items():
        scope = {'region': available.get('region', ()), 'site': available.get('site', {}).get(key, ())}
        gates = missing_by_scope(catalogue, 'earth.habitat-care', 'operate', scope)
        if key not in designated:
            gates += missing_by_scope(catalogue, 'earth.protection-agreement', 'start', scope)
        gates.extend(missing_staff)
        due = 0 if key in designated else terms.compensation
        if not terms.authorised or not terms.access_agreed:
            status[key] = 'rights unresolved'
        elif gates:
            status[key] = 'missing: ' + ', '.join(gates)
        elif terms.field_days > field_days or due + terms.annual_cost > funds:
            status[key] = 'insufficient resources'
        else:
            designated.add(key)
            active.add(key)
            status[key] = 'active'
            field_days -= terms.field_days
            compensation += due
            operating += terms.annual_cost
            funds -= due + terms.annual_cost
    return dict(enrolled=frozenset(designated), active=frozenset(active), status=status,
                designated_ha=sum(patches[k].area_ha for k in designated),
                active_ha=sum(patches[k].area_ha for k in active), compensation=compensation,
                operating=operating, funds=funds, field_days=field_days)


@dataclass(frozen=True)
class Survey:
    year: int
    no_action_ha: float
    observed_ha: float | None


def compare(patches, programme, surveys, *, start_year, end_year):
    """Compare all parcels at one horizon. Area differences are not biodiversity credits."""
    if type(start_year) is not int or type(end_year) is not int or start_year >= end_year:
        raise ValueError('Expected a positive comparison interval')
    if not patches or surveys.keys() != patches.keys() or not programme['enrolled'] <= patches.keys():
        raise ValueError('Match the entire landscape; mark missing observations explicitly')
    if not programme['active'] <= programme['enrolled']:
        raise ValueError('Active care requires an enrolled parcel')
    rows = {}
    representation = {}
    for key, patch in patches.items():
        survey = surveys[key]
        baseline, observed = survey.no_action_ha, survey.observed_ha
        values = [baseline] if observed is None else [baseline, observed]
        _nonnegative(*values)
        if survey.year != end_year or max(values) > patch.area_ha:
            raise ValueError('Unmatched survey date or area outside parcel')
        area = representation.setdefault(patch.kind, dict(total_ha=0, designated_ha=0, active_ha=0))
        area['total_ha'] += patch.area_ha
        if key in programme['enrolled']:
            area['designated_ha'] += patch.area_ha
        if key in programme['active']:
            area['active_ha'] += patch.area_ha
        change = difference = avoided = gap = None
        if observed is not None:
            change = observed - patch.opening_ha
            difference = observed - baseline
            # Improvement above opening condition is not an avoided loss.
            avoided = max(0, min(observed, patch.opening_ha) - baseline)
            gap = patch.reference_ha - observed
        rows[key] = dict(change_ha=change, difference_ha=difference, avoided_loss_ha=avoided,
                         reference_gap_ha=gap)

    def difference_for(keys):
        values = [rows[k]['difference_ha'] for k in keys]
        return None if None in values else sum(values)

    return dict(rows=rows, representation=representation,
                inside_ha=difference_for(programme['enrolled']),
                outside_ha=difference_for(patches.keys() - programme['enrolled']),
                net_difference_ha=difference_for(patches),
                missing=tuple(k for k, row in rows.items() if row['change_ha'] is None))
