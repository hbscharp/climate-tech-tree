import unittest
from dataclasses import replace

from connectivity import Census, Link, follow_up, maintain, routes
from habitat import Patch, Terms, steward
from pilot import missing_by_scope
from validate import load


class ConnectivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.sites = {'core', 'valley', 'grove', 'ridge'}
        self.links = {'bridge': Link('core', 'valley', 90, True, 20, 4),
                      'west': Link('core', 'grove', 80, True, 10, 2),
                      'east': Link('grove', 'ridge', 100, True, 10, 2)}
        self.available = {'region': {'earth.field-team'},
                          'site': {k: {'earth.stewardship', 'earth.wildlife-passage'} for k in self.links}}
        self.rounds = [Census(2030, 12, True, 0, 0.62, 2), Census(2040, 5, True, 3, 0.58, 0)]

    def plan(self, order=('west', 'east', 'bridge'), funds=20, days=4):
        return maintain(self.catalogue, self.available, self.links, order, funds=funds, field_days=days)

    def assess(self, active, **changes):
        inputs = dict(source='core', max_gap_m=100, stopovers={'grove'}, breeding={'ridge'})
        return routes(self.sites, active, **(inputs | changes))

    def test_project_gates_are_not_annual_operating_gates(self):
        scope = {'region': set(), 'site': {'earth.stewardship'}}
        self.assertEqual(missing_by_scope(self.catalogue, 'earth.habitat-crossing', 'start', scope),
                         ['earth.refuge-map'])
        scope['region'].add('earth.refuge-map')
        self.assertFalse(missing_by_scope(self.catalogue, 'earth.habitat-crossing', 'start', scope))
        self.available['site']['west'].remove('earth.wildlife-passage')
        self.assertNotIn('west', self.plan()['active'])

    def test_rejected_access_frees_resources_for_other_route(self):
        self.links['bridge'] = replace(self.links['bridge'], access_agreed=False)
        plan = self.plan(self.links)
        self.assertEqual(plan['status']['bridge'], 'access unresolved')
        self.assertEqual(set(plan['active']), {'west', 'east'})
        self.assertEqual((plan['funds'], plan['field_days']), (0, 0))

    def test_staff_capability_and_local_stewardship_required(self):
        self.available['site']['east'].remove('earth.stewardship')
        self.assertEqual(set(self.plan()['active']), {'west'})
        self.available['region'].clear()
        self.assertFalse(self.plan()['active'])

    def test_remaining_e1_resources_replace_fixed_allowance(self):
        self.available['region'].add('earth.decision-rights')
        self.available['site']['core'] = {'earth.stewardship'}
        care = steward(self.catalogue, self.available, {'core': Patch('wood', 50, 40, 50)},
                       {'core': Terms(True, True, 60, 40, 10)}, funds=120, field_days=14)
        self.assertEqual(self.plan(), self.plan(funds=care['funds'], days=care['field_days']))
        for funds, days in [(19, 4), (20, 3)]:
            self.assertEqual(set(self.plan(funds=funds, days=days)['active']), {'west'})

    def test_direct_route_loses_future_breeding_habitat_not_access(self):
        active = self.plan(self.links)['active']
        now = self.assess(active, breeding={'valley', 'ridge'})
        later = self.assess(active)
        self.assertEqual(now['potential_breeding'], {'valley'})
        self.assertEqual(later, dict(legs={'valley': 1}, potential_breeding=set()))

    def test_two_legs_require_a_usable_stopover(self):
        active = self.plan()['active']
        self.assertEqual(self.assess(active), dict(legs={'grove': 1, 'ridge': 2}, potential_breeding={'ridge'}))
        for change in [dict(stopovers=set()), dict(max_gap_m=99), dict(blocked={'east'})]:
            self.assertEqual(self.assess(active, **change)['legs'], {'grove': 1})

    def test_same_passages_can_also_expose_core_to_unwanted_spread(self):
        active = self.plan()['active']
        other = self.assess(active, source='ridge', breeding={'core'}, max_gap_m=120)
        self.assertEqual(other['potential_breeding'], {'core'})
        self.assertEqual(self.assess(active)['potential_breeding'], {'ridge'})

    def test_cycle_uses_shortest_path_and_never_counts_origin(self):
        active = dict(self.links, shortcut=Link('core', 'ridge', 90, True, 10, 2))
        result = self.assess(active, stopovers=self.sites, breeding=self.sites)
        self.assertEqual(result['legs'], {'valley': 1, 'grove': 1, 'ridge': 1})

    def test_recruitment_does_not_imply_recovered_diversity(self):
        result = follow_up(self.rounds)
        self.assertEqual(result['crossings'], (12, 5))
        self.assertEqual(result['occupancy'], (True, True))
        self.assertEqual(result['recruitment'], (False, True))
        self.assertEqual(result['traffic_deaths'], (2, 0))
        self.assertAlmostEqual(result['diversity_change'], -0.04)

    def test_unobserved_is_not_zero(self):
        result = follow_up([self.rounds[0], Census(2040, None, None, None, None, None)])
        self.assertEqual(result['recruitment'], (False, None))
        self.assertEqual(result['occupancy'], (True, None))
        self.assertIsNone(result['diversity_change'])
        self.assertIsNone(follow_up(self.rounds[:1])['diversity_change'])

    def test_invalid_network_or_allocation(self):
        for order in [('east', 'east'), ('unknown',)]:
            with self.assertRaises(ValueError):
                self.plan(order)
        for change in [dict(gap_m=-1), dict(field_days=0), dict(b='core'), dict(access_agreed=1)]:
            with self.assertRaises(ValueError):
                replace(self.links['west'], **change)
        for change in [dict(max_gap_m=float('nan')), dict(source='absent'), dict(blocked={'unknown'})]:
            with self.assertRaises(ValueError):
                self.assess(self.links, **change)

    def test_invalid_or_unmatched_censuses(self):
        for records in [[], self.rounds[::-1], self.rounds * 2]:
            with self.assertRaises(ValueError):
                follow_up(records)
        for change in [dict(heterozygosity=1.1), dict(recruits=-1), dict(occupied=0)]:
            with self.assertRaises(ValueError):
                replace(self.rounds[0], **change)
