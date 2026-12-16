import unittest
from dataclasses import replace
from math import fsum

from access import audit_day, flat_recharge
from flexibility import Battery, aggregate_hour
from heating import HeatHour, Tank, heat_hours
from storage import Store
from test_access import clinic
from validate import load
from vehicles import DepotHour, RoadPack, retire_pack, run_depot


class VehicleTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.charge-points', 'earth.road-battery', 'earth.feeder-import'}
        self.export_site = self.site | {'earth.vehicle-export', 'earth.feeder', 'earth.export-contract'}
        self.car = RoadPack(40, 30, 10, .9, reserve_kwh=5, export_kw=10, export_efficiency=.9, consent=True)
        self.bay = DepotHour(('a',), plugs=1, plug_kw=10, feeder_kw=30)
        self.export = replace(self.bay, export_request_kw=10, export_limit_kw=10)

    def depot(self, assets, hours, site=None):
        return run_depot(self.catalogue, self.site if site is None else site, assets, hours)

    def clinic_fleet(self, count, riders, operation):
        legs, visits = clinic(8, riders, operation)
        meter = audit_day(self.catalogue, {'earth.bus-fleet'}, legs, visits)['meter_kwh']
        duty = meter * .9 / count
        # Limit the charge target to one duty above reserve for this replenishment test.
        packs = {i: RoadPack(duty + 5, 5, 30, .9, reserve_kwh=5) for i in range(count)}
        return packs, DepotHour(trips=dict.fromkeys(packs, duty))

    def test_clinic_bus_window_and_plug_queue(self):
        packs, departure = self.clinic_fleet(6, 20, 'earth.bus-service')
        self.assertAlmostEqual(flat_recharge(115.2, 8, 30)['kw'], 14.4)
        for plugs, rate, duration, missed, meter in ((1, 10, 8, 2, 76.8), (2, 10, 8, 0, 115.2),
                                                     (1, 30, 8, 0, 115.2), (2, 10, 2, 4, 38.4)):
            with self.subTest(plugs=plugs, rate=rate, duration=duration):
                hour = DepotHour(tuple(packs), plugs=plugs, plug_kw=rate, feeder_kw=30)
                result = self.depot(packs, [hour] * duration + [departure])
                rows = result['hours']
                self.assertAlmostEqual(fsum(r['import_kwh'] for r in rows), meter)
                self.assertEqual(len(rows[-1]['missed_kwh']), missed)
                self.assertTrue(all(len(r['by_pack_kwh']) <= plugs for r in rows))
                self.assertTrue(all(p.stored_kwh == 5 for p in packs.values()))

    def test_early_bus_priority(self):
        packs, departure = self.clinic_fleet(6, 20, 'earth.bus-service')
        early = DepotHour(trips={5: departure.trips[5]})
        for order, misses in ((tuple(packs), 1), (tuple(reversed(packs)), 0)):
            hour = DepotHour(order, plugs=1, plug_kw=10, feeder_kw=30)
            result = self.depot(packs, [hour, hour, early])
            self.assertEqual(len(result['hours'][-1]['missed_kwh']), misses)

    def test_shared_feeder_with_heating(self):
        packs, departure = self.clinic_fleet(120, 1, None)
        site = {'earth.feeder-import', 'earth.air-pump', 'earth.thermal-capacity'}
        for capacity, limit, plug, missed, energy in ((600, 150, .4, 0, 384), (200, 200, .4, 120, 192),
                                                      (200, 200, .8, 0, 384)):
            tank = Tank(capacity, 40, 150, 50)
            warm = HeatHour(225, 200, 3, 600, 45, charge_kw_th=capacity / 20)
            cold = HeatHour(450, 200, 2, 600, 45, electric_limit_kw=limit)
            heating = heat_hours(self.catalogue, site, 'earth.air-pump', [warm] * 20 + [cold] * 4, tank=tank)
            self.assertAlmostEqual(sum(r['unserved_kwh_th'] for r in heating), 0)
            hours = [DepotHour(tuple(packs), plugs=120, plug_kw=plug, feeder_kw=200,
                               other_kw=r['electric_kwh']) for r in heating[-8:]]
            rows = self.depot(packs, hours + [departure])['hours']
            self.assertAlmostEqual(fsum(r['import_kwh'] for r in rows), energy)
            self.assertEqual(len(rows[-1]['missed_kwh']), missed)
            for hour, row in zip(hours, rows):
                self.assertLessEqual(hour.other_kw + row['import_kwh'], 200 + 1e-9)

    def test_cold_duty_and_no_charge_during_travel(self):
        rows = self.depot({'a': self.car}, [DepotHour(trips={'a': 26}), DepotHour(trips={'a': 25})])['hours']
        self.assertEqual(rows[0]['missed_kwh'], {'a': 1})
        self.assertEqual(rows[1]['driven_kwh'], {'a': 25})
        with self.assertRaises(ValueError):
            replace(self.bay, trips={'a': 1})

    def test_export_protects_travel_and_counts_both_losses(self):
        trips = [DepotHour(trips={'a': 10}), DepotHour(trips={'a': 5})]
        result = self.depot({'a': self.car}, [self.export] + trips, self.export_site)
        row = result['hours'][0]
        self.assertEqual((row['export_kwh'], row['loss_kwh'], row['unfilled_export_kwh']), (9, 1, 1))
        self.assertEqual(result['assets']['a'].stored_kwh, 5)
        self.assertTrue(all(not r['missed_kwh'] for r in result['hours']))
        full = replace(self.car, capacity_kwh=30)
        rows = self.depot({'a': full}, [replace(self.export, export_limit_kw=9), self.bay, self.bay],
                          self.export_site)['hours']
        self.assertAlmostEqual(fsum(r['import_kwh'] for r in rows), 10 / .9)
        self.assertAlmostEqual(fsum(r['loss_kwh'] for r in rows), 10 / .9 - 9)

    def test_export_requires_contract_permission_and_connected_equipment(self):
        for absent in self.export_site - {'earth.feeder-import'}:
            row, = self.depot({'a': self.car}, [self.export], self.export_site - {absent})['hours']
            self.assertTrue(row['blocked'])
            self.assertEqual(row['export_kwh'], 0)
        for pack in (replace(self.car, consent=False), replace(self.car, export_kw=0)):
            row, = self.depot({'a': pack}, [self.export], self.export_site)['hours']
            self.assertEqual(row['export_kwh'], 0)
        row, = self.depot({'a': self.car}, [replace(self.export, parked=())], self.export_site)['hours']
        self.assertEqual(row['export_kwh'], 0)

    def test_shared_export_and_import_limits(self):
        hour = replace(self.export, parked=('a', 'b'), plugs=2, export_request_kw=20, export_limit_kw=12)
        assets = {'a': self.car, 'b': self.car}
        row, = self.depot(assets, [hour], self.export_site)['hours']
        self.assertEqual(row['by_pack_kwh'], {'a': 10, 'b': 2})
        self.assertEqual(row['import_kwh'], 0)
        for absent in self.site:
            row, = self.depot(assets, [self.bay], self.site - {absent})['hours']
            self.assertEqual(row['import_kwh'], 0)

    def test_pack_can_take_only_one_retirement_route(self):
        assets = {'a': replace(self.car, stored_kwh=0)}
        store = Store('earth.battery-dispatch', 25, 5, 5, .9)
        workshop = {'earth.vehicle-workshop'}
        converted = retire_pack(self.catalogue, workshop, assets, 'a', stationary=store, passed=True)
        self.assertIsInstance(converted['a'], Battery)
        self.assertEqual(aggregate_hour(self.catalogue, converted, ['a'], request_kw=5, feeder_kw=5)['delivered_kwh'], 0)
        recycled = retire_pack(self.catalogue, set(), assets, 'a')
        self.assertEqual(recycled['a'], 'recycling')
        for registry in (converted, recycled):
            with self.assertRaises(ValueError):
                self.depot(registry, [self.bay])
            with self.assertRaises(ValueError):
                retire_pack(self.catalogue, workshop, registry, 'a')
        for region, passed in ((set(), True), (workshop, False)):
            with self.assertRaises(ValueError):
                retire_pack(self.catalogue, region, assets, 'a', stationary=store, passed=passed)
        with self.assertRaises(ValueError):
            retire_pack(self.catalogue, workshop, {'a': self.car}, 'a')

    def test_stationary_aggregation_excludes_mobile_and_recycling_records(self):
        assets = {'a': replace(self.car, stored_kwh=0)}
        recycled = retire_pack(self.catalogue, set(), assets, 'a')
        for registry in (assets, recycled):
            with self.assertRaisesRegex(ValueError, 'stationary'):
                aggregate_hour(self.catalogue, registry, ['a'], request_kw=5, feeder_kw=5)

    def test_invalid_inputs(self):
        for args in (dict(charge_efficiency=0), dict(export_efficiency=1.1), dict(stored_kwh=41), dict(consent=1)):
            with self.assertRaises(ValueError):
                replace(self.car, **args)
        for args in (dict(parked=('a', 'a')), dict(plugs=-1), dict(other_kw=float('nan'))):
            with self.assertRaises(ValueError):
                replace(self.bay, **args)
        with self.assertRaises(ValueError):
            self.depot({}, [self.bay])
