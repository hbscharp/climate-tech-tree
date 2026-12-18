import unittest
from dataclasses import replace

from alerts import Group
from computing import Measurement, Upgrade, forecasts, meter, rebound
from forecasting import Case, Run, trial
from validate import load


class ComputingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.workload-spec', 'earth.hardware-supply', 'earth.compute-evidence'}
        self.site = {'earth.compute-capacity'}
        self.old = Measurement(6, 1, 2, .02, 50, .9)
        self.new = Measurement(3, 1, 1, .01, 30, .9)
        self.accelerator = Measurement(1, 4, 1, .01, 20, .9)
        self.purchase = Upgrade(60, 10, 190, 10)

    def plan(self, job=None, count=100, **changes):
        job = self.new if job is None else job
        args = dict(jobs=dict.fromkeys(range(count), job), fleet='efficient', idle_kwh=count,
                    min_quality=.9, deadline_min=50, electricity_kwh=1200, water_m3=2,
                    kg_co2e_kwh=.4, price_kwh=.2, upgrade=self.purchase)
        return meter(self.catalogue, self.region, self.site, **(args | changes))

    def retained(self, **changes):
        return self.plan(self.old, fleet='retained', upgrade=None, **changes)

    def test_expansion_exceeds_all_fixed_workload_savings(self):
        old, fixed, expanded = self.retained(), self.plan(), self.plan(count=180)
        self.assertEqual([p['kwh'] for p in (old, fixed, expanded)], [1000, 600, 1080])
        self.assertEqual([p['kwh_per_accepted'] for p in (old, fixed, expanded)], [10, 6, 6])
        self.assertEqual(rebound(old, fixed, expanded),
                         dict(fixed_saving_kwh=400, extra_kwh=480, net_saving_kwh=-80, fraction=1.2))

    def test_faster_arithmetic_can_lose_at_the_meter(self):
        fast = self.plan(self.accelerator, fleet='photonic')
        self.assertLess(fast['delays'][0], self.plan()['delays'][0])
        self.assertEqual(fast['kwh_per_accepted'], 7)
        self.assertGreater(fast['kwh'], self.plan()['kwh'])

    def test_shared_idle_is_not_a_per_job_charge(self):
        expanded = self.plan(count=180, idle_kwh=100)
        self.assertEqual(expanded['kwh'], 1000)
        self.assertEqual(rebound(self.retained(), self.plan(), expanded)['fraction'], 1)

    def test_operating_savings_do_not_pay_back_manufacturing_immediately(self):
        old, fixed = self.retained(), self.plan()
        self.assertEqual((old['cost'], fixed['cost']), (200, 190))
        self.assertEqual((old['operating_kg_co2e'], fixed['operating_kg_co2e']), (400, 240))
        self.assertEqual((old['total_kg_co2e'], fixed['total_kg_co2e']), (400, 440))
        self.assertEqual(self.plan(kg_co2e_kwh=0)['total_kg_co2e'], 200)

    def test_failed_late_and_below_quality_runs_all_draw_resources(self):
        jobs = {0: self.new, 1: replace(self.new, quality=None), 2: replace(self.new, delay_min=51),
                3: replace(self.new, quality=.89)}
        row = self.plan(jobs=jobs, idle_kwh=4)
        self.assertEqual(row['status'], {0: 'accepted', 1: 'failed', 2: 'late', 3: 'quality'})
        self.assertEqual((row['kwh_per_accepted'], row['water_m3']), (24, .04))
        failed = self.plan(replace(self.new, quality=None))
        self.assertIsNone(failed['kwh_per_accepted'])
        self.assertEqual(failed['kwh'], 600)

    def test_refuse_savings_on_different_service(self):
        for alternative in (self.plan(count=99), self.plan(deadline_min=60),
                            self.plan(replace(self.new, quality=.8)), self.plan(min_quality=.7)):
            with self.assertRaises(ValueError):
                rebound(self.retained(), alternative, self.plan(count=180))
        with self.assertRaises(ValueError):
            rebound(self.retained(), self.plan(), self.plan(count=180, fleet='other'))

    def test_no_positive_saving_no_rebound_ratio(self):
        self.assertIsNone(rebound(self.retained(), self.retained(), self.retained())['fraction'])
        self.assertEqual(rebound(self.retained(), self.plan(), self.plan())['fraction'], 0)

    def test_resource_limits_are_independent_and_do_not_truncate_work(self):
        self.assertFalse(self.plan(count=180, electricity_kwh=1080, water_m3=1.8)['blockers'])
        for change, reason in [(dict(electricity_kwh=1079), 'electricity'), (dict(water_m3=1.79), 'cooling water')]:
            row = self.plan(count=180, **change)
            self.assertEqual(row['blockers'], [reason])
            self.assertEqual(row['kwh'], 1080)
            with self.assertRaises(ValueError):
                rebound(self.retained(), self.plan(), row)
            with self.assertRaises(ValueError):
                forecasts(row, dict.fromkeys(range(180), .6))

    def test_upgrade_gates_are_not_gates_on_keeping_a_working_fleet(self):
        for key in ('earth.hardware-supply', 'earth.compute-evidence'):
            self.region.remove(key)
            self.assertIn(key, self.plan()['blockers'])
            self.assertFalse(self.retained()['blockers'])
            self.region.add(key)
        self.region.remove('earth.workload-spec')
        self.assertIn('earth.workload-spec', self.retained()['blockers'])

    def test_operational_capacity_is_site_specific(self):
        self.site.clear()
        self.region.add('earth.compute-capacity')
        self.assertIn('earth.compute-capacity', self.plan()['blockers'])

    def test_meter_replaces_supplied_forecast_energy_once(self):
        plan = self.plan(jobs={1: self.new, 2: replace(self.new, quality=None)}, idle_kwh=2)
        linked = forecasts(plan, {1: .6, 2: None})
        supplied = {1: Run(.6, 30, 6), 2: Run(None, 30, 6)}
        group = (Group('district', 10, ('radio',), 20, 60, 0),)
        cases = {i: Case('town', 'summer', True, 150, group) for i in (1, 2)}
        result = trial(self.catalogue, {'earth.forecast-archive', 'earth.response-trigger'}, cases,
                       {'linked': linked, 'fixed': supplied}, threshold=.5, channels={'radio': 10},
                       approval_min=20, budget=200, grant=10)
        self.assertEqual(result['linked'], result['fixed'])
        self.assertEqual(result['linked']['total']['kwh'], plan['kwh'])
        self.assertEqual(result['linked']['total']['timely'], 10)

    def test_inconsistent_forecast_ids_and_failures(self):
        for probabilities in ({0: .5}, {0: None, 1: .5}):
            with self.assertRaises(ValueError):
                forecasts(self.plan(count=2), probabilities)

    def test_invalid_measurements_and_limits(self):
        for changes in (dict(transfer_kwh=-1), dict(water_m3=float('nan')), dict(quality=1.1), dict(delay_min=-2)):
            with self.assertRaises(ValueError):
                replace(self.new, **changes)
        for changes in (dict(count=0), dict(deadline_min=1.5), dict(electricity_kwh=-1), dict(idle_kwh=-1)):
            with self.assertRaises(ValueError):
                self.plan(**changes)
        with self.assertRaises(ValueError):
            replace(self.purchase, manufacturing_kg_co2e=-1)
