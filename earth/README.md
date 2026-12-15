# Earth 2100 · Catalogue, reconciliation and school pilot

[Design and acceptance cases](../DESIGN.md) · [Research index](../README.md)

Stage 4C reconciliation is complete. Only the school example is executable; the rest are definitions awaiting Stage 4D relationships and later simulation. It reads the local research catalogue and `smac.json` without needing the original game, scraped wiki or ETS archive.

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

## Executable boundary

[The pilot](pilot.py) evaluates regional start requirements and reserves one unit of each requested crew capability for the whole interval, in request order. It checks site suitability, funding and permission independently. A blocked request reserves nothing. Other policies, research outputs and commissioning effects are descriptive, not an executable rules language. `consumes` is reserved for later stock accounting; no consumption rule runs in this pilot.

The one-hour calculation assumes an already commissioned array. Local use comes first. Exports cannot exceed either the physical feeder limit or the agreement. Backup requires the catalogue's site qualification. Battery discharge is limited by stored energy and discharge power; aggregation references existing battery IDs and cannot add physical capacity. `aggregate_spare_kw` reports unused battery capability when grid-connected, not guaranteed export through the feeder. No imports, charging, losses, tariff simulation or indoor temperature model. `unserved_by_site_kwh` means demand not met by on-site assets, not necessarily a grid outage.

**Try a change:** in the daylight override raise just `contract_kw` to 50. Export stays at 20 kWh because the feeder still binds. Raising both limits to 50 reproduces `reinforced`. The tests also cover imports without a factory, competing crews, more efficient modules, outages, night backup and aggregation.
