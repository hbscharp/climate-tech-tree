import unittest
from dataclasses import replace

from alerts import Group
from forecasting import Case, Run, blend, trial
from reporting import Reading, relay
from validate import load


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.forecast-archive', 'earth.response-trigger'}
        self.groups = (Group('residents', 10, ('radio',), 20, 60, 2),)
        self.cases = {1: Case('hills', 'early', False, 150, self.groups),
                      2: Case('valley', 'early', True, 150, self.groups),
                      3: Case('valley', 'later', False, 150, self.groups),
                      4: Case('hills', 'later', True, 150, self.groups)}
        self.physical = {i: Run(p, 30, 6) for i, p in enumerate((.4, .6, .4, .6), 1)}
        self.learned = {i: Run(p, 60, 2) for i, p in enumerate((.1, .9, .1, .4), 1)}
        self.methods = {'physical': self.physical, 'learned': self.learned}

    def replay(self, **changes):
        args = dict(threshold=.5, channels={'radio': 10}, approval_min=20, budget=200, grant=10)
        result = trial(self.catalogue, self.region, self.cases, self.methods, **(args | changes))
        for method in result.values():
            self.assertEqual(method['total']['spent'] + method['remaining'], changes.get('budget', 200))
            self.assertEqual(method['total']['timely'] + method['total']['unmet'],
                             sum(g.people for case in self.cases.values() if case.occurred for g in case.groups))
        return result

    def test_lower_brier_can_leave_more_people_without_timely_help(self):
        result = self.replay()
        a, b = (result[k]['total'] for k in ('physical', 'learned'))
        self.assertAlmostEqual(a['brier'], .16)
        self.assertAlmostEqual(b['brier'], .0975)
        self.assertEqual((a['kwh'], b['kwh']), (24, 8))
        self.assertEqual((a['timely'], b['timely']), (20, 0))
        self.assertEqual((b['missed'], b['spent'], b['unmet']), (1, 100, 20))
        late = result['learned']['rows'][2]['aid']
        self.assertFalse(late['missed'])
        self.assertEqual((late['paid'], late['timely']), (10, 0))

    def test_district_and_period_scores_expose_reversal(self):
        result = self.replay()
        self.assertAlmostEqual(result['learned']['districts']['hills']['brier'], .185)
        self.assertAlmostEqual(result['learned']['periods']['early']['brier'], .01)
        self.assertGreater(result['learned']['periods']['later']['brier'],
                           result['physical']['periods']['later']['brier'])

    def test_false_alarms_spend_once_across_districts(self):
        result = self.replay(threshold=.4)['physical']
        self.assertEqual(result['total']['false_alarms'], 2)
        self.assertEqual(result['total']['false_alarm_spend'], 100)
        self.assertEqual(result['total']['lost_wages'], 80)
        self.assertEqual(result['districts']['hills']['unmet'], 10)
        self.assertEqual(result['rows'][4]['aid']['trigger_lead_min'], 120)
        self.assertEqual(result['rows'][4]['aid']['paid'], 0)

    def test_exact_deadline_changes_service_without_changing_score(self):
        self.learned[2] = replace(self.learned[2], delay_min=50)
        exact = self.replay()['learned']['total']
        self.learned[2] = replace(self.learned[2], delay_min=51)
        late = self.replay()['learned']['total']
        self.assertEqual(exact['brier'], late['brier'])
        self.assertEqual((exact['timely'], late['timely']), (10, 0))

    def test_failed_runs_keep_energy_and_case_in_operational_replay(self):
        self.learned[2] = Run(None, 45, 7)
        result = self.replay()
        for method in result.values():
            self.assertEqual((method['total']['cases'], method['total']['scored']), (4, 3))
            self.assertIsNone(method['rows'][2]['error'])
        self.assertEqual(result['physical']['total']['timely'], 20)
        learned = result['learned']['total']
        self.assertEqual((learned['failed'], learned['missed'], learned['kwh']), (1, 2, 13))

    def test_no_common_predictions_is_not_perfect_skill(self):
        self.methods['learned'] = {i: Run(.9, 151, 1) for i in self.cases}
        result = self.replay()
        self.assertIsNone(result['physical']['total']['brier'])
        self.assertEqual(result['learned']['total']['expired'], 4)
        self.assertEqual(result['learned']['total']['spent'], 0)

    def test_blend_waits_for_both_outputs_and_counts_both_costs(self):
        self.methods['blend'] = {i: blend(self.physical[i], self.learned[i]) for i in self.cases}
        row = self.replay()['blend']['total']
        self.assertEqual((row['kwh'], row['missed'], row['timely']), (32, 0, 0))

    def test_blend_does_not_treat_a_missing_forecast_as_zero(self):
        self.assertEqual(blend(self.physical[1], Run(None, 70, 3)), Run(None, 70, 9))

    def test_channel_outage_is_not_a_forecast_miss(self):
        result = self.replay(channels={})['physical']['total']
        self.assertEqual((result['missed'], result['unmet'], result['spent']), (0, 20, 0))

    def test_reported_input_time_replaces_fixed_cutoff(self):
        expected = self.replay()
        channel = 'earth.field-telemetry'
        reading = Reading('upper', 'A', 'cm', 350, 175, True)
        report = relay(self.catalogue, {'site': {channel}}, {channel: (reading, 10)}, gauge='upper',
                       datum='A', observed_lead_min=175, cross_border=False, interpretation_min=15,
                       max_age_min=45, probability=.6)
        lead, _ = report['forecasts'][0]
        self.cases[2] = replace(self.cases[2], input_lead_min=lead)
        self.assertEqual(self.replay(), expected)

    def test_reordering_method_records_does_not_reorder_events(self):
        expected = self.replay(threshold=.4)
        self.methods['physical'] = dict(reversed(self.physical.items()))
        self.assertEqual(self.replay(threshold=.4), expected)

    def test_trial_gates(self):
        for gate in self.region.copy():
            self.region.remove(gate)
            with self.assertRaisesRegex(ValueError, gate):
                self.replay()
            self.region.add(gate)

    def test_reject_unmatched_cases_and_impossible_runs(self):
        del self.physical[3]
        with self.assertRaises(ValueError):
            self.replay()
        for change in (dict(probability=1.1), dict(delay_min=-1), dict(kwh=float('nan'))):
            with self.assertRaises(ValueError):
                replace(self.learned[1], **change)
        with self.assertRaises(ValueError):
            replace(self.cases[1], occurred=None)
