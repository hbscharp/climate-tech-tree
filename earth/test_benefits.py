import unittest
from dataclasses import replace

from benefits import Need, protect
from reliability import GridHour, assess
from validate import load


class Benefits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.service-protection', 'earth.service-needs', 'earth.delivery-staff',
                       'earth.appeal-rights', 'earth.payment-access', 'earth.emergency-supply'}
        self.homes = {'A': Need(100, 0, 1, (1, 1)), 'B': Need(101, 1, 1, (1, 1)),
                      'C': Need(80, 0, 1, (2, 2), medical_kwh=1),
                      'D': Need(60, 0, 1, None, channel='offline')}
        self.args = dict(region=self.region, homes=self.homes, priority='DCAB', prices=(2, 2),
                         emergency_kwh=(0, 0), allowance=4, budget=16, slots=4)

    def run_plan(self, **changes):
        return protect(self.catalogue, **(self.args | changes))

    def test_conditional_capabilities(self):
        for gate in self.region:
            self.assertIn(gate, self.run_plan(region=self.region - {gate}, emergency_kwh=(1, 1))['blockers'])
        self.assertFalse(self.run_plan(region=self.region - {'earth.emergency-supply'})['blockers'])
        self.assertFalse(self.run_plan(region=self.region - {'earth.payment-access'}, allowance=0,
                                       emergency_kwh=(1, 1))['blockers'])

    def test_universal_not_universal_service(self):
        p = self.run_plan()
        self.assertEqual((p['promised'], p['paid'], p['timely']), (16, 16, 16))
        self.assertEqual((p['complete_hours'], p['unmet_kwh'], p['medical_interrupted_hours']), (5, 4, 1))
        self.assertEqual(p['households']['C']['medical']['available'], (True, False))

    def test_targeting_tradeoff(self):
        p = self.run_plan(cutoff=100, supplement=4)
        self.assertEqual((p['paid'], p['unmet_kwh'], p['complete_hours']), (16, 3.5, 4))
        self.assertEqual(p['medical_interrupted_hours'], 0)
        self.assertEqual(p['households']['C']['paid'], 8)

    def test_cutoff_inclusive_and_partial_service_not_complete(self):
        homes = self.run_plan(cutoff=100)['households']
        self.assertEqual(homes['A']['complete_hours'], 2)
        self.assertEqual(homes['B']['status'], 'income')
        self.assertEqual(homes['B']['hours'][0]['bought_kwh'], .5)
        self.assertEqual(homes['B']['complete_hours'], 0)

    def test_offline_household_outside_utility_register(self):
        row = self.run_plan()['households']['D']
        self.assertFalse(row['registered'])
        self.assertEqual((row['paid'], row['cash_left'], row['unmet_kwh']), (4, 4, 2))
        self.assertEqual(row['hours'][0]['supply_gap_before_direct'], 1)
        self.assertEqual(row['hours'][0]['cash_gap_before_direct'], 0)

    def test_offline_route_and_reserved_claim(self):
        p = self.run_plan(offline=False)
        self.assertEqual(p['households']['D']['status'], 'no route')
        self.assertEqual((p['paid'], p['reserved'], p['uncommitted']), (12, 4, 0))
        self.assertEqual(p['complete_hours'], 5)

    def test_staff_capacity_and_administration(self):
        p = self.run_plan(slots=2, case_cost=1, budget=19)
        self.assertEqual(p['households']['A']['status'], 'queue')
        self.assertEqual((p['administration'], p['paid'], p['reserved'], p['uncommitted']), (2, 8, 8, 1))

    def test_no_unfunded_promise(self):
        self.assertEqual(self.run_plan(case_cost=1), dict(blockers=['budget'], required=20))

    def test_payment_cannot_repair_prior_hour(self):
        self.homes['A'] = replace(self.homes['A'], payment_hour=1)
        p = self.run_plan()
        a = p['households']['A']
        self.assertEqual((p['timely'], p['paid'], a['cash_left']), (12, 16, 2))
        self.assertEqual((a['status'], a['complete_hours']), ('late', 1))
        self.assertEqual(a['hours'][0]['cash_gap_before_direct'], 1)

    def test_pending_at_window_end(self):
        for hour in (None, 2):
            self.homes['C'] = replace(self.homes['C'], payment_hour=hour)
            p = self.run_plan()
            self.assertEqual(p['reserved'], 4)
            self.assertEqual(p['households']['C']['medical']['longest_h'], 2)

    def test_direct_service_bypasses_income_and_registration(self):
        p = self.run_plan(cutoff=100, supplement=4, emergency_kwh=(1, 1))
        self.assertEqual((p['direct_kwh'], p['complete_hours'], p['unmet_kwh']), (2, 6, 1.5))
        self.assertEqual(p['households']['D']['complete_hours'], 2)
        other = self.run_plan(cutoff=100, supplement=4, emergency_kwh=(1, 1), priority='BCAD')
        self.assertEqual(other['households']['B']['complete_hours'], 2)
        self.assertEqual(other['households']['D']['complete_hours'], 0)
        self.assertEqual(other['direct_kwh'], 2)

    def test_unreachable_and_unused_supply(self):
        self.homes['D'] = replace(self.homes['D'], reachable=False)
        p = self.run_plan(emergency_kwh=(1, 1))
        self.assertEqual(p['unused_emergency_kwh'], (1, 0))
        self.assertEqual(p['households']['D']['unmet_kwh'], 2)
        self.assertEqual(p['medical_interrupted_hours'], 0)
        self.assertEqual(p['households']['C']['complete_hours'], 1)

    def test_price_shock(self):
        p = self.run_plan(prices=(4, 4))
        self.assertEqual(p['households']['A']['complete_hours'], 1)
        self.assertEqual(p['households']['C']['complete_hours'], 0)
        self.assertEqual(p['households']['C']['medical']['available'], (True, False))

    def test_power_outage_from_grid_dispatch(self):
        hours = [GridHour(0, {'home': 1}, live, surplus_kw=1, corridor_kw=1) for live in (False, True)]
        grid = assess(self.catalogue, set(), {'earth.transfer-capacity'}, hours, priority=['home'])
        limits = tuple(row['import_kwh'] for row in grid['hours'])
        self.homes['A'] = replace(self.homes['A'], grid_kwh=limits)
        a = self.run_plan()['households']['A']
        self.assertEqual((a['paid'], a['cash_left'], a['complete_hours']), (4, 2, 1))
        self.assertEqual(a['hours'][0]['supply_gap_before_direct'], 1)

    def test_invalid_boundaries(self):
        for change in [dict(priority='AABC'), dict(prices=(1,)), dict(emergency_kwh=(0,)),
                       dict(prices=(2, 0)), dict(slots=-1), dict(cutoff=-1), dict(budget=float('nan'))]:
            with self.assertRaises(ValueError):
                self.run_plan(**change)
        with self.assertRaises(ValueError):
            replace(self.homes['A'], payment_hour=-1)
        with self.assertRaises(ValueError):
            replace(self.homes['A'], grid_kwh=(-1, 0))
