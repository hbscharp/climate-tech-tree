import unittest
from dataclasses import replace

from access import Leg, Visit, audit_day, flat_recharge
from validate import load


BUS = 'earth.bus-service'
WALK = 'earth.walk-wheel'


def clinic(km=8, riders=20, operation=BUS, walk=0):
    """120 confirmed slots. Schedule each vehicle once per direction, not per rider."""
    legs, visits = {}, {}
    for person in range(120):
        on_foot = person < walk
        mode = WALK if on_foot else operation
        seats = 1 if on_foot else riders
        run = person if on_foot else walk + (person - walk) // seats
        start = 540 + 60 * (run % 6)
        outward, back = f'out-{run}', f'back-{run}'
        if outward not in legs:
            rate = None if on_foot else 1.2 if mode == BUS else .2
            legs[outward] = Leg('home', 'clinic', start - 25, start, km, seats, rate, mode)
            legs[back] = Leg('clinic', 'home', start + 20, start + 45, km, seats, rate, mode)
        visits[person] = Visit('home', 'clinic', start, start + 15, 5, (((outward,), (back,)),))
    return legs, visits


class AccessTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.region = {'earth.bus-fleet'}
        legs, visits = clinic()
        self.legs = {i: legs[i] for i in ('out-0', 'back-0')}
        self.visit = visits[0]

    def audit(self, legs, visits, region=None):
        return audit_day(self.catalogue, self.region if region is None else region, legs, visits)

    def test_clinic_modes_and_recharge(self):
        for inputs, pkm, vkm, energy, two, eight in (
                ((8, 1, None), 1920, 1920, 384, 192, 48),
                ((8, 2, None), 1920, 960, 192, 96, 24),
                ((8, 20, BUS), 1920, 96, 115.2, 57.6, 14.4),
                ((2, 1, None), 480, 480, 96, 48, 12),
                ((2, 1, None, 90), 480, 120, 24, 12, 3)):
            with self.subTest(inputs=inputs):
                row = self.audit(*clinic(*inputs))
                self.assertEqual(len(row['booked']), 120)
                self.assertEqual((row['passenger_km'], row['vehicle_km'], row['empty_km']), (pkm, vkm, 0))
                self.assertAlmostEqual(row['meter_kwh'], energy)
                for window, kw in ((2, two), (8, eight)):
                    screen = flat_recharge(row['meter_kwh'], window, 30)
                    self.assertAlmostEqual(screen['kw'], kw)
                    self.assertEqual(screen['shortfall_kwh'] == 0, kw <= 30)

    def test_last_bus_retiming_or_added_run(self):
        legs, visits = clinic()
        last = legs['back-5']
        legs['back-5'] = replace(last, depart=last.depart - 10, arrive=last.arrive - 10)
        failed = self.audit(legs, visits)
        self.assertEqual(set(failed['refused']), set(range(100, 120)))
        self.assertEqual(failed['free_seats']['out-5'], 20)
        self.assertEqual((failed['passenger_km'], failed['empty_km']), (1600, 16))
        self.assertAlmostEqual(failed['meter_kwh'], 115.2)
        fixed = self.audit(legs | {'back-5': last}, visits)
        self.assertEqual(len(fixed['booked']), 120)
        self.assertEqual(fixed['meter_kwh'], failed['meter_kwh'])
        legs.update(extra_out=legs['out-5'], extra_back=last)
        for person in failed['refused']:
            visits[person] = replace(visits[person], options=visits[person].options +
                                     ((('extra_out',), ('extra_back',)),))
        extra = self.audit(legs, visits)
        self.assertEqual(len(extra['booked']), 120)
        self.assertAlmostEqual(extra['meter_kwh'], 134.4)

    def test_retiming_can_swap_who_is_excluded(self):
        legs, visits = clinic()
        for person in range(100, 110):
            visits[person] = replace(visits[person], finish=845)
        early = legs | {'back-5': replace(legs['back-5'], depart=850, arrive=875)}
        before = self.audit(early, visits)
        after = self.audit(legs, visits)
        self.assertEqual(set(before['refused']), set(range(110, 120)))
        self.assertEqual(set(after['refused']), set(range(100, 110)))
        self.assertEqual(before['meter_kwh'], after['meter_kwh'])

    def test_occupancy_break_even_and_empty_collection(self):
        self.assertAlmostEqual(self.audit(*clinic(riders=6))['meter_kwh'], 384)
        legs, visits = clinic()
        legs['empty'] = Leg('depot', 'home', 450, 500, 24, 0, 1.2, BUS)
        row = self.audit(legs, visits)
        self.assertEqual(row['empty_km'], 24)
        self.assertAlmostEqual(row['meter_kwh'], 144)

    def test_wait_included_in_each_direction(self):
        for key, field in (('out-0', 'depart'), ('back-0', 'arrive')):
            legs = self.legs | {key: replace(self.legs[key], **{field: 509 if field == 'depart' else 586})}
            result = self.audit(legs, {1: self.visit})
            self.assertEqual(result['refused'][1], ('travel time',))

    def test_fare_confirmation_and_access(self):
        legs = {key: replace(leg, fare=3, step_free=False) for key, leg in self.legs.items()}
        visits = {'closed': replace(self.visit, confirmed=False), 'price': self.visit,
                  'stairs': replace(self.visit, step_free_needed=True, entrance_step_free=False),
                  'vehicle': replace(self.visit, step_free_needed=True), 'ok': replace(self.visit, budget=6),
                  'isolated': replace(self.visit, options=())}
        row = self.audit(legs, visits)
        self.assertEqual(set(row['booked']), {'ok'})
        self.assertEqual(row['refused'], {'closed': ('no appointment',), 'price': ('fare',),
                         'stairs': ('entrance',), 'vehicle': ('inaccessible route',), 'isolated': ('no route',)})

    def test_transfer_needs_time_and_connected_stops_even_with_through_fares(self):
        legs = self.legs | {'link': Leg('home', 'stop', 510, 514, .2, 1, None, WALK),
                            'trunk': replace(self.legs['out-0'], origin='stop')}
        visit = replace(self.visit, options=((('link', 'trunk'), ('back-0',)),), transfer_minutes=2)
        self.region.add('earth.integrated-fares')
        self.assertEqual(self.audit(legs, {1: visit})['refused'][1], ('missed connection',))
        legs['link'] = replace(legs['link'], arrive=513)
        self.assertIn(1, self.audit(legs, {1: visit})['booked'])
        legs['link'] = replace(legs['link'], destination='other')
        self.assertEqual(self.audit(legs, {1: visit})['refused'][1], ('disconnected route',))

    def test_carer_needs_both_seats_and_failed_booking_does_not_hold_outbound(self):
        legs = self.legs | {'back-0': replace(self.legs['back-0'], seats=1)}
        row = self.audit(legs, {1: replace(self.visit, party=2), 2: self.visit, 3: self.visit})
        self.assertEqual(row['refused'], {1: ('seats',), 3: ('seats',)})
        self.assertEqual(row['free_seats'], {'out-0': 19, 'back-0': 0})
        row = self.audit(self.legs, {1: replace(self.visit, party=2)})
        self.assertEqual((len(row['booked']), row['passenger_km']), (1, 32))

    def test_alternative_route_one_visit_and_scheduled_bus_still_runs(self):
        legs = self.legs | {'cycle': Leg('home', 'clinic', 515, 540, 8, 1, None, 'earth.cycle-travel'),
                            'return': Leg('clinic', 'home', 555, 580, 8, 1, None, 'earth.cycle-travel')}
        visit = replace(self.visit, options=((('cycle',), ('return',)),) + self.visit.options)
        row = self.audit(legs, {1: visit})
        self.assertEqual(row['booked'], {1: ('cycle', 'return')})
        self.assertEqual((row['passenger_km'], row['empty_km']), (16, 16))
        self.assertAlmostEqual(row['meter_kwh'], 19.2)

    def test_catalogue_resources_without_universal_electrification_gate(self):
        for operation, needed in ((BUS, {'earth.bus-fleet'}),
                                  ('earth.passenger-rail', {'earth.rail-paths', 'earth.rail-operations'}),
                                  ('earth.bookable-transport', {'earth.accessible-fleet'})):
            legs = {key: replace(leg, operation=operation) for key, leg in self.legs.items()}
            self.assertIn(1, self.audit(legs, {1: self.visit}, needed)['booked'])
            for condition in needed:
                row = self.audit(legs, {1: self.visit}, needed - {condition})
                self.assertEqual(row['refused'][1], ('service unavailable',))
                self.assertEqual(row['meter_kwh'], 0)

    def test_invalid_inputs(self):
        for changes in (dict(km=-1), dict(arrive=510), dict(seats=1.5), dict(fare=float('inf'))):
            with self.assertRaises(ValueError):
                replace(self.legs['out-0'], **changes)
        with self.assertRaises(ValueError):
            replace(self.visit, party=0)
        with self.assertRaises(ValueError):
            self.audit({}, {1: self.visit})
        with self.assertRaises(ValueError):
            flat_recharge(24, 0, 30)
