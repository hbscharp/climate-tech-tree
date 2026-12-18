import unittest
from dataclasses import replace
from math import fsum

from ownership import Participant, distribute, form
from pilot import transfer_hour
from tariffs import Household, MeterHour, Tariff, settle
from validate import load


class Ownership(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.review = {'earth.ownership-register', 'earth.ownership-advice'}
        self.region = self.review | {'earth.community-finance', 'earth.community-governance'}
        self.homes = {'A': Participant('household', 900, 750), 'B': Participant('household', 300, 250),
                      'C': Participant('household', 60, 100), 'D': Participant('household', 0)}
        self.residents = {k: replace(p, request=0) for k, p in self.homes.items()}
        self.private = self.residents | {'firm': Participant('external', 1200, 1000)}

    def project(self, **changes):
        args = dict(region=self.region, participants=self.homes, capital=1000, minimum=100)
        return form(self.catalogue, **(args | changes))

    def pay(self, plan=None, **changes):
        args = dict(delivered_kwh=125, price_kwh=2, operating_cost=50, reserve_target=40)
        p = distribute(self.project() if plan is None else plan, **(args | changes))
        self.assertAlmostEqual(p['local_income'] + p['external_income'], p['distributable'])
        self.assertAlmostEqual(fsum(a['received'] for a in p['accounts'].values()), p['distributable'])
        return p

    def test_cooperative_terms_not_required_for_private_capital(self):
        for item in self.region:
            self.assertIn(item, self.project(region=self.region - {item})['blockers'])
        self.assertFalse(self.project(region=self.review, participants=self.private)['blockers'])

    def test_excluded_applicant_distinct_from_non_applicant(self):
        p = self.project()
        self.assertEqual(p['members'], {'A', 'B'})
        self.assertEqual(p['excluded'], {'C': 'cash'})
        self.assertEqual(p['shares']['A'], .75)
        for reason, change in [('minimum', dict(request=50)), ('eligibility', dict(eligible=False))]:
            self.homes['C'] = replace(self.homes['C'], **change)
            self.assertEqual(self.project()['excluded']['C'], reason)

    def test_cooperative_income_not_universal(self):
        p = self.pay()
        self.assertEqual((p['sales'], p['reserved'], p['household_income']), (250, 40, 160))
        self.assertEqual([a['received'] for a in p['accounts'].values()], [120, 40, 0, 0])

    def test_standing_fund_reaches_nonmembers(self):
        p = self.pay(self.project(participants=self.private), benefit_share=.25)
        self.assertEqual((p['local_income'], p['external_income']), (40, 120))
        self.assertEqual(p['accounts']['D']['received'], 10)
        self.assertEqual(p['accounts']['firm']['benefit'], 0)

    def test_municipal_income_not_a_household_payment(self):
        plan = self.project(participants=self.residents | {'town': Participant('municipality', 1000, 1000)})
        p = self.pay(plan)
        self.assertEqual((p['local_income'], p['municipal'], p['household_income']), (160, 160, 0))

    def test_mixed_ownership(self):
        people = self.residents | {'A': Participant('household', 500, 500),
                                   'town': Participant('municipality', 250, 250),
                                   'firm': Participant('external', 250, 250)}
        p = self.pay(self.project(participants=people))
        self.assertEqual((p['household_income'], p['municipal'], p['external_income']), (80, 40, 40))

    def test_vote_not_weighted_by_equity(self):
        p = self.pay(benefit_share=.25, ballots={'A': False, 'B': True, 'C': True, 'D': True})
        self.assertTrue(p['approved'])
        self.assertEqual([a['received'] for a in p['accounts'].values()], [100, 40, 10, 10])
        self.assertTrue(p['accounts']['C']['vote_right'])

    def test_tie_or_abstention_not_a_majority(self):
        for vote in (False, None):
            p = self.pay(benefit_share=.25, ballots={'A': True, 'B': vote})
            self.assertFalse(p['approved'])
            self.assertEqual(p['fund'], 0)
            self.assertFalse(p['accounts']['C']['vote_right'])

    def test_overruns_follow_capital_not_votes(self):
        plan = self.project(overrun=200)
        self.assertEqual(plan['calls'], {'A': 150, 'B': 50, 'C': 0, 'D': 0})
        self.assertEqual(self.pay(plan)['distributable'], 160)

    def test_unfunded_call_blocks_distribution(self):
        self.homes['B'] = replace(self.homes['B'], cash=275)
        plan = self.project(overrun=200)
        self.assertEqual(plan['shortfalls'], {'B': 25})
        with self.assertRaises(ValueError):
            self.pay(plan)

    def test_no_silent_backstop_or_dilution(self):
        self.assertEqual(self.project(capital=1200)['capital_gap'], 200)
        self.assertEqual(self.project(capital=900)['blockers'], ['oversubscribed'])

    def test_maintenance_before_benefits(self):
        p = self.pay(delivered_kwh=40, benefit_share=1)
        self.assertEqual((p['reserved'], p['reserve_gap'], p['distributable']), (30, 10, 0))

    def test_network_limits_and_missing_connection(self):
        for available, sales in [({'earth.transfer-capacity'}, 250), (set(), 0)]:
            grid = transfer_hour(self.catalogue, available, surplus_kw=150, corridor_kw=125,
                                 demand_kw=150, loss_fraction=0)
            p = self.pay(delivered_kwh=grid['received_kwh'])
            self.assertEqual(p['sales'], sales)
            if not sales:
                self.assertEqual((p['operating_gap'], p['reserve_gap'], p['local_income']), (50, 40, 0))

    def test_dividend_does_not_change_tariff_or_restore_service(self):
        region = {'earth.utility-mandate', 'earth.retail-tariff', 'earth.network-costs',
                  'earth.customer-representation', 'earth.independent-review'}
        homes = dict.fromkeys(self.homes, Household((MeterHour(2),), 10))
        homes['C'] = Household((MeterHour(0, unserved=2, online=False),), 0)
        bills = settle(self.catalogue, region, homes, Tariff((1,), fixed=4), energy_price=1,
                       export_price=0, operations=10, maintenance=6)['accounts']
        p = self.pay(benefit_share=.25, tariff_accounts=bills)
        row = p['accounts']['C']
        self.assertEqual((row['bill'], row['bill_less_income']), (4, -6))
        self.assertEqual((row['outage_hours'], row['unserved_kwh']), (1, 2))
        self.assertEqual(bills['C']['arrears'], 4)

    def test_invalid_population_and_ballots(self):
        with self.assertRaises(ValueError):
            self.pay(ballots={'unknown': True})
        with self.assertRaises(ValueError):
            self.pay(ballots={'A': 1})
        with self.assertRaises(ValueError):
            self.pay(tariff_accounts={})
        with self.assertRaises(ValueError):
            self.project(participants={'firm': self.private['firm']})

    def test_invalid_amounts(self):
        for changes in [dict(delivered_kwh=-1), dict(benefit_share=1.1), dict(price_kwh=float('nan'))]:
            with self.assertRaises(ValueError):
                self.pay(**changes)
        with self.assertRaises(ValueError):
            self.project(capital=0)
