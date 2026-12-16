import unittest
from dataclasses import replace

from access import Leg, Visit, audit_day
from cooling import CoolingHour, temperatures
from food import Order, Portion, access, harvest, redistribute, rotate
from freight import Run
from test_cooling import COLD_ROOM
from validate import load
from vehicles import DepotHour, RoadPack, run_depot


class FoodTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.foods = {'staple': Portion(2, 100, 40, 20), 'pulse': Portion(2, 20, 60, 30),
                      'greens': Portion(1, 5, 5, 50), 'substitute': Portion(3, 20, 60, 10)}
        self.stock = dict.fromkeys(self.foods, 20)
        self.order = Order(10, {'staple': 1, 'pulse': 1, 'greens': 1}, {}, 60, 0, 1, True)

    def chain(self, **changes):
        args = dict(site={'earth.store-capacity'}, harvested_kg=1000000, seed_kg=0, feed_kg=0,
                    fuel_kg=0, exports_kg=0, storage_loss=.2, deposit_kg=0, distribution_loss=.1)
        return harvest(self.catalogue, **(args | changes))

    def test_stage_3e_harvest(self):
        baseline = self.chain()
        self.assertEqual((baseline['storage_loss_kg'], baseline['distribution_loss_kg']), (200000, 80000))
        self.assertEqual(baseline['delivered_kg'], 720000)
        self.assertEqual(self.chain(storage_loss=.1)['delivered_kg'], 810000)
        self.assertEqual(self.chain(harvested_kg=1125000)['delivered_kg'], 810000)

    def test_seed_and_reserve_separate(self):
        row = self.chain(harvested_kg=150, seed_kg=20, feed_kg=15, fuel_kg=5, exports_kg=10, deposit_kg=20)
        self.assertEqual(sum(row.values()), 150)
        self.assertEqual(row['delivered_kg'], 54)
        first = rotate({}, day=1, request_kg=30, route_kg=30, authorised=True,
                       deposit_kg=row['deposit_kg'], expiry=5)
        self.assertEqual(first['released_kg'], 0)
        second = rotate(first['closing_kg'], day=2, request_kg=30, route_kg=30, authorised=True)
        self.assertEqual((second['released_kg'], second['unmet_kg']), (20, 10))
        self.assertEqual(second['closing_kg'], {})

    def test_invalid_harvest(self):
        for change in [dict(site=set()), dict(seed_kg=1000001), dict(deposit_kg=800001),
                       dict(distribution_loss=1.1), dict(storage_loss=-.1)]:
            with self.assertRaises(ValueError):
                self.chain(**change)

    def donation(self, **changes):
        def run(power, arrival=360):
            log = temperatures(self.catalogue, {'earth.cold-equipment'}, 'earth.cold-chain', COLD_ROOM,
                               [CoolingHour(32, power)] * 6, opening_c=4)
            return Run(10, arrival, 50, 50, tuple(log))

        manifest = {'cold': run(1), 'outage': run(0), 'late': run(1, 375), 'parked': run(1)}
        packs = {k: RoadPack(100, 0 if k == 'parked' else 100, 50, .9) for k in manifest}
        wave = DepotHour(trips=dict.fromkeys(packs, 90))
        departure = run_depot(self.catalogue, set(), packs, [wave])['hours'][0]
        args = dict(site={'earth.surplus-inspection'}, manifest=manifest, departure=departure,
                    surplus_kg=50, rejected_kg=5, unit_kg=1, deadline=360, chilled=True)
        return redistribute(self.catalogue, **(args | changes))

    def test_only_verified_timely_surplus(self):
        row = self.donation()
        self.assertEqual(row, dict(donated_kg=10, held_kg=20, rejected_kg=5, unassigned_kg=15))
        self.assertEqual(sum(row.values()), 50)
        self.assertEqual(self.donation(chilled=False)['donated_kg'], 20)

    def test_donation_restores_missing_menu_item(self):
        # One kg per illustrative household portion; only accepted loads enter the pantry.
        received = self.donation()['donated_kg']
        pantry = self.stock | {'greens': received}
        free = self.foods | {'greens': replace(self.foods['greens'], price=0)}
        row = access(free, pantry, {'recipient': replace(self.order, cash=50)})
        self.assertEqual(row['households']['recipient']['adequate_days'], 10)
        self.assertEqual(row['remaining']['greens'], 0)

    def test_rejected_surplus_cannot_ship(self):
        for change in [dict(rejected_kg=11), dict(site=set())]:
            with self.assertRaises(ValueError):
                self.donation(**change)

    def test_rotate_first_expiring_and_close_route(self):
        lots = {10: 40, 2: 10, 5: 30}
        for route, allowed in [(0, True), (60, False)]:
            row = rotate(lots, day=2, request_kg=60, route_kg=route, authorised=allowed)
            self.assertEqual((row['released_kg'], row['expired_kg']), (0, 10))
            self.assertEqual(row['closing_kg'], {5: 30, 10: 40})
        open_route = rotate(lots, day=2, request_kg=60, route_kg=45, authorised=True)
        self.assertEqual(open_route['closing_kg'], {10: 25})
        self.assertEqual(open_route['unmet_kg'], 15)
        self.assertEqual(lots, {10: 40, 2: 10, 5: 30})
        with self.assertRaises(ValueError):
            rotate(lots, day=2, request_kg=10, route_kg=10, authorised=True, deposit_kg=5, expiry=2)

    def district(self, stock=None, **changes):
        return access(self.foods, self.stock if stock is None else stock,
                      {'higher': self.order, 'lower': replace(self.order, **({'cash': 30} | changes))})

    def test_enough_baskets_but_unequal_access(self):
        row = self.district()
        self.assertEqual([r['adequate_days'] for r in row['households'].values()], [10, 5])
        self.assertEqual(row['remaining']['greens'], 5)
        funded = self.district(support=30)
        self.assertEqual(funded['households']['lower']['adequate_days'], 10)
        self.assertEqual(funded['households']['lower']['support_used'], 30)
        self.assertEqual(funded['remaining']['greens'], 0)
        self.assertEqual(self.stock['greens'], 20)

    def test_cash_cannot_reopen_return_route(self):
        legs = {'out': Leg('home', 'shop', 500, 510, 1, 1, .2),
                'back': Leg('shop', 'home', 550, 560, 1, 1, .2)}
        visit = Visit('home', 'shop', 510, 540, 5, ((('out',), ('back',)),))
        for seats in (0, 1):
            route = legs | {'back': replace(legs['back'], seats=seats)}
            audit = audit_day(self.catalogue, set(), route, {'lower': visit})
            row = self.district(support=30, reachable='lower' in audit['booked'])['households']['lower']
            self.assertEqual((row['adequate_days'], row['support_used']), (10 * seats, 30 * seats))

    def test_shared_stock_and_preparation_cost(self):
        limited = self.district(stock=self.stock | {'pulse': 12}, support=30)
        self.assertEqual(limited['households']['lower']['adequate_days'], 2)
        self.assertEqual(limited['remaining']['pulse'], 0)
        poor = self.district(cash=3, support=100)['households']['lower']
        self.assertEqual((poor['adequate_days'], poor['support_used'], poor['cash_spent']), (3, 15, 3))

    def test_staple_release_cannot_replace_missing_pulses(self):
        released = rotate({10: 20}, day=1, request_kg=20, route_kg=20, authorised=True)
        stock = self.stock | {'staple': released['released_kg'], 'pulse': 0}
        order = replace(self.order, basket={'staple': 1})  # Stipulate one kg per staple portion.
        result = access(self.foods, stock, {'town': order})['households']['town']
        self.assertEqual((result['purchased_days'], result['adequate_days']), (10, 0))
        self.assertEqual(result['daily_scores']['energy'], 100)

    def test_substitution_and_kitchen_waste(self):
        def compare(greens, waste):
            order = replace(self.order, cash=100, basket={'staple': 1, 'substitute': 1, 'greens': greens},
                            waste={'greens': waste})
            return access(self.foods, self.stock, {'town': order})
        equal = compare(1, 0)['households']['town']
        self.assertEqual(equal['daily_scores'], dict(energy=125, protein=105, micronutrient=80))
        self.assertEqual(equal['adequate_days'], 0)
        self.assertEqual(compare(2, 0)['households']['town']['adequate_days'], 10)
        wasted = compare(2, 1)
        self.assertEqual(wasted['households']['town']['adequate_days'], 0)
        self.assertEqual(wasted['households']['town']['waste_portions'], {'greens': 10})
        self.assertEqual(wasted['remaining']['greens'], 0)

    def test_invalid_orders(self):
        for changes in [dict(basket={}), dict(basket={'unknown': 1}), dict(waste={'pulse': 2}),
                        dict(cash=-1), dict(reachable=1), dict(days=1.5)]:
            with self.assertRaises(ValueError):
                self.district(**changes)
