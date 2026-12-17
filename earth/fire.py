"""A4–A5: site-specific fire stress tests and a shared cooling and particle refuge."""

from dataclasses import dataclass, replace
from math import expm1

from heat import refuge
from land import landscape
from pilot import missing
from storage import _nonnegative


def _counts(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError('Expected whole nonnegative counts')


@dataclass(frozen=True)
class Footprint:
    """Conditional local event evidence, not a fire-spread prediction."""
    exposed: frozenset[str]
    beyond_design: frozenset[str]
    mortality_c: float
    burned_c: float
    disturbed_ha: float

    def __post_init__(self):
        _nonnegative(self.mortality_c, self.burned_c, self.disturbed_ha)
        if not self.beyond_design <= self.exposed or self.burned_c > self.mortality_c:
            raise ValueError('Inconsistent fire footprint')


def fire_season(opening, *, homes, retrofitted, backlog_days, due_days, crew_days,
                maintained, overdue, habitat_ha, recovering_ha, recovered_ha, reburned_ha):
    """One maintenance unit. Select the matching footprint, then post disturbance once."""
    _counts(backlog_days, due_days, crew_days)
    _nonnegative(habitat_ha, recovering_ha, recovered_ha, reburned_ha)
    if not (retrofitted | maintained.exposed | overdue.exposed) <= homes:
        raise ValueError('Unknown dwelling')
    due = backlog_days + due_days
    completed = min(due, crew_days)
    event = maintained if completed == due else overdue
    # Recovery precedes this fire. Reburned area is the intersection, not extra land.
    remaining = recovering_ha - recovered_ha
    closing = remaining + event.disturbed_ha - reburned_ha
    if (recovering_ha > habitat_ha or reburned_ha > min(remaining, event.disturbed_ha)
            or closing > habitat_ha):
        raise ValueError('Inconsistent habitat areas')
    carbon = landscape(opening, growth_c=0, soil_gain_c=0, soil_limit_c=opening.soil_c,
                       mortality_c=event.mortality_c, burned_c=event.burned_c)
    return dict(completed_days=completed, backlog_days=due - completed,
                exposed=event.exposed, residual=(event.exposed - retrofitted) | event.beyond_design,
                recovering_ha=closing, carbon=carbon)


@dataclass(frozen=True)
class Cleaner:
    clean_m3_h: float  # effective particle clean-air delivery, not outdoor air
    fan_kw: float
    life_h: int
    remaining_h: int
    spares: int

    def __post_init__(self):
        _nonnegative(self.clean_m3_h, self.fan_kw)
        _counts(self.life_h, self.remaining_h, self.spares)
        if not self.clean_m3_h or not self.fan_kw or not self.life_h or self.remaining_h > self.life_h:
            raise ValueError('Invalid cleaner or filter inventory')


def smoke_refuge(catalogue, region, site, *, zone, hours, outdoor_pm, opening_pm, limit_pm,
                 volume_m3, cleaner, run_fan, staffed_places, visits, regular_places=None, **visit):
    """Replay one smoky visit. PM concentrations in µg/m³; hourly end-point checks."""
    _nonnegative(opening_pm, limit_pm, volume_m3, *outdoor_pm)
    if (not volume_m3 or len(outdoor_pm) != len(hours) or len(run_fan) != len(hours)
            or any(type(flag) is not bool for flag in run_fan)):
        raise ValueError('Expected positive volume and matched hourly inputs')
    if regular_places is None:
        regular_places = (0,) * len(hours)
    _counts(*regular_places, *staffed_places)
    if len(regular_places) != len(hours) or any(r > s for r, s in zip(regular_places, staffed_places)):
        raise ValueError('Regular activity must fit the original hourly capacity')
    ready = not missing(catalogue, 'earth.clean-air-service', 'operate', site, 'site')
    remaining, spares = cleaner.remaining_h, cleaner.spares
    cooling, records = [], []
    pm = opening_pm
    exchange = 3.6 * (zone.envelope.leakage_l_s + zone.fresh_l_s)
    for hour, outside, requested in zip(hours, outdoor_pm, run_fan):
        running = ready and requested and hour.electric_kwh >= cleaner.fan_kw and remaining + spares > 0
        if running:
            if not remaining:
                remaining = cleaner.life_h
                spares -= 1
            remaining -= 1
        fan = cleaner.fan_kw if running else 0
        # Recirculation adds heat but no fresh air. No optional window purge during smoke.
        cooling.append(replace(hour, electric_kwh=hour.electric_kwh - fan, clean_air=False,
                               internal_kw=hour.internal_kw + fan))
        removal = exchange + (cleaner.clean_m3_h if running else 0)
        if removal:
            equilibrium = outside * (exchange / removal)
            pm += (equilibrium - pm) * -expm1(-removal / volume_m3)
        records.append(dict(pm=pm, air_ok=pm <= limit_pm, fan_kwh=fan, remaining_h=remaining,
                            spares=spares))

    result = refuge(catalogue, region, site, zone=zone, hours=cooling, visits=visits,
                    staffed_places=staffed_places, **visit)
    occupants = sum(visits[key].party for key, row in result['people'].items() if row['attending'])
    displaced = sum(max(0, occupants + r - s) for r, s in zip(regular_places, staffed_places))
    for air, room in zip(records, result['room']):
        air['joint_ok'] = air['air_ok'] and room['available']
        air['electric_used_kwh'] = air['fan_kwh'] + room['electric_used_kwh']
    return result | dict(air=records, cleaner=replace(cleaner, remaining_h=remaining, spares=spares),
                         occupants=occupants, occupied_person_h=occupants * len(hours),
                         displaced_person_h=displaced,
                         joint_person_h=occupants * sum(row['joint_ok'] for row in records))
