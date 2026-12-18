import unittest
from dataclasses import replace
from datetime import date

from allowances import Allocation, Trade, settle
from emissions import Source
from levy import Home, Work, package
from validate import load


class Allowances(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.emissions-cap', 'earth.inventory-evidence', 'earth.registry-custody',
                       'earth.surrender-mandate', 'earth.independent-review'}
        self.heat = Source('heat', 'north', 'CO2', 300, {'north': 1})
        self.plant = Source('plant', 'north', 'CO2', 600, {'south': 1})
        self.awards = {'heat': Allocation(free=400), 'plant': Allocation(auctioned=600)}
        self.sale = Trade('A', 'heat', 'plant', 100, 40)

    def close(self, heat=300, plant=600, year=2035, **changes):
        options = dict(region=self.region, sources=[replace(self.heat, tonnes=heat),
                                                    replace(self.plant, tonnes=plant)],
                       allocations=self.awards, year=year, vintage=date(year, 12, 31),
                       cap=1000, auction_price=30)
        p = settle(self.catalogue, **(options | changes))
        if not p['blockers']:
            self.assertEqual(p['opening'] + p['issued'],
                             p['surrendered'] + p['retired'] + p['bank'] + p['expired'])
            self.assertAlmostEqual(sum(a['cash_cost'] for a in p['accounts'].values()), p['auction_revenue'])
        return p

    def test_registry_gates(self):
        for key in self.region:
            self.assertEqual(self.close(region=self.region - {key}), {'blockers': [key]})

    def test_use_renovated_tonnes_once(self):
        region = {'earth.carbon-charge', 'earth.inventory-evidence', 'earth.appeal-rights',
                  'earth.payment-access', 'earth.fiscal-office'}
        homes = {i: Home(7 if i < 40 else 2, 400, True) for i in range(100)}
        orders = {i: Work(2, 1000, 600, 250) for i in range(40)}
        work = package(self.catalogue, region, homes, orders, slots=20, rate=50)
        before = self.close(heat=400)
        after = self.close(heat=work['tonnes'], plant=700, trades=[self.sale])
        self.assertEqual(after['tonnes'], before['tonnes'])
        self.assertEqual(after['inventory']['territorial_t']['north', 'CO2'], 1000)
        self.assertEqual(after['inventory']['consumption_t']['south', 'CO2'], 700)

    def test_trade_does_not_force_emissions(self):
        p = self.close(trades=[self.sale])
        self.assertEqual(p['tonnes'], 900)
        self.assertEqual(p['accounts']['plant']['bank'], 100)
        self.assertEqual(p['accounts']['heat']['cash_cost'], -4000)
        self.assertEqual(p['accounts']['plant']['cash_cost'], 22000)
        self.assertEqual(p['auction_revenue'], 18000)

    def test_bank_can_support_later_emissions_above_issuance(self):
        first = self.close()
        second = self.close(year=2036, previous=first, plant=800, trades=[replace(self.sale, units=200)])
        self.assertEqual((first['bank'], second['opening'], second['bank']), (100, 100, 0))
        self.assertEqual((second['tonnes'], second['shortfall']), (1100, 0))
        self.assertEqual(first['tonnes'] + second['tonnes'], 2000)
        self.assertEqual(first['accounts']['heat']['bank'], 100)

    def test_retirement_not_a_removal(self):
        self.awards['heat'] = Allocation(free=400, retire=100)
        p = self.close()
        self.assertEqual((p['retired'], p['bank'], p['tonnes']), (100, 0, 900))
        self.assertEqual(p['inventory']['removed_t'], {})
        with self.assertRaises(ValueError):
            self.close(trades=[self.sale])

    def test_expiry_distinct_from_retirement(self):
        p = self.close(banking=False)
        self.assertEqual((p['expired'], p['bank'], p['retired']), (100, 0, 0))

    def test_account_breach_despite_aggregate_balance(self):
        first = self.close(plant=700)
        self.assertEqual((first['tonnes'], first['shortfall'], first['bank']), (1000, 100, 100))
        second = self.close(year=2036, previous=first, trades=[self.sale])
        self.assertEqual(second['accounts']['plant']['overdue'], 100)
        self.assertEqual((second['tonnes'], second['surrendered'], second['shortfall']), (900, 1000, 0))

    def test_reduce_next_issuance_without_confiscating_bank(self):
        first = self.close()
        self.awards['heat'] = Allocation(free=300)
        second = self.close(year=2036, previous=first, cap=900, plant=700, trades=[self.sale])
        self.assertEqual((second['issued'], second['tonnes'], second['shortfall']), (900, 1000, 0))

    def test_new_awards_share_one_limit(self):
        with self.assertRaises(ValueError):
            self.close(cap=999)
        self.assertEqual(self.close(cap=1050)['unissued'], 50)

    def test_free_allocation_changes_cash_not_mass(self):
        self.awards['plant'] = Allocation(free=600)
        p = self.close()
        self.assertEqual((p['auction_revenue'], p['tonnes']), (0, 900))

    def test_bad_transfers(self):
        for trades in [[self.sale, self.sale], [replace(self.sale, buyer='other')],
                       [replace(self.sale, units=401)], [self.sale, replace(self.sale, reference='B', units=301)]]:
            with self.assertRaises(ValueError):
                self.close(trades=trades)

    def test_bad_sources(self):
        for source in [replace(self.heat, tonnes=None), replace(self.heat, verified_removal=True),
                       replace(self.heat, gas='CH4'), replace(self.heat, region='south'),
                       replace(self.heat, tonnes=1.25), self.plant]:
            with self.assertRaises(ValueError):
                self.close(sources=[source, self.plant])
        with self.assertRaises(ValueError):
            self.close(sources=[self.heat])

    def test_no_skipped_year_or_changed_boundary(self):
        first = self.close()
        for change in [dict(year=2037), dict(year=2036, sources=[replace(s, region='west')
                                                                  for s in (self.heat, self.plant)])]:
            with self.assertRaises(ValueError):
                self.close(previous=first, **change)

    def test_invalid_amounts(self):
        for n in [-1, 1.5, True]:
            with self.assertRaises(ValueError):
                Allocation(free=n)
        with self.assertRaises(ValueError):
            replace(self.sale, price=-1)
        with self.assertRaises(ValueError):
            self.close(auction_price=float('nan'))
