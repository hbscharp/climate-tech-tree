import unittest
from dataclasses import replace

from connectivity import Census, follow_up
from conservation import Holding, curate, decide
from validate import load


class ConservationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.lots = {'a': Holding('north', 'valley', 'seed', True, True, 10, 1),
                     'b': Holding('south', 'valley', 'seed', True, True, 10, 1),
                     'c': Holding('island', 'valley', 'living', True, True, 10, 1),
                     'd': Holding('north', 'upland', 'seed', True, True, 10, 1)}
        self.available = {'region': {'earth.curators'},
                          'site': {k: {'earth.conservation-collection'} for k in self.lots}}
        self.review = {'region': {'earth.independent-review', 'earth.species-review'},
                       'site': {'earth.habitat-baseline'}}

    def coverage(self, order='abcd', **changes):
        args = dict(funds=30, curator_days=3, seed_storable=True)
        return curate(self.catalogue, self.available, {'north', 'south', 'island'},
                      {k: self.lots[k] for k in order}, **(args | changes))

    def decision(self, **changes):
        args = dict(requested=True, origin_agreed=True, recipient_agreed=True,
                    risk_cleared=True, monitoring_funded=True)
        return decide(self.catalogue, self.review, **(args | changes))

    def test_coverage_or_backup(self):
        broad, secure = self.coverage(), self.coverage('abdc')
        self.assertEqual(broad['represented'], {'north', 'south', 'island'})
        self.assertFalse(broad['backed_up'])
        self.assertEqual(secure['backed_up'], {'north'})
        self.assertEqual(secure['unconfirmed'], {'island'})
        self.assertEqual((secure['funds'], secure['curator_days']), (0, 0))

    def test_shared_failure_group_is_not_redundancy(self):
        self.lots['d'] = replace(self.lots['d'], failure_group='valley')
        result = self.coverage('ad')
        self.assertEqual(result['represented'], {'north'})
        self.assertFalse(result['backed_up'])

    def test_living_collection_when_seeds_unsuitable(self):
        result = self.coverage(seed_storable=False)
        self.assertEqual(result['represented'], {'island'})
        self.assertEqual(result['funds'], 20)

    def test_unknown_and_failed_viability_are_distinct(self):
        self.lots['a'] = replace(self.lots['a'], viable=None)
        self.lots['b'] = replace(self.lots['b'], viable=False)
        result = self.coverage()
        self.assertEqual(result['status']['a'], 'untested')
        self.assertEqual(result['status']['b'], 'not viable')
        self.assertEqual(result['unconfirmed'], {'north', 'south'})
        self.assertEqual(result['funds'], 0)

    def test_consent_and_collection_must_be_local(self):
        self.lots['a'] = replace(self.lots['a'], consent=False)
        self.available['site']['b'].clear()
        self.available['region'].add('earth.conservation-collection')
        result = self.coverage('abc')
        self.assertEqual(result['represented'], {'island'})
        self.assertEqual(result['curator_days'], 2)

    def test_staff_time_and_funding_are_separate(self):
        for limits in [dict(funds=19), dict(curator_days=1)]:
            self.assertEqual(self.coverage(**limits)['represented'], {'north'})
        self.available['region'].clear()
        self.assertFalse(self.coverage()['represented'])

    def test_declining_is_not_a_failed_application(self):
        self.review.clear()
        self.assertEqual(self.decision(requested=False, risk_cleared=None), dict(decision='declined', blockers=[]))

    def test_scoped_review_and_recipient_baseline(self):
        for scope, keys in self.review.items():
            for key in keys.copy():
                keys.remove(key)
                self.assertIn(key, self.decision()['blockers'])
                keys.add(key)

    def test_positive_findings_required_individually(self):
        for finding in ('origin_agreed', 'recipient_agreed', 'risk_cleared', 'monitoring_funded'):
            for value in (False, None):
                self.assertEqual(self.decision(**{finding: value})['decision'], 'deferred')

    def test_representation_and_eligibility_do_not_prove_wild_recruitment(self):
        self.assertEqual(len(self.coverage()['represented']), 3)
        self.assertEqual(self.decision()['decision'], 'eligible')
        wild = follow_up([Census(2030, None, True, 0, None, None),
                          Census(2035, None, True, None, None, None)])
        self.assertEqual(wild['recruitment'], (False, None))

    def test_invalid_records(self):
        for change in (dict(origin=''), dict(method='other'), dict(consent=1), dict(curator_days=0)):
            with self.assertRaises(ValueError):
                replace(self.lots['a'], **change)
        with self.assertRaises(ValueError):
            self.coverage(funds=float('nan'))
        with self.assertRaises(ValueError):
            self.decision(risk_cleared='pending')
        self.lots['a'] = replace(self.lots['a'], origin='unlisted')
        with self.assertRaises(ValueError):
            self.coverage()
