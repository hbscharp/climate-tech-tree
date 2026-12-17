import unittest
from dataclasses import replace

from alerts import Group as AlertGroup, respond
from evacuation import Group, Shelter, Vehicle, evacuate
from validate import load


class EvacuationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.shelter = Shelter(480, 480, 480, 480, 480, 80)
        cls.groups = [Group('ordinary', 400, False, 0), Group('supported', 80, True, 0)]

    def run_case(self, adapted=True, **changes):
        fleet = {i: Vehicle(str(i), 20, 4 if adapted else 2) for i in range(4)}
        args = dict(region={'earth.accessible-fleet'}, site={'earth.reception-site'},
                    groups=self.groups, fleet=fleet, shelter=self.shelter, ordinary_duty=(),
                    lead_min=210, mobilisation_min=30, cycle_min=30, closure_early_min=0)
        args.update(changes)
        result = evacuate(self.catalogue, **args)
        people = sum(g.people for g in args['groups'])
        admitted = sum(result['arrived'].values())
        self.assertEqual(admitted + result['still_exposed'], people)
        self.assertEqual(admitted + result['carers'] + result['free_places'], args['shelter'].usable)
        loads = {}
        for row in result['trips']:
            self.assertLessEqual(row['complete_min'], args['lead_min'] - args['closure_early_min'])
            self.assertNotIn(row['vehicle'], args['ordinary_duty'])
            key = row['vehicle'], row['complete_min']
            loads[key] = loads.get(key, 0) + row['residents'] + row['carers']
            self.assertLessEqual(loads[key], args['fleet'][row['vehicle']].seats)
        return result

    def test_worked_flood(self):
        limited = [Group('ordinary', 360, False, 0), Group('supported', 60, True, 0),
                   Group('offline', 40, False, None), Group('offline supported', 20, True, None)]
        for lead, adapted, full, ordinary, supported, exposed in [
                (120, False, False, 216, 24, 240), (210, False, False, 360, 48, 72),
                (210, False, True, 400, 48, 32), (210, True, False, 360, 60, 60),
                (210, True, True, 400, 80, 0)]:
            with self.subTest(lead=lead, adapted=adapted, full=full):
                row = self.run_case(adapted, lead_min=lead, groups=self.groups if full else limited)
                self.assertEqual(row['slots'], 3 if lead == 120 else 6)
                self.assertEqual(row['arrived']['ordinary'], ordinary)
                self.assertEqual(row['arrived']['supported'], supported)
                self.assertEqual(row['still_exposed'], exposed)

    def test_completion_deadline_and_early_closure(self):
        for early, slots, exposed in [(0, 6, 0), (1, 5, 80), (30, 5, 80), (151, 0, 480)]:
            row = self.run_case(closure_early_min=early)
            self.assertEqual((row['slots'], row['still_exposed']), (slots, exposed))
        self.assertEqual(self.run_case(closure_early_min=30)['arrived'], {'ordinary': 320, 'supported': 80})

    def test_reserved_t6_duty_is_not_available(self):
        row = self.run_case(ordinary_duty=[1])
        self.assertEqual(row['vehicles'], (0, 2, 3))
        self.assertEqual(row['arrived'], {'ordinary': 288, 'supported': 72})
        self.assertEqual(self.run_case(region=set())['still_exposed'], 480)
        self.assertEqual(self.run_case(ordinary_duty=range(4))['trips'], [])

    def test_conflicting_rosters(self):
        for duty in [[1, 1], [9]]:
            with self.assertRaises(ValueError):
                self.run_case(ordinary_duty=duty)
        with self.assertRaises(ValueError):
            self.run_case(fleet={'van': Vehicle('A', 5, 1), 'bus': Vehicle('A', 40, 5)},
                          ordinary_duty=['van'])

    def test_receiving_services_bind_for_entire_stay(self):
        for service in ('staffed', 'water', 'sanitation', 'power', 'places'):
            with self.subTest(service=service):
                row = self.run_case(shelter=replace(self.shelter, **{service: 300}))
                self.assertEqual(row['still_exposed'], 180)
                self.assertEqual(row['free_places'], 0)
        self.assertEqual(self.run_case(shelter=replace(self.shelter, power=0))['trips'], [])
        with self.assertRaises(ValueError):
            self.run_case(site=set())

    def test_accessible_admission_not_just_accessible_boarding(self):
        row = self.run_case(shelter=replace(self.shelter, supported=50))
        self.assertEqual(row['exposed'], {'ordinary': 0, 'supported': 30})
        self.assertEqual((row['free_places'], row['free_supported']), (30, 0))

    def test_extra_carers_count_against_both_limits(self):
        row = self.run_case(carer_per_supported=True)
        self.assertEqual(row['carers'], 80)
        self.assertEqual(row['arrived'], {'ordinary': 320, 'supported': 80})
        self.assertEqual(row['free_places'], 0)
        row = self.run_case(carer_per_supported=True, groups=[Group('party', 1, True, 0)],
                            fleet={'a': Vehicle('X', 1, 1), 'b': Vehicle('Y', 1, 0)})
        self.assertEqual(row['still_exposed'], 1)

    def test_shared_shelter_across_districts(self):
        row = self.run_case(groups=[Group('east', 300, False, 0), Group('west', 300, False, 0)],
                            lead_min=300)
        self.assertEqual(row['arrived'], {'east': 300, 'west': 180})
        self.assertEqual(row['still_exposed'], 120)

    def test_grant_receipt_after_first_pickup(self):
        groups = [AlertGroup('ordinary', 400, ('text',), 20, 0, 0),
                  AlertGroup('supported', 80, ('text',), 40, 0, 0)]
        aid = respond(self.catalogue, {'earth.response-trigger'}, groups, forecasts=[(210, .4)],
                      threshold=.4, occurred=True, channels={'text': 10}, approval_min=20,
                      budget=4800, grant=10)
        self.assertEqual(aid['timely'], 480)
        ready = [replace(g, ready_min=aid['trigger_lead_min'] - aid['groups'][g.name]['help_lead_min'])
                 for g in self.groups]
        row = self.run_case(groups=ready)
        self.assertEqual(row['arrived'], {'ordinary': 320, 'supported': 80})
        self.assertEqual(row['trips'][0]['complete_min'], 90)

    def test_invalid_inputs(self):
        for change in [dict(groups=self.groups * 2), dict(lead_min=-1), dict(cycle_min=0),
                       dict(mobilisation_min=1.5), dict(carer_per_supported=1)]:
            with self.assertRaises(ValueError):
                self.run_case(**change)
        with self.assertRaises(ValueError):
            Vehicle('driver', 5, 6)
        with self.assertRaises(ValueError):
            replace(self.shelter, supported=481)
        with self.assertRaises(ValueError):
            Group('invalid', 1, False, -1)
