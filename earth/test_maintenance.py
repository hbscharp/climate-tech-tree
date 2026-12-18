import unittest
from dataclasses import replace

from maintenance import Policy, Pump, replay, service
from recovery import Crew
from validate import load
from water_services import potable


class MaintenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.asset-register', 'earth.asset-diagnostics', 'earth.restoration-crew'}
        self.pumps = {'A': Pump('seal'), 'B': Pump('seal', 0, 1), 'C': Pump('seal', 3, 8)}
        self.districts = {key: (n, ((key,),), 4) for key, n in zip(self.pumps, (10, 100, 40))}
        self.reactive = Policy('reactive', {})
        self.scheduled = Policy('scheduled', {'B': 0, 'C': 2})
        self.condition = Policy('condition', {'A': None, 'B': 0, 'C': 4}, 10)
        self.predictive = Policy('predictive', {'A': 0, 'B': 0, 'C': 4}, 20)
        self.stock = {'seal': 2}

    def run_plan(self, policy, **changes):
        args = dict(crew=Crew('pump', 0), spares=self.stock, horizon_h=12, visit_h=2,
                    repair_h=4, hourly_cost=5, part_cost=15)
        row = replay(self.catalogue, self.region, self.pumps, policy, **(args | changes))
        for first, second in zip(row['jobs'], row['jobs'][1:]):
            self.assertLessEqual(first['finish_h'], second['start_h'])
        return row

    def test_common_history_four_alternatives(self):
        for policy, losses, cost, crew, emergencies in [(self.reactive, 560, 70, 8, 2),
                                                       (self.scheduled, 440, 70, 8, 1),
                                                       (self.condition, 280, 60, 4, 0),
                                                       (self.predictive, 600, 90, 8, 1)]:
            with self.subTest(policy=policy.mode):
                plan = self.run_plan(policy)
                self.assertEqual(service(plan['profiles'], self.districts)['household_hours'], losses)
                self.assertEqual((plan['cost'], plan['crew_h'], len(plan['repairs'])), (cost, crew, emergencies))
                self.assertEqual(plan['spares']['seal'], 0)
        self.assertEqual(self.stock, {'seal': 2})

    def test_false_callout_blocks_true_alarm_not_a_missed_detection(self):
        plan = self.run_plan(self.predictive)
        self.assertFalse(plan['missed'])
        self.assertEqual(plan['false_callouts'], 1)
        self.assertEqual(plan['jobs'][1], dict(asset='B', kind='repair', start_h=2, finish_h=6, wait_h=1))
        self.assertEqual(plan['jobs'][2]['wait_h'], 2)
        b = service(plan['profiles'], self.districts)['districts']['B']
        self.assertEqual((b['longest_h'], b['breached']), (5, True))

    def test_priority_changes_without_changing_diagnostic_inputs(self):
        self.pumps = {k: self.pumps[k] for k in ('B', 'A', 'C')}
        plan = self.run_plan(self.predictive)
        self.assertEqual(plan['prevented'], {'B', 'C'})
        self.assertEqual(service(plan['profiles'], self.districts)['household_hours'], 300)
        self.assertEqual(plan['false_callouts'], 1)

    def test_calendar_visit_too_early_does_not_see_future_fault(self):
        plan = self.run_plan(self.scheduled)
        self.assertEqual(plan['jobs'][1]['kind'], 'clear inspection')
        self.assertEqual(plan['false_callouts'], 0)
        self.assertEqual(plan['failures'], {'C': 8})
        self.assertFalse(plan['unresolved'])

    def test_breakdown_takes_precedence_over_due_visit(self):
        plan = self.run_plan(Policy('scheduled', {'A': 1, 'B': 1}))
        self.assertEqual([j['asset'] for j in plan['jobs']], ['B', 'A', 'C'])
        self.assertEqual(plan['jobs'][0]['kind'], 'repair')

    def test_spare_is_consumed_only_by_work_on_a_confirmed_fault(self):
        plan = self.run_plan(self.predictive, spares={'seal': 1})
        self.assertEqual(plan['jobs'][2]['kind'], 'no spare')
        self.assertEqual(plan['unresolved'], {'C'})
        self.assertEqual(plan['profiles']['C'][8:], (False,) * 4)
        self.assertFalse(plan['missed'])

    def test_incompatible_spare_does_not_hold_crew(self):
        self.pumps['B'] = replace(self.pumps['B'], part='bearing')
        plan = self.run_plan(self.reactive)
        self.assertEqual(plan['unresolved'], {'B'})
        self.assertEqual(plan['repairs'], {'C': 12})
        self.assertEqual(plan['spares'], {'seal': 1})

    def test_no_sensor_is_not_a_quiet_sensor(self):
        plan = self.run_plan(Policy('condition', {'A': None, 'B': None}))
        self.assertEqual(plan['unmonitored'], {'C'})
        self.assertEqual(plan['missed'], {'B', 'C'})
        self.assertIsNone(self.run_plan(self.reactive)['missed'])

    def test_unavailable_or_unqualified_crew_cannot_restore_service(self):
        for crew in (Crew('pump', None), Crew('grid', 0), Crew('pump', 0, True)):
            plan = self.run_plan(self.condition, crew=crew)
            self.assertEqual(plan['unresolved'], {'B', 'C'})
            self.assertEqual(plan['spares'], self.stock)
        self.region.remove('earth.restoration-crew')
        self.assertEqual(self.run_plan(self.condition)['jobs'], [])

    def test_repair_crossing_horizon_is_not_complete(self):
        plan = self.run_plan(self.reactive, crew=Crew('pump', 3), horizon_h=5)
        self.assertEqual(plan['repairs']['B'], 7)
        self.assertEqual(plan['unresolved'], {'B'})
        self.assertEqual((plan['crew_h'], plan['cost']), (2, 25))
        self.assertEqual(plan['profiles']['B'], (True, False, False, False, False))

    def test_backup_and_shared_components_use_a10_routes(self):
        profiles = self.run_plan(self.condition)['profiles']
        routes = {'town': (100, (('B', 'grid'), ('A', 'grid')), 0)}
        linked = service(profiles | {'grid': (True,) * 12}, routes)
        self.assertEqual(linked['household_hours'], 0)
        outage = service(profiles | {'grid': (False,) + (True,) * 11}, routes)
        self.assertEqual(outage['household_hours'], 100)
        self.assertTrue(outage['districts']['town']['breached'])

    def test_pressure_profile_replaces_supplied_water_service_record(self):
        def unmet(profile):
            return sum(potable(self.catalogue, {'earth.distribution-mains'}, source_m3=10,
                               treatment_m3=10, demand_m3=10, leakage=0, pressure_ok=up,
                               quality_passed=True)['unmet_m3'] for up in profile)

        linked = self.run_plan(self.predictive)['profiles']['B']
        self.assertEqual(unmet(linked), unmet([True] + [False]*5 + [True]*6))
        self.assertEqual(unmet(linked), 50)

    def test_manual_routes_do_not_require_diagnostics(self):
        self.region.remove('earth.asset-diagnostics')
        with self.assertRaisesRegex(ValueError, 'asset-diagnostics'):
            self.run_plan(self.predictive)
        self.assertEqual(self.run_plan(self.scheduled)['prevented'], {'B'})
        self.region.remove('earth.asset-register')
        with self.assertRaisesRegex(ValueError, 'asset-register'):
            self.run_plan(self.scheduled)
        self.assertEqual(self.run_plan(self.reactive)['repairs']['B'], 5)

    def test_invalid_inputs(self):
        for fault, failure in ((3, 2), (None, 2), (1, None), (-1, 1)):
            with self.assertRaises(ValueError):
                Pump('seal', fault, failure)
        for changes in (dict(visit_h=0), dict(horizon_h=3.5), dict(spares={'seal': -1}),
                        dict(hourly_cost=float('nan'))):
            with self.assertRaises(ValueError):
                self.run_plan(self.condition, **changes)
        with self.assertRaises(ValueError):
            self.run_plan(Policy('scheduled', {'unknown': 2}))
        with self.assertRaises(ValueError):
            Policy('reactive', {'A': 1})
