import unittest

from recovery import Crew, Job, continuity, dispatch, households, power_profiles
from reliability import GridHour
from storage import Store
from validate import load


class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.region = {'earth.restoration-crew', 'earth.mutual-aid'}
        cls.jobs = {'east': Job('line', 'kit', 2), 'west': Job('line', 'kit', 22)}
        cls.districts = {'east': (900, [('east',)]), 'west': (100, [('west',)])}

    def plan(self, **changes):
        args = dict(region=self.region, jobs=self.jobs, crews={'local': Crew('line', 0)}, spares={'kit': 2})
        args.update(changes)
        result = dispatch(self.catalogue, **args)
        self.assertEqual(sum(result['spares'].values()) + len(result['schedule']), sum(args['spares'].values()))
        return result

    def test_two_repair_plans(self):
        east = households(self.plan()['restored'], self.districts, horizon_h=24)
        both = self.plan(jobs={'junction': Job('line', 'kit', 5)})
        common = {name: (count, [('junction',)]) for name, (count, _) in self.districts.items()}
        shared = households(both['restored'], common, horizon_h=24)
        self.assertEqual(east['waits_h'], {'east': 2, 'west': 24})
        self.assertEqual((east['household_hours'], east['final_h']), (4200, 24))
        self.assertEqual((shared['household_hours'], shared['final_h']), (5000, 5))
        self.assertEqual(east['outstanding'], 0)

    def test_critical_load_with_four_hour_bridge(self):
        for finish, lost in [(24, 20), (5, 1)]:
            row = continuity({'west': finish}, {'battery': (True,)*4 + (False,)*20},
                             routes=[('west',), ('battery',)], horizon_h=24, tolerated_h=1)
            self.assertEqual((row['interrupted_h'], row['longest_h']), (lost, lost))
            self.assertEqual(row['breached'], lost > 1)

    def test_shared_substation_is_not_redundancy(self):
        components = {'a': 2, 'b': 3, 'substation': 12, 'independent': 4}
        routes = [('a', 'substation'), ('b', 'substation')]
        for paths, wait in [(routes, 12), (routes + [('independent',)], 4)]:
            result = households(components, {'town': (100, paths)}, horizon_h=24)
            self.assertEqual(result['final_h'], wait)

    def test_access_and_compatible_skills(self):
        jobs = {'blocked': Job('line', 'kit', 3, 8), 'open': Job('line', 'kit', 2),
                'closed': Job('line', 'kit', 1, None), 'water': Job('pipe', 'kit', 1)}
        row = self.plan(jobs=jobs, spares={'kit': 4})
        self.assertEqual(row['restored'], {'blocked': 11, 'open': 2, 'closed': None, 'water': None})
        self.assertEqual(row['pending'], ('closed', 'water'))
        self.assertEqual(row['spares']['kit'], 2)

    def test_one_crew_cannot_do_both_jobs_at_once(self):
        row = self.plan()
        self.assertEqual(row['schedule']['west']['start_h'], 2)
        reverse = self.plan(jobs=dict(reversed(self.jobs.items())))
        self.assertEqual(reverse['restored'], {'west': 22, 'east': 24})

    def test_mutual_aid_needs_authority_and_actual_release(self):
        for aid, ready, finish in [(False, 0, 24), (True, None, 24), (True, 1, 23), (True, 0, 22)]:
            with self.subTest(aid=aid, ready=ready):
                region = self.region if aid else {'earth.restoration-crew'}
                row = self.plan(region=region, crews={'local': Crew('line', 0), 'other': Crew('line', ready, True)})
                self.assertEqual(row['restored']['west'], finish)
        self.assertEqual(self.plan(region=set())['schedule'], {})

    def test_unresolved_work_is_not_restoration_at_cutoff(self):
        row = self.plan(spares={'kit': 1, 'pipe': 10})
        self.assertEqual(row['pending'], ('west',))
        for restored in [row['restored'], self.plan()['restored']]:
            observed = households(restored, self.districts, horizon_h=12)
            self.assertEqual(observed['household_hours'], 3000)
            self.assertEqual(observed['outstanding'], 100)
            self.assertIsNone(observed['final_h'])
            self.assertIsNone(observed['waits_h']['west'])

    def test_breaks_in_service_and_shared_communications(self):
        signals = {'power': (True, False, True, False, False, True)}
        report = continuity({'telecom': 0}, signals, routes=[('power', 'telecom')], horizon_h=6, tolerated_h=2)
        self.assertEqual((report['interrupted_h'], report['longest_h'], report['breached']), (3, 2, False))
        failed = continuity({'telecom': None, 'grid': 0}, signals, routes=[('power', 'telecom'), ('grid', 'telecom')],
                            horizon_h=6, tolerated_h=2)
        self.assertEqual(failed['interrupted_h'], 6)

    def test_one_dispatch_matches_fixed_backup_profile(self):
        hours = [GridHour(0, {'clinic': 2, 'water': 1}, False)] * 6
        store = Store('earth.battery-dispatch', 8, 2, 2, 1)
        def supply(site):
            return power_profiles(self.catalogue, site, set(), hours, priority=('clinic', 'water'),
                                  store=store, opening_kwh=8)
        linked = supply({'earth.battery', 'earth.islanding'})
        fixed = {'clinic': (True,)*4 + (False,)*2, 'water': (False,)*6}
        self.assertEqual(linked, fixed)
        def check(profiles):
            return continuity({'grid': 5}, profiles, routes=[('grid',), ('clinic',)], horizon_h=6, tolerated_h=1)
        self.assertEqual(check(linked), check(fixed))
        self.assertEqual(check(linked)['interrupted_h'], 1)
        self.assertEqual(check(supply({'earth.battery'}))['interrupted_h'], 5)

    def test_reject_invalid_inputs_and_colliding_providers(self):
        for args in [dict(profiles={'grid': (True,)*4}), dict(profiles={'aid': (True,)}),
                     dict(routes=[('unknown',)]), dict(routes=[()]), dict(tolerated_h=-1)]:
            base = dict(restored={'grid': 1}, profiles={}, routes=[('grid',)], horizon_h=4, tolerated_h=0)
            with self.assertRaises(ValueError):
                continuity(**(base | args))
        with self.assertRaises(ValueError):
            Job('line', 'kit', 0)
        with self.assertRaises(ValueError):
            self.plan(spares={'kit': -1})
        with self.assertRaises(ValueError):
            households({'east': 1}, self.districts, horizon_h=24)
