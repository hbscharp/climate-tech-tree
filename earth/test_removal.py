import unittest
from dataclasses import replace

from removal import Inputs, Registry, Stream, extract, hub, mineral
from validate import load


class RemovalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.site = {'earth.air-contactor', 'earth.mineral-evidence', 'earth.carbon-link',
                    'earth.injection-site'}

    def air(self, **changes):
        args = dict(site=self.site, nameplate_t=200, available=Inputs(100, 400, 600, 40),
                    per_t=Inputs(.5, 2, 3, .2), destination_t=200, fuel_t=0, supply_co2_per_t=.2)
        return extract(self.catalogue, **(args | changes))

    def route(self, streams, **changes):
        args = dict(year=2050, pool='basin', transport_t=800, injection_t=800, remaining_t=1000)
        return hub(self.catalogue, self.site, streams, **(args | changes))

    def district(self, intensity=.2):
        air = self.air(supply_co2_per_t=intensity)
        result = self.route([Stream('kiln', 'industrial', 600, 10/600, 590, 40),
                             Stream('fans', 'air', air['separated_t'], 10/200, 190, air['supply_t'])])
        kiln, fans = result['rows'].values()
        stack = 700 - kiln['separated_t']
        supply = kiln['lot'].supply_t + fans['lot'].supply_t
        net = stack + kiln['shortfall_t'] + fans['shortfall_t'] + supply - air['gross_t']
        self.assertAlmostEqual(net, 700 + supply - kiln['retained_t'] - fans['retained_t'])
        return kiln['lot'], fans['lot'], net

    def test_equal_service_cement_district(self):
        kiln, fans, net = self.district()
        kiln_net = 700 - kiln.retained_t + kiln.supply_t
        self.assertEqual([1000 - 700, 700 - kiln_net, kiln_net, net], [300, 550, 150, 0])
        self.assertEqual(kiln.retained_t + fans.retained_t, 780)
        self.assertEqual((kiln.eligible_t, fans.eligible_t), (0, 150))

    def test_dirty_energy(self):
        _, fans, net = self.district(1)
        self.assertEqual((fans.eligible_t, fans.supply_t - fans.retained_t, net), (0, 10, 160))

    def test_resource_limits_and_actual_consumption(self):
        full = self.air()['used']
        for field, amount in vars(full).items():
            with self.subTest(resource=field):
                row = self.air(available=replace(full, **{field: amount/2}))
                self.assertEqual(row['gross_t'], 100)
                self.assertEqual(row['used'], Inputs(50, 200, 300, 20))
                self.assertEqual(row['supply_t'], 20)
        self.assertEqual(self.air(nameplate_t=15)['gross_t'], 15)
        self.assertEqual(self.air(destination_t=0)['supply_t'], 0)
        with self.assertRaises(ValueError):
            self.air(site=set())

    def test_fuel_returns_to_air(self):
        air = self.air(destination_t=0, fuel_t=100)
        self.assertEqual(air['separated_t'], 0)
        self.assertEqual(air['fuel_return_t'] + air['supply_t'] - air['gross_t'], 20)

    def rock(self, **changes):
        args = dict(site=self.site, project='rock', origin='air', year=2050, pool='field',
                    capacity_t=100, reacted_t=20, retained_t=15, verified_t=12,
                    contaminated=False, grinding_t=3, freight_t=2, monitoring_t=1)
        return mineral(self.catalogue, **(args | changes))

    def test_mineral_origin_and_uncertainty(self):
        air = self.rock()
        self.assertEqual((air.retained_t - air.supply_t, air.eligible_t), (9, 6))
        self.assertEqual(self.rock(origin='industrial').eligible_t, 0)
        self.assertEqual(self.rock(contaminated=True, verified_t=0).retained_t, 15)
        self.assertEqual(self.rock(reacted_t=0, retained_t=0, verified_t=0).eligible_t, 0)

    def test_mineral_evidence_and_bounds(self):
        for change in [dict(site=set()), dict(contaminated=True), dict(reacted_t=101),
                       dict(retained_t=21), dict(verified_t=16), dict(freight_t=-1)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.rock(**change)

    def test_priority_and_shared_limits(self):
        streams = [Stream(origin, origin, 40, 0, 0, 2) for origin in ('industrial', 'biogenic', 'air')]
        for field in ('transport_t', 'injection_t', 'remaining_t'):
            for order in (streams, streams[::-1]):
                with self.subTest(limit=field, first=order[0].origin):
                    result = self.route(order, **{field: 60})
                    rows = list(result['rows'].values())
                    self.assertEqual(result[field], 0)
                    self.assertEqual([r['retained_t'] for r in rows], [40, 20, 0])
                    self.assertEqual(rows[0]['lot'].origin, order[0].origin)
                    vent = 'source_vent_t' if field == 'transport_t' else 'destination_vent_t'
                    self.assertEqual(sum(r[vent] for r in rows), 60)
                    self.assertEqual(sum(r['lot'].eligible_t for r in rows), 0)

    def test_hub_rejects_duplicate_and_unbacked_verification(self):
        gas = Stream('mill', 'biogenic', 40, .25, 30, 0)
        row, = self.route([gas])['rows'].values()
        self.assertEqual(row['lot'].eligible_t, 0)
        with self.assertRaises(ValueError):
            self.route([gas, gas])
        with self.assertRaises(ValueError):
            self.route([gas], remaining_t=29)

    def test_insolvency_after_retirement(self):
        kiln, fans, net = self.district()
        book = Registry()
        book.register(kiln, 'works', reserve=0)
        book.register(fans, 'operator', reserve=10, issue_t=150)
        book.retire(fans.key, 2050, 150)
        book.transfer(fans.key, 2079, None)
        event = book.release(fans.key, 2080, 'leak', 60, repair_cost=25)
        self.assertEqual((event['year'], event['owner'], net + event['emitted_t']), (2080, None, 60))
        self.assertEqual((event['paid'], event['unfunded']), (10, 15))
        book.transfer(fans.key, 2081, 'trust')
        row = book.records[fans.key]
        self.assertEqual((row['owner'], row['replacement_t'], row['reserve']), ('trust', 60, 0))
        self.assertEqual(sum(r['retained_t'] for r in book.records.values()), 720)
        self.assertEqual(row['lot'].retained_t, 190)

    def test_claim_buffer_is_not_physical_protection(self):
        lot = self.rock()
        book = Registry()
        book.register(lot, 'co-op', reserve=0, issue_t=4)
        book.release(lot.key, 2051, 'one', 2)
        self.assertEqual(book.records[lot.key]['replacement_t'], 0)
        book.release(lot.key, 2052, 'two', 3)
        self.assertEqual(book.records[lot.key]['replacement_t'], 3)
        with self.assertRaises(ValueError):
            book.retire(lot.key, 2052, 2)

    def test_invalid_registry_events_do_not_change_stock(self):
        lot = self.rock()
        book = Registry()
        with self.assertRaises(ValueError):
            book.register(lot, 'owner', reserve=1, issue_t=7)
        book.register(lot, 'owner', reserve=1, issue_t=6)
        with self.assertRaises(ValueError):
            book.register(lot, 'other', reserve=1)
        book.release(lot.key, 2052, 'loss', 1)
        for year, event, mass in [(2052, 'loss', 1), (2051, 'old', 1), (2053, 'big', 15),
                                  (2053, 'bad', float('nan'))]:
            with self.assertRaises(ValueError):
                book.release(lot.key, year, event, mass)
        self.assertEqual(book.records[lot.key]['retained_t'], 14)
        self.assertEqual(book.year, 2052)


if __name__ == '__main__':
    unittest.main()
