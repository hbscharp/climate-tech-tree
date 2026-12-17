import unittest
from dataclasses import replace
from datetime import date
from math import sqrt

from emissions import Budget, Source, inventory, pathway, reconcile
from materials import kiln_balance
from validate import load


class EmissionsTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.available = {'earth.carbon-budget', 'earth.inventory-evidence'}
        self.budget = Budget(date(2030, 1, 1), 2030, 125, 1.5, .67, 'rapid methane cuts')
        self.updated = replace(self.budget, vintage=date(2032, 6, 1), start_year=2032, remaining_t_co2=100)

    def supply(self, origin, power=20, steel=30):
        kiln = kiln_balance(decomposed_carbonate_t=100, heat_mwh=0, heat_kg_co2e_mwh=0)
        # Final demand in Town buys all products; Port also uses half the power directly.
        return inventory(2030, date(2031, 3, 1), [
            Source('power', 'Port', 'CO2', power, {'Town': .5, 'Port': .5}),
            Source('kiln', origin, 'CO2', kiln['process_co2_t'], {'Town': 1}),
            Source('mill', origin, 'CO2', steel, {'Town': 1}),
            Source('assembly', 'Town', 'CO2', 6, {'Town': 1})])

    def test_outsourcing_moves_emissions_not_final_demand(self):
        domestic = self.supply('Town')
        imported = self.supply('Port')
        self.assertEqual(domestic['territorial_t'], {('Town', 'CO2'): 80, ('Port', 'CO2'): 20})
        self.assertEqual(imported['territorial_t'], {('Town', 'CO2'): 6, ('Port', 'CO2'): 94})
        for row in [domestic, imported]:
            self.assertEqual(row['consumption_t'], {('Town', 'CO2'): 90, ('Port', 'CO2'): 10})
            self.assertEqual(row['net_t'], {'CO2': 100})
            for view in ('territorial_t', 'consumption_t'):
                self.assertEqual(sum(row[view].values()), 100)

    def test_supplier_performance_changes_world_total(self):
        for steel, total in [(10, 80), (50, 120)]:
            row = self.supply('Port', steel=steel)
            self.assertEqual(row['net_t']['CO2'], total)
            self.assertEqual(row['territorial_t']['Town', 'CO2'], 6)
            self.assertEqual(row['consumption_t']['Town', 'CO2'], total - 10)

    def test_no_duplicate_electricity_or_partial_shares(self):
        plant = Source('power', 'Port', 'CO2', 20, {'Town': 1})
        for sources in [[plant, replace(plant, region='Town')], [replace(plant, gas='CO2e')],
                        [replace(plant, shares={'Town': .9})], [replace(plant, shares={'Town': 1, 'Port': 1})],
                        [replace(plant, tonnes=-1)], [replace(plant, gas='CH4', verified_removal=True)], []]:
            with self.assertRaises(ValueError):
                inventory(2030, date(2031, 1, 1), sources)

    def annual(self, year, tonnes, removed=0):
        return inventory(year, date(year + 1, 3, 1), [
            Source('works', 'Town', 'CO2', tonnes, {'Town': 1}),
            Source('works', 'Town', 'CH4', 3, {'Town': 1}),
            Source('air', 'Town', 'CO2', removed, {'Town': 1}, verified_removal=True)])

    def roll(self, reports, **changes):
        args = dict(available=self.available, previous=self.budget, updated=self.updated)
        return reconcile(self.catalogue, reports=reports, **(args | changes))

    def test_budget_revision_is_not_emissions(self):
        reports = [self.annual(2030, 10), self.annual(2031, 8)]
        self.assertEqual(reports[0]['net_t'], {'CO2': 10, 'CH4': 3})
        self.assertEqual(self.roll(reports), dict(spent_t_co2=18, carried_t_co2=107,
                                                  revision_t_co2=-7, remaining_t_co2=100))
        self.assertEqual(self.budget.remaining_t_co2, 125)
        self.assertEqual(self.roll([], updated=replace(self.budget, vintage=date(2030, 2, 1),
                                                       remaining_t_co2=120))['revision_t_co2'], -5)

    def test_removal_and_reversal_are_booked_in_their_own_year(self):
        first = self.annual(2030, 10, removed=12)
        self.assertEqual((first['gross_t']['CO2'], first['removed_t']['CO2'], first['net_t']['CO2']), (10, 12, -2))
        release = inventory(2031, date(2032, 3, 1), [Source('reversal', 'Town', 'CO2', 4, {'Town': 1})])
        self.assertEqual(self.roll([first, release])['spent_t_co2'], 2)

    def test_missing_is_not_zero_and_revisions_replace_prior_reports(self):
        gap = self.annual(2030, None)
        self.assertEqual(gap['gaps'], {('works', 'CO2')})
        first, second = self.annual(2030, 10), self.annual(2031, 8)
        revised = inventory(2030, date(2032, 4, 1), [Source('works', 'Town', 'CO2', 11, {'Town': 1})])
        for reports in [[gap, second], [first], [first, revised, second], [first, self.annual(2032, 8)],
                        [first, second | {'vintage': date(2032, 8, 1)}]]:
            with self.assertRaises(ValueError):
                self.roll(reports)
        self.assertEqual(self.roll([revised, second])['spent_t_co2'], 19)
        self.assertEqual(first['net_t']['CO2'], 10)

    def test_assumptions_and_evidence_gates(self):
        reports = [self.annual(2030, 10), self.annual(2031, 8)]
        for key in self.available:
            with self.assertRaises(ValueError):
                self.roll(reports, available=self.available - {key})
        for changes in [dict(warming_c=2), dict(likelihood=.5), dict(non_co2_path='slow cuts'),
                        dict(vintage=self.budget.vintage)]:
            with self.assertRaises(ValueError):
                self.roll(reports, updated=replace(self.updated, **changes))
        for changes in [dict(likelihood=0), dict(non_co2_path=' '), dict(remaining_t_co2=float('nan'))]:
            with self.assertRaises(ValueError):
                replace(self.budget, **changes)

    def test_equal_net_zero_dates_unequal_cumulative_emissions(self):
        early = pathway(self.budget, {2030: 10, 2040: 5, 2050: 0})
        late = pathway(self.budget, {2030: 10, 2040: 10, 2050: 0})
        self.assertEqual((early['final_rate_t_co2_year'], late['final_rate_t_co2_year']), (0, 0))
        self.assertEqual((early['cumulative_t_co2'], late['cumulative_t_co2']), (100, 150))
        self.assertEqual((early['remaining_t_co2'], late['remaining_t_co2']), (25, -25))
        self.assertEqual((early['peak_excess_t_co2'], late['peak_excess_t_co2']), (0, 25))
        self.assertAlmostEqual(late['years_over_budget'], sqrt(50))

    def test_temporary_excess_between_reporting_dates(self):
        budget = replace(self.budget, remaining_t_co2=16)
        crossing = pathway(budget, {2030: 10, 2040: -10})
        self.assertEqual(crossing, pathway(budget, {2030: 10, 2035: 0, 2040: -10}))
        self.assertEqual(crossing['cumulative_t_co2'], 0)
        self.assertEqual(crossing['peak_excess_t_co2'], 9)
        self.assertAlmostEqual(crossing['years_over_budget'], 6)
        self.assertEqual(budget.remaining_t_co2, 16)

    def test_constant_rates_and_exhausted_budget(self):
        budget = replace(self.budget, remaining_t_co2=0)
        self.assertEqual(pathway(budget, {2030: 0, 2040: 0})['years_over_budget'], 0)
        self.assertEqual(pathway(budget, {2030: 0, 2040: 10})['years_over_budget'], 10)
        debt = replace(budget, remaining_t_co2=-5)
        self.assertEqual(pathway(debt, {2030: -1, 2040: -1})['years_over_budget'], 5)

    def test_invalid_pathway(self):
        for rates in [{}, {2030: 10}, {2031: 10, 2050: 0}, {2030: 10, 2040: float('nan')}]:
            with self.assertRaises(ValueError):
                pathway(self.budget, rates)
