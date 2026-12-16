import unittest

from storage import Hour, Store, dispatch_hours
from validate import load


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.available = {'earth.battery'}
        self.store = Store('earth.battery-dispatch', 20, 10, 8, 0.9)

    def check_balance(self, hours, records, opening=0):
        self.assertEqual(len(hours), len(records))
        for hour, row in zip(hours, records):
            self.assertEqual(opening, row['opening_kwh'])
            self.assertGreaterEqual(min(row.values()), 0)
            self.assertEqual(row['charge_kwh'] * row['discharge_kwh'], 0)
            self.assertAlmostEqual(hour.supply_kw, row['direct_kwh'] + row['charge_kwh'] + row['curtailed_kwh'])
            self.assertAlmostEqual(hour.demand_kw, row['direct_kwh'] + row['discharge_kwh'] + row['unserved_kwh'])
            self.assertAlmostEqual(opening + row['charge_kwh'],
                                   row['closing_kwh'] + row['discharge_kwh'] + row['loss_kwh'])
            opening = row['closing_kwh']

    def test_stage_3_island_portfolios(self):
        # Inputs and expected totals from missing/electricity.md, converted to kW and kWh.
        cases = [
            ('A', 3000, 0, 0, 0, 0, 16000, 16000),
            ('B', 3000, 8000, 2000, 8000 / .9, 8000, 16000 - 8000 / .9, 8000),
            ('C', 3000, 16000, 2000, 16000, 14400, 0, 1600),
            ('D', 3250, 16000, 2000, 16000, 14400, 2000, 1600),
            ('E', 3250, 16000, 2250, 16000 / .9, 16000, 18000 - 16000 / .9, 0),
        ]
        for name, pv, capacity, charger, charge, delivered, curtailed, unserved in cases:
            with self.subTest(case=name):
                hours = [Hour(pv, 1000)] * 8 + [Hour(0, 1000)] * 16
                store = Store('earth.battery-dispatch', capacity, charger, 2000, .9) if capacity else None
                rows = dispatch_hours(self.catalogue, self.available if store else set(), store, hours)
                self.check_balance(hours, rows)
                for field, expected in [('direct_kwh', 8000), ('charge_kwh', charge),
                                        ('discharge_kwh', delivered), ('curtailed_kwh', curtailed),
                                        ('unserved_kwh', unserved), ('loss_kwh', charge - delivered)]:
                    self.assertAlmostEqual(sum(r[field] for r in rows), expected)
                self.assertEqual(rows[-1]['closing_kwh'], 0)

    def test_no_midnight_refill_after_a_successful_day(self):
        store = Store('earth.battery-dispatch', 16000, 2250, 2000, .9)
        hours = [Hour(3250, 1000)] * 8 + [Hour(0, 1000)] * 40
        rows = dispatch_hours(self.catalogue, self.available, store, hours)
        self.check_balance(hours, rows)
        self.assertEqual(sum(r['unserved_kwh'] for r in rows[:24]), 0)
        self.assertEqual(sum(r['unserved_kwh'] for r in rows[24:]), 24000)

    def test_multiday_duration_is_not_a_recharge_guarantee(self):
        store = Store('earth.battery-dispatch', 1000000, 10000, 10000, .8)
        hours = [Hour(0, 10000)] * 101 + [Hour(10000, 0), Hour(0, 10000)]
        rows = dispatch_hours(self.catalogue, self.available, store, hours, opening_kwh=1000000)
        self.check_balance(hours, rows, 1000000)
        self.assertEqual(rows[99]['closing_kwh'], 0)
        self.assertEqual(rows[100]['unserved_kwh'], 10000)
        self.assertEqual(rows[-1]['unserved_kwh'], 2000)

    def test_charge_and_discharge_limits_are_independent(self):
        hours = [Hour(40, 5), Hour(0, 12), Hour(0, 12)]
        rows = dispatch_hours(self.catalogue, self.available, self.store, hours)
        self.check_balance(hours, rows)
        self.assertEqual([r['closing_kwh'] for r in rows], [9, 1, 0])
        self.assertEqual([r['unserved_kwh'] for r in rows], [0, 4, 11])

    def test_reserve_protects_both_power_and_energy_until_called(self):
        ordinary = Hour(0, 8, reserve_kw=3, reserve_kwh=6)
        hours = [ordinary, ordinary, Hour(0, 8, reserve_kw=3, reserve_kwh=6, call_reserve=True),
                 ordinary, Hour(10, 0, reserve_kw=3, reserve_kwh=6)]
        rows = dispatch_hours(self.catalogue, self.available, self.store, hours, opening_kwh=14)
        self.check_balance(hours, rows, 14)
        self.assertEqual([r['discharge_kwh'] for r in rows], [5, 3, 6, 0, 0])
        self.assertEqual([r['reserve_gap_kwh'] for r in rows], [0, 0, 6, 6, 0])

    def test_pumped_cycle_recovers_only_previously_charged_energy(self):
        store = Store('earth.pumped-dispatch', 80, 100, 100, .8)
        hours = [Hour(0, 100), Hour(100, 0), Hour(0, 100), Hour(0, 100)]
        rows = dispatch_hours(self.catalogue, {'earth.pumped-capacity'}, store, hours)
        self.check_balance(hours, rows)
        self.assertEqual([r['discharge_kwh'] for r in rows], [0, 0, 80, 0])
        self.assertEqual(rows[1]['loss_kwh'], 20)
        with self.assertRaisesRegex(ValueError, 'earth.pumped-capacity'):
            dispatch_hours(self.catalogue, self.available, store, hours)

    def test_inherited_capacity_not_a_pilot_or_an_installation_order(self):
        for available in [{'earth.multiday-evidence'}, {'earth.install-battery'}, {'earth.pumped-capacity'}]:
            with self.subTest(available=available), self.assertRaisesRegex(ValueError, 'earth.battery'):
                dispatch_hours(self.catalogue, available, self.store, [Hour(1, 0)])
        edges = self.catalogue['relationships']
        for project, output in [('install-battery', 'battery'), ('pumped-storage', 'pumped-capacity'),
                                ('multiday-pilot', 'multiday-evidence')]:
            self.assertEqual({e['target'] for e in edges if e['from'] == 'earth.' + project
                              and e['type'] == 'produces'}, {'earth.' + output})
        for operation in ('earth.battery-dispatch', 'earth.pumped-dispatch'):
            self.assertTrue(any(e['from'] == 'earth.storage-record' and e['type'] == 'measures'
                                and e['target'] == operation for e in edges))

    def test_invalid_limits_inventory_and_commitments(self):
        for efficiency in (0, -1, 1.01, float('nan')):
            with self.assertRaises(ValueError):
                Store('earth.battery-dispatch', 10, 5, 5, efficiency)
        for bad in (-1, float('inf'), float('nan')):
            with self.assertRaises(ValueError):
                Hour(bad, 0)
        for opening in (-1, 21):
            with self.assertRaises(ValueError):
                dispatch_hours(self.catalogue, self.available, self.store, [], opening_kwh=opening)
        for hour in (Hour(0, 0, reserve_kw=9), Hour(0, 0, reserve_kwh=21)):
            with self.assertRaises(ValueError):
                dispatch_hours(self.catalogue, self.available, self.store, [hour])
