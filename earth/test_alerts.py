import unittest
from dataclasses import replace

from alerts import Group, respond
from validate import load


class AlertTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')
        cls.groups = [Group('supported', 60, ('text', 'visit'), 40, 120, 2),
                      Group('supported offline', 20, ('visit',), 40, 120, 2),
                      Group('ordinary', 360, ('text', 'visit'), 20, 60, 2),
                      Group('ordinary offline', 40, ('visit',), 20, 60, 2)]

    def replay(self, **changes):
        args = dict(region={'earth.response-trigger'}, groups=self.groups,
                    forecasts=[(210, .4), (120, .8)], threshold=.4, occurred=True,
                    channels={'text': 10, 'visit': 30}, approval_min=20, budget=4800, grant=10)
        args.update(changes)
        row = respond(self.catalogue, **args)
        self.assertEqual(row['spent'] + row['remaining'], args['budget'])
        self.assertEqual(row['spent'], row['paid'] * args['grant'])
        self.assertLessEqual(row['timely'], row['paid'])
        self.assertLessEqual(row['paid'], row['reached'])
        return row

    def test_flood_outreach_matches_resident_counts_not_messages(self):
        limited = self.replay(channels={'text': 10})
        self.assertEqual((limited['reached'], limited['unreached']), (420, 60))
        self.assertEqual(limited['groups']['ordinary']['reached'], 360)
        self.assertEqual(limited['groups']['supported']['reached'], 60)
        full = self.replay()
        self.assertEqual((full['reached'], full['timely'], full['spent']), (480, 480, 4800))
        self.assertEqual(full['groups']['ordinary']['notice_lead_min'], 200)
        self.assertEqual(full['groups']['ordinary']['help_lead_min'], 170)
        self.assertEqual(full['groups']['supported offline']['help_lead_min'], 140)

    def test_wait_for_confirmation_loses_action_window(self):
        late = self.replay(threshold=.8)
        self.assertEqual(late['trigger_lead_min'], 120)
        self.assertEqual((late['paid'], late['timely'], late['unmet']), (480, 400, 80))
        self.assertFalse(late['missed'])
        self.assertEqual(late['groups']['supported']['help_lead_min'], 60)

    def test_offline_fallback_and_complete_outage(self):
        self.assertEqual(self.replay(channels={'visit': 30})['timely'], 480)
        for channels in [{}, {'text': 211}]:
            row = self.replay(channels=channels)
            self.assertEqual((row['unmet'], row['lost_wages'], row['spent']), (480, 0, 0))
            self.assertFalse(row['missed'])

    def test_no_delegation_does_not_suppress_warning(self):
        row = self.replay(region=set())
        self.assertIn('earth.response-trigger', row['blockers'])
        self.assertEqual((row['reached'], row['paid'], row['unmet']), (480, 0, 480))

    def test_delay_can_exhaust_forecast_lead(self):
        row = self.replay(forecasts=[(7 * 1440, .9)], approval_min=9 * 1440)
        self.assertEqual((row['reached'], row['spent'], row['timely']), (480, 0, 0))
        self.assertIsNone(row['groups']['supported']['help_lead_min'])

    def test_exact_action_deadline(self):
        self.assertEqual(self.replay(approval_min=50)['timely'], 480)
        self.assertEqual(self.replay(approval_min=51)['timely'], 400)

    def test_no_access_to_payment_route(self):
        groups = [replace(self.groups[0], delivery_min=None), *self.groups[1:]]
        row = self.replay(groups=groups)
        self.assertEqual((row['reached'], row['paid'], row['unmet']), (480, 420, 60))

    def test_false_alarm_and_real_event_share_funds(self):
        first = self.replay(forecasts=[(210, .4), (120, .1)], occurred=False, budget=6000)
        self.assertTrue(first['false_alarm'])
        self.assertEqual((first['lost_wages'], first['spent'], first['unmet']), (960, 4800, 0))
        second = self.replay(budget=first['remaining'])
        self.assertEqual((second['timely'], second['unmet']), (120, 360))
        self.assertEqual(second['groups']['ordinary']['paid'], 40)
        wait = self.replay(forecasts=[(210, .4), (120, .1)], threshold=.8, occurred=False, budget=6000)
        self.assertFalse(wait['false_alarm'])
        self.assertEqual((wait['lost_wages'], wait['spent']), (0, 0))
        self.assertEqual(self.replay(threshold=.8, budget=wait['remaining'])['timely'], 400)

    def test_missed_forecast_is_not_a_delivery_failure(self):
        for forecasts in [[], [(120, .39)]]:
            row = self.replay(forecasts=forecasts)
            self.assertTrue(row['missed'])
            self.assertEqual((row['unmet'], row['reached'], row['spent']), (480, 0, 0))

    def test_partial_grants_are_not_people(self):
        row = self.replay(budget=599)
        self.assertEqual((row['paid'], row['remaining']), (59, 9))
        self.assertEqual(row['groups']['supported']['paid'], 59)

    def test_invalid_forecasts_costs_and_duplicates(self):
        for change in [dict(forecasts=[(120, .2), (210, .5)]), dict(forecasts=[(120, .4), (120, .6)]),
                       dict(forecasts=[(120, 1.1)]), dict(threshold=float('nan')), dict(approval_min=-1),
                       dict(channels={'visit': -1}), dict(grant=0), dict(budget=-1),
                       dict(groups=self.groups * 2), dict(occurred=1)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.replay(**change)
