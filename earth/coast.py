"""A8: conditional estuary service checks and review dates, not hydraulic forecasts."""

from dataclasses import dataclass
from math import isfinite

from flexibility import _check_site
from flood import Hydrograph
from storage import _nonnegative


def relative_level(*, gauge_cm=None, sea_cm=None, land_cm=None):
    """Signed changes on a common time baseline. Upward land motion is positive."""
    if gauge_cm is not None:
        if sea_cm is not None or land_cm is not None or not isfinite(gauge_cm):
            raise ValueError('A local gauge already includes land motion')
        return gauge_cm
    if sea_cm is None or land_cm is None or not all(map(isfinite, (sea_cm, land_cm))):
        raise ValueError('Expected paired sea and land changes')
    return sea_cm - land_cm


@dataclass(frozen=True)
class Barrier:
    passive_cm: float
    closed_cm: float
    outlet_m3_h: float
    pump_m3_h: float  # delivered capacity, not nameplate
    buffer_m3: float

    def __post_init__(self):
        _nonnegative(*vars(self).values())
        if self.closed_cm < self.passive_cm:
            raise ValueError('Closed crest below passive protection')


@dataclass(frozen=True)
class Tide:
    storm_cm: float  # tide plus surge relative to the original mean, excluding long-term rise
    wave_cm: float = 0
    operable: bool = True

    def __post_init__(self):
        _nonnegative(self.wave_cm)
        if not isfinite(self.storm_cm) or type(self.operable) is not bool:
            raise ValueError('Invalid storm tide or barrier availability')


def estuary(catalogue, site, *, works, relative_cm, river, gauge, start, tides, opening_m3=0):
    """Hourly river balance. A marine exceedance flags failure, not an ingress volume."""
    _check_site(catalogue, 'earth.barrier-service', site)
    _nonnegative(opening_m3)
    if (not isinstance(river, Hydrograph) or river.gauge != gauge or river.start != start
            or len(tides) != len(river.hourly_m3) or not isfinite(relative_cm)):
        raise ValueError('Expected one aligned river record and a finite relative level')
    stored = opening_m3
    rows = []
    for tide, inflow in zip(tides, river.hourly_m3):
        sea = relative_cm + tide.storm_cm + tide.wave_cm
        high = sea > works.passive_cm
        closed = high and tide.operable
        margin = (works.closed_cm if closed else works.passive_cm) - sea
        # High tailwater prevents gravity drainage even if the gate fails to close.
        stored += inflow
        gravity = 0 if high else min(stored, works.outlet_m3_h)
        pumped = min(stored - gravity, works.pump_m3_h)
        stored -= gravity + pumped
        excess = max(0, stored - works.buffer_m3)
        rows.append(dict(closed=closed, margin_cm=margin, gravity_m3=gravity, pumped_m3=pumped,
                         stored_m3=stored, inland_excess_m3=excess, served=margin >= 0 and not excess))
    return dict(rows=rows, closing_m3=stored, closure_hours=sum(r['closed'] for r in rows),
                failed_hours=sum(not r['served'] for r in rows))


def pathway(catalogue, site, *, levels_cm, reviews, existing, proposed, survey_years, build_years,
            decision=None, surveyed=None, reserved=None, development=None, **event):
    """Replay one design event at each supplied year. Dates are start-of-year milestones.

    A decision secures a still-open alignment. An earlier reservation can hold it
    through development. A completed survey removes only the survey stage.
    """
    dates = [d for d in (decision, surveyed, reserved, development) if d is not None]
    if (not levels_cm or not reviews or any(type(y) is not int for y in [*levels_cm, *reviews, *dates])
            or list(reviews) != sorted(set(reviews)) or decision is not None and decision not in reviews
            or type(survey_years) is not int or survey_years < 0
            or type(build_years) is not int or build_years <= 0):
        raise ValueError('Expected ordered review dates, a valid decision and project durations')
    if reserved is not None and development is not None and reserved >= development:
        raise ValueError('Cannot reserve an already developed alignment')
    if decision is not None and any(d is not None and d > decision for d in (reserved, surveyed)):
        raise ValueError('Preparatory actions must be complete by the decision')

    def delivery(year):
        if development is not None and year >= development and reserved is None:
            return None
        prepared = surveyed is not None and surveyed <= year
        return year + build_years + (0 if prepared else survey_years)

    commissioning = delivery(decision) if decision is not None else None
    rows = {}
    for year, level in sorted(levels_cm.items()):
        baseline = estuary(catalogue, site, works=existing, relative_cm=level, **event)
        active = commissioning is not None and year >= commissioning
        actual = estuary(catalogue, site, works=proposed, relative_cm=level, **event) if active else baseline
        rows[year] = dict(existing_failed_h=baseline['failed_hours'], upgraded=active,
                          failed_h=actual['failed_hours'])
    first = next((year for year, row in rows.items() if row['existing_failed_h']), None)
    deadline = None
    if first is not None:
        deadline = first - build_years
        if surveyed is None or surveyed > deadline:
            deadline -= survey_years
    feasible = [year for year in reviews if first is not None and delivery(year) is not None
                and delivery(year) <= first]
    return dict(years=rows, first_shortfall=first, lead_deadline=deadline,
                last_timely_review=feasible[-1] if feasible else None, commissioning=commissioning,
                blocked=decision is not None and commissioning is None,
                failed_years=[year for year, row in rows.items() if row['failed_h']])
