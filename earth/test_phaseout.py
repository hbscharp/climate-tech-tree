import unittest
from dataclasses import replace

from heating import HeatHour, heat_hours
from phaseout import Heater, Reading, Remedy, enforce
from validate import load


class Phaseout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.phaseout-schedule', 'earth.asset-register', 'earth.delivery-staff'}
        self.old = Heater(2035, 25, True, Reading(6, 6, 7, 1.5))
        self.new = Heater(2050, 20, False, Reading(6, 6, 2, .4))
        self.work = Remedy(self.new, 1000, 1000, 300)
        self.args = dict(region=self.region, stock={'A': self.old}, orders={'A': self.work},
                         year=2050, deadline=2050, rule='retirement', priority='A', inspections=1, installers=1)

    def check(self, **changes):
        return enforce(self.catalogue, **(self.args | changes))

    def test_regional_gates(self):
        for item in self.region:
            self.assertEqual(self.check(region=self.region - {item}), {'blockers': [item]})

    def test_sales_rule_preserves_installed_stock(self):
        p = self.check(rule='sales')
        self.assertFalse(p['completed'])
        self.assertEqual(p['homes']['A']['result'], 'not subject')
        self.assertEqual(p['homes']['A']['stranded_years'], 0)
        self.assertEqual((p['operating_kg'], p['embodied_kg']), (1.5, 0))

    def test_sales_rule_blocks_restricted_purchase_at_expiry(self):
        offer = replace(self.work, heater=replace(self.old, installed=2060))
        p = self.check(rule='sales', year=2060, orders={'A': offer})
        self.assertEqual(p['deferred']['A'], 'restricted equipment')
        self.assertEqual(p['unserved_kwh_th'], 6)
        self.assertEqual(p['cost'], 0)

    def test_natural_replacement_has_no_stranded_years(self):
        offer = replace(self.work, heater=replace(self.new, installed=2060))
        p = self.check(rule='sales', year=2060, orders={'A': offer}, inspections=0)
        self.assertEqual(p['completed'], ('A',))
        self.assertEqual(p['homes']['A']['stranded_years'], 0)

    def test_deadline_and_actual_stranding(self):
        before = self.check(year=2049, orders={})
        self.assertEqual(before['homes']['A']['result'], 'not subject')
        p = self.check()
        self.assertEqual(p['homes']['A']['initial'], 'breach')
        self.assertEqual(p['homes']['A']['stranded_years'], 10)
        self.assertEqual((p['cost'], p['embodied_kg'], p['operating_kg']), (1000, 300, .4))

    def test_conversion_preserves_lifetime_at_threshold(self):
        converted = replace(self.old, reading=Reading(6, 6, 5, .75))
        work = Remedy(converted, 200, 200, 20, conversion=True)
        p = self.check(rule='performance', limit_kg_kwh_th=.125, orders={'A': work})
        self.assertEqual(p['homes']['A']['result'], 'pass')
        self.assertEqual(p['homes']['A']['heater'].end, 2060)
        self.assertEqual(p['homes']['A']['stranded_years'], 0)

    def test_failed_conversion_charged_and_still_open(self):
        work = Remedy(replace(self.old, reading=Reading(6, 2, 3, .5)), 200, 200, 20, conversion=True)
        p = self.check(rule='performance', limit_kg_kwh_th=.125, orders={'A': work})
        self.assertEqual(p['homes']['A']['result'], 'breach')
        self.assertEqual((p['cost'], p['embodied_kg'], p['unserved_kwh_th']), (200, 20, 4))

    def test_exception_expires_and_does_not_use_inspector(self):
        p = self.check(stock=dict.fromkeys('AB', self.old), priority='AB', exceptions={'A': (2050, 2051)})
        self.assertEqual(p['inspected'], ('B',))
        self.assertEqual(p['homes']['A']['result'], 'exempt')
        later = self.check(year=2051, exceptions={'A': (2050, 2051)}, orders={})
        self.assertEqual(later['homes']['A']['result'], 'breach')

    def test_exception_does_not_extend_physical_life(self):
        p = self.check(year=2060, exceptions={'A': (2050, 2061)}, orders={})
        self.assertEqual(p['homes']['A']['result'], 'expired')
        self.assertEqual(p['unserved_kwh_th'], 6)

    def test_unchecked_is_not_a_pass(self):
        p = self.check(inspections=0, shutdown=True)
        self.assertEqual(p['homes']['A']['result'], 'unchecked')
        self.assertEqual(p['operating_kg'], 1.5)
        self.assertFalse(p['completed'])

    def test_distinct_queues_and_funding(self):
        orders = dict.fromkeys('ABCD', self.work)
        orders['A'] = replace(self.work, funds=999)
        p = self.check(stock=dict.fromkeys('ABCD', self.old), priority='ABCD', orders=orders, inspections=3)
        self.assertEqual(p['completed'], ('B',))
        self.assertEqual(p['deferred'], {'A': 'funding', 'C': 'installer', 'D': 'no corrective order'})
        self.assertEqual(p['homes']['C']['stranded_years'], 0)
        self.assertEqual(p['operating_kg'], 4.9)

    def test_stop_order_is_not_a_replacement(self):
        p = self.check(installers=0, shutdown=True)
        self.assertTrue(p['homes']['A']['stopped'])
        self.assertEqual((p['operating_kg'], p['unserved_kwh_th'], p['embodied_kg']), (0, 6, 0))
        self.assertEqual(p['homes']['A']['result'], 'breach')

    def test_commissioned_pump_with_feeder_constraint(self):
        site = {'earth.feeder-import', 'earth.air-pump'}
        rows = heat_hours(self.catalogue, site, 'earth.air-pump', [HeatHour(6, 1, 3, 6, 45)])
        work = replace(self.work, heater=replace(self.new, reading=Reading.electric(rows, .2)))
        p = self.check(orders={'A': work})
        self.assertEqual(p['homes']['A']['result'], 'pass')
        self.assertEqual((p['unserved_kwh_th'], p['operating_kg']), (3, .2))
        self.assertEqual(p['homes']['A']['input_kwh'], 1)

    def test_invalid_rules_and_records(self):
        for change in [dict(rule='performance'), dict(limit_kg_kwh_th=.2), dict(priority='AA'),
                       dict(inspections=-1), dict(installers=True), dict(exceptions={'A': (2050, 2050)}),
                       dict(orders={'A': replace(self.work, conversion=True)}),
                       dict(orders={'A': replace(self.work, heater=replace(self.new, reading=Reading(5, 5, 2, .4)))})]:
            with self.assertRaises(ValueError):
                self.check(**change)
        with self.assertRaises(ValueError):
            Reading(6, 7, 1, .2)
