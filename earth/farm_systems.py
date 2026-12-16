"""Illustrative seasonal herd, electric field work and paired land-use comparisons."""

from farming import planting
from flexibility import _check_site, reschedule
from pilot import dispatch
from storage import Hour, _nonnegative


def herd(*, residues_t, retained_t, fed_t, fuel_t, forage_t, reserve_t, imports_t,
         animals, feed_t_head, enteric_kg_head, storage_ch4_kg, excreted_p_kg_head,
         collected_fraction, storage_loss_p_kg):
    """One period. Feed is usable dry matter; P is elemental and methane is kg CH4."""
    _nonnegative(residues_t, retained_t, fed_t, fuel_t, forage_t, reserve_t, imports_t,
                 feed_t_head, enteric_kg_head, storage_ch4_kg, excreted_p_kg_head,
                 collected_fraction, storage_loss_p_kg)
    if type(animals) is not int or animals < 0 or not feed_t_head or collected_fraction > 1:
        raise ValueError('Invalid herd, ration or collection fraction')
    unused = residues_t - (retained_t + fed_t + fuel_t)
    need = animals * feed_t_head
    if unused < 0 or reserve_t > forage_t or fed_t > need:
        raise ValueError('Residues, reserve or ration overallocated')
    available = forage_t - reserve_t + imports_t + fed_t
    if available < need:
        raise ValueError('Feed deficit: reduce herd or supply additional feed')
    excreted = animals * excreted_p_kg_head
    collected = excreted * collected_fraction
    if storage_loss_p_kg > collected or (storage_ch4_kg and not (animals and collected_fraction)):
        raise ValueError('Storage flows require collected manure from this herd')
    enteric = animals * enteric_kg_head
    return dict(unallocated_residues_t=unused, feed_used_t=need, surplus_feed_t=available - need,
                enteric_ch4_kg=enteric, storage_ch4_kg=storage_ch4_kg, methane_kg=enteric + storage_ch4_kg,
                uncollected_p_kg=excreted - collected, storage_loss_p_kg=storage_loss_p_kg,
                treatment_p_kg=collected - storage_loss_p_kg)


def field_day(catalogue, site, *, baseline_kw, pump_kw, pump_deadline, pump_limit_kw, feeder_kw,
              pack, departure, rain, duty_kwh, ha_per_hour, consent):
    """One parked machine charges until departure. Only complete hourly passes count."""
    _check_site(catalogue, 'earth.field-work', site)
    if 'earth.feeder-import' not in site:
        raise ValueError('Missing grid connection')
    _nonnegative(duty_kwh, ha_per_hour)
    if (any(type(t) is not int for t in (departure, rain, pump_deadline))
            or not 0 <= departure < rain <= len(pump_kw) or not duty_kwh or not ha_per_hour):
        raise ValueError('Invalid work window or hourly duty')
    # Consent is required to move a job, not to follow the original timetable.
    unchanged = list(baseline_kw) == list(pump_kw)
    hours = reschedule([Hour(0, kw) for kw in baseline_kw], baseline_kw=baseline_kw,
                       proposed_kw=pump_kw, release=0, deadline=pump_deadline,
                       max_kw=pump_limit_kw, feeder_kw=feeder_kw, consent=unchanged or consent)
    stored = pack.stored_kwh
    imports, worked = [], 0
    for i, hour in enumerate(hours):
        charge = 0
        if i < departure:
            charge = min(pack.charge_kw, feeder_kw - hour.demand_kw,
                         (pack.capacity_kwh - stored) / pack.charge_efficiency)
            stored = min(pack.capacity_kwh, stored + charge * pack.charge_efficiency)
        elif i < rain and stored >= pack.reserve_kwh + duty_kwh:
            stored -= duty_kwh
            worked += 1
        imports.append(hour.demand_kw + charge)
    return dict(imports_kwh=imports, pump_kwh=sum(pump_kw), closing_kwh=stored,
                worked_ha=worked * ha_per_hour, missed_ha=(rain - departure - worked) * ha_per_hour)


def parcel(catalogue, site, *, land_ha, belt_ha, dedicated_pv_ha, shared_ha, open_crop,
           shaded_crop, moisture_mm, open_kw_ha, raised_kw_ha, load_kw, feeder_kw, contract_kw):
    """One season of crops and one representative online solar hour on the same parcel."""
    _nonnegative(land_ha, belt_ha, dedicated_pv_ha, shared_ha, open_kw_ha, raised_kw_ha,
                 load_kw, feeder_kw, contract_kw)
    if shared_ha and 'earth.array-clearance' not in site:
        raise ValueError('Unqualified machinery clearance on shared land')
    open_ha = land_ha - (belt_ha + dedicated_pv_ha + shared_ha)
    if open_ha < 0 or open_crop.requested_ha > open_ha or shaded_crop.requested_ha > shared_ha:
        raise ValueError('Parcel or crop area overallocated')
    crop = planting({'open': open_crop, 'shared': shaded_crop}, land_ha=land_ha - dedicated_pv_ha,
                    belt_ha=belt_ha, moisture_mm=moisture_mm, cover_use_mm=0)
    available = dedicated_pv_ha * open_kw_ha + shared_ha * raised_kw_ha
    power = dispatch(catalogue, dict(grid_online=True, qualified=site, available_kw=available,
                                    load_kw=load_kw, feeder_kw=feeder_kw, contract_kw=contract_kw,
                                    batteries={}, aggregate=[]))
    return dict(crop=crop, power=power, available_kw=available,
                delivered_kwh=power['local_kwh'] + power['export_kwh'])
