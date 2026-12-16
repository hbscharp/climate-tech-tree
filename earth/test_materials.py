import unittest

from materials import Metal, concrete_plan, conductor_comparison, joint_clinker, kiln_balance, recover_packs
from steel import Lot, steel_plan
from storage import Store
from validate import load
from vehicles import RoadPack, retire_pack


class MaterialTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.concrete-design', 'earth.slag-evidence', 'earth.metal-refinery',
                     'earth.structural-reuse', 'earth.scrap-grading', 'earth.arc-furnace',
                     'earth.reduction-plant', 'earth.hydrogen-delivery'}

    def concrete(self, **changes):
        args = dict(site=self.site, volume_m3=900, binder_kg_m3=270, clinker_fraction=.6,
                    life_years=60, horizon_years=60, qualified=True, substitutes_t=100,
                    recovered_t=0, virgin_capacity_t=300)
        return concrete_plan(self.catalogue, **(args | changes))

    def joint(self, furnace=800, **changes):
        steel = steel_plan(self.catalogue, self.site, [Lot('beams', 200, 'reuse', True),
                           Lot('scrap', 500, 'scrap', True)], demand_t=1000, scrap_yield=.9,
                           hydrogen_share=1, grid_kg_mwh=50, power_mwh=1500, furnace_t=furnace,
                           conventional_t=0, hydrogen_t=350)
        args = dict(site=self.site, completed_scrap_t=450, clean_paste_t=60, flux_t_per_steel_t=.1,
                    slag_t_per_paste_t=.8, qualified_fraction=.9, road_slag_t=6, incremental_mwh_t=.1)
        return joint_clinker(self.catalogue, steel=steel, **(args | changes))

    def test_carbonate_not_clinker_or_heat(self):
        for intensity, total in ((0, 44), (250, 54)):
            row = kiln_balance(decomposed_carbonate_t=100, heat_mwh=40, heat_kg_co2e_mwh=intensity)
            self.assertEqual((row['lime_t'], row['process_co2_t']), (56, 44))
            self.assertEqual(row['total_co2e_t'], total)
        row = kiln_balance(decomposed_carbonate_t=0, heat_mwh=40, heat_kg_co2e_mwh=250)
        self.assertEqual(row['total_co2e_t'], 10)

    def test_multiply_volume_dosage_and_fraction(self):
        original = self.concrete(volume_m3=1000, binder_kg_m3=300, clinker_fraction=.8)
        improved = self.concrete()
        self.assertEqual(original['clinker_t'], 240)
        self.assertEqual(improved['binder_t'], 243)
        self.assertAlmostEqual(improved['clinker_t'], 145.8)
        self.assertAlmostEqual(1 - improved['clinker_t'] / original['clinker_t'], .3925)
        self.assertAlmostEqual(improved['substitutes_t'], 97.2)

    def test_exposure_and_replacement(self):
        self.assertFalse(self.concrete(qualified=False)['feasible'])
        for life, count in ((60, 1), (59, 2), (30, 2), (29, 3)):
            row = self.concrete(life_years=life, substitutes_t=300, virgin_capacity_t=500)
            self.assertEqual(row['placements'], count)
            self.assertAlmostEqual(row['clinker_t'], count * 145.8)

    def test_no_unlimited_blends_or_mandatory_local_clay(self):
        self.assertTrue(self.concrete(site={'earth.concrete-design'})['feasible'])
        row = self.concrete(substitutes_t=60, virgin_capacity_t=120)
        self.assertFalse(row['feasible'])
        self.assertAlmostEqual(row['shortfall']['substitutes_t'], 37.2)
        self.assertAlmostEqual(row['shortfall']['virgin_t'], 25.8)
        surplus = self.concrete(recovered_t=200)
        self.assertEqual(surplus['virgin_t'], 0)
        self.assertAlmostEqual(surplus['unused_recovered_t'], 54.2)
        with self.assertRaises(ValueError):
            self.concrete(site=set())

    def test_joint_heat_and_road_allocation(self):
        row = self.joint()
        self.assertEqual((row['paste_used_t'], row['unused_paste_t']), (45, 15))
        self.assertEqual(row['slag_t'], row['road_slag_t'] + row['clinker_t'] + row['off_grade_t'])
        self.assertEqual((row['clinker_t'], row['off_grade_t'], row['additional_mwh']), (27, 3, 3))
        supported = self.concrete(recovered_t=row['clinker_t'], virgin_capacity_t=120)
        self.assertTrue(supported['feasible'])
        self.assertAlmostEqual(supported['virgin_t'], 118.8)
        self.assertAlmostEqual(self.joint(road_slag_t=0)['clinker_t'], 32.4)
        with self.assertRaises(ValueError):
            self.joint(road_slag_t=37)

    def test_real_heats_not_furnace_nameplate(self):
        for steel, paste, expected in ((0, 60, 0), (200, 60, 20), (450, 10, 10)):
            row = self.joint(completed_scrap_t=steel, clean_paste_t=paste, road_slag_t=0)
            self.assertEqual(row['paste_used_t'], expected)
        self.assertEqual(self.joint(qualified_fraction=0)['clinker_t'], 0)
        for changes in (dict(furnace=600), dict(completed_scrap_t=451), dict(site=set())):
            with self.assertRaises(ValueError):
                self.joint(**changes)

    def test_recycle_once_after_retirement(self):
        assets = {'a': RoadPack(40, 0, 10, .9)}
        assay = {'a': {'copper': Metal(10, .9, .8), 'aluminium': Metal(20, .8, 1)}}
        stationary = retire_pack(self.catalogue, {'earth.vehicle-workshop'}, assets, 'a',
                                 stationary=Store('earth.battery-dispatch', 25, 5, 5, .9), passed=True)
        retired = retire_pack(self.catalogue, set(), assets, 'a')
        row = recover_packs(self.catalogue, self.site, retired, assay, capacity_kg=30)
        copper = row['streams']['copper']
        self.assertAlmostEqual(copper['qualified_kg'], 7.2)
        self.assertAlmostEqual(copper['off_grade_kg'], 1.8)
        self.assertEqual(copper['loss_kg'], 1)
        self.assertEqual(row['streams']['aluminium']['qualified_kg'], 16)
        for stream in row['streams'].values():
            self.assertAlmostEqual(stream['input_kg'], stream['qualified_kg'] + stream['off_grade_kg'] + stream['loss_kg'])
        for unavailable in (assets, stationary, row['assets'], {}):
            with self.assertRaises(ValueError):
                recover_packs(self.catalogue, self.site, unavailable, assay, capacity_kg=30)

    def test_whole_pack_queue_and_refinery_gate(self):
        assets = {'a': 'recycling', 'b': 'recycling'}
        assays = {key: {'copper': Metal(10, .9, 1)} for key in assets}
        row = recover_packs(self.catalogue, self.site, assets, assays, capacity_kg=15)
        self.assertEqual(row['waiting'], ['b'])
        self.assertEqual(row['assets'], {'a': 'processed', 'b': 'recycling'})
        self.assertEqual(row['unused_capacity_kg'], 5)
        self.assertEqual(assets['a'], 'recycling')
        with self.assertRaises(ValueError):
            recover_packs(self.catalogue, set(), assets, assays, capacity_kg=15)

    def test_conductor_mass_and_losses_at_equal_duty(self):
        duty = dict(original_kg=100, original_loss_kwh=1000, resistivity_ratio=1.6, density_ratio=.3)
        narrow = conductor_comparison(**duty, area_ratio=1, joints_passed=True)
        self.assertEqual((narrow['mass_kg'], narrow['loss_kwh']), (30, 1600))
        self.assertFalse(narrow['meets_loss_and_joint_checks'])
        for passed in (True, False):
            wide = conductor_comparison(**duty, area_ratio=1.6, joints_passed=passed)
            self.assertEqual((wide['mass_kg'], wide['loss_kwh']), (48, 1000))
            self.assertEqual(wide['meets_loss_and_joint_checks'], passed)
        with self.assertRaises(ValueError):
            conductor_comparison(**duty, area_ratio=0, joints_passed=True)

    def test_trials_produce_evidence_not_inventory(self):
        for project, evidence in (('slag-trial', 'slag-evidence'), ('conductor-trials', 'conductor-evidence'),
                                  ('binder-trials', 'structural-evidence')):
            outputs = [e['target'] for e in self.catalogue['relationships']
                       if e['from'] == 'earth.' + project and e['type'] == 'produces']
            self.assertEqual(outputs, ['earth.' + evidence])

    def test_reject_invalid_inputs(self):
        for changes in (dict(life_years=0), dict(volume_m3=-1), dict(clinker_fraction=1.1),
                        dict(qualified=1), dict(substitutes_t=float('nan'))):
            with self.assertRaises(ValueError):
                self.concrete(**changes)
        with self.assertRaises(ValueError):
            self.joint(qualified_fraction=1.1)
        with self.assertRaises(ValueError):
            Metal(10, -.1, .8)
