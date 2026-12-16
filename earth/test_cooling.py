import unittest
from dataclasses import replace
from math import exp

from cooling import CoolingHour, Zone, district_cooling, temperatures
from envelope import Envelope
from heating import Tank
from reliability import assess
from test_reliability import community_outage
from validate import load


REFUGE = Zone(Envelope(200, 40, 20), 3, 25, 30, 6, 3, fresh_l_s=30)
RENOVATED = replace(REFUGE, envelope=Envelope(160, 20, 7.5))
COLD_ROOM = Zone(Envelope(40, 0, 0), 1.5, 4, 8, 2, 2)
SITE = {'earth.refuge-team', 'earth.cooling-ready', 'earth.cold-equipment'}


def heatwave(catalogue):
    hours, battery = community_outage()
    trace = assess(catalogue, {'earth.battery', 'earth.islanding'}, {'earth.transfer-capacity'},
                   hours, priority=tuple(hours[0].critical_kw), store=battery)['hours']
    refuge, cold = [], []
    for hour, row in zip(hours, trace):
        power = row['critical_served_kwh']
        day = hour.local_kw > 0
        outdoor = 40 if day else 32
        refuge.append(CoolingHour(outdoor, power['refuge'], solar_kw=3 if day else 0, internal_kw=1))
        cold.append(CoolingHour(outdoor, power['cold-chain']))
    return refuge, cold


class CoolingTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')

    def room(self, hours, zone=REFUGE, site=SITE, opening=25):
        return temperatures(self.catalogue, site, 'earth.refuge', zone, hours, opening_c=opening)

    def test_refuge_through_community_outage(self):
        hours, _ = heatwave(self.catalogue)
        self.assertEqual([i + 1 for i, h in enumerate(hours) if not h.electric_kwh], list(range(41, 49)))
        for zone, restored, peak, above in (
                (REFUGE, 30.6903, 32.1457, range(47, 58)),
                (replace(REFUGE, shade_fraction=.8), 30.6903, 30.6903, range(47, 50)),
                (RENOVATED, 30.1636, 30.5911, range(48, 57)),
                (replace(RENOVATED, shade_fraction=.8), 30.1636, 30.1636, [48]),
                (replace(RENOVATED, shade_fraction=.8, capacity_kwh_k=6), 27.9662, 27.9662, [])):
            with self.subTest(zone=zone):
                rows = self.room(hours, zone)
                self.assertAlmostEqual(rows[39]['closing_c'], 25)
                self.assertAlmostEqual(rows[47]['closing_c'], restored, places=4)
                self.assertAlmostEqual(max(r['closing_c'] for r in rows), peak, places=4)
                self.assertEqual([i + 1 for i, r in enumerate(rows) if r['occupied_above']], list(above))
                for row, hour in zip(rows, hours):
                    self.assertLessEqual(row['electric_used_kwh'], hour.electric_kwh)

    def test_shade_changes_recovery_not_dark_hours(self):
        hours, _ = heatwave(self.catalogue)
        original = self.room(hours)
        shaded = self.room(hours, replace(REFUGE, shade_fraction=.8))
        self.assertEqual(original[40:48], shaded[40:48])
        self.assertAlmostEqual(original[55]['closing_c'], 32.1457, places=4)
        self.assertAlmostEqual(shaded[55]['closing_c'], 27.7404, places=4)
        self.assertEqual(original[48:], self.room(hours[48:], opening=original[47]['closing_c']))

    def test_cold_room_excursion_outlasts_electrical_shortage(self):
        _, hours = heatwave(self.catalogue)
        rows = temperatures(self.catalogue, SITE, 'earth.cold-chain', COLD_ROOM, hours, opening_c=4)
        self.assertEqual([i + 1 for i, r in enumerate(rows) if not r['available']], list(range(46, 51)))
        self.assertAlmostEqual(rows[47]['closing_c'], 9.3792, places=4)
        self.assertAlmostEqual(rows[-1]['closing_c'], 4)

    def test_exact_decay_and_zero_exchange(self):
        row, = self.room([CoolingHour(35, 0)])
        self.assertAlmostEqual(row['closing_c'], 35 - 10 * exp(-.1))
        sealed = replace(REFUGE, envelope=Envelope(0, 0, 0), fresh_l_s=0)
        row, = self.room([CoolingHour(35, 0, internal_kw=3)], sealed)
        self.assertEqual(row['closing_c'], 26)

    def test_smoke_blocks_extra_ventilation_not_heat_transfer(self):
        zone = replace(REFUGE, purge_l_s=300)
        night = CoolingHour(20, 0)
        clean, = self.room([night], zone, opening=32)
        smoky, = self.room([replace(night, clean_air=False)], zone, opening=32)
        hot, = self.room([replace(night, outdoor_c=35)], zone, opening=32)
        self.assertEqual([clean['purge_l_s'], smoky['purge_l_s'], hot['purge_l_s']], [300, 0, 0])
        self.assertLess(clean['closing_c'], smoky['closing_c'])
        self.assertLess(smoky['closing_c'], 32)

    def test_access_and_staff_are_not_temperature(self):
        hour = CoolingHour(32, 2)
        for site, reachable in ((SITE - {'earth.refuge-team'}, True), (SITE, False), (SITE, True)):
            row, = self.room([replace(hour, reachable=reachable)], site=site)
            self.assertEqual(row['available'], reachable and 'earth.refuge-team' in site)
            self.assertAlmostEqual(row['closing_c'], 25)
        row, = self.room([replace(hour, occupied=False)], opening=35)
        self.assertTrue(row['above_limit'])
        self.assertFalse(row['occupied_above'])

    def test_heating_alone_does_not_qualify_cooling(self):
        row, = self.room([CoolingHour(40, 2)], site={'earth.refuge-team', 'earth.air-pump'})
        self.assertEqual(row['electric_used_kwh'], 0)
        self.assertGreater(row['closing_c'], 25)
        row, = temperatures(self.catalogue, set(), 'earth.cold-chain', COLD_ROOM,
                            [CoolingHour(32, 1)], opening_c=4)
        self.assertFalse(row['available'])
        self.assertEqual(row['electric_used_kwh'], 0)

    def test_one_output_limit_and_no_overcooling(self):
        row, = self.room([CoolingHour(40, 2, solar_kw=3, district_kwh_th=3)])
        self.assertEqual((row['electric_used_kwh'], row['district_used_kwh_th']), (1, 3))
        row, = self.room([CoolingHour(26, 2, district_kwh_th=3)])
        self.assertAlmostEqual(row['closing_c'], 25)
        self.assertAlmostEqual(row['district_used_kwh_th'], .3)
        self.assertEqual(row['electric_used_kwh'], 0)

    def district(self, **changes):
        args = dict(site={'earth.cooling-mains', 'earth.thermal-capacity'}, demand_kw_th=6,
                    plant_kw_th=10, mains_kw_th=5, loss_fraction=.2, supply_c=6, required_c=8,
                    tank=Tank(10, 5, 2, 5, hourly_loss=.1), opening_kwh_th=10)
        return district_cooling(self.catalogue, **(args | changes))

    def test_district_chilled_storage_and_failure(self):
        row = self.district()
        self.assertEqual((row['served_kwh_th'], row['line_loss_kwh_th'], row['closing_kwh_th']), (6, 1, 7))
        failed = self.district(plant_kw_th=0, opening_kwh_th=row['closing_kwh_th'])
        self.assertAlmostEqual(failed['closing_kwh_th'], 4.3)
        self.assertEqual(failed['unserved_kwh_th'], 4)
        warm = self.district(supply_c=10, tank=Tank(10, 5, 2, 50))
        self.assertEqual(warm['unserved_kwh_th'], 6)
        for site in ({'earth.heating-mains', 'earth.thermal-capacity'}, {'earth.cooling-mains'}):
            with self.assertRaises(ValueError):
                self.district(site=site)

    def test_invalid_inputs(self):
        for change in (dict(capacity_kwh_k=0), dict(cop=-1), dict(limit_c=20), dict(purge_l_s=-1)):
            with self.assertRaises(ValueError):
                replace(REFUGE, **change)
        with self.assertRaises(ValueError):
            CoolingHour(float('nan'), 0)
        with self.assertRaises(ValueError):
            self.room([])
        with self.assertRaises(ValueError):
            self.district(loss_fraction=1)
