import unittest
from dataclasses import replace

from farm_systems import field_day
from generation import hydro_hour
from validate import load
from vehicles import RoadPack
from water import Stores, Well, gauge_check, level_change, season


M = 1000000


class WaterTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.well-access', 'earth.recharge-site'}
        self.well = Well(300, 300, 0, 20, 30, .75)

    def reach(self, **changes):
        args = dict(site=self.site, opening=Stores(), inflow_m3=0, diversion_m3=0, permit_m3=0,
                    crop_m3=0, evaporation_m3=0, minimum_m3=0) | changes
        row = season(self.catalogue, **args)
        start, end = args['opening'], row['closing']
        inputs = (start.aquifer_m3 + start.pending_recharge_m3 + start.delayed_return_m3
                  + args['inflow_m3'] + args.get('natural_recharge_m3', 0))
        outputs = (end.aquifer_m3 + end.pending_recharge_m3 + end.delayed_return_m3
                   + row['depletion_m3'] + row['gauge_m3'] + row['nonrecoverable_m3'])
        self.assertAlmostEqual(inputs, outputs)
        return row

    def drip(self, **changes):
        args = dict(inflow_m3=150*M, diversion_m3=80*M, permit_m3=100*M,
                    crop_m3=60*M, evaporation_m3=5*M, minimum_m3=80*M)
        return self.reach(**(args | changes))

    def test_stage_3e_diversion_is_not_depletion(self):
        old = self.drip(diversion_m3=100*M, evaporation_m3=10*M)
        fixed = self.drip(site=set())
        expanded = self.drip(diversion_m3=96*M, crop_m3=72*M, evaporation_m3=6*M)
        for row, returned, depleted, gauge, gap in [(old, 30, 70, 80, 0), (fixed, 15, 65, 85, 0),
                                                    (expanded, 18, 78, 72, 8)]:
            self.assertEqual(row['immediate_return_m3'], returned*M)
            self.assertEqual(row['depletion_m3'], depleted*M)
            self.assertEqual(row['gauge_m3'], gauge*M)
            self.assertEqual(row['shortfall_m3'], gap*M)
            self.assertEqual(row['permit_excess_m3'], 0)
        self.assertEqual(self.drip(permit_m3=75*M)['permit_excess_m3'], 5*M)

    def test_delayed_return_available_once_below_diversion(self):
        now = self.drip(delayed_m3=7.5*M)
        self.assertEqual((now['gauge_m3'], now['shortfall_m3']), (77.5*M, 2.5*M))
        later = self.reach(opening=now['closing'])
        self.assertEqual(later['gauge_m3'], 7.5*M)
        self.assertEqual(self.reach(opening=later['closing'])['gauge_m3'], 0)
        with self.assertRaises(ValueError):
            self.reach(opening=now['closing'], diversion_m3=1)

    def test_water_quality_and_gauge_outage(self):
        row = self.drip(degraded_m3=10*M)
        self.assertEqual((row['gauge_m3'], row['usable_m3'], row['shortfall_m3']), (85*M, 75*M, 5*M))
        for reading, status in [(None, 'missing'), (0, 'disputed'), (84*M, 'consistent'), (87*M, 'disputed')]:
            self.assertEqual(gauge_check(row['gauge_m3'], reading, M), status)
        self.assertEqual(row['closing'], Stores())

    def test_turbine_water_and_baseflow_are_internal_transfers(self):
        hydro = hydro_hour(inflow_m3=120, turbine_limit_m3=100, kwh_per_m3=.2)
        self.assertEqual(hydro['generated_kwh'], 20)
        result = self.reach(inflow_m3=hydro['downstream_m3'], opening=Stores(50),
                            natural_recharge_m3=5, baseflow_m3=10, diversion_m3=100,
                            permit_m3=100, crop_m3=60, evaporation_m3=10)
        self.assertEqual((result['gauge_m3'], result['closing'].aquifer_m3), (60, 45))

    def test_recharge_limited_by_flow_quality_and_works(self):
        args = dict(recharge_request_m3=20*M, recharge_limit_m3=10*M, source_passed=True)
        for changes, accepted in [({}, 5), ({'source_passed': False}, 0), ({'recharge_limit_m3': 2*M}, 2),
                                  ({'recharge_request_m3': M}, 1), ({'degraded_m3': 6*M}, 0)]:
            row = self.drip(**(args | changes))
            self.assertEqual(row['managed_recharge_m3'], accepted*M)
            self.assertEqual(row['closing'], Stores(pending_recharge_m3=accepted*M))
            self.assertEqual(row['gauge_m3'], (85-accepted)*M)
        with self.assertRaises(ValueError):
            self.drip(site=set(), **args)

    def test_pending_is_not_a_pumping_credit(self):
        wet = self.drip(recharge_request_m3=20*M, recharge_limit_m3=10*M, source_passed=True,
                        well=self.well)
        self.assertEqual(wet['pumped_m3'], 0)
        still_pending = self.reach(opening=wet['closing'], well=self.well)
        self.assertEqual(still_pending['closing'], wet['closing'])
        later = self.reach(opening=wet['closing'], verified_m3=3*M, nonrecoverable_m3=M)
        self.assertEqual(later['closing'], Stores(3*M, 0, M))
        with self.assertRaises(ValueError):
            self.reach(opening=later['closing'], verified_m3=2*M)

    def test_seepage_cannot_also_return_to_river(self):
        row = self.drip(seepage_m3=10*M)
        self.assertEqual(row['gauge_m3'], 75*M)
        self.assertEqual(row['closing'].pending_recharge_m3, 10*M)
        with self.assertRaises(ValueError):
            self.drip(seepage_m3=10*M, delayed_m3=6*M)

    def test_field_power_and_lift(self):
        day = field_day(self.catalogue, {'earth.farm-service', 'earth.farm-drive', 'earth.feeder-import'},
                        baseline_kw=[10, 10, 0, 0], pump_kw=[0, 0, 10, 10], pump_deadline=4,
                        pump_limit_kw=10, feeder_kw=20, pack=RoadPack(40, 4, 20, .9, 4),
                        departure=2, rain=4, duty_kwh=18, ha_per_hour=3, consent=True)
        self.assertEqual((sum(day['imports_kwh']), day['pump_kwh']), (60, 20))
        for head in (30, 60):
            well = replace(self.well, pump_kwh=day['pump_kwh'], head_m=head)
            row = self.reach(opening=Stores(500), well=well, crop_m3=80)
            self.assertAlmostEqual(row['pumped_m3'], 20 / .109 * 30 / head)
            self.assertAlmostEqual(row['pump_used_kwh'], 20)
            self.assertEqual(row['depletion_m3'], 80)

    def test_permit_and_protected_groundwater(self):
        for well, expected in [(replace(self.well, permit_m3=50), 50), (replace(self.well, request_m3=80), 80),
                               (replace(self.well, protected_m3=90), 10), (self.well, 100)]:
            result = self.reach(opening=Stores(100), well=well, crop_m3=expected)
            self.assertEqual(result['pumped_m3'], expected)
            self.assertEqual(result['unmet_pump_m3'], well.request_m3 - expected)
            self.assertAlmostEqual(result['pump_used_kwh'], expected * .109)
        with self.assertRaises(ValueError):
            self.reach(opening=Stores(100), well=self.well, site=set())

    def test_drawdown_needs_area_and_specific_yield(self):
        start = Stores(500000)
        end = self.reach(opening=start, baseflow_m3=100000)['closing']
        for area, sy, delta in [(M, .1, -1), (M, .2, -.5), (2*M, .2, -.25)]:
            self.assertAlmostEqual(level_change(start, end, area_m2=area, specific_yield=sy), delta)
        with self.assertRaises(ValueError):
            level_change(start, end, area_m2=M, specific_yield=0)

    def test_invalid_water_claims(self):
        for changes in [dict(baseflow_m3=1), dict(inflow_m3=-1), dict(crop_m3=90*M),
                        dict(verified_m3=1), dict(source_passed=1), dict(permit_m3=float('nan'))]:
            with self.assertRaises(ValueError):
                self.drip(**changes)
        for changes in [dict(efficiency=0), dict(efficiency=1.2), dict(head_m=0), dict(pump_kwh=-1)]:
            with self.assertRaises(ValueError):
                replace(self.well, **changes)
