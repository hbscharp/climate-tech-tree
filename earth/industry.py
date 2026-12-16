"""Stage 4D.6c: linked industrial heat, hydrogen and product balances."""
from math import isfinite

from flexibility import _check_site, hydrogen_balance, thermal_hour
from freight import allocate_fuel
from storage import _nonnegative


def process_hour(catalogue, site, *, source_kw, source_c, demand_kw, required_c, power_kw,
                 lift_kw=0, lift_cop=1, heater_kw=0, heater_c=0, tank=None, opening_kwh_th=0):
    """Direct exchange or tested lift, then precharged storage, then electric resistance.

    Source temperature is useful delivery temperature after exchanger approach.
    Both electric ratings are input limits at the specified operating conditions.
    """
    _nonnegative(source_kw, demand_kw, power_kw, lift_kw, heater_kw, opening_kwh_th)
    if not all(map(isfinite, (source_c, required_c, lift_cop, heater_c))) or lift_cop < 1:
        raise ValueError('Invalid process temperatures or COP')
    if lift_kw and (lift_cop <= 1 or 'earth.process-lift' not in site):
        raise ValueError('Expected a qualified heat pump and COP above one')
    if tank is None and opening_kwh_th:
        raise ValueError('No thermal store')
    direct = compressor = 0
    if source_kw:
        _check_site(catalogue, 'earth.process-heat', site)
        if source_c >= required_c:
            direct = min(source_kw, demand_kw)
        elif lift_kw:
            compressor = min(power_kw, lift_kw, source_kw / (lift_cop - 1), demand_kw / lift_cop)
    extracted = direct + compressor * (lift_cop - 1)
    gap = max(0, demand_kw - direct - compressor * lift_cop)
    discharge = closing = losses = 0
    if tank is not None:
        row = thermal_hour(catalogue, site, opening_kwh_th=opening_kwh_th,
                           capacity_kwh_th=tank.capacity_kwh_th, electric_offer_kwh=0, cop=1,
                           loss_fraction=tank.hourly_loss, store_c=tank.temperature_c,
                           required_c=required_c, demand_kwh_th=min(gap, tank.discharge_kw_th))
        discharge, closing, losses = row['served_kwh_th'], row['closing_kwh_th'], row['loss_kwh_th']
        gap -= discharge
    resistance = 0
    if heater_kw and heater_c >= required_c:
        _check_site(catalogue, 'earth.electric-heat', site)
        resistance = min(gap, heater_kw, power_kw - compressor)
    return {'source_used_kwh_th': extracted, 'surplus_kwh_th': max(0, source_kw - extracted),
            'lift_output_kwh_th': compressor * lift_cop, 'compressor_kwh': compressor,
            'resistance_kwh': resistance, 'remaining_power_kwh': power_kw - compressor - resistance,
            'discharge_kwh_th': discharge, 'closing_kwh_th': closing, 'loss_kwh_th': losses,
            'served_kwh_th': demand_kw - gap + resistance, 'unserved_kwh_th': gap - resistance}


def hydrogen_hour(catalogue, site, *, opening_kwh_h2, capacity_kwh_h2, power_kw, line_kw,
                  efficiency, water_l, litres_per_kwh_h2, demand_kwh_h2, grid_kg_mwh,
                  power_efficiency=.5):
    """One buffered production hour. Fill before withdrawing in declared priority order.

    Requests are already capped by each buyer's plant, feedstocks and delivery limits.
    Efficiency includes compression. Electricity is net of loads already committed.
    """
    _nonnegative(power_kw, line_kw, water_l, litres_per_kwh_h2, grid_kg_mwh, *demand_kwh_h2.values())
    if not 0 < efficiency <= 1 or not litres_per_kwh_h2:
        raise ValueError('Expected efficiency in (0, 1] and positive specific water use')
    if line_kw:
        _check_site(catalogue, 'earth.hydrogen-output', site)
    offer = min(power_kw, line_kw, water_l / litres_per_kwh_h2 / efficiency)
    available = min(capacity_kwh_h2, opening_kwh_h2 + offer * efficiency)
    allocated, unmet = {}, {}
    for use, demand in demand_kwh_h2.items():
        action = 'earth.hydrogen-iron' if use == 'earth.iron-reduction' else use
        if demand:
            _check_site(catalogue, action, site)
        allocated[use] = min(demand, available)
        unmet[use] = demand - allocated[use]
        available -= allocated[use]
    balance = hydrogen_balance(catalogue, site, opening_kwh_h2=opening_kwh_h2,
                               capacity_kwh_h2=capacity_kwh_h2, electric_offer_kwh=offer,
                               storage_efficiency=efficiency, withdrawals_kwh_h2=allocated,
                               power_efficiency=power_efficiency)
    used = balance['electric_used_kwh']
    return balance | {'allocated_kwh_h2': allocated, 'unmet_kwh_h2': unmet,
                      'water_used_l': balance['stored_gain_kwh_h2'] * litres_per_kwh_h2,
                      'remaining_power_kwh': power_kw - used, 'production_co2e_kg': used * grid_kg_mwh / 1000}


def ammonia_batch(hydrogen, *, kwh_h2_per_kg, imports_kg, requests_kg):
    """One seasonal pool of ammonia-equivalent product, not tonnes of elemental N."""
    _nonnegative(kwh_h2_per_kg, imports_kg, *requests_kg.values())
    if not kwh_h2_per_kg or not requests_kg.keys() <= {'farms', 'shipping'}:
        raise ValueError('Invalid ammonia intensity or buyer')
    produced = hydrogen['allocated_kwh_h2'].get('earth.ammonia-synthesis', 0) / kwh_h2_per_kg
    stock = produced + imports_kg
    supplied, unmet = {}, {}
    for buyer, need in requests_kg.items():
        supplied[buyer] = min(need, stock)
        unmet[buyer] = need - supplied[buyer]
        stock -= supplied[buyer]
    return {'produced_kg': produced, 'supplied_kg': supplied, 'unmet_kg': unmet, 'closing_kg': stock}


def synthetic_batch(catalogue, region, hydrogen, *, efficiency, origin, carbon_kg_co2,
                    kg_co2_per_kwh, demands, compatible):
    """One fuel batch. Allocated fuel is burned; stock retains its carbon until use."""
    _nonnegative(carbon_kg_co2, kg_co2_per_kwh)
    if origin not in {'fossil', 'recycled', 'biogenic', 'atmospheric'}:
        raise ValueError('Unknown carbon origin')
    if not 0 < efficiency <= 1 or not kg_co2_per_kwh:
        raise ValueError('Invalid conversion efficiency or carbon intensity')
    feed = hydrogen['allocated_kwh_h2'].get('earth.carbon-synthesis', 0)
    fuel = feed * efficiency
    incorporated = fuel * kg_co2_per_kwh
    if incorporated > carbon_kg_co2:
        raise ValueError('Insufficient carbon feedstock for planned hydrogen withdrawal')
    result = allocate_fuel(catalogue, region, stock_kwh=fuel, demands=demands, compatible=compatible)
    held = result['closing_kwh'] * kg_co2_per_kwh
    return result | {'origin': origin, 'produced_kwh': fuel, 'conversion_loss_kwh': feed - fuel,
                     'unused_feed_kg_co2': carbon_kg_co2 - incorporated,
                     'released_kg_co2': incorporated - held, 'in_product_kg_co2': held}
