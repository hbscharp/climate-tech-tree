import unittest

from generation import geothermal_blockers, hydro_hour, station_after
from pilot import missing, missing_by_scope
from validate import load, validate


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.edges = self.catalogue['relationships']

    def test_run_of_river_needs_no_reservoir_or_pumping(self):
        result = hydro_hour(inflow_m3=100, turbine_limit_m3=60, kwh_per_m3=0.2)
        self.assertEqual(result['generated_kwh'], 12)
        self.assertEqual(result['downstream_m3'], 100)
        self.assertEqual(result['bypass_m3'], 40)
        self.assertEqual(result['closing_m3'], 0)
        self.assertEqual(missing(self.catalogue, 'earth.inflow-generation', 'operate', [], 'site'), [])
        links = {(e['from'], e['type']) for e in self.edges if e.get('target') == 'earth.inflow-generation'}
        self.assertIn(('earth.reservoir-release', 'improves'), links)
        self.assertNotIn(('earth.pumped-dispatch', 'produces'), links)

    def test_downstream_minimum_and_generation_share_one_release(self):
        result = hydro_hour(opening_m3=80, capacity_m3=100, inflow_m3=20, requested_m3=30,
                            minimum_m3=40, turbine_limit_m3=35, kwh_per_m3=0.2)
        self.assertEqual(result['downstream_m3'], 40)
        self.assertEqual(result['closing_m3'], 60)
        self.assertEqual(result['generated_kwh'], 7)
        self.assertEqual(result['bypass_m3'], 5)
        links = {(e['from'], e['type']) for e in self.edges if e.get('target') == 'earth.reservoir-release'}
        self.assertIn(('earth.drought-rules', 'governs'), links)
        for key in ('water-storage', 'basin-account', 'flow-compliance'):
            self.assertIn(('earth.' + key, 'measures'), links)

    def test_overflow_and_drought_conserve_water_across_hours(self):
        limits = dict(capacity_m3=100, turbine_limit_m3=200, kwh_per_m3=0.2)
        wet = hydro_hour(**limits, opening_m3=90, inflow_m3=50, requested_m3=10)
        self.assertEqual((wet['closing_m3'], wet['spill_m3'], wet['generated_kwh']), (100, 30, 2))
        dry = hydro_hour(**limits, opening_m3=wet['closing_m3'], inflow_m3=0, minimum_m3=120)
        self.assertEqual((dry['closing_m3'], dry['shortfall_m3']), (0, 20))
        self.assertEqual(wet['downstream_m3'] + dry['downstream_m3'], 140)
        for hour in (wet, dry):
            self.assertEqual(hour['downstream_m3'], hour['turbine_m3'] + hour['bypass_m3'] + hour['spill_m3'])

    def test_invalid_water_inputs(self):
        for overrides in [{'opening_m3': 1}, {'minimum_m3': -1}, {'requested_m3': float('nan')}]:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                hydro_hour(inflow_m3=10, turbine_limit_m3=10, kwh_per_m3=0.2, **overrides)

    def test_exploration_and_demonstration_produce_evidence_not_plants(self):
        for project, result in [('geothermal-exploration', 'geothermal-site-evidence'),
                                ('geothermal-pilot', 'geothermal-evidence'), ('fusion-pilot', 'fusion-evidence')]:
            outputs = {e['target'] for e in self.edges if e['from'] == 'earth.' + project and e['type'] == 'produces'}
            self.assertEqual(outputs, {'earth.' + result})
        self.assertEqual(missing(self.catalogue, 'earth.geothermal-exploration', 'start', [], 'region'),
                         ['earth.geothermal-survey'])

    def test_negative_evidence_is_not_missing_or_a_permit(self):
        for project in ('earth.geothermal-field', 'earth.geothermal-pilot', 'earth.geothermal-replication'):
            self.assertIn('earth.geothermal-site-evidence', geothermal_blockers(self.catalogue, project))
            self.assertIn('site rejected', geothermal_blockers(self.catalogue, project, site_accepted=False))
        project = 'earth.geothermal-replication'
        self.assertEqual(geothermal_blockers(self.catalogue, project, site_accepted=True), ['earth.geothermal-evidence'])
        self.assertEqual(geothermal_blockers(self.catalogue, project, site_accepted=True, design_accepted=False),
                         ['design rejected'])
        self.assertFalse(geothermal_blockers(self.catalogue, project, site_accepted=True, design_accepted=True))
        self.assertFalse(geothermal_blockers(self.catalogue, 'earth.geothermal-field', site_accepted=True,
                                             design_accepted=False))
        self.assertFalse(geothermal_blockers(self.catalogue, 'earth.geothermal-pilot', site_accepted=True))

    def test_regional_evidence_cannot_replace_a_site_assessment(self):
        regional = {'earth.geothermal-evidence', 'earth.geothermal-site-evidence'}
        reasons = missing_by_scope(self.catalogue, 'earth.geothermal-replication', 'start',
                                   {'region': regional, 'site': set()})
        self.assertEqual(reasons, ['earth.geothermal-site-evidence'])

    def test_station_can_be_inherited_without_build_or_fusion(self):
        site = {'earth.nuclear-station', 'earth.nuclear-licence'}
        self.assertFalse(missing(self.catalogue, 'earth.nuclear-output', 'operate', site, 'site'))
        self.assertEqual(station_after(self.catalogue, 'earth.nuclear-renewal', site), site)
        with self.assertRaises(ValueError):
            station_after(self.catalogue, 'earth.nuclear-build', site)

    def test_construction_and_renewal_do_not_grant_permission(self):
        built = station_after(self.catalogue, 'earth.nuclear-build', set())
        self.assertEqual(built, {'earth.nuclear-station'})
        renewed = station_after(self.catalogue, 'earth.nuclear-renewal', built)
        self.assertEqual(missing(self.catalogue, 'earth.nuclear-output', 'operate', renewed, 'site'),
                         ['earth.nuclear-licence'])
        self.assertEqual(station_after(self.catalogue, 'earth.nuclear-retirement', renewed), set())

    def test_retirement_is_local_and_does_not_end_stewardship(self):
        original = {'earth.nuclear-station', 'earth.nuclear-licence', 'earth.stewardship-duty'}
        closed = station_after(self.catalogue, 'earth.nuclear-retirement', original)
        self.assertEqual(closed, {'earth.stewardship-duty'})
        self.assertIn('earth.nuclear-station', original)
        self.assertIn('earth.nuclear-station', missing(self.catalogue, 'earth.nuclear-output', 'operate', closed, 'site'))
        for project in ('earth.nuclear-renewal', 'earth.nuclear-retirement'):
            with self.assertRaises(ValueError):
                station_after(self.catalogue, project, closed)

    def test_retirement_requires_a_site_project_capability_and_effect(self):
        edge = next(e for e in self.edges if e['type'] == 'retires')
        for key, value in [('phase', 'start'), ('scope', 'region'), ('from', 'earth.nuclear-output'),
                           ('target', 'earth.nuclear-licence'), ('effect', '')]:
            with self.subTest(key=key):
                old = edge[key]
                edge[key] = value
                with self.assertRaises(ValueError):
                    validate(self.catalogue)
                edge[key] = old
