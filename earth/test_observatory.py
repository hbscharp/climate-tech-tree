import unittest
from dataclasses import replace

from observatory import Series, handover, review
from validate import load
from water import Stores, season


class ObservatoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.satellite-access', 'earth.data-sharing', 'earth.archive-custody'}
        self.costs = {'custody': 10, 'overlap': 20, 'renewal': 30}
        self.old = Series('A', 'basin', 'opening storage', 'mm', (2050, 1), (0, -4, -8, None, None, None))
        self.new = replace(self.old, source='B', values=(None, 4, 0, -4, -8, -12))
        self.field = replace(self.old, source='well network', values=(0, -4, -8, -12, -16, -20))

    def plan(self, priorities=('custody', 'overlap', 'renewal'), funds=60, shared=True):
        return handover(self.catalogue, self.region, priorities, funds=funds, costs=self.costs, shared=shared)

    def run_review(self, plan=None, **changes):
        args = dict(old=self.old, new=self.new, field=self.field, switch=3, spread_limit=1, field_limit=2)
        return review(self.plan() if plan is None else plan, **(args | changes))

    def test_apparent_rebound_is_a_sensor_change(self):
        result = self.run_review()
        self.assertEqual((result['pairs'], result['offset']), (2, 8))
        self.assertEqual([r['raw'] for r in result['rows']], [0, -4, -8, -4, -8, -12])
        self.assertEqual(tuple(r['confirmed'] for r in result['rows']), self.field.values)
        self.assertEqual(result['gaps'], ())

    def test_commercial_and_shared_access_without_domestic_launch(self):
        shared = self.run_review()
        self.region.remove('earth.data-sharing')
        self.assertEqual(self.plan()['funds'], 60)
        self.assertEqual(self.run_review()['calibration'], 'no access')
        self.assertEqual(self.run_review(self.plan(shared=False)), shared)
        self.region.remove('earth.satellite-access')
        self.assertFalse(self.plan(shared=False)['funded'])

    def test_renewal_without_overlap_preserves_raw_not_comparable_data(self):
        plan = self.plan(('custody', 'renewal', 'overlap'), funds=40)
        result = self.run_review(plan)
        self.assertEqual((plan['funds'], plan['status']['overlap']), (0, 'unfunded'))
        self.assertEqual(result['gaps'], (3, 4, 5))
        self.assertEqual(result['rows'][-1]['raw'], -12)
        self.assertIsNone(result['rows'][-1]['comparable'])

    def test_archive_does_not_supply_new_readings(self):
        result = self.run_review(self.plan(funds=40))
        self.assertEqual(result['offset'], 8)
        self.assertEqual(result['gaps'], (3, 4, 5))
        self.assertIsNone(result['rows'][3]['raw'])

    def test_withdrawal_without_custody_loses_comparison_history(self):
        self.region.remove('earth.archive-custody')
        plan = self.plan()
        self.assertEqual(plan['funds'], 10)
        result = self.run_review(plan)
        self.assertEqual(result['calibration'], 'archive unavailable')
        self.assertIsNone(result['rows'][0]['raw'])
        self.assertEqual(result['rows'][3]['raw'], -4)
        self.assertEqual(result['gaps'], tuple(range(6)))

    def test_no_lookahead_to_fill_missing_pair(self):
        new = replace(self.new, values=(None, None, 0, -4, -8, -12))
        old = replace(self.old, values=(0, -4, -8, -12, -16, -20))
        result = self.run_review(new=new, old=old)
        self.assertEqual(result['pairs'], 1)
        self.assertIsNone(result['offset'])

    def test_drift_refuses_constant_offset(self):
        new = replace(self.new, values=(None, 4, 3, -4, -8, -12))
        self.assertEqual(self.run_review(new=new)['calibration'], 'unstable offset')
        self.assertEqual(self.run_review(new=new, spread_limit=3)['offset'], 9.5)

    def test_disputed_and_unchecked_are_different(self):
        field = replace(self.field, values=(0, -4, -8, -10, None, -14))
        result = self.run_review(field=field)
        self.assertEqual(result['disputed'], (5,))
        self.assertEqual(result['rows'][3]['confirmed'], -12)
        self.assertIsNone(result['rows'][4]['disputed'])
        self.assertEqual(result['rows'][5]['difference'], -6)
        self.assertIsNone(result['rows'][5]['confirmed'])

    def test_field_record_does_not_patch_a_remote_gap(self):
        new = replace(self.new, values=(None, 4, 0, -4, None, -12))
        result = self.run_review(new=new)
        self.assertEqual(result['gaps'], (4,))
        self.assertEqual(result['rows'][4]['field'], -16)
        self.assertIsNone(result['rows'][4]['confirmed'])

    def test_supplied_or_linked_basin_change_is_not_extra_water(self):
        opening = Stores(100_000_000)
        water = season(self.catalogue, set(), opening=opening, inflow_m3=0, diversion_m3=0,
                       permit_m3=0, crop_m3=0, evaporation_m3=0, minimum_m3=0, baseflow_m3=20_000_000)
        change_mm = (water['closing'].aquifer_m3 - opening.aquifer_m3) * 1000 / 1_000_000_000
        linked = replace(self.field, values=self.field.values[:-1] + (change_mm,))
        self.assertEqual(self.run_review(field=linked), self.run_review())
        self.assertIsNone(self.run_review(self.plan(funds=0), field=linked)['rows'][-1]['confirmed'])
        self.assertEqual(water['closing'].aquifer_m3, 80_000_000)

    def test_incompatible_comparisons(self):
        for change in (dict(source='A'), dict(region='well'), dict(reference='another year'),
                       dict(unit='m'), dict(first_month=(2050, 2)), dict(values=(0,))):
            with self.assertRaises(ValueError):
                self.run_review(field=replace(self.field, **change))

    def test_invalid_contracts_and_observations(self):
        for priorities in [('renewal', 'renewal'), ('unknown',)]:
            with self.assertRaises(ValueError):
                self.plan(priorities)
        for change in (dict(switch=0), dict(switch=6), dict(field_limit=-1), dict(spread_limit=float('nan'))):
            with self.assertRaises(ValueError):
                self.run_review(**change)
        with self.assertRaises(ValueError):
            replace(self.field, values=(float('nan'),))
