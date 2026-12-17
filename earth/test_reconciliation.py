import unittest

from validate import audit_reconciliation, load, reconcile, validate


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.catalogue = load('catalogue.json')
        self.ledger = load('reconciliation.json')
        self.rows = self.ledger['decisions']

    def review(self, source):
        return next(row for row in self.rows if row['source'] == source)

    def test_electricity_coverage(self):
        validate(self.catalogue)
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:{prefix}{i}' for prefix, size in [('G', 7), ('N', 6), ('S', 7)]
                      for i in range(1, size + 1)}
        historical = {f'smac:{key}' for key in ('Fusion', 'Quantum', 'Super', 'Chemist', 'Poly', 'ConSing')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.1'}
        self.assertEqual(batch, candidates | historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))
        self.assertEqual(len(targets), 144 + 77)
        self.assertEqual(targets['smac:ConSing'], ['earth.adequacy-test'])
        self.assertIn('earth.adequacy-test', targets['candidate:N6'])

    def test_buildings_and_transport_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:{prefix}{i}' for prefix in 'BT' for i in range(1, 17)}
        historical = {f'smac:{key}' for key in ('IndAuto', 'DocSec', 'CentEmp', 'Brain',
                                                 'Mobile', 'Magnets', 'MatComp', 'DocAir')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.2'}
        self.assertEqual(batch, candidates | historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))
        self.assertEqual(targets['smac:MatComp'], ['earth.freight-packing'])

    def test_industry_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:I{i}' for i in range(1, 19)}
        historical = {f'smac:{key}' for key in ('Indust', 'IndEcon', 'Physic', 'IndRob',
                                                 'NanEdit', 'Matter', 'Alloys', 'Solids',
                                                 'Metal', 'Surface', 'SupLube', 'Fossil')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.3'}
        self.assertEqual(batch, candidates | historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))

    def test_industrial_routes_share_melting_not_feedstock_preparation(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        scrap, primary, joint = (set(targets[f'candidate:I{i}']) for i in (4, 5, 9))
        self.assertEqual(scrap & primary & joint, {'earth.arc-furnace', 'earth.steel-heat'})
        self.assertIn('earth.iron-reduction', primary - scrap - joint)
        self.assertIn('earth.scrap-grading', scrap - primary - joint)
        self.assertIn('earth.paste-recovery', joint - primary - scrap)
        self.assertNotIn('earth.dismantle', targets['candidate:I1'])
        self.assertEqual(set(targets['candidate:I6']), {'earth.ore-pilot', 'earth.ore-evidence'})

    def test_industrial_flows_keep_distinct_destinations(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        self.assertIn('earth.hydrogen-output', targets['candidate:I13'])
        self.assertNotIn('earth.hydrogen-power', targets['candidate:I13'])
        self.assertNotIn('earth.hydrogen-output', targets['candidate:I14'])
        fuels, capture = (set(targets[f'candidate:I{i}']) for i in (15, 16))
        self.assertEqual(fuels & capture, {'earth.carbon-account'})
        self.assertIn('earth.process-capture', capture - fuels)
        self.assertIn('earth.carbon-synthesis', fuels - capture)

    def test_food_water_and_life_sciences_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:{prefix}{i}' for prefix, size in [('F', 12), ('W', 8)]
                      for i in range(1, size + 1)}
        historical = {f'smac:{key}' for key in ('Gene', 'MilAlg', 'Subat', 'Gravity', 'NanoMin',
                                                 'AGrav', 'Chaos', 'EnvEcon', 'Biogen', 'BioEng',
                                                 'BioMac', 'Viral', 'Neural')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.4'}
        self.assertEqual(batch, candidates | historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))

    def test_food_supply_is_distinct_from_access_and_field_losses(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        self.assertIn('earth.field-emissions', targets['candidate:F4'])
        self.assertNotIn('earth.field-emissions', targets['candidate:I14'])
        storage, relief = (set(targets[f'candidate:F{i}']) for i in (9, 12))
        self.assertIn('earth.harvest-account', storage & relief)
        self.assertIn('earth.food-losses', storage - relief)
        self.assertIn('earth.diet-access', relief - storage)
        self.assertIn('earth.food-reserve', relief - storage)

    def test_water_observation_intervention_and_allocation_are_distinct(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        kinds = {item['id']: item['kind'] for item in self.catalogue['definitions']}
        for name, kind, source in [('water-evidence', 'knowledge', 'W1'),
                                   ('leak-survey', 'operation', 'W4'),
                                   ('mains-repair', 'project', 'W4'),
                                   ('drought-rules', 'institution', 'W8'),
                                   ('flow-compliance', 'operation', 'W8')]:
            with self.subTest(name=name):
                self.assertIn(f'earth.{name}', targets[f'candidate:{source}'])
                self.assertEqual(kinds[f'earth.{name}'], kind)
        self.assertNotIn('earth.drought-rules', targets['candidate:W1'])
        self.assertNotIn('earth.water-reuse', targets['candidate:F5'])
        self.assertIn('earth.water-reuse', targets['candidate:W5'])

    def test_care_access_is_not_equipment_ownership(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        for key in ('Biogen', 'BioEng', 'BioMac', 'Viral', 'Neural'):
            self.assertIn('earth.care-access', targets[f'smac:{key}'])
        self.assertIn('earth.backup', targets['smac:BioMac'])
        self.assertIn('earth.care-continuity', targets['smac:Viral'])
        self.assertNotIn('earth.referral-care', targets['smac:Biogen'])

    def test_climate_adaptation_and_ecology_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:{prefix}{i}' for prefix, size in [('C', 18), ('A', 10), ('E', 8)]
                      for i in range(1, size + 1)}
        historical = {f'smac:{key}' for key in ('Unified', 'Integ', 'ProbMec', 'DocInit', 'MindMac',
                                                 'DocLoy', 'HomoSup', 'EcoEng', 'E=Mc2', 'DocFlex',
                                                 'Ecology', 'EcoEng2', 'CentGen', 'CentPsi', 'CentMed')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.5'}
        self.assertEqual(batch, candidates | historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))

    def test_capture_storage_and_removal_have_distinct_provenance(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        air, route, audit = (set(targets[f'candidate:C{i}']) for i in (14, 16, 17))
        self.assertIn('earth.air-capture', air - route - audit)
        self.assertIn('earth.process-capture', route - air - audit)
        self.assertIn('earth.geological-storage', air & route & audit)
        self.assertIn('earth.removal-audit', (air & audit) - route)
        self.assertIn('earth.reversal-liability', audit - air - route)
        self.assertNotIn('earth.removal-audit', targets['candidate:I16'])
        self.assertNotIn('earth.carbon-budget', targets['candidate:C2'])

    def test_solar_intervention_only_maps_to_research_and_oversight(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        kinds = {item['id']: item['kind'] for item in self.catalogue['definitions']}
        self.assertEqual({key: kinds[key] for key in targets['candidate:C18']},
                         {'earth.solar-intervention-study': 'project',
                          'earth.research-oversight': 'institution',
                          'earth.research-hearing': 'operation',
                          'earth.study-mandate': 'institution',
                          'earth.intervention-evidence': 'knowledge',
                          'earth.intervention-review': 'operation'})

    def test_forecasts_and_outreach_are_distinct_from_safe_arrival(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        forecast, warning, evacuation = (set(targets[f'candidate:{key}'])
                                         for key in ('C4', 'A1', 'A2'))
        self.assertIn('earth.climate-service', forecast & warning)
        self.assertIn('earth.warning-service', warning & evacuation)
        self.assertIn('earth.response-trigger', warning - forecast - evacuation)
        self.assertIn('earth.evacuation', evacuation - forecast - warning)
        self.assertIn('earth.temporary-shelter', evacuation - forecast - warning)

    def test_flood_works_do_not_stand_in_for_ecological_recovery(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        flood, river, peat = (set(targets[f'candidate:{key}']) for key in ('A7', 'E5', 'C11'))
        self.assertIn('earth.floodplain-reconnection', flood & river)
        self.assertIn('earth.habitat-survey', river - flood)
        self.assertIn('earth.wetland-flux', river & peat)
        self.assertIn('earth.removal-audit', peat - river - flood)
        self.assertIn('earth.population-monitoring', targets['smac:CentGen'])

    def test_computing_science_and_space_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        historical = {f'smac:{key}' for key in ('InfNet', 'PlaNets', 'Orbital', 'SingMec',
                                                 'AlphCen', 'Algor', 'DigSent', 'HAL9000',
                                                 'OptComp', 'QuanMac', 'String', 'Space')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.6'}
        self.assertEqual(batch, historical)
        self.assertFalse(batch & pending)
        self.assertTrue(all(targets[source] for source in batch))

    def test_shared_observations_do_not_imply_local_action(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        local, exchange, orbital, global_view = (set(targets[f'smac:{key}']) for key in
                                                ('InfNet', 'PlaNets', 'Orbital', 'AlphCen'))
        self.assertIn('earth.observation-link', local - exchange)
        self.assertIn('earth.observation-exchange', local & exchange)
        self.assertIn('earth.data-sharing', exchange & orbital & global_view)
        self.assertIn('earth.satellite-access', orbital & global_view)
        self.assertIn('earth.water-survey', orbital & set(targets['candidate:W1']))
        self.assertIn('earth.habitat-survey', global_view & set(targets['candidate:E1']))
        self.assertIn('earth.warning-service', exchange - local - orbital - global_view)
        self.assertNotIn('earth.well-pumping', orbital)

    def test_forecast_and_maintenance_evidence_are_not_service_capacity(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        forecast, guidance, maintenance = (set(targets[f'smac:{key}']) for key in
                                           ('Algor', 'DigSent', 'HAL9000'))
        self.assertIn('earth.climate-service', forecast & guidance)
        self.assertIn('earth.early-assistance', forecast & set(targets['candidate:A1']))
        self.assertIn('earth.service-directory', guidance - forecast)
        self.assertNotIn('earth.refuge', forecast | guidance)
        self.assertIn('earth.asset-diagnostics', maintenance)
        self.assertIn('earth.maintenance-schedule', maintenance)
        self.assertIn('earth.service-repair', maintenance & set(targets['candidate:A10']))

    def test_optional_research_has_separate_trials_and_evidence(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        kinds = {item['id']: item['kind'] for item in self.catalogue['definitions']}
        for key, trial, evidence in [('Algor', 'forecast-trial', 'forecast-evidence'),
                                     ('OptComp', 'compute-trial', 'compute-evidence'),
                                     ('QuanMac', 'subsurface-trial', 'subsurface-evidence'),
                                     ('QuanMac', 'simulation-trial', 'compute-evidence'),
                                     ('String', 'open-research', 'research-methods'),
                                     ('Space', 'frontier-energy-study', 'frontier-energy-evidence')]:
            with self.subTest(trial=trial):
                for name, kind in [(trial, 'project'), (evidence, 'knowledge')]:
                    self.assertIn(f'earth.{name}', targets[f'smac:{key}'])
                    self.assertEqual(kinds[f'earth.{name}'], kind)
        self.assertNotIn('earth.subsurface-trial', targets['smac:OptComp'])
        self.assertIn('earth.adequacy-test', targets['smac:Space'])
        self.assertTrue(set(targets['smac:Space']).isdisjoint(targets['candidate:C18']))

    def test_economics_and_institutions_coverage(self):
        targets, pending = reconcile(self.catalogue, self.ledger)
        candidates = {f'candidate:P{i}' for i in range(1, 19)}
        historical = {f'smac:{key}' for key in ('Psych', 'Cyber', 'EthCalc', 'PlaEcon', 'SentEco',
                                                 'WillPow', 'TempMec', 'Create', 'Eudaim')}
        batch = {row['source'] for row in self.rows if row['batch'] == '4C.7'}
        self.assertEqual(batch, candidates | historical)
        self.assertTrue(all(targets[source] for source in batch))
        self.assertFalse(any(source.startswith('candidate:') for source in pending))

    def test_pilot_finance_is_optional_and_distinct_from_ownership(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        public, cooperative = (set(targets[f'candidate:{key}']) for key in ('P4', 'P7'))
        self.assertIn('earth.credit-guarantee', public - cooperative)
        self.assertIn('earth.community-governance', cooperative - public)
        for source, name in [(public, 'earth.public-finance'), (cooperative, 'earth.community-finance')]:
            self.assertIn(name, source)
            edges = self.catalogue['relationships']
            self.assertTrue(any(edge['from'] == name and edge['type'] == 'improves'
                                and edge['target'] == 'earth.install-pv' for edge in edges))
            for edge in edges:
                if edge['from'] == 'earth.install-pv':
                    self.assertNotEqual(edge.get('target'), name)
                    for route in edge.get('routes', []):
                        self.assertNotIn(name, route)

    def test_carbon_measures_share_inventory_not_revenue_or_allowances(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        charge, cap, trade = (set(targets[f'candidate:P{i}']) for i in (1, 2, 15))
        self.assertIn('earth.emissions-inventory', charge & cap & trade)
        self.assertIn('earth.levy-collection', charge - cap - trade)
        self.assertIn('earth.allowance-registry', cap - charge - trade)
        self.assertIn('earth.embodied-trade', trade - cap - charge)
        self.assertNotIn('earth.carbon-budget', cap)

    def test_rights_delivery_and_outcomes_are_distinct(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        kinds = {item['id']: item['kind'] for item in self.catalogue['definitions']}
        for key, name, kind in [('P11', 'appeal-rights', 'institution'),
                                ('P11', 'appeal-resolution', 'operation'),
                                ('P10', 'delivery-staff', 'capability'),
                                ('P12', 'worker-transition', 'institution'),
                                ('P12', 'regional-renewal', 'project'),
                                ('P12', 'transition-outcomes', 'operation'),
                                ('P17', 'social-ecological-report', 'operation')]:
            with self.subTest(name=name):
                self.assertIn(f'earth.{name}', targets[f'candidate:{key}'])
                self.assertEqual(kinds[f'earth.{name}'], kind)
        self.assertIn('earth.social-ecological-report', targets['smac:Eudaim'])
        self.assertIn('earth.asset-commitments', targets['smac:TempMec'])
        self.assertNotIn('earth.distribution-model', targets['smac:Eudaim'])

    def test_endgame_coverage(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        batch = {row['source']: row['decision'] for row in self.rows if row['batch'] == '4C.8'}
        self.assertEqual(batch, {'smac:Thresh': 'analogy', 'smac:TranT': 'analogy'})
        qualification = set(targets['smac:Thresh'])
        durability = set(targets['smac:TranT'])
        self.assertIn('earth.reporting-compact', qualification - durability)
        self.assertIn('earth.embodied-trade', qualification - durability)
        self.assertIn('earth.evidence-check', qualification & durability)
        self.assertIn('earth.social-ecological-report', qualification & durability
                      & set(targets['smac:Eudaim']))
        self.assertTrue({'earth.durability-review', 'earth.outage-account', 'earth.stewardship-duty',
                         'earth.joint-stress-test'} <= durability - qualification)

    def test_complete_reconciliation(self):
        kinds = validate(self.catalogue)
        targets, pending = reconcile(self.catalogue, self.ledger)
        audit_reconciliation(targets, pending)
        self.assertEqual({row['batch'] for row in self.rows}, {f'4C.{i}' for i in range(1, 9)})
        self.assertCountEqual([row['source'] for row in self.rows], targets.keys())
        self.assertEqual({source for source, ids in targets.items() if not ids}, set())
        self.assertEqual({key for ids in targets.values() for key in ids}, set(kinds))

    def test_audit_rejects_pending_even_when_cited(self):
        self.rows.remove(self.review('smac:TranT'))
        targets, pending = reconcile(self.catalogue, self.ledger)
        self.assertIn('earth.durability-review', targets['smac:TranT'])
        with self.assertRaisesRegex(ValueError, 'Unreviewed.*smac:TranT'):
            audit_reconciliation(targets, pending)

    def test_original_pilot_ids_and_kinds_are_stable(self):
        kinds = validate(self.catalogue)
        pilot = {
            'knowledge': ('solar-pv', 'tandem-evidence'),
            'project': ('test-tandems', 'install-pv'),
            'capability': ('module-supplier', 'module-delivery', 'module-factory', 'module-inputs',
                           'pv-crew', 'feeder', 'islanding', 'battery'),
            'institution': ('public-finance', 'community-finance', 'export-contract'),
            'operation': ('grid-solar', 'backup', 'aggregate', 'meter', 'refuge'),
        }
        for kind, names in pilot.items():
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(kinds[f'earth.{name}'], kind)

    def test_shared_service_provenance(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        shared = {
            'thermal-store': ('S4', 'B11', 'B12', 'I12'),
            'thermal-dispatch': ('S4', 'B11', 'B12', 'B14', 'I12'),
            'shift-demand': ('S6', 'B14', 'T10', 'T12', 'I12', 'I13', 'F7', 'W6'),
            'feeder-import': ('N2', 'B9', 'T10', 'T12', 'T14'),
            'refuge': ('B16', 'A3', 'A5'),
            'module-delivery': ('G1', 'T11'),
            'cold-chain': ('B15', 'T11', 'F9'),
            'rail-paths': ('T5', 'T13'),
            'fuel-allocation': ('T15', 'T16', 'I15'),
            'module-inputs': ('G1', 'I10'),
            'vehicle-workshop': ('T9', 'I10'),
            'transfer-heat': ('B13', 'I11', 'I17'),
            'recovered-heat-link': ('B13', 'I17'),
            'rail-freight': ('T13', 'I17'),
            'retrofit-orders': ('B7', 'I18', 'P9'),
            'freight-packing': ('T11', 'I3'),
            'hydrogen-reserve': ('S5', 'I13'),
            'hydrogen-delivery': ('I5', 'I13', 'I14', 'I15'),
            'blend-cement': ('I7', 'I9'),
            'backup': ('N5', 'F9', 'W4', 'A3', 'A5', 'A10'),
            'grid-solar': ('G1', 'F8'),
            'fertiliser-supply': ('I14', 'F4'),
            'repair-workshop': ('I2', 'F7', 'W4'),
            'freight-dispatch': ('T11', 'F10', 'F12'),
            'access-audit': ('T6', 'F12'),
            'reservoir-release': ('G4', 'W7', 'W8'),
            'nutrient-recovery': ('F5', 'F6', 'F10', 'W5'),
            'basin-account': ('W1', 'W2', 'W3', 'W5', 'W7', 'W8', 'C11', 'A6', 'A7', 'E5'),
            'carbon-account': ('I15', 'I16', 'C5', 'C13', 'C14', 'C16', 'C17'),
            'soil-monitoring': ('F2', 'C10', 'C12'),
            'field-emissions': ('F4', 'C8'),
            'refrigerant-service': ('B15', 'C9'),
            'geological-storage': ('C13', 'C14', 'C16', 'C17'),
            'accessible-fleet': ('T6', 'A2'),
            'care-access': ('A3', 'A9', 'A10'),
            'flow-compliance': ('W8', 'E5'),
            'land-reservation': ('A7', 'A8', 'E5', 'E6'),
            'connection-queue': ('N3', 'P6', 'P7', 'P10'),
            'building-code': ('B8', 'P3', 'P9'),
            'purchase-commitment': ('I18', 'P5'),
            'worker-transition': ('I18', 'P12'),
            'emissions-inventory': ('C5', 'P1', 'P2', 'P13', 'P15'),
            'independent-review': ('C17', 'P13'),
            'finance-risk': ('P4', 'P5', 'P14'),
            'power-transfer': ('N1', 'P16'),
            'service-repair': ('A10', 'P16'),
            'drought-rules': ('W8', 'P16'),
            'adaptation-review': ('A8', 'P18'),
            'reversal-liability': ('C17', 'P18'),
        }
        for name, sources in shared.items():
            for key in sources:
                with self.subTest(name=name, source=key):
                    self.assertIn(f'earth.{name}', targets[f'candidate:{key}'])

    def test_charging_does_not_imply_export_or_stationary_storage(self):
        targets, _ = reconcile(self.catalogue, self.ledger)
        charging = targets['candidate:T10']
        self.assertIn('earth.charge-vehicles', charging)
        self.assertIn('earth.vehicle-export', charging)
        self.assertNotIn('earth.vehicle-export', targets['candidate:S6'])
        self.assertNotIn('earth.battery', targets['candidate:T9'])

    def test_citation_alone_does_not_close_review(self):
        self.rows.remove(self.review('smac:Quantum'))
        targets, pending = reconcile(self.catalogue, self.ledger)
        self.assertIn('earth.test-tandems', targets['smac:Quantum'])
        self.assertIn('smac:Quantum', pending)

    def test_no_duplicate_decisions_across_batches(self):
        self.rows.append(dict(self.rows[0], batch='4C.8'))
        with self.assertRaisesRegex(ValueError, 'Duplicate review'):
            reconcile(self.catalogue, self.ledger)

    def test_invalid_source(self):
        self.rows[0]['source'] = 'candidate:G999'
        with self.assertRaisesRegex(ValueError, 'Unknown review source'):
            reconcile(self.catalogue, self.ledger)

    def test_split_requires_multiple_targets(self):
        self.review('smac:Super')['decision'] = 'split'
        with self.assertRaisesRegex(ValueError, 'split needs multiple'):
            reconcile(self.catalogue, self.ledger)

    def test_merge_requires_reviewed_partner(self):
        self.rows.remove(self.review('candidate:N6'))
        targets, _ = reconcile(self.catalogue, self.ledger)
        self.assertIn('earth.adequacy-test', targets['smac:Space'])
        self.rows.remove(self.review('smac:Space'))
        with self.assertRaisesRegex(ValueError, 'merge needs another'):
            reconcile(self.catalogue, self.ledger)

    def test_exclusion_cannot_have_targets(self):
        self.review('candidate:G1')['decision'] = 'exclude'
        with self.assertRaisesRegex(ValueError, 'excluded source still has targets'):
            reconcile(self.catalogue, self.ledger)

    def test_removing_definition_breaks_mapping(self):
        definitions = self.catalogue['definitions']
        definitions.remove(next(item for item in definitions if item['id'] == 'earth.urban-cable'))
        with self.assertRaisesRegex(ValueError, 'no catalogue target'):
            reconcile(self.catalogue, self.ledger)
        self.review('smac:Super')['decision'] = 'exclude'
        targets, pending = reconcile(self.catalogue, self.ledger)
        self.assertNotIn('smac:Super', pending)
        self.assertEqual(targets['smac:Super'], [])

    def test_reason_is_required(self):
        self.rows[0]['reason'] = '  '
        with self.assertRaisesRegex(ValueError, 'reason'):
            reconcile(self.catalogue, self.ledger)
