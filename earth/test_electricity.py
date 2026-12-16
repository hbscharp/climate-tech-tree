import unittest

from pilot import missing, starts, transfer_hour
from validate import load, validate, validate_school


class ElectricityTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.edges = self.catalogue['relationships']
        self.school = load('school.json')

    def request(self, site, project, **flags):
        return dict(self.school['requests'][0], site=site, project='earth.' + project, **flags)

    def test_roof_and_solar_farm_share_one_crew(self):
        farm = self.request('field', 'utility-pv')
        self.school['requests'].insert(0, farm)
        validate_school(self.school, validate(self.catalogue))
        result = starts(self.catalogue, self.school)
        self.assertEqual(result['field'], 'started')
        self.assertEqual(result['school'], 'waiting: earth.pv-crew')
        farm['suitable'] = False
        self.assertEqual(starts(self.catalogue, self.school)['school'], 'started')

    def test_solar_supply_routes_must_be_complete(self):
        for project in ('earth.install-pv', 'earth.utility-pv'):
            for supply, blocked in [(('module-supplier', 'module-delivery'), False),
                                    (('module-factory', 'module-inputs'), False),
                                    (('module-supplier', 'module-inputs'), True),
                                    (('module-factory', 'module-delivery'), True)]:
                with self.subTest(project=project, supply=supply):
                    available = ['earth.' + key for key in supply]
                    self.assertIn('earth.solar-pv', missing(self.catalogue, project, 'start', available, 'region'))
                    available.append('earth.solar-pv')
                    self.assertEqual(bool(missing(self.catalogue, project, 'start', available, 'region')), blocked)

    def test_only_offshore_work_uses_the_port(self):
        self.school['requests'].extend([self.request('bay', 'offshore-wind', permitted=False),
                                        self.request('north', 'offshore-wind'),
                                        self.request('south', 'offshore-wind'),
                                        self.request('ridge', 'onshore-wind')])
        self.school['region']['capacity']['earth.wind-port'] = 1
        validate_school(self.school, validate(self.catalogue))
        result = starts(self.catalogue, self.school)
        self.assertEqual(result['bay'], 'blocked: permitted')
        self.assertEqual(result['north'], 'started')
        self.assertEqual(result['south'], 'waiting: earth.wind-port')
        self.assertEqual(result['ridge'], 'started')

    def test_wind_request_cannot_be_dispatched_as_a_school_roof(self):
        self.school['requests'][0]['project'] = 'earth.onshore-wind'
        with self.assertRaisesRegex(ValueError, 'rooftop PV'):
            validate_school(self.school, validate(self.catalogue))

    def test_unsupported_reservation_scope_is_not_silently_pooled(self):
        edge = next(e for e in self.edges if e['from'] == 'earth.install-pv' and e['type'] == 'reserves')
        edge['scope'] = 'site'
        with self.assertRaisesRegex(ValueError, 'reserves at site'):
            starts(self.catalogue, self.school)

    def test_commissioning_is_not_metering_or_queue_priority(self):
        for project, output in [('utility-pv', 'grid-solar'), ('onshore-wind', 'wind-output'),
                                ('offshore-wind', 'wind-output')]:
            with self.subTest(project=project):
                self.assertTrue(any(e['from'] == 'earth.' + project and e['type'] == 'produces'
                                    and e['target'] == 'earth.' + output and e['phase'] == 'commission'
                                    for e in self.edges))
                self.assertTrue(any(e['from'] == 'earth.connection-queue' and e['type'] == 'governs'
                                    and e['target'] == 'earth.' + project and e['phase'] == 'commission'
                                    for e in self.edges))
        solar = {(e['from'], e['type']) for e in self.edges if e.get('target') == 'earth.grid-solar'}
        self.assertIn(('earth.meter', 'measures'), solar)
        self.assertNotIn(('earth.meter', 'produces'), solar)

    def test_construction_start_cannot_supply_capacity(self):
        edge = next(e for e in self.edges if e['from'] == 'earth.interconnector' and e['type'] == 'produces')
        self.assertEqual((edge['type'], edge['target']), ('produces', 'earth.transfer-capacity'))
        edge['phase'] = 'start'
        with self.assertRaisesRegex(ValueError, 'require commissioning'):
            validate(self.catalogue)

    def test_local_reinforcement_does_not_change_the_corridor_or_contract(self):
        outputs = {e['target'] for e in self.edges
                   if e['from'] == 'earth.feeder-upgrade' and e['type'] == 'produces'}
        self.assertEqual(outputs, {'earth.feeder', 'earth.feeder-import'})

    def test_existing_corridor_needs_no_new_build_but_permission_is_not_capacity(self):
        limits = dict(surplus_kw=100, corridor_kw=60, demand_kw=80, loss_fraction=0.1)
        for available in ([], ['earth.connection-queue', 'earth.feeder-import']):
            result = transfer_hour(self.catalogue, available, **limits)
            self.assertEqual(result['blocked'], ['earth.transfer-capacity'])
            self.assertEqual(result['sent_kwh'], 0)
        result = transfer_hour(self.catalogue, ['earth.transfer-capacity'], **limits)
        self.assertEqual(result, {'blocked': [], 'sent_kwh': 60, 'received_kwh': 54,
                                  'lost_kwh': 6, 'unserved_kwh': 26})

    def test_transfer_balances_supply_capacity_demand_and_losses(self):
        for surplus, corridor, demand, received in [(0, 60, 80, 0), (100, 0, 80, 0),
                                                    (40, 60, 80, 36), (100, 90, 45, 45)]:
            with self.subTest(surplus=surplus, corridor=corridor, demand=demand):
                result = transfer_hour(self.catalogue, ['earth.transfer-capacity'], surplus_kw=surplus,
                                       corridor_kw=corridor, demand_kw=demand, loss_fraction=0.1)
                self.assertFalse(result['blocked'])
                self.assertAlmostEqual(result['received_kwh'], received)
                self.assertAlmostEqual(result['sent_kwh'], received + result['lost_kwh'])
                self.assertAlmostEqual(demand, received + result['unserved_kwh'])

    def test_invalid_transfer_limits(self):
        limits = dict(surplus_kw=100, corridor_kw=60, demand_kw=80, loss_fraction=0.1)
        for key in limits:
            for value in (-1, float('nan'), float('inf')):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    transfer_hour(self.catalogue, [], **(limits | {key: value}))
        with self.assertRaises(ValueError):
            transfer_hour(self.catalogue, [], **(limits | {'loss_fraction': 1}))
