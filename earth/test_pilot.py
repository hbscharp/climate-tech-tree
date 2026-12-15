import unittest

from pilot import dispatch, starts
from validate import load, validate, validate_school


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.data = load('catalogue.json')

    def test_catalogue(self):
        self.assertEqual(set(validate(self.data).values()),
                         {'knowledge', 'capability', 'institution', 'operation', 'project'})

    def test_duplicate_id(self):
        self.data['definitions'].append(self.data['definitions'][0])
        with self.assertRaisesRegex(ValueError, 'Duplicate definition'):
            validate(self.data)

    def test_unknown_sources(self):
        self.data['definitions'][0]['sources'] = ['candidate:G999', 'smac:Unknown']
        with self.assertRaisesRegex(ValueError, 'unknown sources'):
            validate(self.data)

    def test_unknown_route_member(self):
        edge = next(e for e in self.data['relationships'] if e['type'] == 'alternative')
        edge['routes'][1].append('earth.unlisted')
        with self.assertRaisesRegex(ValueError, 'unknown target'):
            validate(self.data)

    def test_invalid_origin_kind(self):
        edge = next(e for e in self.data['relationships'] if e['type'] == 'governs')
        edge['from'] = 'earth.pv-crew'
        with self.assertRaisesRegex(ValueError, 'invalid origin kind'):
            validate(self.data)

    def test_wrong_phase(self):
        self.data['relationships'][0]['phase'] = 'operate'
        with self.assertRaisesRegex(ValueError, 'wrong phase'):
            validate(self.data)

    def test_schema_rejects_unexpected_state(self):
        self.data['definitions'][0]['load_kw'] = 30
        with self.assertRaisesRegex(ValueError, 'load_kw'):
            validate(self.data)


class SchoolTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.school = load('school.json')

    def run_hour(self, name, **overrides):
        state = self.school['commissioned'] | self.school['intervals'][name] | overrides
        return dispatch(self.catalogue, state)

    def test_fixture(self):
        validate_school(self.school, validate(self.catalogue))

    def test_bad_fixture_values(self):
        kinds = validate(self.catalogue)
        for changes, reason in [({'load_kw': -1}, 'load_kw'),
                                ({'qualified': ['earth.typo']}, 'earth.typo'),
                                ({'aggregate': ['missing-pack']}, 'Unknown battery')]:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, reason):
                self.school['intervals']['daylight'] = changes
                validate_school(self.school, kinds)

    def test_imports_without_factory_or_tandem_research(self):
        self.assertEqual(starts(self.catalogue, self.school)['school'], 'started')

    def test_local_route_must_be_complete(self):
        available = self.school['region']['available']
        available.remove('earth.module-delivery')
        available.append('earth.module-factory')
        self.assertIn('earth.module-inputs', starts(self.catalogue, self.school)['school'])
        available.append('earth.module-inputs')
        self.assertEqual(starts(self.catalogue, self.school)['school'], 'started')

    def test_one_crew_cannot_start_both(self):
        self.assertEqual(starts(self.catalogue, self.school),
                         {'school': 'started', 'library': 'waiting: earth.pv-crew'})

    def test_blocked_request_does_not_take_crew(self):
        self.school['requests'][0]['permitted'] = False
        self.assertEqual(starts(self.catalogue, self.school),
                         {'school': 'blocked: permitted', 'library': 'started'})

    def test_daylight(self):
        for name, expected in [('daylight', (30, 20, 30)), ('efficient', (30, 20, 50)),
                               ('reinforced', (30, 50, 0)), ('outage', (0, 0, 80))]:
            with self.subTest(interval=name):
                result = self.run_hour(name)
                self.assertEqual((result['local_kwh'], result['export_kwh'],
                                  result['unused_pv_kwh']), expected)

    def test_physical_and_contract_limits_are_independent(self):
        self.assertEqual(self.run_hour('daylight', contract_kw=50)['export_kwh'], 20)
        self.assertEqual(self.run_hour('daylight', feeder_kw=50)['export_kwh'], 20)

    def test_backup_requires_island_qualification(self):
        self.assertEqual(self.run_hour('night', qualified=[])['local_kwh'], 0)
        self.assertEqual(self.run_hour('outage', qualified=['earth.islanding'])['local_kwh'], 30)

    def test_night_discharge(self):
        result = self.run_hour('night')
        self.assertEqual(result['local_kwh'], 10)
        self.assertEqual(result['unserved_by_site_kwh'], 5)
        self.assertEqual(result['stored_kwh'], {'school-pack': 10})

    def test_aggregation_does_not_duplicate_storage(self):
        enrolled = ['school-pack']
        self.assertEqual(self.run_hour('night', aggregate=enrolled), self.run_hour('night'))
        online = self.run_hour('night', grid_online=True, aggregate=enrolled)
        self.assertEqual(online['installed_discharge_kw'], 10)
        self.assertEqual(online['aggregate_spare_kw'], 10)
        self.assertEqual(online['stored_kwh'], {'school-pack': 20})


if __name__ == '__main__':
    unittest.main()
