import unittest
from dataclasses import replace

from envelope import Envelope, design_load
from pilot import missing
from validate import load


class EnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.original = Envelope(200, 40, 20)
        self.renovated = Envelope(160, 20, 7.5)

    def load_at(self, building, **changes):
        args = dict(site=set(), indoor_c=20, outdoor_c=0, fresh_l_s=30, required_l_s=30)
        return design_load(building, **(args | changes))

    def test_air_sealing_needs_a_plan_not_a_particular_machine(self):
        conditions = {'earth.envelope-survey', 'earth.ventilation-plan'}
        for site in (conditions, {'earth.envelope-survey'}, {'earth.ventilation-plan'}):
            blockers = missing(self.catalogue, 'earth.air-seal', 'start', site, 'site')
            self.assertEqual(set(blockers), conditions - site)
        self.assertFalse(missing(self.catalogue, 'earth.ventilate', 'operate', set(), 'site'))

    def test_prefabrication_is_a_delivery_route(self):
        survey = {'earth.envelope-survey'}
        self.assertFalse(missing(self.catalogue, 'earth.insulate', 'start', survey, 'site'))
        self.assertEqual(missing(self.catalogue, 'earth.prefab-renovation', 'start', survey, 'site'),
                         ['earth.resident-agreement'])
        edges = {(e['from'], e['type'], e.get('target')) for e in self.catalogue['relationships']}
        self.assertIn(('earth.prefab-renovation', 'reserves', 'earth.retrofit-factory'), edges)
        self.assertNotIn(('earth.prefab-renovation', 'improves', 'earth.condition-space'), edges)
        self.assertIn(('earth.heat-recovery-ventilation', 'produces', 'earth.ventilation-recovery'), edges)
        self.assertIn(('earth.commission-building', 'measures', 'earth.ventilate'), edges)

    def test_stage_three_hundred_home_heat_requirements(self):
        for building, first, peak, daily in ((self.original, 300, 600, 8400),
                                             (self.renovated, 225, 450, 6300)):
            loads = [100 * self.load_at(building, outdoor_c=t)['heating_kw_th'] for t in (10, 0)]
            self.assertEqual(loads, [first, peak])
            self.assertEqual(20 * loads[0] + 4 * loads[1], daily)

    def test_remaining_thermal_bridges(self):
        partial = replace(self.renovated, bridges_w_k=40)
        self.assertAlmostEqual(self.load_at(partial)['heating_kw_th'], 4.9)

    def test_recovery_applies_only_to_delivered_ventilation(self):
        with self.assertRaises(ValueError):
            self.load_at(self.renovated, recovery=.75)
        site = {'earth.ventilation-recovery'}
        row = self.load_at(self.renovated, site=site, recovery=.75, fan_kw=.05)
        self.assertEqual(row['loss_w_k'], 198)
        self.assertAlmostEqual(row['heating_kw_th'], 3.96)
        self.assertEqual(row['fan_kw_e'], .05)
        self.assertEqual(row['fresh_air_gap_l_s'], 0)
        self.assertEqual(self.load_at(self.renovated, site=site)['loss_w_k'], 225)

    def test_leakage_does_not_qualify_as_verified_airflow(self):
        row = self.load_at(self.original, fresh_l_s=10)
        self.assertEqual(row['fresh_air_gap_l_s'], 20)
        self.assertLess(row['heating_kw_th'], 6)

    def test_shading_reverses_seasonal_tradeoff(self):
        for indoor, outdoor, service, expected in ((25, 35, 'cooling_kw_th', (5.25, 2.85)),
                                                   (20, 0, 'heating_kw_th', (1.5, 3.9))):
            for shade, load in zip((0, .8), expected):
                row = self.load_at(self.renovated, indoor_c=indoor, outdoor_c=outdoor,
                                   solar_kw=3, shade_fraction=shade)
                self.assertAlmostEqual(row[service], load)
                self.assertEqual(row['heating_kw_th'] * row['cooling_kw_th'], 0)

    def test_cool_outdoors_and_internal_gains(self):
        # Reduced heat loss can increase the cooling needed at the same setpoint.
        for building, cooling in ((self.original, 0), (self.renovated, .75)):
            row = self.load_at(building, outdoor_c=10, internal_kw=3)
            self.assertEqual(row['cooling_kw_th'], cooling)
            self.assertEqual(row['heating_kw_th'], 0)

    def test_invalid_design_points(self):
        with self.assertRaises(ValueError):
            Envelope(100, -5, 0)
        for changes in (dict(indoor_c=float('nan')), dict(outdoor_c=float('inf')),
                        dict(fresh_l_s=-1), dict(required_l_s=-1), dict(shade_fraction=1.1),
                        dict(solar_kw=-1), dict(recovery=-.1), dict(fan_kw=-1)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.load_at(self.original, **changes)
