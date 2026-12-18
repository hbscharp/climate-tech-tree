import unittest
from dataclasses import replace

from procurement import Bid, Delivery, Use, award, bond, review
from transition import conversion
from validate import load


class Procurement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.buyers = {'earth.tender-spec', 'earth.delivery-staff', 'earth.independent-review'}
        self.uses = {'old': Use(40000, 40000, refinance=True), 'solar': Use(35000, 30000, False, 3, 1),
                     'waiting': Use(25000, 10000)}
        self.bids = {'mill': Bid(10, .5, True), 'fixed': Bid(11, 0, True), 'unknown': Bid(5, 0, False)}
        self.delivery = Delivery('a1', 'mill', 60, 1.4, 80, True, True, .4)

    def issue(self, **changes):
        args = dict(region={'earth.bond-terms'}, uses=self.uses, principal=100000, rate=.04, years=5)
        return bond(self.catalogue, **(args | changes))

    def tender(self, **changes):
        args = dict(region=self.buyers, bids=self.bids, years=3, minimum_t=80, ceiling_t=100, max_co2e_t=.5)
        return award(self.catalogue, **(args | changes))

    def replay(self, *deliveries):
        return review({'bridge': self.tender()}, {'bridge': deliveries})

    def test_separate_authorities(self):
        self.assertEqual(self.issue(region=set())['blockers'], ['earth.bond-terms'])
        for item in self.buyers:
            self.assertIn(item, self.tender(region=self.buyers - {item})['blockers'])
        self.assertFalse(self.tender()['blockers'])
        self.assertFalse(self.issue()['blockers'])

    def test_one_debt_for_three_uses(self):
        p = self.issue()
        self.assertEqual(p['debt_service'], [4000] * 4 + [104000])
        self.assertEqual((p['refinancing'], p['works'], p['unspent']), (40000, 40000, 20000))
        self.assertEqual((p['new_mw'], p['net_new_mw']), (3, 2))
        self.assertEqual(p['unallocated'], 0)

    def test_refinancing_not_capacity(self):
        p = self.issue(uses={'old': self.uses['old']})
        self.assertEqual((p['new_mw'], p['unallocated']), (0, 60000))
        with self.assertRaises(ValueError):
            replace(self.uses['old'], new_mw=5)

    def test_unused_proceeds_still_owe_interest(self):
        p = self.issue(uses={}, years=1)
        self.assertEqual(p['debt_service'], [104000])
        self.assertEqual(p['unspent'], 100000)

    def test_no_double_allocation_or_unfunded_draw(self):
        with self.assertRaises(ValueError):
            self.issue(principal=99999)
        with self.assertRaises(ValueError):
            Use(100, 101)
        with self.assertRaises(ValueError):
            Use(100, 0, new_mw=1)

    def test_evaluation_uses_published_index_not_hindsight(self):
        self.assertEqual(self.tender()['supplier'], 'mill')
        self.assertNotIn('unknown', self.tender()['evaluated'])
        self.assertEqual(self.tender(reference_index=1.4)['supplier'], 'fixed')
        self.assertEqual(self.replay(self.delivery)['records']['bridge'][0]['price_t'], 12)

    def test_no_qualified_supplier(self):
        p = self.tender(bids={'unknown': self.bids['unknown']})
        self.assertTrue(p['blockers'])
        with self.assertRaises(ValueError):
            review({'bridge': p}, {'bridge': []})

    def test_signature_not_delivery(self):
        p = self.replay()
        self.assertEqual((p['remaining_minimum_t'], p['invoice'], p['accepted_t']), (240, 0, 0))
        self.assertIsNone(p['largest_share'])

    def test_minimum_shifts_demand_risk(self):
        p = self.replay(self.delivery)
        self.assertEqual((p['accepted_t'], p['useful_t'], p['surplus_t']), (80, 60, 20))
        self.assertEqual((p['invoice'], p['accepted_co2e'], p['remaining_minimum_t']), (960, 32, 160))

    def test_rejected_deliveries_not_payable(self):
        for status, change in [('late', dict(on_time=False)), ('quality', dict(quality=False)),
                               ('unverified', dict(co2e_t=None)), ('intensity', dict(co2e_t=.51))]:
            p = self.replay(replace(self.delivery, **change))
            self.assertEqual(p['records']['bridge'][0]['status'], status)
            self.assertEqual((p['invoice'], p['rejected_t'], p['unmet_t']), (0, 80, 60))

    def test_partial_offer_and_ceiling(self):
        p = self.replay(replace(self.delivery, need_t=130, offered_t=70, co2e_t=.5))
        self.assertEqual((p['ordered_t'], p['undelivered_t'], p['unmet_t']), (100, 30, 60))
        self.assertEqual(p['rejected_t'], 0)

    def test_concentration_by_actual_tonnes(self):
        p = review({'a': self.tender(), 'b': self.tender(reference_index=1.4)},
                   {'a': [self.delivery], 'b': [replace(self.delivery, reference='b1', supplier='fixed', offered_t=20)]})
        self.assertEqual(p['largest_share'], .8)
        self.assertEqual(p['invoice'], 1180)

    def test_no_repeated_or_wrong_lot(self):
        with self.assertRaises(ValueError):
            self.replay(self.delivery, self.delivery)
        with self.assertRaises(ValueError):
            self.replay(replace(self.delivery, supplier='fixed'))
        with self.assertRaises(ValueError):
            self.replay(replace(self.delivery, offered_t=81))

    def test_mismatched_horizon(self):
        with self.assertRaises(ValueError):
            review({'a': self.tender(), 'b': self.tender()}, {'a': [], 'b': [self.delivery]})
        with self.assertRaises(ValueError):
            review({'a': self.tender(years=1)}, {'a': [self.delivery, self.delivery]})

    def test_grid_delay_limits_actual_steel(self):
        plant = conversion(self.catalogue, {'earth.replacement-line'}, years=3, orders_t=100,
                           old_last=1, qualified_year=2, grid_year=3, new_capacity_t=100,
                           import_limit_t=0, replacement_fraction=0)
        deliveries = [replace(self.delivery, reference=str(i), need_t=100, index=1, offered_t=r['new_t'])
                      for i, r in enumerate(plant['annual'])]
        p = self.replay(*deliveries)
        self.assertEqual((p['ordered_t'], p['accepted_t'], p['unmet_t']), (300, 100, 200))
        self.assertEqual((p['invoice'], p['accepted_co2e']), (1000, 40))
        self.assertEqual(plant['total']['co2e_t'], 240)

    def test_bad_terms(self):
        for change in [dict(minimum_t=101), dict(reference_index=0), dict(years=1.5)]:
            with self.assertRaises(ValueError):
                self.tender(**change)
        with self.assertRaises(ValueError):
            Bid(2, 1.1, True)
        with self.assertRaises(ValueError):
            replace(self.delivery, co2e_t=float('nan'))
