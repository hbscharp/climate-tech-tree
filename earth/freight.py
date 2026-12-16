"""Stage 4D.5c: delivery, shared rail paths, port electricity and route fuel fixtures."""
from dataclasses import dataclass
from math import ceil, fsum

from pilot import missing
from storage import _nonnegative


def _count(*values):
    if any(type(n) is not int or n < 0 for n in values):
        raise ValueError('Expected nonnegative whole counts')


def loads(units, *, unit_kg, unit_litres, payload_kg, space_litres):
    """Pack one compatible consignment into identical vehicles, without splitting units."""
    _count(units, unit_kg, unit_litres, payload_kg, space_litres)
    if not unit_kg or not unit_litres:
        raise ValueError('Expected positive unit mass and volume')
    capacity = min(payload_kg // unit_kg, space_litres // unit_litres)
    if not capacity:
        raise ValueError('No unit fits')
    full, tail = divmod(units, capacity)
    return [capacity] * full + ([tail] if tail else [])


@dataclass(frozen=True)
class Run:
    units: int
    arrival: int  # Minutes since dispatch, including handling and transfers.
    loaded_km: float
    empty_km: float
    cold_log: tuple = ()  # Hourly rows from cooling.temperatures, through receipt.

    def __post_init__(self):
        _count(self.units, self.arrival)
        _nonnegative(self.loaded_km, self.empty_km)


def deliveries(manifest, departure, *, unit_kg, deadline, chilled=False):
    """Match a single departure wave by pack ID to a vehicles.run_depot row."""
    _count(unit_kg, deadline)
    if not unit_kg or not isinstance(chilled, bool):
        raise ValueError('Invalid cargo specification')
    driven, missed = departure['driven_kwh'], departure['missed_kwh']
    if driven.keys() & missed.keys() or manifest.keys() != driven.keys() | missed.keys():
        raise ValueError('Manifest must match the departure wave exactly')
    counts = dict(accepted=0, late=0, unverified=0, not_sent=0)
    for key, run in manifest.items():
        if key in missed:
            outcome = 'not_sent'
        elif run.arrival > deadline:
            outcome = 'late'
        elif chilled and (len(run.cold_log) < max(1, ceil(run.arrival / 60)) or
                          not all(row['available'] for row in run.cold_log)):
            outcome = 'unverified'
        else:
            outcome = 'accepted'
        counts[outcome] += run.units
    return {'units': counts, 'accepted_tonnes': counts['accepted'] * unit_kg / 1000,
            'loaded_km': fsum(manifest[i].loaded_km for i in driven),
            'empty_km': fsum(manifest[i].empty_km for i in driven),
            'traction_and_aux_kwh': fsum(driven.values())}


def rail_slots(catalogue, region, open_slots, requests):
    """Allocate named paths once, in request order; each request is (service, slot)."""
    free = set(open_slots)
    assigned, refused = {}, {}
    for key, (service, slot) in requests.items():
        if service not in {'earth.passenger-rail', 'earth.rail-freight'}:
            raise ValueError('Unknown rail service')
        gates = missing(catalogue, service, 'operate', region, 'region')
        gates.extend(e['target'] for e in catalogue['relationships'] if e['from'] == service
                     and e['type'] == 'reserves' and e['target'] not in region)
        if gates:
            refused[key] = gates
        elif slot not in free:
            refused[key] = ['path unavailable']
        else:
            assigned[key] = slot
            free.remove(slot)
    return {'assigned': assigned, 'refused': refused, 'remaining': free}


@dataclass(frozen=True)
class Ferry:
    capacity_kwh: float
    opening_kwh: float
    charge_kw: float
    efficiency: float
    crossing_kwh: float
    reserve_kwh: float

    def __post_init__(self):
        _nonnegative(self.capacity_kwh, self.opening_kwh, self.charge_kw, self.crossing_kwh, self.reserve_kwh)
        if self.opening_kwh > self.capacity_kwh or not 0 < self.efficiency <= 1:
            raise ValueError('Invalid ferry inventory or efficiency')


def turnaround(catalogue, site, ferries, *, hours, feeder_kw, hotel_kw):
    """One common berth window. Hotel load first, then charge to crossing plus reserve."""
    _nonnegative(hours, feeder_kw, hotel_kw)
    if not hours:
        raise ValueError('Empty turnaround')
    power = feeder_kw if 'earth.feeder-import' in site else 0
    hotel = min(power, hotel_kw) if 'earth.berth-supply' in site else 0
    remaining = (power - hotel) * hours
    connected = not missing(catalogue, 'earth.charge-ferries', 'operate', site, 'site')
    rows = {}
    for key, ferry in ferries.items():
        need = ferry.crossing_kwh + ferry.reserve_kwh
        space = max(0, min(ferry.capacity_kwh, need) - ferry.opening_kwh)
        meter = min(remaining, ferry.charge_kw * hours, space / ferry.efficiency) if connected else 0
        remaining -= meter
        stored = ferry.opening_kwh + meter * ferry.efficiency
        sails = stored + 1e-9 >= need
        rows[key] = {'meter_kwh': meter, 'loss_kwh': meter * (1 - ferry.efficiency), 'sails': sails,
                     'closing_kwh': max(0, stored - (ferry.crossing_kwh if sails else 0))}
    return {'hotel_kwh': hotel * hours, 'hotel_gap_kwh': (hotel_kw - hotel) * hours, 'ferries': rows}


def sailing_plan(*, cycle_days, interval_days, ships, departures, fuel_per_sailing):
    """Repeated route with an even headway and a full round-trip cycle including port time."""
    _count(ships, departures)
    _nonnegative(cycle_days, interval_days, fuel_per_sailing)
    if not cycle_days or not interval_days:
        raise ValueError('Expected positive cycle and interval')
    slots = ceil(cycle_days / interval_days)
    required = min(departures, slots)
    cycles, tail = divmod(departures, slots)
    operated = cycles * min(ships, required) + min(ships, tail)
    return {'ships_needed': required, 'operated': operated, 'missed': departures - operated,
            'fuel_kwh': operated * fuel_per_sailing}


def flight_plan(*, travellers, alternatives, flights, seats, fuel_per_flight):
    """Alternatives are verified completed substitutions, not potential rail capacity."""
    _count(travellers, alternatives, flights, seats)
    _nonnegative(fuel_per_flight)
    if alternatives > travellers:
        raise ValueError('More substitutions than travellers')
    passengers = min(travellers - alternatives, flights * seats)
    return {'passengers': passengers, 'unserved': travellers - alternatives - passengers,
            'fuel_kwh': flights * fuel_per_flight}


def allocate_fuel(catalogue, region, *, stock_kwh, demands, compatible):
    """One qualified fuel batch, in energy units. Dictionary order sets priority."""
    _nonnegative(stock_kwh, *demands.values())
    compatible = set(compatible)
    if not demands.keys() <= {'marine', 'aviation'} or not compatible <= demands.keys():
        raise ValueError('Unknown fuel use')
    if missing(catalogue, 'earth.transport-fuel', 'operate', region, 'region'):
        raise ValueError('Unqualified transport fuel')
    remaining = stock_kwh
    allocated, residual = {}, {}
    for mode, need in demands.items():
        used = min(remaining, need) if mode in compatible else 0
        allocated[mode] = used
        residual[mode] = need - used
        remaining -= used
    return {'allocated_kwh': allocated, 'residual_kwh': residual, 'closing_kwh': remaining}
