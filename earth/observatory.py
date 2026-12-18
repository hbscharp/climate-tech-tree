"""4D.10b: replay one regional observation series across a provider handover."""

from dataclasses import dataclass
from math import isfinite
from statistics import mean

from pilot import missing


@dataclass(frozen=True)
class Series:
    source: str
    region: str
    reference: str
    unit: str
    first_month: tuple[int, int]  # year, month
    values: tuple[float | None, ...]  # one value or explicit gap per month

    def __post_init__(self):
        if not all((self.source, self.region, self.reference, self.unit, self.values)):
            raise ValueError('Expected identified observations on a declared basis')
        year, month = self.first_month
        if type(year) is not int or type(month) is not int or not 1 <= month <= 12:
            raise ValueError('Expected a year and calendar month')
        if any(x is not None and not isfinite(x) for x in self.values):
            raise ValueError('Expected finite observations or explicit gaps')


def handover(catalogue, region, priorities, *, funds, costs, shared):
    """Fund independent contracts in priority order. The partner exits at handover."""
    if type(shared) is not bool or not isfinite(funds) or funds < 0:
        raise ValueError('Specify initial access terms and a nonnegative budget')
    if set(costs) != {'overlap', 'custody', 'renewal'} or any(not isfinite(c) or c < 0 for c in costs.values()):
        raise ValueError('Quote each contract once')
    gates = missing(catalogue, 'earth.mission-overlap', 'start', region, 'region')
    if shared and 'earth.data-sharing' not in region:
        gates.append('earth.data-sharing')
    status = {}
    for job in priorities:
        if job not in costs or job in status:
            raise ValueError('Unknown or repeated contract')
        if gates:
            status[job] = 'missing: ' + ', '.join(gates)
        elif job == 'custody' and 'earth.archive-custody' not in region:
            status[job] = 'missing: earth.archive-custody'
        elif costs[job] > funds:
            status[job] = 'unfunded'
        else:
            funds -= costs[job]
            status[job] = 'funded'
    return dict(status=status, funds=funds, access=not gates,
                funded={job for job in status if status[job] == 'funded'})


def review(plan, old, new, field, *, switch, spread_limit, field_limit):
    """Retrospective publication after withdrawal. Switch is the first new-only index.

    Overlap pairs are collected before switch. A retained archive includes their
    calibration metadata. No fitting to later periods or filling gaps from the field.
    """
    series = (old, new, field)
    if len({s.source for s in series}) != 3:
        raise ValueError('Expected distinct instrument and field records')
    if len({(s.region, s.reference, s.unit, s.first_month, len(s.values)) for s in series}) != 1:
        raise ValueError('Match footprint, reference, units and period grid')
    if type(switch) is not int or not 0 < switch < len(old.values):
        raise ValueError('Expected periods on both sides of the handover')
    if any(not isfinite(x) or x < 0 for x in (spread_limit, field_limit)):
        raise ValueError('Invalid comparison tolerance')
    funded = plan['funded']
    archive = 'custody' in funded
    overlap = 'overlap' in funded
    renewal = 'renewal' in funded
    pairs = []
    if archive and overlap:
        pairs = [b - a for a, b in zip(old.values[:switch], new.values[:switch])
                 if a is not None and b is not None]
    offset = None
    if not plan['access']:
        calibration = 'no access'
    elif not archive:
        calibration = 'archive unavailable'
    elif len(pairs) < 2:
        calibration = 'insufficient overlap'
    elif max(pairs) - min(pairs) > spread_limit:
        calibration = 'unstable offset'
    else:
        calibration = 'matched'
        offset = mean(pairs)

    rows = []
    for i, check in enumerate(field.values):
        prior = i < switch
        source = old if prior else new
        accessible = archive if prior else renewal
        raw = source.values[i] if accessible else None
        value = raw
        if not prior:
            value = raw - offset if raw is not None and offset is not None else None
        difference = None if value is None or check is None else value - check
        disputed = None if difference is None else abs(difference) > field_limit
        rows.append(dict(source=source.source, raw=raw, comparable=value, field=check,
                         difference=difference, disputed=disputed,
                         confirmed=value if disputed is False else None))
    return dict(calibration=calibration, pairs=len(pairs), offset=offset, rows=rows,
                gaps=tuple(i for i, row in enumerate(rows) if row['comparable'] is None),
                disputed=tuple(i for i, row in enumerate(rows) if row['disputed']))
