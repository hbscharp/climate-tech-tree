"""A6–A7: hourly volume balances for two adjacent towns, not hydraulic forecasts."""

from dataclasses import dataclass

from flexibility import _check_site
from storage import _nonnegative
from water_services import catchment


@dataclass(frozen=True)
class Hydrograph:
    """One boundary, integer starting hour on the scenario clock, m³ per hourly bin."""
    gauge: str
    source: str  # stable catchment ID, independent of the supplying module
    start: int
    hourly_m3: tuple[float, ...]

    def __post_init__(self):
        if not all(isinstance(s, str) and s.strip() for s in (self.gauge, self.source)) or type(self.start) is not int:
            raise ValueError('Expected gauge and source names and an integer start hour')
        if not isinstance(self.hourly_m3, tuple) or not self.hourly_m3:
            raise ValueError('Expected a nonempty tuple of hourly volumes')
        _nonnegative(*self.hourly_m3)


@dataclass(frozen=True)
class UrbanState:
    street_m3: float = 0
    stored_m3: float = 0
    infiltrated_m3: float = 0  # event total; no soil recovery during this replay

    def __post_init__(self):
        _nonnegative(*vars(self).values())


def drainage(catalogue, site, *, runoff, opening, drain_m3_h, blocked, soil_capacity_m3=0,
             infiltration_m3_h=0, storage_m3=0, intake_m3_h=0, release_m3_h=0):
    """Infiltrate new runoff, fill shared storage, then drain pooled street water."""
    _nonnegative(drain_m3_h, soil_capacity_m3, infiltration_m3_h, storage_m3, intake_m3_h, release_m3_h)
    if (len(blocked) != len(runoff.hourly_m3) or any(not 0 <= b <= 1 for b in blocked)
            or opening.infiltrated_m3 > soil_capacity_m3 or opening.stored_m3 > storage_m3):
        raise ValueError('Invalid blockage series or opening urban state')
    if drain_m3_h:
        _check_site(catalogue, 'earth.storm-drainage', site)
    street, stored, soil = opening.street_m3, opening.stored_m3, opening.infiltrated_m3
    rows = []
    for rain, obstruction in zip(runoff.hourly_m3, blocked):
        infiltration = min(rain, infiltration_m3_h, soil_capacity_m3 - soil)
        soil += infiltration
        excess = rain - infiltration
        prior = stored
        captured = 0
        if storage_m3:
            tank = catchment(catalogue, site, capacity_m3=storage_m3, opening_m3=stored,
                             runoff_m3=excess, capture_limit_m3=intake_m3_h, evaporation_m3=0, claims={})
            captured, stored, excess = tank['captured_m3'], tank['closing_m3'], tank['gauge_m3']
        street += excess
        capacity = drain_m3_h * (1 - obstruction)
        drained = min(street, capacity)
        street -= drained
        # Hold new captures at least one hour; release prior water through spare outlet capacity.
        released = min(prior, release_m3_h, capacity - drained)
        stored -= released
        rows.append(dict(infiltration_m3=infiltration, captured_m3=captured, released_m3=released,
                         street_m3=street, stored_m3=stored, discharge_m3=drained + released))
    discharge = Hydrograph(runoff.gauge, runoff.source, runoff.start, tuple(r['discharge_m3'] for r in rows))
    return dict(rows=rows, closing=UrbanState(street, stored, soil), discharge=discharge)


@dataclass(frozen=True)
class RiverState:
    town_m3: float = 0
    plain_m3: float = 0

    def __post_init__(self):
        _nonnegative(self.town_m3, self.plain_m3)


def river(catalogue, site, *, upstream, local, opening, channel_m3_h, defence_m3_h=0,
          plain_capacity_m3=0, inlet_m3_h=0, return_m3_h=0):
    """One upstream source only. Local tributary volumes exclude that source."""
    _nonnegative(channel_m3_h, defence_m3_h, plain_capacity_m3, inlet_m3_h, return_m3_h)
    if not isinstance(upstream, Hydrograph) or not isinstance(local, Hydrograph) or upstream.source == local.source:
        raise ValueError('Expected one upstream record and a separate local contribution')
    if (upstream.gauge != local.gauge or upstream.start != local.start
            or len(upstream.hourly_m3) != len(local.hourly_m3)):
        raise ValueError('Flows must meet at the same gauge over the same hours')
    if opening.plain_m3 > plain_capacity_m3:
        raise ValueError('Opening floodplain storage exceeds connected space')
    if defence_m3_h:
        _check_site(catalogue, 'earth.defence-service', site)
    if plain_capacity_m3:
        _check_site(catalogue, 'earth.floodplain-storage', site)
    town, plain = opening.town_m3, opening.plain_m3
    capacity = channel_m3_h + defence_m3_h
    rows = []
    for source, tributary in zip(upstream.hourly_m3, local.hourly_m3):
        incoming = source + tributary
        excess = max(0, incoming - capacity)
        diverted = min(excess, inlet_m3_h, plain_capacity_m3 - plain)
        plain += diverted
        overtopped = excess - diverted
        town += overtopped
        # Recession uses only spare channel space. Town drains before the plain.
        spare = max(0, capacity - incoming)
        drained = min(town, spare)
        town -= drained
        returned = min(plain, return_m3_h, spare - drained)
        plain -= returned
        rows.append(dict(incoming_m3=incoming, diverted_m3=diverted, overtopped_m3=overtopped,
                         town_m3=town, plain_m3=plain, returned_m3=returned,
                         outflow_m3=min(incoming, capacity) + drained + returned))
    return dict(rows=rows, closing=RiverState(town, plain))


def exposure(volumes_m3, *, area_m2, thresholds_m):
    """Uniform ponding area and named floor thresholds; no damage or casualty inference."""
    _nonnegative(area_m2, *volumes_m3, *thresholds_m.values())
    if not area_m2 or not volumes_m3:
        raise ValueError('Expected positive ponding area and hourly closing volumes')
    depths = [v / area_m2 for v in volumes_m3]
    return dict(peak_m=max(depths), hours_above={name: sum(d > sill for d in depths)
                                                for name, sill in thresholds_m.items()})
