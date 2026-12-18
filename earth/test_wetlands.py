import unittest
from dataclasses import replace

from flood import exposure
from validate import load
from wetlands import Review, Survey, choose, compare


class WetlandTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.available = {'site': {'earth.land-reservation'},
                          'region': {'earth.hydrology-team', 'earth.river-crew'}}
        self.review = Review(True, True, True, True, True, ())
        self.degraded = Survey(2030, 2, 10, 0.2, 100, 95, 0.6)
        self.first = Survey(2031, 2, 40, 0.3, 100, 90, 0.5)
        self.later = Survey(2032, 2, 35, 0.5, 100, 80, 0.4)
        self.intact = Survey(2032, 2, 30, 0.8, 100, 65, 0.3)

    def plan(self, priority='reconnect', funds=100, **changes):
        return choose(self.catalogue, self.available, replace(self.review, **changes),
                      priority, funds=funds, cost=80)

    def test_one_start_spends_only_if_affordable(self):
        result = self.plan()
        self.assertEqual((result['started'], result['funds']), ('reconnect', 20))
        blocked = self.plan(funds=79)
        self.assertEqual((blocked['started'], blocked['funds']), (None, 79))

    def test_site_and_regional_resources_are_not_interchangeable(self):
        for scope, other in [('site', 'region'), ('region', 'site')]:
            for item in self.available[scope].copy():
                self.available[scope].remove(item)
                self.available[other].add(item)
                self.assertIn(item, self.plan()['blockers'])
                self.available[other].remove(item)
                self.available[scope].add(item)

    def test_agreements_and_monitoring_are_required(self):
        for priority in ('protect', 'reconnect', 'quality'):
            for flag in ('access_agreed', 'monitoring_funded'):
                result = self.plan(priority, pollution_controlled=priority != 'quality', **{flag: False})
                self.assertIsNone(result['started'])
                self.assertEqual(result['funds'], 100)

    def test_review_is_not_implied_by_an_available_crew(self):
        for field in ('passage_needed', 'pollution_controlled', 'unresolved_services'):
            self.assertIsNone(self.plan(**{field: None})['started'])
        self.assertIsNone(self.plan(passage_needed=False)['started'])
        services = ('hydropower', 'flood defence')
        self.assertEqual(self.plan(unresolved_services=services)['blockers'], list(services))

    def test_nonconstruction_priorities_need_their_own_evidence(self):
        self.assertIsNone(self.plan(pollution_controlled=False)['started'])
        self.available = {}
        self.assertEqual(self.plan('quality', pollution_controlled=False)['started'], 'quality')
        self.assertIsNone(self.plan('quality', pollution_controlled=None)['started'])
        self.assertEqual(self.plan('protect', unresolved_services=None)['started'], 'protect')
        self.assertIsNone(self.plan('protect', intact_upstream=False)['started'])

    def test_gains_and_reference_deficits_coexist(self):
        rows = compare(self.degraded, [self.first, self.later], [self.intact])
        self.assertEqual(rows[2031]['inundated_days']['change'], 30)
        self.assertEqual(rows[2032]['inundated_days']['reference_gap'], -5)
        self.assertAlmostEqual(rows[2032]['native_share']['change'], 0.3)
        self.assertAlmostEqual(rows[2032]['native_share']['reference_gap'], 0.3)
        self.assertEqual(rows[2032]['net_retained_kg'], dict(observed=20, change=15, reference_gap=15))

    def test_export_from_prior_stores_can_exceed_input(self):
        flush = replace(self.later, nitrogen_in_kg=0, nitrogen_out_kg=6)
        rows = compare(self.degraded, [self.first, flush], [self.intact])
        self.assertEqual(rows[2032]['net_retained_kg']['observed'], -6)

    def test_downstream_exposure_can_worsen_despite_native_gains(self):
        event = exposure([0, 800, 100], area_m2=1000, thresholds_m={'floor': 0.7})
        high = replace(self.later, downstream_peak_m=event['peak_m'])
        row = compare(self.degraded, [self.first, high], [self.intact])[2032]
        self.assertAlmostEqual(row['downstream_peak_m']['change'], 0.2)
        self.assertGreater(row['native_share']['change'], 0)

    def test_missing_evidence_only_suppresses_affected_comparisons(self):
        opening = replace(self.degraded, native_share=None)
        partial = replace(self.later, nitrogen_out_kg=None)
        rows = compare(opening, [self.first, partial], [self.intact])
        self.assertIsNone(rows[2031]['inundated_days']['reference_gap'])
        self.assertIsNone(rows[2032]['native_share']['change'])
        self.assertAlmostEqual(rows[2032]['native_share']['reference_gap'], 0.3)
        self.assertEqual(rows[2032]['net_retained_kg'], dict(observed=None, change=None, reference_gap=None))

    def test_repeat_matched_windows_only(self):
        for rounds in ([self.first], [self.first, self.first], [self.later, self.first],
                       [self.first, replace(self.later, season=3)]):
            with self.assertRaises(ValueError):
                compare(self.degraded, rounds, [self.intact])
        with self.assertRaises(ValueError):
            compare(self.degraded, [self.first, self.later], [replace(self.intact, season=1)])

    def test_invalid_measurements_and_budget(self):
        for changes in (dict(inundated_days=91), dict(native_share=1.1), dict(nitrogen_in_kg=-1),
                        dict(downstream_peak_m=float('nan'))):
            with self.assertRaises(ValueError):
                replace(self.first, **changes)
        with self.assertRaises(ValueError):
            self.plan(funds=float('inf'))


if __name__ == '__main__':
    unittest.main()
