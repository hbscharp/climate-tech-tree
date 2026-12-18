import unittest
from dataclasses import replace

from connectivity import Link, maintain
from restoration import Site, Survey, Work, compare, restore
from validate import load


class RestorationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.sites = {'edge': Site('woodland', 60, True, True),
                      'pit': Site('woodland', 15, True, False),
                      'prairie': Site('grassland', 30, True, True)}
        self.available = {'region': {'earth.field-team', 'earth.native-nursery'},
                          'site': {k: {'earth.regeneration-diagnosis', 'earth.stewardship'}
                                   for k in self.sites}}
        self.assist = Work(60, 6)
        self.plant = Work(60, 6, 600, 'woodland')
        self.opening = Survey(2030, 'woodland', 0.1, 0, 4)
        self.first = Survey(2031, 'woodland', 0.4, 0, 8, 480)
        self.drought = Survey(2033, 'woodland', 0.35, 3, 7, 300)
        self.reference = Survey(2033, 'woodland', 0.9, 20, 24)

    def plan(self, proposals, **changes):
        resources = dict(funds=60, field_days=6, stock={'woodland': 600})
        return restore(self.catalogue, self.available, self.sites, proposals, **(resources | changes))

    def test_priority_changes_area_not_observed_outcomes(self):
        wide = self.plan({'edge': self.assist, 'pit': self.plant})
        small = self.plan({'pit': self.plant, 'edge': self.assist})
        self.assertEqual((wide['treated_ha'], small['treated_ha']), (60, 15))
        self.assertEqual((wide['planted'], small['planted']), ({'edge': 0}, {'pit': 600}))
        self.assertEqual((wide['stock']['woodland'], small['stock']['woodland']), (600, 0))

    def test_missing_seed_source_is_not_a_soil_or_water_fix(self):
        self.assertEqual(self.plan({'pit': self.assist})['status']['pit'], 'no natural seed source')
        for issue in ('grazing', 'compaction', 'drainage'):
            self.sites['pit'] = replace(self.sites['pit'], unresolved=(issue,))
            result = self.plan({'pit': self.plant, 'edge': self.assist})
            self.assertIn(issue, result['status']['pit'])
            self.assertEqual(result['planted'], {'edge': 0})
            self.assertEqual(result['stock']['woodland'], 600)

    def test_native_grassland_is_not_a_tree_planting_opportunity(self):
        result = self.plan({'prairie': self.plant, 'pit': self.plant})
        self.assertEqual(result['status']['prairie'], 'incompatible reference habitat')
        self.assertEqual(result['planted'], {'pit': 600})

    def test_nursery_is_not_a_gate_for_natural_regeneration(self):
        self.available['region'].remove('earth.native-nursery')
        result = self.plan({'pit': self.plant, 'edge': self.assist}, stock={})
        self.assertIn('earth.native-nursery', result['status']['pit'])
        self.assertEqual(result['treated_ha'], 60)

    def test_access_and_scoped_gates(self):
        for scope, item in [(self.available['region'], 'earth.field-team'),
                            (self.available['site']['edge'], 'earth.stewardship'),
                            (self.available['site']['edge'], 'earth.regeneration-diagnosis')]:
            scope.remove(item)
            self.assertIn(item, self.plan({'edge': self.assist})['status']['edge'])
            scope.add(item)
        self.sites['edge'] = replace(self.sites['edge'], access_agreed=False)
        self.assertEqual(self.plan({'edge': self.assist})['treated_ha'], 0)

    def test_stock_money_and_days_each_bind(self):
        for limits in [dict(funds=59), dict(field_days=5), dict(stock={'woodland': 599})]:
            self.assertFalse(self.plan({'pit': self.plant}, **limits)['planted'])
        stock = {'woodland': 600}
        result = self.plan({'pit': self.plant, 'edge': self.plant}, funds=120, field_days=12, stock=stock)
        self.assertEqual(result['status']['edge'], 'insufficient native stock')
        self.assertEqual((result['funds'], result['field_days'], stock['woodland']), (60, 6, 600))

    def test_aftercare_reserves_fresh_days_without_replanting(self):
        initial = self.plan({'pit': self.plant})
        care = dict(stock=initial['stock'], aftercare=initial['planted'])
        self.assertEqual(self.plan({'pit': Work(10, 2)}, **care)['status']['pit'], 'aftercare')
        self.assertEqual(self.plan({'pit': Work(10, 2)}, field_days=1, **care)['treated_ha'], 0)

    def test_linked_passage_budget_replaces_standalone_budget(self):
        self.available['site']['link'] = {'earth.stewardship', 'earth.wildlife-passage'}
        balance = maintain(self.catalogue, self.available, {'link': Link('edge', 'pit', 80, True, 20, 4)},
                           ['link'], funds=80, field_days=10)
        jobs = {'pit': self.plant, 'edge': self.assist}
        self.assertEqual(self.plan(jobs), self.plan(jobs, funds=balance['funds'], field_days=balance['field_days']))

    def test_drought_survival_excludes_natural_recruits(self):
        planted = self.plan({'pit': self.plant})['planted']['pit']
        result = compare(self.opening, [self.first, self.drought], self.reference, planted=planted)
        self.assertEqual(result['survival'], {2031: 0.8, 2033: 0.5})
        self.assertEqual(result['recruits_per_ha'], dict(observed=3, change=3, reference_gap=17))
        self.assertAlmostEqual(result['native_share']['change'], 0.25)
        self.assertEqual(result['infiltration_mm_h']['reference_gap'], 17)

    def test_natural_recovery_has_no_planted_survival_rate(self):
        result = compare(Survey(2030, 'woodland', 0.3, 2, 10), [Survey(2033, 'woodland', 0.6, 14, 18)],
                         self.reference, planted=0)
        self.assertIsNone(result['survival'][2033])
        self.assertEqual(result['recruits_per_ha']['change'], 12)
        self.assertEqual(result['infiltration_mm_h']['reference_gap'], 6)

    def test_missing_is_not_mortality(self):
        gap = replace(self.drought, survivors=None, infiltration_mm_h=None)
        result = compare(self.opening, [self.first, gap], self.reference, planted=600)
        self.assertIsNone(result['survival'][2033])
        self.assertIsNone(result['infiltration_mm_h']['change'])
        self.assertEqual(result['recruits_per_ha']['observed'], 3)

    def test_invalid_cohorts_and_comparisons(self):
        for rounds in [[], [self.first, self.first], [replace(self.drought, survivors=601)],
                       [self.first, replace(self.drought, survivors=481)]]:
            with self.assertRaises(ValueError):
                compare(self.opening, rounds, self.reference, planted=600)
        for change in [dict(year=2034), dict(habitat='grassland')]:
            with self.assertRaises(ValueError):
                compare(self.opening, [self.drought], replace(self.reference, **change), planted=600)

    def test_invalid_work_and_surveys(self):
        for change in [dict(plants=-1), dict(stock_kind=None), dict(field_days=0), dict(cost=float('nan'))]:
            with self.assertRaises(ValueError):
                replace(self.plant, **change)
        for change in [dict(native_share=1.1), dict(recruits_per_ha=-1), dict(infiltration_mm_h=float('inf'))]:
            with self.assertRaises(ValueError):
                replace(self.drought, **change)
