# Earth 2100 · Catalogue, reconciliation and school pilot

[Design and acceptance cases](../DESIGN.md) · [Research index](../README.md)

Stage 4C reconciliation is complete. Stage 4D is connecting the catalogue in tested slices. The pilots evaluate selected construction starts, one directed electricity transfer, school dispatch, generation, chronological storage and flexible service acceptance cases, not the full network. Validation reads the local research catalogue and `smac.json` without needing the original game, scraped wiki or ETS archive.

## Run from the repository root

Use Python 3.9+ (tested with 3.13). Create the environment once. Installing the JSON Schema library requires access to your package index; validation and tests then run offline. On Windows:

```sh
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r earth/requirements.txt
.venv/Scripts/python.exe earth/validate.py --audit
.venv/Scripts/python.exe earth/pilot.py
.venv/Scripts/python.exe -m unittest discover -s earth -v
```

On Linux or macOS substitute `.venv/bin/python` for `.venv/Scripts/python.exe`. Use `python3` to create the environment if necessary.

## Data contract

- [catalogue.json](catalogue.json) contains reusable definitions and relationships, checked against [catalogue.schema.json](catalogue.schema.json) (JSON Schema Draft 2020-12). `version` identifies the format. IDs such as `earth.install-pv` are stable across renames and independent of display order, research track and historical IDs. Retain IDs when only wording changes.
- Each definition is knowledge, capability, project, institution or operation. `sources` reference a `candidate:` heading from `missing/*.md` or a `smac:` key from `smac.json`. For example `smac:Quantum` refers to [Quantum Power](../retrospective/quantum-power.md), an analogy for tandem research, not a required historical technology. Several definitions may share a source. A citation alone does not mark a source as reviewed.
- [school.json](school.json) contains regional availability and crew capacity, ordered requests, a commissioned site and independent interval overrides. [school.schema.json](school.schema.json) checks this particular fixture format, not all future regions. Overrides replace entire fields, including the battery inventory. Each interval starts from the same base, not the previous interval's result.
- [validate.py](validate.py) checks both schemas, duplicate identifiers, research provenance, graph endpoints, phase compatibility and scenario references. [test_pilot.py](test_pilot.py) holds the expected results, not the catalogue. No historical prerequisites or simulation state are written back.

## Reconciliation

Run `.venv/Scripts/python.exe earth/validate.py --report` for the forward crosswalk, including every Earth ID linked to each reviewed source and the reasoning. Use `--pending` to list unreviewed sources, including those already cited. Both switches also validate the catalogue and school. Run the test suite above to check the exact membership of completed batches.

[reconciliation.json](reconciliation.json) records one editorial decision per reviewed source under [its schema](reconciliation.schema.json). The catalogue's `sources` are the only stored links. The validator inverts them, so adding a definition also updates its source's report. There are no prerequisite implications. A source not yet reviewed is pending, never implicitly excluded.

| Decision | Contract |
| --- | --- |
| `retain` | One direct Earth counterpart. |
| `split` | At least two definitions embody distinct parts of the source. Targets can also be shared with other sources. |
| `merge` | One counterpart shared with another reviewed source. No duplicate capability is created. |
| `analogy` | One or more targets inherit a question or idea, not the original mechanism. This interpretation takes precedence over counting targets. |
| `exclude` | No catalogue target. Record the reason even when nothing is carried forward. |

When expanding a branch, review the existing targets before adding IDs. Update the decision and reason if a later addition changes the interpretation. Preserve the original batch and add an exact coverage test for each new batch. A reference to an item from another branch is not a reason to close that review early. Use `--audit` for the completed 4C corpus: it rejects pending decisions, checks the 144/77 source counts and matches the review IDs in `retrospective/*.md` to `smac.json` one-to-one. Ordinary validation still supports partial drafts. Run the tests as well for exact batch membership, the original pilot IDs and the zero-exclusion baseline.

### 4C.1 · Electricity

[Generation](../missing/generation.md) separates onshore and offshore projects but shares wind delivery. [Networks](../missing/grid.md) separates physical headroom, permissions and reliability assessment. [Storage](../missing/storage.md) distinguishes inventory, discharge and scheduling. Natural inflows are not recovered pumping energy; a heat store is not a battery. Carry these boundaries into later branches.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Quantum Power](../retrospective/quantum-power.md) | Analogy | Optional tandem study and evidence; conventional PV remains independent. |
| [Fusion Power](../retrospective/fusion-power.md) | Split | A pilot can finish without producing evidence of competitive power. No commercial generator assumed. |
| [Superconductor](../retrospective/superconductor.md) | Retain | A specialist urban cable project, not a gate on ordinary transmission. |
| [High Energy Chemistry](../retrospective/high-energy-chemistry.md) | Analogy | Battery capability and dispatch shared with S1. |
| [Polymorphic Software](../retrospective/polymorphic-software.md) | Analogy | Evaluate load forecasts, not self-rewriting software. |
| [Controlled Singularity](../retrospective/controlled-singularity.md) | Merge | N6 tests the consequences of an absent breakthrough instead of adding a speculative generator. |

### 4C.2 · Buildings and transportation

The [building](../missing/buildings.md) and [mobility](../missing/mobility.md) cases ask what service a household receives. All B1–B16 and T1–T16 now have decisions. Eight previously defined IDs carry into this batch: `earth.module-delivery`, `earth.backup`, `earth.refuge`, `earth.feeder-import`, `earth.thermal-store`, `earth.thermal-dispatch`, `earth.flex-contract` and `earth.shift-demand`. Shared provenance identifies the same concept, not a mandatory dependency or a new instance at every site.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Industrial Automation](../retrospective/industrial-automation.md) | Split | Separate factory skills, order scheduling and fitting panels to occupied buildings. |
| [Photon/Wave Mechanics](../retrospective/photon-wave-mechanics.md) | Analogy | Install reflective roofs now or test specialist materials against occupied-room conditions. |
| [Centauri Empathy](../retrospective/centauri-empathy.md) | Analogy | Residents can shape shade networks and maintain trees after planting. |
| [Secrets of the Human Brain](../retrospective/secrets-of-the-human-brain.md) | Analogy | Assess classroom heat, attendance and learning without promising a cognitive upgrade. |
| [Doctrine: Mobility](../retrospective/doctrine-mobility.md) | Analogy | Measure feasible return trips, including after the last regular departure. |
| [Monopole Magnets](../retrospective/monopole-magnets.md) | Analogy | Electrify a corridor and operate passenger services without exotic physics. |
| [Matter Compression](../retrospective/matter-compression.md) | Merge | Compare freight packing against weight and volume constraints within T11. |
| [Doctrine: Air Power](../retrospective/doctrine-air-power.md) | Analogy | Check where rail can replace flights and who receives scarce lower-emission fuel. |

**Carry into 4D and 5:** a bus depot and heat pump on the same feeder compete for import headroom during the same hour. Flexible scheduling can move either load, but must honour both departure charge and comfort. A vehicle becomes a potential export resource only with compatible equipment and consent. An installed vehicle pack cannot also count as a retired stationary pack. Separate sites need separate state even when their definitions match.

Passenger and freight operations share `earth.rail-paths`; an unused track at midnight does not guarantee a commuter slot at noon. The `earth.access-audit` should compare improved transport with moving a service closer, using the same feasible return journey. These constraints are design requirements, not yet simulated results.

### 4C.3 · Industry, materials and manufacturing

The [industrial study](../missing/industry.md) compares equal services, not equal tonnes of output. I1–I18 and twelve historical entries add 45 definitions. The ledger records why a proposal survived; a shared source does not require the player to adopt every option.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Industrial Base](../retrospective/industrial-base.md) | Split | Survey capacity, certify reuse, grade scrap and plan the changeover with workers. |
| [Industrial Economics](../retrospective/industrial-economics.md) | Split | Compare material budgets including imports with redesign at equal service. |
| [Applied Physics](../retrospective/applied-physics.md) | Merge | I2 workshops can make and inspect a discontinued spare. |
| [Industrial Nanorobotics](../retrospective/industrial-nanorobotics.md) | Analogy | Return tested assemblies to service instead of shredding them. |
| [Matter Editation](../retrospective/matter-editation.md) | Analogy | Specify reversible joints and access to parts records. |
| [Matter Transmission](../retrospective/matter-transmission.md) | Analogy | Transmit approved designs; compare local fabrication with stocked spares. |
| [Silksteel Alloys](../retrospective/silksteel-alloys.md) | Analogy | Test complete components under local exposure and repair conditions. |
| [Super Tensile Solids](../retrospective/super-tensile-solids.md) | Analogy | Compare fatigue and downtime of lightweight and conventional structures. |
| [Nanometallurgy](../retrospective/nanometallurgy.md) | Merge | I10 trials compare conductor losses, service life and recoverable metal. |
| [Frictionless Surfaces](../retrospective/frictionless-surfaces.md) | Merge | Test pump wear and energy per unit delivered at equal lift. |
| [Organic Superlubricant](../retrospective/organic-superlubricant.md) | Split | Test compatibility and manage spills separately. |
| [Synthetic Fossil Fuels](../retrospective/synthetic-fossil-fuels.md) | Split | Trace carbon, synthesise products and qualify fuel for use. |

**Carry into 4D and 5 — proposed checks, not simulated results:**

- **Rebuild a district (I1–I6, I10).** Retained beams and batteries still in service yield no scrap. Sort before crushing; copper contamination can rule out a steel order despite ample tonnage. Scrap and primary iron share `earth.arc-furnace` capacity. A failed `earth.ore-pilot` must leave both routes available.
- **Supply concrete (I7–I9).** Calculate binder demand from volume and dosage. In the optional joint route, recovered paste replaces some flux in an actual `earth.steel-heat`. Count energy once and qualify slag before sending it to `earth.blend-cement`. A mill closure removes this supply. Electric kiln heat does not prevent CO₂ from limestone decomposition.
- **Dispatch heat and hydrogen (I11–I14).** Internal reuse reduces B13 exports; S4 storage must meet temperature and power requirements. Compare grid dispatch with and without electrolysis. Hydrogen sent to iron, ammonia or fuels cannot also supply S5 reconversion. Imported fertiliser bypasses local synthesis, not field emissions.
- **Follow the carbon (I15–I16).** Record generated, captured, transferred and released mass separately. Fossil exhaust converted to fuel is released at combustion. Leave transport, durable storage and independent verification to [C16–C17](../missing/carbon-removal.md); storage of fossil emissions is not atmospheric removal.
- **Delay commissioning (I17–I18).** If the new line slips two years, compare bridge imports with keeping the old line open. Check outstanding orders, district heat customers, rail deliveries, payroll and cumulative emissions during overlap. Neither a purchase agreement nor retraining produces steel.

### 4C.4 · Agriculture, food, water and life sciences

The [food and water study](../missing/food-water.md) follows what reaches households and what remains for the next season. F1–F12, W1–W8 and thirteen historical decisions add 59 definitions. The health proposals measure continuity of care rather than treating a scientific discovery as a service delivered.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Gene Splicing](../retrospective/gene-splicing.md) | Analogy | Compare varieties, storage and supplier diversity by bad-year diets and affordability. |
| [Advanced Military Algorithms](../retrospective/advanced-military-algorithms.md) | Analogy | Compare total meals delivered with minimum service in every district. |
| [Advanced Subatomic Theory](../retrospective/advanced-subatomic-theory.md) | Analogy | Can soil moisture observations change irrigation before a dry spell? |
| [Graviton Theory](../retrospective/graviton-theory.md) | Analogy | Compare regional surveys with more wells by uncertainty reduced. |
| [Nanominiaturization](../retrospective/nanominiaturization.md) | Analogy | Compare pressure sensors with manual leak surveys; both need repair crews. |
| [Applied Gravitonics](../retrospective/applied-gravitonics.md) | Analogy | Separate natural elevation from pumping uphill for later service. |
| [Nonlinear Mathematics](../retrospective/nonlinear-mathematics.md) | Merge | Test W7 and W8 options across consecutive dry years at equal demand. |
| [Environmental Economics](../retrospective/environmental-economics.md) | Split | Compare upstream stewardship payments with downstream treatment and service. |
| [Biogenetics](../retrospective/biogenetics.md) | Analogy | Share evidence of unmet need while districts retain control of records. |
| [Bio-Engineering](../retrospective/bio-engineering.md) | Analogy | Test referrals when a bridge closes, including the return journey. |
| [Biomachinery](../retrospective/biomachinery.md) | Analogy | Power and supply devices for residents who cannot travel. |
| [Retroviral Engineering](../retrospective/retroviral-engineering.md) | Analogy | Fund follow-up across jurisdictions after displacement. |
| [Neural Grafting](../retrospective/neural-grafting.md) | Analogy | Measure time without a functioning aid and respect user choice. |

**Carry into 4D and 5 — acceptance examples, not simulated outcomes:**

- **Irrigation rebound.** In the illustrative reach with inflow 150 million m³, gauge flow equals inflow minus diversion plus usable returns arriving this season. The old system gives 150 − 100 + 30 = 80; drip gives 150 − 80 + 15 = 85. With 20% more area, 150 − 96 + 18 = 72. A diversion cap of 100 passes all three; a gauge minimum of 80 rejects the last. If half the fixed-area return is delayed, only 77.5 arrives now. Keep the rest in storage until it arrives.
- **Competing water claims.** A turbine release can continue downstream. Diverted effluent cannot also remain in the river. Count seepage entering an aquifer once, not as an immediate return as well. Test W6 load shifting against actual product storage; a full W7 tank has no flood headroom.
- **Feed households.** At 90% distribution survival, improving storage survival from 80% to 90% raises delivery from 720 to 810 tonnes per 1,000 harvested. Growing 1,125 tonnes at the old loss rates also delivers 810. Compare land and water with cold-chain power and outages. Protect planting seed, deduct donations before recovery and check affordability after delivery.
- **Account for land and nutrients.** Count F8 land once and use G1 for electricity. Keep I14 manufacture separate from F4 field losses. Debit recovered nutrients from manure or wastewater before reuse. Pass the same soil carbon history and surviving farm habitat to 4C.5, including reversals.
- **Interrupt care.** Compare backup at clinics with home delivery and replacement support during an outage. Check missed visits and days without functioning aids by district. Use the same `earth.care-access` measure for A10 continuity planning.

### 4C.5 · Climate science, adaptation and ecology

[Climate evidence and carbon management](../missing/climate.md) and [adaptation and ecosystem recovery](../missing/adaptation.md) contribute 36 candidates. Together with fifteen historical reviews they add 78 definitions. Use the same physical record when two branches describe the same event: a floodplain can reduce flood peaks before native habitat recovers, and neither outcome proves carbon removal.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Unified Field Theory](../retrospective/unified-field-theory.md) | Analogy | Compare coupled rainfall, river and surge models with separate hazard maps. |
| [Intellectual Integrity](../retrospective/intellectual-integrity.md) | Split | Give reviewers access to archived baselines and publish corrections to climate claims. |
| [Probability Mechanics](../retrospective/probability-mechanics.md) | Analogy | Set action thresholds using the cost and effectiveness of precautions. |
| [Doctrine: Initiative](../retrospective/doctrine-initiative.md) | Split | Pre-authorise relief funds and check when help actually arrives. |
| [Mind/Machine Interface](../retrospective/mind-machine-interface.md) | Analogy | Offer accessible ways to receive, request or decline help. |
| [Doctrine: Loyalty](../retrospective/doctrine-loyalty.md) | Analogy | Fund local coordination without making public services depend on voluntary membership. |
| [Homo Superior](../retrospective/homo-superior.md) | Analogy | Check both heat exposure and pay after changing shifts. |
| [Ecological Engineering](../retrospective/ecological-engineering.md) | Analogy | Negotiate floodplain space, reconnect the river and check displaced risk. |
| [Applied Relativity](../retrospective/applied-relativity.md) | Analogy | Estimate relative sea level without adding subsidence twice to gauge observations. |
| [Doctrine: Flexibility](../retrospective/doctrine-flexibility.md) | Analogy | Reserve land and compare time to failure with the next option’s lead time. |
| [Centauri Ecology](../retrospective/centauri-ecology.md) | Analogy | Keep seasonal baselines through changes in land ownership. |
| [Advanced Ecological Engineering](../retrospective/advanced-ecological-engineering.md) | Analogy | Connect habitat across working land and test landscape recovery. |
| [Centauri Genetics](../retrospective/centauri-genetics.md) | Analogy | Track movement, recruitment and diversity over generations. |
| [Centauri Psi](../retrospective/centauri-psi.md) | Analogy | Compare restoration with natural recovery across repeated disturbances. |
| [Centauri Meditation](../retrospective/centauri-meditation.md) | Analogy | Revise harvest rules with local rights holders while protecting sensitive observations. |

**Carry into 4D and 5 — illustrative acceptance cases, not simulated results:**

- **Climate accounts.** Distinguish a hot year from a sustained trend, atmospheric growth from emissions, and a reconstructed annual carbon balance from a remaining CO₂ budget. Keep methane, N₂O and fluorinated gases visible. Do not subtract natural sinks twice or spend a CO₂-only budget in CO₂-equivalent. C18 supports research and oversight only, with no deployment, credit or prerequisite for success.
- **Cement district.** With the [worked boundary](../missing/climate.md), 700 t process CO₂ − 590 stored + 40 supply emissions leaves 150 t. Storing 190 t from air at 40 t additional emissions removes 150 t net. Total stored is 780 t, not 780 t removed. Raising the air plant’s emissions to 200 t leaves 160 t district emissions. Track later releases by origin; a reserve can fund replacement but cannot erase a release.
- **Flood warning.** Six loads of 80 places with eight adapted places each serve only 48 of 80 people needing support. With full outreach, 32 remain exposed despite 480 nominal places. Sixteen adapted places per load allow all 480 to travel, but closing the road one slot earlier leaves 80 exposed. Reserve T6 vehicles and crews once; confirm safe arrivals and staffed shelter separately.
- **Heat, smoke and recovery.** Reuse B16 cooling space only for hours when A5 filtration and cooling both work. Compare restoring 900 households at hour 2 and 100 at hour 24 (4,200 household-hours lost) with restoring all at hour 5 (5,000). Report the longest outage and care interruptions alongside the total.
- **Habitat and carbon.** Use W8 flows and C11 wetland fluxes alongside E5 habitat observations. Compare with both degraded and intact references. Track methane after rewetting; avoided peat oxidation is not new uptake. A signed corridor agreement or populated conservation collection is not evidence of wild population recovery.

### 4C.6 · Computing, communications, fundamental science and space

Twelve historical reviews add 24 definitions. No new Stage 3 candidates are needed. A region can share satellite data, buy a forecast or contract a survey without building a launch industry or inventing a processor. Preserve manual reporting, staffed assistance and conventional survey options. A gap in the record changes what the player knows, not the underlying river flow or habitat.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Information Networks](../retrospective/information-networks.md) | Split | Connect existing gauges; relay readings with time, units, reference level and quality flags. |
| [Planetary Networks](../retrospective/planetary-networks.md) | Split | Negotiate access upstream and compare local warning reach during an outage. |
| [Orbital Spaceflight](../retrospective/orbital-spaceflight.md) | Split | Acquire shared data, overlap replacement instruments and check changes against wells and land motion. |
| [Singularity Mechanics](../retrospective/singularity-mechanics.md) | Analogy | Fund common calibration and archive custody after a partner withdraws. |
| [Secrets of Alpha Centauri](../retrospective/secrets-of-alpha-centauri.md) | Analogy | Publish gaps and disagreement between remote and local observations. This is a service, not an endgame gate. |
| [Pre-Sentient Algorithms](../retrospective/pre-sentient-algorithms.md) | Split | Test learned and physical forecasts at equal response budgets and measure usable lead time. |
| [Digital Sentience](../retrospective/digital-sentience.md) | Analogy | Compare conversational guidance with translated guides and staffed lines when a refuge closes. |
| [Self-Aware Machines](../retrospective/self-aware-machines.md) | Analogy | Compare scheduled and condition-based maintenance on outages, missed failures and false callouts. |
| [Optical Computers](../retrospective/optical-computers.md) | Split | Compare optional accelerators with efficient electronics or retaining the fleet at matched forecast quality. |
| [Quantum Machinery](../retrospective/quantum-machinery.md) | Split | Test gravity-assisted surveys independently of materials simulation. Confirm suspected voids by inspection. |
| [Superstring Theory](../retrospective/superstring-theory.md) | Analogy | Fund theory and training without promising an application. Record verified reusable methods separately. |
| [Advanced Spaceflight](../retrospective/advanced-spaceflight.md) | Analogy | Compare orbital power with terrestrial portfolios at equal reliability, including debris obligations and delayed supply. |

**Carry into 4D and 5 — illustrative acceptance cases, not simulated results:**

- **An upstream gauge buys one more trip.** Extend the [4C.5 flood case](../missing/adaptation.md). A useful reading occurs 240 minutes before closure. Allow 20 minutes for local interpretation and warning. Reducing reporting delay from 40 to 10 minutes leaves 180 instead of 150 minutes after 30 minutes of mobilisation. At 30 minutes per load this buys six loads instead of five. With full outreach, 80 places per load and 16 adapted places, exposure falls from 80 people to zero. Repeat with the wrong gauge datum: a faster but unusable reading must not advance dispatch. Keep the T6 fleet and A2 shelter constraints.
- **Efficient forecasts, higher total demand.** For a fixed period, 100 accepted forecasts at 10 kWh each use 1,000 kWh. At 6 kWh each the same workload uses 600 kWh, but 180 accepted runs use 1,080 kWh. Include failed runs, cooling, idle load and data movement in metered energy per accepted forecast. Compare at equal skill and deadline, track manufacturing separately and ask what decisions changed with additional forecasts.
- **Evidence can rule out a purchase.** A survey trial may reduce unnecessary road closures while a simulation trial fails to beat existing software. Neither result implies the other. A theoretical fellowship may retain staff without producing a reusable method. A negative orbital power assessment can avoid a poor investment; it supplies no electricity, authorises no solar intervention and cannot block terrestrial alternatives.

### 4C.7 · Economics, institutions and political philosophy

The [institutions study](../missing/institutions.md) closes the final 18 contemporary reviews. Nine historical proposals bring this batch to 27 decisions and 40 new definitions. A municipal utility, a cooperative generator, private installers and a national levy can coexist. Record who has authority, who bears risk, who does the work and who receives the service. No policy label supplies a permanent modifier.

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Social Psych](../retrospective/social-psych.md) | Analogy | Let households revise a heating proposal; compare actual winter costs by tenure. |
| [Cyberethics](../retrospective/cyberethics.md) | Analogy | Support offline appeals and check how many errors are corrected before the service deadline. |
| [Ethical Calculus](../retrospective/ethical-calculus.md) | Analogy | Compare discount rates alongside physical risks and safety obligations. |
| [Planetary Economics](../retrospective/planetary-economics.md) | Split | Reconcile partner records, embodied product impacts and trade rules. |
| [Sentient Econometrics](../retrospective/sentient-econometrics.md) | Analogy | Model bills, income and safe service under alternative weather and price assumptions. |
| [The Will to Power](../retrospective/the-will-to-power.md) | Analogy | Compare negotiated closure promises with subsequent earnings and municipal services. |
| [Temporal Mechanics](../retrospective/temporal-mechanics.md) | Analogy | Show the next affordable replacement date before committing to a long-lived asset. |
| [Secrets of Creation](../retrospective/secrets-of-creation.md) | Analogy | Publish assumptions and disagreements; a revised forecast does not choose public goals. |
| [Eudaimonia](../retrospective/eudaimonia.md) | Analogy | Report district shortfalls and ecological overshoot separately from the outset. Qualification and durability belong to 4C.8. |

**Carry into 4D and 5 — illustrative acceptance cases, not simulated results:**

- **One levy, two promises (P1–P3, P8–P9).** In the [100-home example](../missing/institutions.md), a 50-credit charge on 400 t raises 20,000. Retrofitting 20 homes cuts emissions to 300 t, leaving 15,000 in receipts. Grants of 12,000 leave a 30-credit dividend per home. Keeping the original 200-credit dividend needs 17,000 outside funding. Both retrofit plans have the same 15,000 first-year net resource cost. Recompute completions if tenants cannot commission work or raise their 400-credit contribution. Under a binding cap, also check whether freed allowances are used elsewhere.
- **Finance versus delivery (P4–P7, P10).** Keep both pilot finance links optional. A guarantee creates contingent risk, a bond creates debt and an order reserves neither installers nor grid capacity by itself. Double the approved budget with the same staff and check the B7 order and N3 connection queues. Compare bills and participation for non-members as well as owners.
- **Rights and outcomes (P11–P13).** Consultation can change the proposal but cannot replace required consent. Track appeal delays, earnings after closure and regional tax receipts. Compare the package against a credible alternative and avoid attributing the same saving to every component.
- **Shared obligations (P14–P16).** Match donor and recipient records to one asset. If closing a plant removes 100 domestic emissions units but equivalent imports add 120 elsewhere, global emissions rise by 20. Never sum territorial and consumption views. Test mutual aid with both regions short of the same crews, water or power.
- **Long horizons (P17–P18).** Heating equipment installed in 2035 for 25 years normally lasts until 2060. A 2050 retirement mandate strands ten years unless conversion is feasible; a sales restriction need not retire it. Discounting changes present values, not the retirement date or physical exposure. Preserve records and successor duties when an operator fails.

### 4C.8 · Endgame and completeness audit

| Historical source | Decision | What survives |
| --- | --- | --- |
| [Threshold of Transcendence](../retrospective/threshold-of-transcendence.md) | Analogy | A shared milestone opens assessment to everyone. No region owns the right to qualify. |
| [Transcendent Thought](../retrospective/transcendent-thought.md) | Analogy | Repeat the review over time rather than awarding research points for repetition. |

Three definitions complete the catalogue. `earth.reporting-compact` sets common reporting and independent access rules. `earth.evidence-check` tests record coverage and uncertainty. `earth.durability-review` examines recovery and renewal commitments. **Qualification and success are scenario judgements, not catalogue nodes.** The following is a proposed Stage 5 rule, not an executable victory check or a scientific definition of a safe threshold.

#### A shared assessment, not a race

1. **Publish the tests from turn one.** Show each district’s service minima, regional ecological limits, cumulative CO₂ allowance, evidence requirements, recovery deadlines and review dates. Show how regional budgets were allocated. Use `earth.social-ecological-report` even before a common reporting agreement exists. Any coalition can establish comparable accounts; all regions may present evidence, including non-founders.
2. **Check qualification at each review.** Require safe housing, food, water, energy and care in every district, plus compliance with the scenario’s cumulative and local ecological limits. Review traded impacts and displaced residents across both sides of a border. Record known breaches explicitly. Mark unresolved evidence gaps as **unverified**, never as zero damage or proof of failure. Independent reconstruction may resolve a gap; changing a boundary cannot erase the old record.
3. **Check durability separately.** For a qualified region, examine the preceding ten complete years (illustrative: 2091–2100 inclusive). Use actual interruptions and replay the same specified drought, flood and grid outage for competing plans. Test the last district to recover each service against its published deadline, not just total outage hours. Keep hypothetical losses separate from actual history. Verify the next replacement cycle has funding and accountable operators after temporary grants expire. No speculative breakthrough may be assumed.
4. **Reassess rather than accumulate points.** Several regions can succeed. Current qualification can lapse; a failed durability test need not imply a current service shortfall. Show which district, limit, missing record or obligation prevents a pass. A later review uses a rolling service history but never resets cumulative emissions. Keep the 2100 assessment as a dated result; optional continuation can demonstrate later recovery without rewriting it. Report global conditions separately so one region’s result cannot certify the planet.

#### Acceptance cases for Stage 5

Assume all unmentioned checks pass. The seven-day deadline below is an invented scenario parameter.

| Case | Expected result |
| --- | --- |
| Both regions end 2100 with safe water. The same flood interrupts the last district for two days in one and six weeks in the other. | Both currently qualify; only the first meets the seven-day recovery test. A national average cannot hide the second district. |
| Every service recovers promptly but an expiring grant is the only funding for pump replacement. | Current qualification is possible; durability fails until renewal is credibly covered. |
| One district lacks independently checkable water records for two years. | The decade is unverified, even if the latest survey passes. Better evidence may change the judgement without changing past service. |
| A clean final year follows a cumulative budget breach that remains outstanding. | No qualification. Neither the rolling window nor an unrelated social gain cancels the breach. |
| Two regions use different ownership models, share the same public records and satisfy every test. | Both succeed, regardless of which funded the reporting system. |

#### Stage 4C audit

| Corpus | Retain | Split | Merge | Analogy | Exclude | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage 3 candidates | 4 | 140 | 0 | 0 | 0 | 144 |
| Historical entries | 1 | 16 | 6 | 54 | 0 | 77 |
| **Total** | **5** | **156** | **6** | **54** | **0** | **221** |

The 4C snapshot has **376 definitions**: 23 knowledge, 43 capabilities, 106 projects, 59 institutions and 145 operations. Of these, 212 cite multiple sources and 118 cite both corpora. All 879 citations are provenance, not dependencies. No entire source was excluded; an analogy can reject the original mechanism. The 20 school pilot IDs and their kinds are preserved. The 14 pilot relationships are unchanged. This audit checks coverage and consistency, not scientific calibration, reachability or play balance.

## Reading a relationship

`from` is the subject: a project **requires** knowledge, an institution **governs** an operation, a meter **measures** it. `actor` names a responsible role, `scope` selects site, region or global context and `phase` is start, commission or operate. For `governs`, `improves` and `measures`, phase describes the target action. Otherwise it describes the subject. The Python endpoint table narrows the allowed kind pairs for this pilot.

All applicable gates must pass. One `alternative` edge represents an OR of complete AND routes: `(supplier AND delivery) OR (factory AND inputs)`. A partial route cannot be completed with an unrelated part of the other route. Multiple alternative edges would each need a complete route. Unlike `requires`, `improves` is not a gate. `produces` links a project to the knowledge or functionality it supports, not guaranteed success or an immediate energy credit.

## Stage 4D · Dependency network

### 4D.1 · Solar, wind and grid connections

[Generation G1–G3](../missing/generation.md) and [delivery N1–N3](../missing/grid.md) add 15 relationships alongside the 14 pilot examples. All 29 use the existing relationship schema. They touch 31 definitions including route members; this is not a completeness or reachability claim. The N1 source now also supports `earth.transfer-capacity` (377 definitions and 880 citations). A corridor can be inherited, restored or commissioned. Requiring its **construction project** to operate it would incorrectly exclude an inherited link.

| Decision | Representation | Boundary |
| --- | --- | --- |
| Start rooftop or utility solar | Same design knowledge, complete import or factory route, regional `earth.pv-crew` reservation | One crew slot per request for this test interval, not equal labour per MW. No tandem prerequisite. |
| Start wind | Offshore work reserves a regional `earth.wind-port` slot; onshore work does not | Contracted port access can count. Funding, suitability and permission are supplied by the request; vessels and materials are not yet scheduled. |
| Connect a generating site | `earth.connection-queue` governs commissioning of utility PV and both wind projects | A queue position cannot produce power. Both wind projects support the same operation on distinct assets; both PV projects share `earth.grid-solar`. `earth.meter` measures solar output, never adds it. |
| Reinforce a feeder | Reassess `earth.feeder` and `earth.feeder-import` at commissioning | Directional limits on one asset, not two independent transformers. Neither changes the export contract or interregional capacity. |
| Transfer power | `earth.interconnector` produces `earth.transfer-capacity` at commissioning; `earth.power-transfer` requires it at operation | A regional link does not expand the local feeder. Even a usable link can have zero spare headroom or no surplus at the sending end. |

**Executable checks:** run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_electricity.py -v`. The [electricity tests](test_electricity.py) vary requests in memory, leaving the original school file unchanged. A solar farm ahead of the school can take the last crew; an unsuitable farm cannot. A second offshore request must wait for a busy port even while onshore work starts. The commissioned school snapshot must still refer to a rooftop request.

`transfer_hour` models one direction for one hour. A missing regional capability blocks transfer. Otherwise, sent power is the minimum of spare sending supply, sending-end corridor headroom and receiving demand divided by efficiency. With 100 kW surplus, 60 kW headroom, 80 kW residual demand and 10% illustrative losses, send 60 kWh, lose 6, receive 54 and leave 26 unmet by this link. At zero surplus, a wider corridor delivers nothing. These are supplied limits, not inferred from projects. There is no network-wide dispatch, simultaneous flow allocation or automatic coupling to the school.

### 4D.2 · Hydropower, geothermal and civil nuclear generation

[Generation G4–G7](../missing/generation.md) and [Fusion Power](../retrospective/fusion-power.md) add five definitions and 27 relationships. There are now 382 definitions, 887 citations and 56 relationships touching 56 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_generation.py -v` for the [acceptance cases](test_generation.py). The [generation fixtures](generation.py) do not dispatch the whole grid.

**G4 · One release, several services.** `earth.reservoir-release` can improve the timing of `earth.inflow-generation`; it is not a prerequisite for run-of-river power. W8 rules govern managed releases. Storage, basin and compliance accounts observe different aspects of the same flow. In `hydro_hour` all volumes cover one hour. Opening storage plus natural inflow equals closing storage plus downstream water. Downstream water equals turbine passage plus bypass plus spill, not a separate water demand for each beneficiary.

| Illustrative hour | Opening + inflow (m³) | Turbine / bypass / spill (m³) | Closing (m³) | Downstream (m³) | kWh |
| --- | ---: | ---: | ---: | ---: | ---: |
| Run of river, turbine limit 60 | 0 + 100 | 60 / 40 / 0 | 0 | 100 | 12 |
| Request 30, downstream minimum 40, turbine limit 35 | 80 + 20 | 35 / 5 / 0 | 60 | 40 | 7 |
| Wet hour, capacity 100, request 10 | 90 + 50 | 10 / 0 / 30 | 100 | 40 | 2 |
| Following dry hour, minimum 120 | 100 + 0 | 100 / 0 / 0 | 0 | 100 | 20 |

The last two hours share a 200 m³ turbine limit per hour. The dry hour falls 20 m³ short. Assume a fixed illustrative net yield of 0.2 kWh/m³, no evaporation, one downstream gauge before diversions and no credit for unplanned spill. Zero usable storage means run of river. Do not feed pumped returns into this natural-only balance. S3 must track charging energy and losses separately; mixed reservoirs and varying head are not simulated here.

**G5–G6 · Two independent questions.** A regional survey team can investigate a particular prospect. Completing `earth.geothermal-exploration` yields site evidence, not a field. Both the conventional field and the next-generation pilot need a local assessment. Only `earth.geothermal-replication` additionally needs regional evidence for that design; an external trial can supply it. `missing_by_scope` keeps the two records separate. `geothermal_blockers` distinguishes missing (`None`) from adverse (`False`) and accepted (`True`) findings. The graph checks record presence; the fixture checks the verdict. A rejected design does not block conventional development at an otherwise suitable site. Commissioned fields share the net output operation; actual pumping, cooling and decline remain scenario inputs.

**G7 · Retire one asset, not a technology.** The schema adds `retires` with a required effect. Validation limits it to a project withdrawing a capability at site commissioning, here the effective closure date, not completion of all decommissioning work. Readers of the v1 format must recognise the new verb. `station_after` applies a completed project to a copy of one station’s conditions. A new build adds `earth.nuclear-station`; renewal retains one instance. Neither grants `earth.nuclear-licence`. Both conditions must be present to operate. Renewal and retirement require the existing station, not current permission to generate. Closure withdraws that station and clears its operating permission, preserving stewardship obligations. Test other units with separate records. Licence dates, outages, costs and generation quantities are not inferred. Fusion research produces evidence only.

### 4D.3a · Chronological electricity storage

[Stationary batteries, multiday demonstrations and pumped storage](../missing/storage.md) add 12 relationships and two definitions. The graph now has 384 definitions, 891 citations and 68 relationships touching 65 definitions. `earth.pumped-capacity` permits operation of an inherited or commissioned installation. `earth.storage-record` measures dispatch and the results of a multiday trial; it does not create energy. The trial produces evidence, not a fleet. No graph schema change was needed: dispatch requires a capability but depletes its **inventory**, not the capability itself.

Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_storage.py -v` for the [acceptance cases](test_storage.py). In [storage.py](storage.py), `dispatch_hours` checks the catalogue’s site gate and runs one store on one bus for consecutive hours. Supply serves demand first. Charge only from the remaining surplus, discharge only against the remaining deficit, and pass each closing balance into the next hour. To resume in a separate call pass the previous `closing_kwh` as `opening_kwh`. Pass `None` instead of a store for the direct-use baseline.

- Power ratings are in kW. Each interval lasts one hour. Inventory is **deliverable kWh**; all round-trip losses are booked on charging. `opening + charge input = closing + discharge + loss`. Do not subtract losses again from delivered output. Pumped storage is a load when charging; its recovered output must not enter G4 as natural inflow.
- `reserve_kw` withholds discharge headroom and `reserve_kwh` protects a deliverable energy floor from ordinary dispatch. Each hour declares its own commitments. A `call_reserve` authorises use of the same stock and power for that hour, not a second supply. `reserve_gap_kwh` reports the energy missing at closing, including after a call. This is not certification of a particular response duration or authority to run an island.
- Example: with 14 kWh initially, 8 kW output, 3 kW and 6 kWh held back and 8 kW residual demand, ordinary dispatch supplies 5 then 3 kWh. A call in hour three supplies the remaining 6 kWh, leaves 2 kWh unmet and creates a 6 kWh reserve gap. Only subsequent charging can refill it.

The tests reproduce [all five island portfolios](../missing/electricity.md) and check each hourly balance. In case D the island generates 26 MWh against 24 MWh of demand, yet curtails 2 MWh and misses 1.6 MWh overnight. Increasing charge power from 2 to 2.25 MW in case E, with the same 16 MWh store, eliminates that day’s shortfall. It ends empty; a following day with zero generation misses all 24 MWh. These are illustrative inputs, not reliability forecasts.

The storage fixture is independent of the school snapshots. It does not yet optimise schedules, track multiple owners, simulate network outages, estimate degradation or model changing reservoir head, makeup water or evaporation. Basin and drought links describe future constraints. The school’s island qualification remains separate.

### 4D.3b · Thermal storage, hydrogen, demand flexibility and aggregation

[S4–S7](../missing/storage.md) add 23 relationships and three definitions: `earth.thermal-capacity`, `earth.hydrogen-reconversion` and `earth.flex-meter`. At 4D.3b the graph had 387 definitions, 895 citations and 91 relationships touching 87 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_flexibility.py -v` for the [acceptance cases](test_flexibility.py). These are independent fixtures in [flexibility.py](flexibility.py), not a joint dispatch optimiser. When combining them, debit each electrical input once from the same available supply. Do not offer the same surplus to several stores.

**S4 · Match the service.** `thermal_hour` carries heating or cooling in kWh thermal. First deduct standing losses, then serve compatible demand, then refill up to capacity. A 60 °C tank can supply a 45 °C service but not a 400 °C process; for chilled storage the inequality reverses. At an illustrative COP of 3, 1 MWh electricity stores 3 MWh of heat; after a 10% standing loss, 2.7 MWh thermal remains. It cannot supply general electrical loads. Each call assumes one fixed temperature and mode, with available equipment power already reflected in the offer. No building comfort or temperature evolution is inferred.

**S5 · One hydrogen inventory.** `hydrogen_balance` uses kWh of fuel on one consistent heating-value basis, not deliverable electricity as in S1. Fill from an allocated electricity offer up to capacity, then debit explicit allocations for iron, ammonia, carbon products and reconversion. Reject overbooking rather than silently prioritising an industry. At 70% conversion to stored fuel and 50% back to power, 100 MWh electricity can return 35 MWh. Allocate 20, 15 and 5 MWh of fuel to iron, ammonia and synthesis and only 30 remain for power, returning 15 MWh. Carry the closing fuel to the next period. Only reconversion needs power equipment. These examples assume compatible delivery and adequate production capacity; they do not infer water use, lifecycle emissions or seasonal leakage.

**S6 · Move work, not the deadline.** `reschedule` replaces one participant’s existing job profile, preserving all other demand and reserve flags. Both profiles must fit the consented half-open window `[release, deadline)`, preserve total job energy and respect equipment limits. Check the resulting gross hourly load against the supplied feeder limit. This checks the schedule, not actual completion; run `dispatch_hours` to identify shortages. No vehicle export is implied.

| [Island case D](../missing/electricity.md), MWh | Day demand | Night demand | Charge input | Curtailed | Night discharge | Unserved | Closing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 8 | 16 | 16 | 2 | 14.4 | 1.6 | 0 |
| Move 125 kW × 16 night hours into 250 kW × 8 sunny hours | 10 | 14 | 16 | 0 | 14 | 0 | 0.4 |

Both use 26 MWh of generation and request 24 MWh. Charging still loses 1.6 MWh. Previously curtailed energy now serves the shifted job directly. This requires genuinely movable demand and 1.25 MW of load capacity; it is not an efficiency bonus or evidence that every day is reliable.

**S7 · Dispatch an existing fleet.** `aggregate_hour` accepts a registry keyed by physical battery ID, deduplicates enrolment, skips opt-outs and dispatches in first-enrolled order on one online feeder. Use the returned `assets` as the next hour’s registry, not a second fleet. Each pack uses the S1 dispatch calculation with its protected kW and kWh. Limit the whole request by remaining feeder headroom. In the test, a 20 kW request delivers 12 kWh in hour one and only 6 kWh in hour two despite 20 kW of feeder headroom in hour two. The protected 6 kWh remains. Delivered energy here is gross response, not a settlement credit: metered change against baseline and rebound still need evaluation. This is neither an islanding qualification nor a model of multiple simultaneous aggregators.

### 4D.3c · Grid-forming support, microgrids and reliability

[N4–N6](../missing/grid.md) add 16 relationships and four definitions: `earth.synchronous-reference`, `earth.island-team`, `earth.critical-plan` and `earth.critical-meter`. At 4D.3c the graph had 391 definitions, 902 provenance links and 107 relationships touching 97 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_reliability.py -v` for the [acceptance cases](test_reliability.py).

**Can the site operate independently?** In [reliability.py](reliability.py), `commission_island` requires a grid-forming device **or** synchronous reference, plus a trained team and agreed critical loads. A passed site test qualifies the site; a failed reassessment withdraws qualification. `assess` accepts inherited qualification but checks reference availability each hour. Without a live reference during disconnection, neither rooftop generation nor the battery serves the site. Stored energy remains in the account. A voltage reference supplies no energy by itself.

**What stays powered?** On one connected bus, use local generation, then imports limited by sending surplus, corridor capacity and losses, then one store. Neighbours facing the same shortage may have nothing to send. Isolated sites cannot import. This pilot sheds all ordinary loads during isolation, even with surplus, as a policy choice. Storage respects prior power and energy reservations unless called for isolated critical loads. Allocate available electricity in declared priority order. With only 5 kW, the clinic gets 4 and water gets 1; reversing the order leaves the entire 4 kW deficit at the clinic. The critical plan determines who bears the shortage.

**Three days disconnected.** Illustrative one-hour steps, not engineering forecasts. A qualified site needs 9 kW continuously: clinic 4, water 2, cold chain 1 and cooling refuge 2. Its empty 144 kWh battery charges at up to 20 kW and discharges at up to 9 kW. Book 90% round-trip efficiency at charging. Each day has eight hours of solar followed by sixteen dark hours. No reserve commitments or overnight reset.

| Day | Daylight supply | Stored at dusk | Delivered in 24 h | Unserved | Closing stock |
|---|---:|---:|---:|---:|---:|
| 1 | 29 kW | 144 kWh | 216 kWh | 0 | 0 |
| 2 | 19 kW | 72 kWh | 144 kWh | 72 kWh | 0 |
| 3 | 29 kW | 144 kWh | 216 kWh | 0 | 0 |

Of 616 kWh generated, 216 go directly to loads and 400 to charging. After 40 kWh of losses, discharge supplies 360 kWh. That delivers **576 of 648 kWh**. Hours 41–48 interrupt all four services together: 32, 16, 8 and 16 kWh unmet respectively. Count eight community shortage hours, not 32. Track each service’s longest continuous interruption separately; recovery ends the streak.

Doubling capacity to 288 kWh still leaves 72 kWh unmet: no extra generation was available to bank on day one. Supplying an extra 10 kW for the eight daylight hours of day two instead adds 80 kWh before losses and eliminates this shortage. Neither a forecast nor a future generator receives automatic energy credit.

**Boundary.** These are electrical shortfalls, not measured health outcomes or water deliveries. The graph connects adequacy tests to transfer, storage, hydrogen, aggregation and backup; the fixture does not dispatch all of them jointly. Compare market and regulated arrangements against the same service target. Routine supply adequacy and disaster restoration are distinct: the scenario specifies outage and recovery times rather than simulating repairs or predicting outage probabilities.

### 4D.4a · Building fabric and ventilation

[B1–B8](../missing/building-envelope.md) add 22 relationships and four definitions: `earth.envelope-survey`, `earth.ventilation-plan`, `earth.ventilation-recovery` and `earth.resident-agreement`. At 4D.4a the catalogue had 395 definitions, 908 citations and 129 relationships touching 115 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_envelope.py -v` for the [acceptance cases](test_envelope.py).

**What changes a building?** A survey precedes insulation, sealing or fitted panels. Air sealing also needs an agreed ventilation plan, not necessarily mechanical heat recovery. Occupied prefabricated renovations require resident agreement and reserve regional factory capacity. The factory delivers physical upgrades; it does not give a second energy discount. Codes govern inspection, not automatic upgrades. Conventional roof coatings need not wait for specialist trials. These graph rules do not schedule construction or set a building’s numerical performance.

**What changes its load?** [design_load](envelope.py) compares steady conditions at the same indoor temperature. Enter as-built values, not project counts. Add planar heat transfer (including windows), thermal bridges and air exchange in W/K. For air use approximately 1.2 J/(litre K) × [operating leakage + delivered ventilation × (1 − effective recovery)] in litres per second. Multiply the total by indoor minus outdoor temperature and divide by 1,000 for kW. Subtract admitted solar and internal gains. Positive net demand needs heating; negative needs cooling. Fan electricity is separate.

| Per home | Fabric W/K | Bridges W/K | Leakage L/s | Ventilation L/s | Total W/K | Heating at 20 K difference |
|---|---:|---:|---:|---:|---:|---:|
| Original | 200 | 40 | 20 | 30 | 300 | 6 kW |
| Renovated | 160 | 20 | 7.5 | 30 | 225 | 4.5 kW |
| Renovated, 75% recovery | 160 | 20 | 7.5 | 30 | 198 | 3.96 kW |

**Reproduce the [100-home decision](../missing/buildings.md#worked-decision--can-100-homes-fit-on-the-existing-feeder).** Hold 20°C indoors, with 20 hours at 10°C outside then four at 0°C. Assume no solar or internal gains. Before renovation the estate needs 300 then 600 kW of heat (8,400 kWh thermal). After renovation without recovery it needs 225 then 450 kW (6,300 kWh thermal). The illustrative 25% saving follows from those inputs, not a universal bonus. Leaving junctions untreated raises the renovated peak to 490 kW. None of these numbers is feeder electricity.

**Check the service.** Only commissioned recovery can temper the balanced ventilation stream. Bypass sets recovery to zero. At 75% the example saves 0.54 kW of heat per home at peak, with a separate 0.05 kW electric fan load. Compare electricity after applying equipment performance. Delivering 10 instead of the specified 30 L/s leaves a 20 L/s shortfall even with 20 L/s of leakage. A pressure test does not certify outdoor-air delivery. These are invented scenario values, not ventilation standards.

**Check both seasons.** In the renovated home, blocking 80% of 3 kW of window gains cuts cooling from 5.25 to 2.85 kW at 35°C outside and 25°C inside. Leave the same shade down at 0°C outside and 20°C inside and heating rises from 1.5 to 3.9 kW. With cool outdoor air and strong internal gains, a better insulated building can also need more cooling at unchanged airflow. The pilot does not predict indoor temperatures during outages, humidity, pollutants, roof performance or actual consumption. Those require additional inputs beyond a steady sensible load.

### 4D.4b · Heat pumps, district heating and thermal storage

[Heating research](../missing/heating-cooling.md) adds 18 relationships and six capabilities: `earth.shallow-loop`, `earth.air-pump`, `earth.ground-pump`, `earth.heating-mains`, `earth.cooling-mains` and `earth.heat-exchanger`. At 4D.4b the catalogue had 401 definitions, 914 citations and 147 relationships touching 130 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_heating.py -v` for the [worked schedules](test_heating.py).

Both pump projects reserve regional installers and require refrigerant service. A buried loop is distinct from the pump and from geothermal generation. Neither a renovation nor a feeder upgrade is compulsory. Commissioning grants capability, not a fixed operating efficiency. Controls can coordinate dispatch; the player may also choose a simple schedule.

**Can 100 homes stay within 200 kW?** The [local pilot](heating.py) takes hourly heat requirements from the [building example](#4d4a--building-fabric-and-ventilation) in the tests. Air-source COP (heat output per unit of electricity) falls from 3 for 20 hours to 2 for four hours. Available output is 600 kW thermal. The feeder has 200 kW spare after unrelated demand. Values are illustrative, not equipment ratings or forecasts.

| Local schedule | Peak draw kW | Actual electricity kWh | Unserved heat kWh thermal |
|---|---:|---:|---:|
| Original, resistance | 200 | 4,800 | 3,600 |
| Original, air pump | 200 | 2,800 | 800 |
| Original, air pump + 800 kWh tank | 200 | 3,066.67 | 0 |
| Renovated, air pump | 200 | 2,300 | 200 |
| Renovated, air pump + 200 kWh tank | 200 | 2,366.67 | 0 |
| Renovated, air pump + 600 kWh tank | 150 | 2,300 | 0 |
| Same 600 kWh tank at 90% cycle efficiency | 150 | 2,322.22 | 0 |

Without tanks, raising headroom to 600, 300 or 225 kW respectively restores full resistance, air-source or renovated air-source service at 8,400, 3,200 or 2,400 kWh electric. These are the unconstrained [Stage 3B cases](../missing/buildings.md). The restricted and lossless 600 kWh renovated schedules consume identical electricity, but only one meets demand. A separate ground-source example at COP 3 throughout needs another 10 kW for circulation while running. At 200 kW it misses 120 kWh thermal in the original homes; 210 kW suffices (3,040 kWh electric). This is not a ranking of technologies.

**Why shift more than the minimum?** The renovated peak is 450 kW thermal. At COP 2, 200 kW electric leaves 50 kW × 4 h for the small tank. Limiting the pump to 150 kW instead leaves 150 kW × 4 h. To deliver 600 kWh at 90% efficiency, charge 666.67 kWh thermal at COP 3. That costs 222.22 kWh electric instead of 300 at COP 2. At constant COP 2 the same shift **adds** 33.33 kWh electric. Savings require charging COP × cycle efficiency above displaced COP, absent other losses or auxiliary changes. Prices and emissions need separate inputs.

`heat_hours` serves current heat before charging. Direct heat and charging share both output and electrical limits. A running auxiliary consumes feeder capacity outside COP. `Tank` holds deliverable heat, debits cycle losses once on entry and uses [thermal_hour](flexibility.py) for hourly standing losses and temperature compatibility. Charge rate is input; discharge rate is useful output. Tanks start and finish empty here, with zero standing losses and otherwise lossless cycles unless noted. Carry closing inventory to the next period. The schedule assumes the heater can reach the specified tank temperature at the supplied COP; no additional temperature lift, tank pump load or automatic optimisation is modelled.

**District alternative.** In `district_hour`, a 600 kW thermal source retains 100 internally. Hot mains carrying 500 kW lose 10%, delivering 450 kW. Increasing internal reuse to 200 leaves a 90 kWh shortfall in one hour. At 40°C available against 45°C required, or with a closed factory, none is usable without another source or temperature lift. Chilled mains cannot substitute. A recovered source needs an exchanger; other district sources need not. This separate heat balance does not estimate upstream fuel, pumping, emissions, simultaneous local backup or costs. Reconcile exported heat with industry before combining accounts.

### 4D.4c · Cooling, extreme heat and indoor safety

[B9, B12 and B14–B16](../missing/heating-cooling.md) add 19 relationships and four definitions: `earth.cooling-ready`, `earth.cold-equipment`, `earth.refuge-team` and `earth.temperature-log`. At 4D.4c the catalogue had 405 definitions, 920 citations and 166 relationships touching 141 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_cooling.py -v` for the [acceptance cases](test_cooling.py).

**Replay the [community outage](#4d3c--grid-forming-support-microgrids-and-reliability).** The [reliability pilot](reliability.py) now reports `critical_served_kwh` by service. Use the same battery and priority allocation for all comparisons. The refuge receives up to 2 kWh electric per hour and refrigeration 1; both receive zero in hours 41–48. These are separate allocations. This one-way replay does not return unused electricity to the battery, reschedule other services or draw the power twice. It compares designs under identical allocations, not optimised dispatch.

**Illustrative heatwave.** Each day has eight hours at 40°C, then sixteen at 32°C. Start the continuously occupied refuge at 25°C, also its cooling target. Assume 1 kW internal gains, 3 kW transmitted daylight gain before shading, 30 L/s of background ventilation, COP 3 and 6 kW maximum sensible cooling. Use the [original and renovated envelopes](#4d4a--building-fabric-and-ventilation) without heat recovery. Effective heat capacity is 3 kWh/K unless doubled. Shading blocks 80% of window gains. All cases start the interruption at 25°C. Count hourly **closing** temperatures above a scenario marker of 30°C, not exact elapsed exposure or a health verdict.

| Refuge | End of hour 48 | Peak over 72 hours | Hour endings above 30°C |
|---|---:|---:|---|
| Original | 30.69°C | 32.15°C | 47–57 (11) |
| Original + shade | 30.69°C | 30.69°C | 47–49 (3) |
| Renovated | 30.16°C | 30.59°C | 48–56 (9) |
| Renovated + shade | 30.16°C | 30.16°C | 48 (1) |
| Renovated + shade + 6 kWh/K | 27.97°C | 27.97°C | None |

**Restoration is not recovery.** Shade makes no difference during these eight dark hours. At hour 49 the unshaded original room gains roughly 0.3 × (40 − 30.69) + 3 + 1 = 6.79 kW initially, more than its 6 kW cooling output. It peaks at the end of hour 56. Shade removes 2.4 kW of daytime gain and brings the original room down to 27.74°C by then. The comparison isolates window shade, not the street shade that may help people reach a refuge. Staffing, reachability and temperature are separate checks. Extra ventilation is allowed only when outdoor air is cooler at the start of the hour and flagged clean; smoke blocks this option, not baseline heat exchange.

**Cold room.** Start and target 4°C, conductance 40 W/K, capacity 1.5 kWh/K, COP 2, maximum cooling 2 kW, no solar or internal gains. Closing temperature peaks at 9.38°C in hour 48 and exceeds the illustrative 8°C marker at hours 46–50. Log the excursion beyond power restoration; do not infer product spoilage, medicine viability or regulatory compliance. The graph links commissioning and refrigerant recovery to the common C9 bank; no refrigerant emissions are calculated here.

**Model boundary.** [cooling.py](cooling.py) integrates the single-zone balance `C dT/dt = H (outdoor − indoor) + gains − cooling` exactly for constant hourly inputs. `H` comes from `design_load` converted to kW/K. Cooling is capped by useful output, electricity × COP and need at the target; metered district cooling takes priority under the same output cap. Carry the closing temperature forward. This is a dry sensible model, not a humidity, air-quality, radiant exposure or health model. The separate `district_cooling` balance checks chilled mains, customer temperature, plant output and network losses, then draws from precharged local storage via `thermal_hour(cooling=True)`. Debit upstream charging separately and carry residual stock. Plant electricity, water, heat rejection, travel and occupant behaviour are not simulated.

### 4D.5a · Everyday access

[T1–T8](../missing/everyday-access.md) add 26 relationships and five definitions: `earth.local-appointments`, `earth.walk-wheel`, `earth.cycle-travel`, `earth.bus-fleet` and `earth.rail-operations`. At 4D.5a the catalogue had 410 definitions, 925 citations and 192 relationships touching 162 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_access.py -v` for the [acceptance cases](test_access.py).

**Count people, not departures.** [audit_day](access.py) takes a fixed timetable keyed by leg ID and one request per resident for a single purpose. Each option lists outward and return legs. Check endpoints, connections, transfer time, confirmed appointment, entrance and route accessibility, fares for the party, and seats in both directions. Travel budgets include waiting: first departure to appointment start, then appointment end to arrival home. Only a complete option reserves seats. A carer uses a seat and contributes passenger distance but does not create a second appointment. Refusals retain resident IDs and the first barrier per option. Bookings are feasible plans, not evidence of attendance.

**Reproduce the [120-appointment decision](../missing/mobility.md#worked-decision--120-appointments-one-day).** All residents can make the return journey within 30 minutes each way. Distances are 8 km each way to the centre or 2 km locally. Electric cars draw 0.20 kWh per vehicle-km and buses 1.20 at the meter, including charging losses. Inputs are illustrative. The last two columns show the flat draw to replenish the same energy.

| Plan for 120 visits | Passenger-km | Electric vehicle-km | Meter kWh | 2 h kW | 8 h kW |
|---|---:|---:|---:|---:|---:|
| Distant, solo cars | 1,920 | 1,920 | 384 | 192 | 48 |
| Distant, two per car | 1,920 | 960 | 192 | 96 | 24 |
| Distant, buses carrying 20 | 1,920 | 96 | 115.2 | 57.6 | 14.4 |
| Local, solo cars | 480 | 480 | 96 | 48 | 12 |
| Local, 90 walk or wheel unpowered, 30 solo cars | 480 | 120 | 24 | 12 | 3 |

A six-rider bus ties a solo car per passenger-km here. Add 24 empty vehicle-km to the 20-rider bus plan and the meter rises to 144 kWh. Switching one rider to a cycle does not cancel a scheduled bus. The local clinic needs its own staff, facilities and suitable care; this comparison cannot establish lifecycle costs or emissions.

**Test the last bus.** Six scheduled bus round trips still draw 115.2 kWh when the last return leaves ten minutes earlier, before 20 appointments finish. Only 100 residents have feasible plans; both legs of the final run are empty under advance booking. Restoring the original departure serves all 120 without changing vehicle-km. Adding another round trip instead costs 19.2 kWh plus staffing. In a second test ten of the last twenty finish earlier. The early bus excludes ten late finishers, but the later bus exceeds the early group's waiting budget. Both plans serve 110; each excludes a different group. A through fare also cannot repair a missed transfer.

**Boundary.** Regional fleet, crew and train-path capabilities gate scheduled operations. Individual vehicles, staff and path slots are assumed rostered, not dynamically scheduled. All specified vehicle legs that run count once even when empty; absent service is not an efficiency gain. Allocation follows request and option order, not a global optimum. Step-free flags represent the whole leg. A [refuge](#4d4c--cooling-extreme-heat-and-indoor-safety) can use the same access test without a second indoor cooling credit for street shade. The graph links these audits but does not generate routes or simulate land use.

`flat_recharge` assumes a common window, sufficient plugs and starting charge. At 30 kW spare, only the mixed local plan fits two hours; only distant solo driving fails eight hours. This screens total energy, not availability at departure. Check individual vehicles, overlapping heating loads and feeder limits before promising service. Do not add charging losses to meter-side inputs twice.

### 4D.5b · Electric fleets and charging

[T9–T10](../missing/vehicles-freight.md) add 24 relationships and six definitions: `earth.road-battery`, `earth.charge-points`, `earth.bidirectional-site`, `earth.export-vehicles`, `earth.pack-reuse` and `earth.pack-recycling`. At 4D.5b the catalogue had 416 definitions, 931 citations and 216 relationships touching 173 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_vehicles.py -v` for the [acceptance cases](test_vehicles.py).

**From meter to departure.** [run_depot](vehicles.py) schedules one grid-connected site in whole hours. `DepotHour.parked` lists compatible vehicles in queue order; `plugs` counts working bays. Each active session holds a bay for the hour, even if it finishes early. No automatic deadline optimisation or mid-hour swaps. Imports share headroom after other loads. Trips debit battery energy at departure, never meter energy. A vehicle cannot charge in its departure interval. A trip that would breach the reserve is refused without debit; `missed_kwh` reports the battery-side gap by ID. Specify subsequent availability explicitly. Weather, payload and detours affect the input duty, not a universal range penalty.

**Six clinic buses.** Assign one [16 km round trip](#4d5a--everyday-access) to each bus. Replenishing 115.2 kWh in eight hours averages 14.4 kW, below the 30 kW connection. At 90% charging efficiency each 19.2 kWh meter allocation replaces 17.28 kWh of travel. Each pack starts with 5 kWh reserved and has room for one duty. These are invented usable inventory windows, not full commercial pack sizes.

| Working bays | Time | Meter kWh | Ready at departure |
|---|---:|---:|---:|
| One at 10 kW | 8 h | 76.8 | 4/6 |
| Two at 10 kW | 8 h | 115.2 | 6/6 |
| One at 30 kW | 8 h | 115.2 | 6/6 |
| Two at 10 kW | 2 h | 38.4 | 2/6 |

One 10 kW bay can prepare the sixth bus for an early departure in two hours **only if prioritised** over the other requests in the test. The other vehicles still need later slots. Readiness is not a guarantee that a timetable or passenger connection works.

**Heat and mobility on one feeder.** In a separate scenario, the 120 distant solo cars need 384 kWh at the meter. All are connected for the final four warm and four cold hours of the [100-home heating day](#4d4b--heat-pumps-district-heating-and-thermal-storage), on a 200 kW feeder after unrelated loads. Give each car a separate bay, the same initial reserve and one trip's worth of empty capacity. The per-car limits below are controlled hourly averages, not minimum physical charger currents. Both thermal stores are lossless here. Heating receives priority and delivers all requested heat.

| Tank, kWh thermal | Heating kW, warm / cold | Per-car limit | Fleet kW, warm / cold | Meter kWh | Ready |
|---|---:|---:|---:|---:|---:|
| 600 | 85 / 150 | 0.4 kW | 48 / 48 | 384 | 120/120 |
| 200 | 78.33 / 200 | 0.4 kW | 48 / 0 | 192 | 0/120 |
| 200 | 78.33 / 200 | 0.8 kW | 96 / 0 | 384 | 120/120 |

The larger tank keeps the combined peak at 198 kW. With the smaller tank, equal partial charges leave all cars short, not half the cars ready. Doubling the earlier rate finishes charging before the heating peak. This depends on the parking window and available bays; the examples do not establish a least-cost investment.

**Vehicle export.** A compatible site, network access, export contract, vehicle capability and consent are separate checks. Use the smaller of contractual and physical export limits as input. Export hours do not charge; deferred demand is not export. Protect the pack reserve plus *all* trips still declared in the supplied horizon, without credit for speculative recharge. Include later commitments before authorising export. Of 30 kWh stored, 15 due for travel and 5 reserved leave 10 available. At 90% efficiency that delivers 9 kWh. In a separate refill test the same export needs 11.11 kWh imported at 90% charging efficiency. Total losses are 2.11 kWh. The pilot does not model tariffs, wear or island backup.

**One ID, one destination.** Carry the returned registry forward, not an earlier snapshot. `retire_pack` requires zero remaining usable inventory. A tested workshop conversion replaces the road entry with an empty stationary `Battery` at its verified rating; recycling instead removes road eligibility without crediting recovered materials. Neither record can be retired from road service twice. [Stationary aggregation](flexibility.py) rejects mobile and recycling entries. Production, degradation, replacement economics and material yields remain outside this pilot.

### 4D.5c · Freight, shipping and aviation

[T11–T16](../missing/vehicles-freight.md) add 28 relationships and eight definitions: `earth.hub-handling`, `earth.delivery-audit`, `earth.rail-transfer`, `earth.berth-supply`, `earth.ferry-connection`, `earth.charge-ferries`, `earth.marine-fuel-ready` and `earth.transport-fuel`. At 4D.5c the catalogue had 424 definitions, 943 citations and 244 relationships touching 194 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_freight.py -v` for the [acceptance cases](test_freight.py). The [pilots](freight.py) are separate illustrative balances, not an optimised transport network or empirical performance estimates.

**What reaches the receiver?** Dispatch 48 indivisible one-tonne units, each occupying 1 m³. Trucks have 60 m³ of space. Each travels 50 km loaded and returns 50 km empty. To isolate payload, assume a constant 90 kWh battery duty including auxiliaries, a 10 kWh opening reserve and one hour of charging at 100 kW per working bay, 90% efficiency, on a 400 kW feeder. Match the manifest by pack ID to [actual departures](vehicles.py). A failed departure consumes no route energy; late deliveries still consume it.

| Payload | Working bays | Planned tonnes per truck | Vehicle-km | Meter kWh | On-time tonnes |
|---|---:|---|---:|---:|---:|
| 16 t | 3 | 16, 16, 16 | 300 | 300 | 48 |
| 14 t | 4 | 14, 14, 14, 6 | 400 | 400 | 48 |
| 14 t | 3 | 14, 14, 14, 6 | 300 | 300 | 42 |
| 16 t | 0 | 16, 16, 16 | 0 | 0 | 0 |

A heavier pack might reduce legal payload; the scenario supplies that change rather than deriving mass from capacity. At 5 m³ per unit, space limits both designs to twelve tonnes, so both need four trips. Two compatible eight-tonne orders can instead share one 16-tonne truck. Check deadlines, temperature and extra collection travel before claiming consolidation savings.

**Chilled receipt.** In a separate four-truck wave, all 48 t travel. Only 12 t meet the six-hour deadline with a complete passing [cold-room trace](cooling.py). Another 12 t arrive 15 minutes late; 12 t experience an excursion and 12 t lack records. Report the latter 24 t as unverified, not automatically spoiled. Require at least one hourly reading per started hour, in order from dispatch. Count missed departures first, then lateness, then missing or failed checks. The fixed traction-plus-auxiliary budget already includes refrigeration; do not add its electricity twice.

**Shared rail.** `rail_slots` allocates named open paths once in request order. An express and a freight train competing for 09:00 cannot both run. A second usable path permits both; a flood closure can block both. A freight terminal is not a train path. Supply staffed passenger operations and freight transfer capability separately. Path IDs represent prevalidated alternatives, not a signalling or timetable simulator. Include road legs and transfer delays in the delivery assessment.

**Berth versus crossing.** Two ferries share 150 kW after unrelated uses. Hotel loads take 30 kW first. Each vessel starts at 50 kWh and needs 100 kWh for the crossing plus 20 kWh reserve. At 90% efficiency it needs 77.78 kWh from a 100 kW charger. One hour leaves 120 kWh for both: one sails and the other retains 88 kWh. At 90 minutes both sail. `turnaround` assumes a compatible bay per ferry and prioritises vessels in input order. Hotel power alone cannot replenish propulsion; a precharged ferry can still leave. Carry residual inventories forward.

**Count actual sailings and flights.** Six departures three days apart need two ships at a six-day round-trip cycle. A nine-day cycle needs three. In a scaled fuel example, reducing fuel per sailing from 100 to 80 units cuts total from 600 to 480 at equal service. Keeping two ships gives 320 but misses two departures. For 180 travellers on two 100-seat flights, 60 verified alternatives leave fuel unchanged if both flights run. Removing one then excludes 20 people. With 80 alternatives, one flight suffices. Fuel per operated flight is held fixed here; no automatic credit for empty seats.

**One qualified batch.** `allocate_fuel` assigns a single stock in demand order only to uses explicitly certified compatible. With 500 energy units available against 480 marine and 200 aviation, the first priority determines who faces the 180-unit gap. If only aviation qualifies, 300 stay unallocated. Residual demand is not automatically met. Do not assume fuels are interchangeable, deduct voyage fuel for hotel electricity, or credit the same upstream hydrogen twice. Link production to I15 later; emissions, non-CO₂ aviation effects, additional ships and crew costs remain separate.

### 4D.6a · Material reuse and steel

[I1–I6](../missing/industrial-materials.md) add 23 relationships and five definitions: `earth.refit-members`, `earth.sort-scrap`, `earth.reduction-plant`, `earth.hydrogen-iron` and `earth.steel-supply`. At 4D.6a the catalogue had 429 definitions, 950 citations and 267 relationships touching 213 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_steel.py -v` for the [acceptance cases](test_steel.py).

**Start with structural service.** [steel_plan](steel.py) screens one order using the [public works assumptions](../missing/industry.md#worked-decision--steel-for-a-public-works-programme). Each input lot has one physical ID, route and qualification for this order. Supply only lots available now. Reuse certified members first, then melt only as much qualified scrap as needed. A rejected grade is not a process residue and may be useful elsewhere. Split remaining primary demand between hydrogen and conventional supply. A 200 t frame cannot also be fed to the furnace. Repair records alone do not provide a workshop; an ore electrolysis trial produces evidence, not commercial iron or a prerequisite for existing routes.

**Compare equal service.** Illustrative factors per accepted tonne are 0.1 / 0.5 / 3.5 / 0.2 MWh and 0.05 / 0.1 / 0.2 / 2 t CO₂e excluding electricity, respectively, in the route order below. Electricity emissions are MWh × kg CO₂e/MWh ÷ 1,000. The hydrogen factor includes electrolysis and electric melting. Do not debit production electricity again.

| Proposed tonnes: reuse / scrap / hydrogen / conventional | MWh | Other t CO₂e | Total t CO₂e at 50 kg/MWh | At 700 kg/MWh |
|---|---:|---:|---:|---:|
| 0 / 0 / 0 / 1,000 | 200 | 2,000 | 2,010 | 2,140 |
| 200 / 450 / 0 / 350 | 315 | 755 | 770.75 | 975.5 |
| 200 / 450 / 350 / 0 | 1,470 | 125 | 198.5 | 1,154 |
| 200 / 180 / 620 / 0 | 2,280 | 152 | 266 | 1,748 |

**Change only the last 350 tonnes.** Comparing rows two and three, the switch to electrolytic hydrogen saves 630 t CO₂e before electricity but needs another 1,155 MWh. It saves 572.25 t on the cleaner grid and adds 178.5 t on the other. The crossover near 545 kg CO₂e/MWh follows from these invented factors, not a general threshold. Comparing only against all-new steel would misattribute the benefits of reuse and sorting.

**Check feasibility.** At 90% yield, 500 t of qualified input gives 450 t of scrap steel and 50 t of residues. If 300 t is unsuitable, 200 t gives 180 t and 20 t of residues. Primary demand rises to 620 t, leaving the fourth proposal 780 MWh short on a 1,500 MWh budget. Scrap and hydrogen steel share one arc furnace rated in accepted tonnes; the third proposal needs 800 t of slots, not two independent allocations. Conventional supply has its own limit. `hydrogen_t` is the primary product supported by remaining hydrogen and plant capacity, **not tonnes of hydrogen**.

In a separate [hydrogen balance](flexibility.py), ammonia takes 75,000 of 525,000 kWh H₂. At an illustrative 1,500 kWh H₂ per tonne this leaves enough for 300 t of hydrogen steel. Another electricity user takes 100 MWh, leaving 1,400 MWh. The 350 t proposal now lacks hydrogen for 50 t and 70 MWh of electricity. Choosing 300 t hydrogen and 50 t conventional instead needs 1,305 MWh and fits. The trial does not automatically substitute, import or postpone production.

**Boundary.** Results are requirements and projected emissions, not delivered product when `feasible` is false. Net capacities are supplied for one programme; no hourly power guarantees, cross-order stock mutations, metallurgical blending, detailed furnace chemistry, investment costs or full lifecycle comparisons. The graph covers repair and demonstration choices beyond the numerical steel fixture.

### 4D.6b · Cement, concrete and nonferrous recovery

[I7–I10](../missing/industrial-materials.md) add 24 relationships and seven definitions: `earth.clay-processing`, `earth.kiln-clinker`, `earth.concrete-service`, `earth.slag-evidence`, `earth.joint-clinker`, `earth.metal-refinery` and `earth.conductor-evidence`. At 4D.6b the catalogue had 436 definitions, 957 citations and 291 relationships touching 227 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_materials.py -v` for the [acceptance cases](test_materials.py). The [materials pilot](materials.py) uses illustrative inputs, not plant forecasts.

**Kiln chemistry.** [Pure carbonate decomposition](../missing/industry.md#a-separate-check--why-a-clean-kiln-still-emits) yields approximately 56 t lime and 44 t CO₂ per 100 t CaCO₃ decomposed. With 40 MWh of heat at 250 kg CO₂e/MWh, `kiln_balance` adds 10 t CO₂e. Zero-emission heat removes those ten, not the 44. No capture or later carbonation is credited. Do not apply the 44% factor to clinker, binder or concrete; actual decomposed carbonate must be supplied separately.

**Compare the same structural service over 60 years.** `concrete_plan` multiplies volume by binder dose, clinker fraction and number of full placements. The initial placement counts; no replacement is ordered exactly at the end of the horizon. An exposure-qualified mix and a concrete design capability are required for a feasible plan. Substitute quantities are qualified supplies over the programme, not a permanent entitlement to by-products or a mandatory local clay plant.

| Case | m³ per placement | Binder kg/m³ | Clinker share | Life | Placements | Total binder t | Total clinker t |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reference | 1,000 | 300 | 80% | 60 y | 1 | 300 | 240 |
| Redesign | 900 | 270 | 60% | 60 y | 1 | 243 | 145.8 |
| Shorter life | 900 | 270 | 60% | 30 y | 2 | 486 | 291.6 |

The redesign reduces clinker by 39.25%, not 10% + 10% + 25%. With one full replacement it needs 21.5% more clinker than the reference. This is a sensitivity test, not a claim that lower-clinker binders have shorter lives. The single redesigned placement needs 97.2 t of non-clinker constituents. Supplying only 60 t leaves a 37.2 t shortfall; do not silently change the approved recipe.

**Joint recovery with steel.** In the [steel order](#4d6a--material-reuse-and-steel), only 450 of 800 electric furnace product tonnes are scrap steel. `joint_clinker` requires a feasible proposal and an explicit quantity of completed compatible scrap heats, not spare furnace capacity. With 60 t clean paste available and an assumed 0.1 t flux allowance per tonne of completed scrap steel, use 45 t and leave 15 t. An illustrative 0.8 slag-to-paste ratio gives 36 t of tracked slag. Allocate 6 t to roads first. Processing the remaining 30 t at 0.1 MWh/t adds 3 MWh, not another steel heat. A 90% passing fraction supplies 27 t of clinker and leaves 3 t off grade. Without qualifying output the same furnace yields no clinker credit.

Using those 27 t once reduces virgin clinker demand from 145.8 to **118.8 t**, within a 120 t limit. The pilot assumes one-for-one accepted replacement and separate approval of the concrete mix. The [demonstration research](https://doi.org/10.1038/s41586-024-07338-8) motivates the coupling, not the fixture ratios. Full slag chemistry, demolition yields, additional flux and upstream emissions are outside the balance.

**Retired packs.** Pass the registry returned by [retire_pack](vehicles.py) into `recover_packs`. Only entries marked `recycling` may enter; carry the new `processed` registry forward. Whole packs compete for refinery capacity measured in tracked metal input, not battery kWh or gross casing mass. A 10 kg copper assay with 90% recovery and 80% of recovered material meeting grade gives 7.2 kg qualified, 1.8 kg off grade and 1 kg loss. A separate 20 kg aluminium stream at 80% recovery and full qualification gives 16 kg. Neither a road pack nor a second-life stationary battery supplies this metal while in service.

**Conductor substitution.** Hold length, current profile and temperature fixed. For a candidate with 1.6 times the resistivity and 0.3 times the density, replacing a 100 kg conductor at the same section takes 30 kg but raises bulk losses from 1,000 to 1,600 kWh. Increasing section to 1.6 times restores the original losses at 48 kg. Joint tests must still pass. This is not cable sizing or approval: thermal ratings, mechanical limits, clearances and actual joint losses remain separate.

### 4D.6c · Industrial heat, hydrogen and synthesis

[I11–I15](../missing/industrial-energy.md) add 28 relationships and eight definitions: `earth.process-exchange`, `earth.process-lift`, `earth.electric-line`, `earth.electrolysis-line`, `earth.treated-water`, `earth.ammonia-plant`, `earth.carbon-plant` and `earth.hydrogen-account`. At 4D.6c the catalogue had 444 definitions, 967 citations and 319 relationships touching 241 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_industry.py -v` for the [acceptance cases](test_industry.py). All quantities below are invented comparisons, not plant specifications.

**One hour, two heat customers.** The [industrial pilot](industry.py) starts with 600 kWh of heat available at 60°C and 1,100 kWh of electricity net of other commitments. A factory needs 300 kWh of heat at 90°C. Homes need 450 kWh at 50°C through [district mains](heating.py) carrying up to 500 kWh with 10% losses. A 1 MW electrolyser takes remaining electricity at 70% efficiency including compression. The buffer starts empty and water is sufficient.

| Factory route | Source heat used | Factory electricity | District heat delivered | Electrolysis electricity | Hydrogen energy |
|---|---:|---:|---:|---:|---:|
| Resistance | 0 | 300 | 450 | 800 | 560 |
| Tested lift, COP 3 | 200 | 100 | 360 | 1,000 | 700 |

All columns are kWh in their respective accounts. The compressor adds 100 kWh to 200 kWh extracted, not 300 kWh withdrawn from the source. Hydrogen gains 140 kWh, but homes now lack 90 kWh of heat. Do not declare a winner without accounting for replacement heat. Pass either the net surplus to `district_hour` or the original source and internal withdrawal, never both deductions. At compatible temperatures `process_hour` uses direct exchange first. Then use eligible precharged storage via `thermal_hour`, then resistance within remaining power. A 450°C store cannot serve an 800°C load. Lift rating and COP are supplied for a tested temperature pair, not extrapolated by the pilot.

**One hydrogen inventory.** `hydrogen_hour` uses [hydrogen_balance](flexibility.py) with a finite buffer, charging before withdrawals. This fixture requires storage, not a universal prerequisite for hydrogen use. Carry `closing_kwh_h2` to the next hour. Prioritise requests in input order; specify only quantities the plants can accept given delivery, nitrogen, feedstock, staffing and other limits. Reconversion output is separate, not recycled into the same electricity offer.

| Order | Iron | Ammonia | Carbon synthesis | Power | Unmet hydrogen |
|---|---:|---:|---:|---:|---:|
| Requested, kWh H₂ | 300 | 240 | 200 | 60 | — |
| Iron first, left to right | 300 | 240 | 160 | 0 | 100 |
| Power first, right to left | 200 | 240 | 200 | 60 | 100 |

The second allocation returns 30 kWh electric at 50% reconversion efficiency. At 0.3 litres of treated water per kWh H₂, halving the allocation from 210 to 105 litres limits output to 350 kWh H₂, leaving 50 for ammonia with iron first. At full output the same 1,000 kWh of electrolysis emits 50 or 700 kg CO₂e on the two illustrative electricity supplies. These are production electricity emissions only. Do not add them to the [steel factors](#4d6a--material-reuse-and-steel) that already include electrolysis.

**Ammonia.** With 6 kWh H₂ per kg ammonia-equivalent, 240 kWh H₂ supplies 40 kg. Add 10 kg imported. Farms request 40 kg and shipping 20 kg; changing priority moves the 10 kg gap between buyers. Imports need no local synthesis. Track seasonal delivery separately from elemental nitrogen, field uptake and nitrous oxide. If shipping receives ammonia, it is no longer farm stock.

**Carbon in fuel.** `synthetic_batch` converts the 160 kWh H₂ allocation at 75% into 120 kWh of product. At 0.25 kg CO₂ input per kWh, 30 of 35 kg CO₂ enter product. [Fuel allocation](freight.py) serves 80 kWh aviation then 40 of 60 kWh marine demand if both uses qualify. Burning both releases 30 kg CO₂. If only aviation qualifies, 20 kg are released and 10 kg remain temporarily in 40 kWh of product. The unused 5 kg feed stays outside the product. Keep origins separate: fossil, recycled, biogenic or atmospheric. No durable removal is awarded. The fixture assumes full carbon incorporation and combustion of allocated fuel; it excludes upstream capture, auxiliary synthesis loads, other emissions and eventual disposal. Product functions settle each batch once, not repeated claims on the same withdrawal.

### 4D.6d · Industrial capture, shared infrastructure and conversion

[I16–I18](../missing/industrial-energy.md) close the industrial branch with 23 relationships, five capabilities (`separator`, `carbon-link`, `injection-site`, `exchange-link`, `replacement-line`) and one operation (`replacement-output`), all under `earth.`. At 4D.6d the catalogue had 450 definitions, 973 citations and 342 relationships touching 261 definitions. [Transition scenarios](transition.py) and [tests](test_transition.py) use invented quantities, not forecasts. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_transition.py -v`.

**Where did the carbon go?** Start with the [same kiln](materials.py) after choosing material demand and substitution. Decomposing 100 t of pure calcium carbonate produces 56 t lime and 44 t CO₂. Heat adds 10 t CO₂e outside the separator. At unchanged output:

| Stage | t CO₂ | Difference from previous stage |
|---|---:|---|
| Generated | 44 | Process stream only |
| Separated | 39.6 | 4.4 bypasses capture |
| Shipped | 30 | 9.6 vented at source |
| Received | 29.4 | 0.6 lost en route |
| Injected | 25 | 4.4 vented at destination |
| Retained | 24 | 1 subsequently released |
| Independently verified | 20 | 4 still retained but not substantiated for a claim |

This stress test keeps capture running through downstream disruptions, with no buffer or fuel diversion. At 0.5 MWh and 2 m³ per tonne separated, it uses 19.8 MWh and 79.2 m³. Power at 500 kg CO₂e/MWh adds 9.9 t. Physical emissions fall from 54 to **39.9 t CO₂e**; avoided emissions are 14.1 t, or 10.1 t counting only verified retention against the same penalty. Neither is atmospheric removal. No verification means no storage claim, not a physical release. An unconstrained lossless route at the same separation rate gives 24.3 t CO₂e; zero injection with separation still running gives 63.9 t. Bypassing the separator would be better during that outage.

The fixture checks installed assets for positive flows on one dedicated route. Transport allowance, period injection limit and remaining geological capacity bind independently; injection uses up capacity even if some carbon later escapes. Verification is supplied evidence. No shared dispatch, other lifecycle penalties, multi-period reversal ledger or automatic liability settlement yet. Keep [C16–C17](../missing/carbon-removal.md) for 4D.8.

**What survives a mill closure?** The integration test keeps connections and permissions unchanged. Without completed steel heats, recovered clinker falls from 27 t to zero, leaving 145.8 t required against 120 t virgin capacity. In the representative district hour, losing 600 kWh of heat (100 previously reused internally) costs customers 450 kWh after network losses. A passenger train gets the noon path only because the mill cancels its freight request. These are separate service windows, not a conversion factor between steel and heat. Exchange terms describe access and fallback obligations; they do not dispatch backup supply.

**What bridges a delayed grid connection?** Six annual orders of 1,000 t, old line through year 2, qualified replacement from year 3. The new line needs both qualification and a live connection. Delivered intensities are 2, 0.4 and 1.4 t CO₂e/t for old, new and imported product respectively, including assumed upstream burdens. No backlog or separate construction emissions.

| Plan | Local t | Imported t | Missed t | Cumulative t CO₂e |
|---|---:|---:|---:|---:|
| Connected year 3 | 6,000 | 0 | 0 | 5,600 |
| Connected year 5, extend old line | 6,000 | 0 | 0 | 8,800 |
| Year 5, import bridge | 4,000 | 2,000 | 0 | 7,600 |
| Year 5, half bridge | 4,000 | 1,000 | 1,000 | 6,200 |
| Year 5, no bridge | 4,000 | 0 | 2,000 | 4,800 |

Compare emissions **at equal service**. The last row misses a third of orders. Imports restore deliveries but not two workforce-years of local work. At 100 wage units and 10 municipal units per local tonne, the full import bridge yields 400,000 in wages and 40,000 in receipts instead of 600,000 and 60,000. Public income support of 150,000 replaces 75% of lost wages, not production. During overlap, the new line serves orders first and the old line fills only the balance. Equal labour intensity is illustrative. Procurement, worker agreements and project commissioning are distinct; the graph does not automatically retire the old line.

### 4D.7a · Farming and soil systems

[F1–F5](../missing/farming.md) add 25 relationships and seven definitions under `earth.`: `seed-network`, `crop-planting`, `tree-belts`, `recovery-line`, `nutrient-line`, `nutrient-approval` and `nutrient-application`. At 4D.7a the catalogue had 457 definitions, 980 provenance citations and 367 relationships touching 280 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_farming.py -v` for the [seasonal cases](test_farming.py). [Farming](farming.py) uses invented comparisons, not yield predictions or agronomic advice.

**A trial result is not a seed delivery.** Local evidence informs choice without being a universal gate on planting. The seed network supplements saved seed. In one 100 ha window, assume A yields 6 edible t/ha in a favourable year and 1 in drought; B yields 4 and 3 respectively. The stress here occurs after planting. Neither variety dominates in both seasons.

| Plan | Favourable harvest | Drought harvest |
|---|---:|---:|
| 100 ha A | 600 t | 100 t |
| 50 ha A, 50 ha B | 500 t | 200 t |
| Same mixed plan, only 10 ha of B seed on time | — | 80 t |

At 100 kg seed/ha, 1,000 kg of B covers just 10 ha. With no substitute before the deadline, 40 ha go unsown. Planting uses accessible, timely stocks, not samples. Rights, prices, multiplication delays and regional trial design remain descriptive. Compare the [field programme evidence](../missing/food-water.md) rather than assuming a universal yield response to management.

**Competing uses of one field.** Reserve 10 ha for belts, leaving 90 ha of A. Starting with 80 mm of planting moisture, 20 mm of prior cover use leaves exactly the illustrative 60 mm sowing threshold (540 t at 6 t/ha); 25 mm leaves 55 mm, missing this window entirely. This is a deadline test, not a continuous crop-water response. No automatic erosion, carbon, pollination or pest benefit. Scouting can start without trees. Reuse this land boundary for F8 and count surviving trees separately from planted area.

**Nitrogen and phosphorus are different accounts.** Masses below are kg of element except where marked NH₃. From [industrial supply](industry.py), 40 kg domestic NH₃ plus 10 imported cover competing requests of 40 for farms and 20 for ships. Farm priority permits applying 34 kg NH₃ (28 kg N using 14/17), leaving 6 kg NH₃ unused. Shipping priority leaves farms 30 kg NH₃: the same application fails. Delivery, application and harvest removal are separate.

For each element, closing stock = opening + inputs − harvest exports − losses. The field surplus excludes losses; it is not the change in stock. In the one-hectare grain example, starting at 20 N, adding 28 and harvesting 36 gives a surplus of −8. Losses of 2 nitrate-N, 1.5 ammonia-N and 0.5 nitrous-oxide-N leave **8 N**. These are elemental masses, not gas masses or CO₂ equivalents. Factory emissions stay upstream.

| Rotation on the same hectare | Opening N / P | Inputs N / P | Harvest N / P | Losses N / P | Closing N / P |
|---|---:|---:|---:|---:|---:|
| Pulse | 20 / 5 | 50 / 0 | 38 / 3 | 4 / 1 | 28 / 1 |
| Grain | 28 / 1 | 28 / 8 | 36 / 8 | 4 / 1 | 16 / 0 |

The pulse occupies a season and fixes 50 N, but leaves only **8 additional N**. Failed planting adds none. Grain then needs 8 P from recovery to balance the stated exports and losses. A separate 12 P source leaves 3 in residuals and loses 1, so 8 can be released. A delivery limit of 6 holds 2 at origin and makes this second season infeasible; failed approval holds all 8. Fixation cannot resolve a phosphorus deficit.

These functions check supplied seasonal observations and proposed balances. They do not predict available soil fractions, fixation rates, harvest composition, future yields or changes in soil carbon. The caller carries closing stocks forward and allocates each delivery once; a shared multi-farm inventory and wastewater discharge ledger remain future work.

### 4D.7b · Livestock, farm machinery and agrivoltaics

[F6–F8](../missing/farming.md) add 28 relationships and five definitions under `earth.`: `feed-account`, `farm-drive`, `farm-service`, `parcel-review` and `array-clearance`. At 4D.7b the catalogue had 462 definitions, 985 citations and 395 relationships touching 296 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_farm_systems.py -v` for the [tests](test_farm_systems.py). The [three comparisons](farm_systems.py) use independent, invented scenarios, not universal livestock, machinery or crop performance factors.

**Residues and drought reserves.** Allocate 100 t of usable dry residues once: 50 retained on soil, 30 fed and 20 sent for fuel. Of 90 t forage, protect 20 for drought. The remaining 70 plus 30 fed support 100 animals at 1 t each over the period. Increasing fuel to 30 while preserving cover needs 10 t of replacement feed at unchanged stocking. Separately, reducing forage to 70 t leaves feed for 80 animals unless 20 t are imported. Fuel allocation is not delivered energy; no harvest grain is implicitly included. Feed equivalence is stipulated, not a diet model.

| Herd | Enteric kg CH₄/head | Enteric kg CH₄ | Storage kg CH₄ | Combined kg CH₄ |
|---|---:|---:|---:|---:|
| 100 animals | 20 | 2,000 | 100 | 2,100 |
| 120 animals, 20 t imports | 18 | 2,160 | 120 | 2,280 |

The larger herd has lower per-animal enteric emissions but higher absolute methane. These are supplied measurements for two sources only; no credit for recovered energy or assumed efficacy of a feed intervention. Zero collection gives no treatment input, not zero enteric emissions.

**Manure to field.** Of 40 kg excreted P, 20 remain uncollected, 2 are lost during storage and 18 reach treatment. [Recovery](farming.py) leaves 4 in residuals, loses 2, holds 4 and delivers 8. Only that last quantity enters the field: opening 1 + delivery 8 − harvest 8 − runoff 1 = 0 kg P. Uncollected material is outside this transfer, not destroyed. Do not credit all excreted P to the receiving field. Feed composition, pasture deposition and whole-farm N cycling are not inferred.

**Work before rain.** A 20 kW import connection serves a 10 kW pump and one 20 kW charger. The [pack](vehicles.py) holds 40 kWh, starts at its 4 kWh reserve and charges at 90% efficiency. The machine departs after two hours; each complete pass uses 18 battery kWh and covers 3 ha in one hour. Rain closes the field after hour four.

| Pump hours | Pump kWh | Charger input kWh | Total grid kWh | Completed ha |
|---|---:|---:|---:|---:|
| 1–2 | 20 | 20 | 40 | 3 |
| 3–4 | 20 | 40 | 60 | 6 |

[Rescheduling](flexibility.py) preserves pump energy and requires consent for a change. Shifting is impossible if pumping must finish before departure. Extra electricity completes real work; this is not an energy saving. A smaller pack, slower charger or earlier rain can still prevent the second pass. `missed_ha` counts unused passes within the actual dry window. This connected electrical duty assumes compatible implements and charger, not a road licence or a water entitlement. Pumping volume, drawdown and return flows belong to 4D.7d.

**One parcel, one meter.** Compare the same 100 ha with a seasonal harvest and a separate representative online hour. Crop responses are scenario inputs, not extrapolations from the [dryland study](https://doi.org/10.1038/s41893-019-0364-5). Assume sufficient seed and planting moisture. Dedicated PV supplies 100 available kW/ha; raised PV supplies 50. The [solar dispatch](pilot.py) serves 1,000 kW locally first.

| Layout | Edible t | Available kWh | Delivered kWh with ample export | Delivered kWh with 2,500 kW export cap |
|---|---:|---:|---:|---:|
| 60 ha crop at 5 t/ha; 40 ha PV | 300 | 4,000 | 4,000 | 3,500 |
| 100 ha shared at 4 t/ha | 400 | 5,000 | 5,000 | 3,500 |

A shade-sensitive crop yielding 2 t/ha on the shared parcel produces only 200 t. After the export cap, the extra available power is curtailed rather than credited. Belts and dedicated PV exclude cropping; the shared footprint needs machinery clearance. The two crop lots must have distinct seed allocations. Commissioning uses G1 procurement routes and a regional crew; lease terms govern construction. Water depletion, habitat, lease distribution, hourly weather and whole-year economics are not calculated here.

### 4D.7c · Food security, preservation and affordable diets

[F9–F12](../missing/food-security.md) add 28 relationships and six definitions under `earth.`: `store-capacity`, `food-preservation`, `surplus-inspection`, `protein-processing`, `reserve-authority` and `food-purchase`. At 4D.7c the catalogue had 468 definitions, 991 citations and 423 relationships touching 312 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_food.py -v` for the [acceptance cases](test_food.py). The [food model](food.py) uses invented examples, not food safety standards, dietary advice or predictions of hunger.

**Where does a larger harvest help?** The [Stage 3E comparison](../missing/food-water.md) now runs in kg. With no other withdrawals, 1,000 t × 80% storage survival × 90% distribution survival delivers 720 t. Raise storage survival to 90% and delivery reaches 810 t, matching 1,125 t through the old chain. Distribution losses rise from 80 to 90 t because more food gets that far. A storage project provides space, not stock. Dry storage does not require refrigeration.

**Protect the next planting.** In a separate 150 kg case, set aside 20 seed, 15 feed, 5 fuel and 10 exports. Of 100 kg entering storage, 20 spoil and 20 go to reserve. The remaining 60 lose 6 in distribution, leaving 54 delivered. Only the reserve deposit enters `rotate`, never the seed. Each call handles one commodity at one location, sorted by earliest expiry. Stock expiring today is excluded; replenishment follows release. Carry the returned expiry map forward. Of 80 kg with 10 expired, a 60 kg request over a 45 kg route releases 45 and leaves 25. Without authorisation or a route the usable 70 stay in store. Route capacity here means confirmed delivery capacity, not contracted imports.

**What can be donated?** An inspected 50 kg lot has 5 kg rejected before dispatch. Four 10 kg runs use the [depot](vehicles.py), [temperature log](cooling.py) and [freight checks](freight.py). One arrives verified and on time, one loses cooling, one arrives late and one cannot depart. Only 10 kg reach the recipient. Hold 20 pending review; 15 remain unassigned including the missed run. Neither rejected nor unverified food becomes automatic compost, feed or meals. The accepted 10 kg alone supply ten free household portions of greens in a separate menu test. This does not imply that future planting falls.

**Enough food, unequal access.** Two households each request ten daily baskets of staple, pulses and greens. Stock covers twenty baskets. Food costs 5 units per day and preparation costs 1. The first household has 60 cash, the second 30. The first purchases ten days in every case below. The second household's results are:

| Change from baseline | Adequate days out of 10 | Food support spent |
|---|---:|---:|
| No assistance | 5 | 0 |
| 30 food support | 10 | 30 |
| Same support, no return seat | 0 | 0 |
| Same support, only 12 pulse portions across households | 2 | 10 |
| Only 3 cash, 100 food support | 3 | 15 |

Five complete baskets remain unsold at baseline. The [journey audit](access.py) tests a single shopping visit with a return trip. Food-only support cannot pay preparation costs or create a missing ingredient. Stock is shared in request order, not optimised or rationed for fairness. Inputs are preallocated household budgets, not a public funding model.

**Adequacy after kitchen waste.** Compare prepared portions against three illustrative daily targets of 100 points each. A staple alone scores 100 energy, 40 protein and 20 on one micronutrient proxy. It can supply energy for ten days without meeting the full test on any day. The original basket scores 125/105/100. A substitute matching the pulse's protein gives 125/105/80; a second greens portion restores adequacy only if eaten. Discarded portions leave stock and remain waste, not another purchase opportunity. Zero adequate days does not mean zero consumption. The fixture scores proposed menus, not individual physiology, consumer choice, long-run feed displacement or automatic habitat restoration. No novel ingredient is required.

### 4D.7d · Freshwater accounting, irrigation and groundwater

[W1–W3](../missing/freshwater.md) add 27 relationships and six definitions under `earth.`: `gauge-network`, `water-observation`, `irrigation-system`, `well-access`, `aquifer-assessment` and `recharge-site`. At 4D.7d the catalogue had 474 definitions, 997 citations and 450 relationships touching 325 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_water.py -v` for the [tests](test_water.py). The [seasonal reach](water.py) uses m³. Comparisons are invented, not basin forecasts or recommended flow thresholds.

**Whose water was saved?** The [Stage 3E basin](../missing/food-water.md) receives 150 million m³, with a diversion permit of 100 and a combined downstream service and environmental requirement of 80. All table entries are million m³. Return water reaches the gauge below the diversion. Only crop use and other evaporation count as depletion in this example.

| Case | Diverted | Crop use | Other evaporation | Immediate usable return | Depletion | Usable at gauge | Shortfall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Existing | 100 | 60 | 10 | 30 | 70 | 80 | 0 |
| Drip, unchanged area | 80 | 60 | 5 | 15 | 65 | 85 | 0 |
| Drip, 20% more area | 96 | 72 | 6 | 18 | 78 | 72 | 8 |
| Drip, half the return delayed | 80 | 60 | 5 | 7.5 | 65 | 77.5 | 2.5 |
| Drip, 10 returned but unusable | 80 | 60 | 5 | 5 | 65 | 75 | 5 |

The fixed-area retrofit diverts 20 less but returns 15 less: only 5 more is available downstream. Expansion passes the diversion cap while missing the flow target. This conditional mechanism is illustrated by [Upper Rio Grande modelling](https://doi.org/10.1073/pnas.0805554105), not a universal effect of drip irrigation. The physical balance audits actual diversions even when policy is breached; it reports permit excess separately from the service gap. Improving irrigation equipment is optional for scheduling.

**Timing, quality and evidence.** Carry `closing` into the next season. Delayed returns arrive once below the intake; seepage instead enters pending subsurface storage. Degraded returns count in physical outflow, not in usable supply. In the last row the gauge still sees 85. Against that estimate, a reading of 84 with tolerance 1 is consistent, 87 is disputed, and a missing observation is distinct from a measured zero. None changes the physical flow. The gauge comparison does not resolve which estimate is correct.

**Recharge is a transfer.** A request for 20 at a site capable of 10 receives only 5 in the fixed-area case, leaving 80 downstream. A failed source check or lack of surplus stops the diversion. Gross recharge cannot support pumping in the same season. If 3 subsequently reach recoverable storage and 1 leaves the recoverable system, 1 remains pending until resolved. Do not enter managed transfers again as natural recharge. The tests balance opening stores + upstream inflow + external natural recharge against closing stores + physical gauge outflow + depletion + nonrecoverable transfers. Groundwater baseflow enters the river upstream and leaves the aquifer once. For a [hydropower](generation.py) boundary, use actual downstream release including bypass and spill, not turbine volume plus that release.

**Pumps and wells.** The [farm schedule](farm_systems.py) allocates 20 of 60 kWh to pumping. At 75% efficiency, lifting water through 30 m total head costs 0.109 kWh/m³, allowing about 183.5 m³. At 60 m, the same energy lifts about 91.7 m³. These are m³, not millions. Actual withdrawal is capped by the request, permit, active stock above the protected floor and pump energy. A binding cap can leave allocated energy unused; `pump_used_kwh` is not a second electrical load. Fixed crop demand must still fit actual supply. The well is an access capability, not a water source.

For an idealised uniform unconfined aquifer, level change = active storage change / (area × specific yield). Losing 100,000 m³ over 1 km² at yield 0.10 implies a 1 m decline; at 0.20 it implies 0.5 m. [Well observations](https://doi.org/10.1038/s41586-023-06879-8) alone do not give a regional volume. Baseflow, aquifer properties, lift, return quality, travel times and verified arrivals are scenario inputs. No automatic stream capture, salinity transport, subsidence, crop response or multi-user allocation optimiser is implied.

### 4D.7e · Safe supply, reuse and drought resilience

[W4–W8](../missing/freshwater.md) complete Stage 4D.7. The 34 relationships and seven definitions (`distribution-mains`, `gravity-head`, `reuse-link`, `desalination-plant`, `rain-store`, `rain-harvest` and `supply-evidence`, all under `earth.`) bring the catalogue to 481 definitions, 1,004 citations and 484 relationships touching 341 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_water_services.py -v` for the [tests](test_water_services.py). The [service fixtures](water_services.py) use independent invented examples in m³, not engineering specifications or health standards.

**What reaches households?** A connected district requests 90. Supply is 120 but treatment is limited to 100. At 20% leakage, 80 arrive. With 10 unbilled, the utility records 70 billed, not 30 physically lost. Correcting billing leaves a service gap of 10; reducing leakage to 10% closes it. Failed quality or pressure verification leaves physical delivery in the balance but credits no verified service for that interval. An outage can reduce treatment capacity to zero. Gravity supply and backup can help but do not certify quality. Track leak destinations separately before claiming basin savings. Affordability and individual household coverage are not inferred from district totals.

**Whose supply was reused?** A city outside the [modelled reach](water.py) supplies 50 collected, of which 10 remain in residuals. The compliant discharge enters above the farm intake. The river brings another 100 and the downstream minimum is 80. Assume full consumption at both end uses, no second return.

| Case | Reused | Returned to river | Fresh withdrawal | Downstream | Shortfall |
|---|---:|---:|---:|---:|---:|
| Treat and discharge | 0 | 40 | 60 | 80 | 0 |
| Replace existing withdrawal | 30 | 10 | 30 | 80 | 0 |
| Serve additional demand | 30 | 10 | 60 | 50 | 30 |

The first reuse plan cuts fresh withdrawals but frees no extra downstream water. The second reduces downstream flow. Never add the city's full discharge to a gauge already containing the return. Reuse and discharge approvals are independent. Noncompliant remaining water stays held, not automatically discharged. Nutrient recovery needs a separate elemental balance under F5.

**Store water, not electricity.** After [prior electric loads](storage.py), allocate 80, 80, 0 and 0 kWh over four hours. Demand is 10 m³ each hour. The plant can supply 20 m³/h at 4 kWh/m³, subject to 50 m³/h intake, 40% recovery and 30 m³/h concentrate disposal. It throttles when demand and free storage are both exhausted. Count actual use against the otherwise curtailed electricity once.

| Initially empty product tank | Electricity used | Product supplied | Unmet demand |
|---|---:|---:|---:|
| 0 | 80 kWh | 20 | 20 |
| 10 | 120 kWh | 30 | 10 |
| 20 | 160 kWh | 40 | 0 |

With 20 capacity the closing stocks are 10, 20, 10 and 0. Intake totals 100, yielding 40 product and 60 concentrate. Moving both powered hours to the end misses the first 20 of demand and leaves 20 stored. Starting with 20 instead serves all four hours and restores the opening stock. Product is not tap delivery: 10 entering a network with 20% leakage delivers 8. The model assumes flexible operation and a fixed energy intensity; conveyance, brine chemistry, ecological impacts and tariffs require local assessment. See the [desalination review](https://doi.org/10.1126/science.1200488) and [brine assessment](https://doi.org/10.1016/j.scitotenv.2018.12.076).

**Drought reserve or flood space?** Compare two alternative weather sequences from each opening stock in a 100 m³ catchment tank. A storm brings 40 before any release. The separate drought has two rainless periods, each losing 5 to evaporation before a 40 essential claim.

| Opening stock | Storm spill | First dry period closing | Second dry period shortfall |
|---|---:|---:|---:|
| 100 | 40 | 55 | 0 |
| 60 | 0 | 15 | 30 |

The 40 difference in starting stock is not free water. Track prior releases if comparing actual operating policies. Spill is runoff, not a flood damage estimate. Bypass and spill both reach the same-period environmental gauge before additional releases: 15 bypass + 15 spill require only 5 more to meet a target of 35. Neither can also be withdrawn from the tank.

**Who bears scarcity?** With 60 stored and no inflow, environmental, essential and farm claims of 30, 40 and 20 exceed supply by 30. Serving them in that order gives gaps of 0, 10 and 20. Serving essential and farm claims first leaves the full 30 environmental gap. The caller specifies priority; these comparisons do not recommend a policy. Essential releases are source allocations, not verified potable deliveries. Pass actual flow records to ecosystem assessments; the fixture does not infer habitat condition, compensation or wider economic effects.

### 4D.8a · Climate observations, carbon balance and regional decisions

[C1–C4](../missing/climate-evidence.md) add 29 relationships and six definitions under `earth.`: `station-coverage`, `flux-observations`, `scenario-runs`, `model-evidence`, `event-attribution` and `regional-outlook`. At 4D.8a the catalogue had 487 definitions, 1,010 provenance citations and 513 relationships touching 365 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_climate.py -v` for the [tests](test_climate.py). The [evidence fixtures](climate.py) evaluate supplied data, not a coupled climate simulation. Except for the published carbon balance, the numerical experiments below are invented.

**Continuity and coverage.** Commissioning a station extends coverage, not its history. `anomalies` compares four equally weighted, already calibrated seasonal means per year. Two reference years averaging 10 and 12 °C give an 11 °C baseline. The next years average 12 and 14 °C: annual anomalies +1 and +3 °C, period anomaly +2 °C. Using just the warmer reference year changes the period anomaly to +1 °C without changing any observations. Record the reference period with comparisons. A missing season suppresses that year's anomaly and the requested period mean; a gap in the reference suppresses all dependent anomalies. This conservative rule avoids silent changes of sample. It is not spatial infilling, instrument homogenisation or a threshold for climate policy. See [annual versus sustained warming](../missing/climate.md).

**An annual balance is not a remaining allowance.** The [Global Carbon Budget 2024](https://doi.org/10.5194/essd-17-965-2025) example for 2023 uses rounded GtC/year, not GtCO₂ or CO₂-equivalent. Inputs are 10.1 ± 0.5 fossil and industrial (including cement carbonation) plus 1.0 ± 0.7 net land use. Atmospheric growth is 5.9 ± 0.2, ocean uptake 2.9 ± 0.4 and land uptake 2.3 ± 1.0. The displayed residual is zero at this precision and 5.9 / 11.1 ≈ 53.2% remained airborne. Retain reported one-sigma uncertainties individually; the fixture assumes no error covariance model. This fraction is not fixed for future years.

Revising only land uptake to 1.3 leaves a +1.0 GtC/year unexplained residual. Never change measured atmospheric growth to close the balance. In a different stress case, land becomes a net source (uptake −0.2) and atmospheric growth reaches 8.4, closing the balance again. Neither natural uptake nor a residual is a project removal. Do not debit natural sinks a second time in C6.

**Check the assumptions as well as the fit.** `evaluate_runs` compares archived anomalies in the same units and reference frame. Keep the model version and forcing label together. Every run must cover all observed evaluation years. With observations +1, missing, +2 °C and the higher pathway realised:

| Version and forcing | Predictions on observed years | Mean bias | Mean absolute error |
|---|---|---:|---:|
| A, lower | 1, 2 | 0 | 0 |
| A, higher | 2, 3 | +1 | 1 |
| B, higher | 0.75, 2.25 | 0 | 0.25 |

A's perfect match uses the wrong forcing. B's zero bias hides offsetting errors. Forcing labels are supplied, not inferred from which run scored best. This small diagnostic is motivated by [historical projection evaluation](https://doi.org/10.1029/2019GL085378); it does not estimate model independence, uncertainty intervals or transferable regional skill.

**Attribution is not an alert.** For the same regional temperature metric, window and ≥38 °C threshold, 20/100 factual members versus 10/200 counterfactual members imply sample frequencies of 20% and 5%, a difference of 15 percentage points and a ratio of 4. A zero counterfactual count leaves the ratio unestimated, not proof of impossibility. This descriptive comparison presumes defensible counterpart ensembles. It neither predicts the date of a heatwave nor sets the probability of a water scenario. Attribution produces evidence; a warning service needs separate operational skill and response authority.

**Replay a regional decision.** Start every plan with the same full 100 m³ [catchment tank](water_services.py). Account for a deliberate pre-release separately from uncontrolled spill. Each period then receives runoff, loses up to 5 m³ to evaporation and faces 40 m³ of essential demand. Compare identical plans on identical two-period sequences, without assigning scenario weights.

| Pre-release m³ | Early storm (40, 0): spill | Dry (0, 0): unmet | Late storm (0, 40): closing stock |
|---:|---:|---:|---:|
| 0 | 40 | 0 | 50 |
| 10 | 30 | 0 | 40 |
| 40 | 0 | 30 | 10 |

A 10 m³ release exhausts the dry-case margin. The two storm sequences have identical total runoff but different timing. Five hours of warning for a six-hour action, or no authorisation, leaves the hold policy unchanged. Report bypass separately for runoff beyond capture capacity. Pre-release itself goes downstream: reducing spill is not proof of avoided flood damage. Forecast generation, release safety, costs, affected populations and emergency response remain outside this comparison.

### 4D.8b · Emissions inventories and cumulative carbon budgets

[C5–C6](../missing/climate-evidence.md) add 26 relationships and six definitions under `earth.`: `source-register`, `footprint-allocation`, `inventory-evidence`, `budget-estimate`, `budget-allocation` and `budget-ledger`. At 4D.8b the catalogue had 493 definitions, 1,016 provenance citations and 539 relationships touching 379 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_emissions.py -v` for the [tests](test_emissions.py). The [accounting fixtures](emissions.py) use invented tonnes, not estimates of Earth's remaining budget. See the [Stage 3F distinctions](../missing/climate.md) and [ETS reading guide](../missing/ets-climate.md).

**One physical source, two views.** Port generates electricity emitting 20 t CO₂. Half serves Port demand and half is embodied in Town's final purchases. Town buys all output of a mill emitting 30 and a kiln releasing [44 from carbonate](materials.py), plus local assembly emitting 6. Hold quantities fixed; the toy boundary excludes additional transport. Each source and gas occurs once per reporting year. The caller supplies final-demand shares after tracing intermediates; a buyer must not post the generator's emissions again.

| Supply of Town's goods | Town territorial | Port territorial | Town consumption | Port consumption | World t CO₂ |
|---|---:|---:|---:|---:|---:|
| Mill and kiln in Town | 80 | 20 | 90 | 10 | 100 |
| Both moved to Port | 6 | 94 | 90 | 10 | 100 |
| Port mill emits 10 instead | 6 | 74 | 70 | 10 | 80 |
| Port mill emits 50 instead | 6 | 114 | 110 | 10 | 120 |

Town's territorial reduction alone cannot distinguish cleaner production from leakage. Each pair of regional accounts reconciles to the world total; never sum across views. An unknown registered source is flagged, not assumed zero. Coverage still depends on the source register. Direct tonnes of CO₂, CH₄ and N₂O remain separate. This fixture rejects CO₂-equivalent inputs and does not infer trade shares, estimate uncertainty or verify removals itself.

**Two clocks.** Inventory year identifies when emissions happened; vintage identifies the report used. Start 2030 with a conditional estimate of 125 t CO₂. Annual inventories of 10 and 8 leave 107 at the start of 2032. A revised estimate of 100 for that date means **18 spent and −7 revision**, not 25 emitted. The extra 3 t CH₄ each year are not CO₂ debits. Restating the first year as 11 replaces the prior report rather than adding it. Changing the warming limit, likelihood or non-CO₂ pathway is a different comparison, not a like-for-like revision. Regional shares are negotiated, not inferred from the scientific estimate.

Use one complete CO₂ report per elapsed year. Gross emissions and externally verified atmospheric removals remain visible. Book subsequent releases in the year they occur. Never add avoided emissions as negative flows, subtract autonomous land or ocean uptake again, or post a projected removal to the historical ledger. See 4D.8d–e for removal qualification and liabilities.

**Same target, different cumulative emissions.** Integrate net rates linearly between milestones, not as inclusive calendar-year totals. From the same 125 t starting balance:

| Path | 2030 t/yr | 2040 t/yr | 2050 t/yr | Cumulative t | Remaining t | Years above budget through 2050 |
|---|---:|---:|---:|---:|---:|---:|
| Early cuts | 10 | 5 | 0 | 100 | 25 | 0 |
| Delayed cuts | 10 | 10 | 0 | 150 | −25 | 7.07 |

A separate stress case changes net emissions from +10 to −10 t/yr over 2030–2040 against 16 t remaining. The decade nets to zero, but cumulative emissions peak at 25 in 2035. The path exceeds the allowance by up to 9 t and stays above it for six years, between 2032 and 2038. Check turning points between milestones. These are conditional **budget** exceedances, not predictions of temperature overshoot, reversibility or removal feasibility.

### 4D.8c · Methane, nitrous oxide and refrigerants

[C7–C9](../missing/climate-evidence.md) add 25 relationships and six definitions under `earth.`: `methane-crew`, `methane-followup`, `nitrous-equipment`, `nitrous-treatment`, `refrigerant-recovery` and `refrigerant-disposal`. At 4D.8c the catalogue had 499 definitions, 1,022 provenance citations and 564 relationships touching 388 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_gases.py -v` for the [acceptance cases](test_gases.py). [Gas comparisons](gases.py) use invented scenarios, not measured facility performance or recommended intervention thresholds.

**Detection is not repair.** A single source emits 100 kg CH₄/day for five days unless repaired. Coverage every day and coverage only on day three both give 500 kg without intervention. Local confirmation on day three and completion at the end of day four give 400 kg, with follow-up pending. Local inspection and repair on day one give 100 kg even without a satellite pass. A qualified crew is required for repairs. Timing is supplied, not optimised.

In another case a 50 kg/day release is repaired on day one. A 20 kg/day recurrence on day three falls below the illustrative 50 kg/day survey threshold. A day-four inspection finds it and a second repair closes it; day five checks clear. Total: 50 + 20 + 20 = 90 kg. No coverage (`None`), covered but not detected (`False`) and a local zero are different observations. The fixture knows actual releases; an incomplete survey alone cannot establish that mass. See the [satellite assessment](https://doi.org/10.1126/science.abj4351). In C5, add the [herd](farm_systems.py) enteric and storage sources separately, never their combined total as well.

**What happened to the nitrogen?** The [field balance](farming.py) reports distinct losses in kg of N. Multiply only N₂O-N by 44/28 to obtain gas mass. This is a reporting conversion, not a second withdrawal from soil. All three examples stipulate the same 2 t grain harvest, 36 kg N exported, 28 kg fertiliser N, 20 kg opening N and 1.5 kg ammonia-N loss.

| Case | N₂O-N kg | N₂O kg | Nitrate-N kg | Closing N kg |
|---|---:|---:|---:|---:|
| Baseline | 0.50 | 0.786 | 2 | 8 |
| Both losses reduced | 0.25 | 0.393 | 1 | 9.25 |
| More leaching | 0.25 | 0.393 | 3 | 7.25 |

Halving N₂O does not guarantee lower total N losses. Separately, a factory generates 10 kg N₂O; 8 pass through controls and 1 of those remains. Add the 2 bypassed to get 3 emitted and 7 abated. No field benefit follows from installing industrial controls or changing upstream hydrogen. The [global N₂O assessment](https://doi.org/10.1038/s41586-020-2780-0) provides source context; this fixture does not predict yields or soil chemistry.

**Recovery is a change in custody.** Follow one [B15](../missing/heating-cooling.md) fleet with 100 kg HFC-134a in Port. It leaks 5, retires equipment containing 60 and recovers 54. Port emits 11, not 65. Town inherits 35 installed and 54 held, with no destruction credit. In Town, 2 leak, 10 are reused from held stock, 5 imported and installed, and 30 verified destroyed. Closing stocks: 48 installed and 14 held. The two-period check is 100 + 5 = 48 + 14 + 11 + 2 + 30. Each transfer moves the entire closing bank; carry it forward once, without also keeping it in the exporting region. The caller supplies verified destruction and tracks the matching origin of imports. Recovery and reuse require service capability; custody rules and verification institutions remain descriptive. No assumption about maintained cooling service or electricity savings follows from gas recovery.

**Separate gas ledgers.** Convert kg to tonnes once at the [inventory](emissions.py) boundary. The combined test reports 10 t CO₂, 2.2 t CH₄, about 0.003786 t N₂O, 0.002 t HFC-32 and 0.005 t HFC-134a. Only the 10 t CO₂ debit the 125 t CO₂ allowance. Other gases still affect climate and the assumptions behind that allowance. A separate `pulse_remaining` experiment uses `mass × exp(−years / lifetime)` for an isolated excess pulse. Illustrative 10- and 100-year e-folding times leave 36.8 and 90.5 kg of 100 after ten years. These are supplied sensitivity parameters, not calibrated lifetimes, relative warming effects, CO₂-equivalent factors or a CO₂ decay law.

### 4D.8d · Ecosystem carbon, soils and biomass

[C10–C13](../missing/carbon-removal.md) add 31 relationships and six definitions under `earth.`: `land-baseline`, `peat-control`, `char-works`, `char-line`, `char-evidence` and `biomass-origin`. At this checkpoint the catalogue had 505 definitions, 1,028 provenance citations and 595 relationships touching 403 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_land.py -v` for the [tests](test_land.py). The [land fixtures](land.py) use invented carbon flows, not estimates of project performance or automatic credits.

**Three questions at one horizon.** Positive atmospheric CO₂ means emissions, negative means drawdown. Compare the project, including displaced emissions, with the same land without it. Benefit = baseline minus actual, which can be negative. Reducing a positive baseline to zero avoids a release. Only the part below both zero and the baseline is additional physical drawdown. Neither proves permanence or eligibility for a claim. Stocks use tonnes of elemental carbon (t C), converted to CO₂ by 44/12 where oxidation or uptake is assumed. Do not add a stock change to its corresponding atmospheric flow.

**Standing carbon is not a new removal.** Protecting a stand that would lose 12 t C avoids 44 t CO₂; an unchanged stock draws down zero. In a separate growth case, start with 100 live and 20 soil t C. Supply net live gains of 6, 2 and 0, and potential new soil inputs of 3 each period capped at 24 soil t C. Actual combined gains are 9, 3 and 0. The 12 t C accumulated represent 44 t CO₂, but the comparison site gains 3 t C (11 t CO₂) and displacement emits 2 t CO₂. Additional drawdown is 31 t CO₂. Growth and soil inputs are separate net atmospheric flows, not litter transferred twice.

A later fire kills 20 t C of live growth, burning 6 and transferring 14 to dead wood. Only 22 t CO₂ are emitted immediately. In the next period, 10 t C of dead wood decay and 2 t C of soil carbon are lost, emitting another 44 t CO₂. Four t C remain in dead wood. Carry each closing pool forward. This simple oxidation case excludes other fire gases. Share land observations with habitat work; neither biodiversity nor water effects follow from carbon mass alone.

**Rewetting peat.** Compare drained oxidation of 10 t C with 2 after rewetting and no new accumulation. CO₂ emissions fall from 36.67 to 7.33 t, avoiding 29.33 t without net removal. CH₄ rises separately from 10 to 60 kg. In a second case 2 t C accumulate against 1 oxidised: 3.67 t CO₂ net drawdown in addition to avoiding the 36.67 baseline. Methane here comes from a separate recent-carbon pool, not the peat CO₂ account. The model does not rank warming impacts by adding gas masses. See [Günther et al.](https://doi.org/10.1038/s41467-020-15499-z); actual hydrology, fire risk and gas trajectories are site-specific.

**One residue allocation.** From 100 dry tonnes, the [farm](farm_systems.py) retains 50 for cover, feeds 30 and commits 10 to other fuel. The remaining 10 may go to char, bioenergy or a split, never both in full. A 95 t harvest leaves only 5. For char, 10 t at 50% carbon give 5 t C input. Four tonnes of product at 80% C with 75% remaining at the comparison horizon retain 2.4 t C. If 1.5 t C would otherwise persist, the advantage after 1 t CO₂ of supply emissions is (2.4 − 1.5) × 44/12 − 1 = **2.3 t CO₂**. If the alternative retains 3 t C, the project is worse by 3.2 t CO₂. This boundary starts with already-grown residues: slower release is not fresh uptake. No coproduct or second soil credit. See [Woolf et al.](https://doi.org/10.1038/ncomms1053).

**Bioenergy with storage.** Start before harvesting 12 t C of standing biomass. Combustion generates 44 t CO₂. The [same physical storage route as the kiln](transition.py) separates accounting by origin: 40 separated, 38 shipped and received, 37 injected, 1 subsequently released, 36 retained and 34 verified. The 8 returned to air already include all losses. Add 4 t CO₂ for the supply chain, including capture. No displacement credit for energy. The following are cumulative comparisons from the same opening, not flows to sum:

| Horizon | Actual net t CO₂ | Unharvested baseline t CO₂ | Benefit t CO₂ | Additional drawdown t CO₂ |
|---|---:|---:|---:|---:|
| Before regrowth | +12 | 0 | −12 | 0 |
| 12 t C regrown; baseline grows 3 | −32 | −11 | 21 | 21 |
| Same regrowth; baseline grows 10 | −32 | −36.67 | −4.67 | 0 |

The second row is 44 − 36 + 4 − 44 = −32. The retained 36 are withheld from emissions, not a second uptake. Without capture, even full regrowth leaves the 4 t supply emissions. Do not also post regrowth through the landscape account. Physical retention differs from verified mass; no scenario here issues a removal certificate. The caller supplies traceable harvests, persistence, regrowth and lifecycle emissions. Conversion efficiency, changing land use, alternative energy supply and long-term liability need separate assessment.

### 4D.8e · Engineered removal, storage and liability

[C14–C17](../missing/carbon-removal.md) add 23 relationships and six definitions: `air-works`, `air-contactor`, `mineral-binding`, `storage-watch`, `removal-registry` and `storage-custody` under `earth.`. At this checkpoint the catalogue had 511 definitions, 1,034 provenance citations and 618 relationships touching 413 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_removal.py -v` for the [acceptance tests](test_removal.py). The [fixtures](removal.py) use invented tonnes of CO₂, not CO₂-equivalent or technology performance forecasts.

**What reaches storage?** `extract` limits one commissioned design by electricity, heat, water, sorbent, nameplate and accepted destinations. Fuel demand takes priority and returns its carbon this period. Only the remainder enters the hub. Supply emissions scale with actual extraction, not installed capacity. `hub` takes already separated streams in priority order. Each call to [storage_route](transition.py) spends transport on shipped mass and both injection throughput and geological space on injected mass. Unaccepted gas vents; there is no buffer. Carry closing space into the next period, resetting only annual throughput. A later leak does not restore space.

With three 40 t streams and 60 t injection capacity, the first gets 40, the second 20 and the last zero. Reversing priority changes who gets storage. A transport bottleneck vents the excess at source rather than destination. Preserve each stream’s incurred supply emissions and bring biogenic results back to the land comparison above **instead of** routing them twice. Injection alone establishes neither regrowth nor additionality.

**[Cement district](../missing/climate.md), equal construction service:**

| Portfolio | Process generated | Industrial retained | Air retained | Added supply | Net to atmosphere |
|---|---:|---:|---:|---:|---:|
| Reference | 1,000 | 0 | 0 | 0 | 1,000 |
| Less clinker | 700 | 0 | 0 | 0 | 700 |
| Plus kiln capture | 700 | 590 | 0 | 40 | 150 |
| Plus air capture | 700 | 590 | 190 | 80 | 0 |
| Same equipment, dirtier air-capture supply | 700 | 590 | 190 | 240 | 160 |

The balanced case checks two ways: 700 + 80 − 780 = 0, or 100 stack + 10 kiln losses + 10 air losses + 80 supply − 200 extracted = 0. Relative to the reference, 850 avoided before air capture and 150 net removed explain the difference. The 780 stored is a physical stock, not another deduction. With dirty supply, air capture adds 200 − 190 = 10 instead. Report either gross retained atmospheric CO₂ and separate burdens or their net effect, never both.

**Minerals:** a trial yields evidence even if the result is unfavourable. Of 100 t potential, 20 react, 15 remain stable and 12 are independently verified at the chosen horizon. Grinding, freight and monitoring emit 6. Atmospheric feed gives 9 physical net drawdown but at most 6 claimable; industrial feed gives no removal. Contamination blocks verification without erasing the physical stock. Site evidence and lifecycle burdens are inputs, not predictions of rock kinetics.

**Who remains responsible?** `Registry` accepts an externally audited lot once per project, origin, year and pool. It limits issuance to verified air retention less supply emissions. Unissued eligible mass can absorb a claim shortfall; losses reduce verified stock first in this conservative scenario. Retirement prevents reuse but does not extinguish liability. In 2050 the district retires 150. The operator fails in 2079. In 2080 a leak emits 60, leaving 720 stored and 60 to replace. A reserve funds 10 of 25 repair cost units, not one tonne of replacement. A trust takes custody in 2081. Record +60 in 2080 even without an owner; do not rewrite 2050 or post replacement debt as another emission. The fixture records obligations, not an automatic purchase or an inventory update.

### 4D.8f · Climate intervention research and governance

[C18](../missing/carbon-removal.md#c18--solar-radiation-modification-research-and-governance) completes the climate branch. Four new definitions (`earth.research-hearing`, `earth.study-mandate`, `earth.intervention-evidence`, `earth.intervention-review`) and 18 relationships bring the catalogue to 515 definitions, 1,038 provenance citations and 636 relationships touching 419 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_intervention.py -v` for the [tests](test_intervention.py). See the National Academies’ [Reflecting Sunlight](https://doi.org/10.17226/25762) for research governance context, not the numerical assumptions below.

**What can the council authorise?** Only a model comparison. [Review](intervention.py) checks global modelling capability, oversight, a limited mandate and independent review, plus decision rights in **each** affected region. Having institutions does not establish that a particular study was authorised, disclosed and independently reviewed. In this illustrative unanimity rule, silence leaves the round pending, a request to revise reopens negotiation and refusal ends the proposal. A stop request overrides assent. The caller identifies affected regions and must repeat review each round; the fixture does not settle who legitimately represents them. Stopping research is not the same event as abrupt termination inside a hypothetical model run.

**Matched scenarios, 2070–75.** Invented coastal examples under one emissions path, not forecasts. Observation and model evaluation from 4D.8a can inform a comparison, but a projected anomaly is not an observation. Supply both dates for every region. Continuation and termination must begin from the same state; the no-intervention reference has its own history.

| Case | Temperature anomaly, °C | Five-year change, °C | Delta seasonal rain in 2075 | Islands seasonal rain in 2075 |
|---|---:|---:|---:|---:|
| No intervention | 2.3 → 2.4 | +0.1 | 500 mm | 500 mm |
| Continued | 1.6 → 1.7 | +0.1 | 420 mm | 530 mm |
| Abrupt termination | 1.6 → 2.2 | +0.6 | 490 mm | 490 mm |

Continuation ends 0.7 °C cooler than the reference in both regions, yet rainfall differs by −80 and +30 mm. Neither sign alone measures harm. Relative sea level still rises 3 cm and surface pH falls 0.02 in the continuation case. Termination ends **below** the reference temperature but warms six times as fast over these five years. The reported 1.2 °C per decade is a rescaled interval slope, not a ten-year prediction. The 0.5 °C gap between termination and continuation illustrates dependence on continued cooling.

The fixture compares supplied snapshots, not forcing physics or probabilities. It awards no removal, budget adjustment, deployment capability or victory. No action outside C18 requires this branch. A separate [budget pathway](emissions.py) after refusal declines linearly from 100 to zero t CO₂/year in five years, spending 250 t without intervention. This checks optionality, not full game reachability (4G).

### 4D.9a · Warnings and anticipatory assistance

[A1](../missing/adaptation-services.md#a1--warnings-and-anticipatory-assistance) adds `warning-drill`, `warning-evidence`, `aid-release`, `response-audit` and `response-evidence` under `earth.` and 21 relationships. At this checkpoint the catalogue had 520 definitions, 1,043 provenance citations and 657 relationships touching 428 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_alerts.py -v` for the [tests](test_alerts.py).

**Forecast to usable help.** The [replay](alerts.py) takes dated local probabilities from a C4 scenario in minutes before a common deadline. The first forecast at or above the threshold triggers once. Later updates cannot undo incurred costs. The observed outcome labels a missed event or false alarm only after the decision. A triggered event can still leave everyone without timely help. See [Probability Mechanics](../retrospective/probability-mechanics.md) and [Doctrine: Initiative](../retrospective/doctrine-initiative.md) for the design rationale.

Group residents by accessible channels and needs, without overlap. Only operational channels appear in the delay table. Count the earliest accessible contact once. Notification and spending approval run in parallel. With regional `response-trigger` authority, **help lead = trigger lead − max(contact delay, approval delay) − delivery delay**. A warning can still arrive without spending authority. A missing collection route or delivery after the deadline spends nothing in this anticipatory programme. Allocate whole grants in declared group order, not by arrival time. A grant delivered by the deadline costs money even if too late for the recipient to act. Carry the unspent balance to the next event.

**Illustrative [riverside district](../missing/adaptation.md).** Reuse 400 ordinary and 80 supported residents, not the fleet. Text reaches 360 and 60 respectively after 10 minutes. Visits can reach all after 30. Approval takes 20 minutes, then delivery takes 20 ordinary or 40 supported. Required action time is 60 or 120 minutes respectively. Prioritise supported residents, then ordinary, with text recipients first within each group. Each grant costs 10 units. These invented delays and thresholds are not emergency guidance.

| Forecast choice and coverage | Trigger lead | Reached | Paid | Timely | Unmet if flood occurs |
|---|---:|---:|---:|---:|---:|
| 40% threshold, text only | 210 min | 420 | 420 | 420 | 60 |
| 40%, text and visits | 210 min | 480 | 480 | 480 | 0 |
| 80%, text and visits | 120 min | 480 | 480 | 400 | 80 |
| 40%, no spending authority | 210 min | 480 | 0 | 0 | 480 |

Waiting for 80% leaves supported residents 60 minutes after text or 50 after a visit, below the 120 needed. The payment count hides the gap. These are **not** safe arrivals. A2 must account separately for actual readiness, mobilisation, transport and shelter. Do not subtract the same delay twice.

**Two events, one 6,000-unit envelope.** First the forecast falls from 40% to 10% and no flood occurs. Then it rises from 40% to 80% and flooding occurs. With both channels, the 40% policy spends 4,800 on the false alarm and leaves only 120 grants for the flood. Assume each reached resident loses two wage units to a precautionary closure: 960 on the false alarm alone, separate from public spending. The 80% policy avoids that closure and funds 480 grants on the flood, 400 timely. Early action helps more people in the single flood but fewer in this sequence. This is a stress test, not an optimal threshold, a forecast calibration study or a model of trust.

### 4D.9b · Accessible evacuation and temporary shelter

[A2](../missing/adaptation-services.md#a2--accessible-evacuation-and-temporary-shelter) adds `evacuation-drill`, `evacuation-evidence`, `shelter-fit`, `reception-site` and `arrival-audit` under `earth.` and 20 relationships. At this checkpoint the catalogue had 525 definitions, 1,048 provenance citations and 677 relationships touching 435 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_evacuation.py -v` for the [acceptance tests](test_evacuation.py). All numbers are invented scenarios, not emergency guidance.

**One corridor, one reception site.** [Evacuation](evacuation.py) shares `accessible-fleet` with [T6](../missing/everyday-access.md#t6--accessible-rural-and-demand-responsive-services). Supply one roster with distinct trained drivers and vehicle IDs. `ordinary_duty` removes vehicles retained for regular work for the entire window. The [visit audit](access.py) takes scheduled legs, not vehicle IDs: callers must build those schedules from the retained roster, not run both models against the whole fleet. Use one call for groups sharing this corridor and shelter. No automatic cross-scenario reservations.

**[Worked flood](../missing/adaptation.md).** Of 480 residents, 80 require supported boarding. Limited outreach reaches 360 ordinary and 60 supported residents; the others have no ready time. Here everyone reached is ready at the start. Mobilisation takes 30 minutes. Four 20-place vehicles each have two supported places, or four after adaptation. Every 30-minute cycle includes loading, travel, admission and turnaround. Count only cycles completed by closure. At each departure, board ready supported residents first, then use spare places for ordinary residents. Within each class use input order, not an optimised route.

| Case | Complete cycles | Ordinary admitted | Supported admitted | Still exposed |
|---|---:|---:|---:|---:|
| 120 minutes, limited outreach | 3 | 216 | 24 | 240 |
| 210 minutes, limited outreach | 6 | 360 | 48 | 72 |
| 210 minutes, full outreach | 6 | 400 | 48 | 32 |
| 210 minutes, adapted fleet only | 6 | 360 | 60 | 60 |
| 210 minutes, both improvements | 6 | 400 | 80 | 0 |
| Both, road closes 30 minutes earlier | 5 | 320 | 80 | 80 |

**Where are the limits?** With both improvements, retaining one vehicle for ordinary duties leaves 360 admissions, including 72 supported. If every supported resident instead needs an extra carer from outside the 480, each pair must fit in the same vehicle and occupy two shelter places. All four vehicles then admit 400 residents plus 80 carers. Equipment clearance is already deducted from stated seating. Count each resident once; remaining exposure is not a fatality estimate.

**Reception is a stock, not a per-trip allowance.** Pre-confirm places before dispatch. Use the minimum of physical, staffed, water, sanitation and power capacities, each expressed in people for the same stay, net of existing commitments. Accessible places with care and medicines are a subset. With 50 such places, 30 supported residents remain exposed even with 30 ordinary vacancies. The model assumes successful admission on every completed reserved trip. Road networks, changing site conditions, days displaced, reunification and voluntary return are not simulated.

**Delay from A1.** In a separate test, use a 210-minute trigger, text for all, a 20-minute approval and delivery delays of 20 and 40 minutes. Everyone needs a grant but no further preparation. Readiness is elapsed time `trigger_lead_min − help_lead_min`, not time remaining. Neither group can board at minute 30. Both can board at minute 60, leaving five loads: 480 timely grants but only 400 resident arrivals. For partial disbursement split groups by actual readiness; do not assign a paid recipient’s time to the whole group.

### 4D.9c · Heat-health services and worker protection

[A3](../missing/adaptation-services.md#a3--heat-health-services-and-worker-protection) adds `heat-survey`, `heat-evidence`, `shift-plan`, `paid-recovery` and `heat-audit` under `earth.` and 22 relationships. At this checkpoint the catalogue had 530 definitions, 1,053 provenance citations and 699 relationships touching 443 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_heat.py -v` for the [tests](test_heat.py). [Heat scenarios](heat.py) use invented inputs, not clinical limits, employment guidance or predictions of illness or mortality.

**One worker, four rostered hours.** Compare the same worker across six hours at 15 wage units/hour. Local assessments flag only the final two hours for work and none for rest. Supply work and recovery flags separately, accounting for humidity, exertion and actual rest conditions outside this fixture. Off-duty hours are outside the workplace account. Lost wages refer to unpaid rostered rest, not off-duty time.

| Schedule | Hours worked | Flagged work hours | Recovery pay | Earnings | Lost wages |
|---|---:|---:|---:|---:|---:|
| Work last four hours | 4 | 2 | 0 | 60 | 0 |
| Work first four hours | 4 | 0 | 0 | 60 | 0 |
| Work two, rest last two unpaid | 2 | 0 | 0 | 30 | 30 |
| Work two, rest last two paid | 2 | 0 | 30 | 60 | 0 |

The paid case requires `heat-protection` and assumes payment in full. Compensation replaces income, not completed work. If the recovery space also overheats, both rest hours remain exposed. If the entire day is flagged, an earlier shift still leaves four flagged work hours. Do not infer a universal safe hour or labour productivity from this comparison.

**Evening refuge, 18:00–22:00.** The [trip audit](access.py) can optionally reserve places at one shared event alongside both legs. The whole party, including carers, must fit the minimum staffed capacity over the visit. A rejected party takes neither seats nor places. Use distinct residents in request order; count carers in capacity, but only named residents in exposure totals. Anyone not reached, without a viable trip or unable to book the entire window stays home. Home exposure and care interruptions are explicit hourly inputs. No partial visits, trip exposure or mid-visit relocations are simulated.

The [room calculation](cooling.py) uses an isolated test zone starting at 26 °C, thermal mass 1 kWh/K, 2 kW internal gains, COP 2, 6 kW thermal output and an illustrative 29 °C limit. Cooling allocations of 1, 0, 0 and 3 kWh give hourly closing temperatures **26, 28, 30, 26 °C**. Compare one resident needing a powered aid:

| Case | Flagged hours | Interrupted care hours |
|---|---:|---:|
| No viable return journey; remains home | 4 | 2 |
| Admitted, two-hour cooling outage, aid backed up | 1 | 0 |
| Admitted, continuous cooling, aid offline for two hours | 0 | 2 |

These are end-of-hour checks, not continuous exposure measurements. `care_power` states whether all required aids can function; callers must allocate their power separately from cooling. The room load is supplied, not recomputed from attendance. Neither air quality nor smoke protection follows from a temperature result. See the [guided exercise](../SCENARIOS.md#evening-refuge-what-did-the-backup-protect).

### 4D.9d · Wildfire and smoke protection

[A4–A5](../missing/adaptation-services.md#a4--wildfire-landscape-and-settlement-resilience) add `fire-evidence`, `fire-ready`, `fire-audit`, `filter-fit`, `particle-cleaner` and `smoke-monitor` under `earth.` and 23 relationships. At this checkpoint the catalogue had 536 definitions, 1,059 provenance citations and 722 relationships touching 453 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_fire.py -v` for the [tests](test_fire.py). All values are invented scenario inputs, not fire forecasts, health thresholds or filter specifications. [ETS #102 and #115](../missing/ets-adaptation.md) motivate testing local differences, not transferring performance estimates between regions.

**Fire season.** [The fixture](fire.py) uses two supplied event footprints for one maintenance unit. Four overdue crew-days plus six newly due require ten days. Six delivered leave four outstanding; ten clear the backlog. Carry outstanding work, recovering area and closing carbon pools forward. The all-or-nothing maintenance threshold is a scenario assumption, not a universal effect on fire behaviour.

| Conditions with two retrofits among six homes | Exposed | Still vulnerable | Vegetation killed, t C | Burned, t C |
|---|---:|---:|---:|---:|
| Overdue | 5 | 5 | 24 | 15 |
| Maintained | 3 | 2 | 12 | 6 |
| Maintained, extreme event | 6 | 6 | 40 | 25 |

A retrofit changes vulnerability only within its design bounds. It does not move the house or change vegetation losses. No damage or deaths are inferred. On 50 ha, 15 recovering minus 5 recovered plus 8 disturbed minus 3 disturbed again leaves **15 ha** recovering. Area alone does not establish ecological quality. The maintained fire passes 12 t C mortality, including 6 t C combustion, to [C10](land.py) once. That posts 22 t CO₂ now; 6 t C enter dead wood. Decay of 3 t C later emits 11 t CO₂. Do not post fire losses again. Downwind particles are a separate input, not a conversion from local carbon losses.

**Shared hall.** Reuse [A3 booking and cooling](heat.py) once. The two places accommodate two people, including any carers, not two cooling users plus two smoke users. Refuge bookings take priority; count only regular activity that no longer fits as displaced person-hours. Residents without a viable return trip do not receive refuge hours. The A3 heat and care accounts still count named residents, not accompanying carers.

The test room holds 360 m³ with 25 L/s of supplied outdoor air (90 m³/h), no leakage and no optional window purge. For a well-mixed room with outdoor exchange Q, recirculating particle clean-air delivery D and volume V, the concentration approaches `outside × Q / (Q + D)` with the remaining difference multiplied each hour by `exp(−(Q + D) / V)`. With both flows zero the concentration persists. Outdoor air is assumed maintained separately; no indoor sources, deposition, smoke gases or humidity model. Filter loading uses full operating hours, not a prediction of media life. Carry remaining hours and replacements into the next window.

At outdoor PM 80 µg/m³, initial indoor 20 and D = 270 m³/h, continuous operation holds 20. The illustrative comparison limit is 25. The cleaner takes 0.5 kWh per running hour before cooling and adds its heat indoors. Unpowered hours do not consume filters. One remaining hour and one three-hour spare cover four hours. With 1.5 kWh available each hour, all eight occupant-hours meet both limits; without the spare only two do.

**Staggered failures.** Start at 26 °C indoors and outdoors, with 1.5 kW other gains, 1 kWh/K thermal mass, COP 2 and a 27 °C comparison limit. Request filtration only from hour two. These are end-of-hour checks, not continuous safety guarantees.

| Hour | Shared electricity offer, kWh | PM within limit | Temperature within limit | Joint occupant-hours |
|---|---:|---|---|---:|
| 1 | 1.5 | No | Yes | 0 |
| 2 | 0.5 | Yes | No | 0 |
| 3 | 2.5 | Yes | Yes | 2 |
| 4 | 1.5 | Yes | Yes | 2 |

Both services pass three checks, but only **four of eight occupant-hours** meet both limits. See the [guided exercise](../SCENARIOS.md#smoke-and-heat-when-did-both-services-work).

### 4D.9e · Urban drainage and river flooding

[A6–A7](../missing/adaptation-services.md#a6--urban-drainage-and-floodable-public-space) add six definitions (`storm-outlet`, `storm-drainage`, `river-defence-line`, `defence-service`, `connected-plain`, `floodplain-storage` under `earth.`) and 26 relationships. At this checkpoint the catalogue had 542 definitions, 1,065 provenance citations and 748 relationships touching 465 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_flood.py -v` for the [tests](test_flood.py). The [hourly model](flood.py) uses invented volumes, not hydraulic design data.

**Two towns, one bridge.** In hour one the upper district receives 120 m³ of runoff and the lower tributary adds 40 m³. No further rain falls for two hours. With no infiltration, both towns must account for all 160 m³. The lower channel normally conveys 100 m³ per hour. Compare hourly bridge volumes, water ponded in each town at the end of hour one, and the flows passed on beyond the lower town. All table volumes are m³.

| Plan | Bridge, hours 1–3 | Upper streets | Lower town | Onward, hours 1–3 |
|---|---|---:|---:|---|
| Existing drain, 60 m³/h | 60, 60, 0 | 60 | 0 | 100, 60, 0 |
| Faster drain, 120 m³/h | 120, 0, 0 | 0 | 60 | 100, 60, 0 |
| Faster drain + upstream detention | 60, 30, 30 | 0 | 0 | 100, 30, 30 |
| Faster drain + connected lower floodplain | 120, 0, 0 | 0 | 0 | 100, 30, 30 |
| Faster drain + 40 m³/h defended margin | 120, 0, 0 | 0 | 20 | 140, 20, 0 |

The two storage plans each intentionally hold 60 m³ in hour one, in different places. Equal onward flows do not imply equal land costs. The defence reduces local overtopping by passing a higher peak onward. Move the tributary pulse to hour two and the unprotected fast-drain case overtops by 20 instead of 60 m³ despite identical totals.

**Upper town.** Infiltration is limited by hourly intake and remaining soil space. No soil recovery or aquifer credit is assumed during the storm. [W7 catchment storage](water_services.py) captures from the remainder; route bypass and spill once. Retain street water between hours. Street drainage takes priority over detention releases through the same partly obstructed outlet. Only opening storage can be released, after capture. With 60 m³ storage, 60 m³/h intake and 30 m³/h release, two consecutive 120 m³ pulses discharge 60, 120, 30 m³ in three hours and leave 30 m³ stored. A tank already full before the first storm captures nothing then.

**Lower town.** A land reservation gates the reconnection project but does not supply its commissioned capability. Water above conveyance first enters a connected floodplain up to both inlet and free-volume limits. Remaining excess ponds in town. Town water drains before floodplain return through spare channel capacity. Carry both stocks into the next interval. No automatic [E5 habitat recovery](../missing/ecosystems.md#e5--river-reconnection-and-wetland-recovery) follows. A uniform 200 m² ponding area holding 80, 40, 0 m³ gives 0.4, 0.2, 0 m closing depths: two hours strictly above a 0.1 m floor and one above 0.2 m. These are exposure indicators, not damage estimates.

**Composition check.** `river` takes one upstream `Hydrograph`, supplied or returned by `drainage`, plus a distinct local contribution. Match gauge, starting hour and hourly bins. Stable catchment IDs prevent counting the same source twice even after copying. Identical fixed and linked bridge records give identical downstream results. This adjacent-reach example has no travel lag, backwater, water-quality calculation or breach model. The caller must supply non-overlapping catchments and consistent time references. See [Two towns, one river](../SCENARIOS.md#two-towns-one-river).

### 4D.9f · Coastal protection and adaptive pathways

[A8](../missing/adaptation-services.md#a8--coastal-protection-and-adaptive-pathways) adds `alignment-study`, `alignment-evidence`, `coastal-barrier`, `barrier-service` and `pathway-test` under `earth.` and 21 relationships. At this checkpoint the catalogue had 547 definitions, 1,070 provenance citations and 769 relationships touching 474 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_coast.py -v` for the [tests](test_coast.py). [The Estuary](coast.py) is an illustrative stress test. The [Thames planning example](../missing/adaptation.md) motivates working backwards from a service need, not the numbers below.

**One datum, one inlet.** Use either measured local relative change or sea-surface change minus upward land motion over the same interval. For example, 4 cm sea rise and 6 cm subsidence give 10 cm relative rise; do not add subsidence to the gauge result. The coast accepts one [A7 hydrograph](flood.py) at the expected gauge and start hour, aligned to the tide series. The test routes the two towns’ outflow of 100, 60, 0 m³ into the mouth with no lag; an identical fixed record produces identical results. Never add the original tributary again.

**Two ways to miss the service target.** Hourly demand is storm tide (tide plus surge) above the original mean, plus relative change and a supplied wave allowance. Above 180 cm the operable gate closes, raising the protection limit to 220 cm. During maintenance only the passive limit remains. At relative rise 30 cm, a 180 cm storm tide and 10 cm wave allowance exactly meet the closed limit. Another centimetre exceeds it. A negative margin flags a marine failure, not a predicted breach or seawater volume.

High water blocks gravity drainage even if the gate cannot operate. Otherwise the outlet passes up to 120 m³/h. Pump only the remaining river water, using delivered capacity. Carry undrained volume forward; more than 100 m³ exceeds the inland buffer. In a two-hour high tide followed by a low hour, compare the same mouth flows and an upgraded 280 cm crest:

| Pump service | Stored after hour 1 | Hour 2 | Hour 3 | Peak above buffer |
|---|---:|---:|---:|---:|
| Unavailable | 100 | 160 | 40 | 60 m³ |
| 30 m³/h | 70 | 100 | 0 | 0 m³ |

A taller barrier alone does not resolve this inland failure. The water balance covers only river inflow. The level comparison is a screening rule, not a simulation of tides, wave dynamics, sediment, breach flows or backwater upstream. Habitat migration and relocation outcomes require separate evidence.

**Decision calendar.** Replay the same three-hour design event (storm tides 180, 130, 90 cm with 10 cm wave allowance in hour one) independently at each annual check from 2030 to 2100. The test constructs three illustrative linear relative-rise paths crossing the old crest between annual checks. A shortfall means at least one hour outside either limit, not a predicted disaster. The first failing check for existing works sets the delivery target. No observed crossing within the supplied years means no deadline identified, not perpetual protection.

| Path | First shortfall | Latest decision with 5 years of studies + 20 years delivery | Last review if held every decade from 2030 |
|---|---:|---:|---:|
| Lower | 2095 | 2070 | 2070 |
| Central | 2075 | 2050 | 2050 |
| Higher | 2060 | 2035 | 2030 |

All dates are start-of-year. A decision commits an available alignment. If incompatible development takes it in 2040, reserve it **before** 2040 or commit earlier. Reservation alone changes no water level. An already completed survey removes only the five study years. Under the higher path, deciding in 2040 without prior study commissions in 2065, missing the 2060–64 checks. With a completed study and available land, the same decision commissions in 2060. The last timely review concerns delivery only: retest the replacement against later events. See [the council exercise](../SCENARIOS.md#the-estuary-when-is-waiting-too-late).

### 4D.9g · Managed relocation and receiving communities

[A9](../missing/adaptation-services.md#a9--planned-relocation-and-receiving-communities) adds `move-offer`, `serviced-homes`, `receiving-services`, `voluntary-move` and `relocation-evidence` under `earth.` and 24 relationships. At this checkpoint the catalogue had 552 definitions, 1,075 provenance citations and 793 relationships touching 486 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_relocation.py -v` for the [tests](test_relocation.py). The [phase and follow-up](relocation.py) are illustrative, not a property valuation, entitlement policy or prediction of behaviour.

**One voluntary phase.** A regional move agreement and appeal rights cannot replace household acceptance. An accepted offer also needs a ready move team and household, one vacant permanent serviced home with secure tenure, appropriate accessibility and room for the whole household, plus funded support and sufficient staffed services. Emergency shelter does not qualify. Original tenure is reported, not an eligibility gate. Neither a pending appeal nor a refusal transfers anyone. In this snapshot only completed moves consume resources; later phases must carry forward occupancy, funds, enrolments and outstanding cases.

**[One school place short](../SCENARIOS.md#one-school-place-short).** Start with three vacant homes, 60 one-time support units, ten clinic enrolments and three school places. Existing hosts use four clinic and two school places first. Each resident needs one clinic enrolment. Consider offers in the stated order; this is a transparent allocation example, not an optimal or prescribed priority rule.

| Household | People | Pupils | Decision | Outcome with three school places |
|---|---:|---:|---|---|
| Renter needing step-free access | 3 | 1 | Accept | Moves; 20 units spent |
| Owner | 2 | 1 | Accept | Waits for a school place |
| Informal resident | 1 | 0 | Accept | Moves; 15 units spent |
| Owner | 2 | 1 | Decline | Remains at origin |
| Renter | 1 | 0 | Appeal | Remains pending resolution |
| Host household | 4 | 2 | Already resident | Existing service demand retained |

Four people move, five remain and four are hosts. One home, 25 support units and two clinic enrolments remain available. A fourth school place lets the waiting household move and uses the remaining resources. A failed offer never consumes half a household’s capacity. Report any pre-existing host shortages separately.

**Matched follow-up for the three-place case.** Supply observations under the same household IDs before and after. Of four movers, three leave assessed exposure. The fourth remains exposed and reports lost work and community ties. The renter household’s recurring housing cost rises 100 units, with unchanged income and 20 minutes more clinic travel. The host household reports a 50-unit cost increase. The household declining the offer loses its clinic journey and reports one pupil without school access. These are separate observations, not causal estimates. One-time support is not income. Leaving assessed exposure is not a composite wellbeing or durable success score.

**Composition check.** Supply clinic minutes directly or use `clinic_trips` with the [trip audit](access.py) to assess one representative visit per household. Both legs, fares, accessibility and shared seats matter. The result includes waiting but excludes the appointment. A missing return is `None`, never zero travel time. Identical direct and scheduled results give identical reviews. Enrolment capacity alone does not guarantee a journey. The fixture checks one phase and one follow-up, not housing markets, legal adjudication or long-term service operation.

### 4D.9h · Essential-service continuity and recovery logistics

[A10](../missing/adaptation-services.md#a10--essential-service-continuity-and-recovery-logistics) completes human adaptation. Five definitions (`continuity-drill`, `repair-roster`, `restoration-crew`, `fallback-service`, `recovery-evidence` under `earth.`) and 24 relationships bring the catalogue to 557 definitions, 1,080 provenance citations and 817 relationships touching 495 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_recovery.py -v` for the [tests](test_recovery.py). [ETS #150](../missing/ets-adaptation.md) motivates distinguishing routine reliability from disaster recovery. All repair times, tolerances and loads below are invented, not operating or clinical guidance.

**[Two repair plans](../missing/adaptation.md).** One crew can repair separate branches in sequence (2 hours east, then 22 west) or restore a shared junction in 5 hours in an alternative plan. The repair recipes are scenario inputs, not a claim about equivalent field work. A clinic in the west has four hours of independent power, with a one-hour maximum interruption for this exercise.

| Plan | East: 900 households | West: 100 households | Household-hours lost | Last restoration | Clinic interruption |
|---|---:|---:|---:|---:|---:|
| East | 2 h | 24 h | 4,200 | 24 h | 20 h |
| Both | 5 h | 5 h | 5,000 | 5 h | 1 h |

East saves 800 household-hours but misses the clinic target. Both meets the target exactly; it does not provide uninterrupted care. At hour 12 under East, the observed loss is 900 × 2 + 100 × 12 = 3,000 household-hours. Report 100 households still waiting and no final restoration time yet. Do not count the reporting cutoff as the repair time.

**Dispatch.** [The recovery fixture](recovery.py) takes named crews and jobs. Pick the earliest feasible start, breaking ties in input order. A qualified crew stays occupied for the entire job and spends one compatible spare at start. Access time includes any alternate route. An unreachable site holds neither resource. A neighbouring crew requires an agreement and a real release time including travel; `None` means unavailable. The fixture schedules a fixed work list with no replenishment, preemption or repeat failures. It is not an optimiser.

**Service routes.** Each route needs every named component; any complete route suffices. Two feeders repaired at hours 2 and 3 still wait until hour 12 if both require the same failed substation. A genuinely independent path ready at hour 4 changes that result. Household groups are disjoint and restoration is lasting. For critical services use hourly profiles to represent intermittent delivery. Count total failed hours and longest consecutive gap separately; a gap breaches the illustrative target only if it exceeds the tolerance. Both backup and normal routes can require the same communications or water service.

**Composition check.** A component can have a restoration time or a supplied hourly record, never both. The [electricity model](reliability.py) dispatches once across all competing critical loads. In the six-hour isolation check, a qualified 8 kWh store limited to 2 kW supplies a priority 2 kW clinic for four hours and leaves no simultaneous power for a 1 kW pump. A fixed record yields the same continuity result. Without island qualification the battery supplies neither. Only fully served electrical loads pass. Power is not proof of water delivery, food safety or medical outcomes; supply separate service evidence for those checks. See [the recovery exercise](../SCENARIOS.md#who-gets-the-lights-back-first).

### 4D.9i · Habitat protection and stewardship

[E1](../missing/ecosystems.md) opens the ecosystems series. Five definitions (`protection-agreement`, `field-team`, `habitat-care`, `pressure-review`, `protection-evidence` under `earth.`) and 19 relationships bring the catalogue to 562 definitions, 1,085 provenance citations and 836 relationships touching 500 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_habitat.py -v` for the [13 tests](test_habitat.py).

In [habitat.py](habitat.py), `steward` considers proposals in order. A new agreement needs regional decision rights, local stewardship and a funded first year. Check community authorisation, negotiated access, site stewardship and a regional field team each year. Reserve staff days and operating money together; charge compensation only on entry. A rejected proposal spends nothing. Carry `enrolled` forward: a reserve can remain on the map without active care. Report both areas by habitat type.

**Worked example, 2030–31.** The invented [meadow exercise](../SCENARIOS.md#the-last-meadow-or-the-larger-reserve) uses disjoint parcels. Except for parcel size, entries are hectares meeting a consistent, habitat-specific condition test. The last two columns are alternative supplied surveys, not predictions generated by funding.

| Parcel | Size | Opening | Ecological reference | No action | Choose meadow | Choose wood |
|---|---:|---:|---:|---:|---:|---:|
| Native meadow | 100 | 90 | 100 | 50 | 85 | 50 |
| Woodland | 500 | 450 | 500 | 440 | 440 | 448 |
| Neighbouring grassland | 200 | 180 | 200 | 170 | 155 | 170 |

`compare` reports observed minus opening (change), observed minus no action (signed difference), and reference minus observed (remaining gap). Avoided loss is `max(0, min(observed, opening) − no action)` so recovery above opening does not inflate it. The meadow loses 5 ha, remains 15 below reference and avoids an estimated 35 ha of loss. Outside the reserve the difference is −15, leaving +20 across the landscape. Choosing woodland gives +8 inside and zero outside.

Supply one survey record per parcel at the same horizon, whether from a scenario or a linked land model. Mark missing observations `None`: only sums containing them become unknown. Review the no-action estimate and investigate causes before attributing neighbouring losses to displaced activity. The landscape sum describes area, not interchangeable biodiversity credits; measure carbon stocks separately. See [CBD Article 8](https://www.cbd.int/convention/articles?a=cbd-08) on in-situ conservation and surrounding land.

### 4D.9j · Habitat connectivity and climate refuges

[E2](../missing/ecosystems.md#e2--habitat-connectivity-and-climate-refuges) adds `refuge-map`, `wildlife-passage`, `passage-care` and `connectivity-evidence` under `earth.` and 17 relationships. The catalogue now has 566 definitions, 1,089 provenance citations and 853 relationships touching 506 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_connectivity.py -v` for the [12 tests](test_connectivity.py).

**One network, several species.** The existing `habitat-crossing` project needs a regional species and habitat assessment and site stewardship. Commissioning supplies a physical passage. In [connectivity.py](connectivity.py), `maintain` allocates annual operating funds and regional staff days in priority order, checking each link's commissioned capability, stewardship and access agreement. One link ID represents one maintained asset, not one species. Construction and survey budgets are outside this example. A link omitted from upkeep gets no assumed service in the exercise; actual abandonment need not immediately block wildlife.

**[Valley or ridge?](../SCENARIOS.md#valley-or-ridge)** Start with 120 units and 14 field days. After E1 spends 100 and ten on core habitat, pass the balance to E2 **instead of** supplying the identical standalone allowance of 20 and four. All gaps, thresholds, costs and records are invented.

| Maintained link | Exposed gap | Annual cost | Field days |
|---|---:|---:|---:|
| Core–valley bridge | 90 m | 20 | 4 |
| Core–grove | 80 m | 10 | 2 |
| Grove–ridge | 100 m | 10 | 2 |

`routes` traverses maintained, unblocked links in either direction. Supply a source, gap tolerance, usable stopovers and breeding sites for **one species and horizon**. The result counts minimum legs, not individuals, generations or journey times. Only a stopover permits another leg. At a 100 m tolerance the grove allows access to the ridge, even though the grove cannot support breeding. At 99 m the final leg fails. Under the warmer scenario the valley remains reachable but drops out of the breeding set. A different organism starting on the ridge with 120 m tolerance could reach the core via the same grove. This flags exposure, not an observed invasion. The cutoff is an exercise rule, not a biological dispersal law.

**Evidence independent of the map.** `follow_up` compares supplied censuses for one species and destination with matched effort, survey windows and genetic markers. In 2030 and 2040, 12 then five recorded crossings accompany occupancy in both rounds, zero then three recruits and two then zero recorded traffic deaths. Observed heterozygosity (a measure of genetic variation) falls from 0.62 to 0.58. Report the −0.04 difference without inferring a cause or a viable population. Missing observations stay unknown. Survey unwanted species separately. [Damschen et al. (2019)](https://doi.org/10.1126/science.aax8992) found cumulative plant benefits in a pine savanna experiment; this does not establish a universal corridor bonus.

### 4D.9k · Native regeneration and active restoration

[E3](../missing/ecosystems.md#e3--native-regeneration-and-active-restoration) adds `regeneration-diagnosis`, `native-nursery` and `restoration-evidence` under `earth.` and 19 relationships. The catalogue now has 569 definitions, 1,092 provenance citations and 872 relationships touching 511 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_restoration.py -v` for the [13 tests](test_restoration.py).

**Diagnose first.** [restoration.py](restoration.py) takes a site diagnosis, not a prediction of plant growth. Resolve limiting grazing, soil or water problems before committing to either treatment. Supply a new diagnosis after remediation; its costs must already have been deducted. This exercise assumes seed-dependent recovery. A site without a seed source needs planting or a changed diagnosis. Stock pools are prequalified for the local reference habitat and origin. Woodland stock cannot be used on native grassland. This simplified check does not assess provenance itself.

**One season.** `restore` processes disjoint parcels in proposal order. Each needs stewardship, access, a site diagnosis, field staff and funds. Only planting needs the regional nursery and sufficient stock. Costs and days include first-season care. Rejected jobs take nothing. For later seasons supply prior sites needing `aftercare`, fresh work requests and the remaining stock; care uses new funds and days without planting again. `treated_ha` counts work this season, not cumulative recovery. Use E2's remaining budget **instead of** the standalone allowance when linked.

**[Plant or let it grow?](../SCENARIOS.md#plant-or-let-it-grow)** Each option costs 60 units and six field days. Invented surveys below compare 2030 with 2033 after drought. Native share is the fraction of surveyed vegetation cover that is native, not a full species inventory. Infiltration is one measure of soil function under a common test protocol.

| Site | Treated | Native share | Natural recruits/ha | Infiltration, mm/h |
|---|---:|---:|---:|---:|
| Woodland edge, assisted regeneration | 60 ha | 30% → 60% | 2 → 14 | 10 → 18 |
| Former pit, native planting | 15 ha | 10% → 35% | 0 → 3 | 4 → 7 |
| Intact woodland reference in 2033 | — | 90% | 20 | 24 |

`compare` reports final minus opening and reference minus final for each indicator. In the pit 480 of 600 marked plants survive in 2031 and 300 in 2033: 80% then 50% of the original cohort. Exclude natural recruits and replacement planting. Missing observations remain unknown; survival is inapplicable without planting. A decline between surveys does not identify its cause.

The intact reference gives a benchmark, not a no-action forecast. These sites differ at the outset. A `recovery-trial` would need comparable treatment and untreated plots, repeated measurements and independent review to estimate treatment effects. Evaluate [carbon stocks](land.py) separately. [Restoration priorities](https://doi.org/10.1038/s41586-020-2784-9) depend on the objective; [CBD Target 2](https://www.cbd.int/gbf/targets/2) concerns effective restoration, not hectares already recovered or simply planted.

### 4D.9l · Conservation collections and species recovery decisions

[E4](../missing/ecosystems.md#e4--conservation-collections-and-species-recovery-decisions) adds `collection-care`, `curators`, `collection-evidence` and `assisted-relocation` under `earth.` and 16 relationships. [Conservation model](conservation.py) · [11 tests](test_conservation.py) · [Which collection survives?](../SCENARIOS.md#which-collection-survives)

`curate` takes one species, a list of target source populations and priority-ordered holdings. Each requires permission, a local collection, curator time and annual funding. Ordinary seed storage is unavailable for unsuitable species; living collections remain an option. Untested and failed holdings still cost money to maintain but neither confirms viable representation. Copies exposed to the same failure count as a single location for backup purposes. Distinct origins are a coverage measure, not an estimate of genetic diversity within or between populations.

**Worked choice.** Each holding costs ten units and one curator day. With 30 units and three days, support north, south and island material in one valley, or replace the island holding with a second north holding in the uplands. The first choice represents three origins with no independent backup. The second represents two, one backed up. The island material is a living collection. Losing funding means coverage is unconfirmed this season, not that the material has necessarily died.

`decide` distinguishes declining a move, deferring it and eligibility for a reviewed proposal. It checks regional species and independent review, a recipient-site baseline, positive findings for both communities, ecological clearance and follow-up funding. Eligibility does not perform a release. Supply wild observations separately via [E2 censuses](connectivity.py): a population can be present with zero observed recruits in one round and unknown recruitment in the next. Neither a collection nor that record establishes self-sustaining recovery. See [Centauri Genetics](../retrospective/centauri-genetics.md).

### 4D.9m · River reconnection and wetland recovery

[E5](../missing/ecosystems.md#e5--river-reconnection-and-wetland-recovery) adds `hydrology-team`, `river-crew`, `wetland-review` and `wetland-evidence` and 16 relationships. [Wetland model](wetlands.py) · [11 tests](test_wetlands.py) · [What does the barrier do?](../SCENARIOS.md#what-does-the-barrier-do)

`choose` screens one priority against an all-in budget including monitoring. Protection needs an intact upstream site; pollution control needs an identified problem. For reconnection this scenario requires landholder agreement, reserved land, hydrology expertise, a civil crew, demonstrated passage need and verified pollution control. An unreviewed barrier is not a cleared one: resolve generation, water supply, flood protection and peat implications before proceeding. These conservative start rules are scenario assumptions, not universal engineering requirements.

`compare` repeats the same 90-day season in successive years. Use separate series for different seasons. The invented records below use equal survey areas and 100 kg incoming nitrogen per window. Net retention is input minus output; it may reflect temporary storage and can be negative. Track [peat carbon and methane](land.py) independently.

| Window | Inundated days | Native share | Net nitrogen retained | Downstream peak depth |
|---|---:|---:|---:|---:|
| Degraded, 2030 | 10 | 20% | 5 kg | 0.6 m |
| 2031 | 40 | 30% | 10 kg | 0.5 m |
| 2032 | 35 | 50% | 20 kg | 0.4 m |
| Intact reference, 2032 | 30 | 80% | 35 kg | 0.3 m |

Final native share gains 30 percentage points yet remains 30 below reference. The five extra inundated days are not automatically beneficial. Missing reference data in 2031 leave that gap unknown without erasing change since 2030. Supply a matched peak or replace it with [A7 `exposure`](flood.py) at the same downstream location. Compare [gains relative to degradation](https://doi.org/10.1126/science.1172460) with [deficits relative to intact sites](https://doi.org/10.1371/journal.pbio.1001247); neither comparison alone establishes the effect of construction.

### 4D.9n · Living shorelines and coastal migration space

[E6](../missing/ecosystems.md#e6--living-shorelines-and-coastal-migration-space) adds `shore-crew`, `shoreline-care` and `shoreline-evidence` and 14 relationships. [Shoreline model](shoreline.py) · [11 tests including linked fishing access](test_shoreline.py) · [Room for the marsh](../SCENARIOS.md#room-for-the-marsh)

`compare` replays two portfolios under the same [A8 tide and relative sea level](coast.py). A reserved strip is usable landward space after development and walls. Restoration needs a shore crew and local level evidence. Check salinity and ordinary wave exposure as well as the tidal elevation band. Existing established cover counts immediately; restored cover counts only to the common width observed on the same strip in two successive suitable surveys. This is an illustrative confirmation rule, not a universal establishment time.

**Transect.** The original tidal band is 20 cm on a uniform 1 cm/m slope. Sea rises 8 cm and land subsides 2 cm. Four cm of accretion less 2 cm erosion leaves an 8 cm relative elevation deficit. The band moves 8 m inland. With no reserved space only 12 m of the original 20 m width remains available; reserving 8 m retains room for all 20 m. Observations of 12 then 16 m of new cover confirm 12 m, not 20.

**Storm.** Use 100 cm storm tide, 10 cm relative rise and a 20 cm wave. The bare site at 100 cm has 30 cm exceedance. In the hybrid, the example allows 1 cm of wave loss per established metre, capped at the wave component. With a closed crest at 115 cm, exceedance is `100 + 10 + 8 − 115 = 3 cm`. A failed closure leaves 18 cm. Calculate each whole option once. This is a static proxy, not routed flooding. Neighbouring setup and fishing access are supplied separately: depth next door increases from 10 to 16 cm and access falls from 100 to 85 days. [Existing mangrove protection](https://doi.org/10.1038/s41598-020-61136-6) does not justify immediate credit for planting.

### 4D.9o · Fisheries recovery and marine protection

[E7](../missing/ecosystems.md#e7--fisheries-recovery-and-marine-protection) adds `stock-assessment`, `fishery-patrol`, `harvest-rules` and `fishery-evidence` and 12 relationships. [Fishery model](fisheries.py) · [10 tests](test_fisheries.py) · [Where did the boats go?](../SCENARIOS.md#where-did-the-boats-go)

`closure` represents a small fishing household. A council, regional stock evidence, patrol capability and fisher agreement are needed. One patrol day covers one nursery boat-day in this exercise. Uncovered effort remains; covered effort takes funded work first and otherwise shifts outside. Nursery days plus outside days plus days retired from fishing must equal the opening effort. This accounting does not assume identical ecological pressure per boat-day on different grounds.

| Four nursery days and six outside | Shift effort | Fund four alternative work days |
|---|---:|---:|
| Remaining nursery / outside days | 0 / 10 | 0 / 6 |
| Observed catch / kg per boat-day | 20 kg / 2 | 12 kg / 2 |
| Work earnings / total earnings | 0 / 20 | 12 / 24 |
| Local fish after 4 kg exports | 16 kg | 8 kg |
| Adequate household diet days out of ten | 6 | 8 |

`observe` uses supplied landings and independent stock samples. Net fishing proceeds are one unit/kg; alternative work pays three/day. [F12 `access`](food.py) allocates a basket costing three units with one fish and one grain portion. The example maps one kg to one household fish portion and starts with ten grain portions and no cash. Income and available food can bind separately. Zero effort leaves catch per unit effort undefined. Check spawning biomass and age shares even when catch rates match. [Recovery evidence](https://doi.org/10.1038/s41586-020-2146-7) is not a local timetable.

**Linked E6–E7 season.** For one boat using one landing, supply `access_days` once for both grounds. With ten nursery and 80 outside days, shifting all ten fits the original 100 days but fails at 85. Five funded alternative days at three units each reduce fishing to 85 days. The [linked test](test_shoreline.py) gives identical results for the hybrid output and a standalone 85-day input. This longer season is separate from the ten-day food example.

### 4D.9p · Reef resilience and marine heat monitoring

[E8](../missing/ecosystems.md#e8--reef-resilience-and-marine-heat-monitoring) adds `catchment-agreement`, `reef-team`, `reef-care` and `reef-evidence` and 16 relationships. [Reef model](reef.py) · [10 tests](test_reef.py) · [Has the reef returned?](../SCENARIOS.md#has-the-reef-returned)

`maintain` allocates one season of field work in proposal order. Check catchment cooperation and site baseline at entry; reserve team days, funds and any limited trial footprint each season. With 70 units and three team days the board can either protect a refuge for 30 or reduce bay runoff for 40, since each takes three days. A trial costing 60 and requiring 12 m² cannot proceed with only 10 m² available.

`compare` takes a common opening survey and matched rounds. Both plots share observed heat events, peak temperature and pH. Local work does not alter these inputs. Keep missed visits explicit; a missing pre-event survey cannot be replaced with an older observation. The following invented managed-site observations illustrate [assemblage change after warming](https://doi.org/10.1038/s41586-018-0041-2).

| Round | Cover | Dominant form | Recruits/m² | Relief | Fish species | Real fishing income | Turbidity |
|---|---:|---|---:|---:|---:|---:|---:|
| Opening | 60% | Branching | 8 | 45 cm | 30 | 1,000 | 6 NTU |
| 2031 heat | 32% | Mixed | 2 | 40 cm | 26 | 900 | 3 NTU |
| 2032 | 44% | Mixed | 5 | 36 cm | 25 | 910 | 2 NTU |
| 2033 heat | 20% | Massive | 1 | 28 cm | 18 | 700 | 2 NTU |
| 2038 | 60% | Massive | 4 | 22 cm | 19 | 760 | 2 NTU |

The last check before the second event was still below opening cover. By 2038 the managed plot has 18 percentage points more cover than the comparison plot (42%), yet fishing income is 20 units lower than on that plot. Neither difference alone establishes causation. A separate assessment finds the historic community infeasible within the planning horizon. That finding is not inferred from cover or a single heat threshold.

**4D.9 closeout.** E1–E8 add 31 definitions, 129 relationships and 91 tests since A10. The catalogue now contains 588 definitions, 1,111 provenance citations and 946 relationships touching 538 definitions. All E-sourced definitions participate. Run the eight ecosystem fixtures from `earth/`:

```sh
../.venv/Scripts/python.exe -m unittest test_habitat test_connectivity test_restoration test_conservation test_wetlands test_shoreline test_fisheries test_reef
```

### 4D.10a · Field reporting and usable warning time

[4C.6](#4c6--computing-communications-fundamental-science-and-space) starts with `InfNet` and `PlaNets`. Four additions (`field-telemetry`, `manual-reporting`, `exchange-audit`, `exchange-evidence` under `earth.`) and 13 relationships bring the catalogue to 592 definitions, 1,117 provenance citations and 959 relationships touching 543 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_reporting.py -v` for the [11 tests](test_reporting.py).

[Reporting](reporting.py) connects an existing upstream gauge, not a second instrument. `relay` replays one reading against a common closure time. Supply one copy per channel, each with its transmission delay (`None` for outage). Check the actual route at the site and regional sharing rights for cross-border transfers, even by phone. Match gauge, timestamp, centimetres, local zero (datum), quality flag and maximum age at receipt. Reject mismatched units rather than guessing a conversion. Simultaneous conflicting first readings require review. Later copies cannot advance or retract a warning already issued.

**[One more trip](../SCENARIOS.md#one-more-trip).** The scenario supplies a local forecast probability of 0.6 conditional on the reading being accepted. The model does not derive flood probability from gauge height. The earliest usable copy yields at most one forecast for [A1](alerts.py), replacing a supplied forecast. A1 applies a 0.5 threshold and five minutes of radio outreach. Its district notice time becomes [A2](evacuation.py) lead time; mobilisation is charged only in A2. All times and thresholds are illustrative, not emergency guidance.

| Minutes before closure | Manual | Telemetry |
|---|---:|---:|
| Observation | 240 | 240 |
| Receipt after 40 or 10 minutes | 200 | 230 |
| Forecast after 15 minutes of interpretation | 185 | 215 |
| Residents notified | 180 | 210 |
| Available after 30 minutes of mobilisation | 150 | 180 |
| Complete 30-minute cycles | 5 | 6 |
| Residents still exposed | 80 | 0 |

Four vehicles each carry 20 residents including up to four requiring support. Of 480 residents, 80 need support. A fast copy with the wrong datum falls back to the valid manual report; a missing local broadcast leaves everyone unreached. With only 50 supported places at the shelter, 30 people remain exposed even with six cycles. The exercise tests information delivery, not a change in river behaviour or an increase in transport capacity.

### 4D.10b · Shared Earth observations and instrument continuity

[Orbital Spaceflight](../retrospective/orbital-spaceflight.md), `SingMec` and `AlphCen` inform the [observatory model](observatory.py). Three new definitions (`archive-custody`, `instrument-comparison`, `coverage-review` under `earth.`) and 14 relationships bring the catalogue to 595 definitions, 1,123 provenance citations and 973 relationships touching 546 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_observatory.py -v` for the [12 tests](test_observatory.py).

**[Did the drought ease?](../SCENARIOS.md#did-the-drought-ease)** `handover` funds contracts in priority order. Shared access needs regional data-sharing terms; a purchased subscription can supply the same observations without that compact. Both require satellite access, neither a launch industry. In this scenario the original provider withdraws after March. Transfer of records and calibration history requires archive capacity and costs 10 units, overlapping missions cost 20 and renewal of the incoming service costs 30. A skipped or unaffordable contract spends nothing. The review is retrospective: loss of custody prevents later use of earlier records, not decisions already taken.

| Storage change from opening, mm water equivalent | Jan | Feb | Mar | Apr | May | Jun |
|---|---:|---:|---:|---:|---:|---:|
| Outgoing A | 0 | −4 | −8 | — | — | — |
| Incoming B | — | +4 | 0 | −4 | −8 | −12 |
| Comparable series with all three contracts | 0 | −4 | −8 | −12 | −16 | −20 |

`review` matches distinct sources by region, reference, unit, first month and monthly grid. Set `switch=3` for April. Use only earlier pairs: B minus A is +8 mm twice. The example accepts a constant offset with at least two pairs and a range of differences no greater than 1 mm. Subtract the mean offset from B. Without overlap, renewed raw readings remain visible but cannot extend A's series. With overlap but no renewal, the correction is known but no later data arrive. No interpolation or fitting to future readings. These thresholds illustrate a decision, not a satellite calibration standard; real comparisons need uncertainty, drift and seasonal checks. See the [Landsat calibration review](https://doi.org/10.1016/j.rse.2011.06.026).

**Field check.** The exercise assumes independently derived regional groundwater storage anomalies, not raw satellite total water storage or point well heights. Other water components and spatial scaling must already be resolved. An absolute difference above 2 mm flags a dispute. Keep both values. A missing field estimate leaves the comparable value unchecked; a missing remote observation stays missing even with field coverage. Only a matched, undisputed pair yields a confirmed value. For coastal use, compare like-for-like land motion in a separate series, not against these water anomalies.

**Linked replay.** Substitute [W1's closing aquifer balance](water.py) for the final synthetic field estimate in a controlled test, not as independent observational proof. A decline from 100 to 80 million m³ over 1,000 km² is −20 mm. Supplying that value or deriving it from the same water balance gives identical results. Neither access nor withdrawal of the provider changes the water balance. A change in pumping would require a separate decision.

### 4D.10c · Forecasting, machine learning and decision quality

[Pre-Sentient Algorithms](../retrospective/pre-sentient-algorithms.md) links forecast evaluation to preparedness. `earth.forecast-archive`, `earth.forecast-replay` and 11 relationships bring the catalogue to 597 definitions, 1,127 provenance citations and 984 relationships touching 549 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_forecasting.py -v` for the [13 tests](test_forecasting.py).

**[Which warning would you buy?](../SCENARIOS.md#which-warning-would-you-buy)** [Forecasting](forecasting.py) replays supplied probabilities, not trained models. Use a distinct method/version label and one `Run` per ordered case ID. Each case fixes the input snapshot, district, evaluation period, population and verified outcome. Only the delivery delays, probabilities and metered electricity vary. The caller must verify archived input provenance and exclude hindsight; the replay cannot audit training data. The [reporting link](reporting.py) can replace a fixed input-ready time. Count subsequent processing only once.

| Case in decision order | Event | Physical | Learned | Equal blend |
|---|---|---:|---:|---:|
| Early, hills | No | .40 | .10 | .25 |
| Early, valley | Yes | .60 | .90 | .75 |
| Later, valley | No | .40 | .10 | .25 |
| Later, hills | Yes | .60 | .40 | .50 |

Inputs arrive 150 minutes before each deadline. The physical service takes 30 minutes and 6 kWh; the learned service takes 60 minutes and 2 kWh. These invented end-to-end costs are not properties of either algorithm class. `blend` runs both in parallel and waits for both with no extra overhead. Trigger at probability ≥ .50. [A1](alerts.py) starts approval (20 minutes) and radio outreach (10) together. Delivery takes another 20 and residents need 60 to act. A warning needs at least 100 minutes of lead. Ten residents per case can each receive ten units. Reset the 200-unit opening fund **between methods**, never between cases or districts.

| Alternative | Brier score | Electricity | Warning lead when triggered | Missed events | Spent | Timely assistance on event cases |
|---|---:|---:|---:|---:|---:|---:|
| Physical | .1600 | 24 kWh | 120 min | 0 | 200 | 20 of 20 |
| Learned | .0975 | 8 kWh | 90 min | 1 | 100 | 0 of 20 |
| Blend | .109375 | 32 kWh | 90 min | 0 | 200 | 0 of 20 |

The Brier score is the mean squared difference between probability and outcome (0 or 1); lower is better. Score only cases with an output from every method by the event deadline. Disclose the denominator, failed and expired runs; no common cases means no score. Count energy and service outcomes on **all** cases. Report person-events, not unique people or lives saved. Late payments still spend money. A missed event means no trigger, distinct from unreachable residents or unmet need after a trigger.

The learned score is .01 in the valley but .185 in the hills versus .16 for the physical method in each district. Slice by period too, but four invented cases cannot establish climate-related degradation, calibration or general model superiority. [GraphCast's benchmark](https://doi.org/10.1126/science.adi2336) is not a disaster detection rate. Compare archived versions on larger independent windows before changing policy.

### 4D.10d · Public information and accessible digital assistance

[Digital Sentience](../retrospective/digital-sentience.md) becomes a test of service delivery. `earth.service-record`, `earth.help-desk`, `earth.guidance-review` and `earth.guidance-evidence` add four definitions and 14 relationships, bringing the catalogue to 601 definitions, 1,133 provenance citations and 998 relationships touching 555 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_guidance.py -v` for the [13 tests](test_guidance.py).

**[The library is closed](../SCENARIOS.md#the-library-is-closed).** [Guidance](guidance.py) replays supplied answers about a single refuge window. `advise` knows only channel listings, languages, check times and request preferences, not the real destination. The digital channel represents the output of a service, not a running language model. An uncertain digital response is withheld. Try the next accessible channel; if none works, report the unresolved request. The optional age rule checks freshness at answer time. A newly checked listing can still be wrong after a sudden closure. Skipped options are logged; each person receives at most one answer.

**Illustrative fixture.** All five residents ask at 17:20. A and B use English digital guidance or the phone. C uses Spanish digital guidance, a translated notice or the phone. D uses the notice or phone; E uses only the phone. The bilingual digital listing last checked at 16:50 points to the closed library. A Spanish notice checked at 17:15 and bilingual phone desk checked at 17:20 point to the hall. Digital and posted answers are immediate. One adviser takes eight minutes per call in request order until 17:44. The accepted record age is at most 25 minutes unless explicitly replaying unchecked guidance.

| Alternative | Answered | Wrong destination | Adviser minutes | Attended | Unsafe person-hours |
|---|---:|---:|---:|---:|---:|
| Unchecked digital only | 3 | 3 | 0 | 0 | 10 |
| Translated notice only | 2 | 0 | 0 | 2 | 6 |
| Phone only | 3 | 0 | 24 | 2 | 6 |
| All channels, reject stale listing | 5 | 0 | 24 | 4 | 2 |
| All channels, digital listing corrected at 17:20 | 5 | 0 | 8 | 5 | 0 |

**From answers to visits.** `evaluate` compares directions with the actual alternative, replaces the supplied contact flags and removes journeys departing before the answer. [A3](heat.py) and [transport](access.py) then allocate the same five staffed places and five seats each way, including entrance and return access. The 17:40 bus serves an 18:00–20:00 window. In the fourth plan A and B occupy the adviser until 17:36. E gets the right address at 17:44, four minutes too late. In the last plan E gets it at 17:28. The linked result then equals a supplied all-reached replay. Reducing capacity or removing step-free access still blocks visits.

The table assumes two hours of assessed home risk and a continuously cooled hall. A missed visit uses the home-risk profile; the model does not simulate travel to a wrong address, heat illness or harm during a delay. Attendance is a feasible booked visit under these assumptions, not independent confirmation of arrival. Language and channel counts use the final answer only, with unanswered requests grouped separately.

### 4D.10e · Predictive maintenance and asset diagnostics

[Self-Aware Machines](../retrospective/self-aware-machines.md) becomes a utility dispatch decision. `earth.asset-register`, `earth.condition-monitoring` and `earth.maintenance-evidence` add three definitions and 14 relationships, bringing the catalogue to 604 definitions, 1,136 provenance citations and 1,012 relationships touching 560 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_maintenance.py -v` for the [14 tests](test_maintenance.py).

**[One crew, two alarms](../SCENARIOS.md#one-crew-two-alarms).** [Maintenance](maintenance.py) replays a single 12-hour shift. Three pumps serve disjoint groups of 10 (A), 100 (B) and 40 (C) households with no storage or backup in the base case. A stays healthy. B has a detectable fault at hour 0 and would break down at hour 1. C develops a detectable defect at hour 3 and would break down at hour 8. The dispatcher sees calls and breakdowns, not future faults. Condition thresholds and predictive model outputs are supplied as call times, not calculated from the hidden history.

One qualified crew starts at hour 0 with two compatible seals. Visits take the pump offline for two hours, including any preventive work. Inspection at arrival with a detectable fault and a spare isolates the unit before breakdown. An early clear inspection does not prevent a later fault. Finding a fault without a spare does not fix it. Emergency repair takes four hours. A breakdown takes precedence over a queued visit, but never interrupts a job in progress. Choose the oldest feasible emergency, otherwise the oldest due visit. Pump order A, B, C breaks ties. A sensor that reports no alarm is distinct from missing coverage.

| Strategy | Planned calls (pump:hour) | Crew hours | Emergency repairs | Household-hours without service | Shift cost |
|---|---|---:|---:|---:|---:|
| Reactive | None | 8 | 2 | 560 | 70 |
| Scheduled | B:0, C:2 | 8 | 1 | 440 | 70 |
| Condition-based | B:0, C:4 | 4 | 0 | 280 | 60 |
| Predictive | A:0, B:0, C:4 | 8 | 1 | 600 | 90 |

**Why a warning can fail.** The predictive plan detects both faults before failure. A false callout shuts A for hours 0–2. B fails at 1, waits until 2, then remains offline until 6. C is serviced from 6 to 8. Lost service is `10 × 2 + 100 × 5 + 40 × 2 = 600` household-hours. Prioritising B at the tie gives B, A and C two hours offline each: 300 household-hours with exactly the same alerts. A missed detection means no advance call; a warned breakdown can instead indicate a crew or inventory constraint.

Illustrative costs are five units per crew-hour inside the window and 15 per seal committed, plus allocated monitoring overhead of ten for condition-based or 20 for predictive service. Include sensor upkeep and replacement in that allowance. These are not lifetime costs or estimates of real diagnostic performance. Work extending beyond the window keeps its future completion time and is unresolved at the cutoff. The replay allows one defect and one advance call per pump; it is not a multi-year failure model.

**Linked play.** Use one crew and spare ledger, not parallel preventive and emergency allocations. `service` sends hourly equipment availability to [A10 `continuity`](recovery.py) to test complete service routes and interruption tolerances. A standby pump helps only while its own dependencies work. For a separate [W4 pressure check](water_services.py), B alone sustains pressure: at 10 m³/h demand, five failed pressure checks leave 50 m³ of demand without verified service, not necessarily 50 m³ of missing flow. The same supplied pressure trace produces the same result.

### 4D.10f · Computing efficiency, accelerators and rebound effects

[Optical Computers](../retrospective/optical-computers.md) separates signal transmission from arithmetic. `earth.workload-spec`, `earth.hardware-supply`, `earth.compute-capacity` and `earth.workload-audit` add four definitions and 14 relationships. The catalogue now has 608 definitions, 1,142 provenance citations and 1,026 relationships touching 566 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_computing.py -v` for the [13 tests](test_computing.py).

**[Where did the savings go?](../SCENARIOS.md#where-did-the-savings-go)** [Computing](computing.py) compares candidate configurations over one common period. The benchmark needs a declared workload and site capacity. An upgrade also needs measured trial evidence and a compatible supplier. Retention needs neither purchase gate. Photonics is optional: [experimental accelerators](https://doi.org/10.1038/s41586-025-08786-6) do not establish a general system advantage. All numbers below are invented.

`meter` takes one measurement per task ID. Active processing, data transfer including conversion, and cooling are disjoint. Allocate the period's idle kWh once across **all** attempts. Divide the full meter total by the number of results meeting the quality floor and deadline; no acceptable results means undefined intensity. Failed, late and low-quality attempts still consume electricity and water. Here every forecast meets the same 0.90 quality floor and 50-minute deadline. Quality is an externally validated higher-is-better score, not the probability of an event or the Brier score.

| Configuration | Accepted | Processing + transfer + cooling (kWh/attempt) | Idle kWh/period | Minutes | Total kWh | Direct water consumed |
|---|---:|---|---:|---:|---:|---:|
| Retain | 100 | 6 + 1 + 2 | 100 | 50 | 1,000 | 2.0 m³ |
| Efficient electronics | 100 | 3 + 1 + 1 | 100 | 30 | 600 | 1.0 m³ |
| Specialised accelerator | 100 | 1 + 4 + 1 | 100 | 20 | 700 | 1.0 m³ |
| Efficient, more powered equipment | 180 | 3 + 1 + 1 | 180 | 30 | 1,080 | 1.8 m³ |
| Efficient, use existing headroom | 180 | 3 + 1 + 1 | 100 | 30 | 1,000 | 1.8 m³ |

**Fixed versus expanded service.** `rebound` checks matching initial task IDs, accepted sets and criteria, then requires the expanded configuration to retain those outputs on the same technology. The caller must keep input difficulty, location and accounting interval comparable. Fixed savings are 400 kWh. Extra demand uses 480 kWh in the first expansion: 480 / 400 = 120% of savings taken back, leaving a net increase of 80 kWh. With unchanged idle use, the extra 400 kWh takes back exactly 100%. No positive fixed saving means no ratio. The model measures a conditional comparison, not whether lower cost caused the extra demand.

**Procurement boundary.** At 0.2 monetary units/kWh, retention costs 200. Efficient electronics costs 120 plus 60 purchase and 10 early retirement = 190. At 0.4 kg CO₂e/kWh, electricity emissions fall from 400 to 240 kg. Add 190 kg manufacturing and 10 kg retirement once: 440 kg in the acquisition period, versus 400 for retention. Prior manufacturing is sunk. Do not repeat the upgrade charge in later periods or post these allocated emissions again as direct sources in the [C5 inventory](emissions.py). These are not lifetime estimates.

**Constraints and linked replay.** Supply remaining electricity and consumptive cooling water allowances, not peak power or gross water circulation. A blocked plan reports full requirements and cannot enter the rebound comparison or forecast replay. No automatic curtailment or hourly dispatch is inferred. `forecasts` replaces [4D.10c](forecasting.py) run energy and delay, preserving failed attempts. The procurement deadline is not the emergency trigger. Compare timely assistance separately: running more forecasts is not evidence of a better decision.

### 4D.10g · Quantum sensing and experimental computing

[Quantum Machinery](../retrospective/quantum-machinery.md) becomes two independent trials in [quantum.py](quantum.py). `earth.geophysical-survey`, `earth.void-inspection` and `earth.simulation-evidence` add three definitions alongside 14 relationships: 611 definitions, 1,145 provenance citations and 1,040 relationships touching 572 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_quantum.py -v` for the [14 tests](test_quantum.py). All observations and prices in [Which quantum project should we fund?](../SCENARIOS.md#which-quantum-project-should-we-fund) are illustrative.

**Streets.** A [field demonstration](https://doi.org/10.1038/s41586-021-04315-3) shows that gravity measurements can reveal subsurface features. Different density distributions can explain an anomaly. The city needs local records and survey capability; only physical inspection confirms a hazard. `surveys` freezes both queues before scoring them. Each alternative gets four slots and 110 credits. Surveying closes no roads here; each dig costs 25 and adds two street-days, summed even if concurrent.

| Survey | Queue | Survey cost | Confirmed | Clear digs | Total cost | Street-days |
|---|---|---:|---|---|---:|---:|
| Conventional | A B C E | 10 | B E | A C | 110 | 8 |
| With gravity | B E D | 30 | B E | D | 105 | 6 |

The city still has unresolved streets: for the assisted route, A, C and F. A later independent audit of A–F finds no additional hazards here. Its supplied findings are outside the dispatch budget. Keep `audit_missed` and `audit_unknown` hidden until review. Unknown results remain unresolved even after a paid dig. Neither route repairs streets or locates leaks automatically.

**Materials.** A [sampling benchmark](https://doi.org/10.1038/s41586-019-1666-5) or [error-corrected memory](https://doi.org/10.1038/s41586-024-08449-y) does not establish an industrial advantage. Predeclare the strongest practical comparator, materials X and Y, reference scores, minimum quality 0.95 and a 50-minute deadline per material. `benchmark` needs a regional workload specification and site computing capacity, not a street survey. Supply end-to-end attempts including classical preparation and conversion. Retries are sequential per material; only the last submission is graded. The [4D.10f meter](computing.py) owns all electricity and water accounting.

| Method | Attempts | Processing + transfer + cooling per attempt (kWh) | Idle kWh | Total kWh | Water m³ | Minutes X / Y | Staff hours | Operating cost |
|---|---:|---|---:|---:|---:|---|---:|---:|
| Conventional | 2 | 6 + 1 + 2 | 2 | 20 | 0.200 | 40 / 40 | 1 | 30 |
| Experimental | 3 | 2 + 2 + 3 | 3 | 24 | 0.375 | 50 / 25 | 2 | 52 |

X fails once on the experimental system. Both final pairs meet the threshold. At 0.5 credits/kWh and 20/hour, the experimental service costs 22 more despite faster individual attempts. Water is capped, not priced. `cost_saving` is undefined if either proposal is blocked or either pair incomplete. Blocked plans report requirements, not deliveries. A positive operating saving would still require separate procurement analysis and factory validation before claiming a production gain.

### 4D.10h · Fundamental science and long-term research

[Superstring Theory](../retrospective/superstring-theory.md) is an analogy, not a climate prerequisite. [Maldacena's correspondence](https://arxiv.org/abs/hep-th/9711200) illustrates how a mathematical result can be useful within particular assumptions without establishing that they describe our universe. A [null cosmic-string search](https://doi.org/10.1103/PhysRevLett.126.241102) constrains particular models, not the whole theoretical framework. Neither gives a delivery date for hardware.

`earth.research-host`, `earth.research-record`, `earth.method-check` and `earth.modelling-support` add four definitions and nine relationships. Totals: 615 definitions, 1,149 provenance citations and 1,049 relationships touching 578 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_research.py -v` for the [13 tests](test_research.py).

**[Who stays through the flood year?](../SCENARIOS.md#who-stays-through-the-flood-year)** [research.py](research.py) compares annual renewals for a single intake. All amounts and durations are scenario assumptions. Four credits buy two fellowships, four additional flood modelling slots or a mix. A separately funded office handles one request per year. Five requests arrive in year one, one in year two. Renew all remaining fellows in year two and commission no extra slots that year.

| Year one | Urgent requests served / expired | Fellows retained | Students eligible after year two | Two-year discretionary spend |
|---|---|---:|---:|---:|
| Protect both fellowships | 1 / 4 | 2 | 2 | 8 |
| Renew one and buy two slots | 3 / 2 | 1 | 1 | 6 |
| Buy four slots | 5 / 0 | 0 | 0 | 4 |

All three serve the new request in year two. Unused annual funds do not roll over. Expired requests cannot be rescued next year. `renew` fills the supplied priority order; use either background or simulated base capacity, excluding slots purchased here. Extra slots are paid for even if unused. A host is required only to retain fellows. An infeasible allocation yields blockers, not partial service.

Pass the returned `cohort` to the next year. One supervisor represents one placement. The common tenure works because there is no new intake; a lapse ends the placement, not the person's career. Supply `passed` by supervisor ID only after two consecutive funded years. Sum annual `completed` events, not the graduate markers for current staff. Time alone never guarantees a pass.

**Separate evidence review.** A fellowship can close with a record and no method. `review` can also use a prior archive without current funding. Supply versioned method IDs, distinct author and reviewer teams, tested domain and independent verdict. Independence beyond distinct IDs must be checked by the scenario. Only reported use by another team in the verified domain counts; repeated uses count once per method. Neither a citation nor an unsuccessful check earns reuse credit. A verified method may enter a [forecast replay](forecasting.py) or [materials benchmark](quantum.py); it confers no automatic improvement, avoided emissions or production. Those trials remain available without it.

### 4D.10i · Space infrastructure and frontier energy research

[Orbital Spaceflight](../retrospective/orbital-spaceflight.md) and [Advanced Spaceflight](../retrospective/advanced-spaceflight.md) close [4C.6](#4c6--computing-communications-fundamental-science-and-space). Five additions (`grid-need`, `lifecycle-estimate`, `orbital-stewardship`, `orbital-service-audit`, `orbital-service-record` under `earth.`) and ten relationships bring the catalogue to 620 definitions, 1,155 provenance links and 1,059 relationships touching 585 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_frontier.py -v` for the [14 tests](test_frontier.py).

**Which service survived?** [frontier.py](frontier.py) accepts required, primary and fallback service sets by period. Supply only services that met local accuracy, access and timing requirements. An empty set means no service; an omitted period is invalid. A working navigation fix and a backup radio link still leave an observation gap. Credit each need once. Supply availability from a record or an operator, not both. Continue to use [observatory.py](observatory.py) for calibration and [reporting.py](reporting.py) for warning delays. No launch industry or power study is required.

**[Power by the deadline](../SCENARIOS.md#power-by-the-deadline).** [NASA's 2024 study](https://www.nasa.gov/organizations/otps/space-based-solar-power-report/) found both conceptual orbital systems more expensive than terrestrial alternatives under its assumptions. The following numbers are invented, not NASA estimates. The feasibility study requires a regional grid need, lifecycle estimates and independent review. The two bids serve the same bus, one MW for four consecutive hours. This is a compressed stress test, not a construction forecast, lifetime levelised cost or probabilistic reliability assessment.

| Hour | Terrestrial source MW | Battery change MWh | Orbital source MW after delay | Orbital backup MWh |
|---|---:|---:|---:|---:|
| 1 | 2.5 | +1 | 0 (construction) | 1 |
| 2 | 0 | −1 | 2 | 0 |
| 3 | 2.5 | +1 | 0 (outage) | 1 |
| 4 | 0 | −1 | 2 | 0 |

`study` takes aligned kW profiles; delay suppresses early output without moving later weather or outages. Terrestrial transfer delivers 90%. Each solar hour supplies 1 MWh directly and charges an initially empty 1 MWh [battery](storage.py) at 1.25 MW with 80% round-trip efficiency and 1 MW discharge. Orbital delivery retains 50% after conversion and transmission. Neither surplus nor closing inventory counts as delivered. Both portfolios assume clean primary sources. The clean service forgone during orbital construction is the terrestrial delivery in hour one (1 MWh), not the later outage or an extra emissions debit.

| Four-hour allocation | Terrestrial | Orbital |
|---|---:|---:|
| Base cost + separate orbital provision + backup | 240 + 0 + 0 | 200 + 40 + 160 |
| Base kg CO₂e + backup | 120 + 0 | 100 + 800 |
| Delivered MWh | 4 | 4 |
| Credits / delivered MWh | 60 | 100 |
| kg CO₂e / delivered MWh | 30 | 225 |

Supply comparable allocated costs and emissions including construction, launch where applicable, operations, storage, networks, fixed backup costs and retirement. Exclude the separately priced orbital provision from base cost. [Launch and reentry effects](https://doi.org/10.1029/2021EF002612) depend on assumptions; CO₂e alone does not capture all atmospheric impacts. Dispatch at most 1 MW of firm backup after storage at 80 credits and 400 kg CO₂e per MWh. Replace this allowance with residual availability from a simulated system if connected; never sell the same reserve twice.

Both bids must cover every hour. A shortage in either, missing debris mitigation or unfunded disposal withholds the comparative premium, not the diagnostic evidence. With no delay or outage, 3 MW orbital source each hour and base cost 160, the orbital bid instead costs 50/MWh including provision; 2 MWh are curtailed. Ask which assumptions warrant further investigation. The study creates evidence only: no installed power, launch permission, solar intervention, sea-level change or veto over terrestrial deployment.

### 4D.11a · Carbon charges and household dividends

[4C.7](#4c7--economics-institutions-and-political-philosophy) starts with [P1](../missing/policy-finance.md#p1--carbon-charges-and-revenue-recycling) and household access from P8–P9. Four additions (`fiscal-office`, `levy-ledger`, `payment-access`, `return-ledger` under `earth.`) and 12 relationships bring the catalogue to 624 definitions, 1,162 provenance links and 1,071 relationships touching 593 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_levy.py -v` for the [13 tests](test_levy.py).

**[One levy, two promises](../SCENARIOS.md#one-levy-two-promises).** [levy.py](levy.py) reproduces the [100-home decision](../missing/institutions.md#worked-decision--can-one-carbon-charge-pay-for-two-promises). It isolates the first year of an invented programme at unchanged safe heating service. [Empirical pricing evaluations](https://doi.org/10.1038/s41467-024-48512-w) do not supply a universal annual reduction multiplier. Here only completed work changes heating CO₂.

1. Supply one home record per ID, one ordered offer per applicant and one crew limit. Use scenario slots or residual installer capacity, not both. Skip orders without work authority or cash for the contribution. Each eligible slot means completed work in this fixture. A future dividend cannot finance the upfront share.
2. Require a charge, inventory evidence, fiscal office and appeals. Substitute post-work tonnes for selected homes. Apply coverage after exemptions, then rate and collection fraction. Unpaid assessments remain arrears, not receipts. The regional inventory is the evidence boundary, not a second quantity to add.
3. Pay grants once and divide the remainder equally, or specify a fixed dividend. Require payment access. A failed individual delivery reserves that entitlement, not a bonus for reachable neighbours. `outside_limit` is separately authorised funding; draw only the shortfall. A blocked package reports no completed work or payments. Annual settlement assumes grant bridging is available; it does not model in-year borrowing.

| Package at 50 credits/t | Heating t CO₂ | Receipts | Grants | Dividend/home | Outside draw | Net resource cost |
|---|---:|---:|---:|---:|---:|---:|
| Charge only | 400 | 20,000 | 0 | 200 | 0 | 0 |
| 20 retrofits, residual return | 300 | 15,000 | 12,000 | 30 | 0 | 15,000 |
| Same work, fixed return | 300 | 15,000 | 12,000 | 200 | 17,000 | 15,000 |
| Only ten can contribute | 350 | 17,500 | 6,000 | 115 | 0 | 7,500 |

**Check both ledgers.** Receipts + outside draw = grants + paid dividends + reserved claims + surplus. Household spending change = paid charge + contribution − fuel saving − received dividend. In the balanced 20-home case, initially low emitters spend 70 more, renovated households 220 more and high emitters still waiting 320 more. Across homes, spending changes + outside draw − reserved claims − surplus equal work costs less fuel savings. This assumes full pass-through, fuel prices equal resource costs and no administration, financing, construction emissions or future tax incidence. Neither cash balances nor tenure establish who is poor. Appeals are a required institution, not yet a simulated queue.

### 4D.11b · Emissions caps and allowance markets

[P2](../missing/policy-finance.md#p2--emissions-caps-and-allowance-markets) adds `earth.registry-custody`, `earth.surrender-mandate` and `earth.allowance-ledger` with ten relationships. Totals: 627 definitions, 1,165 provenance links and 1,081 relationships touching 599 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_allowances.py -v` for the [14 tests](test_allowances.py).

**[Who gets the spare hundred?](../SCENARIOS.md#who-gets-the-spare-hundred)** [allowances.py](allowances.py) settles a supplied annual register, not a price forecast. The cap limits new awards, not necessarily this year's emissions. Require cap rules, custody, surrender authority, independent review and inventory evidence. Use one [direct source](emissions.py) per account in a single region with complete whole tonnes of CO₂, no removals. Exporting the plant's output does not move its territorial obligation. The covered subset is not an extra inventory to add to regional emissions.

The invented heating operator receives 400 free units, while the plant buys 600 at auction for 30 credits each. One unit covers one tonne. Supply heating emissions directly or replace them with the [renovation result](levy.py) for the same year and coverage. Do not import levy receipts or infer that both policies must apply. For a 100-unit trade at 40, the plant spends 22,000 overall, the seller receives 4,000 and the treasury receives only 18,000. Allocating the plant's 600 free instead changes treasury receipts to zero with the same physical inputs.

| Annual replay | Heating t | Plant t | Total t | Closing bank | Retired | Shortfall |
|---|---:|---:|---:|---:|---:|---:|
| Before work | 400 | 600 | 1,000 | 0 | 0 | 0 |
| Sell 100, plant expands | 300 | 700 | 1,000 | 0 | 0 | 0 |
| Sell 100, plant banks them | 300 | 600 | 900 | 100 | 0 | 0 |
| Heating operator cancels 100 | 300 | 600 | 900 | 0 | 100 | 0 |
| Plant expands without buying | 300 | 700 | 1,000 | 100 | 0 | 100 |

**Closing rules.** Free + auctioned ≤ cap. Execute uniquely referenced transfers in order against existing holdings. Surrender against current tonnes plus outstanding obligations before allowing voluntary retirement. Bank remaining units or expire them if carry-forward is disabled. Across all accounts, opening bank + new awards = surrendered + retired + expired + closing bank. Unissued units never enter holdings. A deficit remains a breach even when another account has enough spare units. A later make-good surrender does not add those tonnes to the new year's inventory.

**Second year.** Pass `previous` from the preceding year for the same region and roster; omit only for a fresh run with no opening bank or debt. If heating banks 100 in year one and sells 200 in year two (100 old and 100 newly spare), the plant can emit 800 alongside heating's 300 with 1,000 new awards. Cumulative emissions are 900 + 1,100 = 2,000. Reducing second-year awards to 900 still permits 1,000 with the opening bank. These are conditional behaviours, not predictions. Cancellation removes permission, not atmospheric CO₂. The climate budget still follows physical emissions. Penalty pricing, market clearing, leakage and strategic responses remain outside this settlement fixture.

### 4D.11c · Performance standards and phase-out schedules

[P3](../missing/policy-finance.md#p3--performance-standards-and-phase-out-schedules) adds `earth.heating-enforcement`, `earth.heating-compliance` and `earth.heater-remedy` with ten relationships. Totals: 630 definitions, 1,169 provenance links and 1,091 relationships touching 604 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_phaseout.py -v` for the [14 tests](test_phaseout.py).

**[A deadline is not a heater](../SCENARIOS.md#a-deadline-is-not-a-heater).** [phaseout.py](phaseout.py) compares one pre-winter round under three rules. The regional office needs a schedule, an asset register and delivery staff. It reviews existing equipment and applications for corrective work or natural replacement, not a market for voluntary early purchases. The deadline applies from the start of the named year. In this illustrative fixture, a 2035 boiler with a 25-year life stops at the start of 2060. This hard stop is an assumption, not a failure prediction.

| Rule from 2050 | Treatment of the working boiler | Service years lost to replacement |
|---|---|---:|
| Sales restriction | Keep it; block a new restricted unit at expiry | 0 |
| Mandatory retirement, replacement completed | Remove the restricted unit in 2050 | 10 |
| Performance limit of 0.125 kg CO₂e/kWh of heat delivered | A conversion delivering 6 kWh with 0.75 kg passes at the threshold and keeps the original end date | 0 |

**Two queues.** Inspect in declared priority order, skipping expired equipment and active exceptions. A dated exception includes its start but excludes its end. It neither renews a heater nor waives a new sale restriction. Unvisited in-scope homes are unchecked, not compliant. Process applications in filing order only for expired equipment and detected breaches. A site short of funds does not consume an installation slot. Use available installer slots from a supplied record or a linked schedule, never both. Site funds are already allocated; no borrowing or grant is implied. Unresolved breaches continue operating unless a stop order is explicitly enforced. Count stranded years only on actual early replacement, not on a notice or temporary shutdown.

**Commissioning and service.** Test the same heat requirement before and after work. A failed conversion still costs money and incurs embodied emissions. With zero delivery there is no passing intensity result. Commissioning tests are included in the work slot, separate from initial inspections. A passing equipment classification does not guarantee adequate heat. For a one-hour 6 kWh thermal requirement, a heat pump with COP 3 and a 1 kW feeder delivers only 3 kWh. `Reading.electric` takes [heat_hours](heating.py) results instead of a second load estimate. Use matched, preallocated feeder limits and a common electricity factor. Never apply a separate policy savings multiplier.

The fixture reports unmet heat, not indoor temperature or health outcomes. Keep test-period operating kg CO₂e separate from one-time embodied kg CO₂e. Do not infer lifecycle savings from one cold hour. For a new round, carry forward each resulting heater with refreshed service observations and supply the new year's inspections, orders and exceptions. The fixture does not persist legal cases or simulate appeals.

### 4D.11d · Development banks, guarantees and currency risk

[P4](../missing/policy-finance.md#p4--development-banks-guarantees-and-currency-risk) adds `earth.development-mandate`, `earth.development-capital`, `earth.project-appraisal`, `earth.development-funding` and `earth.finance-outcomes`. Eleven relationships bring the catalogue to 635 definitions, 1,175 provenance links and 1,102 relationships touching 611 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_finance.py -v` for the [16 tests](test_finance.py). [ETS #189 and #244](../missing/ets-institutions.md) and [Mazzucato and Semieniuk](https://doi.org/10.1016/j.techfore.2017.05.021) motivate tracking who bears risk at each stage. The figures below are invented.

**[Who carries the currency risk?](../SCENARIOS.md#who-carries-the-currency-risk)** [finance.py](finance.py) separates the decision to commit funds from subsequent draws, delivery and repayment. `commit` requires a regional mandate, capital and local appraisal. Public loans also require public lending authority; private guarantees require guarantee terms. Neither is mandatory for privately funded construction. Reject the whole proposed package if public cash, private lending or maximum guarantee authority is insufficient. Each offer covers one project's local gap, not its full cost on top of existing funds.

| Instrument for a 1,000-credit gap | Public cash at draw | Private loan | Public contingent ceiling | What the public receives |
|---|---:|---:|---:|---|
| Direct investment | 1,000 | 0 | 0 | Public project, subject to delivery |
| Grant | 1,000 | 0 | 0 | No loan claim |
| Development loan | 1,000 | 0 | 0 | Claim on principal and interest |
| 80% guarantee | 0 | 1,000 | 800 | No private loan repayments |

`settle` takes one observed outcome per approval. Undrawn offers lapse. Cash available for repayment is local cash after operations, not gross tariffs. One payment is due at a common maturity; simple interest = translated principal × annual rate × years. Foreign principal is multiplied by the ratio of closing to opening local price of foreign currency. Pay interest first. A guarantee covers a share of unpaid principal only, capped at the same share of original local principal. No refinancing, fees, hedging, public funding costs, asset valuation or later recoveries are modelled.

**One year, 10% interest, 1,200 available.** A local loan requires 1,100. If foreign currency costs 50% more, foreign debt requires 1,500 principal + 150 interest. The borrower pays 150 interest and 1,050 principal. The 450 principal shortfall is measured at maturity, not a 450 reduction from the original 1,000 cash advance. A public lender receives 1,200 but misses 450 of its translated claim. For a guaranteed private loan the public call is 360 and the lender retains 90 of uncovered principal if paid in full. A functioning project can default.

**Correlated calls.** Two such guarantees require 2,000 private lending and 1,600 authorised exposure. With 500 liquid after advances, simultaneous calls of 720 receive 250 each before any public loan repayments. Preserve the unpaid 220 as obligations. The private principal gap of 400 includes that 220; do not add it twice. Closing cash = initial capital − drawn grants, investment and public loans − payouts + public repayments. Cash is not net worth.

**Delivery boundary.** Supply matched functioning records from a physical model or a scenario, never both. Include `neighbours` outside the portfolio when work competes for a shared crew. In the [heating round](phaseout.py), a one-credit grant closes A's 999-to-1,000 gap. With one installer, A replaces B in the queue: one additional, one displaced, zero net change. The outcome comparison is conditional on the supplied baseline, not proof of causation. Do not infer energy, service or emissions from a funding approval.

### 4D.11e · Long-term contracts, green bonds and procurement

[P5](../missing/policy-finance.md#p5--long-term-contracts-green-bonds-and-procurement) adds `earth.bond-issue`, `earth.bond-ledger`, `earth.tender-spec` and `earth.contract-ledger`. Eleven relationships bring the catalogue to 639 definitions, 1,180 provenance links and 1,113 relationships touching 616 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_procurement.py -v` for the [16 tests](test_procurement.py). All quantities in [What did the green bond buy?](../SCENARIOS.md#what-did-the-green-bond-buy) are invented.

**One debt, multiple uses.** [procurement.py](procurement.py) keeps borrowing independent of purchasing. `bond` requires agreed terms and takes cumulative draws at one review date, not incremental spending to add to earlier snapshots. A five-year issue of 100,000 credits at 4% pays 4,000 in each of the first four years and 104,000 in the fifth. Total scheduled payments are 120,000 even if construction slips. No amortisation, fees or interest on unused cash here.

| Designated use | Allocated | Drawn | New MW | New MW without issue |
|---|---:|---:|---:|---:|
| Refinance existing plant | 40,000 | 40,000 | 0 | 0 |
| Solar expansion | 35,000 | 30,000 | 3 | 1 |
| Waiting for connection | 25,000 | 10,000 | 0 | 0 |

Nothing remains unallocated, yet 20,000 is unspent. Refinancing replaces existing borrowing, not equipment. Supply verified commissioning and a matched baseline: three new MW here, two above the alternative. The snapshot does not calculate net government indebtedness, lifecycle savings or certify a green label. If a bond finances an invoice, record that payment as a draw under the corresponding use, not another project cost or a second loan.

**Annual steel lots.** `award` requires a published specification, procurement staff and independent review, not bond funding. Rank prequalified bids for the same terms by unit price at the declared reference index, breaking ties by supplier ID. The indexed price is base × (1 − indexed share + indexed share × index). At index 1, a half-indexed bid of 10 beats a fixed 11; an unqualified 5 is ineligible. At realised index 1.4, the winner charges 12. Replaying the tender with a different reference index is a separate decision, not a retrospective switch.

`review` takes one unique lot record per elapsed year per contract, including zero offers. Partition needs and supplier output before replay; no backlog or substitution. Annual order = demand bounded by the floor and ceiling. The buyer must take conforming deliveries up to that order, but owes nothing on missing, late, off-spec, unverified or over-limit lots. With a floor of 80 t, ceiling of 100 t, need of 60 t and 80 accepted at 12, the invoice is 960 for 60 useful and 20 surplus tonnes. At 0.4 t CO₂e/t, all 80 count towards the accepted footprint of 32 t CO₂e. Two remaining years imply 160 t of minimum orders, not an unconditional payable. Supplier concentration is the largest share of accepted tonnes across lots, undefined before acceptance.

**Industrial replay.** Replace supplied offers with [conversion](transition.py) output, using only `new_t` from the qualified line. With 100 t orders each year, old production through year one, qualification in year two and grid connection in year three, only 100 of 300 t qualify. At index 1, invoice 1,000. The accepted 40 t CO₂e are already included in the plant's 240 t CO₂e including old output. Do not add them again or erase emissions of rejected production. No automatic plant investment, financing approval or avoided emissions follow from a signed contract.

### 4D.11f · Utility governance and electricity tariffs

[P6](../missing/policy-finance.md#p6--utility-governance-and-electricity-tariffs) adds `earth.network-costs`, `earth.customer-representation`, `earth.utility-settlement` and `earth.tariff-evidence`. Eleven relationships bring the catalogue to 643 definitions, 1,186 provenance links and 1,124 relationships touching 621 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_tariffs.py -v` for the [15 tests](test_tariffs.py). [ETS #276](../missing/ets-institutions.md) motivates comparing grid access, pricing and reliability; the numbers here are illustrative, not South African tariff data.

**[Who pays for the wires?](../SCENARIOS.md#who-pays-for-the-wires)** [tariffs.py](tariffs.py) requires a utility mandate, an adopted tariff, audited costs, independent review and customer representation. Ownership confers no price or dispatch bonus. Settle two aligned one-hour readings at 1 credit per imported kWh for energy, plus one of four network tariffs. Operations cost 10 and maintenance needs 6. All four rates bill 16 for the network before arrears. Bills below include energy.

| Household | Day / evening imports (kWh) | Fixed | Usage | Individual peak | Time of use |
|---|---|---:|---:|---:|---:|
| Renter | 1 / 1 | 6 | 4 | 3.6 | 3.8 |
| Rooftop solar | 0 / 3 | 7 | 6 | 7.8 | 8.1 |
| Rural home | 2 / 2 | 8 | 8 | 7.2 | 7.6 |
| EV household | 4 / 3 | 11 | 14 | 13.4 | 12.5 |

The network charges are 4 per connection, 1 per imported kWh, 1.6 per kW of individual maximum imports, or 0.1 daytime and 1.7 evening per imported kWh. Mixed rates are additive. The solar home also serves 2 kWh locally. Individual peaks sum to 10 kW, but simultaneous gross imports peak at 9 kW. This is not a feeder flow calculation: exports, losses and network topology matter.

**Cash and access.** Each household pays up to its available bill budget. The renter has 5 credits and the others 20 each. Under fixed charges the utility collects 31 of 32, pays 16 for energy and 10 for operations, leaving 5 for maintenance. A 3-credit fixed charge plus 4 in actual public funding restores full collection. Energy costs and export proceeds pass through at matching market prices. A net credit is paid out, not counted as negative arrears. Network cash = collections − payouts + public payment − net energy settlement. Report the full balance separately from the maintenance gap. No automatic disconnection, repair, capital investment or future outage is inferred.

**Physical replay.** Supply meter records or replace them with `MeterHour.from_grid` using matched input and output from [a dedicated household bus](reliability.py), not shared district totals. Use one net exchange direction per hour. Onsite supply is energy actually serving load. A connected account retains its fixed charge through outages, even when islanded. An unconnected household owes no network bill and is counted separately from outage hours. Record unmet energy in either case; zero imports alone do not establish deprivation or adequate service.

- Add 2 kWh of daytime self-supply at the rural home: usage-based receipts fall by 2 with the evening peak still 9 kW and no unserved load.
- Separately, use [consented rescheduling](flexibility.py) to move 1 kWh of EV charging from evening to day. Total imports stay at 16 kWh, the peak falls to 8 kW and the time-of-use bill for that home falls to 10.9. The resulting 1.6 maintenance gap assumes unchanged short-run costs, not a claim that peak reduction has no future investment value.

### 4D.11g · Cooperative and community ownership

[P7](../missing/policy-finance.md#p7--cooperative-and-community-ownership) adds `earth.ownership-register`, `earth.ownership-advice` and `earth.ownership-evidence`. Ten relationships bring the catalogue to 646 definitions, 1,189 provenance links and 1,134 relationships touching 626 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_ownership.py -v` for the [16 tests](test_ownership.py).

**[Whose wind farm?](../SCENARIOS.md#whose-wind-farm)** [ownership.py](ownership.py) compares one all-equity project and one sales period. The invented accounts isolate distribution, not investment returns over the turbine's lifetime. `form` requires a recognised ownership register and access to advice. Resident subscriptions also require cooperative finance and governance terms. Preserve all households, including unsuccessful applicants and those who do not apply. Distinguish ineligibility, a request below the minimum and insufficient cash. Do not silently fill a shortfall or ration excess subscriptions.

The project needs 1,000 credits. A and B subscribe 750 and 250. C applies for the minimum 100 but has only 60 available; D does not apply. A 200 construction overrun calls for another 150 and 50 respectively. With 275 available in total, B falls 25 short. A blocked proposal cannot fund the gap from future dividends. Construction contributions and calls are separate from recurring income.

**Cash distribution.** Take 125 kWh delivered at 2 credits/kWh, pay 50 in operating costs, then reserve 40 for project maintenance. Distribute the remaining 160. A benefit fund here pays all four households equally before the residual is split by capital share.

| Arrangement | A | B | C | D | Municipality | External investor | Local distributions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Outside owner | 0 | 0 | 0 | 0 | 0 | 160 | 0 |
| Outside owner, 25% fund | 10 | 10 | 10 | 10 | 0 | 120 | 40 |
| Municipality | 0 | 0 | 0 | 0 | 160 | 0 | 160 |
| Cooperative | 120 | 40 | 0 | 0 | 0 | 0 | 160 |
| Cooperative, 25% fund | 100 | 40 | 10 | 10 | 0 | 0 | 160 |
| Mixed: A 50%, town 25%, external 25% | 80 | 0 | 0 | 0 | 40 | 40 | 120 |

`ballots=None` applies agreed terms. Otherwise supply the complete eligible resident roll with yes, no or explicit abstention. A strict majority of that roll must approve the proposed fund; ties leave all distributable cash with owners. The roll comes from the charter, not subscription weights. This decision does not approve siting or confer consent on behalf of others.

**Service boundary.** Supply delivered energy or use [transfer_hour](pilot.py) once: 150 kWh offered through a 125 kW lossless corridor for one hour yields at most 125 kWh. No transfer capacity means no sales here. At 40 kWh delivered, only 30 can be reserved; report a 10 reserve gap and no distributions. A reserve is not a completed repair or a second network maintenance budget. [Tariff accounts](tariffs.py) can supply each household's separate bill and service record. `bill_less_income` is a comparison, not a bill adjustment or arrears payment. Do not credit the wind sale twice, infer reliability from ownership or grant islanding capability. Local distributions count households and the municipality, excluding reserves, external payouts and unmodelled local wages or taxes.

### 4D.11h · Essential services and household income protection

[P8](../missing/policy-finance.md#p8--essential-services-and-household-income-protection) adds `earth.service-needs`, `earth.emergency-supply` and `earth.benefit-evidence`. Twelve relationships bring the catalogue to 649 definitions, 1,194 provenance links and 1,146 relationships touching 631 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_benefits.py -v` for the [15 tests](test_benefits.py).

**[Paid but still without power](../SCENARIOS.md#paid-but-still-without-power).** [benefits.py](benefits.py) tests one essential service: prepaid electricity over consecutive one-hour intervals. Use a population needs register, not the utility's customer list. This is an alternative to [postpaid settlement](tariffs.py), not a second purchase of already billed electricity. Income determines eligibility; cash after other commitments determines what can be bought. All numbers are invented.

| Home | Income | Opening electricity cash | Basic + medical kWh each hour | Retail supply | Enrolment |
|---|---:|---:|---:|---|---|
| A | 100 | 0 | 1 + 0 | 1 kWh/h | Online |
| B | 101 | 1 | 1 + 0 | 1 kWh/h | Online |
| C | 80 | 0 | 1 + 1 | 2 kWh/h | Online |
| D | 60 | 0 | 1 + 0 | No account | Offline |

Two hours at 2 credits/kWh, four processing slots, zero administration cost and payment before hour one. Targeting uses income ≤ 100, a 4-credit allowance and an extra 4 for C. Direct provision below has a separate physical budget of 1 kWh each hour, priority D, C, A, B.

| Policy | Paid | Fully served household-hours / 8 | Unmet kWh | Medical power interruption hours |
|---|---:|---:|---:|---:|
| Universal 4 each | 16 | 5 | 4 | 1 |
| Targeted + supplement | 16 | 4 | 3.5 | 0 |
| Targeted + supplement + direct provision | 16 | 6 | 1.5 | 0 |

B has one more credit of income than A but loses four in support. Half a kWh is useful without meeting the hourly minimum. C spends the universal allowance in the first hour, with no automatic rationing across time. D can receive cash offline but cannot purchase power here. Moving B ahead of D in emergency dispatch changes who receives complete service even when total direct supply is unchanged.

**Delivery sequence.** Require a service entitlement, needs record, staff and appeal rights. Cash requires payment access; direct supply requires emergency capability. Reserve all promises plus the cost of processed cases before admitting a plan. Missing routes and staff queues leave protected claims, not spare funding. `payment_hour=0` is timely; later payment cannot restore earlier service. Unresolved claims and arrivals outside the window stay reserved. Appeals are an institutional prerequisite, not an implemented case-resolution system.

Use preallocated retail limits or replace them with a matched, dedicated [grid dispatch](reliability.py) offer. Unbought supply is not household consumption. No reallocation of retail headroom is assumed. Dispatch a separate reachable emergency pool to residual demand once in declared priority order, independent of financial eligibility. Unused emergency capacity expires hourly. Within each home protect medical loads first. [Continuity](recovery.py) tracks device power interruptions, not device operation or health outcomes. Full electricity service alone establishes neither safe indoor temperatures nor adequate meals. Those require separate physical observations.

### 4D.11i · Rental incentives and renovation finance

[P9](../missing/policy-finance.md#p9--rental-incentives-and-renovation-finance) completes P1–P9. `earth.tenancy-record`, `earth.rental-programme` and `earth.tenancy-outcomes` add three definitions and twelve relationships. Totals: 652 definitions, 1,199 provenance links and 1,158 relationships touching 634 definitions. Run `.venv/Scripts/python.exe -m unittest discover -s earth -p test_rentals.py -v` for the [15 tests](test_rentals.py). [Social Psych](../retrospective/social-psych.md) motivates checking actual costs after the first winter. Evidence about perceived fairness does not supply a political support multiplier.

**[Who keeps the savings?](../SCENARIOS.md#who-keeps-the-savings)** [rentals.py](rentals.py) models one allocation round and a matched winter billing period. All figures are illustrative. `schedule` requires agreed terms, original tenancy records, delivery staff and appeal rights. Freeze priority before seeing results. Require owner approval and tenant agreement separately. Check site-specific owner cash, then remaining grant and repayable credit budgets. Reserve one [B7 crew slot](../missing/building-envelope.md#b7--prefabricated-deep-retrofits) and one inspection per job; deferred applications consume neither. Use residual capacity after competing work, not another pool of installers.

**Capital account.** Work costing 10,000 credits uses a 4,000 grant, 3,000 owner cash and a 3,000 interest-free advance. Approved [development finance](finance.py) can replace an assumed funding source; never add the same principal twice. `review` assumes selected installations went ahead, including those that fail inspection. Unsold property leaves the advance outstanding but not due. At sale, recover at most the principal from available sale cash. With 2,200 recoverable, 800 remains overdue. The grant is not a loan, repayment is not a tenant saving and later recoveries do not fund earlier orders. These are alternative snapshots, not a rolling mortgage ledger.

**Two comparisons.** For the renovated address compare measured energy and operating emissions, including failed inspections. For the original household compare rent plus bills, payment shortfalls and occupied hours outside the comfort band. Match weather, duration, occupancy and service boundaries. Use a supplied bill or the [tariff result](tariffs.py) once; do not infer energy or comfort from price alone. The example assumes the tenant pays energy and applies up to 1,000 credits to rent and bills; the remaining gap is modelled new arrears, not a prediction of eviction.

| Original household | Rent | Bill | Total | Change | New arrears | Uncomfortable hours |
|---|---:|---:|---:|---:|---:|---:|
| Before | 800 | 200 | 1,000 | — | 0 | 30 |
| Stays, rent rises 120 | 920 | 100 | 1,020 | +20 | 20 | 5 |
| Stays, rent rises 100 | 900 | 100 | 1,000 | 0 | 0 | 5 |
| Stays, enforced 50 limit | 850 | 100 | 950 | −50 | 0 | 5 |
| Moves to another home | 900 | 180 | 1,080 | +80 | 80 | 40 |

The original building falls from 500 to 250 kWh and 100 to 50 kg CO₂e in every replay. A 50-credit increase limit follows the dwelling: a recorded 120 rise flags 70 excess, not an automatic refund. Appeals are required, not simulated. Retention and any destination observation are supplied separately. A move does not establish its cause. Missing destination data stay unknown, never replaced by the incoming tenant's bill. Do not sum the new address into the original building's savings.

**One crew.** Another dwelling starts at 400 kWh and 65 uncomfortable hours. With the same post-work 250 kWh and five uncomfortable hours, choosing it first saves 150 rather than 250 kWh but restores 60 rather than 25 comfortable hours if the original tenant stays. Treat this as a retrospective comparison of queues, not knowledge available before commissioning.

## Executable boundary

[The pilot](pilot.py) evaluates regional start requirements and reserves one unit of each requested crew capability for the whole interval, in request order. It checks site suitability, funding and permission independently. A blocked request reserves nothing. Unsupported start consumption or non-regional reservations are rejected rather than silently ignored. Project `produces` edges must name commissioning, not start. Policies, research outputs and commissioning effects remain descriptive; the pilot does not mutate a region automatically. `consumes` is reserved for later stock accounting; no consumption rule runs in this pilot.

The one-hour calculation assumes an already commissioned array. Local use comes first. Exports cannot exceed either the physical feeder limit or the agreement. Backup requires the catalogue's site qualification. Battery discharge is limited by stored energy and discharge power; aggregation references existing battery IDs and cannot add physical capacity. `aggregate_spare_kw` reports unused battery capability when grid-connected, not guaranteed export through the feeder. No imports, charging, losses, tariff simulation or indoor temperature model. `unserved_by_site_kwh` means demand not met by on-site assets, not necessarily a grid outage.

**Try a change:** in the daylight override raise just `contract_kw` to 50. Export stays at 20 kWh because the feeder still binds. Raising both limits to 50 reproduces `reinforced`. The tests also cover imports without a factory, competing crews, more efficient modules, outages, night backup and aggregation.
