"""One seasonal river reach and an active groundwater store. All volumes in m³."""

from dataclasses import dataclass

from flexibility import _check_site
from storage import _nonnegative


@dataclass(frozen=True)
class Stores:
    aquifer_m3: float = 0
    delayed_return_m3: float = 0
    pending_recharge_m3: float = 0

    def __post_init__(self):
        _nonnegative(self.aquifer_m3, self.delayed_return_m3, self.pending_recharge_m3)


@dataclass(frozen=True)
class Well:
    request_m3: float
    permit_m3: float
    protected_m3: float
    pump_kwh: float
    head_m: float
    efficiency: float

    def __post_init__(self):
        _nonnegative(self.request_m3, self.permit_m3, self.protected_m3, self.pump_kwh, self.head_m)
        if not self.head_m or not 0 < self.efficiency <= 1:
            raise ValueError('Expected positive total head and pump efficiency at most one')


def season(catalogue, site, *, opening, inflow_m3, diversion_m3, permit_m3, crop_m3,
           evaporation_m3, minimum_m3, delayed_m3=0, degraded_m3=0, seepage_m3=0,
           natural_recharge_m3=0, baseflow_m3=0, verified_m3=0, nonrecoverable_m3=0, well=None,
           recharge_request_m3=0, recharge_limit_m3=0, source_passed=False):
    """Audit actual irrigation, then limit optional recharge to surplus usable flow.

    Prior field returns reach the gauge this season. Unresolved subsurface
    transfers stay pending rather than becoming usable water or presumed losses.
    """
    _nonnegative(inflow_m3, diversion_m3, permit_m3, crop_m3, evaporation_m3, minimum_m3,
                 delayed_m3, degraded_m3, seepage_m3, natural_recharge_m3, baseflow_m3,
                 verified_m3, nonrecoverable_m3, recharge_request_m3, recharge_limit_m3)
    pending = opening.pending_recharge_m3 - (verified_m3 + nonrecoverable_m3)
    if not isinstance(source_passed, bool) or pending < 0:
        raise ValueError('Invalid source decision or unbacked recharge credit')
    active = opening.aquifer_m3 + natural_recharge_m3 + verified_m3 - baseflow_m3
    if active < 0 or diversion_m3 > inflow_m3 + baseflow_m3:
        raise ValueError('Baseflow or diversion exceeds upstream supply')

    pumped = used = unmet = 0
    if well is not None:
        _check_site(catalogue, 'earth.well-pumping', site)
        # Water density 1,000 kg/m³; 3.6 MJ per kWh. Head is fixed for this duty.
        kwh_m3 = 1000 * 9.81 * well.head_m / (3600000 * well.efficiency)
        pumped = min(well.request_m3, well.permit_m3, max(0, active - well.protected_m3),
                     well.pump_kwh / kwh_m3)
        used = pumped * kwh_m3
        unmet = well.request_m3 - pumped

    applied = diversion_m3 + pumped
    depleted = crop_m3 + evaporation_m3
    returned = applied - (depleted + delayed_m3 + degraded_m3 + seepage_m3)
    if returned < 0:
        raise ValueError('Consumption and return paths exceed actual field supply')
    usable = inflow_m3 + baseflow_m3 - diversion_m3 + returned + opening.delayed_return_m3
    recharge = 0
    if recharge_request_m3 and source_passed:
        _check_site(catalogue, 'earth.recharge-flow', site)
        recharge = min(recharge_request_m3, recharge_limit_m3, max(0, usable - minimum_m3))
    usable -= recharge
    closing = Stores(active - pumped, delayed_m3, pending + recharge + seepage_m3)
    return dict(closing=closing, pumped_m3=pumped, pump_used_kwh=used, unmet_pump_m3=unmet,
                applied_m3=applied, depletion_m3=depleted, immediate_return_m3=returned,
                managed_recharge_m3=recharge, nonrecoverable_m3=nonrecoverable_m3,
                gauge_m3=usable + degraded_m3, usable_m3=usable,
                shortfall_m3=max(0, minimum_m3 - usable), permit_excess_m3=max(0, diversion_m3 - permit_m3))


def gauge_check(expected_m3, reading_m3, tolerance_m3):
    """Compare physical flow, not the quality-adjusted service volume."""
    _nonnegative(expected_m3, tolerance_m3)
    if reading_m3 is None:
        return 'missing'
    _nonnegative(reading_m3)
    return 'consistent' if abs(expected_m3 - reading_m3) <= tolerance_m3 else 'disputed'


def level_change(opening, closing, *, area_m2, specific_yield):
    """Uniform unconfined aquifer only; exclude water still in transit."""
    _nonnegative(area_m2)
    if not area_m2 or not 0 < specific_yield <= 1:
        raise ValueError('Expected surveyed area and specific yield in (0, 1]')
    return (closing.aquifer_m3 - opening.aquifer_m3) / (area_m2 * specific_yield)
