import unittest
from dataclasses import replace

from coast import Barrier, Tide, relative_level
from fisheries import closure
from shoreline import Check, Habitat, Portfolio, Survey, compare
from validate import load


class ShorelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.available = dict(site={'earth.land-reservation'},
                              region={'earth.relative-sea-level', 'earth.shore-crew'})
        self.checks = (Check(2030, 4, 15, 10), Check(2035, relative_level(sea_cm=8, land_cm=-2), 15, 10))
        self.bare = Portfolio((Survey(2, 1, 0, 0),) * 2, 0, 100)
        self.hybrid = Portfolio((Survey(2, 1, 0, 12), Survey(2, 1, 0, 16)), 8, 85, 6, True,
                                Barrier(100, 115, 0, 0, 0))

    def run_event(self, **changes):
        args = dict(available=self.available, habitat=Habitat(5, 25, 20, 20, 1), slope_cm_per_m=1,
                    checks=self.checks, tide=Tide(100, 20), ground_cm=100, neighbour_ground_cm=120,
                    baseline=self.bare, proposed=self.hybrid)
        return compare(self.catalogue, **(args | changes))

    def rows(self, **changes):
        return self.run_event(proposed=replace(self.hybrid, **changes))['proposed']['rows']

    def test_matched_hybrid_and_displaced_risk(self):
        result = self.run_event()
        self.assertEqual(result['baseline']['depth_cm'], 30)
        self.assertEqual(result['proposed']['depth_cm'], 3)
        self.assertEqual(result['avoided_cm'], 27)
        self.assertEqual(result['proposed']['neighbour_depth_cm'], 16)
        self.assertEqual(result['neighbour_change_cm'], 6)
        self.assertEqual(result['fishing_change_days'], -15)

    def test_same_landing_limits_both_fishing_grounds(self):
        event = self.run_event()
        region = {'earth.fishery-council', 'earth.stock-assessment', 'earth.fishery-patrol'}

        def plan(days, jobs):
            return closure(self.catalogue, {'region': region}, agreed=True, nursery_days=10,
                           outside_days=80, patrol_days=10, work_days=jobs, wage=3, funds=15,
                           access_days=days)

        self.assertEqual(plan(event['baseline']['fishing_days'], 0)['outside_days'], 90)
        limited = event['proposed']['fishing_days']
        with self.assertRaisesRegex(ValueError, 'seasonal landing access'):
            plan(limited, 0)
        linked = plan(limited, 5)
        self.assertEqual(linked, plan(85, 5))
        self.assertEqual((linked['outside_days'], linked['retired_days']), (85, 5))

    def test_no_instant_credit_or_credit_for_unconfirmed_growth(self):
        self.assertEqual([r['established_m'] for r in self.rows()], [0, 12])
        self.assertEqual(self.rows(surveys=(Survey(2, 1, 0, 0), self.hybrid.surveys[1]))[-1]['cover_m'], 0)

    def test_preserved_cover_needs_no_new_project(self):
        preserve = replace(self.bare, surveys=(Survey(2, 1, 10, 0),) * 2)
        result = self.run_event(available={}, proposed=preserve)
        self.assertEqual(result['proposed']['rows'][0]['cover_m'], 10)
        self.assertEqual(result['avoided_cm'], 10)

    def test_relative_budget_and_coastal_squeeze(self):
        row = self.rows()[-1]
        self.assertEqual((row['elevation_cm'], row['shift_m'], row['viable_m']), (-8, 8, 20))
        self.assertEqual(self.rows(migration_m=3)[-1]['viable_m'], 15)
        self.assertEqual(self.rows(migration_m=0)[-1]['viable_m'], 12)

    def test_starvation_and_storm_erosion_remove_cover(self):
        rows = self.rows(surveys=(Survey(0, 0, 0, 12), Survey(0, 18, 0, 16)))
        self.assertFalse(rows[-1]['suitable'])
        self.assertEqual(rows[-1]['cover_m'], 0)

    def test_salinity_or_wave_stress_breaks_confirmation(self):
        for stress in [dict(salinity=4), dict(salinity=26), dict(exposure_cm=21)]:
            checks = (replace(self.checks[0], **stress), self.checks[1])
            rows = self.run_event(checks=checks)['proposed']['rows']
            self.assertFalse(rows[0]['suitable'])
            self.assertEqual(rows[1]['established_m'], 0)

    def test_wave_loss_cannot_remove_surge_or_stack_avoided_depths(self):
        event = dict(tide=Tide(100, 5))
        wetland = replace(self.hybrid, works=None)
        self.assertEqual(self.run_event(proposed=wetland, **event)['proposed']['depth_cm'], 10)
        self.assertEqual(self.run_event(**event)['avoided_cm'], 15)
        self.assertEqual(self.run_event(tide=Tide(100, 20, False))['proposed']['depth_cm'], 18)

    def test_start_constraints_are_scoped(self):
        for scope, ids in self.available.items():
            for key in ids:
                wrong = {s: values - {key} if s == scope else values | {key}
                         for s, values in self.available.items()}
                with self.assertRaises(ValueError):
                    self.run_event(available=wrong)

    def test_require_aligned_ordered_surveys(self):
        for checks in [(), self.checks[:1], self.checks[::-1], (self.checks[0],) * 2]:
            with self.assertRaises(ValueError):
                self.run_event(checks=checks)

    def test_invalid_inputs(self):
        for changes in [dict(migration_m=-1), dict(fishing_days=367), dict(restore=False),
                        dict(neighbour_setup_cm=float('nan'))]:
            with self.assertRaises(ValueError):
                self.rows(**changes)
        with self.assertRaises(ValueError):
            self.run_event(slope_cm_per_m=0)
        with self.assertRaises(ValueError):
            Survey(0, -1, 0, 0)


if __name__ == '__main__':
    unittest.main()
