"""Stage 4D.4c: hourly sensible cooling of one room or refrigerated enclosure."""
from dataclasses import dataclass
from math import expm1, isfinite

from envelope import Envelope, design_load
from flexibility import _check_site, thermal_hour
from pilot import missing
from storage import _nonnegative


@dataclass(frozen=True)
class Zone:
    envelope: Envelope
    capacity_kwh_k: float
    target_c: float
    limit_c: float
    output_kw_th: float
    cop: float
    shade_fraction: float = 0
    fresh_l_s: float = 0
    purge_l_s: float = 0

    def __post_init__(self):
        _nonnegative(self.output_kw_th, self.fresh_l_s, self.purge_l_s)
        if not all(map(isfinite, (self.capacity_kwh_k, self.target_c, self.limit_c, self.cop))):
            raise ValueError('Expected finite zone parameters')
        if self.capacity_kwh_k <= 0 or self.cop <= 0 or self.target_c > self.limit_c:
            raise ValueError('Invalid thermal capacity, COP or temperature band')
        if not 0 <= self.shade_fraction <= 1:
            raise ValueError('Invalid shade fraction')


@dataclass(frozen=True)
class CoolingHour:
    outdoor_c: float
    electric_kwh: float  # Already allocated to this service, not a new grid withdrawal.
    solar_kw: float = 0
    internal_kw: float = 0
    clean_air: bool = True
    reachable: bool = True
    occupied: bool = True
    district_kwh_th: float = 0  # Separate metered cooling offer at the customer.

    def __post_init__(self):
        _nonnegative(self.electric_kwh, self.solar_kw, self.internal_kw, self.district_kwh_th)
        if not isfinite(self.outdoor_c) or not all(isinstance(x, bool) for x in
                                                   (self.clean_air, self.reachable, self.occupied)):
            raise ValueError('Invalid weather or service status')


def temperatures(catalogue, site, service, zone, hours, *, opening_c):
    """Exact one-hour response to constant conditions; report end-of-hour excursions."""
    if service not in {'earth.refuge', 'earth.cold-chain'} or not isfinite(opening_c):
        raise ValueError('Invalid service or opening temperature')
    refuge = service == 'earth.refuge'
    ready = not missing(catalogue, service, 'operate', site, 'site')
    active = 'earth.cooling-ready' in site if refuge else ready
    indoor = opening_c
    records = []
    for hour in hours:
        purge = zone.purge_l_s if hour.clean_air and hour.outdoor_c < indoor else 0
        load = design_load(zone.envelope, site, indoor_c=indoor, outdoor_c=hour.outdoor_c,
                           fresh_l_s=zone.fresh_l_s + purge, required_l_s=zone.fresh_l_s,
                           solar_kw=hour.solar_kw, shade_fraction=zone.shade_fraction,
                           internal_kw=hour.internal_kw)
        conductance = load['loss_w_k'] / 1000
        # Integrate C dT/dt = gains + H(outdoor - T) - cooling, including H = 0.
        response = (-expm1(-conductance / zone.capacity_kwh_k) / conductance
                    if conductance else 1 / zone.capacity_kwh_k)
        free = indoor + response * (load['cooling_kw_th'] - load['heating_kw_th'])
        need = max(0, (free - zone.target_c) / response)
        limit = min(need, zone.output_kw_th) if active else 0
        district = min(limit, hour.district_kwh_th)
        local = min(limit - district, hour.electric_kwh * zone.cop)
        indoor = free - response * (district + local)
        above = indoor > zone.limit_c + 1e-9
        records.append({'closing_c': indoor, 'above_limit': above, 'purge_l_s': purge,
                        'occupied_above': hour.occupied and above,
                        'available': ready and (not refuge or hour.reachable) and not above,
                        'electric_used_kwh': local / zone.cop, 'district_used_kwh_th': district})
    if not records:
        raise ValueError('No cooling hours')
    return records


def district_cooling(catalogue, site, *, demand_kw_th, plant_kw_th, mains_kw_th, loss_fraction,
                     supply_c, required_c, tank=None, opening_kwh_th=0):
    """One hour of chilled mains plus optional precharged customer storage, no recharge."""
    _check_site(catalogue, 'earth.district-thermal-service', site - {'earth.heating-mains'})
    _nonnegative(demand_kw_th, plant_kw_th, mains_kw_th, opening_kwh_th)
    if not all(map(isfinite, (supply_c, required_c))) or not 0 <= loss_fraction < 1:
        raise ValueError('Invalid cooling temperature or loss')
    if tank is None and opening_kwh_th:
        raise ValueError('No store for opening cooling')
    sent = min(plant_kw_th, mains_kw_th, demand_kw_th / (1 - loss_fraction)) if supply_c <= required_c else 0
    delivered = min(demand_kw_th, sent * (1 - loss_fraction))
    gap = demand_kw_th - delivered
    discharge = closing = loss = 0
    if tank is not None:
        balance = thermal_hour(catalogue, site, opening_kwh_th=opening_kwh_th,
                               capacity_kwh_th=tank.capacity_kwh_th, electric_offer_kwh=0, cop=1,
                               loss_fraction=tank.hourly_loss, store_c=tank.temperature_c,
                               required_c=required_c, demand_kwh_th=min(gap, tank.discharge_kw_th),
                               cooling=True)
        discharge = balance['served_kwh_th']
        closing = balance['closing_kwh_th']
        loss = balance['loss_kwh_th']
    return {'sent_kwh_th': sent, 'line_loss_kwh_th': sent - delivered, 'discharge_kwh_th': discharge,
            'served_kwh_th': delivered + discharge, 'unserved_kwh_th': gap - discharge,
            'closing_kwh_th': closing, 'storage_loss_kwh_th': loss}
