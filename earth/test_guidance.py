import unittest
from dataclasses import replace

from access import Leg, Visit
from cooling import CoolingHour, Zone
from envelope import Envelope
from guidance import Listing, Request, advise, evaluate
from heat import Resident, refuge
from validate import load


class GuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.service-record', 'earth.help-desk', 'earth.bus-fleet'}
        self.site = {'earth.refuge-team', 'earth.cooling-ready'}
        self.requests = {'A': Request('en', ('digital', 'phone')),
                         'B': Request('en', ('digital', 'phone')),
                         'C': Request('es', ('digital', 'notice', 'phone')),
                         'D': Request('es', ('notice', 'phone')),
                         'E': Request('es', ('phone',))}
        self.listings = {'digital': Listing('library', 1010, ('en', 'es')),
                         'notice': Listing('hall', 1035, ('es',)),
                         'phone': Listing('hall', 1040, ('en', 'es'))}
        visit = Visit('home', 'hall', 1080, 1200, 2, ((('out',), ('back',)),), step_free_needed=True)
        self.visits = dict.fromkeys(self.requests, visit)
        self.residents = dict.fromkeys(self.requests, Resident(False, (True, True)))
        self.legs = {'out': Leg('home', 'hall', 1060, 1080, 5, 5, 1, 'earth.bus-service', fare=1),
                     'back': Leg('hall', 'home', 1200, 1220, 5, 5, 1, 'earth.bus-service', fare=1)}
        self.conditions = dict(destination='hall', start_min=1080, staffed_places=(5, 5),
                               zone=Zone(Envelope(0, 0, 0), 1, 26, 29, 6, 2), opening_c=26,
                               hours=[CoolingHour(33, 1, internal_kw=2)] * 2, care_power=(True, True))

    def guide(self, channels=('digital', 'notice', 'phone'), **changes):
        options = dict(now=1040, max_age=25, reject_stale=True, call_min=8, shift_end=1064)
        return advise(self.catalogue, self.region, self.requests,
                      {k: self.listings[k] for k in channels}, **(options | changes))

    def check(self, advice, **changes):
        result = evaluate(self.catalogue, self.region, self.site, advice, residents=self.residents,
                          visits=self.visits, legs=self.legs, **(self.conditions | changes))
        self.assertEqual(sum(r['requests'] for r in result['languages'].values()), len(self.requests))
        self.assertEqual(sum(r['attended'] for r in result['channels'].values()),
                         sum(p['attending'] for p in result['service']['people'].values()))
        return result

    def test_stale_guide_can_answer_every_digital_user_incorrectly(self):
        result = self.check(self.guide(['digital'], reject_stale=False))
        self.assertEqual(result['channels']['digital'], dict(requests=3, answered=3, misdirected=3, attended=0))
        self.assertEqual(result['channels'][None]['requests'], 2)
        self.assertEqual(result['service']['unsafe_person_h'], 10)

    def test_newly_checked_does_not_guarantee_correctness(self):
        self.listings['digital'] = replace(self.listings['digital'], checked_min=1039)
        result = self.check(self.guide())
        self.assertEqual(result['channels']['digital']['misdirected'], 3)
        self.assertEqual(result['service']['free_places'], 3)

    def test_translated_notice_needs_no_phone_staff(self):
        self.region.remove('earth.help-desk')
        result = self.check(self.guide())
        self.assertEqual(result['languages']['es']['attended'], 2)
        self.assertEqual(result['languages']['en']['attended'], 0)
        self.assertEqual(result['service']['unsafe_person_h'], 6)

    def test_phone_queue_and_shift_limit(self):
        advice = self.guide(['phone'])
        self.assertEqual([r['answered_min'] for r in advice['rows'].values()], [1048, 1056, 1064, None, None])
        self.assertEqual(advice['rows']['D']['status'], 'shift exhausted')
        self.assertEqual(self.check(advice)['channels']['phone']['attended'], 2)
        self.assertEqual(self.guide(['phone'], shift_end=1055)['adviser_minutes'], 8)

    def test_fallback_shares_queue_with_offline_callers(self):
        advice = self.guide()
        self.assertEqual(advice['adviser_minutes'], 24)
        self.assertIn(('digital', 'stale record'), advice['rows']['A']['skipped'])
        self.assertEqual(advice['rows']['E']['answered_min'], 1064)
        result = self.check(advice)
        self.assertEqual(result['outcomes']['E'], 'missed departure')
        self.assertEqual(result['service']['unsafe_person_h'], 2)
        self.assertEqual(result['languages']['es'], dict(requests=3, answered=3, misdirected=0, attended=2))

    def test_updated_directory_frees_adviser_and_matches_supplied_outreach(self):
        self.listings['digital'] = self.listings['phone']
        advice = self.guide()
        self.assertEqual(advice['adviser_minutes'], 8)
        linked = self.check(advice)['service']
        fixed = refuge(self.catalogue, self.region, self.site, visits=self.visits, legs=self.legs,
                       residents={k: replace(v, reached=True) for k, v in self.residents.items()}, **self.conditions)
        self.assertEqual(linked, fixed)
        self.assertEqual(linked['unsafe_person_h'], 0)

    def test_uncertain_digital_case_is_referred_once(self):
        self.listings['digital'] = self.listings['phone']
        self.requests['A'] = replace(self.requests['A'], uncertain=True)
        advice = self.guide()
        self.assertEqual(advice['adviser_minutes'], 16)
        self.assertEqual(advice['rows']['A']['channel'], 'phone')
        self.assertEqual(advice['rows']['A']['skipped'], [('digital', 'review required')])

    def test_age_checked_at_answer_not_queue_entry(self):
        advice = self.guide(['phone'], max_age=16)
        self.assertEqual(advice['rows']['B']['answered_min'], 1056)
        self.assertEqual(advice['rows']['C']['status'], 'stale record')

    def test_no_directory_no_directions(self):
        self.region.remove('earth.service-record')
        advice = self.guide()
        self.assertEqual(advice['adviser_minutes'], 0)
        self.assertEqual(self.check(advice)['channels'][None]['requests'], 5)

    def test_missed_bus_can_be_replaced_only_by_a_real_later_departure(self):
        self.legs['later'] = replace(self.legs['out'], depart=1064, seats=1)
        self.visits['E'] = replace(self.visits['E'], options=self.visits['E'].options + ((('later',), ('back',)),))
        self.assertEqual(self.check(self.guide())['outcomes']['E'], 'attended')

    def test_access_and_room_capacity_still_bind(self):
        self.listings['digital'] = self.listings['phone']
        self.visits['A'] = replace(self.visits['A'], entrance_step_free=False)
        result = self.check(self.guide(), staffed_places=(5, 3))
        self.assertEqual(result['outcomes']['A'], 'entrance')
        self.assertEqual(result['outcomes']['E'], 'staffed places')
        self.assertEqual(result['service']['unsafe_person_h'], 4)

    def test_unavailable_translation_is_not_a_successful_contact(self):
        self.requests['E'] = Request('fr', ('phone',))
        advice = self.guide()
        self.assertEqual(advice['adviser_minutes'], 16)
        self.assertEqual(self.check(advice)['languages']['fr']['answered'], 0)

    def test_invalid_channels_times_and_identity(self):
        with self.assertRaises(ValueError):
            Request('en', ('phone', 'phone'))
        for changes in [dict(call_min=0), dict(now=1039), dict(shift_end=1030), dict(reject_stale=1)]:
            with self.assertRaises(ValueError):
                self.guide(**changes)
        del self.residents['A']
        with self.assertRaises(ValueError):
            self.check(self.guide())
