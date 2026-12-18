import unittest
from dataclasses import replace

from reef import Round, Survey, Work, compare, maintain
from validate import load


class ReefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.available = {'region': {'earth.catchment-agreement', 'earth.reef-team'},
                          'site': {k: {'earth.habitat-baseline'} for k in ('bay', 'refuge')}}
        self.runoff = Work('runoff', 40, 3)
        self.protect = Work('protect', 30, 3)
        # Illustrative matched plots: runoff control versus no new work.
        self.opening = Survey(60, 'branching', 8, 45, 30, 1000, 6)
        self.first = Round(2031, 31, 8.05, True,
                           Survey(32, 'mixed', 2, 40, 26, 900, 3),
                           Survey(30, 'mixed', 1, 39, 25, 880, 6))
        self.partial = Round(2032, 28, 8.04, False,
                             Survey(44, 'mixed', 5, 36, 25, 910, 2),
                             Survey(35, 'mixed', 3, 35, 24, 850, 6))
        self.second = Round(2033, 32, 8.01, True,
                            Survey(20, 'massive', 1, 28, 18, 700, 2),
                            Survey(14, 'massive', 0, 24, 16, 690, 6))
        self.later = Round(2038, 29, 7.99, False,
                           Survey(60, 'massive', 4, 22, 19, 760, 2, False),
                           Survey(42, 'massive', 2, 18, 17, 780, 6, False))
        self.rounds = [self.first, self.partial, self.second, self.later]

    def plan(self, proposals, **changes):
        return maintain(self.catalogue, self.available, proposals, **(dict(funds=70, team_days=3) | changes))

    def test_priority_can_favour_less_exposed_refuge(self):
        jobs = {'refuge': self.protect, 'bay': self.runoff}
        self.assertEqual(self.plan(jobs)['active'], {'refuge': self.protect})
        self.assertEqual(self.plan(dict(reversed(jobs.items())))['active'], {'bay': self.runoff})

    def test_start_gates_cannot_be_borrowed_from_another_scope(self):
        self.available['site']['bay'] = {'earth.catchment-agreement'}
        self.available['region'].add('earth.habitat-baseline')
        jobs = {'bay': self.runoff}
        self.assertIn('earth.habitat-baseline', self.plan(jobs)['status']['bay'])
        self.available['region'].remove('earth.catchment-agreement')
        self.assertIn('earth.catchment-agreement', self.plan(jobs)['status']['bay'])

    def test_started_is_not_maintained_without_team_or_money(self):
        jobs = {'bay': self.runoff}
        started = self.plan(jobs)['started']
        self.assertFalse(self.plan(jobs, started=started, funds=39)['active'])
        self.available['region'].remove('earth.reef-team')
        result = self.plan(jobs, started=started)
        self.assertIn('earth.reef-team', result['status']['bay'])
        self.assertEqual((result['started'], result['team_days']), ({'bay'}, 3))

    def test_trial_footprint_is_limited_and_failed_bid_spends_nothing(self):
        trial = Work('trial', 60, 3, 12)
        result = self.plan({'bay': trial, 'refuge': self.protect}, trial_m2=10)
        self.assertEqual((result['funds'], result['trial_m2']), (40, 10))
        self.assertEqual(self.plan({'bay': trial}, trial_m2=12)['trial_m2'], 0)

    def test_second_heat_arrives_during_partial_cover_recovery(self):
        history = compare(self.opening, self.rounds)
        self.assertIsNone(history[2031]['repeat_below_opening_cover'])
        self.assertTrue(history[2033]['repeat_below_opening_cover'])
        recovered = replace(self.partial, managed=self.opening)
        result = compare(self.opening, [self.first, recovered, self.second])
        self.assertFalse(result[2033]['repeat_below_opening_cover'])

    def test_runoff_work_does_not_remove_shared_heat_or_acidification(self):
        started = set()
        for row in self.rounds:
            plan = self.plan({'bay': self.runoff}, started=started)
            self.assertIn('bay', plan['active'])
            started = plan['started']
        result = compare(self.opening, self.rounds)[2033]
        observed = result['observation']
        self.assertEqual((observed.peak_c, observed.ph, observed.managed.cover_pct), (32, 8.01, 20))
        self.assertEqual(result['managed_minus_comparison']['turbidity_ntu'], -4)

    def test_cover_returns_but_historic_community_infeasible_despite_care(self):
        result = compare(self.opening, self.rounds)[2038]
        survey = result['observation'].managed
        self.assertEqual(survey.cover_pct, self.opening.cover_pct)
        self.assertFalse(result['historic_composition'])
        self.assertIs(survey.historic_feasible, False)
        self.assertEqual(result['managed_minus_comparison'],
                         dict(cover_pct=18, recruits_m2=2, relief_cm=4, fish_species=2,
                              fishing_income=-20, turbidity_ntu=-4))

    def test_missing_pre_event_visit_does_not_reuse_last_known_cover(self):
        missing = replace(self.partial, managed=None, peak_c=None, ph=None, heatwave=None)
        history = compare(self.opening, [self.first, missing, self.second])
        self.assertIsNone(history[2033]['repeat_below_opening_cover'])
        self.assertIsNone(history[2032]['historic_composition'])
        self.assertIsNone(history[2032]['managed_minus_comparison']['cover_pct'])

    def test_missing_evidence_is_specific_not_zero_or_infeasibility(self):
        survey = replace(self.second.managed, recruits_m2=None)
        result = compare(self.opening, [replace(self.second, managed=survey)])[2033]
        self.assertIsNone(result['managed_minus_comparison']['recruits_m2'])
        self.assertEqual(result['managed_minus_comparison']['cover_pct'], 6)
        self.assertIsNone(result['observation'].managed.historic_feasible)

    def test_invalid_records_and_unordered_visits(self):
        for change in (dict(cover_pct=101), dict(relief_cm=-1), dict(recruits_m2=float('nan'))):
            with self.assertRaises(ValueError):
                replace(self.opening, **change)
        with self.assertRaises(ValueError):
            compare(self.opening, [self.second, self.first])
        with self.assertRaises(ValueError):
            Work('trial', 10, 1)


if __name__ == '__main__':
    unittest.main()
