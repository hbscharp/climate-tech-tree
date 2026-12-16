import unittest

from storage import Hour, dispatch_hours
from validate import load
from water import Stores, season
from water_services import catchment, desalination, effluent, potable


class WaterServiceTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.site = {'earth.distribution-mains', 'earth.reuse-link',
                     'earth.desalination-plant', 'earth.rain-store'}

    def district(self, **changes):
        args = dict(site=self.site, source_m3=120, treatment_m3=100, demand_m3=90, leakage=.2,
                    quality_passed=True, pressure_ok=True, unbilled_m3=10)
        return potable(self.catalogue, **(args | changes))

    def test_leaks_not_billing(self):
        row = self.district()
        self.assertEqual((row['withdrawn_m3'], row['leaked_m3'], row['delivered_m3']), (100, 20, 80))
        self.assertEqual((row['billed_m3'], row['verified_m3'], row['unmet_m3']), (70, 80, 10))
        self.assertEqual(self.district(unbilled_m3=0)['unmet_m3'], 10)
        self.assertEqual(self.district(leakage=.1)['unmet_m3'], 0)
        self.assertEqual(self.district(leakage=0)['withdrawn_m3'], 90)

    def test_verification_and_interruptions(self):
        for change in [dict(pressure_ok=False), dict(quality_passed=False)]:
            row = self.district(**change)
            self.assertEqual((row['delivered_m3'], row['verified_m3'], row['unmet_m3']), (80, 0, 90))
        self.assertEqual(self.district(treatment_m3=0, unbilled_m3=0)['unmet_m3'], 90)

    def batch(self, **changes):
        args = dict(site=self.site, collected_m3=50, residual_m3=10, reuse_demand_m3=30,
                    link_limit_m3=30, reuse_passed=True, discharge_passed=True)
        result = effluent(self.catalogue, **(args | changes))
        self.assertEqual(sum(result.values()), args['collected_m3'])
        return result

    def test_reuse_can_displace_a_return_not_a_withdrawal(self):
        # External city effluent enters upstream of the freshwater intake. Both end uses
        # consume their entire allocation; there is no second farm return in this case.
        for demand, displaced, gauge, gap in [(0, 0, 80, 0), (30, 30, 80, 0), (30, 0, 50, 30)]:
            batch = self.batch(reuse_demand_m3=demand)
            fresh = 60 - displaced
            river = season(self.catalogue, set(), opening=Stores(), inflow_m3=100 + batch['river_return_m3'],
                           diversion_m3=fresh, permit_m3=60, crop_m3=fresh, evaporation_m3=0, minimum_m3=80)
            self.assertEqual((river['usable_m3'], river['shortfall_m3']), (gauge, gap))
            self.assertEqual(100 + 50, gauge + fresh + batch['reused_m3'] + batch['residual_m3'])

    def test_reuse_is_optional_and_standards_are_independent(self):
        self.assertEqual(self.batch(site=set(), reuse_demand_m3=0)['river_return_m3'], 40)
        self.assertEqual(self.batch(reuse_passed=False)['river_return_m3'], 40)
        self.assertEqual(self.batch(link_limit_m3=15)['river_return_m3'], 25)
        self.assertEqual(self.batch(discharge_passed=False)['held_m3'], 10)
        self.assertEqual(self.batch(discharge_passed=False, reuse_passed=False)['held_m3'], 40)

    def coast(self, power=(80, 80, 0, 0), **changes):
        # Dedicate only the otherwise curtailed energy after serving 10 kW of prior load.
        grid = dispatch_hours(self.catalogue, set(), None, [Hour(kw + 10, 10) for kw in power])
        args = dict(site=self.site, capacity_m3_h=20, recovery=.4, kwh_m3=4,
                    intake_m3_h=50, brine_m3_h=30, tank_m3=20, opening_m3=0)
        args.update(changes)
        rows = desalination(self.catalogue, hours=[(r['curtailed_kwh'], 10) for r in grid], **args)
        stored = args['opening_m3']
        for offer, row in zip(power, rows):
            self.assertAlmostEqual(row['intake_m3'], row['brine_m3'] + row['product_m3'])
            self.assertAlmostEqual(offer, row['used_kwh'] + row['unused_kwh'])
            self.assertAlmostEqual(stored + row['product_m3'], row['supplied_m3'] + row['closing_m3'])
            self.assertEqual(row['supplied_m3'] + row['unmet_m3'], 10)
            stored = row['closing_m3']
        return rows

    def test_product_storage_not_electrical_storage(self):
        for tank, served, energy in [(0, 20, 80), (10, 30, 120), (20, 40, 160)]:
            rows = self.coast(tank_m3=tank)
            self.assertEqual(sum(r['supplied_m3'] for r in rows), served)
            self.assertEqual(sum(r['used_kwh'] for r in rows), energy)
            self.assertEqual(rows[-1]['closing_m3'], 0)
        self.assertEqual([r['closing_m3'] for r in rows], [10, 20, 10, 0])
        self.assertAlmostEqual(sum(r['brine_m3'] for r in rows), 60)
        self.assertAlmostEqual(sum(r['intake_m3'] for r in rows), 100)
        service = self.district(source_m3=rows[-1]['supplied_m3'], demand_m3=10, unbilled_m3=0)
        self.assertEqual(service['verified_m3'], 8)

    def test_same_energy_late_cannot_repair_earlier_shortage(self):
        late = self.coast(power=(0, 0, 80, 80))
        self.assertEqual(sum(r['unmet_m3'] for r in late), 20)
        self.assertEqual(late[-1]['closing_m3'], 20)
        replenished = self.coast(power=(0, 0, 80, 80), opening_m3=20)
        self.assertEqual(sum(r['unmet_m3'] for r in replenished), 0)
        self.assertEqual(replenished[-1]['closing_m3'], 20)

    def test_intake_discharge_plant_and_energy_limits(self):
        for change in [dict(intake_m3_h=25), dict(brine_m3_h=15), dict(capacity_m3_h=10), dict(kwh_m3=8)]:
            self.assertAlmostEqual(self.coast(**change)[0]['product_m3'], 10)
        self.assertEqual(self.coast(brine_m3_h=0)[0]['used_kwh'], 0)

    def tank(self, **changes):
        args = dict(site=self.site, capacity_m3=100, opening_m3=60, runoff_m3=0,
                    capture_limit_m3=100, evaporation_m3=0, claims={})
        args.update(changes)
        row = catchment(self.catalogue, **args)
        withdrawals = sum(q for k, q in row['releases_m3'].items() if k != 'environment')
        self.assertAlmostEqual(args['opening_m3'] + args['runoff_m3'],
                               row['closing_m3'] + row['gauge_m3'] + withdrawals + row['evaporated_m3'])
        self.assertEqual(row['headroom_m3'] + row['closing_m3'], args['capacity_m3'])
        return row

    def test_drought_reserve_versus_storm_headroom(self):
        for opening, spill, unmet in [(100, 40, 0), (60, 0, 30)]:
            storm = self.tank(opening_m3=opening, runoff_m3=40)
            self.assertEqual(storm['spill_m3'], spill)
            first = self.tank(opening_m3=opening, evaporation_m3=5, claims={'essential': 40})
            second = self.tank(opening_m3=first['closing_m3'], evaporation_m3=5, claims={'essential': 40})
            self.assertEqual(second['unmet_m3']['essential'], unmet)

    def test_bypass_and_spill_count_toward_flow_once(self):
        row = self.tank(opening_m3=90, runoff_m3=40, capture_limit_m3=25,
                        claims={'environment': 35, 'essential': 10})
        self.assertEqual((row['bypass_m3'], row['spill_m3'], row['captured_m3']), (15, 15, 10))
        self.assertEqual((row['releases_m3']['environment'], row['gauge_m3'], row['closing_m3']), (5, 35, 85))

    def test_scarcity_follows_explicit_priority(self):
        for claims, gaps in [({'environment': 30, 'essential': 40, 'farm': 20}, (0, 10, 20)),
                             ({'essential': 40, 'farm': 20, 'environment': 30}, (30, 0, 0))]:
            row = self.tank(claims=claims)
            self.assertEqual(tuple(row['unmet_m3'][k] for k in ('environment', 'essential', 'farm')), gaps)
        self.assertEqual(self.tank(evaporation_m3=80)['evaporated_m3'], 60)

    def test_site_gates_and_impossible_inputs(self):
        for run in [self.district, self.batch, self.coast, self.tank]:
            with self.assertRaises(ValueError):
                run(site=set())
        for run, change in [(self.district, dict(leakage=1)), (self.district, dict(unbilled_m3=90)),
                            (self.district, dict(quality_passed=1)), (self.batch, dict(residual_m3=51)),
                            (self.coast, dict(recovery=1)), (self.coast, dict(opening_m3=21)),
                            (self.coast, dict(power=())), (self.tank, dict(claims={'unknown': 1})),
                            (self.tank, dict(opening_m3=101)), (self.tank, dict(runoff_m3=float('nan')))]:
            with self.assertRaises(ValueError):
                run(**change)
