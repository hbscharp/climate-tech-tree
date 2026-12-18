import unittest
from dataclasses import replace

from frontier import Portfolio, Stewardship, coverage, study
from storage import Store
from validate import load


class Frontier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        battery = Store('earth.battery-dispatch', 1000, 1250, 1000, .8)
        self.land = Portfolio((2500, 0, 2500, 0), .9, 0, 240, 120, battery)
        self.space = Portfolio((2000, 2000, 0, 2000), .5, 1, 200, 100)
        self.duties = Stewardship(True, True, 40)
        self.region = {'earth.grid-need', 'earth.lifecycle-estimate', 'earth.independent-review'}
        self.inputs = dict(region=self.region, site={'earth.battery'}, demand_kw=(1000,) * 4,
                           terrestrial=self.land, orbital=self.space, stewardship=self.duties,
                           backup_kw=(1000,) * 4, backup_cost_mwh=80, backup_kg_co2e_mwh=400)

    def compare(self, **changes):
        return study(self.catalogue, **(self.inputs | changes))

    def test_service_fallback_is_specific_and_not_additive(self):
        need = {1: {'observation', 'communication', 'navigation'}}
        row = coverage(need, {1: {'navigation'}}, {1: {'communication', 'navigation'}})[1]
        self.assertEqual(row, dict(primary={'navigation'}, fallback={'communication'}, missing={'observation'}))

    def test_require_explicit_gaps(self):
        with self.assertRaises(ValueError):
            coverage({1: {'observation'}}, {}, {1: set()})
        self.assertEqual(coverage({1: {'observation'}}, {1: set()}, {1: set()})[1]['missing'], {'observation'})

    def test_power_not_a_satellite_service(self):
        with self.assertRaises(ValueError):
            coverage({1: {'power'}}, {1: set()}, {1: set()})

    def test_regional_study_gates(self):
        for item in self.region:
            self.assertEqual(self.compare(region=self.region - {item}), {'blockers': [item]})

    def test_equal_service_cost_and_emissions(self):
        result = self.compare()
        self.assertTrue(result['matched'])
        self.assertEqual(result['orbital_premium_mwh'], 40)
        for name, cost, emissions in [('terrestrial', 60, 30), ('orbital', 100, 225)]:
            bid = result[name]
            self.assertEqual((bid['delivered_mwh'], bid['cost_mwh'], bid['kg_co2e_mwh']), (4, cost, emissions))

    def test_construction_distinct_from_outage(self):
        result = self.compare()
        self.assertEqual(result['forgone_clean_mwh'], 1)
        self.assertEqual(result['orbital']['backup_mwh'], 2)
        self.assertEqual(result['orbital']['delivery_loss_kwh'], 2000)
        self.assertEqual(result['orbital']['clean_kwh'], [0, 1000, 0, 1000])

    def test_storage_and_line_losses(self):
        land = self.compare()['terrestrial']
        self.assertAlmostEqual(land['delivery_loss_kwh'], 500)
        self.assertEqual(land['storage_loss_kwh'], 500)
        self.assertEqual(land['closing_kwh'], 0)
        self.assertEqual(land['backup_mwh'], 0)
        with self.assertRaises(ValueError):
            self.compare(site=set())

    def test_hourly_backup_shortfall(self):
        result = self.compare(backup_kw=(1000, 1000, 500, 1500))
        self.assertFalse(result['matched'])
        self.assertEqual(result['orbital']['unserved_kwh'], [0, 0, 500, 0])
        self.assertIsNone(result['orbital_premium_mwh'])

    def test_terrestrial_shortfall_also_invalidates_comparison(self):
        result = self.compare(terrestrial=replace(self.land, store=None), backup_kw=(1000, 0, 1000, 0))
        self.assertEqual(result['terrestrial']['shortage_hours'], 2)
        self.assertIsNone(result['orbital_premium_mwh'])

    def test_no_delivery_no_unit_price(self):
        result = self.compare(orbital=replace(self.space, delay_hours=99), backup_kw=(0,) * 4)
        self.assertIsNone(result['orbital']['cost_mwh'])
        self.assertEqual(result['forgone_clean_mwh'], 4)

    def test_unresolved_obligations_do_not_erase_evidence(self):
        result = self.compare(stewardship=Stewardship(False, False, 0))
        self.assertTrue(result['matched'])
        self.assertEqual(result['outstanding'], ['debris mitigation', 'funded disposal'])
        self.assertIsNone(result['orbital_premium_mwh'])
        self.assertEqual(result['terrestrial']['cost'], 240)

    def test_optimistic_assumptions_can_reverse_ranking(self):
        proposal = replace(self.space, source_kw=(3000,) * 4, delay_hours=0, cost=160)
        result = self.compare(orbital=proposal)
        self.assertEqual(result['orbital_premium_mwh'], -10)
        self.assertEqual(result['orbital']['curtailed_kwh'], 2000)
        self.assertEqual(result['orbital']['delivered_mwh'], 4)

    def test_bad_boundary(self):
        for changes in [dict(backup_kw=(0,)), dict(demand_kw=(0,) * 4), dict(backup_cost_mwh=-1),
                        dict(orbital=replace(self.space, source_kw=(1, 2)))]:
            with self.assertRaises(ValueError):
                self.compare(**changes)

    def test_bad_assumptions(self):
        for changes in [dict(delay_hours=-1), dict(efficiency=1.1), dict(kg_co2e=float('nan'))]:
            with self.assertRaises(ValueError):
                replace(self.space, **changes)
        with self.assertRaises(ValueError):
            Stewardship(True, None, 0)
