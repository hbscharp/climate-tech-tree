import unittest

from climate import Flux, anomalies, attribution, carbon_balance, evaluate_runs, water_outlook
from pilot import missing
from validate import load


class ClimateTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.records = {1: (0, 10, 20, 10), 2: (2, 12, 22, 12),
                        3: (2, 12, 22, 12), 4: (4, 14, 24, 14)}

    def record(self, **changes):
        args = dict(records=self.records, reference=[1, 2], evaluation=[3, 4])
        return anomalies(**(args | changes))

    def test_hot_year_is_not_period_mean(self):
        row = self.record()
        self.assertEqual(row['baseline_c'], 11)
        self.assertEqual(row['annual_c'], {3: 1, 4: 3})
        self.assertEqual(row['period_c'], 2)
        self.assertEqual(self.record(reference=[2])['period_c'], 1)

    def test_missing_summer_and_missing_year(self):
        row = self.record(records=self.records | {3: (2, 12, None, 12)}, evaluation=[3, 4, 5])
        self.assertEqual(row['gaps'], {3: (3,), 5: (1, 2, 3, 4)})
        self.assertEqual(row['annual_c'], {3: None, 4: 3, 5: None})
        self.assertIsNone(row['period_c'])
        self.assertEqual(self.record()['gaps'], {})

    def test_incomplete_reference_cannot_be_replaced_by_later_coverage(self):
        row = self.record(records=self.records | {1: (None, 10, 20, 10), 5: (2, 12, 22, 12)})
        self.assertIsNone(row['baseline_c'])
        self.assertEqual(row['annual_c'], {3: None, 4: None})
        for change in [dict(reference=[]), dict(reference=[1, 1]),
                       dict(records={1: (1, 2, 3)}), dict(records={1: (0, 0, 0, float('nan'))})]:
            with self.assertRaises(ValueError):
                self.record(**change)

    def balance(self, **changes):
        # Rounded 2023 estimates from Global Carbon Budget 2024, not scenario constants.
        args = dict(fossil=Flux(10.1, .5), land_use=Flux(1, .7), atmosphere=Flux(5.9, .2),
                    ocean=Flux(2.9, .4), land=Flux(2.3, 1))
        return carbon_balance(**(args | changes))

    def test_published_carbon_balance(self):
        row = self.balance()
        self.assertAlmostEqual(row['inputs_gtc'], 11.1)
        self.assertAlmostEqual(row['residual_gtc'], 0)
        self.assertAlmostEqual(row['airborne_fraction'], .53153, places=5)
        self.assertEqual(row['estimates']['land'].sigma, 1)

    def test_sink_revision_does_not_rewrite_atmospheric_growth(self):
        revised = self.balance(land=Flux(1.3, .8))
        self.assertAlmostEqual(revised['residual_gtc'], 1)
        self.assertEqual(revised['airborne_fraction'], self.balance()['airborne_fraction'])
        disturbed = self.balance(land=Flux(-.2, .8), atmosphere=Flux(8.4, .2))
        self.assertAlmostEqual(disturbed['residual_gtc'], 0)
        self.assertGreater(disturbed['airborne_fraction'], revised['airborne_fraction'])

    def test_no_fraction_for_zero_input(self):
        self.assertIsNone(self.balance(fossil=Flux(0, 0), land_use=Flux(0, .1))['airborne_fraction'])
        for value, sigma in [(1, -1), (float('inf'), 0), (0, float('nan'))]:
            with self.assertRaises(ValueError):
                Flux(value, sigma)

    def test_archive_keeps_forcing_mismatch_visible(self):
        observations = {3: 1, 4: None, 5: 2}
        runs = {('A', 'low'): {3: 1, 4: 0, 5: 2}, ('A', 'high'): {3: 2, 4: 4, 5: 3},
                ('B', 'high'): {3: .75, 4: 4, 5: 2.25}}
        row = evaluate_runs(observations, runs, realised_forcing='high')
        self.assertEqual((row['years'], row['missing']), ([3, 5], 1))
        scores = row['scores']
        self.assertFalse(scores['A', 'low']['matched'])
        self.assertEqual(scores['A', 'low']['mae_c'], 0)
        self.assertEqual(scores['A', 'high']['mae_c'], 1)
        self.assertEqual(scores['B', 'high'], dict(matched=True, bias_c=0, mae_c=.25))

    def test_no_selective_model_coverage(self):
        for obs in [{3: 1, 4: 2}, {3: None}]:
            with self.assertRaises(ValueError):
                evaluate_runs(obs, {('A', 'low'): {3: 1}}, realised_forcing='low')

    def test_event_likelihood_uses_separate_denominators(self):
        row = attribution([38] * 20 + [36] * 80, [38] * 10 + [36] * 190, threshold=38)
        self.assertEqual(row['factual'], dict(events=20, members=100, frequency=.2))
        self.assertEqual(row['counterfactual'], dict(events=10, members=200, frequency=.05))
        self.assertAlmostEqual(row['difference'], .15)
        self.assertEqual(row['risk_ratio'], 4)
        self.assertIsNone(attribution([39], [36], threshold=38)['risk_ratio'])
        for values in [[], [float('nan')]]:
            with self.assertRaises(ValueError):
                attribution(values, [37], threshold=38)

    def replay(self, **changes):
        args = dict(site={'earth.rain-store'}, sequences={'storm': [40, 0], 'dry': [0, 0], 'late': [0, 40]},
                    release_m3=40, authorised=True, lead_hours=6, required_hours=6)
        return water_outlook(self.catalogue, **(args | changes))

    def test_same_start_and_demands_different_weather(self):
        hold = self.replay(release_m3=0)['scenarios']
        clear = self.replay()['scenarios']
        self.assertEqual((hold['storm']['spill_m3'], clear['storm']['spill_m3']), (40, 0))
        self.assertEqual((hold['dry']['shortage_m3'], clear['dry']['shortage_m3']), (0, 30))
        self.assertEqual((hold['late']['spill_m3'], hold['late']['closing_m3']), (0, 50))
        self.assertEqual(clear['late']['closing_m3'], 10)
        middle = self.replay(release_m3=10)['scenarios']
        self.assertEqual((middle['dry']['shortage_m3'], middle['storm']['spill_m3']), (0, 30))

    def test_water_conserved_including_pre_release_and_bypass(self):
        report = self.replay(sequences={'extreme': [150, 0]})
        row = report['scenarios']['extreme']
        self.assertEqual(row['bypass_m3'], 50)
        self.assertEqual(100 + 150, report['released_m3'] + row['spill_m3'] + row['bypass_m3']
                         + 2 * (5 + 40) + row['closing_m3'])

    def test_late_or_unauthorised_warning_cannot_move_water(self):
        hold = self.replay(release_m3=0)
        self.assertEqual(self.replay(lead_hours=5), hold)
        self.assertEqual(self.replay(authorised=False), hold)
        for change in [dict(site=set()), dict(sequences={}), dict(sequences={'dry': [0]}),
                       dict(release_m3=101), dict(lead_hours=-1)]:
            with self.assertRaises(ValueError):
                self.replay(**change)

    def test_scenario_capacity_not_required_to_use_existing_records(self):
        self.assertTrue(missing(self.catalogue, 'earth.scenario-runs', 'operate', set(), 'global'))
        self.assertFalse(missing(self.catalogue, 'earth.scenario-runs', 'operate',
                                 {'earth.scenario-ensemble'}, 'global'))
        for op in ['climate-records', 'model-check', 'climate-service']:
            for scope in ('region', 'global'):
                self.assertFalse(missing(self.catalogue, 'earth.' + op, 'operate', set(), scope))
        outputs = [edge['target'] for edge in self.catalogue['relationships']
                   if edge['from'] == 'earth.event-attribution' and edge['type'] == 'produces']
        self.assertEqual(outputs, ['earth.attribution-evidence'])
