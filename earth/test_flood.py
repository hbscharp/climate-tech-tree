import unittest
from dataclasses import replace

from flood import Hydrograph, RiverState, UrbanState, drainage, exposure, river
from pilot import missing
from validate import load


class FloodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.site = {'earth.storm-outlet', 'earth.rain-store', 'earth.river-defence-line',
                    'earth.connected-plain'}
        cls.rain = Hydrograph('bridge', 'upper', 10, (120, 0, 0))
        cls.local = Hydrograph('bridge', 'tributary', 10, (40, 0, 0))
        cls.park = dict(storage_m3=60, intake_m3_h=60, release_m3_h=30)
        cls.plain = dict(plain_capacity_m3=60, inlet_m3_h=60, return_m3_h=30)

    def urban(self, **changes):
        args = dict(site=self.site, runoff=self.rain, opening=UrbanState(), drain_m3_h=120,
                    blocked=(0, 0, 0))
        args.update(changes)
        result = drainage(self.catalogue, **args)
        state = args['opening']
        stored = state.street_m3 + state.stored_m3
        for rain, row in zip(args['runoff'].hourly_m3, result['rows']):
            closing = row['street_m3'] + row['stored_m3']
            self.assertAlmostEqual(stored + rain, closing + row['discharge_m3'] + row['infiltration_m3'])
            stored = closing
        return result

    def downstream(self, upstream, **changes):
        args = dict(site=self.site, opening=RiverState(), local=self.local, channel_m3_h=100)
        args.update(changes)
        result = river(self.catalogue, upstream=upstream, **args)
        state = args['opening']
        stored = state.town_m3 + state.plain_m3
        for row in result['rows']:
            closing = row['town_m3'] + row['plain_m3']
            self.assertAlmostEqual(stored + row['incoming_m3'], closing + row['outflow_m3'])
            stored = closing
        return result

    def test_faster_drains_shift_peak_to_next_town(self):
        for capacity, street, flow, town in [(60, 60, (60, 60, 0), 0), (120, 0, (120, 0, 0), 60)]:
            upstream = self.urban(drain_m3_h=capacity)
            self.assertEqual(upstream['rows'][0]['street_m3'], street)
            self.assertEqual(upstream['discharge'].hourly_m3, flow)
            downstream = self.downstream(upstream['discharge'])
            self.assertEqual(downstream['rows'][0]['town_m3'], town)
            self.assertEqual(sum(r['outflow_m3'] for r in downstream['rows']), 160)
            self.assertEqual(downstream['closing'], RiverState())

    def test_same_volumes_but_different_peak_timing(self):
        delayed = replace(self.local, hourly_m3=(0, 40, 0))
        row = self.downstream(self.rain, local=delayed)
        self.assertEqual(row['rows'][0]['overtopped_m3'], 20)

    def test_park_holds_then_releases_through_shared_drain(self):
        upstream = self.urban(**self.park)
        self.assertEqual(upstream['discharge'].hourly_m3, (60, 30, 30))
        self.assertEqual(upstream['closing'], UrbanState())
        self.assertFalse(any(r['street_m3'] for r in upstream['rows']))
        self.assertFalse(any(r['town_m3'] for r in self.downstream(upstream['discharge'])['rows']))
        full = self.urban(opening=UrbanState(stored_m3=60), **self.park)
        self.assertEqual(full['rows'][0]['captured_m3'], 0)
        self.assertEqual(full['rows'][0]['released_m3'], 0)
        self.assertEqual(full['discharge'].hourly_m3, (120, 30, 30))

    def test_repeated_storm_and_restart(self):
        storm = replace(self.rain, hourly_m3=(120, 120, 0))
        together = self.urban(runoff=storm, **self.park)
        self.assertEqual(together['discharge'].hourly_m3, (60, 120, 30))
        first = self.urban(runoff=Hydrograph('bridge', 'upper', 10, (120,)), blocked=(0,), **self.park)
        rest = self.urban(runoff=Hydrograph('bridge', 'upper', 11, (120, 0)), blocked=(0, 0),
                          opening=first['closing'], **self.park)
        self.assertEqual(together['rows'], first['rows'] + rest['rows'])
        self.assertEqual(together['closing'].stored_m3, 30)

    def test_saturation_and_blocked_outlet(self):
        storm = replace(self.rain, hourly_m3=(100, 100, 0))
        row = self.urban(runoff=storm, soil_capacity_m3=50, infiltration_m3_h=40,
                         blocked=(.5, 1, 0))
        self.assertEqual([r['infiltration_m3'] for r in row['rows']], [40, 10, 0])
        self.assertEqual([r['street_m3'] for r in row['rows']], [0, 90, 0])
        self.assertEqual(row['closing'], UrbanState(infiltrated_m3=50))

    def test_setback_is_not_a_connected_floodplain(self):
        rights = {'earth.land-reservation'}
        self.assertTrue(missing(self.catalogue, 'earth.floodplain-reconnection', 'start', set(), 'region'))
        self.assertFalse(missing(self.catalogue, 'earth.floodplain-reconnection', 'start', rights, 'region'))
        with self.assertRaises(ValueError):
            self.downstream(self.rain, site=rights, **self.plain)
        row = self.downstream(self.rain, **self.plain)
        self.assertEqual([r['plain_m3'] for r in row['rows']], [60, 30, 0])
        self.assertEqual([r['outflow_m3'] for r in row['rows']], [100, 30, 30])
        self.assertFalse(any(r['town_m3'] for r in row['rows']))

    def test_floodplain_inlet_and_headroom_bind_independently(self):
        for change in [dict(inlet_m3_h=20), dict(opening=RiverState(plain_m3=40))]:
            reach = self.downstream(self.rain, **(self.plain | change))
            self.assertEqual(reach['rows'][0]['diverted_m3'], 20)
            self.assertEqual(reach['rows'][0]['overtopped_m3'], 40)
        storm = replace(self.rain, hourly_m3=(120, 160, 0))
        reach = self.downstream(storm, **self.plain)
        self.assertEqual(reach['rows'][1]['town_m3'], 60)
        self.assertEqual(reach['closing'], RiverState(plain_m3=30))

    def test_bounded_defence_passes_water_onward(self):
        row = self.downstream(self.rain, defence_m3_h=40)['rows'][0]
        self.assertEqual((row['outflow_m3'], row['overtopped_m3']), (140, 20))
        with self.assertRaises(ValueError):
            self.downstream(self.rain, site=set(), defence_m3_h=40)

    def test_service_thresholds_and_duration(self):
        row = self.urban(drain_m3_h=40)
        result = exposure([r['street_m3'] for r in row['rows']], area_m2=200,
                          thresholds_m={'homes': .1, 'clinic': .2})
        self.assertEqual(result, dict(peak_m=.4, hours_above={'homes': 2, 'clinic': 1}))

    def test_interchangeable_fixed_and_simulated_source(self):
        fixed = Hydrograph('bridge', 'upper', 10, (60, 30, 30))
        linked = self.urban(**self.park)['discharge']
        self.assertEqual(fixed, linked)
        self.assertEqual(self.downstream(fixed), self.downstream(linked))
        with self.assertRaises(ValueError):
            self.downstream(fixed, local=linked)
        for wrong in [replace(fixed, gauge='other'), replace(fixed, start=9),
                      replace(fixed, hourly_m3=(120,)), (fixed, linked), self.local]:
            with self.assertRaises(ValueError):
                self.downstream(wrong)

    def test_invalid_stores_and_limits(self):
        for change in [dict(opening=UrbanState(stored_m3=61)), dict(blocked=(0, 1.1, 0)),
                       dict(blocked=(0,)), dict(site={'earth.storm-outlet'}), dict(site={'earth.rain-store'}),
                       dict(drain_m3_h=float('nan'))]:
            with self.assertRaises(ValueError):
                self.urban(**(self.park | change))
        with self.assertRaises(ValueError):
            self.downstream(self.rain, opening=RiverState(plain_m3=61), **self.plain)
        with self.assertRaises(ValueError):
            Hydrograph('bridge', 'upper', 10, (-1,))
        with self.assertRaises(ValueError):
            exposure([0], area_m2=0, thresholds_m={})
