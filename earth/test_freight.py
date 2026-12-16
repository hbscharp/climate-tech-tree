import unittest
from dataclasses import replace

from cooling import CoolingHour, temperatures
from freight import Ferry, Run, allocate_fuel, deliveries, flight_plan, loads, rail_slots, sailing_plan, turnaround
from test_cooling import COLD_ROOM
from validate import load
from vehicles import DepotHour, RoadPack, run_depot


class FreightTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.port = {'earth.feeder-import', 'earth.berth-supply', 'earth.ferry-connection'}
        self.ferry = Ferry(150, 50, 100, .9, 100, 20)
        self.rail = {'earth.rail-paths', 'earth.rail-operations', 'earth.rail-transfer'}
        self.train = {'express': ('earth.passenger-rail', '09:00'), 'goods': ('earth.rail-freight', '09:00')}

    def pack(self, payload, volume=1000, units=48):
        return loads(units, unit_kg=1000, unit_litres=volume, payload_kg=payload, space_litres=60000)

    def wave(self, batches, plugs):
        packs = {i: RoadPack(100, 10, 100, .9, reserve_kwh=10) for i in range(len(batches))}
        hours = [DepotHour(tuple(packs), plugs=plugs, plug_kw=100, feeder_kw=400),
                 DepotHour(trips=dict.fromkeys(packs, 90))]
        site = {'earth.feeder-import', 'earth.charge-points', 'earth.road-battery'}
        return run_depot(self.catalogue, site, packs, hours)['hours']

    def test_weight_or_volume_limited(self):
        self.assertEqual(self.pack(16000), [16, 16, 16])
        self.assertEqual(self.pack(14000), [14, 14, 14, 6])
        for payload in (16000, 14000):
            self.assertEqual(self.pack(payload, 5000), [12] * 4)
        self.assertEqual(self.pack(16000, units=8) * 2, [8, 8])
        self.assertEqual(self.pack(16000, units=16), [16])

    def test_payload_and_failed_charger(self):
        for payload, plugs, tonnes, distance, meter in ((16000, 3, 48, 300, 300), (14000, 4, 48, 400, 400),
                                                        (14000, 3, 42, 300, 300), (16000, 0, 0, 0, 0)):
            batches = self.pack(payload)
            charging, departure = self.wave(batches, plugs)
            manifest = {i: Run(n, 360, 50, 50) for i, n in enumerate(batches)}
            result = deliveries(manifest, departure, unit_kg=1000, deadline=360)
            self.assertEqual(result['accepted_tonnes'], tonnes)
            self.assertEqual(result['units']['not_sent'], 48 - tonnes)
            self.assertEqual(result['empty_km'], distance / 2)
            self.assertEqual(result['loaded_km'] + result['empty_km'], distance)
            self.assertEqual(charging['import_kwh'], meter)
            self.assertEqual(result['traction_and_aux_kwh'], meter * .9)

    def test_cold_receipt_and_transfer_delay(self):
        def log(power):
            return tuple(temperatures(self.catalogue, {'earth.cold-equipment'}, 'earth.cold-chain',
                                      COLD_ROOM, [CoolingHour(32, power)] * 6, opening_c=4))
        good = Run(12, 360, 50, 50, log(1))
        manifest = {0: good, 1: replace(good, cold_log=log(0)), 2: replace(good, arrival=375),
                    3: replace(good, cold_log=())}
        _, departure = self.wave([12] * 4, 4)
        result = deliveries(manifest, departure, unit_kg=1000, deadline=360, chilled=True)
        self.assertEqual(result['units'], dict(accepted=12, unverified=24, late=12, not_sent=0))
        self.assertEqual(result['traction_and_aux_kwh'], 360)
        self.assertEqual(result['accepted_tonnes'], 12)
        partial = manifest | {0: replace(good, cold_log=good.cold_log[:-1])}
        result = deliveries(partial, departure, unit_kg=1000, deadline=360, chilled=True)
        self.assertEqual(result['accepted_tonnes'], 0)
        with self.assertRaises(ValueError):
            deliveries({0: good}, departure, unit_kg=1000, deadline=360)

    def test_shared_train_path_and_closure(self):
        for requests in (self.train, dict(reversed(self.train.items()))):
            result = rail_slots(self.catalogue, self.rail, ['09:00'], requests)
            self.assertEqual(result['assigned'], {next(iter(requests)): '09:00'})
            self.assertEqual(len(result['refused']), 1)
        closed = rail_slots(self.catalogue, self.rail, [], self.train)
        self.assertEqual(len(closed['refused']), 2)

    def test_terminal_not_a_substitute_for_a_path(self):
        requests = self.train | {'goods': ('earth.rail-freight', '10:00')}
        for absent, total in ((set(), 2), ({'earth.rail-transfer'}, 1), ({'earth.rail-paths'}, 0)):
            result = rail_slots(self.catalogue, self.rail - absent, ['09:00', '10:00'], requests)
            self.assertEqual(len(result['assigned']), total)

    def test_coincident_ferries_and_hotel_loads(self):
        pair = {'a': self.ferry, 'b': self.ferry}
        for hours, served in ((1, 1), (1.5, 2)):
            result = turnaround(self.catalogue, self.port, pair, hours=hours, feeder_kw=150, hotel_kw=30)
            rows = result['ferries']
            self.assertEqual(sum(r['sails'] for r in rows.values()), served)
            self.assertLessEqual(result['hotel_kwh'] + sum(r['meter_kwh'] for r in rows.values()), 150 * hours)
            self.assertAlmostEqual(rows['a']['closing_kwh'], 20)
            self.assertAlmostEqual(rows['b']['closing_kwh'], 88 if hours == 1 else 20)

    def test_shore_power_does_not_charge_for_propulsion(self):
        pair = {'empty': self.ferry, 'ready': replace(self.ferry, opening_kwh=120)}
        result = turnaround(self.catalogue, self.port - {'earth.ferry-connection'}, pair,
                            hours=1, feeder_kw=150, hotel_kw=30)
        self.assertEqual(result['hotel_kwh'], 30)
        self.assertFalse(result['ferries']['empty']['sails'])
        self.assertTrue(result['ferries']['ready']['sails'])
        self.assertEqual(result['ferries']['ready']['meter_kwh'], 0)

    def test_slower_sailing_preserves_frequency_only_with_more_ships(self):
        for days, ships, fuel, operated, total in ((6, 2, 100, 6, 600), (9, 2, 80, 4, 320), (9, 3, 80, 6, 480)):
            row = sailing_plan(cycle_days=days, interval_days=3, ships=ships, departures=6, fuel_per_sailing=fuel)
            self.assertEqual(row['ships_needed'], days // 3)
            self.assertEqual((row['operated'], row['fuel_kwh']), (operated, total))

    def test_only_removed_flights_save_fuel(self):
        for alternatives, flights, unserved, fuel in ((0, 2, 0, 200), (60, 2, 0, 200),
                                                       (60, 1, 20, 100), (80, 1, 0, 100)):
            row = flight_plan(travellers=180, alternatives=alternatives, flights=flights, seats=100,
                              fuel_per_flight=100)
            self.assertEqual((row['unserved'], row['fuel_kwh']), (unserved, fuel))

    def test_competing_fuel_uses_and_qualification(self):
        region = {'earth.fuel-qualification'}
        demand = {'marine': 480, 'aviation': 200}
        for modes, expected in (({'marine', 'aviation'}, {'marine': 480, 'aviation': 20}),
                                ({'aviation'}, {'marine': 0, 'aviation': 200})):
            row = allocate_fuel(self.catalogue, region, stock_kwh=500, demands=demand, compatible=modes)
            self.assertEqual(row['allocated_kwh'], expected)
            self.assertEqual(sum(expected.values()) + row['closing_kwh'], 500)
        reverse = allocate_fuel(self.catalogue, region, stock_kwh=500,
                                demands=dict(reversed(demand.items())), compatible=demand)
        self.assertEqual(reverse['residual_kwh'], {'marine': 180, 'aviation': 0})
        with self.assertRaises(ValueError):
            allocate_fuel(self.catalogue, set(), stock_kwh=500, demands=demand, compatible=demand)

    def test_invalid_plans(self):
        with self.assertRaises(ValueError):
            self.pack(500)
        with self.assertRaises(ValueError):
            replace(self.ferry, efficiency=0)
        with self.assertRaises(ValueError):
            sailing_plan(cycle_days=1, interval_days=0, ships=1, departures=1, fuel_per_sailing=10)
        with self.assertRaises(ValueError):
            flight_plan(travellers=5, alternatives=6, flights=1, seats=10, fuel_per_flight=5)
