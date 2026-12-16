import unittest

from freight import rail_slots
from heating import district_hour
from materials import concrete_plan, joint_clinker, kiln_balance
from steel import Lot, steel_plan
from transition import capture_chain, conversion
from validate import load


class TransitionTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.route = {'earth.separator', 'earth.carbon-link', 'earth.injection-site'}

    def capture(self, **changes):
        kiln = kiln_balance(decomposed_carbonate_t=100, heat_mwh=40, heat_kg_co2e_mwh=250)
        args = dict(site=self.route, kiln=kiln, fraction=.9, separator_t=50, power_mwh=30,
                    water_m3=100, mwh_t=.5, water_m3_t=2, grid_kg_mwh=500, transport_t=30,
                    loss_fraction=.02, injection_t=25, remaining_t=100, released_t=1, verified_t=20)
        return capture_chain(self.catalogue, **(args | changes))

    def test_balanced_route(self):
        r = self.capture()
        for key, expected in dict(generated_t=44, separated_t=39.6, shipped_t=30, received_t=29.4,
                                  injected_t=25, remaining_t=75, retained_t=24, verified_t=20,
                                  power_mwh=19.8, water_m3=79.2, penalty_co2e_t=9.9,
                                  total_co2e_t=39.9, avoided_co2e_t=14.1,
                                  verified_net_co2e_t=10.1, removal_t=0).items():
            self.assertAlmostEqual(r[key], expected)
        self.assertAlmostEqual(sum(r[k] for k in ('bypass_t', 'source_vent_t', 'transit_loss_t',
                                                   'destination_vent_t', 'released_t', 'retained_t')), 44)

    def test_bypass_and_full_route(self):
        bypass = self.capture(site=set(), fraction=0, released_t=0, verified_t=0)
        self.assertEqual(bypass['total_co2e_t'], 54)
        full = self.capture(transport_t=50, loss_fraction=0, injection_t=50, released_t=0, verified_t=39.6)
        self.assertAlmostEqual(full['total_co2e_t'], 24.3)
        self.assertEqual(full['removal_t'], 0)

    def test_dirty_power_and_injection_outage(self):
        outage = self.capture(injection_t=0, released_t=0, verified_t=0)
        self.assertAlmostEqual(outage['total_co2e_t'], 63.9)
        self.assertLess(self.capture(grid_kg_mwh=1300)['avoided_co2e_t'], 0)

    def test_evidence_does_not_change_physics(self):
        unverified = self.capture(verified_t=0)
        self.assertEqual(unverified['total_co2e_t'], self.capture()['total_co2e_t'])
        self.assertAlmostEqual(unverified['verified_net_co2e_t'], -9.9)

    def test_independent_limits(self):
        for change in [dict(power_mwh=5), dict(water_m3=20), dict(separator_t=10),
                       dict(transport_t=10), dict(injection_t=10), dict(remaining_t=10)]:
            r = self.capture(**change, loss_fraction=0, released_t=0, verified_t=0)
            self.assertEqual(r['injected_t'], 10)

    def test_impossible_claims_and_missing_assets(self):
        for change in [dict(released_t=26, verified_t=0), dict(verified_t=25), dict(fraction=1.2),
                       dict(water_m3_t=0), dict(loss_fraction=-.1), dict(power_mwh=float('nan'))]:
            with self.assertRaises(ValueError):
                self.capture(**change)
        for asset in self.route:
            with self.assertRaises(ValueError):
                self.capture(site=self.route - {asset})

    def test_anchor_closure(self):
        site = {'earth.exchange-link', 'earth.heating-mains', 'earth.heat-exchanger',
                'earth.slag-evidence', 'earth.concrete-design', 'earth.scrap-grading', 'earth.arc-furnace'}
        region = {'earth.rail-paths', 'earth.rail-operations', 'earth.rail-transfer'}
        plan = steel_plan(self.catalogue, site, [Lot('scrap', 500, 'scrap', True)], demand_t=450,
                          scrap_yield=.9, hydrogen_share=0, grid_kg_mwh=50, power_mwh=1500,
                          furnace_t=450, conventional_t=0, hydrogen_t=0)
        for running in (True, False):
            heat = district_hour(self.catalogue, site, demand_kw_th=450, source_kw_th=600 if running else 0,
                                 supply_c=60, required_c=55, mains_kw_th=500, loss_fraction=.1,
                                 recovered=True, internal_reuse_kw_th=100 if running else 0)
            self.assertEqual(heat['unserved_kwh_th'], 0 if running else 450)
            requests = {'mill': ('earth.rail-freight', 'noon')} if running else {}
            requests['local'] = ('earth.passenger-rail', 'noon')
            rail = rail_slots(self.catalogue, region, {'noon'}, requests)
            self.assertEqual(rail['assigned'], {'mill' if running else 'local': 'noon'})
            joint = joint_clinker(self.catalogue, site, plan, completed_scrap_t=450 if running else 0,
                                  clean_paste_t=60, flux_t_per_steel_t=.1, slag_t_per_paste_t=.8,
                                  qualified_fraction=.9, road_slag_t=6 if running else 0, incremental_mwh_t=.1)
            self.assertEqual(joint['clinker_t'], 27 if running else 0)
            concrete = concrete_plan(self.catalogue, site, volume_m3=900, binder_kg_m3=270,
                                     clinker_fraction=.6, life_years=60, horizon_years=60, qualified=True,
                                     substitutes_t=100, recovered_t=joint['clinker_t'], virgin_capacity_t=120)
            self.assertEqual(concrete['feasible'], running)
            if not running:
                self.assertAlmostEqual(concrete['shortfall']['virgin_t'], 25.8)

    def schedule(self, **changes):
        args = dict(site={'earth.replacement-line'}, years=6, orders_t=1000, old_last=2,
                    qualified_year=3, grid_year=5, new_capacity_t=1000, import_limit_t=0,
                    replacement_fraction=.75)
        return conversion(self.catalogue, **(args | changes))

    def test_grid_delay_and_bridges(self):
        for change, emissions, imported, missed in [({'grid_year': 3}, 5600, 0, 0),
                ({'old_last': 4}, 8800, 0, 0), ({'import_limit_t': 1000}, 7600, 2000, 0),
                ({'import_limit_t': 500}, 6200, 1000, 1000), ({}, 4800, 0, 2000)]:
            r = self.schedule(**change)['total']
            self.assertEqual((r['co2e_t'], r['imports_t'], r['missed_t']), (emissions, imported, missed))
            self.assertEqual(r['local_t'] + imported + missed, 6000)

    def test_income_is_not_output(self):
        supported = self.schedule(import_limit_t=1000)['total']
        self.assertEqual(supported['income_support'], 150000)
        self.assertEqual(supported['wages'], 400000)
        self.assertEqual(supported['municipal_receipts'], 40000)
        self.assertEqual(supported['workforce_years_lost'], 2)
        self.assertEqual(supported | {'income_support': 0},
                         self.schedule(import_limit_t=1000, replacement_fraction=0)['total'])

    def test_overlap_and_product_qualification(self):
        row = self.schedule(old_last=5, new_capacity_t=600)['annual'][4]
        self.assertEqual((row['old_t'], row['new_t'], row['wages']), (400, 600, 100000))
        self.assertEqual(self.schedule(qualified_year=5, grid_year=3), self.schedule())

    def test_invalid_conversion(self):
        for change in [dict(site=set()), dict(old_last=-1), dict(grid_year=2.5),
                       dict(replacement_fraction=1.1), dict(orders_t=0)]:
            with self.assertRaises(ValueError):
                self.schedule(**change)
