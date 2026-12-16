"""Stage 4D.4a: steady sensible loads at a specified indoor temperature."""
from dataclasses import dataclass
from math import isfinite

from storage import _nonnegative


@dataclass(frozen=True)
class Envelope:
    fabric_w_k: float  # Planar assemblies including glazing, excluding junctions.
    bridges_w_k: float
    leakage_l_s: float  # Estimated operating flow, not a pressure-test reading.

    def __post_init__(self):
        _nonnegative(self.fabric_w_k, self.bridges_w_k, self.leakage_l_s)


def design_load(building, site, *, indoor_c, outdoor_c, fresh_l_s, required_l_s,
                recovery=0, fan_kw=0, solar_kw=0, shade_fraction=0, internal_kw=0):
    """One design point, not a temperature trajectory or an HVAC dispatch.

    Solar input is transmitted window gain before external shade. Recovery is
    the effective fraction on balanced ventilation only; zero means bypass.
    """
    _nonnegative(fresh_l_s, required_l_s, fan_kw, solar_kw, internal_kw)
    if not isfinite(indoor_c) or not isfinite(outdoor_c):
        raise ValueError('Expected finite temperatures')
    if not 0 <= recovery <= 1 or not 0 <= shade_fraction <= 1:
        raise ValueError('Expected recovery and shading fractions in [0, 1]')
    if recovery and 'earth.ventilation-recovery' not in site:
        raise ValueError('No commissioned ventilation recovery')

    # Dry air carries approximately 1.2 J per litre per kelvin. Neither
    # leakage nor intentional ventilation can be counted as recovered twice.
    air_w_k = 1.2 * (building.leakage_l_s + fresh_l_s * (1 - recovery))
    total_w_k = building.fabric_w_k + building.bridges_w_k + air_w_k
    exchange_kw = total_w_k * (indoor_c - outdoor_c) / 1000
    gains_kw = solar_kw * (1 - shade_fraction) + internal_kw
    net_kw = exchange_kw - gains_kw
    return {'loss_w_k': total_w_k, 'heating_kw_th': max(0, net_kw),
            'cooling_kw_th': max(0, -net_kw), 'fan_kw_e': fan_kw,
            'fresh_air_gap_l_s': max(0, required_l_s - fresh_l_s)}
