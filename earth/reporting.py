"""4D.10a: delivery of one upstream observation against a common closure deadline."""

from dataclasses import dataclass
from math import isfinite

from pilot import missing


@dataclass(frozen=True)
class Reading:
    gauge: str
    datum: str
    unit: str
    level: float
    observed_lead_min: int
    quality_ok: bool

    def __post_init__(self):
        if not self.gauge or not self.datum or not self.unit or not isfinite(self.level):
            raise ValueError('Expected an identified reading and finite level')
        if type(self.observed_lead_min) is not int or self.observed_lead_min < 0 or type(self.quality_ok) is not bool:
            raise ValueError('Expected whole minutes before closure and explicit quality flag')


def relay(catalogue, available, reports, *, gauge, datum, observed_lead_min, cross_border,
          interpretation_min, max_age_min, probability):
    """Return at most one A1 forecast. Probability is a supplied local assessment, not a stage conversion.

    reports maps each site capability to (reading, transmission delay); None delay means outage.
    Check a channel on its own so an available manual route cannot authorise missing telemetry.
    """
    if not gauge or not datum or type(cross_border) is not bool or not 0 <= probability <= 1:
        raise ValueError('Specify gauge, datum, jurisdiction and forecast probability')
    if any(type(t) is not int or t < 0 for t in (observed_lead_min, interpretation_min, max_age_min)):
        raise ValueError('Expected whole nonnegative minutes')
    site = set(available.get('site', ()))
    status = {}
    accepted = {}
    for channel, (reading, delay) in reports.items():
        if delay is not None and (type(delay) is not int or delay < 0):
            raise ValueError('Expected whole nonnegative delay or outage')
        if cross_border and 'earth.data-sharing' not in available.get('region', ()):
            status[channel] = 'sharing not authorised'
        elif missing(catalogue, 'earth.observation-exchange', 'operate', site & {channel}, 'site'):
            status[channel] = 'channel unavailable'
        elif delay is None:
            status[channel] = 'outage'
        elif (reading.gauge, reading.observed_lead_min) != (gauge, observed_lead_min):
            status[channel] = 'wrong source or time'
        elif reading.datum != datum or reading.unit != 'cm':
            status[channel] = 'incompatible reference or unit'
        elif not reading.quality_ok:
            status[channel] = 'quality check failed'
        elif delay > max_age_min:
            status[channel] = 'stale at receipt'
        elif delay + interpretation_min > observed_lead_min:
            status[channel] = 'too late'
        else:
            status[channel] = 'usable'
            accepted[channel] = delay
    if not accepted:
        return dict(status=status, channel=None, forecasts=())
    first = min(accepted, key=accepted.get)
    earliest = accepted[first]
    # Conflicting simultaneous copies need review. A later copy cannot undo an issued warning.
    if len({reports[k][0].level for k, delay in accepted.items() if delay == earliest}) > 1:
        for key, delay in accepted.items():
            if delay == earliest:
                status[key] = 'conflicting copies'
        return dict(status=status, channel=None, forecasts=())
    lead = observed_lead_min - earliest - interpretation_min
    return dict(status=status, channel=first, forecasts=((lead, probability),))
