import unittest

from flexibility import Battery, aggregate_hour, hydrogen_balance, reschedule, thermal_hour
from storage import Hour, Store, dispatch_hours
from validate import load


class FlexibilityTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.store = Store('earth.battery-dispatch', 20, 10, 10, .9)

    def thermal(self, **changes):
        args = dict(available={'earth.thermal-capacity'}, opening_kwh_th=0, capacity_kwh_th=3000,
                    electric_offer_kwh=1000, cop=3, loss_fraction=.1, store_c=60, required_c=45,
                    demand_kwh_th=0)
        return thermal_hour(self.catalogue, **(args | changes))

    def test_heat_pump_and_standing_losses(self):
        noon = self.thermal(electric_offer_kwh=1200)
        self.assertEqual(noon['electric_used_kwh'], 1000)
        self.assertEqual(noon['closing_kwh_th'], 3000)
        night = self.thermal(opening_kwh_th=noon['closing_kwh_th'], electric_offer_kwh=0, demand_kwh_th=3000)
        self.assertEqual(night['served_kwh_th'], 2700)
        self.assertEqual(night['unserved_kwh_th'], 300)
        self.assertEqual(night['loss_kwh_th'], 300)
        self.assertEqual(night['closing_kwh_th'], 0)
        with self.assertRaisesRegex(ValueError, 'earth.thermal-capacity'):
            self.thermal(available={'earth.battery'})

    def test_temperature_limits_are_directional(self):
        for cooling, temperature, target, served in [(False, 60, 400, 0), (True, 5, 8, 90), (True, 12, 8, 0)]:
            with self.subTest(temperature=temperature):
                result = self.thermal(opening_kwh_th=100, demand_kwh_th=100, electric_offer_kwh=0,
                                      store_c=temperature, required_c=target, cooling=cooling)
                self.assertEqual(result['served_kwh_th'], served)
                self.assertEqual(result['closing_kwh_th'], 90 - served)

    def hydrogen(self, **changes):
        args = dict(available={'earth.hydrogen-reserve', 'earth.hydrogen-reconversion'},
                    opening_kwh_h2=0, capacity_kwh_h2=70000, electric_offer_kwh=100000,
                    storage_efficiency=.7, power_efficiency=.5, withdrawals_kwh_h2={})
        return hydrogen_balance(self.catalogue, **(args | changes))

    def test_hydrogen_efficiencies_multiply_and_inventory_carries_over(self):
        summer = self.hydrogen(electric_offer_kwh=120000)
        self.assertAlmostEqual(summer['electric_used_kwh'], 100000)
        self.assertEqual(summer['closing_kwh_h2'], 70000)
        winter = self.hydrogen(opening_kwh_h2=summer['closing_kwh_h2'], electric_offer_kwh=0,
                               withdrawals_kwh_h2={'earth.hydrogen-power': 70000})
        self.assertEqual(winter['electric_output_kwh'], 35000)
        self.assertEqual(winter['closing_kwh_h2'], 0)

    def test_industry_and_power_share_one_hydrogen_stock(self):
        uses = {'earth.iron-reduction': 20000, 'earth.ammonia-synthesis': 15000,
                'earth.carbon-synthesis': 5000, 'earth.hydrogen-power': 30000}
        result = self.hydrogen(withdrawals_kwh_h2=uses)
        self.assertEqual(result['industrial_kwh_h2'], 40000)
        self.assertEqual(result['electric_output_kwh'], 15000)
        self.assertEqual(result['closing_kwh_h2'], 0)
        with self.assertRaisesRegex(ValueError, 'exceed available'):
            self.hydrogen(withdrawals_kwh_h2=uses | {'earth.hydrogen-power': 70000})

    def test_industry_needs_no_reconversion_equipment(self):
        available = {'earth.hydrogen-reserve'}
        self.assertEqual(self.hydrogen(available=available, withdrawals_kwh_h2={'earth.iron-reduction': 1})
                         ['electric_output_kwh'], 0)
        with self.assertRaisesRegex(ValueError, 'earth.hydrogen-reconversion'):
            self.hydrogen(available=available, withdrawals_kwh_h2={'earth.hydrogen-power': 1})

    def test_shift_island_case_d_without_changing_total_demand(self):
        original = [Hour(3250, 1000)] * 8 + [Hour(0, 1000)] * 16
        shifted = reschedule(original, baseline_kw=[0] * 8 + [125] * 16,
                             proposed_kw=[250] * 8 + [0] * 16, release=0, deadline=24,
                             max_kw=250, feeder_kw=1250, consent=True)
        store = Store('earth.battery-dispatch', 16000, 2000, 2000, .9)
        for hours, curtailed, unmet, closing in [(original, 2000, 1600, 0), (shifted, 0, 0, 400)]:
            rows = dispatch_hours(self.catalogue, {'earth.battery'}, store, hours)
            self.assertEqual(sum(h.demand_kw for h in hours), 24000)
            self.assertEqual(sum(r['curtailed_kwh'] for r in rows), curtailed)
            self.assertEqual(sum(r['unserved_kwh'] for r in rows), unmet)
            self.assertEqual(rows[-1]['closing_kwh'], closing)

    def test_deferral_preserves_other_loads_and_reservations(self):
        original = [Hour(0, 6, reserve_kw=2), Hour(0, 3, reserve_kwh=1)]
        shifted = reschedule(original, baseline_kw=[4, 0], proposed_kw=[0, 4], release=0, deadline=2,
                             max_kw=4, feeder_kw=7, consent=True)
        self.assertEqual(shifted, [Hour(0, 2, reserve_kw=2), Hour(0, 7, reserve_kwh=1)])
        self.assertEqual(original[0].demand_kw, 6)

    def test_cannot_drop_work_exceed_limits_or_ignore_consent(self):
        args = dict(hours=[Hour(0, 6), Hour(0, 3)], baseline_kw=[4, 0], proposed_kw=[0, 4],
                    release=0, deadline=2, max_kw=4, feeder_kw=7, consent=True)
        for changes in [{'proposed_kw': [0, 3]}, {'deadline': 1}, {'release': 1}, {'max_kw': 3},
                        {'feeder_kw': 6}, {'consent': False}, {'baseline_kw': [0, 4]}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                reschedule(**(args | changes))

    def test_fleet_shares_stock_power_and_network_limits(self):
        assets = {'a': Battery(self.store, 14, reserve_kw=3, reserve_kwh=6), 'b': Battery(self.store, 10)}
        first = aggregate_hour(self.catalogue, assets, ['a', 'a', 'b'], request_kw=20, feeder_kw=12)
        self.assertEqual(first['by_asset_kwh'], {'a': 7, 'b': 5})
        self.assertEqual(first['unserved_kwh'], 8)
        self.assertEqual(assets['a'].stored_kwh, 14)
        next_hour = aggregate_hour(self.catalogue, first['assets'], ['a', 'b'], request_kw=20, feeder_kw=20)
        self.assertEqual(next_hour['by_asset_kwh'], {'a': 1, 'b': 5})
        self.assertEqual(next_hour['assets']['a'].stored_kwh, 6)
        self.assertEqual(next_hour['assets']['b'].stored_kwh, 0)

    def test_opt_out_and_unknown_members(self):
        assets = {'a': Battery(self.store, 15)}
        for enrolled, excluded in [([], []), (['a'], ['a'])]:
            result = aggregate_hour(self.catalogue, assets, enrolled, request_kw=5, feeder_kw=5, opted_out=excluded)
            self.assertEqual(result['assets'], assets)
            self.assertEqual(result['delivered_kwh'], 0)
        with self.assertRaisesRegex(ValueError, 'Unknown battery'):
            aggregate_hour(self.catalogue, assets, ['b'], request_kw=5, feeder_kw=5)

    def test_graph_separates_coordination_from_supply(self):
        edges = self.catalogue['relationships']
        for action in ('shift-demand', 'aggregate'):
            relevant = {(e['from'], e['type']) for e in edges if e.get('target') == 'earth.' + action}
            self.assertIn(('earth.flex-meter', 'measures'), relevant)
            self.assertTrue(any(verb == 'governs' for _, verb in relevant))
            self.assertFalse(any(e['from'] == 'earth.' + action and e['type'] == 'produces' for e in edges))
        self.assertFalse(any(e['from'] == 'earth.shift-demand' and e.get('target') == 'earth.vehicle-export'
                             for e in edges))
