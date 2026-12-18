import unittest
from dataclasses import replace

from computing import Measurement
from quantum import Batch, Survey, benchmark, surveys
from validate import load


class Trials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.city = {'earth.asset-register', 'earth.geophysical-survey'}
        self.findings = {k: 'hazard' if k in 'BE' else 'clear' for k in 'ABCDEF'}
        self.field = dict(region=self.city, findings=self.findings, conventional=Survey(tuple('ABCE'), 10, 0),
                          assisted=Survey(tuple('BED'), 30, 0), budget=110, slots=4,
                          inspection_cost=25, inspection_days=2)
        base = Measurement(6, 1, 2, .1, 40, .95)
        self.fast = Measurement(2, 2, 3, .125, 25, .95)
        self.lab = dict(region={'earth.workload-spec'}, site={'earth.compute-capacity'},
                        conventional=Batch({'x': (base,), 'y': (base,)}, 2, 1),
                        experimental=Batch({'x': (replace(self.fast, quality=None), self.fast),
                                            'y': (self.fast,)}, 3, 2),
                        hourly_rate=20, min_quality=.95, deadline_min=50,
                        electricity_kwh=24, water_m3=.375, kg_co2e_kwh=.4, price_kwh=.5)

    def survey(self, **changes):
        return surveys(self.catalogue, **(self.field | changes))

    def compare(self, **changes):
        return benchmark(self.catalogue, **(self.lab | changes))

    def test_independent_gates(self):
        for item in self.city:
            self.assertTrue(self.survey(region=self.city - {item})['blockers'])
        self.assertTrue(self.compare(region=self.city)['blockers'])
        self.assertFalse(self.survey()['blockers'])
        self.assertFalse(self.compare()['blockers'])

    def test_field_comparison(self):
        result = self.survey()
        for name, clear, cost, days in [('conventional', 'AC', 110, 8), ('assisted', 'D', 105, 6)]:
            plan = result[name]
            self.assertEqual(plan['confirmed'], set('BE'))
            self.assertEqual(plan['clear'], set(clear))
            self.assertEqual((plan['cost'], plan['closure_days']), (cost, days))

    def test_audit_cannot_redirect_dispatch(self):
        before = self.survey(slots=2)['assisted']
        self.findings.update(B='clear', F='hazard')
        after = self.survey(slots=2)['assisted']
        self.assertEqual(before['inspected'], after['inspected'])
        self.assertEqual(after['audit_missed'], {'F'})
        self.assertEqual(after['unresolved'], set('ACDF'))

    def test_unknown_not_safe(self):
        self.findings.update(B='unknown', F='unknown')
        plan = self.survey()['assisted']
        self.assertEqual(plan['audit_unknown'], set('BF'))
        self.assertIn('B', plan['unresolved'])
        self.assertEqual(plan['clear'], {'D'})
        self.assertEqual(plan['cost'], 105)

    def test_funding_limits_follow_up(self):
        plan = self.survey(budget=79)['assisted']
        self.assertEqual(plan['inspected'], ('B',))
        self.assertEqual(plan['audit_missed'], {'E'})
        self.assertTrue(self.survey(budget=29)['assisted']['blockers'])

    def test_survey_closures_count_even_without_digs(self):
        plan = self.survey(slots=0, assisted=Survey(('B',), 30, 3))['assisted']
        self.assertEqual((plan['closure_days'], plan['cost']), (3, 30))
        self.assertEqual(plan['audit_missed'], set('BE'))

    def test_invalid_targets(self):
        for targets in ['AA', 'Z']:
            with self.assertRaises(ValueError):
                self.survey(assisted=Survey(tuple(targets), 0, 0))
        with self.assertRaises(ValueError):
            self.survey(slots=-1)

    def test_materials_must_match(self):
        with self.assertRaises(ValueError):
            self.compare(experimental=Batch({'z': (self.fast,)}, 0, 0))
        with self.assertRaises(ValueError):
            Batch({'x': ()}, 0, 0)

    def test_repeat_charged_once_not_another_output(self):
        trial = self.compare()['experimental']
        self.assertEqual(trial['attempts'], 3)
        self.assertEqual(trial['accepted'], {'x', 'y'})
        self.assertEqual((trial['kwh'], trial['water_m3']), (24, .375))
        self.assertEqual(trial['delays'], {'x': 50, 'y': 25})
        self.assertAlmostEqual(trial['operating_kg_co2e'], 9.6)

    def test_faster_attempt_but_more_expensive_service(self):
        result = self.compare()
        self.assertEqual(result['conventional']['operating_cost'], 30)
        self.assertEqual(result['experimental']['staff_cost'], 40)
        self.assertEqual(result['cost_saving'], -22)

    def test_late_retry(self):
        result = self.compare(deadline_min=49)
        self.assertEqual(result['experimental']['status']['x'], 'late')
        self.assertIsNone(result['cost_saving'])

    def test_no_cherry_picking_or_quality_discount(self):
        for quality, status in [(None, 'failed'), (.94, 'quality')]:
            batch = Batch({'x': (self.fast, replace(self.fast, quality=quality)), 'y': (self.fast,)}, 3, 2)
            result = self.compare(experimental=batch)
            self.assertEqual(result['experimental']['status']['x'], status)
            self.assertEqual(result['experimental']['operating_cost'], 52)
            self.assertIsNone(result['cost_saving'])

    def test_blocked_proposals_not_deliveries(self):
        for changes in [dict(site=set()), dict(electricity_kwh=23), dict(water_m3=.37)]:
            result = self.compare(**changes)
            self.assertTrue(result['blockers'])
            self.assertNotIn('accepted', result['experimental'])
            self.assertIsNone(result['cost_saving'])

    def test_saving_is_not_factory_output(self):
        batch = Batch({'x': (self.fast,), 'y': (self.fast,)}, 2, 1)
        result = self.compare(experimental=batch)
        self.assertEqual(result['cost_saving'], 2)
        self.assertEqual(set(result), {'blockers', 'conventional', 'experimental', 'cost_saving'})
