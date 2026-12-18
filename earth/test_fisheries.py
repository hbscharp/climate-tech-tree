import unittest
from dataclasses import replace

from fisheries import Survey, closure, observe
from food import Order, Portion
from validate import load


class FisheriesTests(unittest.TestCase):
    def setUp(self):
        self.region = {'earth.fishery-council', 'earth.stock-assessment', 'earth.fishery-patrol'}
        self.catalogue = load('catalogue.json')
        self.order = Order(10, {'fish': 1, 'grain': 1}, {}, 0, 0, 0, True)
        self.foods = {'fish': Portion(2, 10, 80, 90), 'grain': Portion(1, 90, 20, 10)}

    def plan(self, **changes):
        args = dict(available={'region': self.region}, agreed=True, nursery_days=4, outside_days=6,
                    patrol_days=4, work_days=4, wage=3, funds=12)
        return closure(self.catalogue, **(args | changes))

    def season(self, plan, **changes):
        args = dict(opening=Survey(100, 6, 3, 1), closing=Survey(110, 5, 3, 2),
                    nursery_kg=0, outside_kg=12, exports_kg=4, net_per_kg=1,
                    foods=self.foods, pantry={'grain': 10}, orders={'crew': self.order}, fisher='crew')
        return observe(plan, **(args | changes))

    def test_displacement_vs_retirement(self):
        moved = self.plan(work_days=0)
        retired = self.plan()
        self.assertEqual((moved['displaced_days'], moved['outside_days']), (4, 10))
        self.assertEqual((retired['retired_days'], retired['outside_days']), (4, 6))
        for plan in (moved, retired):
            self.assertEqual(plan['nursery_days'], 0)
            self.assertEqual(plan['nursery_days'] + plan['outside_days'] + plan['retired_days'], 10)
        a = self.season(moved, outside_kg=20)
        b = self.season(retired)
        self.assertEqual((a['kg_per_day'], b['kg_per_day']), (2, 2))
        self.assertEqual((a['income'], b['income']), (20, 24))
        self.assertEqual((a['local_kg'], b['local_kg']), (16, 8))
        self.assertEqual([r['diet']['households']['crew']['adequate_days'] for r in (a, b)], [6, 8])
        self.assertEqual(self.order.cash, 0)

    def test_each_regional_gate_and_reservation(self):

        for target in self.region:
            row = self.plan(available={'region': self.region - {target}, 'site': {target}})
            self.assertIn(target, row['missing'])
            self.assertEqual((row['patrol_used'], row['funds_left']), (0, 12))

    def test_no_agreement_no_closure(self):
        row = self.plan(agreed=False)
        self.assertEqual((row['nursery_days'], row['outside_days'], row['work_income']), (4, 6, 0))

    def test_partial_patrol_and_indivisible_wages(self):
        row = self.plan(patrol_days=3, funds=7)
        self.assertEqual((row['nursery_days'], row['displaced_days'], row['retired_days']), (1, 1, 2))
        self.assertEqual((row['work_income'], row['funds_left'], row['patrol_left']), (6, 1, 0))
        self.assertEqual(self.season(row, nursery_kg=4)['kg_per_day'], 2)

    def test_observations_can_decline_despite_retirement(self):
        row = self.season(self.plan(), closing=Survey(80, 8, 2, 0))
        self.assertEqual((row['opening_spawning_kg'], row['spawning_kg']), (100, 80))
        self.assertEqual(row['opening_age_shares'], (.6, .3, .1))
        self.assertEqual(row['age_shares'], (.8, .2, 0))

    def test_no_survey_or_effort_not_zero_recovery_or_cpue(self):
        row = self.season(self.plan(outside_days=0), closing=None, outside_kg=0, exports_kg=0)
        for key in ('spawning_kg', 'age_shares', 'kg_per_day'):
            self.assertIsNone(row[key])
        self.assertIsNone(Survey(0, 0, 0, 0).age_shares())

    def test_exports_limit_even_supported_diets(self):
        row = self.season(self.plan(), exports_kg=10, orders={'crew': replace(self.order, support=30)})
        self.assertEqual(row['diet']['households']['crew']['adequate_days'], 2)

    def test_unreachable_market_leaves_fish_unbought(self):
        row = self.season(self.plan(), orders={'crew': replace(self.order, reachable=False)})
        self.assertEqual(row['diet']['remaining']['fish'], 8)
        self.assertEqual(row['diet']['households']['crew']['adequate_days'], 0)

    def test_inconsistent_landings(self):
        for change in (dict(nursery_kg=1), dict(exports_kg=13), dict(outside_kg=-1)):
            with self.assertRaises(ValueError):
                self.season(self.plan(), **change)

    def test_invalid_resources_and_samples(self):
        for change in (dict(wage=0), dict(funds=-1), dict(patrol_days=1.5), dict(agreed=1)):
            with self.assertRaises(ValueError):
                self.plan(**change)
        with self.assertRaises(ValueError):
            Survey(float('nan'), 1, 2, 3)
