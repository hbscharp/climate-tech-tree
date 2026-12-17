import unittest
from dataclasses import replace
from datetime import date
from math import e

from emissions import Budget, Source, inventory, reconcile
from farm_systems import herd
from farming import Sowing, field_budget, planting
from gases import Bank, Day, methane, nitrous, pulse_remaining, refrigerant
from validate import load


class GasTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.crew = {'earth.methane-crew'}
        self.service = {'earth.refrigerant-service'}
        self.bank = Bank('HFC-134a', 'Port', 100)

    def leak(self, *days, site=None):
        return methane(self.catalogue, self.crew if site is None else site, days, threshold_kg_day=50)

    def test_monitoring_alone_does_not_change_emissions(self):
        cloudy = self.leak(Day(100), Day(), Day(covered=True), Day(), Day())
        visible = self.leak(Day(100, covered=True), *[Day(covered=True)] * 4)
        self.assertEqual([r['detected'] for r in cloudy['days']], [None, None, True, None, None])
        self.assertEqual((cloudy['released_kg'], visible['released_kg']), (500, 500))
        self.assertEqual(visible['active_kg_day'], 100)

    def test_repair_timing_and_local_alternative(self):
        early = self.leak(Day(100, inspect=True, repair=True), Day(inspect=True), Day(), Day(), Day())
        delayed = self.leak(Day(100), Day(), Day(covered=True, inspect=True), Day(repair=True), Day())
        self.assertEqual((early['released_kg'], delayed['released_kg']), (100, 400))
        self.assertEqual(early['days'][1]['followup'], 'clear')
        self.assertFalse(early['awaiting_check'])
        self.assertTrue(delayed['awaiting_check'])

    def test_recurrence_below_survey_threshold(self):
        row = self.leak(Day(50, covered=True, inspect=True, repair=True), Day(),
                        Day(20, covered=True), Day(inspect=True, repair=True), Day(inspect=True))
        self.assertTrue(row['days'][0]['detected'])
        self.assertFalse(row['days'][2]['detected'])
        self.assertIsNone(row['days'][2]['local_kg_day'])
        self.assertEqual(row['days'][3]['followup'], 'recurrence')
        self.assertEqual(row['days'][4]['followup'], 'clear')
        self.assertEqual(row['released_kg'], 90)

    def test_repair_requires_confirmation_and_capacity(self):
        for days in [(), (Day(50, covered=True, repair=True),), (Day(10), Day(10)),
                     (Day(-1),), (Day(inspect=True, repair=True),)]:
            with self.assertRaises(ValueError):
                self.leak(*days)
        with self.assertRaises(ValueError):
            self.leak(Day(50, inspect=True, repair=True), site=set())

    def field(self, **changes):
        crop = planting({'grain': Sowing(1, 100, 100, 2, 60)}, land_ha=1, belt_ha=0,
                        moisture_mm=80, cover_use_mm=0)
        self.assertEqual(crop['edible_t'], 2)
        args = dict(opening_n=20, opening_p=5, applied_nh3=34, recovered_n=0, recovered_p=6,
                    harvest_n=36, harvest_p=8, nitrate_n=2, ammonia_n=1.5, nitrous_n=.5, runoff_p=1)
        return field_budget({'supplied_kg': {'farms': 40}}, crop, **(args | changes))

    def factory(self, field, **changes):
        args = dict(site={'earth.nitrous-equipment'}, generated_kg=10, treated_kg=8, residual_kg=1)
        return nitrous(self.catalogue, field=field, **(args | changes))

    def test_industrial_bypass_does_not_change_the_field(self):
        field = self.field()
        before = self.factory(field, site=set(), treated_kg=0, residual_kg=0)
        after = self.factory(field)
        self.assertEqual((before['industrial_kg'], after['industrial_kg']), (10, 3))
        self.assertEqual((after['bypass_kg'], after['abated_kg']), (2, 7))
        self.assertEqual(before['field_kg'], after['field_kg'])
        self.assertAlmostEqual(after['field_kg'], .5 * 44 / 28)
        self.assertEqual((field['loss_n'], field['closing_n']), (4, 8))

    def test_smaller_nitrous_loss_can_hide_more_leaching(self):
        improved = self.field(nitrous_n=.25, nitrate_n=1)
        displaced = self.field(nitrous_n=.25, nitrate_n=3)
        for field in [improved, displaced]:
            self.assertAlmostEqual(self.factory(field)['field_kg'], .25 * 44 / 28)
            self.assertEqual(field['ammonia_n'], 1.5)
        self.assertEqual((improved['closing_n'], displaced['closing_n']), (9.25, 7.25))

    def test_no_fictitious_abatement(self):
        for changes in [dict(site=set()), dict(treated_kg=11), dict(residual_kg=9), dict(residual_kg=-1)]:
            with self.assertRaises(ValueError):
                self.factory(self.field(), **changes)

    def service_event(self, opening, **changes):
        row = refrigerant(self.catalogue, self.service, opening, **changes)
        closing = row['closing']
        self.assertAlmostEqual(opening.installed_kg + opening.held_kg + changes.get('imported_kg', 0),
                               closing.installed_kg + closing.held_kg + row['released_kg'] + row['destroyed_kg'])
        return row

    def test_recovery_is_not_destruction(self):
        first = self.service_event(self.bank, leaked_kg=5, retired_kg=60, recovered_kg=54, transfer_to='Town')
        self.assertEqual(first['closing'], Bank('HFC-134a', 'Town', 35, 54))
        self.assertEqual((first['released_kg'], first['destroyed_kg'], first['releasing_region']), (11, 0, 'Port'))
        second = self.service_event(first['closing'], reused_kg=10, imported_kg=5, verified_destroyed_kg=30,
                                    leaked_kg=2)
        self.assertEqual(second['closing'], Bank('HFC-134a', 'Town', 48, 14))
        self.assertEqual((second['released_kg'], second['releasing_region']), (2, 'Town'))
        with self.assertRaises(ValueError):
            self.service_event(second['closing'], verified_destroyed_kg=30)

    def test_unrecovered_retirement_and_technician_gate(self):
        lost = refrigerant(self.catalogue, set(), self.bank, leaked_kg=5, retired_kg=60)
        self.assertEqual(lost['released_kg'], 65)
        with self.assertRaises(ValueError):
            refrigerant(self.catalogue, set(), self.bank, retired_kg=60, recovered_kg=54)
        for changes in [dict(leaked_kg=101), dict(retired_kg=99, leaked_kg=2), dict(recovered_kg=1),
                        dict(reused_kg=1), dict(verified_destroyed_kg=1), dict(transfer_to='')]:
            with self.assertRaises(ValueError):
                self.service_event(self.bank, **changes)
        with self.assertRaises(ValueError):
            Bank('mixed', 'Port', 10)

    def test_inventory_by_gas_and_co2_only_ledger(self):
        farm = herd(residues_t=100, retained_t=50, fed_t=30, fuel_t=20, forage_t=90,
                    reserve_t=20, imports_t=0, animals=100, feed_t_head=1, enteric_kg_head=20,
                    storage_ch4_kg=100, excreted_p_kg_head=.4, collected_fraction=.5, storage_loss_p_kg=2)
        plant = self.factory(self.field())
        sources = [Source('power', 'Town', 'CO2', 10, {'Town': 1})]
        for key, gas, kg in [('herd', 'CH4', farm['enteric_ch4_kg']), ('manure', 'CH4', farm['storage_ch4_kg']),
                             ('waste', 'CH4', self.leak(Day(100))['released_kg']),
                             ('field', 'N2O', plant['field_kg']), ('factory', 'N2O', plant['industrial_kg'])]:
            sources.append(Source(key, 'Town', gas, kg / 1000, {'Town': 1}))
        for gas, leak in [('HFC-32', 2), ('HFC-134a', 5)]:
            row = self.service_event(replace(self.bank, gas=gas), leaked_kg=leak)
            sources.append(Source('market', row['releasing_region'], gas, row['released_kg'] / 1000, {'Port': 1}))
        report = inventory(2030, date(2031, 1, 1), sources)
        totals = report['net_t']
        self.assertAlmostEqual(totals['CH4'], 2.2)
        self.assertAlmostEqual(totals['N2O'], (3 + .5 * 44 / 28) / 1000)
        self.assertEqual((totals['HFC-32'], totals['HFC-134a']), (.002, .005))
        before = Budget(date(2030, 1, 1), 2030, 125, 1.5, .67, 'rapid methane cuts')
        after = replace(before, vintage=date(2031, 2, 1), start_year=2031, remaining_t_co2=115)
        ledger = reconcile(self.catalogue, {'earth.carbon-budget', 'earth.inventory-evidence'}, before, after, [report])
        self.assertEqual((ledger['spent_t_co2'], ledger['revision_t_co2']), (10, 0))

    def test_lifetime_is_not_a_warming_metric(self):
        for gas, lifetime in [('CH4', 10), ('N2O', 100)]:
            remaining = pulse_remaining(gas, released_kg=100, years=10, lifetime_years=lifetime)
            self.assertAlmostEqual(remaining, 100 * e ** (-10 / lifetime))
        for gas in ['CO2', 'CO2e']:
            with self.assertRaises(ValueError):
                pulse_remaining(gas, released_kg=100, years=10, lifetime_years=10)
