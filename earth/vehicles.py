"""Stage 4D.5b: one grid-connected depot, explicit hourly parking and departure plans."""
from dataclasses import dataclass, field, replace
from math import fsum

from flexibility import Battery
from pilot import missing, missing_by_scope
from storage import Store, _nonnegative


@dataclass(frozen=True)
class RoadPack:
    capacity_kwh: float
    stored_kwh: float
    charge_kw: float           # Meter side
    charge_efficiency: float
    reserve_kwh: float = 0     # Minimum remaining after travel
    export_kw: float = 0       # Zero for a one-way vehicle
    export_efficiency: float = 1
    consent: bool = False

    def __post_init__(self):
        _nonnegative(self.capacity_kwh, self.stored_kwh, self.charge_kw, self.reserve_kwh, self.export_kw)
        if max(self.stored_kwh, self.reserve_kwh) > self.capacity_kwh:
            raise ValueError('Inventory or reserve exceeds pack capacity')
        if not 0 < self.charge_efficiency <= 1 or not 0 < self.export_efficiency <= 1:
            raise ValueError('Invalid vehicle conversion efficiency')
        if not isinstance(self.consent, bool):
            raise ValueError('Expected explicit export consent')


@dataclass(frozen=True)
class DepotHour:
    parked: tuple = ()  # Compatible vehicles requesting service in priority order.
    trips: dict = field(default_factory=dict)  # Pack ID -> battery kWh due at start.
    plugs: int = 0
    plug_kw: float = 0
    feeder_kw: float = 0
    other_kw: float = 0
    export_request_kw: float = 0
    export_limit_kw: float = 0  # Lesser of physical and contracted export headroom.

    def __post_init__(self):
        _nonnegative(self.plug_kw, self.feeder_kw, self.other_kw, self.export_request_kw,
                     self.export_limit_kw, *self.trips.values())
        if type(self.plugs) is not int or self.plugs < 0:
            raise ValueError('Invalid plug count')
        if len(set(self.parked)) != len(self.parked) or set(self.parked) & self.trips.keys():
            raise ValueError('A pack cannot occupy two bays or travel while parked')


def _road(assets, key):
    if not isinstance(assets.get(key), RoadPack):
        raise ValueError(f'Not an active road pack: {key}')
    return assets[key]


def run_depot(catalogue, site, assets, hours):
    """One direction per hour, no mid-hour plug swaps. Missed trips consume no energy.

    Export protects all remaining declared trips without relying on future recharging.
    Return a new physical-ID registry; use it for the next schedule.
    """
    hours = list(hours)
    if not hours:
        raise ValueError('Empty depot schedule')
    remaining = {}
    for hour in hours:
        for key, need in hour.trips.items():
            remaining[key] = remaining.get(key, 0) + need
    fleet = assets.copy()
    rows = []
    for hour in hours:
        missed, driven = {}, {}
        for key, need in hour.trips.items():
            pack = _road(fleet, key)
            remaining[key] = max(0, remaining[key] - need)
            gap = need + pack.reserve_kwh - pack.stored_kwh
            if gap > 1e-9:
                missed[key] = gap
            else:
                driven[key] = need
                fleet[key] = replace(pack, stored_kwh=max(0, pack.stored_kwh - need))

        exporting = hour.export_request_kw > 0
        action = 'earth.export-vehicles' if exporting else 'earth.charge-vehicles'
        blocked = missing(catalogue, action, 'operate', site, 'site') if hour.parked else []
        if exporting:
            headroom = min(hour.export_request_kw, hour.export_limit_kw)
        else:
            headroom = max(0, hour.feeder_kw - hour.other_kw) if 'earth.feeder-import' in site else 0
        flows, losses = {}, {}
        for key in hour.parked:
            pack = _road(fleet, key)
            if blocked or len(flows) >= hour.plugs or headroom <= 0:
                continue
            limit = min(headroom, hour.plug_kw)
            if exporting:
                if not pack.consent:
                    continue
                spare = max(0, pack.stored_kwh - pack.reserve_kwh - remaining.get(key, 0))
                meter = min(limit, pack.export_kw, spare * pack.export_efficiency)
                delta = -meter / pack.export_efficiency
            else:
                space = pack.capacity_kwh - pack.stored_kwh
                meter = min(limit, pack.charge_kw, space / pack.charge_efficiency)
                delta = meter * pack.charge_efficiency
            if meter <= 1e-12:
                continue
            flows[key] = meter
            losses[key] = abs(meter - abs(delta))
            headroom -= meter
            fleet[key] = replace(pack, stored_kwh=min(pack.capacity_kwh, max(0, pack.stored_kwh + delta)))
        total = fsum(flows.values())
        rows.append({'blocked': blocked, 'by_pack_kwh': flows, 'loss_kwh': fsum(losses.values()),
                     'import_kwh': 0 if exporting else total, 'export_kwh': total if exporting else 0,
                     'unfilled_export_kwh': hour.export_request_kw - (total if exporting else 0),
                     'driven_kwh': driven, 'missed_kwh': missed})
    return {'assets': fleet, 'hours': rows}


def retire_pack(catalogue, region, assets, key, *, stationary=None, passed=False):
    """Replace one depleted road pack by a tested stationary unit or recycling record."""
    pack = _road(assets, key)
    if pack.stored_kwh:
        raise ValueError('Account for remaining usable energy before retirement')
    action = 'earth.pack-recycling' if stationary is None else 'earth.pack-reuse'
    blocked = missing_by_scope(catalogue, action, 'start', {'site': {'earth.road-battery'}, 'region': region})
    if blocked:
        raise ValueError('Missing retirement conditions: ' + '; '.join(blocked))
    if stationary is None:
        return assets | {key: 'recycling'}
    if passed is not True or not isinstance(stationary, Store) or not 0 < stationary.capacity_kwh <= pack.capacity_kwh:
        raise ValueError('Expected passed test and verified stationary rating')
    return assets | {key: Battery(stationary, 0)}
