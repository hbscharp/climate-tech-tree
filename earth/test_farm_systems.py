import unittest

from farm_systems import field_day, herd, parcel
from farming import Sowing, field_budget, recovery
from pilot import missing
from validate import load
from vehicles import RoadPack


class FarmSystemTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.farm-drive', 'earth.farm-service', 'earth.feeder-import'}

    def animals(self, **changes):
        args = dict(residues_t=100, retained_t=50, fed_t=30, fuel_t=20, forage_t=90,
                    reserve_t=20, imports_t=0, animals=100, feed_t_head=1, enteric_kg_head=20,
                    storage_ch4_kg=100, excreted_p_kg_head=.4, collected_fraction=.5,
                    storage_loss_p_kg=2)
        return herd(**(args | changes))

    def test_residues_do_not_supply_three_claims(self):
        row = self.animals()
        self.assertEqual((row['unallocated_residues_t'], row['surplus_feed_t']), (0, 0))
        with self.assertRaises(ValueError):
            self.animals(fuel_t=30)
        with self.assertRaises(ValueError):
            self.animals(fuel_t=30, fed_t=20)
        self.assertEqual(self.animals(fuel_t=30, fed_t=20, imports_t=10)['feed_used_t'], 100)

    def test_drought_reserve_and_stocking(self):
        with self.assertRaises(ValueError):
            self.animals(forage_t=70)
        row = self.animals(forage_t=70, animals=80)
        self.assertEqual(row['feed_used_t'], 80)
        self.assertEqual(self.animals(forage_t=70, imports_t=20)['feed_used_t'], 100)

    def test_enteric_intensity_and_absolute_methane(self):
        original = self.animals()
        larger = self.animals(animals=120, imports_t=20, enteric_kg_head=18, storage_ch4_kg=120)
        self.assertEqual((original['enteric_ch4_kg'], larger['enteric_ch4_kg']), (2000, 2160))
        self.assertEqual((original['methane_kg'], larger['methane_kg']), (2100, 2280))
        grazing = self.animals(collected_fraction=0, storage_loss_p_kg=0, storage_ch4_kg=0)
        self.assertEqual((grazing['methane_kg'], grazing['treatment_p_kg']), (2000, 0))

    def test_collected_phosphorus_to_field(self):
        row = self.animals()
        self.assertEqual((row['uncollected_p_kg'], row['treatment_p_kg']), (20, 18))
        p = recovery(self.catalogue, {'earth.nutrient-line'}, input_kg=row['treatment_p_kg'],
                     residual_kg=4, loss_kg=2, approved=True, delivery_limit_kg=8)
        self.assertEqual((p['held_kg'], p['delivered_kg']), (4, 8))
        self.assertEqual(sum(p.values()) + row['uncollected_p_kg'] + row['storage_loss_p_kg'], 40)
        field = field_budget({'supplied_kg': {}}, {'fixed_n': 0}, opening_n=20, opening_p=1,
                             applied_nh3=0, recovered_n=0, recovered_p=p['delivered_kg'],
                             harvest_n=10, harvest_p=8, nitrate_n=0, ammonia_n=0, nitrous_n=0, runoff_p=1)
        self.assertEqual(field['closing_p'], 0)

    def test_invalid_herd_flows(self):
        for changes in [dict(animals=1.5), dict(collected_fraction=1.1), dict(storage_loss_p_kg=21),
                        dict(collected_fraction=0, storage_loss_p_kg=0), dict(feed_t_head=0),
                        dict(imports_t=-1), dict(reserve_t=91, imports_t=200)]:
            with self.assertRaises(ValueError):
                self.animals(**changes)

    def day(self, **changes):
        args = dict(site=self.site, baseline_kw=[10, 10, 0, 0], pump_kw=[0, 0, 10, 10],
                    pump_deadline=4, pump_limit_kw=10, feeder_kw=20, pack=RoadPack(40, 4, 20, .9, 4),
                    departure=2, rain=4, duty_kwh=18, ha_per_hour=3, consent=True)
        return field_day(self.catalogue, **(args | changes))

    def test_shift_preserves_pumping_but_restores_second_pass(self):
        early = self.day(pump_kw=[10, 10, 0, 0], consent=False)
        late = self.day()
        self.assertEqual((early['pump_kwh'], late['pump_kwh']), (20, 20))
        self.assertEqual((early['worked_ha'], late['worked_ha']), (3, 6))
        self.assertEqual((early['missed_ha'], late['missed_ha']), (3, 0))
        self.assertEqual(late['imports_kwh'], [20, 20, 10, 10])
        self.assertEqual((early['closing_kwh'], late['closing_kwh']), (4, 4))

    def test_weather_pack_and_charger(self):
        self.assertEqual(self.day(rain=3)['worked_ha'], 3)
        self.assertEqual(self.day(pack=RoadPack(22, 4, 20, .9, 4))['worked_ha'], 3)
        self.assertEqual(self.day(pack=RoadPack(40, 4, 10, .9, 4))['worked_ha'], 3)
        self.assertEqual(self.day(departure=0)['worked_ha'], 0)

    def test_service_connection_and_window_gates(self):
        for asset in self.site:
            with self.assertRaises(ValueError):
                self.day(site=self.site - {asset})
        for changes in [dict(consent=False), dict(pump_deadline=3), dict(feeder_kw=9),
                        dict(pump_kw=[0, 0, 0, 10]), dict(rain=5), dict(duty_kwh=0)]:
            with self.assertRaises(ValueError):
                self.day(**changes)

    def land(self, shared=True, **changes):
        args = dict(site={'earth.array-clearance'} if shared else set(), land_ha=100, belt_ha=0,
                    dedicated_pv_ha=0 if shared else 40, shared_ha=100 if shared else 0,
                    open_crop=Sowing(0 if shared else 60, 6000, 100, 5, 60),
                    shaded_crop=Sowing(100 if shared else 0, 10000, 100, 4, 60),
                    moisture_mm=80, open_kw_ha=100, raised_kw_ha=50, load_kw=1000,
                    feeder_kw=5000, contract_kw=5000)
        return parcel(self.catalogue, **(args | changes))

    def test_common_land_boundary(self):
        split, shared = self.land(False), self.land()
        self.assertEqual((split['crop']['edible_t'], shared['crop']['edible_t']), (300, 400))
        self.assertEqual((split['delivered_kwh'], shared['delivered_kwh']), (4000, 5000))
        sensitive = self.land(shaded_crop=Sowing(100, 10000, 100, 2, 60))
        self.assertEqual(sensitive['crop']['edible_t'], 200)

    def test_one_solar_meter(self):
        for shared, curtailed in [(True, 1500), (False, 500)]:
            row = self.land(shared, contract_kw=2500)
            self.assertEqual(row['delivered_kwh'], 3500)
            self.assertEqual(row['power']['unused_pv_kwh'], curtailed)
            self.assertEqual(row['available_kw'], row['delivered_kwh'] + curtailed)
        self.assertEqual(self.land(feeder_kw=0)['delivered_kwh'], 1000)

    def test_clearance_and_double_booking(self):
        for changes in [dict(site=set()), dict(dedicated_pv_ha=1), dict(belt_ha=1),
                        dict(open_crop=Sowing(1, 100, 100, 5, 60)), dict(shared_ha=99)]:
            with self.assertRaises(ValueError):
                self.land(**changes)

    def test_shared_array_has_solar_supply_routes(self):
        for route in [{'earth.module-supplier', 'earth.module-delivery'},
                      {'earth.module-factory', 'earth.module-inputs'}]:
            self.assertFalse(missing(self.catalogue, 'earth.agrivoltaics', 'start',
                                     route | {'earth.solar-pv'}, 'region'))
        self.assertTrue(missing(self.catalogue, 'earth.agrivoltaics', 'start', {'earth.solar-pv'}, 'region'))
