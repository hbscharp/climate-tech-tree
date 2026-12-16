import unittest

from farming import Sowing, field_budget, planting, recovery
from industry import ammonia_batch
from pilot import missing
from validate import load


class FarmingTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')

    def sow(self, lots, **changes):
        args = dict(land_ha=100, belt_ha=0, moisture_mm=80, cover_use_mm=0)
        return planting(lots, **(args | changes))

    def test_varieties_across_seasons(self):
        for a, b, single, mixed in [(6, 4, 600, 500), (1, 3, 100, 200)]:
            mono = self.sow({'A': Sowing(100, 10000, 100, a, 60)})
            blend = self.sow({'A': Sowing(50, 5000, 100, a, 60),
                              'B': Sowing(50, 5000, 100, b, 60)})
            self.assertEqual((mono['edible_t'], blend['edible_t']), (single, mixed))

    def test_available_seed_not_trial_success(self):
        row = self.sow({'A': Sowing(50, 5000, 100, 1, 60), 'B': Sowing(50, 1000, 100, 3, 60)})
        self.assertEqual(row['planted_ha'], {'A': 50, 'B': 10})
        self.assertEqual((row['edible_t'], row['unplanted_ha']), (80, 40))
        outputs = [e['target'] for e in self.catalogue['relationships']
                   if e['from'] == 'earth.crop-trials' and e['type'] == 'produces']
        self.assertEqual(outputs, ['earth.crop-evidence'])

    def test_cover_and_belts(self):
        lot = {'A': Sowing(90, 10000, 100, 6, 60)}
        ready = self.sow(lot, belt_ha=10, cover_use_mm=20)
        dry = self.sow(lot, belt_ha=10, cover_use_mm=25)
        self.assertEqual((ready['edible_t'], dry['edible_t']), (540, 0))
        self.assertEqual((ready['unused_seed_kg']['A'], dry['unused_seed_kg']['A']), (1000, 10000))
        with self.assertRaises(ValueError):
            self.sow(lot, belt_ha=11)

    def test_no_universal_tree_or_trial_gate(self):
        for op in ['earth.pest-management', 'earth.crop-planting', 'earth.crop-rotation']:
            for scope in ('site', 'region'):
                self.assertFalse(missing(self.catalogue, op, 'operate', set(), scope))

    def test_invalid_sowing(self):
        for lot in [Sowing(1, 100, 0, 1, 1), Sowing(1, -1, 1, 1, 1),
                    Sowing(1, 1, 1, float('nan'), 1)]:
            with self.assertRaises(ValueError):
                self.sow({'A': lot})
        with self.assertRaises(ValueError):
            self.sow({}, cover_use_mm=81)

    def phosphorus(self, **changes):
        args = dict(site={'earth.nutrient-line'}, input_kg=12, residual_kg=3, loss_kg=1,
                    approved=True, delivery_limit_kg=6)
        return recovery(self.catalogue, **(args | changes))

    def test_source_account_and_approval(self):
        for approved, held, supplied in [(True, 2, 6), (False, 8, 0)]:
            row = self.phosphorus(approved=approved)
            self.assertEqual(sum(row.values()), 12)
            self.assertEqual((row['held_kg'], row['delivered_kg']), (held, supplied))

    def test_invalid_recovery(self):
        for change in [dict(site=set()), dict(approved=1), dict(residual_kg=12), dict(loss_kg=-1)]:
            with self.assertRaises(ValueError):
                self.phosphorus(**change)

    def supply(self, requests):
        return ammonia_batch({'allocated_kwh_h2': {'earth.ammonia-synthesis': 240}},
                             kwh_h2_per_kg=6, imports_kg=10, requests_kg=requests)

    def budget(self, **changes):
        args = dict(ammonia=self.supply({'farms': 40, 'shipping': 20}),
                    crop=self.sow({'grain': Sowing(1, 100, 100, 2, 60)}, land_ha=1),
                    opening_n=20, opening_p=5, applied_nh3=34, recovered_n=0,
                    recovered_p=self.phosphorus()['delivered_kg'], harvest_n=36, harvest_p=8,
                    nitrate_n=2, ammonia_n=1.5, nitrous_n=.5, runoff_p=1)
        return field_budget(**(args | changes))

    def test_ammonia_is_not_elemental_n(self):
        row = self.budget()
        self.assertEqual((row['unused_nh3'], row['fertiliser_n']), (6, 28))
        self.assertEqual((row['surplus_n'], row['loss_n'], row['closing_n']), (-8, 4, 8))
        self.assertEqual((row['surplus_p'], row['closing_p']), (-2, 2))

    def test_shipping_priority_changes_farm_stock(self):
        supply = self.supply({'shipping': 20, 'farms': 40})
        with self.assertRaises(ValueError):
            self.budget(ammonia=supply)
        row = self.budget(ammonia=supply, applied_nh3=30)
        self.assertAlmostEqual(row['closing_n'], 20 + 30 * 14 / 17 - 36 - 4)

    def test_rotation_carries_net_stock_not_gross_fixation(self):
        pulse = self.sow({'pulse': Sowing(1, 100, 100, 1, 60, 50)}, land_ha=1)
        first = self.budget(crop=pulse, applied_nh3=0, harvest_n=38, harvest_p=3, recovered_p=0)
        self.assertEqual((first['closing_n'], first['closing_p']), (28, 1))
        with self.assertRaises(ValueError):
            self.budget(opening_n=28, opening_p=1)
        second = self.budget(opening_n=first['closing_n'], opening_p=first['closing_p'],
                             recovered_p=self.phosphorus(delivery_limit_kg=8)['delivered_kg'])
        self.assertEqual((second['closing_n'], second['closing_p']), (16, 0))

    def test_failed_planting_adds_no_nitrogen(self):
        missed = self.sow({'pulse': Sowing(1, 100, 100, 1, 60, 50)}, land_ha=1, cover_use_mm=25)
        self.assertEqual(missed['fixed_n'], 0)
        with self.assertRaises(ValueError):
            self.budget(crop=missed, applied_nh3=0)

    def test_unapproved_recovery_cannot_cover_phosphorus_deficit(self):
        with self.assertRaises(ValueError):
            self.budget(recovered_p=self.phosphorus(approved=False)['delivered_kg'])
