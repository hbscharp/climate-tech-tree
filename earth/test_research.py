import unittest

from research import Check, Cohort, renew, review
from validate import load


class Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.start = Cohort(frozenset({'A', 'B'}))
        self.plan = dict(region={'earth.research-host'}, cohort=self.start, retain={'A', 'B'},
                         passed=set(), requests=tuple('12345'), base_slots=1, extra_slots=0,
                         budget=4, fellowship_cost=2, slot_cost=1)
        self.archive = {'earth.research-record'}
        self.checks = {'m': Check('A', 'C', 'river', True), 'n': Check('B', 'C', 'river', False)}

    def year(self, **changes):
        return renew(self.catalogue, **(self.plan | changes))

    def test_protect_both_without_promising_results(self):
        first = self.year()
        self.assertEqual(first['unfilled'], tuple('2345'))
        second = self.year(cohort=first['cohort'], requests=('6',))
        self.assertEqual(second['cohort'].years, 2)
        self.assertFalse(second['completed'])
        self.assertFalse(second['unfilled'])
        self.assertFalse(review(self.catalogue, self.archive, {}, [])['verified'])

    def test_split_and_assess(self):
        first = self.year(retain={'A'}, extra_slots=2)
        self.assertEqual(first['departed'], {'B'})
        self.assertEqual(first['served'], tuple('123'))
        self.assertEqual(first['unfilled'], tuple('45'))
        second = self.year(cohort=first['cohort'], retain={'A'}, passed={'A'}, requests=('6',))
        self.assertEqual(second['completed'], {'A'})
        self.assertEqual(second['remaining'], 2)
        with self.assertRaises(ValueError):
            self.year(cohort=second['cohort'], retain={'A'}, passed={'A'})

    def test_modelling_needs_no_research_host(self):
        result = self.year(region=set(), retain=set(), extra_slots=4)
        self.assertFalse(result['blockers'])
        self.assertFalse(result['unfilled'])
        self.assertEqual(result['cost'], 4)
        self.assertTrue(self.year(region=set())['blockers'])

    def test_lapse_does_not_reverse_with_new_money(self):
        lapse = self.year(retain=set(), extra_slots=4)
        with self.assertRaises(ValueError):
            self.year(cohort=lapse['cohort'], budget=100)

    def test_no_early_or_departed_completions(self):
        with self.assertRaises(ValueError):
            self.year(passed={'A'})
        with self.assertRaises(ValueError):
            self.year(cohort=self.year()['cohort'], retain={'A'}, passed={'B'})

    def test_budget_cannot_pay_twice(self):
        self.assertEqual(self.year(extra_slots=1), {'blockers': ['budget']})

    def test_unused_commissioned_slots_still_cost_money(self):
        plan = self.year(requests=(), retain=set(), extra_slots=3)
        self.assertEqual(plan['remaining'], 1)
        self.assertFalse(plan['served'])

    def test_invalid_allocations(self):
        for changes in [dict(requests=('x', 'x')), dict(base_slots=-1), dict(extra_slots=.5),
                        dict(slot_cost=-2), dict(budget=float('nan'))]:
            with self.assertRaises(ValueError):
                self.year(**changes)

    def test_archive_required_but_no_current_fellowship(self):
        self.assertTrue(review(self.catalogue, set(), self.checks, [])['blockers'])
        result = review(self.catalogue, self.archive, self.checks, [])
        self.assertEqual(result['verified'], {'m': 'river'})
        self.assertFalse(result['reused'])

    def test_no_self_verification(self):
        with self.assertRaises(ValueError):
            Check('A', 'A', 'river', True)

    def test_no_credit_for_failed_self_or_out_of_scope_use(self):
        uses = [('n', 'office', 'river'), ('m', 'A', 'river'), ('m', 'office', 'coast')]
        self.assertFalse(review(self.catalogue, self.archive, self.checks, uses)['reused'])

    def test_distinct_methods_not_number_of_citations(self):
        uses = [('m', 'office', 'river'), ('m', 'district', 'river')] * 2
        self.assertEqual(review(self.catalogue, self.archive, self.checks, uses)['reused'], {'m'})

    def test_unknown_method(self):
        with self.assertRaises(ValueError):
            review(self.catalogue, self.archive, self.checks, [('other', 'office', 'river')])
