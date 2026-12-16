import unittest
from dataclasses import replace

from reliability import GridHour, assess, commission_island
from storage import Store
from validate import load


def community_outage():
    loads = {'clinic': 4, 'water': 2, 'cold-chain': 1, 'refuge': 2}
    dark = GridHour(0, loads, False)
    hours = []
    for sun in (29, 19, 29):
        hours.extend([replace(dark, local_kw=sun)] * 8 + [dark] * 16)
    return hours, Store('earth.battery-dispatch', 144, 20, 9, .9)


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.ready = {'earth.grid-forming', 'earth.island-team', 'earth.critical-plan'}
        self.hours, self.store = community_outage()
        self.dark = self.hours[8]
        self.loads = self.dark.critical_kw

    def run_hours(self, hours, **changes):
        args = dict(site={'earth.battery', 'earth.islanding'}, region={'earth.transfer-capacity'},
                    priority=tuple(self.loads))
        return assess(self.catalogue, hours=hours, **(args | changes))

    def test_commissioning_routes_and_reassessment(self):
        for reference in ('earth.grid-forming', 'earth.synchronous-reference'):
            site = (self.ready - {'earth.grid-forming'}) | {reference}
            qualified = commission_island(self.catalogue, site, passed=True)
            self.assertEqual(qualified, site | {'earth.islanding'})
            self.assertNotIn('earth.islanding', site)
            for before in (site, qualified):
                self.assertEqual(commission_island(self.catalogue, before, passed=False), site)
            self.assertIn('earth.islanding', qualified)

    def test_each_commissioning_condition_matters(self):
        for absent in self.ready:
            with self.subTest(absent=absent), self.assertRaises(ValueError):
                commission_island(self.catalogue, self.ready - {absent}, passed=True)
        with self.assertRaises(ValueError):
            commission_island(self.catalogue, self.ready, passed=1)

    def test_graph_output_and_evidence(self):
        edges = {(e['from'], e['type'], e.get('target')) for e in self.catalogue['relationships']}
        self.assertIn(('earth.microgrid', 'produces', 'earth.islanding'), edges)
        self.assertIn(('earth.backup', 'requires', 'earth.islanding'), edges)
        self.assertIn(('earth.critical-plan', 'governs', 'earth.backup'), edges)
        self.assertIn(('earth.adequacy-rules', 'governs', 'earth.adequacy-test'), edges)
        self.assertIn(('earth.load-forecast', 'improves', 'earth.adequacy-test'), edges)
        for source in ('critical-meter', 'outage-account'):
            self.assertIn(('earth.' + source, 'measures', 'earth.backup'), edges)
        for operation in ('power-transfer', 'battery-dispatch', 'pumped-dispatch',
                          'hydrogen-power', 'aggregate', 'backup'):
            self.assertIn(('earth.adequacy-test', 'measures', 'earth.' + operation), edges)

    def test_unqualified_bus_blocks_both_battery_directions(self):
        result = self.run_hours([replace(self.dark, local_kw=29, ordinary_kw=3), self.dark],
                                site={'earth.battery', 'earth.grid-forming'}, store=self.store, opening_kwh=9)
        self.assertEqual(result['critical_unserved_kwh'], 18)
        self.assertEqual(result['ordinary_unserved_kwh'], 3)
        self.assertEqual(result['hours'][0]['unused_local_kwh'], 29)
        self.assertEqual([row['closing_kwh'] for row in result['hours']], [9, 9])

    def test_reference_failure_and_recovery(self):
        result = self.run_hours([replace(self.dark, reference_online=False), self.dark],
                                store=self.store, opening_kwh=9)
        self.assertEqual([(r['mode'], r['closing_kwh']) for r in result['hours']],
                         [('offline', 9), ('island', 0)])
        self.assertEqual(result['critical_unserved_kwh'], 9)

    def test_connection_and_forecast_do_not_guarantee_supply(self):
        connected = replace(self.dark, grid_online=True, surplus_kw=20, corridor_kw=10, loss_fraction=.2)
        hours = [connected, replace(connected, surplus_kw=0), replace(connected, grid_online=False)]
        result = self.run_hours(hours, region={'earth.transfer-capacity', 'earth.load-forecast'})
        self.assertEqual([(r['import_kwh'], r['line_loss_kwh']) for r in result['hours']],
                         [(8, 2), (0, 0), (0, 0)])
        self.assertEqual(result['critical_unserved_kwh'], 19)
        self.assertEqual(self.run_hours([connected], region=set())['critical_unserved_kwh'], 9)

    def test_connected_dispatch_order_and_isolated_shedding(self):
        hour = replace(self.dark, grid_online=True, local_kw=6, ordinary_kw=3, surplus_kw=20, corridor_kw=5)
        row, = self.run_hours([hour], store=self.store, opening_kwh=9)['hours']
        self.assertEqual((row['import_kwh'], row['discharge_kwh'], row['closing_kwh']), (5, 1, 8))
        row, = self.run_hours([replace(hour, grid_online=False, local_kw=12)])['hours']
        self.assertEqual((row['unused_local_kwh'], row['ordinary_unserved_kwh']), (3, 3))

    def test_priority_redistributes_shortage(self):
        hours = [replace(self.dark, local_kw=5)]
        normal = self.run_hours(hours)
        reverse = self.run_hours(hours, priority=reversed(self.loads))
        self.assertEqual(normal['hours'][0]['critical_unserved_kwh'],
                         {'clinic': 0, 'water': 1, 'cold-chain': 1, 'refuge': 2})
        self.assertEqual(reverse['services']['clinic']['unserved_kwh'], 4)
        self.assertEqual(normal['critical_unserved_kwh'], reverse['critical_unserved_kwh'])

    def test_reserve_can_only_be_spent_once(self):
        protected = replace(self.dark, reserve_kw=4, reserve_kwh=9)
        call = replace(protected, call_reserve=True)
        result = self.run_hours([protected, call, call], store=self.store, opening_kwh=12)
        self.assertEqual([r['discharge_kwh'] for r in result['hours']], [3, 9, 0])
        self.assertEqual(result['hours'][1]['reserve_gap_kwh'], 9)
        self.assertEqual(result['critical_unserved_kwh'], 15)

    def test_recovery_breaks_interruption_streak(self):
        result = self.run_hours([self.dark, self.dark, replace(self.dark, local_kw=9), self.dark])
        self.assertEqual(result['critical_shortage_hours'], 3)
        self.assertEqual(result['services']['clinic'],
                         {'unserved_kwh': 12, 'shortage_hours': 3, 'longest_hours': 2})

    def test_three_day_outage(self):
        hours = self.hours
        result = self.run_hours(hours, store=self.store)
        rows = result['hours']
        self.assertEqual(sum(h.local_kw for h in hours), 616)
        self.assertEqual(sum(sum(h.critical_kw.values()) for h in hours), 648)
        self.assertEqual([rows[i]['closing_kwh'] for i in (7, 23, 31, 47, 55, 71)], [144, 0, 72, 0, 144, 0])
        self.assertEqual([sum(r[key] for r in rows) for key in
                          ('charge_kwh', 'storage_loss_kwh', 'discharge_kwh', 'unused_local_kwh')],
                         [400, 40, 360, 0])
        self.assertEqual(result['critical_unserved_kwh'], 72)
        self.assertEqual(result['critical_shortage_hours'], 8)
        self.assertEqual([i for i, r in enumerate(rows) if any(r['critical_unserved_kwh'].values())],
                         list(range(40, 48)))
        for name, kw in self.loads.items():
            self.assertEqual(result['services'][name],
                             {'unserved_kwh': 8 * kw, 'shortage_hours': 8, 'longest_hours': 8})
        larger = replace(self.store, capacity_kwh=288)
        self.assertEqual(self.run_hours(hours, store=larger)['critical_unserved_kwh'], 72)
        hours[24:32] = [replace(self.dark, local_kw=29)] * 8
        self.assertEqual(self.run_hours(hours, store=self.store)['critical_unserved_kwh'], 0)

    def test_invalid_inputs(self):
        for priority in ((), ('clinic', 'clinic'), ('clinic',)):
            with self.assertRaises(ValueError):
                self.run_hours([self.dark], priority=priority)
        with self.assertRaises(ValueError):
            self.run_hours([])
        for changes in (dict(local_kw=-1), dict(critical_kw={'clinic': float('nan')}),
                        dict(loss_fraction=1), dict(grid_online=1), dict(reference_online=None),
                        dict(grid_online=True, call_reserve=True)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replace(self.dark, **changes)
