import unittest
from dataclasses import replace

from access import Leg, Visit
from relocation import FollowUp, Home, Household, Offer, clinic_trips, phase, review
from validate import load


class RelocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.available = {'region': {'earth.move-agreement', 'earth.appeal-rights'},
                         'site': {'earth.serviced-homes', 'earth.receiving-services'}}
        cls.roster = {
            'rent': Household(3, 1, 'renter', step_free=True, support_needed=20),
            'own': Household(2, 1, 'owner', support_needed=25),
            'informal': Household(1, 0, 'informal', support_needed=15),
            'stay': Household(2, 1, 'owner'), 'appeal': Household(1, 0, 'renter'),
            'host': Household(4, 2, 'renter', host=True)}
        cls.unit = Home(3, True, True, True, True)
        cls.homes = dict.fromkeys('abc', cls.unit)
        cls.offers = {'rent': Offer('a', 'accept', 20, True), 'own': Offer('b', 'accept', 25, True),
                      'informal': Offer('c', 'accept', 15, True), 'stay': Offer('a', 'decline', 10, False),
                      'appeal': Offer('b', 'appeal', 10, False)}
        cls.before = dict.fromkeys(cls.roster, FollowUp(300, 1000, True, True, True, True, 30))
        cls.before['host'] = replace(cls.before['host'], exposed=False)

    def allocate(self, **changes):
        args = dict(available=self.available, households=self.roster, homes=self.homes,
                    offers=self.offers, school_places=3, clinic_places=10, funds=60)
        args.update(changes)
        row = phase(self.catalogue, **args)
        self.assertEqual(row['spent'] + row['funds'], args['funds'])
        self.assertEqual(row['spent'], sum(args['offers'][k].support for k in row['occupied'].values()))
        self.assertEqual(len(row['occupied']), len(set(row['occupied'].values())))
        return row

    def test_one_more_school_place(self):
        limited = self.allocate()
        self.assertEqual(limited['occupied'], {'a': 'rent', 'c': 'informal'})
        self.assertEqual(limited['status']['own'], 'service capacity')
        self.assertEqual((limited['moved_people'], limited['funds'], limited['clinic_free']), (4, 25, 2))
        expanded = self.allocate(school_places=4)
        self.assertEqual((expanded['moved_people'], expanded['funds'], expanded['clinic_free']), (6, 0, 0))
        self.assertEqual(expanded['status']['stay'], 'decline')
        self.assertEqual(expanded['status']['appeal'], 'appeal')

    def test_no_silent_consent_or_pending_transfer(self):
        for choice in ['decline', 'pending', 'appeal', 'accept']:
            offers = {'rent': Offer('a', choice, 20, False), 'own': Offer('a', 'accept', 25, True)}
            result = self.allocate(offers=offers)
            self.assertEqual(result['occupied'], {'a': 'own'})
            self.assertEqual(result['status']['rent'], 'not ready' if choice == 'accept' else choice)
            self.assertEqual(result['status']['informal'], 'no offer')

    def test_emergency_shelter_and_rights_do_not_make_permanent_housing(self):
        for scope, ids in self.available.items():
            for gate in ids:
                available = self.available | {scope: (ids - {gate}) | {'earth.reception-site'}}
                result = self.allocate(available=available)
                self.assertIn(gate, result['blockers'])
                self.assertEqual(result['spent'], 0)
                self.assertEqual(result['status']['stay'], 'decline')

    def test_home_must_be_suitable_for_entire_household(self):
        for change in [dict(permanent=False), dict(secure=False), dict(serviced=False),
                       dict(step_free=False), dict(places=2)]:
            result = self.allocate(homes=self.homes | {'a': replace(self.unit, **change)})
            self.assertEqual(result['occupied'], {'b': 'own', 'c': 'informal'})
            self.assertEqual(result['funds'], 20)

    def test_no_double_occupancy(self):
        offers = self.offers | {'own': replace(self.offers['own'], home='a')}
        result = self.allocate(offers=offers, school_places=4)
        self.assertEqual(result['status']['own'], 'already occupied')
        self.assertEqual(result['school_free'], 1)

    def test_actual_support_and_budget_are_separate(self):
        low = self.offers | {'rent': replace(self.offers['rent'], support=19)}
        self.assertEqual(self.allocate(offers=low)['status']['rent'], 'unfunded')
        result = self.allocate(funds=19)
        self.assertEqual((result['occupied'], result['funds']), ({'c': 'informal'}, 4))

    def test_host_shortages_are_not_erased(self):
        result = self.allocate(school_places=1, clinic_places=2)
        self.assertEqual((result['host_school_gap'], result['host_clinic_gap']), (1, 2))
        self.assertEqual(result['moved_people'], 0)

    def test_matched_follow_up_is_not_a_departure_count(self):
        after = self.before | {
            'rent': replace(self.before['rent'], exposed=False, housing_cost=400, clinic_min=50),
            'informal': replace(self.before['informal'], employed=False, ties_kept=False),
            'stay': replace(self.before['stay'], clinic_min=None, school_access=False),
            'host': replace(self.before['host'], housing_cost=350)}
        result = review(self.roster, self.allocate(), self.before, after)
        self.assertEqual(result['population'], dict(movers=4, staying=5, hosts=4))
        self.assertEqual(result['moved_out_of_exposure'], 3)
        rows = result['rows']
        self.assertEqual(rows['rent']['residual_income_change'], -100)
        self.assertEqual(rows['rent']['clinic_change_min'], 20)
        self.assertEqual(rows['host']['housing_change'], 50)
        self.assertTrue(rows['informal']['lost_job'] and rows['informal']['lost_ties'])
        self.assertTrue(rows['stay']['lost_clinic'])
        self.assertIsNone(rows['stay']['clinic_change_min'])
        self.assertEqual(rows['stay']['school_gap'], 1)

    def test_supplied_and_scheduled_clinic_access_match(self):
        legs = {'out': Leg('district', 'clinic', 575, 600, 3, 1, 1, 'earth.bus-service'),
                'back': Leg('clinic', 'district', 620, 645, 3, 1, 1, 'earth.bus-service')}
        trip = Visit('district', 'clinic', 600, 620, 0, ((('out',), ('back',)),), step_free_needed=True)
        def observe(schedule):
            return clinic_trips(self.catalogue, {'earth.bus-fleet'}, schedule, {'rent': trip, 'stay': trip})
        fixed = {'rent': 50, 'stay': None}
        self.assertEqual(observe(legs), fixed)
        def report(times):
            after = self.before | {k: replace(self.before[k], clinic_min=t) for k, t in times.items()}
            return review(self.roster, self.allocate(), self.before, after)
        self.assertEqual(report(observe(legs)), report(fixed))
        self.assertIsNone(observe(legs | {'back': replace(legs['back'], step_free=False)})['rent'])

    def test_roster_and_input_validation(self):
        with self.assertRaises(ValueError):
            review(self.roster, self.allocate(), self.before, {'rent': self.before['rent']})
        for change in [dict(funds=-1), dict(offers={'host': self.offers['rent']}),
                       dict(offers={'unknown': self.offers['rent']}), dict(homes={})]:
            with self.assertRaises(ValueError):
                self.allocate(**change)
        with self.assertRaises(ValueError):
            Household(1, 2, 'owner')
        with self.assertRaises(ValueError):
            Offer('a', 'assumed', 20, True)
