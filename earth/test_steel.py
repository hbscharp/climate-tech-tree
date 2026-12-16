import unittest

from flexibility import hydrogen_balance
from pilot import missing
from steel import Lot, steel_plan
from validate import load


class SteelTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.structural-reuse', 'earth.scrap-grading', 'earth.arc-furnace',
                     'earth.reduction-plant', 'earth.hydrogen-delivery'}
        self.members = Lot('frame', 200, 'reuse', True)
        self.scrap = Lot('sorted', 500, 'scrap', True)

    def plan(self, **changes):
        args = dict(site=self.site, lots=[self.members, self.scrap], demand_t=1000, scrap_yield=.9,
                    hydrogen_share=1, grid_kg_mwh=50, power_mwh=1500, furnace_t=800,
                    conventional_t=1000, hydrogen_t=620)
        return steel_plan(self.catalogue, **(args | changes))

    def test_public_works_portfolios(self):
        full = [self.members, self.scrap]
        scarce = [self.members, Lot('sorted', 200, 'scrap', True)]
        for lots, share, primary, power, other, clean, dirty in (
                ([], 0, 1000, 200, 2000, 2010, 2140),
                (full, 0, 350, 315, 755, 770.75, 975.5),
                (full, 1, 350, 1470, 125, 198.5, 1154),
                (scarce, 1, 620, 2280, 152, 266, 1748)):
            for grid, expected in ((50, clean), (700, dirty)):
                with self.subTest(share=share, primary=primary, grid=grid):
                    row = self.plan(lots=lots, hydrogen_share=share, grid_kg_mwh=grid, power_mwh=2300)
                    self.assertTrue(row['feasible'])
                    self.assertEqual(sum(row['proposed_t'].values()), 1000)
                    self.assertEqual((row['primary_t'], row['power_mwh']), (primary, power))
                    self.assertAlmostEqual(row['other_co2e_t'], other)
                    self.assertAlmostEqual(row['total_co2e_t'], expected)
                    self.assertEqual(row['scrap_feed_t'], row['proposed_t']['scrap'] + row['residue_t'])

    def test_compare_only_the_primary_route(self):
        for grid, difference in ((50, -572.25), (700, 178.5), (1800 / 3.3, 0)):
            baseline = self.plan(grid_kg_mwh=grid, hydrogen_share=0)
            alternative = self.plan(grid_kg_mwh=grid)
            self.assertAlmostEqual(alternative['total_co2e_t'] - baseline['total_co2e_t'], difference)

    def test_unsuitable_scrap_cannot_fill_an_order(self):
        lots = [self.members, Lot('clean', 200, 'scrap', True), Lot('mixed', 300, 'scrap', False)]
        row = self.plan(lots=lots)
        self.assertFalse(row['feasible'])
        self.assertEqual((row['unqualified_t'], row['residue_t']), (300, 20))
        self.assertEqual(row['shortfall']['power_mwh'], 780)
        self.assertTrue(self.plan(lots=lots, power_mwh=2280)['feasible'])

    def test_no_double_use_of_members(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.plan(lots=[self.members, Lot('frame', 200, 'scrap', True)])
        row = self.plan(lots=[Lot('unsafe', 200, 'reuse', False), self.scrap])
        self.assertEqual(row['primary_t'], 550)
        self.assertEqual(row['proposed_t']['reuse'], 0)

    def test_limit_processing_to_demand(self):
        row = self.plan(demand_t=290)
        self.assertEqual((row['scrap_feed_t'], row['unused_scrap_t'], row['residue_t']), (100, 400, 10))
        row = self.plan(demand_t=150, site={'earth.structural-reuse'})
        self.assertTrue(row['feasible'])
        self.assertEqual((row['unused_reuse_t'], row['unused_scrap_t']), (50, 500))

    def test_shared_furnace_and_primary_capacity(self):
        row = self.plan(furnace_t=600)
        self.assertFalse(row['feasible'])
        self.assertEqual(row['shortfall']['furnace_t'], 200)
        mixed = self.plan(furnace_t=600, hydrogen_share=.4, conventional_t=200)
        self.assertEqual(mixed['shortfall']['furnace_t'], 0)
        self.assertEqual(mixed['shortfall']['conventional_t'], 10)
        self.assertFalse(mixed['feasible'])
        self.assertTrue(self.plan(furnace_t=600, hydrogen_share=.4, conventional_t=210)['feasible'])

    def test_competing_hydrogen_and_power_allocations(self):
        # Illustrative delivery constraint only. Production electricity is in the route factor.
        stock = hydrogen_balance(self.catalogue, {'earth.hydrogen-reserve'}, opening_kwh_h2=525000,
                                 capacity_kwh_h2=525000, electric_offer_kwh=0, storage_efficiency=1,
                                 withdrawals_kwh_h2={'earth.ammonia-synthesis': 75000}, power_efficiency=.5)
        row = self.plan(hydrogen_t=stock['closing_kwh_h2'] / 1500, power_mwh=1500 - 100)
        self.assertEqual(row['shortfall']['hydrogen_t'], 50)
        self.assertEqual(row['shortfall']['power_mwh'], 70)
        self.assertFalse(row['feasible'])
        self.assertTrue(self.plan(hydrogen_t=300, hydrogen_share=300/350, power_mwh=1400)['feasible'])

    def test_route_gates_do_not_block_other_supply(self):
        for capability in self.site:
            self.assertIn(capability, self.plan(site=self.site - {capability})['blockers'])
        self.assertTrue(self.plan(site=set(), lots=[], hydrogen_share=0, furnace_t=0)['feasible'])
        self.assertTrue(self.plan(site=self.site - {'earth.scrap-grading'}, lots=[self.members],
                                  power_mwh=3000, hydrogen_t=800)['feasible'])

    def test_repair_and_ore_pilot_are_distinct_from_production(self):
        self.assertEqual(missing(self.catalogue, 'earth.remanufacture', 'operate',
                                 {'earth.repair-rights'}, 'site'), ['earth.repair-workshop'])
        outputs = [e['target'] for e in self.catalogue['relationships']
                   if e['from'] == 'earth.ore-pilot' and e['type'] == 'produces']
        self.assertEqual(outputs, ['earth.ore-evidence'])
        self.assertTrue(self.plan()['feasible'])

    def test_invalid_inputs(self):
        for change in (dict(demand_t=-1), dict(power_mwh=float('nan')), dict(hydrogen_share=1.2),
                       dict(scrap_yield=0), dict(scrap_yield=1.01)):
            with self.assertRaises(ValueError):
                self.plan(**change)
        with self.assertRaises(ValueError):
            Lot('unknown', 10, 'scrap', 1)
