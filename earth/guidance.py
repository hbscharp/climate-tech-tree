"""4D.10d: one closure, alternative public guidance channels and one refuge window."""

from dataclasses import dataclass, replace

from heat import refuge
from pilot import missing


@dataclass(frozen=True)
class Request:
    language: str
    channels: tuple[str, ...]  # usable channels in preference order, including assisted access
    uncertain: bool = False  # digital response requires review

    def __post_init__(self):
        if not self.language or type(self.uncertain) is not bool:
            raise ValueError('Specify language and uncertainty')
        if not set(self.channels) <= {'digital', 'notice', 'phone'} or len(set(self.channels)) != len(self.channels):
            raise ValueError('Unknown or duplicate channel')


@dataclass(frozen=True)
class Listing:
    destination: str
    checked_min: int
    languages: tuple[str, ...]

    def __post_init__(self):
        if not self.destination or not self.languages or not all(self.languages):
            raise ValueError('Expected a destination and languages')
        if type(self.checked_min) is not int or not 0 <= self.checked_min < 1440:
            raise ValueError('Invalid directory timestamp')


def advise(catalogue, region, requests, listings, *, now, max_age, reject_stale, call_min, shift_end):
    """All requests arrive together. Direct calls and referrals share one adviser in request order."""
    if (not requests or not listings.keys() <= {'digital', 'notice', 'phone'}
            or any(type(t) is not int for t in (now, max_age, call_min, shift_end))
            or not 0 <= now <= shift_end <= 1440 or max_age < 0 or call_min <= 0
            or type(reject_stale) is not bool or any(v.checked_min > now for v in listings.values())):
        raise ValueError('Invalid guidance channels, timestamps or shift')
    desk = 'earth.guidance-review'
    staffed = {edge['target'] for edge in catalogue['relationships']
               if edge['from'] == desk and edge['phase'] == 'operate' and edge['type'] == 'reserves'}
    desk_ready = staffed <= region and not missing(catalogue, desk, 'operate', region, 'region')
    public_ready = not missing(catalogue, 'earth.guidance-service', 'operate', region, 'region')
    free = now
    rows = {}
    for key, request in requests.items():
        row = dict(language=request.language, channel=None, destination=None, answered_min=None,
                   status='no accessible channel', skipped=[])
        rows[key] = row
        for channel in request.channels:
            listing = listings.get(channel)
            if listing is None or request.language not in listing.languages:
                continue
            phone = channel == 'phone'
            finish = free + call_min if phone else now
            if not (desk_ready if phone else public_ready):
                reason = 'service unavailable'
            elif channel == 'digital' and request.uncertain:
                reason = 'review required'
            elif phone and finish > shift_end:
                reason = 'shift exhausted'
            elif reject_stale and finish - listing.checked_min > max_age:
                reason = 'stale record'
            else:
                if phone:
                    free = finish
                row.update(channel=channel, destination=listing.destination, answered_min=finish,
                           status='answered', stale=finish - listing.checked_min > max_age)
                break
            row['skipped'].append((channel, reason))
            row['status'] = reason
    return dict(rows=rows, adviser_minutes=free - now, remaining_minutes=shift_end - free)


def evaluate(catalogue, region, site, advice, *, residents, visits, legs, destination, **conditions):
    """Score answers against the actual alternative site, then delegate all booking to A3."""
    if advice['rows'].keys() != residents.keys() or not visits.keys() <= residents.keys():
        raise ValueError('Match requests, residents and trip IDs')
    contacts, journeys, outcomes = {}, {}, {}
    for key, row in advice['rows'].items():
        answer = row['answered_min']
        correct = row['destination'] == destination
        contacts[key] = replace(residents[key], reached=correct)
        if answer is None:
            outcomes[key] = 'unanswered'
        elif not correct:
            outcomes[key] = 'misdirected'
        elif key in visits:
            visit = visits[key]
            options = []
            for outward, back in visit.options:
                if not outward or outward[0] not in legs:
                    raise ValueError('Expected a known outward departure')
                if legs[outward[0]].depart >= answer:
                    options.append((outward, back))
            journeys[key] = replace(visit, options=tuple(options))
            if visit.options and not options:
                outcomes[key] = 'missed departure'
    service = refuge(catalogue, region, site, residents=contacts, visits=journeys,
                     legs=legs, destination=destination, **conditions)
    languages, channels = {}, {}
    for key, row in advice['rows'].items():
        if key not in outcomes:
            outcomes[key] = 'attended' if service['people'][key]['attending'] else service['refused'][key][0]
        for table, label in ((languages, row['language']), (channels, row['channel'])):
            counts = table.setdefault(label, dict(requests=0, answered=0, misdirected=0, attended=0))
            counts['requests'] += 1
            counts['answered'] += row['answered_min'] is not None
            counts['misdirected'] += outcomes[key] == 'misdirected'
            counts['attended'] += outcomes[key] == 'attended'
    return dict(outcomes=outcomes, languages=languages, channels=channels, service=service)
