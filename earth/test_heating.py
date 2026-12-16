import unittest
from dataclasses import replace
from math import fsum

from envelope import Envelope, design_load
from heating import HeatHour, Tank, district_hour, heat_hours
from pilot import missing
from validate import load


class HeatingTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.air-pump', 'earth.feeder-import', 'earth.thermal-capacity'}
        self.original = Envelope(200, 40, 20)
        self.renovated = Envelope(160, 20, 7.5)
        self.tank = Tank(600, 40, 150, 50)
        self.peak = HeatHour(450, 200, 2, 600, 45)

    def day(self, building, *, heater='earth.air-pump', feeder=200, cops=(3, 2), tank=None,
            peak_limit=None, auxiliary=0, site=None):
        hours = []
        for t, cop, duration in zip((10, 0), cops, (20, 4)):
            demand = design_load(building, set(), indoor_c=20, outdoor_c=t,
                                 fresh_l_s=30, required_l_s=30)['heating_kw_th'] * 100
            charge = tank.capacity_kwh_th / tank.efficiency / 20 if tank and t == 10 else 0
            hours.extend([HeatHour(demand, feeder, cop, 600, 45, auxiliary, charge,
                                   peak_limit if t == 0 else None)] * duration)
        return heat_hours(self.catalogue, self.site if site is None else site, heater, hours, tank=tank)

    def check_day(self, rows, electric, gap, peak):
        self.assertAlmostEqual(fsum(r['electric_kwh'] for r in rows), electric)
        self.assertAlmostEqual(fsum(r['unserved_kwh_th'] for r in rows), gap)
        self.assertAlmostEqual(max(r['electric_kwh'] for r in rows), peak)
        self.assertAlmostEqual(rows[-1]['closing_kwh_th'], 0)
        stock = 0
        for r in rows:
            stock += r['charge_kwh_th'] - r['loss_kwh_th'] - r['discharge_kwh_th']
            self.assertAlmostEqual(stock, r['closing_kwh_th'])
            self.assertFalse(r['charge_kwh_th'] and r['discharge_kwh_th'])

    def test_full_service_vs_constrained_feeder(self):
        for building, options, required, peak, actual, gap in (
                (self.original, dict(heater='resistance', cops=(1, 1)), 8400, 600, 4800, 3600),
                (self.original, {}, 3200, 300, 2800, 800),
                (self.renovated, {}, 2400, 225, 2300, 200)):
            self.check_day(self.day(building, feeder=peak, **options), required, 0, peak)
            self.check_day(self.day(building, **options), actual, gap, 200)

    def test_stage_three_tank_schedules(self):
        for efficiency in (1, .9):
            rows = self.day(self.renovated, tank=replace(self.tank, efficiency=efficiency), peak_limit=150)
            self.check_day(rows, 2100 + 200 / efficiency, 0, 150)
            self.assertAlmostEqual(rows[0]['electric_kwh'], 75 + 10 / efficiency)
            self.assertAlmostEqual(rows[19]['closing_kwh_th'], 600)
            self.assertAlmostEqual(fsum(r['loss_kwh_th'] for r in rows), 600 / efficiency - 600)

    def test_constant_cop_makes_lossy_shift_cost_more(self):
        rows = self.day(self.renovated, cops=(2, 2), tank=replace(self.tank, efficiency=.9), peak_limit=150)
        self.check_day(rows, 3150 + 100 / 3, 0, 150)

    def test_smaller_tank_or_no_renovation(self):
        self.check_day(self.day(self.renovated, tank=Tank(200, 10, 50, 50)), 2300 + 200 / 3, 0, 200)
        self.check_day(self.day(self.original, tank=Tank(800, 40, 200, 50)), 2800 + 800 / 3, 0, 200)

    def test_ground_loop_and_circulation(self):
        args = dict(heater='earth.ground-pump', cops=(3, 3), auxiliary=10,
                    site={'earth.feeder-import', 'earth.ground-pump', 'earth.shallow-loop'})
        self.check_day(self.day(self.original, **args), 3000, 120, 200)
        self.check_day(self.day(self.original, feeder=210, **args), 3040, 0, 210)
        args['site'].remove('earth.shallow-loop')
        with self.assertRaisesRegex(ValueError, 'loop'):
            self.day(self.original, **args)

    def test_charging_shares_output_and_feeder(self):
        for output, feeder in ((250, 200), (600, 125)):
            hour = replace(self.peak, demand_kw_th=225, output_kw_th=output,
                           feeder_kw=feeder, charge_kw_th=40)
            row, = heat_hours(self.catalogue, self.site, 'earth.air-pump', [hour], tank=self.tank)
            self.assertEqual((row['electric_kwh'], row['charge_kwh_th']), (125, 25))

    def test_temperature_rate_standing_loss_and_carryover(self):
        tank = replace(self.tank, hourly_loss=.1)
        hours = [replace(self.peak, required_c=55), self.peak, self.peak]
        rows = heat_hours(self.catalogue, self.site - {'earth.feeder-import'}, 'earth.air-pump',
                          hours, tank=tank, opening_kwh_th=200)
        self.assertEqual([r['discharge_kwh_th'] for r in rows], [0, 150, 10.8])
        self.assertEqual(rows[0]['closing_kwh_th'], 180)
        self.assertEqual(rows[1]['unserved_kwh_th'], 300)

    def test_commissioning_and_missing_assets(self):
        self.assertEqual(missing(self.catalogue, 'earth.ground-source', 'commission', set(), 'site'),
                         ['earth.shallow-loop'])
        for pump in ('earth.air-source', 'earth.ground-source'):
            self.assertFalse(missing(self.catalogue, pump, 'start', {'earth.refrigerant-service'}, 'region'))
        for absent in ('earth.air-pump', 'earth.thermal-capacity'):
            with self.assertRaises(ValueError):
                heat_hours(self.catalogue, self.site - {absent}, 'earth.air-pump', [self.peak], tank=self.tank)

    def district(self, **changes):
        args = dict(site={'earth.heating-mains', 'earth.heat-exchanger'}, demand_kw_th=450,
                    source_kw_th=600, mains_kw_th=500, loss_fraction=.1, supply_c=50, required_c=45,
                    recovered=True, internal_reuse_kw_th=100)
        return district_hour(self.catalogue, **(args | changes))

    def test_district_internal_reuse_and_losses(self):
        row = self.district()
        self.assertEqual((row['sent_kwh_th'], row['loss_kwh_th'], row['served_kwh_th']), (500, 50, 450))
        self.assertEqual(self.district(internal_reuse_kw_th=200)['unserved_kwh_th'], 90)
        self.assertEqual(self.district(mains_kw_th=400)['unused_kwh_th'], 100)
        self.assertEqual(self.district(supply_c=40)['unserved_kwh_th'], 450)
        self.assertEqual(self.district(source_kw_th=0, internal_reuse_kw_th=0)['unserved_kwh_th'], 450)

    def test_heating_requires_compatible_mains_not_recovered_heat(self):
        self.assertEqual(self.district(site={'earth.heating-mains'}, recovered=False,
                                       internal_reuse_kw_th=0)['served_kwh_th'], 450)
        for site in ({'earth.cooling-mains', 'earth.heat-exchanger'}, {'earth.heating-mains'}):
            with self.assertRaises(ValueError):
                self.district(site=site)

    def test_invalid_schedules(self):
        for args in (dict(cop=0), dict(auxiliary_kw=-1), dict(feeder_kw=float('nan'))):
            with self.assertRaises(ValueError):
                replace(self.peak, **args)
        with self.assertRaises(ValueError):
            replace(self.tank, efficiency=1.1)
        with self.assertRaises(ValueError):
            self.district(internal_reuse_kw_th=601)
        with self.assertRaises(ValueError):
            heat_hours(self.catalogue, self.site, 'resistance', [self.peak])
