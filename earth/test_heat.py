import unittest
from dataclasses import replace

from access import Leg, Visit, audit_day
from cooling import CoolingHour, Zone
from envelope import Envelope
from heat import Resident, refuge, shift
from validate import load


class HeatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.region = {'earth.heat-protection', 'earth.bus-fleet'}
        cls.site = {'earth.refuge-team', 'earth.cooling-ready'}
        cls.visit = Visit('home', 'hall', 1080, 1320, 4, ((('out',), ('back',)),), step_free_needed=True)
        cls.legs = {'out': Leg('home', 'hall', 1060, 1080, 5, 3, 1, 'earth.bus-service', fare=1),
                    'back': Leg('hall', 'home', 1320, 1340, 5, 3, 1, 'earth.bus-service', fare=1)}
        cls.resident = Resident(True, (True,) * 4, (False, False, True, True))

    def worker(self, schedule, **changes):
        args = dict(region=self.region, schedule=schedule.split(), work_risk=(False,)*4 + (True,)*2,
                    rest_risk=(False,)*6, wage=15, paid_rest=False)
        return shift(self.catalogue, **(args | changes))

    def test_shift_or_recover(self):
        normal = self.worker('off off work work work work')
        earlier = self.worker('work work work work off off')
        unpaid = self.worker('off off work work rest rest')
        paid = self.worker('off off work work rest rest', paid_rest=True)
        self.assertEqual([r['unsafe_work_h'] for r in (normal, earlier, unpaid, paid)], [2, 0, 0, 0])
        self.assertEqual([r['earnings'] for r in (normal, earlier, unpaid, paid)], [60, 60, 30, 60])
        self.assertEqual((paid['worked_h'], paid['recovery_pay'], unpaid['lost_wages']), (2, 30, 30))

    def test_hot_recovery_and_hot_morning(self):
        paid = self.worker('off off work work rest rest', paid_rest=True, rest_risk=(True,)*6)
        self.assertEqual((paid['unsafe_work_h'], paid['unsafe_rest_h']), (0, 2))
        self.assertEqual(self.worker('work work work work off off', work_risk=(True,)*6)['unsafe_work_h'], 4)

    def test_paid_recovery_requires_agreement(self):
        with self.assertRaises(ValueError):
            self.worker('off off work work rest rest', region=set(), paid_rest=True)

    def evening(self, **changes):
        # Isolated thermal mass: 2 kW gains raise the room 2 C per unpowered hour.
        args = dict(region=self.region, site=self.site, zone=Zone(Envelope(0, 0, 0), 1, 26, 29, 6, 2),
                    opening_c=26, hours=[CoolingHour(33, p, internal_kw=2) for p in (1, 0, 0, 3)],
                    start_min=1080, destination='hall', staffed_places=(3,)*4, care_power=(True,)*4,
                    residents={'A': self.resident}, legs=self.legs, visits={'A': self.visit})
        return refuge(self.catalogue, **(args | changes))

    def test_outage_and_recovery_are_hourly(self):
        row = self.evening()
        self.assertEqual([h['closing_c'] for h in row['room']], [26, 28, 30, 26])
        self.assertEqual((row['unsafe_person_h'], row['interrupted_care_h']), (1, 0))

    def test_cooling_is_not_continuous_care(self):
        row = self.evening(hours=[CoolingHour(33, 1, internal_kw=2)]*4,
                           care_power=(True, False, False, True))
        self.assertEqual((row['unsafe_person_h'], row['interrupted_care_h']), (0, 2))

    def test_no_outreach_or_evening_staff(self):
        for change in [dict(site={'earth.cooling-ready'}), dict(staffed_places=(3, 3, 3, 0)),
                       dict(residents={'A': replace(self.resident, reached=False)}), dict(visits={}),
                       dict(hours=[CoolingHour(33, 1, reachable=False)]*4)]:
            with self.subTest(change=change):
                row = self.evening(**change)
                self.assertEqual((row['unsafe_person_h'], row['interrupted_care_h']), (4, 2))
                self.assertFalse(row['people']['A']['attending'])

    def test_inaccessible_or_early_return(self):
        for back, reason in [(replace(self.legs['back'], step_free=False), 'inaccessible route'),
                             (replace(self.legs['back'], depart=1319), 'appointment conflict')]:
            row = self.evening(legs=self.legs | {'back': back})
            self.assertIn(reason, row['refused']['A'])
            self.assertEqual(row['free_places'], 3)

    def test_failed_trips_do_not_reserve_places_or_seats(self):
        visits = {'A': replace(self.visit, budget=0), 'B': replace(self.visit, party=2), 'C': self.visit}
        for places, reason in [(2, 'staffed places'), (4, 'seats')]:
            legs = {k: replace(v, seats=2) for k, v in self.legs.items()}
            row = self.evening(visits=visits, residents=dict.fromkeys(visits, self.resident),
                               legs=legs, staffed_places=(places,)*4)
            self.assertEqual(row['refused'], {'A': ('fare',), 'C': (reason,)})
            self.assertTrue(row['people']['B']['attending'])
            self.assertEqual(row['free_places'], places - 2)
            self.assertEqual(row['unsafe_person_h'], 9)

    def test_carer_does_not_displace_smaller_party_when_space_insufficient(self):
        row = self.evening(residents={'A': self.resident, 'B': replace(self.resident, home_care_gap=None)},
                           visits={'A': replace(self.visit, party=2), 'B': self.visit},
                           staffed_places=(1,)*4, care_power=(False,)*4)
        self.assertTrue(row['people']['B']['attending'])
        self.assertEqual(row['interrupted_care_h'], 2)

    def test_mismatched_visits_and_hours(self):
        for change in [dict(staffed_places=(2,)), dict(care_power=(1,)*4),
                       dict(visits={'A': replace(self.visit, start=1079)}),
                       dict(residents={'A': replace(self.resident, home_risk=(False,))})]:
            with self.assertRaises(ValueError):
                self.evening(**change)
        with self.assertRaises(ValueError):
            self.worker('work rest')
        with self.assertRaises(ValueError):
            audit_day(self.catalogue, self.region, self.legs,
                      {'A': self.visit, 'B': replace(self.visit, finish=1200)}, shared_places=2)
