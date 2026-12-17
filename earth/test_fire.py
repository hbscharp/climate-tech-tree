import unittest
from dataclasses import replace
from math import exp

from access import Leg, Visit
from cooling import CoolingHour, Zone
from envelope import Envelope
from fire import Cleaner, Footprint, fire_season, smoke_refuge
from heat import Resident
from land import Pools, landscape
from validate import load


class FireTests(unittest.TestCase):
    def season(self, **changes):
        args = dict(opening=Pools(100, 50), homes=set('abcdef'), retrofitted=set('ab'),
                    backlog_days=4, due_days=6, crew_days=10,
                    maintained=Footprint(frozenset('abc'), frozenset('b'), 12, 6, 8),
                    overdue=Footprint(frozenset('abcde'), frozenset('ab'), 24, 15, 20),
                    habitat_ha=50, recovering_ha=15, recovered_ha=5, reburned_ha=3)
        return fire_season(**(args | changes))

    def test_backlog_carries_forward(self):
        first = self.season(crew_days=6)
        self.assertEqual((first['backlog_days'], first['completed_days']), (4, 6))
        self.assertEqual(first['residual'], set('abcde'))
        second = self.season(opening=first['carbon']['closing'], backlog_days=first['backlog_days'],
                             recovering_ha=first['recovering_ha'], crew_days=11)
        self.assertEqual((second['backlog_days'], second['completed_days']), (0, 10))
        self.assertEqual(second['recovering_ha'], 27)

    def test_retrofits_do_not_change_fire_or_grant_immunity(self):
        before = self.season(retrofitted=set())
        after = self.season()
        self.assertEqual(before['residual'], set('abc'))
        self.assertEqual(after['residual'], set('bc'))
        self.assertEqual(before['carbon'], after['carbon'])
        extreme = Footprint(frozenset('abcdef'), frozenset('abcdef'), 40, 25, 30)
        self.assertEqual(self.season(maintained=extreme)['residual'], set('abcdef'))

    def test_dead_wood_is_not_an_immediate_emission(self):
        result = self.season()
        self.assertEqual(result['recovering_ha'], 15)
        carbon = result['carbon']
        self.assertEqual(carbon['closing'], Pools(88, 50, 6))
        self.assertEqual(carbon['net_co2_t'], 22)
        later = landscape(carbon['closing'], growth_c=0, soil_gain_c=0, soil_limit_c=50, decay_c=3)
        self.assertEqual(later['net_co2_t'], 11)
        self.assertEqual(later['closing'].dead_c, 3)

    def test_reject_impossible_intersections_or_stocks(self):
        for change in [dict(reburned_ha=9), dict(habitat_ha=16, reburned_ha=0),
                       dict(recovered_ha=16), dict(crew_days=-1), dict(retrofitted={'x'}),
                       dict(opening=Pools(10, 50))]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.season(**change)
        with self.assertRaises(ValueError):
            Footprint(frozenset('a'), frozenset('b'), 1, 1, 1)


class SmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.site = {'earth.refuge-team', 'earth.cooling-ready', 'earth.particle-cleaner'}
        cls.zone = Zone(Envelope(0, 0, 0), 1, 26, 27, 6, 2, fresh_l_s=25, purge_l_s=300)
        cls.visit = Visit('home', 'hall', 1080, 1320, 5, ((('out',), ('back',)),))
        cls.legs = {'out': Leg('home', 'hall', 1060, 1080, 5, 4, 1, 'earth.bus-service'),
                    'back': Leg('hall', 'home', 1320, 1340, 5, 4, 1, 'earth.bus-service')}
        cls.resident = Resident(True, (True,)*4)

    def run_hall(self, power=(1.5,)*4, **changes):
        args = dict(site=self.site, zone=self.zone, opening_c=26, volume_m3=360,
                    hours=[CoolingHour(26, p, internal_kw=1.5) for p in power],
                    opening_pm=20, outdoor_pm=(80,)*4, limit_pm=25,
                    cleaner=Cleaner(270, .5, 3, 1, 1), run_fan=(True,)*4,
                    residents=dict.fromkeys('abc', self.resident), visits=dict.fromkeys('abc', self.visit),
                    staffed_places=(2,)*4, care_power=(True,)*4, start_min=1080,
                    destination='hall', legs=self.legs)
        args.update(changes)
        row = smoke_refuge(self.catalogue, {'earth.bus-fleet'}, **args)
        for record, hour in zip(row['air'], args['hours']):
            self.assertLessEqual(record['electric_used_kwh'], hour.electric_kwh + 1e-9)
        self.assertLessEqual(row['joint_person_h'], row['occupied_person_h'])
        return row

    def test_one_hall_and_one_filter_inventory(self):
        row = self.run_hall()
        self.assertEqual(row['cleaner'], Cleaner(270, .5, 3, 0, 0))
        self.assertEqual([h['pm'] for h in row['air']], [20]*4)
        self.assertEqual(row['refused']['c'], ('staffed places',))
        self.assertEqual((row['occupants'], row['joint_person_h']), (2, 8))
        self.assertEqual(self.run_hall(cleaner=row['cleaner'])['joint_person_h'], 0)

    def test_regular_activity_only_displaced_where_capacity_binds(self):
        row = self.run_hall(staffed_places=(2, 3, 4, 2), regular_places=(1, 2, 2, 0))
        self.assertEqual((row['occupants'], row['displaced_person_h']), (2, 2))
        with self.assertRaises(ValueError):
            self.run_hall(regular_places=(0, 0, 3, 0))

    def test_spare_exhaustion_preserves_outdoor_ventilation(self):
        row = self.run_hall(cleaner=Cleaner(270, .5, 3, 1, 0))
        self.assertEqual(row['joint_person_h'], 2)
        self.assertAlmostEqual(row['air'][1]['pm'], 80 - 60*exp(-.25))
        self.assertAlmostEqual(row['air'][-1]['pm'], 80 - 60*exp(-.75))
        self.assertEqual([h['fan_kwh'] for h in row['air']], [.5, 0, 0, 0])

    def test_three_good_hours_each_is_not_three_joint_hours(self):
        row = self.run_hall(power=(1.5, .5, 2.5, 1.5), run_fan=(False, True, True, True))
        self.assertEqual([h['air_ok'] for h in row['air']], [False, True, True, True])
        self.assertEqual([h['available'] for h in row['room']], [True, False, True, True])
        self.assertEqual(row['joint_person_h'], 4)
        self.assertEqual(row['air'][1]['electric_used_kwh'], .5)
        self.assertEqual(row['room'][1]['electric_used_kwh'], 0)

    def test_outage_does_not_consume_spare_or_open_windows(self):
        row = self.run_hall(hours=[CoolingHour(22, 0, internal_kw=1.5)]*4,
                            cleaner=Cleaner(270, .5, 3, 0, 1))
        self.assertEqual(row['cleaner'].spares, 1)
        self.assertEqual(row['joint_person_h'], 0)
        self.assertFalse(any(h['purge_l_s'] for h in row['room']))

    def test_uncommissioned_cleaner_cannot_draw_power(self):
        row = self.run_hall(site=self.site - {'earth.particle-cleaner'})
        self.assertEqual(row['joint_person_h'], 0)
        self.assertEqual(row['cleaner'].remaining_h, 1)
        self.assertTrue(all(h['available'] for h in row['room']))

    def test_missing_return_unreached_and_carer(self):
        visits = dict(a=replace(self.visit, party=2), b=self.visit, c=self.visit)
        row = self.run_hall(visits=visits, residents={'a': self.resident,
                            'b': replace(self.resident, reached=False), 'c': self.resident})
        self.assertEqual(row['occupants'], 2)
        self.assertEqual(row['refused'], {'b': ('not reached',), 'c': ('staffed places',)})
        legs = self.legs | {'back': replace(self.legs['back'], depart=1319)}
        self.assertEqual(self.run_hall(legs=legs)['joint_person_h'], 0)
        self.assertEqual(self.run_hall(site=self.site - {'earth.refuge-team'})['occupants'], 0)

    def test_invalid_hours_and_inventory(self):
        for change in [dict(outdoor_pm=(80,)), dict(run_fan=(1,)*4), dict(volume_m3=0),
                       dict(opening_pm=-1), dict(limit_pm=float('nan'))]:
            with self.assertRaises(ValueError):
                self.run_hall(**change)
        with self.assertRaises(ValueError):
            Cleaner(270, .5, 3, 4, 0)
