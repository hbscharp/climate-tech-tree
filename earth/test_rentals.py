import unittest
from dataclasses import replace

from rentals import Application, FollowUp, Period, review, schedule
from tariffs import Household, MeterHour, Tariff, settle
from validate import load


class Rentals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.rental-renovation', 'earth.tenancy-record', 'earth.appeal-rights',
                       'earth.delivery-staff'}
        self.before = Period(800, 200, 500, 100, 30)
        self.app = Application(self.before, 1000, 10000, 3000, 4000, 3000, True, True)
        self.after = Period(920, 100, 250, 50, 5)
        self.result = FollowUp(self.after, True, True)
        self.args = dict(region=self.region, applications={'A': self.app}, priority='A', crews=1,
                         inspections=1, grant_budget=4000, advance_budget=3000)

    def plan(self, **changes):
        return schedule(self.catalogue, **(self.args | changes))

    def audit(self, **changes):
        return review(self.plan(), {'A': replace(self.result, **changes)})

    def test_institutional_gates(self):
        for gate in self.region:
            p = self.plan(region=self.region - {gate})
            self.assertEqual(p, {'blockers': [gate]})
            with self.assertRaises(ValueError):
                review(p, {})

    def test_owner_and_tenant_distinct(self):
        for change, reason in [('owner_approved', 'owner authority'), ('tenant_agreed', 'tenant agreement')]:
            p = self.plan(applications={'A': replace(self.app, **{change: False}), 'B': self.app}, priority='AB')
            self.assertEqual(p['deferred'], {'A': reason})
            self.assertEqual(set(p['selected']), {'B'})

    def test_finance_is_not_interchangeable(self):
        for change, reason in [(dict(grant_budget=3999), 'grant budget'),
                               (dict(advance_budget=2999), 'credit limit'),
                               (dict(applications={'A': replace(self.app, owner_cash=2999)}), 'owner cash')]:
            p = self.plan(**change)
            self.assertEqual(p['deferred']['A'], reason)
            self.assertFalse(p['selected'])

    def test_crew_and_inspection_capacity(self):
        for change, reason in [(dict(crews=0), 'crew'), (dict(inspections=0), 'inspection')]:
            p = self.plan(**change)
            self.assertEqual(p['deferred']['A'], reason)
            self.assertEqual((p['grants_left'], p['credit_left']), (4000, 3000))
            self.assertEqual(review(p, {})['installed'], 0)

    def test_priority_tradeoff(self):
        cold = replace(self.app, before=Period(800, 160, 400, 80, 65))
        results = []
        for priority in ('AB', 'BA'):
            p = self.plan(applications={'A': self.app, 'B': cold}, priority=priority,
                          grant_budget=8000, advance_budget=6000, inspections=2)
            first, second = priority
            self.assertEqual(p['deferred'][second], 'crew')
            row = review(p, {first: self.result})['homes'][first]
            results.append((row['energy_saved_kwh'], row['comfort_hours_gained']))
        self.assertEqual(results, [(250, 25), (150, 60)])

    def test_split_incentive(self):
        p = self.audit()
        row = p['homes']['A']
        self.assertEqual((row['bill_saving'], row['rent_increase'], row['tenant_change']), (100, 120, 20))
        self.assertEqual((row['arrears_before'], row['arrears_after']), (0, 20))
        self.assertEqual((p['energy_saved_kwh'], p['operating_kg_saved'], p['retained']), (250, 50, 1))
        self.assertEqual(row['comfort_hours_gained'], 25)

    def test_limit_is_not_automatic_compliance(self):
        plan = self.plan(rent_cap=50)
        p = review(plan, {'A': self.result})
        self.assertEqual(p['breaches'], {'A'})
        self.assertEqual(p['homes']['A']['excess_rent'], 70)
        self.assertEqual(p['homes']['A']['housing_after'], 1020)
        compliant = replace(self.result, property_after=replace(self.after, rent=850))
        fixed = review(plan, {'A': compliant})
        self.assertFalse(fixed['breaches'])
        self.assertEqual(fixed['homes']['A']['tenant_change'], -50)

    def test_savings_absorbed_by_rent(self):
        p = self.audit(property_after=replace(self.after, rent=900))
        self.assertEqual(p['homes']['A']['tenant_change'], 0)

    def test_follow_original_tenant_after_move(self):
        p = self.audit(stayed=False, moved_to=Period(900, 180, 450, 90, 40))
        self.assertEqual(p['retained'], 0)
        self.assertEqual(p['homes']['A']['tenant_change'], 80)
        self.assertEqual(p['homes']['A']['comfort_hours_gained'], -10)
        self.assertEqual(p['energy_saved_kwh'], 250)

    def test_lost_followup_not_zero(self):
        p = self.audit(stayed=False)
        self.assertEqual(p['unknown'], {'A'})
        for field in ('housing_after', 'tenant_change', 'arrears_after', 'comfort_hours_gained'):
            self.assertIsNone(p['homes']['A'][field])

    def test_sale_repayment_not_a_second_grant(self):
        for sale, expected in [(None, (0, 3000, 0)), (0, (0, 0, 3000)),
                               (2200, (2200, 0, 800)), (3500, (3000, 0, 0))]:
            p = self.audit(sale_cash=sale)
            self.assertEqual((p['recovered'], p['not_yet_due'], p['overdue']), expected)
            self.assertEqual(p['advance'], sum(expected))
            self.assertEqual(p['grant'] + p['advance'] + p['owner_contribution'], self.app.cost)

    def test_failed_installation_still_costs_money(self):
        p = self.audit(passed=False, property_after=Period(800, 210, 525, 105, 40))
        self.assertEqual((p['installed'], p['passed'], p['grant']), (1, 0, 4000))
        self.assertEqual(p['energy_saved_kwh'], -25)
        self.assertEqual(p['homes']['A']['comfort_hours_gained'], -10)

    def test_tariff_bill_replaces_estimate(self):
        region = {'earth.utility-mandate', 'earth.retail-tariff', 'earth.network-costs',
                  'earth.customer-representation', 'earth.independent-review'}
        meter = Household((MeterHour(1),) * 250, 1000)
        p = settle(self.catalogue, region, {'A': meter}, Tariff((.1,) * 250, fixed=20),
                   energy_price=.3, export_price=0, operations=10, maintenance=10)
        a = p['accounts']['A']
        row = self.audit(property_after=replace(self.after, bill=a['bill'], energy_kwh=a['imported_kwh']))
        self.assertEqual(row['homes']['A']['tenant_change'], 40)

    def test_exact_followup_roster(self):
        for results in ({}, {'A': self.result, 'B': self.result}):
            with self.assertRaises(ValueError):
                review(self.plan(), results)

    def test_invalid_inputs(self):
        for args in [dict(priority='AA'), dict(rent_cap=-1), dict(crews=True), dict(inspections=-1)]:
            with self.assertRaises(ValueError):
                self.plan(**args)
        with self.assertRaises(ValueError):
            replace(self.app, grant=8000)
        with self.assertRaises(ValueError):
            replace(self.result, moved_to=self.after)
        with self.assertRaises(ValueError):
            replace(self.after, energy_kwh=float('nan'))
