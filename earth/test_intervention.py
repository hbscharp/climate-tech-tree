import unittest
from datetime import date

from emissions import Budget, pathway
from intervention import Outlook, compare, review
from validate import load


class InterventionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.votes = {'delta': 'consent', 'islands': 'consent'}
        self.available = {'global': {'earth.scenario-ensemble', 'earth.research-oversight',
                                     'earth.study-mandate', 'earth.independent-review'},
                          'region': {r: {'earth.decision-rights'} for r in self.votes}}
        self.cases = dict(start=2070, end=2075, reference={}, continued={}, terminated={})
        for region, rain in [('delta', 420), ('islands', 530)]:
            opening = Outlook(1.6, 500, 30, 8.03)
            self.cases['reference'][region] = {2070: Outlook(2.3, 500, 30, 8.03),
                                               2075: Outlook(2.4, 500, 34, 8.01)}
            self.cases['continued'][region] = {2070: opening, 2075: Outlook(1.7, rain, 33, 8.01)}
            self.cases['terminated'][region] = {2070: opening, 2075: Outlook(2.2, 490, 34, 8.01)}

    def decide(self, **changes):
        args = dict(affected=set(self.votes), votes=self.votes, authorised=True,
                    disclosed=True, independent=True)
        return review(self.catalogue, self.available, **(args | changes))

    def test_global_gates_are_distinct(self):
        for gate in self.available['global'].copy():
            with self.subTest(gate=gate):
                self.available['global'].remove(gate)
                self.assertIn(gate, self.decide()['blockers']['delta'])
                self.available['global'].add(gate)

    def test_consent_cannot_substitute_for_local_rights(self):
        del self.available['region']['delta']
        decision = self.decide()
        self.assertEqual(decision['blockers'], {'delta': ['earth.decision-rights']})
        self.assertEqual(decision['status'], 'pending')

    def test_institutions_do_not_imply_actual_review(self):
        for field in ('authorised', 'disclosed', 'independent'):
            decision = self.decide(**{field: False})
            self.assertEqual(decision['status'], 'pending')
            with self.assertRaises(ValueError):
                compare(decision, **self.cases)

    def test_silence_dissent_and_renegotiation(self):
        self.assertEqual(self.decide(votes={'delta': 'consent'})['pending'], {'islands'})
        for vote, status in [('decline', 'declined'), ('revise', 'renegotiate')]:
            decision = self.decide(votes=self.votes | {'delta': vote})
            self.assertEqual(decision['status'], status)
            with self.assertRaises(ValueError):
                compare(decision, **self.cases)

    def test_stop_overrides_prior_approval(self):
        self.assertEqual(self.decide()['status'], 'study only')
        halted = self.decide(stop_requested=True)
        self.assertEqual(halted['status'], 'stopped')
        with self.assertRaises(ValueError):
            compare(halted, **self.cases)

    def test_invalid_representation(self):
        for change in [dict(affected=set(), votes={}), dict(votes={'other': 'consent'}),
                       dict(votes={'delta': 'abstain'}), dict(independent='yes')]:
            with self.assertRaises(ValueError):
                self.decide(**change)

    def test_cooling_can_coexist_with_divergent_rain_and_ocean_risks(self):
        rows = compare(self.decide(), **self.cases)
        self.assertEqual(rows['delta']['continued_minus_reference_mm'], -80)
        self.assertEqual(rows['islands']['continued_minus_reference_mm'], 30)
        for row in rows.values():
            self.assertAlmostEqual(row['continued_minus_reference_c'], -.7)
            self.assertEqual(row['continued_sea_change_cm'], 3)
            self.assertAlmostEqual(row['continued_ph_change'], -.02)

    def test_termination_rate_uses_actual_interval(self):
        row = compare(self.decide(), **self.cases)['delta']
        self.assertAlmostEqual(row['terminated_minus_continued_c'], .5)
        for case, rate in [('reference', .2), ('continued', .2), ('terminated', 1.2)]:
            self.assertAlmostEqual(row['warming_c_decade'][case], rate)

    def test_mismatched_regions_years_or_branch_states(self):
        for change in [dict(continued={}), dict(end=2070), dict(start=2069),
                       dict(terminated=self.cases['reference'])]:
            with self.assertRaises(ValueError):
                compare(self.decide(), **(self.cases | change))
        with self.assertRaises(ValueError):
            Outlook(1, float('nan'), 30, 8)

    def test_no_other_action_depends_on_intervention(self):
        branch = {d['id'] for d in self.catalogue['definitions'] if 'candidate:C18' in d['sources']}
        for edge in self.catalogue['relationships']:
            if edge['from'] not in branch and edge['type'] in ('requires', 'alternative'):
                targets = {edge.get('target'), *sum(edge.get('routes', []), [])}
                self.assertFalse(branch & targets, edge)
            if edge['from'] in branch and edge['type'] == 'produces':
                self.assertEqual(edge['target'], 'earth.intervention-evidence')

    def test_declining_still_allows_zero_emissions_path(self):
        self.assertEqual(self.decide(votes={'delta': 'decline'})['status'], 'declined')
        budget = Budget(date(2070, 1, 1), 2070, 250, 2, .5, 'fixed')
        result = pathway(budget, {2070: 100, 2075: 0})
        self.assertEqual(result['final_rate_t_co2_year'], 0)
        self.assertEqual(result['remaining_t_co2'], 0)
        self.assertEqual(result['cumulative_t_co2'], 250)


if __name__ == '__main__':
    unittest.main()
