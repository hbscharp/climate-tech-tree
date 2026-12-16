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

## Executable boundary

[The pilot](pilot.py) evaluates regional start requirements and reserves one unit of each requested crew capability for the whole interval, in request order. It checks site suitability, funding and permission independently. A blocked request reserves nothing. Unsupported start consumption or non-regional reservations are rejected rather than silently ignored. Project `produces` edges must name commissioning, not start. Policies, research outputs and commissioning effects remain descriptive; the pilot does not mutate a region automatically. `consumes` is reserved for later stock accounting; no consumption rule runs in this pilot.

The one-hour calculation assumes an already commissioned array. Local use comes first. Exports cannot exceed either the physical feeder limit or the agreement. Backup requires the catalogue's site qualification. Battery discharge is limited by stored energy and discharge power; aggregation references existing battery IDs and cannot add physical capacity. `aggregate_spare_kw` reports unused battery capability when grid-connected, not guaranteed export through the feeder. No imports, charging, losses, tariff simulation or indoor temperature model. `unserved_by_site_kwh` means demand not met by on-site assets, not necessarily a grid outage.

**Try a change:** in the daylight override raise just `contract_kw` to 50. Export stays at 20 kWh because the feeder still binds. Raising both limits to 50 reproduces `reinforced`. The tests also cover imports without a factory, competing crews, more efficient modules, outages, night backup and aggregation.
