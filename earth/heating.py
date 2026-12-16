"""Stage 4D.4b: local electric heating schedules and a separate district supply hour."""
from dataclasses import dataclass
from math import isfinite

from flexibility import _check_site, thermal_hour
from storage import _nonnegative


@dataclass(frozen=True)
class Tank:
    capacity_kwh_th: float  # Deliverable inventory; debit cycle losses on charge.
    charge_kw_th: float     # Input before cycle losses.
    discharge_kw_th: float
    temperature_c: float
    efficiency: float = 1
    hourly_loss: float = 0

    def __post_init__(self):
        _nonnegative(self.capacity_kwh_th, self.charge_kw_th, self.discharge_kw_th)
        if not isfinite(self.temperature_c) or not 0 < self.efficiency <= 1 or not 0 <= self.hourly_loss <= 1:
            raise ValueError('Invalid tank temperature, efficiency or standing loss')


@dataclass(frozen=True)
class HeatHour:
    demand_kw_th: float
    feeder_kw: float  # Remaining after unrelated loads.
    cop: float
    output_kw_th: float  # Available at this weather and supply temperature.
    required_c: float
    auxiliary_kw: float = 0  # Fixed running load outside COP.
    charge_kw_th: float = 0
    electric_limit_kw: float | None = None  # Optional tighter schedule, including auxiliaries.

    def __post_init__(self):
        _nonnegative(self.demand_kw_th, self.feeder_kw, self.output_kw_th,
                     self.auxiliary_kw, self.charge_kw_th)
        if self.electric_limit_kw is not None:
            _nonnegative(self.electric_limit_kw)
        if not isfinite(self.required_c) or not isfinite(self.cop) or self.cop <= 0:
            raise ValueError('Invalid service temperature or COP')


def heat_hours(catalogue, site, heater, hours, *, tank=None, opening_kwh_th=0):
    """Direct heat first, then cover deficits from storage or charge with spare capacity."""
    if heater not in {'resistance', 'earth.air-pump', 'earth.ground-pump'}:
        raise ValueError('Unknown heater')
    if heater != 'resistance' and heater not in site:
        raise ValueError('Missing commissioned heater: ' + heater)
    if heater == 'earth.ground-pump' and 'earth.shallow-loop' not in site:
        raise ValueError('Missing ground loop')
    _nonnegative(opening_kwh_th)
    if tank is None and opening_kwh_th:
        raise ValueError('No tank for opening heat')
    stored = opening_kwh_th
    rows = []
    for hour in hours:
        if heater == 'resistance' and hour.cop != 1:
            raise ValueError('Resistance heat requires COP 1')
        if hour.charge_kw_th and tank is None:
            raise ValueError('No tank for charging')
        limit = hour.feeder_kw if 'earth.feeder-import' in site else 0
        if hour.electric_limit_kw is not None:
            limit = min(limit, hour.electric_limit_kw)
        output = min(hour.output_kw_th, max(0, limit - hour.auxiliary_kw) * hour.cop)
        direct = min(hour.demand_kw_th, output)
        deficit = hour.demand_kw_th - direct
        discharge = charge = loss = 0
        if tank is not None:
            offer = min(hour.charge_kw_th, tank.charge_kw_th, output - direct)
            balance = thermal_hour(catalogue, site, opening_kwh_th=stored,
                                   capacity_kwh_th=tank.capacity_kwh_th,
                                   electric_offer_kwh=offer / hour.cop, cop=hour.cop * tank.efficiency,
                                   loss_fraction=tank.hourly_loss, store_c=tank.temperature_c,
                                   required_c=hour.required_c,
                                   demand_kwh_th=min(deficit, tank.discharge_kw_th))
            charge = balance['electric_used_kwh'] * hour.cop
            discharge = balance['served_kwh_th']
            loss = balance['loss_kwh_th'] + charge * (1 - tank.efficiency)
            stored = balance['closing_kwh_th']
        electric = (direct + charge) / hour.cop
        rows.append({'electric_kwh': electric + (hour.auxiliary_kw if electric else 0),
                     'direct_kwh_th': direct, 'charge_kwh_th': charge, 'loss_kwh_th': loss,
                     'discharge_kwh_th': discharge, 'closing_kwh_th': stored,
                     'served_kwh_th': direct + discharge, 'unserved_kwh_th': deficit - discharge})
    if not rows:
        raise ValueError('No heating hours')
    return rows


def district_hour(catalogue, site, *, demand_kw_th, source_kw_th, supply_c, required_c,
                  mains_kw_th, loss_fraction, recovered=False, internal_reuse_kw_th=0):
    """One heat source. Supply temperature is measured at the customer interface."""
    _nonnegative(demand_kw_th, source_kw_th, mains_kw_th, internal_reuse_kw_th)
    if not all(map(isfinite, (supply_c, required_c))) or not 0 <= loss_fraction < 1:
        raise ValueError('Invalid district temperature or loss')
    if not isinstance(recovered, bool) or internal_reuse_kw_th > source_kw_th:
        raise ValueError('Invalid heat source or internal allocation')
    _check_site(catalogue, 'earth.district-thermal-service', site - {'earth.cooling-mains'})
    if recovered:
        _check_site(catalogue, 'earth.transfer-heat', site)
    surplus = source_kw_th - internal_reuse_kw_th
    sent = min(surplus, mains_kw_th, demand_kw_th / (1 - loss_fraction)) if supply_c >= required_c else 0
    delivered = min(demand_kw_th, sent * (1 - loss_fraction))
    return {'sent_kwh_th': sent, 'loss_kwh_th': sent - delivered, 'served_kwh_th': delivered,
            'unserved_kwh_th': demand_kw_th - delivered, 'unused_kwh_th': surplus - sent}
