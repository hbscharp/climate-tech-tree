import unittest
from dataclasses import replace

from finance import Offer, Outcome, commit, settle
from phaseout import Heater, Reading, Remedy, enforce
from validate import load


class Finance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.development-mandate', 'earth.development-capital', 'earth.project-appraisal',
                       'earth.public-finance', 'earth.credit-guarantee'}
        self.loan = Offer('loan', 1000, .1, foreign=True)
        self.guarantee = Offer('guarantee', 1000, .1, foreign=True, share=.8)
        self.outcome = Outcome(True, True, False, 1200)

    def plan(self, offer=None, **changes):
        args = dict(region=self.region, offers={'grid': offer or self.loan}, capital=1000,
                    guarantee_limit=800, private_limit=1000)
        return commit(self.catalogue, **(args | changes))

    def test_shared_and_instrument_specific_gates(self):
        for item in self.region - {'earth.credit-guarantee'}:
            self.assertIn(item, self.plan(region=self.region - {item})['blockers'])
        self.assertFalse(self.plan(region=self.region - {'earth.credit-guarantee'})['blockers'])
        self.assertTrue(self.plan(self.guarantee, region=self.region - {'earth.credit-guarantee'})['blockers'])
        self.assertFalse(self.plan(Offer('grant', 1000), region=self.region -
                                   {'earth.public-finance', 'earth.credit-guarantee'})['blockers'])

    def test_no_partial_commitment(self):
        p = self.plan(offers={'a': self.loan, 'b': Offer('grant', 1)})
        self.assertEqual(p['blockers'], ['public cash'])
        self.assertFalse(p['approved'])
        with self.assertRaises(ValueError):
            settle(p, {})

    def test_guarantee_needs_private_funding_and_authority(self):
        p = self.plan(self.guarantee, private_limit=999, guarantee_limit=799)
        self.assertEqual(p['blockers'], ['private lending', 'guarantee authority'])

    def test_direct_investment_and_grant_not_debt(self):
        p = self.plan(offers={'a': Offer('investment', 600), 'b': Offer('grant', 400)})
        r = settle(p, {'a': Outcome(True, True, False), 'b': Outcome(True, False, False)})
        self.assertEqual((r['investment'], r['grants'], r['closing_cash']), (600, 400, 0))
        self.assertEqual(r['additional'], {'a'})
        self.assertFalse(r['defaults'])

    def test_undrawn_commitment_expires(self):
        r = settle(self.plan(), {'grid': Outcome(False, False, False)})
        self.assertEqual((r['public_loans'], r['closing_cash']), (0, 1000))
        self.assertFalse(r['functioning'])

    def test_local_debt_ignores_foreign_shock(self):
        p = self.plan(replace(self.loan, foreign=False))
        r = settle(p, {'grid': self.outcome}, fx_ratio=1.5)
        self.assertEqual(r['public_repayments'], 1100)
        self.assertEqual(r['closing_cash'], 1100)
        self.assertFalse(r['defaults'])

    def test_maturity(self):
        r = settle(self.plan(years=3), {'grid': self.outcome})
        self.assertEqual(r['projects']['grid']['due'], 1300)
        self.assertEqual(r['public_principal_loss'], 100)

    def test_foreign_public_loan_loss_in_closing_credits(self):
        r = settle(self.plan(), {'grid': self.outcome}, fx_ratio=1.5)
        self.assertEqual(r['projects']['grid']['due'], 1650)
        self.assertEqual(r['public_principal_loss'], 450)
        self.assertEqual(r['closing_cash'], 1200)
        self.assertEqual(r['defaults'], {'grid'})
        self.assertEqual(r['functioning'], {'grid'})

    def test_no_call_until_shortfall(self):
        p = self.plan(self.guarantee)
        self.assertEqual((p['cash_required'], p['exposure']), (0, 800))
        r = settle(p, {'grid': self.outcome})
        self.assertEqual((r['private_loans'], r['payouts'], r['closing_cash']), (1000, 0, 1000))

    def test_share_applies_to_principal_only_and_is_capped(self):
        p = self.plan(self.guarantee)
        r = settle(p, {'grid': self.outcome}, fx_ratio=1.5)
        self.assertEqual((r['calls'], r['private_principal_gap']), (360, 90))
        zero = settle(p, {'grid': Outcome(True, False, False)}, fx_ratio=1.5)
        self.assertEqual(zero['calls'], 800)
        self.assertEqual(zero['projects']['grid']['unpaid_interest'], 150)
        self.assertEqual(zero['private_principal_gap'], 700)

    def test_correlated_calls_share_cash(self):
        p = self.plan(offers=dict.fromkeys('AB', self.guarantee), capital=500,
                      private_limit=2000, guarantee_limit=1600)
        r = settle(p, dict.fromkeys('AB', self.outcome), fx_ratio=1.5)
        self.assertEqual((r['calls'], r['payouts'], r['unpaid_calls']), (720, 500, 220))
        for row in r['projects'].values():
            self.assertEqual((row['payout'], row['unpaid_call']), (250, 110))
        self.assertEqual((r['private_principal_gap'], r['closing_cash']), (400, 0))

    def test_late_repayments_not_available_for_simultaneous_calls(self):
        p = self.plan(offers={'a': self.loan, 'b': self.guarantee})
        r = settle(p, {'a': self.outcome, 'b': Outcome(True, False, False)})
        self.assertEqual((r['payouts'], r['unpaid_calls'], r['closing_cash']), (0, 800, 1100))

    def test_already_viable_project_not_additional(self):
        r = settle(self.plan(), {'grid': replace(self.outcome, without_support=True)})
        self.assertFalse(r['additional'])

    def test_heater_funding_moves_the_queue(self):
        p = self.plan(offers={'A': Offer('grant', 1)})
        old = Heater(2035, 25, True, Reading(6, 6, 7, 1.5))
        new = Heater(2050, 20, False, Reading(6, 6, 2, .4))
        region = {'earth.phaseout-schedule', 'earth.asset-register', 'earth.delivery-staff'}

        def replay(grant):
            orders = {'A': Remedy(new, 1000, 999 + grant, 300), 'B': Remedy(new, 1000, 1000, 300)}
            return enforce(self.catalogue, region, dict.fromkeys('AB', old), orders, year=2050,
                           deadline=2050, rule='retirement', priority='AB', inspections=2, installers=1)

        base, funded = replay(0), replay(p['approved']['A'])
        self.assertEqual((base['completed'], funded['completed']), (('B',), ('A',)))
        self.assertEqual(base['operating_kg'], funded['operating_kg'])
        def observed(key):
            return Outcome(key == 'A', key in funded['completed'], key in base['completed'])

        r = settle(p, {'A': observed('A')}, neighbours={'B': observed('B')})
        self.assertEqual(r['grants'], 1)
        self.assertEqual((r['additional'], r['displaced'], r['net_change']), ({'A'}, {'B'}, 0))

    def test_neighbours_cannot_claim_funding_twice(self):
        for nearby in [{'grid': Outcome(False, False, True)}, {'other': self.outcome}]:
            with self.assertRaises(ValueError):
                settle(self.plan(), {'grid': self.outcome}, neighbours=nearby)

    def test_invalid_terms_and_records(self):
        for changes in [dict(amount=-1), dict(share=1.1), dict(instrument='grant')]:
            with self.assertRaises(ValueError):
                replace(self.guarantee, **changes)
        with self.assertRaises(ValueError):
            self.plan(years=0)
        with self.assertRaises(ValueError):
            settle(self.plan(), {})
        with self.assertRaises(ValueError):
            settle(self.plan(), {'grid': self.outcome}, fx_ratio=0)
        with self.assertRaises(ValueError):
            settle(self.plan(), {'grid': replace(self.outcome, drawn=False)})
