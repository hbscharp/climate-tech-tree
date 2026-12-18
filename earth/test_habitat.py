import unittest
from dataclasses import replace

from habitat import Patch, Survey, Terms, compare, steward
from validate import load


class HabitatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.patches = {'meadow': Patch('grassland', 100, 90, 100),
                        'wood': Patch('woodland', 500, 450, 500),
                        'neighbour': Patch('grassland', 200, 180, 200)}
        self.available = {'region': {'earth.decision-rights', 'earth.field-team'},
                          'site': {k: {'earth.stewardship'} for k in self.patches}}
        self.terms = Terms(True, True, 60, 40, 10)

    def plan(self, sites=('meadow',), funds=100, days=10, enrolled=()):
        return steward(self.catalogue, self.available, self.patches,
                       {k: self.terms for k in sites}, enrolled=enrolled,
                       funds=funds, field_days=days)

    def review(self, plan, meadow=85, wood=440, neighbour=155):
        surveys = {'meadow': Survey(2031, 50, meadow), 'wood': Survey(2031, 440, wood),
                   'neighbour': Survey(2031, 170, neighbour)}
        return compare(self.patches, plan, surveys, start_year=2030, end_year=2031)

    def test_area_and_avoided_loss_rank_choices_differently(self):
        small, large = self.plan(), self.plan(['wood'])
        self.assertEqual((small['designated_ha'], large['designated_ha']), (100, 500))
        a, b = self.review(small), self.review(large, 50, 448, 170)
        self.assertEqual((a['inside_ha'], b['inside_ha']), (35, 8))
        self.assertEqual((a['net_difference_ha'], b['net_difference_ha']), (20, 8))

    def test_scoped_gates_including_reservation(self):
        for scope, item in [(self.available['region'], 'earth.field-team'),
                            (self.available['region'], 'earth.decision-rights'),
                            (self.available['site']['meadow'], 'earth.stewardship')]:
            with self.subTest(item=item):
                scope.remove(item)
                result = self.plan()
                self.assertIn(item, result['status']['meadow'])
                self.assertFalse(result['active'])
                scope.add(item)

    def test_community_authority_and_access_are_separate(self):
        for key in ('authorised', 'access_agreed'):
            terms = replace(self.terms, **{key: False})
            result = steward(self.catalogue, self.available, self.patches,
                             {'meadow': terms, 'wood': self.terms}, funds=100, field_days=10)
            self.assertEqual(result['status']['meadow'], 'rights unresolved')
            self.assertEqual(result['enrolled'], {'wood'})

    def test_cannot_double_spend_money_or_days(self):
        for funds, days in [(200, 10), (100, 20)]:
            result = self.plan(['wood', 'meadow'], funds, days)
            self.assertEqual(result['active'], {'wood'})
            self.assertEqual((result['funds'], result['field_days']), (funds - 100, days - 10))

    def test_compensation_only_on_first_enrolment(self):
        first = self.plan()
        second = self.plan(enrolled=first['enrolled'], funds=40)
        self.assertEqual((first['compensation'], second['compensation']), (60, 0))
        self.assertEqual((first['operating'], second['operating']), (40, 40))
        self.assertEqual(second['active_ha'], 100)

    def test_lapse_preserves_designation(self):
        for funds, days in [(39, 10), (40, 9)]:
            result = self.plan(enrolled={'meadow'}, funds=funds, days=days)
            self.assertEqual((result['designated_ha'], result['active_ha']), (100, 0))
            self.assertEqual((result['funds'], result['field_days']), (funds, days))

    def test_representation_includes_unscheduled_land(self):
        result = self.review(self.plan(enrolled={'neighbour'}))['representation']
        self.assertEqual(result['grassland'], dict(total_ha=300, designated_ha=300, active_ha=100))
        self.assertEqual(result['woodland'], dict(total_ha=500, designated_ha=0, active_ha=0))

    def test_avoided_loss_despite_decline(self):
        self.assertEqual(self.review(self.plan())['rows']['meadow'],
                         dict(change_ha=-5, difference_ha=35, avoided_loss_ha=35, reference_gap_ha=15))

    def test_gains_above_opening_are_not_avoided_loss(self):
        row = self.review(self.plan(), meadow=99)['rows']['meadow']
        self.assertEqual((row['difference_ha'], row['avoided_loss_ha']), (49, 40))

    def test_external_losses_can_reverse_result(self):
        result = self.review(self.plan(), neighbour=130)
        self.assertEqual((result['outside_ha'], result['net_difference_ha']), (-40, -5))

    def test_missing_neighbour_does_not_erase_local_evidence(self):
        result = self.review(self.plan(), neighbour=None)
        self.assertEqual(result['missing'], ('neighbour',))
        self.assertEqual(result['inside_ha'], 35)
        self.assertIsNone(result['outside_ha'])
        self.assertIsNone(result['net_difference_ha'])

    def test_invalid_areas_and_terms(self):
        for area in (-1, 101, float('nan')):
            with self.assertRaises(ValueError):
                replace(self.patches['meadow'], opening_ha=area)
            with self.assertRaises(ValueError):
                self.review(self.plan(), meadow=area)
        for change in (dict(field_days=0), dict(authorised=1), dict(annual_cost=-1)):
            with self.assertRaises(ValueError):
                replace(self.terms, **change)

    def test_matching_dates_coverage_and_enrolment(self):
        plan = self.plan()
        surveys = {k: Survey(2031, 50, 50) for k in self.patches}
        for start, end in ((2031, 2031), (2030, 2032)):
            with self.assertRaises(ValueError):
                compare(self.patches, plan, surveys, start_year=start, end_year=end)
        with self.assertRaises(ValueError):
            self.review(dict(plan, active={'wood'}))
        del surveys['neighbour']
        with self.assertRaises(ValueError):
            compare(self.patches, plan, surveys, start_year=2030, end_year=2031)
