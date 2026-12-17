import unittest

from farm_systems import herd
from land import CO2_PER_C, Pools, biomass, compare, landscape, wetland
from validate import load


class LandTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.char-line', 'earth.separator', 'earth.carbon-link', 'earth.injection-site'}
        self.route = dict(separated_t=40, transport_t=38, loss_fraction=0, injection_t=37,
                          remaining_t=100, released_t=1, verified_t=34)

    def step(self, opening, **changes):
        args = dict(growth_c=0, soil_gain_c=0, soil_limit_c=24)
        row = landscape(opening, **(args | changes))
        self.assertAlmostEqual(opening.total_c + row['uptake_c'], row['closing'].total_c + row['released_c'])
        return row

    def test_soil_saturation_and_reference_growth(self):
        initial = Pools(100, 20)
        stocks = initial
        flows = []
        for growth in [6, 2, 0]:
            row = self.step(stocks, growth_c=growth, soil_gain_c=3)
            flows.append(row['uptake_c'])
            stocks = row['closing']
        self.assertEqual(flows, [9, 3, 0])
        self.assertEqual(stocks, Pools(108, 24))
        reference = self.step(initial, growth_c=3)
        report = compare(actual_co2_t=(initial.total_c - stocks.total_c) * CO2_PER_C,
                         baseline_co2_t=reference['net_co2_t'], displaced_co2_t=2)
        self.assertAlmostEqual(report['additional_drawdown_co2_t'], 31)
        self.assertEqual(report['avoided_co2_t'], 0)

    def test_protection_does_not_remove_standing_stock(self):
        initial = Pools(100, 20)
        unchanged = self.step(initial)
        threatened = self.step(initial, mortality_c=12, burned_c=12)
        row = compare(actual_co2_t=unchanged['net_co2_t'], baseline_co2_t=threatened['net_co2_t'])
        self.assertEqual((row['avoided_co2_t'], row['additional_drawdown_co2_t']), (44, 0))

    def test_fire_transfers_then_decay_and_soil_reversal(self):
        fire = self.step(Pools(108, 24), mortality_c=20, burned_c=6)
        self.assertEqual(fire['closing'], Pools(88, 24, 14))
        self.assertAlmostEqual(fire['net_co2_t'], 22)
        later = self.step(fire['closing'], decay_c=10, soil_loss_c=2)
        self.assertEqual(later['closing'], Pools(88, 22, 4))
        self.assertAlmostEqual(later['net_co2_t'], 44)
        self.assertEqual(self.step(later['closing'])['released_c'], 0)

    def test_no_impossible_land_draws(self):
        for change in [dict(mortality_c=101), dict(burned_c=1), dict(decay_c=1),
                       dict(soil_loss_c=21), dict(growth_c=float('nan'))]:
            with self.assertRaises(ValueError):
                self.step(Pools(100, 20), **change)

    def test_rewetting_can_slow_loss_without_removal(self):
        row = wetland(drained_oxidation_c=10, oxidation_c=2, accumulation_c=0,
                      drained_ch4_kg=10, ch4_kg=60)
        self.assertAlmostEqual(row['actual_co2_t'], 2 * CO2_PER_C)
        self.assertAlmostEqual(row['avoided_co2_t'], 8 * CO2_PER_C)
        self.assertEqual((row['additional_drawdown_co2_t'], row['methane_change_kg']), (0, 50))

    def test_peat_accumulation_and_avoidance_are_distinct(self):
        row = wetland(drained_oxidation_c=10, oxidation_c=1, accumulation_c=2,
                      drained_ch4_kg=10, ch4_kg=60)
        self.assertAlmostEqual(row['avoided_co2_t'], 10 * CO2_PER_C)
        self.assertAlmostEqual(row['additional_drawdown_co2_t'], CO2_PER_C)
        self.assertAlmostEqual(row['benefit_co2_t'], row['avoided_co2_t'] + row['additional_drawdown_co2_t'])

    def farm(self, residues=100):
        return herd(residues_t=residues, retained_t=50, fed_t=30, fuel_t=10, forage_t=90,
                    reserve_t=20, imports_t=0, animals=100, feed_t_head=1, enteric_kg_head=20,
                    storage_ch4_kg=100, excreted_p_kg_head=.4, collected_fraction=.5, storage_loss_p_kg=2)

    def lot(self, **changes):
        args = dict(site=self.site, farm=self.farm(), char_feed_t=0, energy_feed_t=0,
                    carbon_fraction=.5, char_product_t=0, char_carbon_fraction=.8,
                    persistent_fraction=.75, alternative_retained_c=0, opening_live_c=100,
                    standing_harvest_c=0, regrowth_c=0, baseline_growth_c=0, supply_co2_t=0)
        args.update(changes)
        row = biomass(self.catalogue, **args)
        retained_t = row['storage']['retained_t'] if row['storage'] else 0
        inputs = args['opening_live_c'] + (args['char_feed_t'] + args['energy_feed_t']) * args['carbon_fraction']
        closing = row['closing_live_c'] + row['retained_char_c'] + retained_t / CO2_PER_C
        self.assertAlmostEqual(inputs, closing + (row['actual_co2_t'] - args['supply_co2_t']) / CO2_PER_C)
        return row

    def test_char_carbon_not_product_weight(self):
        args = dict(char_feed_t=10, char_product_t=4, supply_co2_t=1)
        row = self.lot(**args, alternative_retained_c=1.5)
        self.assertAlmostEqual(row['retained_char_c'], 2.4)
        self.assertAlmostEqual(row['benefit_co2_t'], 2.3)
        self.assertEqual(row['additional_drawdown_co2_t'], 0)
        poorer = self.lot(**args, alternative_retained_c=3)
        self.assertLess(poorer['benefit_co2_t'], 0)

    def test_competing_residue_claims_and_poor_harvest(self):
        row = self.lot(char_feed_t=6, char_product_t=2, energy_feed_t=4,
                       route=self.route | {'separated_t': 6, 'verified_t': 5})
        self.assertEqual(row['unused_residues_t'], 0)
        self.assertEqual(row['storage']['retained_t'], 5)
        for changes in [dict(char_feed_t=6, energy_feed_t=5), dict(farm=self.farm(95), char_feed_t=6),
                        dict(char_feed_t=10, char_product_t=7), dict(energy_feed_t=1, alternative_retained_c=1),
                        dict(persistent_fraction=1.1), dict(standing_harvest_c=101)]:
            with self.assertRaises(ValueError):
                self.lot(**changes)

    def test_regrowth_is_not_assumed_and_capture_is_not_second_uptake(self):
        args = dict(standing_harvest_c=12, supply_co2_t=4, route=self.route)
        early = self.lot(**args)
        self.assertEqual(early['combustion_co2_t'], 44)
        self.assertEqual((early['storage']['retained_t'], early['storage']['verified_t']), (36, 34))
        self.assertEqual((early['actual_co2_t'], early['additional_drawdown_co2_t']), (12, 0))
        later = self.lot(**args, regrowth_c=12, baseline_growth_c=3)
        self.assertEqual((later['actual_co2_t'], later['additional_drawdown_co2_t']), (-32, 21))
        self.assertEqual(later['closing_live_c'], 100)
        self.assertEqual(self.lot(**args, regrowth_c=12, baseline_growth_c=10)['additional_drawdown_co2_t'], 0)
        self.assertEqual(self.lot(standing_harvest_c=12, supply_co2_t=4, regrowth_c=12)['actual_co2_t'], 4)

    def test_unverified_storage_does_not_change_atmospheric_balance(self):
        row = self.lot(standing_harvest_c=12, route=self.route | {'verified_t': 0})
        self.assertEqual(row['actual_co2_t'], 8)
        self.assertEqual(row['storage']['remaining_t'], 63)
        with self.assertRaises(ValueError):
            self.lot(standing_harvest_c=10, route=self.route)

    def test_conversion_and_storage_gates(self):
        with self.assertRaises(ValueError):
            self.lot(site=set(), char_feed_t=10, char_product_t=4)
        for gate in ['earth.separator', 'earth.carbon-link', 'earth.injection-site']:
            with self.assertRaises(ValueError):
                self.lot(site=self.site - {gate}, standing_harvest_c=12, route=self.route)
