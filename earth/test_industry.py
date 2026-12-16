import unittest

from heating import Tank, district_hour
from industry import ammonia_batch, hydrogen_hour, process_hour, synthetic_batch
from pilot import missing
from validate import load


IRON = 'earth.iron-reduction'
AMMONIA = 'earth.ammonia-synthesis'
FUEL = 'earth.carbon-synthesis'
POWER = 'earth.hydrogen-power'


class IndustryTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.process-exchange', 'earth.process-lift', 'earth.electric-line',
                     'earth.thermal-capacity', 'earth.heating-mains', 'earth.heat-exchanger',
                     'earth.electrolysis-line', 'earth.treated-water', 'earth.hydrogen-reserve',
                     'earth.hydrogen-delivery', 'earth.reduction-plant', 'earth.ammonia-plant',
                     'earth.carbon-plant', 'earth.hydrogen-reconversion'}
        self.requests = {IRON: 300, AMMONIA: 240, FUEL: 200, POWER: 60}

    def heat(self, **changes):
        args = dict(site=self.site, source_kw=600, source_c=60, demand_kw=300, required_c=90,
                    power_kw=1100, lift_kw=100, lift_cop=3, heater_kw=300, heater_c=100)
        return process_hour(self.catalogue, **(args | changes))

    def hydrogen(self, **changes):
        args = dict(site=self.site, opening_kwh_h2=0, capacity_kwh_h2=1000, power_kw=1000,
                    line_kw=1000, efficiency=.7, water_l=210, litres_per_kwh_h2=.3,
                    demand_kwh_h2=self.requests, grid_kg_mwh=50)
        return hydrogen_hour(self.catalogue, **(args | changes))

    def test_direct_exchange_changes_district_delivery(self):
        for demand, delivered in ((100, 450), (200, 360), (300, 270)):
            row = self.heat(required_c=60, demand_kw=demand, lift_kw=0)
            district = district_hour(self.catalogue, self.site, source_kw_th=600, supply_c=60,
                                     required_c=50, mains_kw_th=500, loss_fraction=.1,
                                     demand_kw_th=450, recovered=True,
                                     internal_reuse_kw_th=row['source_used_kwh_th'])
            self.assertEqual(district['served_kwh_th'], delivered)
            self.assertEqual(row['remaining_power_kwh'], 1100)
            self.assertEqual(row['served_kwh_th'] + district['sent_kwh_th'] + district['unused_kwh_th'], 600)

    def test_lift_and_electrolysis_share_one_electricity_budget(self):
        for rating, extracted, power, gain, homes in ((100, 200, 100, 700, 360), (0, 0, 300, 560, 450)):
            row = self.heat(lift_kw=rating)
            self.assertEqual(row['source_used_kwh_th'], extracted)
            self.assertEqual(row['served_kwh_th'], extracted + power)
            district = district_hour(self.catalogue, self.site, source_kw_th=row['surplus_kwh_th'],
                                     supply_c=60, required_c=50, mains_kw_th=500, loss_fraction=.1,
                                     demand_kw_th=450, recovered=True)
            self.assertEqual(district['served_kwh_th'], homes)
            balance = self.hydrogen(power_kw=row['remaining_power_kwh'])
            self.assertAlmostEqual(balance['stored_gain_kwh_h2'], gain)
            self.assertAlmostEqual(balance['electric_used_kwh'] + power, 1100)
            self.assertAlmostEqual(sum(balance['allocated_kwh_h2'].values()), gain)

    def test_pump_limited_by_source_and_electricity(self):
        row = self.heat(source_kw=80, power_kw=70)
        self.assertEqual((row['compressor_kwh'], row['resistance_kwh']), (40, 30))
        self.assertEqual((row['served_kwh_th'], row['unserved_kwh_th']), (150, 150))
        self.assertEqual(row['surplus_kwh_th'], 0)

    def test_storage_grade_rate_and_carryover(self):
        args = dict(source_kw=0, lift_kw=0, required_c=400, tank=Tank(100, 20, 30, 450, hourly_loss=.1))
        row = self.heat(**args, opening_kwh_th=100)
        self.assertEqual((row['discharge_kwh_th'], row['closing_kwh_th'], row['unserved_kwh_th']), (30, 60, 270))
        next_row = self.heat(**args, opening_kwh_th=row['closing_kwh_th'])
        self.assertEqual(next_row['closing_kwh_th'], 24)
        cold = self.heat(**(args | {'required_c': 800}), opening_kwh_th=100)
        self.assertEqual((cold['served_kwh_th'], cold['closing_kwh_th']), (0, 90))

    def test_customer_priority_and_reconversion(self):
        first = self.hydrogen()
        self.assertEqual(first['allocated_kwh_h2'], {IRON: 300, AMMONIA: 240, FUEL: 160, POWER: 0})
        self.assertEqual(first['unmet_kwh_h2'][FUEL], 40)
        second = self.hydrogen(demand_kwh_h2=dict(reversed(self.requests.items())))
        self.assertEqual(second['unmet_kwh_h2'][IRON], 100)
        self.assertEqual(second['electric_output_kwh'], 30)
        for row in (first, second):
            self.assertEqual(row['closing_kwh_h2'], 0)
            self.assertEqual(sum(row['unmet_kwh_h2'].values()), 100)
            self.assertEqual(row['water_used_l'], 210)
            self.assertEqual(row['remaining_power_kwh'], 0)

    def test_drought_and_emissions(self):
        dry = self.hydrogen(water_l=105)
        self.assertAlmostEqual(dry['electric_used_kwh'], 500)
        self.assertEqual(dry['allocated_kwh_h2'][AMMONIA], 50)
        self.assertEqual(dry['unmet_kwh_h2'][AMMONIA], 190)
        self.assertEqual(self.hydrogen(grid_kg_mwh=50)['production_co2e_kg'], 50)
        self.assertEqual(self.hydrogen(grid_kg_mwh=700)['production_co2e_kg'], 700)

    def test_buffer_space_and_no_overnight_reset(self):
        first = self.hydrogen(opening_kwh_h2=930, demand_kwh_h2={})
        self.assertAlmostEqual(first['electric_used_kwh'], 100)
        self.assertEqual(first['closing_kwh_h2'], 1000)
        next_hour = self.hydrogen(opening_kwh_h2=first['closing_kwh_h2'], line_kw=0,
                                  site=self.site - {'earth.electrolysis-line', 'earth.treated-water'})
        self.assertEqual((next_hour['electric_used_kwh'], next_hour['closing_kwh_h2']), (0, 200))

    def test_ammonia_imports_and_competing_buyers(self):
        for needs, farm_gap in (({'farms': 40, 'shipping': 20}, 0), ({'shipping': 20, 'farms': 40}, 10)):
            row = ammonia_batch(self.hydrogen(), kwh_h2_per_kg=6, imports_kg=10, requests_kg=needs)
            self.assertEqual(row['produced_kg'], 40)
            self.assertEqual(row['unmet_kg']['farms'], farm_gap)
            self.assertEqual(sum(row['supplied_kg'].values()), 50)
        self.assertFalse(missing(self.catalogue, 'earth.fertiliser-supply', 'operate', set(), 'site'))
        imports = ammonia_batch({'allocated_kwh_h2': {}}, kwh_h2_per_kg=6, imports_kg=40, requests_kg={'farms': 40})
        self.assertEqual(imports['supplied_kg']['farms'], 40)

    def fuel(self, **changes):
        args = dict(region={'earth.fuel-qualification'}, hydrogen=self.hydrogen(), efficiency=.75,
                    origin='fossil', carbon_kg_co2=35, kg_co2_per_kwh=.25,
                    demands={'aviation': 80, 'marine': 60}, compatible={'aviation', 'marine'})
        return synthetic_batch(self.catalogue, **(args | changes))

    def test_qualified_transport_batch_and_release(self):
        row = self.fuel()
        self.assertEqual((row['produced_kwh'], row['conversion_loss_kwh']), (120, 40))
        self.assertEqual(row['allocated_kwh'], {'aviation': 80, 'marine': 40})
        self.assertEqual((row['unused_feed_kg_co2'], row['released_kg_co2'], row['in_product_kg_co2']), (5, 30, 0))
        for origin in ('atmospheric', 'biogenic', 'recycled', 'fossil'):
            row = self.fuel(origin=origin, compatible={'aviation'})
            self.assertEqual(row['origin'], origin)
            self.assertEqual((row['closing_kwh'], row['released_kg_co2'], row['in_product_kg_co2']), (40, 20, 10))
        with self.assertRaises(ValueError):
            self.fuel(region=set())
        with self.assertRaises(ValueError):
            self.fuel(carbon_kg_co2=29)

    def test_commissioned_capabilities(self):
        for absent in ('earth.process-exchange', 'earth.process-lift', 'earth.electric-line'):
            with self.assertRaises(ValueError):
                self.heat(site=self.site - {absent}, source_kw=80)
        for absent in ('earth.ammonia-plant', 'earth.carbon-plant', 'earth.treated-water',
                       'earth.hydrogen-delivery', 'earth.reduction-plant', 'earth.electrolysis-line'):
            with self.assertRaises(ValueError):
                self.hydrogen(site=self.site - {absent})

    def test_invalid_parameters(self):
        for changes in (dict(water_l=-1), dict(efficiency=0), dict(litres_per_kwh_h2=0),
                        dict(demand_kwh_h2={'unknown': 1}), dict(grid_kg_mwh=float('nan'))):
            with self.assertRaises(ValueError):
                self.hydrogen(**changes)
        with self.assertRaises(ValueError):
            self.heat(lift_cop=1)
        with self.assertRaises(ValueError):
            self.fuel(origin='unknown')
