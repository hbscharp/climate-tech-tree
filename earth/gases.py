"""C7–C9 comparisons in kg of individual gases, not CO₂-equivalent credits."""

from dataclasses import dataclass
from math import exp, fsum

from emissions import GASES, REFRIGERANTS
from flexibility import _check_site
from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Day:
    onset_kg_day: float = 0
    covered: bool = False
    inspect: bool = False
    repair: bool = False  # Completed at day's end, after the local check.


def methane(catalogue, site, days, *, threshold_kg_day):
    """One recurring source. Physical releases are known to the fixture, not the survey."""
    _nonnegative(threshold_kg_day)
    if not threshold_kg_day:
        raise ValueError('Expected a positive survey threshold')
    rows = []
    rate = 0
    confirmed = awaiting_check = False
    for day in days:
        _nonnegative(day.onset_kg_day)
        if not all(isinstance(v, bool) for v in (day.covered, day.inspect, day.repair)):
            raise ValueError('Expected explicit survey, inspection and repair states')
        if day.onset_kg_day:
            if rate:
                raise ValueError('Previous release still active')
            rate = day.onset_kg_day
        detected = rate >= threshold_kg_day if day.covered else None
        followup = None
        if day.inspect:
            if awaiting_check:
                followup = 'recurrence' if rate else 'clear'
                awaiting_check = False
            confirmed = rate > 0
        rows.append(dict(released_kg=rate, detected=detected, local_kg_day=rate if day.inspect else None,
                         followup=followup, repaired=day.repair))
        if day.repair:
            _check_site(catalogue, 'earth.methane-repair', site)
            if not confirmed:
                raise ValueError('Repair requires a locally confirmed active release')
            rate = 0
            confirmed = False
            awaiting_check = True
    if not rows:
        raise ValueError('Expected a monitoring period')
    return dict(days=rows, released_kg=fsum(r['released_kg'] for r in rows),
                active_kg_day=rate, awaiting_check=awaiting_check)


def nitrous(catalogue, site, field, *, generated_kg, treated_kg, residual_kg):
    """The field account contains N₂O-N; plant measurements are already N₂O."""
    _nonnegative(field['nitrous_n'], generated_kg, treated_kg, residual_kg)
    if not residual_kg <= treated_kg <= generated_kg:
        raise ValueError('Invalid industrial treatment or residual')
    if treated_kg:
        _check_site(catalogue, 'earth.nitrous-treatment', site)
    bypass = generated_kg - treated_kg
    return dict(field_kg=field['nitrous_n'] * 44 / 28, bypass_kg=bypass,
                industrial_kg=bypass + residual_kg, abated_kg=treated_kg - residual_kg)


@dataclass(frozen=True)
class Bank:
    gas: str
    region: str
    installed_kg: float
    held_kg: float = 0

    def __post_init__(self):
        if self.gas not in REFRIGERANTS or not self.region:
            raise ValueError('Expected a named refrigerant and responsible region')
        _nonnegative(self.installed_kg, self.held_kg)


def refrigerant(catalogue, region, opening, *, leaked_kg=0, imported_kg=0, reused_kg=0,
                retired_kg=0, recovered_kg=0, verified_destroyed_kg=0, transfer_to=None):
    """One substance and fleet. Transfer the whole closing bank after local transactions."""
    _nonnegative(leaked_kg, imported_kg, reused_kg, retired_kg, recovered_kg, verified_destroyed_kg)
    if leaked_kg > opening.installed_kg or reused_kg > opening.held_kg:
        raise ValueError('Leak or reuse exceeds opening stock')
    if recovered_kg or reused_kg:
        gates = missing(catalogue, 'earth.refrigerant-recovery', 'operate', region, 'region')
        if gates:
            raise ValueError('Missing refrigerant service: ' + '; '.join(gates))
    installed = opening.installed_kg - leaked_kg + imported_kg + reused_kg
    held = opening.held_kg - reused_kg + recovered_kg
    if recovered_kg > retired_kg or retired_kg > installed or verified_destroyed_kg > held:
        raise ValueError('Retirement, recovery or destruction exceeds available substance')
    closing = Bank(opening.gas, opening.region if transfer_to is None else transfer_to,
                   installed - retired_kg, held - verified_destroyed_kg)
    return dict(closing=closing, releasing_region=opening.region, operating_kg=leaked_kg,
                retirement_kg=retired_kg - recovered_kg, destroyed_kg=verified_destroyed_kg,
                released_kg=leaked_kg + (retired_kg - recovered_kg))


def pulse_remaining(gas, *, released_kg, years, lifetime_years):
    """Idealised isolated excess burden, not radiative forcing or the time response of CO₂."""
    _nonnegative(released_kg, years, lifetime_years)
    if gas not in GASES or gas == 'CO2' or not lifetime_years:
        raise ValueError('Expected a named non-CO2 gas and a positive e-folding lifetime')
    return released_kg * exp(-years / lifetime_years)
