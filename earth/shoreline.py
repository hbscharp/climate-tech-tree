"""E6: one sloping tidal strip, repeated surveys and a matched storm stress test."""

from dataclasses import dataclass
from math import isfinite

from coast import Barrier, Tide, relative_level
from habitat import missing_field_team
from pilot import missing_by_scope
from storage import _nonnegative


@dataclass(frozen=True)
class Habitat:
    min_salinity: float
    max_salinity: float
    max_wave_cm: float  # ordinary exposure, not the design storm
    tidal_band_cm: float  # above the lower survival limit
    wave_loss_cm_per_m: float

    def __post_init__(self):
        _nonnegative(*vars(self).values())
        if self.min_salinity > self.max_salinity or not self.tidal_band_cm:
            raise ValueError('Invalid habitat envelope')


@dataclass(frozen=True)
class Check:
    year: int
    relative_cm: float  # cumulative since opening; sediment and erosion below are increments
    salinity: float
    exposure_cm: float

    def __post_init__(self):
        _nonnegative(self.salinity, self.exposure_cm)
        if type(self.year) is not int or not isfinite(self.relative_cm):
            raise ValueError('Invalid survey year or relative level')


@dataclass(frozen=True)
class Survey:
    accretion_cm: float
    erosion_cm: float
    existing_m: float  # surviving previously established cover
    new_m: float  # observed contiguous restored cover, not planted width

    def __post_init__(self):
        _nonnegative(*vars(self).values())


@dataclass(frozen=True)
class Portfolio:
    surveys: tuple[Survey, ...]
    migration_m: float  # accessible land beyond the original strip, net of development/walls
    fishing_days: int  # accessible days in the same fishing season
    neighbour_setup_cm: float = 0  # supplied whole-option change in local water level next door
    restore: bool = False
    works: Barrier | None = None

    def __post_init__(self):
        _nonnegative(self.migration_m)
        if (type(self.fishing_days) is not int or not 0 <= self.fishing_days <= 366
                or not isfinite(self.neighbour_setup_cm) or type(self.restore) is not bool
                or self.works is not None and not isinstance(self.works, Barrier)):
            raise ValueError('Invalid coastal portfolio')


def compare(catalogue, available, *, habitat, slope_cm_per_m, checks, tide: Tide, ground_cm,
            neighbour_ground_cm, baseline, proposed):
    """Replay both options on one transect. Checks and surveys align by position.

    Initially the seaward edge is at the lower survival limit. The tidal band
    translates over a uniform slope; no new seaward land is assumed. Two successive
    surveys of the same restored strip support credit only for their common width.
    The final storm follows the last survey. Depth is static crest exceedance,
    not routed inundation; no river, drainage or alongshore hydraulics are inferred.
    """
    if (not isfinite(slope_cm_per_m) or slope_cm_per_m <= 0 or not checks
            or any(a.year >= b.year for a, b in zip(checks, checks[1:]))
            or not all(map(isfinite, (ground_cm, neighbour_ground_cm)))):
        raise ValueError('Expected a positive slope, ordered checks and finite ground levels')
    level = relative_level(gauge_cm=checks[-1].relative_cm) + tide.storm_cm
    original_m = habitat.tidal_band_cm / slope_cm_per_m

    def replay(plan):
        if len(plan.surveys) != len(checks):
            raise ValueError('Expected one survey per check')
        scope = {key: available.get(key, ()) for key in ('site', 'region')}
        if plan.restore:
            action = 'earth.tidal-restoration'
            gates = missing_by_scope(catalogue, action, 'start', scope)
            gates.extend(missing_field_team(catalogue, action, scope, 'start'))
            if gates:
                raise ValueError('Missing: ' + ', '.join(gates))
        elif plan.migration_m and 'earth.land-reservation' not in scope['site']:
            raise ValueError('Missing site tenure agreement')
        net_cm = previous_m = 0
        rows = []
        for check, survey in zip(checks, plan.surveys):
            if survey.new_m and not plan.restore:
                raise ValueError('Restored cover without tidal restoration')
            net_cm += survey.accretion_cm - survey.erosion_cm
            elevation = net_cm - check.relative_cm
            shift = -elevation / slope_cm_per_m
            upper = min(original_m + plan.migration_m, original_m + shift)
            width = max(0, upper - max(0, shift))
            suitable = (width > 0 and habitat.min_salinity <= check.salinity <= habitat.max_salinity
                        and check.exposure_cm <= habitat.max_wave_cm)
            existing = min(width, survey.existing_m) if suitable else 0
            observed = min(width - existing, survey.new_m) if suitable else 0
            established = min(previous_m, observed)
            previous_m = observed
            rows.append(dict(year=check.year, elevation_cm=elevation, shift_m=shift,
                             viable_m=width, suitable=suitable, established_m=established,
                             cover_m=existing + established))

        wave = max(0, tide.wave_cm - rows[-1]['cover_m'] * habitat.wave_loss_cm_per_m)
        crest = ground_cm
        if plan.works is not None:
            crest = max(crest, plan.works.closed_cm if tide.operable else plan.works.passive_cm)
        return dict(rows=rows, depth_cm=max(0, level + wave - crest),
                    neighbour_depth_cm=max(0, level + tide.wave_cm + plan.neighbour_setup_cm
                                           - neighbour_ground_cm), fishing_days=plan.fishing_days)

    before, after = replay(baseline), replay(proposed)
    return dict(baseline=before, proposed=after, avoided_cm=before['depth_cm'] - after['depth_cm'],
                neighbour_change_cm=after['neighbour_depth_cm'] - before['neighbour_depth_cm'],
                fishing_change_days=after['fishing_days'] - before['fishing_days'])
