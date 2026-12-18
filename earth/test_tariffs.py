import unittest
from dataclasses import replace

from flexibility import reschedule
from reliability import GridHour, assess
from storage import Hour
from tariffs import Household, MeterHour, Tariff, settle
from validate import load


class Tariffs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load('catalogue.json')

    def setUp(self):
        self.region = {'earth.utility-mandate', 'earth.retail-tariff', 'earth.network-costs',
                       'earth.customer-representation', 'earth.independent-review'}
        self.homes = {
            'renter': Household((MeterHour(1), MeterHour(1)), 5),
            'solar': Household((MeterHour(0, local=2), MeterHour(3)), 20),
            'rural': Household((MeterHour(2), MeterHour(2)), 20),
            'ev': Household((MeterHour(4), MeterHour(3)), 20),
        }
        self.fixed = Tariff((0, 0), fixed=4)
        self.usage = Tariff((1, 1))
        self.peak = Tariff((0, 0), peak=1.6)
        self.tou = Tariff((.1, 1.7))

    def bill(self, tariff, **changes):
        args = dict(region=self.region, homes=self.homes, operations=10, maintenance=6,
                    energy_price=1, export_price=.5)
        return settle(self.catalogue, tariff=tariff, **(args | changes))

    def test_mandate_review_and_representation(self):
        for item in self.region:
            self.assertEqual(self.bill(self.fixed, region=self.region - {item}), {'blockers': [item]})

    def test_equal_network_billing_different_households(self):
        for tariff, bills in [(self.fixed, (6, 7, 8, 11)), (self.usage, (4, 6, 8, 14)),
                              (self.peak, (3.6, 7.8, 7.2, 13.4)), (self.tou, (3.8, 8.1, 7.6, 12.5))]:
            p = self.bill(tariff)
            self.assertAlmostEqual(p['network_billed'], 16)
            self.assertEqual((p['imported_kwh'], p['unserved_kwh']), (16, 0))
            for account, expected in zip(p['accounts'].values(), bills):
                self.assertAlmostEqual(account['bill'], expected)

    def test_billed_is_not_collected(self):
        p = self.bill(self.fixed)
        self.assertEqual((p['arrears'], p['collected'], p['network_cash']), (1, 31, 15))
        self.assertEqual((p['maintenance_funded'], p['balance']), (5, -1))
        self.assertEqual(self.bill(self.usage)['maintenance_gap'], 0)

    def test_public_funding_replaces_part_of_fixed_charge(self):
        p = self.bill(replace(self.fixed, fixed=3), public_payment=4)
        self.assertEqual((p['network_billed'], p['network_cash'], p['arrears']), (12, 16, 0))
        self.assertEqual(p['balance'], 0)

    def test_noncoincident_peaks(self):
        p = self.bill(self.peak)
        self.assertEqual(sum(a['peak_kw'] for a in p['accounts'].values()), 10)
        self.assertEqual(p['coincident_import_kw'], 9)

    def test_more_rooftop_generation_same_evening_peak(self):
        self.homes['rural'] = Household((MeterHour(0, local=2), MeterHour(2)), 20)
        p = self.bill(self.usage)
        self.assertEqual((p['imported_kwh'], p['coincident_import_kw']), (14, 9))
        self.assertEqual((p['maintenance_gap'], p['unserved_kwh']), (2, 0))
        self.assertEqual(self.bill(self.peak)['network_billed'], 16)

    def test_export_credit_and_payout_only_once(self):
        home = Household((MeterHour(0, local=2, exported=8), MeterHour(1)), 0)
        p = self.bill(self.usage, homes={'roof': home})
        self.assertEqual((p['collected'], p['payouts'], p['energy_settlement']), (0, 2, -3))
        self.assertEqual((p['network_cash'], p['arrears']), (1, 0))

    def test_unconnected_is_not_outage_or_free_network_service(self):
        self.homes['waiting'] = Household((MeterHour(0, local=1, unserved=2, online=False),) * 2, 0, False)
        p = self.bill(self.fixed)
        self.assertEqual(p['unconnected'], {'waiting'})
        self.assertEqual((p['unserved_kwh'], p['outage_household_hours']), (4, 0))
        self.assertEqual(p['accounts']['waiting']['bill'], 0)

    def test_imports_and_outage_from_reliability(self):
        hours = [GridHour(1, {'heat': 2}, True, ordinary_kw=1, surplus_kw=3, corridor_kw=3),
                 GridHour(1, {'heat': 2}, False, ordinary_kw=1)]
        grid = assess(self.catalogue, set(), {'earth.transfer-capacity'}, hours, priority=['heat'])
        readings = tuple(MeterHour.from_grid(h, row) for h, row in zip(hours, grid['hours']))
        p = self.bill(self.fixed, homes={'heat': Household(readings, 20)})
        self.assertEqual((p['imported_kwh'], p['unserved_kwh'], p['outage_household_hours']), (2, 3, 1))
        self.assertEqual(p['accounts']['heat']['local_kwh'], 1)
        self.assertEqual(p['accounts']['heat']['bill'], 6)

    def test_rescheduled_job_changes_bill_not_energy(self):
        before = self.bill(self.tou)
        moved = reschedule([Hour(0, 4), Hour(0, 3)], baseline_kw=[0, 1], proposed_kw=[1, 0],
                           release=0, deadline=2, max_kw=1, feeder_kw=5, consent=True)
        self.homes['ev'] = Household(tuple(MeterHour(h.demand_kw) for h in moved), 20)
        after = self.bill(self.tou)
        self.assertEqual(after['imported_kwh'], before['imported_kwh'])
        self.assertEqual(after['coincident_import_kw'], 8)
        self.assertAlmostEqual(after['accounts']['ev']['bill'], 10.9)
        self.assertAlmostEqual(after['maintenance_gap'], 1.6)

    def test_outage_with_local_service(self):
        p = self.bill(self.fixed, homes={'island': Household((MeterHour(0, local=2, online=False),) * 2, 10)})
        self.assertEqual((p['outage_household_hours'], p['unserved_kwh']), (2, 0))
        self.assertEqual(p['network_billed'], 4)

    def test_mixed_rates(self):
        p = self.bill(Tariff((.5, .5), fixed=1, peak=.4))
        self.assertAlmostEqual(p['network_billed'], 16)
        self.assertEqual(p['arrears'], 0)

    def test_maintenance_gap_not_whole_deficit(self):
        p = self.bill(Tariff((0, 0)))
        self.assertEqual((p['balance'], p['maintenance_gap']), (-16, 6))
        self.assertEqual(self.bill(self.usage, public_payment=3)['balance'], 3)

    def test_invalid_meter(self):
        with self.assertRaises(ValueError):
            MeterHour(1, exported=1)
        with self.assertRaises(ValueError):
            MeterHour(1, online=False)
        with self.assertRaises(ValueError):
            Household((MeterHour(0),), 0, connected=False)

    def test_invalid_boundary(self):
        with self.assertRaises(ValueError):
            self.bill(Tariff((1,)))
        with self.assertRaises(ValueError):
            self.bill(self.fixed, homes={})
        with self.assertRaises(ValueError):
            self.bill(self.fixed, maintenance=-1)
        with self.assertRaises(ValueError):
            Tariff((1, float('nan')))
