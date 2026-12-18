import unittest
from dataclasses import replace

from alerts import Group as Audience, respond
from evacuation import Group, Shelter, Vehicle, evacuate
from reporting import Reading, relay
from validate import load


AUTO = 'earth.field-telemetry'
MANUAL = 'earth.manual-reporting'


class ReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.reading = Reading('upper', 'benchmark-A', 'cm', 350, 240, True)
        self.available = {'site': {AUTO, MANUAL}, 'region': {'earth.data-sharing'}}
        self.reports = {MANUAL: (self.reading, 40), AUTO: (self.reading, 10)}

    def send(self, **changes):
        args = dict(gauge='upper', datum='benchmark-A', observed_lead_min=240, cross_border=True,
                    interpretation_min=15, max_age_min=45, probability=0.6)
        return relay(self.catalogue, self.available, self.reports, **(args | changes))

    def replay(self, forecasts, *, channels=None, supported=80):
        audience = [Audience('district', 480, ('radio',), None, 0, 0)]
        alert = respond(self.catalogue, {'earth.response-trigger'}, audience, forecasts=forecasts,
                        threshold=0.5, occurred=True, channels={'radio': 5} if channels is None else channels,
                        approval_min=0, budget=0, grant=1)
        notice = alert['groups']['district']['notice_lead_min']
        fleet = {i: Vehicle(str(i), 20, 4) for i in range(4)}
        groups = [Group('ordinary', 400, False, 0), Group('supported', 80, True, 0)]
        return evacuate(self.catalogue, {'earth.accessible-fleet'}, {'earth.reception-site'},
                        groups, fleet, Shelter(480, 480, 480, 480, 480, supported), ordinary_duty=(),
                        lead_min=max(0, notice or 0), mobilisation_min=30, cycle_min=30)

    def test_one_more_complete_cycle(self):
        fast = self.replay(self.send()['forecasts'])
        self.available['site'].remove(AUTO)
        slow = self.replay(self.send()['forecasts'])
        self.assertEqual((slow['slots'], slow['still_exposed']), (5, 80))
        self.assertEqual((fast['slots'], fast['still_exposed']), (6, 0))

    def test_linked_replaces_fixed_forecast(self):
        result = self.send()
        self.assertEqual(result['channel'], AUTO)
        self.assertEqual(result['forecasts'], ((215, .6),))
        self.assertEqual(self.replay(result['forecasts']), self.replay([(215, .6)]))

    def test_bad_metadata_or_quality_does_not_accelerate_dispatch(self):
        for change in (dict(gauge='other'), dict(datum='benchmark-B'), dict(unit='m'),
                       dict(observed_lead_min=239), dict(quality_ok=False)):
            self.reports[AUTO] = (replace(self.reading, **change), 1)
            self.assertEqual(self.send()['channel'], MANUAL)
            self.assertEqual(self.send()['forecasts'], ((185, .6),))

    def test_outage_and_staleness(self):
        self.reports[AUTO] = (self.reading, None)
        self.assertEqual(self.send(max_age_min=40)['channel'], MANUAL)
        result = self.send(max_age_min=39)
        self.assertEqual(result['status'], {AUTO: 'outage', MANUAL: 'stale at receipt'})
        self.assertEqual(self.replay(result['forecasts'])['still_exposed'], 480)

    def test_local_reporting_not_a_cross_border_loophole(self):
        self.available['region'].clear()
        self.assertFalse(self.send()['forecasts'])
        self.assertEqual(self.send(cross_border=False)['channel'], AUTO)

    def test_site_gate_cannot_be_borrowed_from_region(self):
        self.available['site'].clear()
        self.available['region'].update({MANUAL, AUTO})
        self.assertFalse(self.send()['forecasts'])

    def test_simultaneous_duplicates_and_conflicts(self):
        self.reports[MANUAL] = (self.reading, 10)
        self.assertEqual(len(self.send()['forecasts']), 1)
        self.reports[MANUAL] = (replace(self.reading, level=300), 10)
        self.assertFalse(self.send()['forecasts'])

    def test_no_warning_no_dispatch(self):
        self.assertEqual(self.replay(self.send(probability=.49)['forecasts'])['slots'], 0)
        self.assertEqual(self.replay(self.send()['forecasts'], channels={})['slots'], 0)
        self.assertFalse(self.send(interpretation_min=231)['forecasts'])

    def test_one_minute_can_cost_a_cycle(self):
        row = self.replay(self.send()['forecasts'], channels={'radio': 6})
        self.assertEqual((row['slots'], row['still_exposed']), (5, 80))

    def test_shelter_still_limits_admission(self):
        self.assertEqual(self.replay(self.send()['forecasts'], supported=50)['still_exposed'], 30)

    def test_invalid_records(self):
        for change in (dict(quality_ok=1), dict(level=float('nan')), dict(observed_lead_min=-1)):
            with self.assertRaises(ValueError):
                replace(self.reading, **change)
        for delay in (-1, 2.5):
            self.reports[AUTO] = (self.reading, delay)
            with self.assertRaises(ValueError):
                self.send()
