import unittest
from dataclasses import replace

from coast import Barrier, Tide, estuary, pathway, relative_level
from flood import Hydrograph, RiverState, river
from validate import load


class EstuaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.site = {'earth.coastal-barrier'}
        cls.existing = Barrier(180, 220, 120, 30, 100)
        cls.upgrade = replace(cls.existing, closed_cm=280)
        cls.flow = Hydrograph('mouth', 'basin', 10, (100, 60, 0))
        cls.event = dict(river=cls.flow, gauge='mouth', start=10,
                         tides=(Tide(180, 10), Tide(130), Tide(90)))

    def replay(self, **changes):
        args = self.event | dict(works=self.existing, relative_cm=30, site=self.site, opening_m3=0)
        args.update(changes)
        result = estuary(self.catalogue, **args)
        opening = args['opening_m3']
        for inflow, row in zip(args['river'].hourly_m3, result['rows']):
            self.assertAlmostEqual(opening + inflow, row['stored_m3'] + row['gravity_m3'] + row['pumped_m3'])
            opening = row['stored_m3']
        return result

    def plan(self, first=2060, **changes):
        # Invented straight lines crossing the old crest halfway between two annual checks.
        levels = {y: 30 * (y - 2030) / (first - 2030 - .5) for y in range(2030, 2101)}
        args = self.event | dict(existing=self.existing, proposed=self.upgrade, levels_cm=levels,
                                 reviews=range(2030, 2101, 5), survey_years=5, build_years=20)
        return pathway(self.catalogue, self.site, **(args | changes))

    def test_local_gauge_or_paired_benchmarks(self):
        self.assertEqual(relative_level(sea_cm=4, land_cm=-6), relative_level(gauge_cm=10))
        self.assertEqual(relative_level(sea_cm=4, land_cm=6), -2)
        for change in [dict(gauge_cm=10, land_cm=-6), dict(sea_cm=4), dict(gauge_cm=float('nan'))]:
            with self.assertRaises(ValueError):
                relative_level(**change)

    def test_crest_boundary_and_maintenance(self):
        result = self.replay()
        self.assertEqual((result['closure_hours'], result['failed_hours']), (1, 0))
        self.assertEqual(result['rows'][0]['margin_cm'], 0)
        self.assertEqual(self.replay(relative_cm=31)['failed_hours'], 1)
        downtime = self.replay(tides=(Tide(180, 10, False), Tide(130), Tide(90)))
        self.assertEqual((downtime['closure_hours'], downtime['failed_hours']), (0, 1))
        self.assertEqual(downtime['rows'][0]['margin_cm'], -40)
        self.assertEqual(downtime['rows'][0]['gravity_m3'], 0)

    def test_closed_barrier_can_trap_river_water(self):
        tides = (Tide(180), Tide(180), Tide(90))
        works = replace(self.upgrade, pump_m3_h=0)
        result = self.replay(works=works, tides=tides)
        self.assertEqual([r['stored_m3'] for r in result['rows']], [100, 160, 40])
        self.assertEqual(result['rows'][1]['inland_excess_m3'], 60)
        self.assertGreater(result['rows'][1]['margin_cm'], 0)
        self.assertEqual(result['failed_hours'], 1)
        self.assertEqual(self.replay(works=self.upgrade, tides=tides)['failed_hours'], 0)
        later = self.replay(works=works, tides=tides, opening_m3=result['closing_m3'])
        self.assertEqual(later['rows'][0]['inland_excess_m3'], 40)

    def test_coincident_peaks_not_just_totals(self):
        works = replace(self.existing, pump_m3_h=0, buffer_m3=80)
        self.assertEqual(self.replay(works=works)['failed_hours'], 1)
        late = replace(self.flow, hourly_m3=(60, 100, 0))
        self.assertEqual(self.replay(works=works, river=late)['failed_hours'], 0)

    def test_two_towns_or_fixed_inlet(self):
        reach = river(self.catalogue, set(), upstream=Hydrograph('bridge', 'upper', 10, (120, 0, 0)),
                      local=Hydrograph('bridge', 'tributary', 10, (40, 0, 0)), opening=RiverState(),
                      channel_m3_h=100)
        linked = Hydrograph('mouth', 'basin', 10, tuple(r['outflow_m3'] for r in reach['rows']))
        self.assertEqual(self.replay(river=linked), self.replay())
        for wrong in [replace(linked, start=9), replace(linked, gauge='bridge'),
                      replace(linked, hourly_m3=(160,)), (linked, self.flow)]:
            with self.assertRaises(ValueError):
                self.replay(river=wrong)

    def test_three_conditional_decision_windows(self):
        for first, latest in [(2095, 2070), (2075, 2050), (2060, 2035)]:
            with self.subTest(first=first):
                result = self.plan(first, decision=latest)
                self.assertEqual(result['first_shortfall'], first)
                self.assertEqual(result['lead_deadline'], latest)
                self.assertEqual(result['last_timely_review'], latest)
                self.assertEqual(result['commissioning'], first)
                self.assertFalse(result['years'][first - 1]['upgraded'])
                self.assertEqual(result['failed_years'], [])

    def test_review_cycle_and_delayed_decision(self):
        result = self.plan(reviews=(2030, 2040, 2050), decision=2040)
        self.assertEqual((result['lead_deadline'], result['last_timely_review']), (2035, 2030))
        self.assertEqual(result['failed_years'], list(range(2060, 2065)))
        self.assertIsNone(self.plan(reviews=(2040, 2050))['last_timely_review'])

    def test_land_reservation_is_not_construction(self):
        blocked = self.plan(first=2075, development=2040, decision=2050)
        self.assertTrue(blocked['blocked'])
        self.assertIsNone(blocked['commissioning'])
        self.assertEqual(blocked['last_timely_review'], 2035)
        held = self.plan(first=2075, development=2040, reserved=2035)
        self.assertEqual(held['failed_years'], blocked['failed_years'])
        self.assertEqual(held['last_timely_review'], 2050)
        built = self.plan(first=2075, development=2040, reserved=2035, decision=2050)
        self.assertEqual(built['failed_years'], [])

    def test_survey_saves_time_but_not_land(self):
        ready = self.plan(surveyed=2035, decision=2040)
        self.assertEqual((ready['last_timely_review'], ready['commissioning']), (2040, 2060))
        self.assertTrue(self.plan(surveyed=2035, decision=2040, development=2040)['blocked'])

    def test_new_works_can_also_fail(self):
        result = self.plan(proposed=replace(self.upgrade, closed_cm=230), decision=2035)
        self.assertGreater(result['failed_years'][0], 2060)
        self.assertIn(2100, result['failed_years'])

    def test_no_shortfall_in_supplied_horizon(self):
        result = self.plan(levels_cm={2030: 0, 2050: 10})
        self.assertIsNone(result['first_shortfall'])
        self.assertIsNone(result['lead_deadline'])
        self.assertIsNone(result['last_timely_review'])

    def test_invalid_dates_and_equipment(self):
        for change in [dict(reserved=2040, development=2040), dict(surveyed=2040, decision=2035),
                       dict(decision=2031), dict(reviews=(2040, 2030)), dict(build_years=0)]:
            with self.assertRaises(ValueError):
                self.plan(**change)
        with self.assertRaises(ValueError):
            self.replay(site={'earth.land-reservation'})
        with self.assertRaises(ValueError):
            replace(self.existing, closed_cm=120)
        with self.assertRaises(ValueError):
            self.replay(opening_m3=-1)
