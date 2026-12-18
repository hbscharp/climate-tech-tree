import unittest
from dataclasses import replace
from math import fsum

from levy import Home, Work, package
from validate import load


class Levy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.carbon-charge', 'earth.fiscal-office', 'earth.inventory-evidence',
                       'earth.appeal-rights', 'earth.payment-access'}
        self.homes = {i: Home(7 if i < 40 else 2, 400, True) for i in range(100)}
        self.orders = {i: Work(2, 1000, 600, 250) for i in range(40)}

    def plan(self, **changes):
        args = dict(region=self.region, homes=self.homes, orders=self.orders, slots=20, rate=50)
        return package(self.catalogue, **(args | changes))

    def reconcile(self, p):
        self.assertAlmostEqual(p['receipts'] + p['outside'],
                               p['grants'] + p['distributed'] + p['reserved'] + p['surplus'])
        spending = fsum(a['spending_change'] for a in p['accounts'].values())
        self.assertAlmostEqual(spending + p['outside'] - p['surplus'] - p['reserved'], p['resource_cost'])

    def test_gates(self):
        for item in self.region:
            result = self.plan(region=self.region - {item})
            self.assertIn(item, result['blockers'])
            self.assertNotIn('completed', result)

    def test_charge_alone_does_not_cut_tonnes(self):
        for rate in (0, 50):
            p = self.plan(rate=rate, slots=0)
            self.assertEqual(p['tonnes'], 400)
            self.assertEqual(p['receipts'], rate * 400)
            self.assertEqual(p['dividend'], rate * 4)
            self.assertEqual(p['resource_cost'], 0)
            self.reconcile(p)

    def test_recompute_tax_base(self):
        p = self.plan()
        self.assertEqual(p['completed'], tuple(range(20)))
        self.assertEqual(p['deferred'][20], 'crew')
        self.assertEqual((p['tonnes'], p['receipts'], p['grants'], p['dividend']), (300, 15000, 12000, 30))
        self.assertEqual(p['resource_cost'], 15000)
        self.reconcile(p)

    def test_household_incidence(self):
        for options, expected in [({'slots': 0}, (150, 150, -100)), ({}, (220, 320, 70)),
                                  ({'dividend': 200, 'outside_limit': 17000}, (50, 150, -100))]:
            accounts = self.plan(**options)['accounts']
            self.assertEqual(tuple(accounts[k]['spending_change'] for k in (0, 20, 40)), expected)

    def test_unfunded_promise_is_not_delivery(self):
        self.assertEqual(self.plan(dividend=200, outside_limit=16999),
                         dict(blockers=['outside funding'], required_outside=17000))

    def test_outside_funding_not_an_extra_resource_cost(self):
        p = self.plan(dividend=200, outside_limit=30000)
        self.assertEqual((p['outside'], p['resource_cost']), (17000, 15000))
        self.assertEqual(p['completed'], self.plan()['completed'])
        self.reconcile(p)

    def test_grants_alone_can_exhaust_receipts(self):
        self.assertEqual(self.plan(slots=40)['required_outside'], 14000)
        p = self.plan(slots=40, outside_limit=14000)
        self.assertEqual(p['dividend'], 0)
        self.reconcile(p)

    def test_skipped_orders_do_not_consume_slots(self):
        self.homes[0] = replace(self.homes[0], authorised=False)
        self.homes[1] = replace(self.homes[1], cash=399)
        p = self.plan()
        self.assertEqual((p['deferred'][0], p['deferred'][1]), ('authority', 'upfront cash'))
        self.assertEqual(p['completed'], tuple(range(2, 22)))

    def test_future_dividend_cannot_finance_work(self):
        for i in range(30):
            self.homes[i] = replace(self.homes[i], cash=399)
        p = self.plan()
        self.assertEqual((len(p['completed']), p['tonnes'], p['dividend']), (10, 350, 115))
        self.reconcile(p)

    def test_exemption_and_nonpayment_are_different(self):
        self.homes[0] = replace(self.homes[0], covered=0)
        self.homes[1] = replace(self.homes[1], collection=.5)
        p = self.plan()
        self.assertEqual((p['tonnes'], p['covered_tonnes'], p['assessed'], p['receipts']),
                         (300, 298, 14900, 14850))
        self.assertEqual(p['accounts'][1]['arrears'], 50)
        self.reconcile(p)

    def test_offline_and_undelivered(self):
        self.homes[0] = replace(self.homes[0], channel='offline')
        self.homes[1] = replace(self.homes[1], channel=None)
        p = self.plan()
        self.assertEqual((p['distributed'], p['reserved']), (2970, 30))
        self.assertEqual(p['accounts'][0]['received'], 30)
        self.assertEqual(p['accounts'][1]['spending_change'], 250)
        self.reconcile(p)

    def test_fixed_dividend_surplus(self):
        p = self.plan(dividend=10)
        self.assertEqual(p['surplus'], 2000)
        self.reconcile(p)

    def test_invalid_boundary(self):
        for args in [dict(slots=-1), dict(orders={100: self.orders[0]}), dict(rate=float('nan')),
                     dict(homes={}, orders={}), dict(dividend=-1)]:
            with self.assertRaises(ValueError):
                self.plan(**args)
        with self.assertRaises(ValueError):
            replace(self.orders[0], grant=1001)
        with self.assertRaises(ValueError):
            replace(self.homes[0], covered=1.1)
