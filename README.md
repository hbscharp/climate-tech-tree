# From Alpha Centauri to Earth 2100

[Resume the project: current checkpoint, research workflow and roadmap](HANDOFF.md)

## 1. Establish the 1999 baseline

Browse [the research index](index.md) or use [the graph](smac.json), keyed by the game's technology IDs. Run `python extract.py` here with Python 3.9+ to regenerate both. The script reads the adjacent installation without modifying it. Game text comes from Firaxis Games' `Alpha Centauri/TECHSHORTS.txt`; rules and research weights come from `Alpha Centauri/alpha.txt`, not the expansion or wiki. The installed text may reflect patches rather than the original release.

`slot` is the zero-based row number including disabled rows. `requires` lists direct prerequisites (all required); `leads_to` is the reverse relation. Tier is computed, not a research cost or forecast. Each entry has one editorial research track for browsing. Neither the track nor the short in-game description establishes what was technically possible in 1999.

## 2. Check the predictions

**Retrospective complete: 77 of 77 active base-game technologies.** Each article separates the historical claim from an Earth 2100 design proposal. Coverage counts entries reviewed, not predictions fulfilled.

### Stage 2A — first three case studies

| Retrospective | What to measure in Earth 2100 |
| --- | --- |
| [Industrial Automation](retrospective/industrial-automation.md) | Homes retrofitted, not robots installed |
| [Synthetic Fossil Fuels](retrospective/synthetic-fossil-fuels.md) | Lifecycle emissions avoided per unit of clean power |
| [Fusion Power](retrospective/fusion-power.md) | Reliable net electricity exported, not experimental energy gain |

The future dates in these articles are scenario checkpoints, not deployment forecasts. Each case uses selected dated evidence, not an exhaustive literature review.

### Stage 2B — computing and intelligence

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Information Networks](retrospective/information-networks.md) | Keep observations usable during storms |
| [Planetary Networks](retrospective/planetary-networks.md) | Reach people outside the digital network |
| [Polymorphic Software](retrospective/polymorphic-software.md) | Update grid forecasts when demand changes |
| [Optical Computers](retrospective/optical-computers.md) | Compare energy per useful forecast across hardware |
| [Pre-Sentient Algorithms](retrospective/pre-sentient-algorithms.md) | Turn additional warning time into protection |
| [Digital Sentience](retrospective/digital-sentience.md) | Make public services accessible without encouraging misplaced trust |
| [Self-Aware Machines](retrospective/self-aware-machines.md) | Schedule maintenance before water service fails |
| [Sentient Econometrics](retrospective/sentient-econometrics.md) | Compare who benefits and who pays for climate policy |

**Dependency change:** In SMAC, Digital Sentience gates both Self-Aware Machines and Sentient Econometrics. In Earth 2100, equipment diagnostics and economic analysis can develop independently. Neither requires a conscious machine. Optical hardware is an optional upgrade, not a prerequisite for learning systems.

### Stage 2C — ecology, economics and wellbeing

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Centauri Ecology](retrospective/centauri-ecology.md) | Establish a baseline before building |
| [Ecological Engineering](retrospective/ecological-engineering.md) | Compare floodplain restoration with intact protection |
| [Adv. Ecological Engineering](retrospective/advanced-ecological-engineering.md) | Connect habitats and measure recovery over decades |
| [Environmental Economics](retrospective/environmental-economics.md) | Decide who pays for watershed protection |
| [Planetary Economics](retrospective/planetary-economics.md) | Distinguish real emissions cuts from outsourced production |
| [Centauri Empathy](retrospective/centauri-empathy.md) | Give residents practical ways to sustain shade and cooling |
| [Centauri Meditation](retrospective/centauri-meditation.md) | Share authority to revise rules when ecosystems change |
| [Eudaimonia](retrospective/eudaimonia.md) | Maintain minimum living standards within ecological limits |

**Dependency change:** A local survey can lead to restoration without gene splicing. Coordination across landholders, not fusion, enables connected landscapes. Wellbeing is a goal from the start, not a late-game discovery. Test the whole branch on one river: who gives up land upstream, who avoids flooding downstream, and who pays for protection over time?

### Stage 2D — materials and industry

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Industrial Base](retrospective/industrial-base.md) | Allocate reusable structures, steel scrap and clean power |
| [Applied Physics](retrospective/applied-physics.md) | Stock spares or qualify a local repair workshop |
| [High Energy Chemistry](retrospective/high-energy-chemistry.md) | Balance evening power sales with emergency storage |
| [Superconductor](retrospective/superconductor.md) | Weigh urban cable capacity against cooling costs |
| [Silksteel Alloys](retrospective/silksteel-alloys.md) | Choose materials for the actual conditions at a crossing |
| [Nanometallurgy](retrospective/nanometallurgy.md) | Spend scarce copper where longer life matters |
| [Frictionless Surfaces](retrospective/frictionless-surfaces.md) | Compare contact improvements with whole-pump efficiency |
| [Organic Superlubricant](retrospective/organic-superlubricant.md) | Reduce wear and the consequences of fluid leaks |
| [Super Tensile Solids](retrospective/super-tensile-solids.md) | Qualify lightweight structures for a lifetime of service |
| [Nanominiaturization](retrospective/nanominiaturization.md) | Balance water sensing against repair capacity |
| [Industrial Nanorobotics](retrospective/industrial-nanorobotics.md) | Remanufacture products or recover their raw materials |

**Dependency change:** Let product standards and repair skills unlock remanufacturing without molecular assemblers. Track materials by grade and retirement year. A city recovering from a flood cannot use steel still supporting another building, or recover tomorrow's batteries to fill today's shortage.

### Stage 2E — life sciences and human development

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Biogenetics](retrospective/biogenetics.md) | Share research benefits without excluding underserved clinics |
| [Gene Splicing](retrospective/gene-splicing.md) | Compare crop performance with storage and food access |
| [Bio-Engineering](retrospective/bio-engineering.md) | Keep specialty care within reach during floods |
| [Secrets of the Human Brain](retrospective/secrets-of-the-human-brain.md) | Protect learning during extreme heat |
| [Neural Grafting](retrospective/neural-grafting.md) | Keep assistive devices and support available after displacement |
| [Mind/Machine Interface](retrospective/mind-machine-interface.md) | Let residents request help and correct misunderstood messages |
| [Biomachinery](retrospective/biomachinery.md) | Maintain device-dependent care during outages |
| [Retroviral Engineering](retrospective/retroviral-engineering.md) | Honor long-term care commitments across jurisdictions |
| [Homo Superior](retrospective/homo-superior.md) | Reduce workplace heat exposure without shifting costs onto workers |
| [Centauri Genetics](retrospective/centauri-genetics.md) | Distinguish population recovery from recovery of genetic diversity |

**Dependency change:** Give health services, food security and conservation independent paths. An accessible warning system need not wait for a cortical implant, and habitat protection need not wait for genetic engineering. Test the health branch with a flood that closes a referral hospital: can residents request help, reach alternatives and continue care after moving?

### Stage 2F — fundamental physics and space exploration

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Nonlinear Mathematics](retrospective/nonlinear-mathematics.md) | Stress-test water supplies against different sequences of dry years |
| [Applied Relativity](retrospective/applied-relativity.md) | Separate rising seas from sinking ground |
| [Advanced Subatomic Theory](retrospective/advanced-subatomic-theory.md) | Check drought maps against field observations |
| [Photon/Wave Mechanics](retrospective/photon-wave-mechanics.md) | Judge cooling surfaces by indoor heat exposure |
| [Probability Mechanics](retrospective/probability-mechanics.md) | Decide when a flood warning warrants early action |
| [Quantum Machinery](retrospective/quantum-machinery.md) | Test survey instruments separately from computing claims |
| [Quantum Power](retrospective/quantum-power.md) | Allocate high-efficiency solar modules where roof space is scarce |
| [Superstring Theory](retrospective/superstring-theory.md) | Fund basic science without promising specific hardware |
| [Unified Field Theory](retrospective/unified-field-theory.md) | Combine coastal and river flood models without hiding uncertainty |
| [Monopole Magnets](retrospective/monopole-magnets.md) | Compare new rail corridors with upgrades to existing lines |
| [Orbital Spaceflight](retrospective/orbital-spaceflight.md) | Sustain regional water records across satellite generations |
| [Advanced Spaceflight](retrospective/advanced-spaceflight.md) | Compare orbital power proposals with terrestrial alternatives |

**Dependency change:** Earth observation, transport and solar electricity don't require speculative physics. Test the branch with a coastal drought: satellite data reveal regional water loss, local surveys measure subsidence, and the player must decide whether to curb pumping before a flood. Better observations change what the player knows; only action changes the outcome.

### Stage 2G — society, economics and political institutions

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Social Psych](retrospective/social-psych.md) | Make a heating policy affordable for renters as well as owners |
| [Industrial Economics](retrospective/industrial-economics.md) | Test whether efficiency actually reduces total extraction |
| [Ethical Calculus](retrospective/ethical-calculus.md) | See how discount rates change which flood projects get built |
| [Intellectual Integrity](retrospective/intellectual-integrity.md) | Preserve projections and audit policy outcomes |
| [Cyberethics](retrospective/cyberethics.md) | Let households challenge decisions about cooling assistance |
| [Doctrine: Mobility](retrospective/doctrine-mobility.md) | Measure essential services reachable without a car |
| [Doctrine: Flexibility](retrospective/doctrine-flexibility.md) | Keep coastal options open without missing construction deadlines |
| [Doctrine: Initiative](retrospective/doctrine-initiative.md) | Release relief funds before a forecast flood |
| [Doctrine: Loyalty](retrospective/doctrine-loyalty.md) | Reach isolated residents without demanding obedience |
| [Doctrine: Air Power](retrospective/doctrine-air-power.md) | Cut aviation emissions while preserving essential access |
| [Advanced Military Algorithms](retrospective/advanced-military-algorithms.md) | Compare relief efficiency with service to the worst-served district |
| [The Will to Power](retrospective/the-will-to-power.md) | Negotiate who bears the cost of industrial closures |

**Dependency change:** Treat institutions as commitments that need funding and review. Test the branch with a forecast flood: a warning arrives five days ahead, but funds require a vote, some households lack bank accounts, and the last bus leaves tomorrow. Track when residents can actually leave, not just when an alert was sent. The doctrine articles are civilian redesigns, not predictions about the original applications.

### Stage 2H — speculative physics and the endgame

| Retrospective | What survives the comparison? |
| --- | --- |
| [Matter Compression](retrospective/matter-compression.md) | Distinguish density, strength and useful freight capacity |
| [Graviton Theory](retrospective/graviton-theory.md) | Measure gravity without claiming graviton detection |
| [Applied Gravitonics](retrospective/applied-gravitonics.md) | Use elevation rather than cancel gravity |
| [Singularity Mechanics](retrospective/singularity-mechanics.md) | Learn from shared observatories, not a view inside a singularity |
| [Controlled Singularity](retrospective/controlled-singularity.md) | Stress-test a grid that never gets its promised breakthrough |
| [Temporal Mechanics](retrospective/temporal-mechanics.md) | Show how long today's investment commits future residents |
| [Matter Transmission](retrospective/matter-transmission.md) | Send designs while accounting for local materials |
| [Matter Editation](retrospective/matter-editation.md) | Separate atomic transformations from industrial supply |
| [Centauri Psi](retrospective/centauri-psi.md) | Distinguish ecological exchange from intention |
| [Secrets of Alpha Centauri](retrospective/secrets-of-alpha-centauri.md) | Separate real exoplanets from the fictional planetary mind |
| [Secrets of Creation](retrospective/secrets-of-creation.md) | Separate empirical questions from choices about values |
| [Threshold of Transcendence](retrospective/threshold-of-transcendence.md) | Publish common social and ecological qualification tests |
| [Transcendent Thought](retrospective/transcendent-thought.md) | Test whether progress holds through a decade of shocks |

**Proposed endgame:** Cooperate on a public balance sheet, then demonstrate that every district can recover essential services without exceeding ecological budgets or relying on speculative technology. The ten-year window is a gameplay proposal, not a scientific constant. No changes to the historical graph or original game rules.

### Review method

- Identify the actual capability from the game, not just its title. Check the Datalinks and unlocks.
- Establish what existed by 1999, then date subsequent milestones. Cite primary sources and record the review date.
- Separate scientific demonstration, commercial availability and deployment at scale. Mark analogues explicitly; do not score a philosophical idea as an engineering failure.
- Ask which climate problem it addresses, compared with what alternative, and at what energy, land, material or social cost.

## 3. Identify missing technologies

**Stage 3 complete: 144 candidate capabilities across eight batches.** Compare the 77 historical entries with climate capabilities that lack a dedicated node. Distinguish an omission from an existing terrain improvement, facility or technology under another name. These identifiers are research references, not 144 compulsory inventions.

### Stage 3A — clean electricity and energy storage

[Start with the 1999–2025 comparison and worked island grid](missing/electricity.md). The research catalogue has 20 candidates, not a finalized progression tree:

- [Generation](missing/generation.md) — seven options, including alternative paths to dependable low-carbon supply.
- [Grid delivery and institutions](missing/grid.md) — six capabilities from local connections to reliability planning.
- [Storage and flexible demand](missing/storage.md) — seven ways to shift supply or demand, with explicit limits on double counting.
- [Energy Transition Show reading guide](missing/ets-electricity.md) — episode references, evidence boundaries and questions to test.

### Stage 3B — buildings, heating and cooling

[Start with the insulation trial and 100-home feeder example](missing/buildings.md). The 16 candidates bring Stage 3 to 36. Measure safe occupied hours as well as electricity: a cold home using no heat is not an efficiency success.

- [Building design and renovation](missing/building-envelope.md) — B1–B8, from passive design to inspections.
- [Heating, cooling and refrigeration](missing/heating-cooling.md) — B9–B16, from individual heat pumps to district networks and neighbourhood shade.
- [Energy Transition Show reading guide](missing/ets-buildings.md) — nine episodes and follow-up studies.

### Stage 3C — transportation and mobility

[Start with the 120-appointment comparison](missing/mobility.md). The 16 candidates bring Stage 3 to 52. Measure affordable return journeys and reliable deliveries, not distance travelled alone.

- [Everyday access](missing/everyday-access.md) — T1–T8, from neighbourhood services to public transport and street allocation.
- [Vehicles, freight and long-distance travel](missing/vehicles-freight.md) — T9–T16, from charging to shipping and aviation.
- [Energy Transition Show reading guide](missing/ets-mobility.md) — nine episodes, including the return to sustainable mobility in #283.

### Stage 3D — industrial decarbonization

[Start with the steel comparison and limestone balance](missing/industry.md). The 18 candidates bring Stage 3 to 70. Compare equivalent material service, not just tonnes produced. Keep the emissions from changing the electricity supply separate from the gains due to reuse.

- [Materials and manufacturing](missing/industrial-materials.md) — I1–I10, from structural reuse and scrap quality to joint cement and steel recycling.
- [Heat, chemistry and industrial infrastructure](missing/industrial-energy.md) — I11–I18, including hydrogen, ammonia, process emissions and conversion planning.
- [Energy Transition Show reading guide](missing/ets-industry.md) — eight episodes and research follow-ups.

### Stage 3E — food, agriculture and freshwater

[Start with the river basin and harvest comparisons](missing/food-water.md). The 20 candidates bring Stage 3 to 90. Track usable return flows, seasonal water availability and affordable food reaching households.

- [Farming and land](missing/farming.md) — F1–F8, from crop trials and nutrients to electric machinery and agrivoltaics.
- [Food security](missing/food-security.md) — F9–F12, from preservation to affordable diets and reserves.
- [Freshwater](missing/freshwater.md) — W1–W8, from basin monitoring to drought allocation.
- [Energy Transition Show reading guide](missing/ets-food-water.md) — four episodes and independent checks.

### Stage 3F — climate science, mitigation and carbon removal

[Start with the global carbon balance and the cement district](missing/climate.md). The 18 candidates bring Stage 3 to 108. Distinguish avoided emissions, atmospheric removal and the obligation to monitor stored carbon.

- [Climate evidence and mitigation](missing/climate-evidence.md) — C1–C9, from observations and models to carbon budgets and non-CO₂ gases.
- [Removal, storage and climate intervention](missing/carbon-removal.md) — C10–C18, from land stewardship to geological storage and solar intervention governance.
- [Energy Transition Show reading guide](missing/ets-climate.md) — eleven episodes and follow-up research.

### Stage 3G — adaptation and ecosystem recovery

[Start with the flood evacuation and outage comparisons](missing/adaptation.md). The 18 candidates bring Stage 3 to 126. Check who reaches safety, who waits longest for services and whether restored habitat functions over time.

- [Adaptation and recovery](missing/adaptation-services.md) — A1–A10, from early assistance through coastal planning, relocation and service continuity.
- [Ecosystems and biodiversity](missing/ecosystems.md) — E1–E8, from intact habitat and connectivity to river and marine recovery.
- [Energy Transition Show reading guide](missing/ets-adaptation.md) — four episodes and independent ecological evidence.

### Stage 3H — economic and institutional innovation

[Start with the household retrofit and carbon dividend budget](missing/institutions.md). The final 18 candidates bring Stage 3 to 144. Separate who pays, what the public budget commits and what resources are actually used.

- [Policy, finance and public services](missing/policy-finance.md) — P1–P9, from carbon pricing and investment to utility governance and housing.
- [Governance and cooperation](missing/governance.md) — P10–P18, from delivery and worker transitions to treaties, wellbeing and long-term obligations.
- [Energy Transition Show reading guide](missing/ets-institutions.md) — ten episodes, follow-up studies and a paired South African case.

### Stage 3 inventory

| Batch | Research IDs | Count |
| --- | --- | ---: |
| [3A · Electricity](missing/electricity.md) | G1–7, N1–6, S1–7 | 20 |
| [3B · Buildings](missing/buildings.md) | B1–16 | 16 |
| [3C · Mobility](missing/mobility.md) | T1–16 | 16 |
| [3D · Industry](missing/industry.md) | I1–18 | 18 |
| [3E · Food and water](missing/food-water.md) | F1–12, W1–8 | 20 |
| [3F · Climate](missing/climate.md) | C1–18 | 18 |
| [3G · Adaptation](missing/adaptation.md) | A1–10, E1–8 | 18 |
| [3H · Institutions](missing/institutions.md) | P1–18 | 18 |
| **Total** | | **144** |

## 4. Design the Earth tree

[Build your own game](SCENARIOS.md#build-your-own-game) describes how players could combine interests in one scenario, delegate other services or use fixed starting assumptions. [Playing and teaching through scenarios](SCENARIOS.md) also covers independent guidance and challenge settings and classroom exercises. These are design proposals, not implemented game modes.

### Stage 4A — technology ontology and design principles

[What belongs in the technology network?](DESIGN.md) distinguishes knowledge, capabilities, projects, institutions and operations. The school solar example tests when ordinary technology is available, where deployment is blocked and why installed capacity does not guarantee a service. The 144 research references are not a target node count.

### Stage 4B — structured database and school pilot

[Run the pilot and tests](earth/README.md). The original [Earth catalogue](earth/catalogue.json) pilot introduced 20 definitions and 14 scoped relationships. The [school scenario](earth/school.json) holds availability, competing installation requests and independent hourly examples. Both have JSON schemas; the validator checks links to the research corpus. The historical graph is unchanged.

### Stage 4C — historical reconciliation (complete)

[Historical crosswalks and review method](earth/README.md#reconciliation) · [Machine-readable decisions](earth/reconciliation.json)

| Batch | Candidates reviewed | Historical entries reviewed | Catalogue size after batch |
| --- | ---: | ---: | ---: |
| 4C.1 · Electricity | 20 | 6 | 63 |
| 4C.2 · Buildings and transportation | 32 | 8 | 127 |
| 4C.3 · Industry, materials and manufacturing | 18 | 12 | 172 |
| 4C.4 · Agriculture, food, water and life sciences | 20 | 13 | 231 |
| 4C.5 · Climate science, adaptation and ecology | 36 | 15 | 309 |
| 4C.6 · Computing, communications, fundamental science and space | 0 | 12 | 333 |
| 4C.7 · Economics, institutions and political philosophy | 18 | 9 | 373 |
| 4C.8 · Endgame and completeness audit | 0 | 2 | 376 |
| **Total** | **144** | **77** | **376** |

**221 of 221 sources reviewed.** The [Stage 4C audit](earth/README.md#stage-4c-audit) found 879 provenance links and no pending or excluded sources. The 376 definitions include the original 20 pilot IDs; they are not 376 research unlocks. At the close of 4C only the school pilot had executable relationships.

The [proposed endgame](earth/README.md#a-shared-assessment-not-a-race) separates current qualification from a record of sustained performance. Several regions can succeed. Review service in every district, cumulative ecological limits, evidence quality, recovery after comparable shocks and funding for the next replacement cycle.

### Stage 4D — dependency relationships

**[4D.1 · Solar, wind and grid connections](earth/README.md#stage-4d--dependency-network) complete.** This first slice brought the network to 377 definitions and 29 relationships. The pilot tests competing construction requests and a one-hour interregional transfer alongside the original school examples. A usable corridor can be inherited; a permit, a queue position or a meter cannot supply electricity.

**[4D.2 · Hydropower, geothermal and civil nuclear generation](earth/README.md#4d2--hydropower-geothermal-and-civil-nuclear-generation) complete.** This slice brought the catalogue to 382 definitions and 56 relationships. [Generation fixtures](earth/generation.py) test water conservation, site and design evidence, and station retirement without erasing other capacity or obligations.

**[4D.3a · Chronological electricity storage](earth/README.md#4d3a--chronological-electricity-storage) complete.** This slice brought the catalogue to 384 definitions and 68 relationships. The [storage pilot](earth/storage.py) carries usable energy between hours and tests charge limits, losses and reserves against the [worked island cases](missing/electricity.md).

**[4D.3b · Thermal storage, hydrogen, demand flexibility and aggregation](earth/README.md#4d3b--thermal-storage-hydrogen-demand-flexibility-and-aggregation) complete.** This slice brought the catalogue to 387 definitions and 91 relationships. The [flexibility tests](earth/test_flexibility.py) show how shifting 2 MWh of real work clears the island’s 1.6 MWh shortage without changing generation, storage or total demand.

**[4D.3c · Grid-forming support, microgrids and reliability](earth/README.md#4d3c--grid-forming-support-microgrids-and-reliability) complete.** This slice brought the catalogue to 391 definitions and 107 relationships. In the [72-hour outage test](earth/test_reliability.py), doubling battery capacity leaves an eight-hour interruption unchanged. Additional supply on the cloudy day prevents it.

**[4D.4a · Building fabric and ventilation](earth/README.md#4d4a--building-fabric-and-ventilation) complete.** This slice brought the catalogue to 395 definitions and 129 relationships. The [building tests](earth/test_envelope.py) reproduce the 100-home heating example from fabric, junction and airflow data, and compare summer shading with winter solar gain.

**[4D.4b · Heat pumps, district heating and thermal storage](earth/README.md#4d4b--heat-pumps-district-heating-and-thermal-storage) complete.** This slice brought the catalogue to 401 definitions and 147 relationships. The [heating tests](earth/test_heating.py) compare tank schedules, feeder reinforcement and heating equipment for 100 homes, plus district heat after internal reuse and losses.

**[4D.4c · Cooling, extreme heat and indoor safety](earth/README.md#4d4c--cooling-extreme-heat-and-indoor-safety) complete.** This slice brought the catalogue to 405 definitions and 166 relationships. The [cooling tests](earth/test_cooling.py) replay the 72-hour outage. The unshaded refuge peaks eight hours after power returns; window shade cuts the number of hourly readings above 30°C from eleven to three.

**[4D.5a · Everyday access](earth/README.md#4d5a--everyday-access) complete.** This slice brought the catalogue to 410 definitions and 192 relationships. The [access tests](earth/test_access.py) compare five ways to serve 120 clinic appointments and show how two timetables can reach the same number of people while excluding different residents.

**[4D.5b · Electric fleets and charging](earth/README.md#4d5b--electric-fleets-and-charging) complete.** This slice brought the catalogue to 416 definitions and 216 relationships. The [vehicle tests](earth/test_vehicles.py) compare clinic bus queues, car charging alongside heating, export with protected travel and mutually exclusive pack retirement routes.

**[4D.5c · Freight, shipping and aviation](earth/README.md#4d5c--freight-shipping-and-aviation) complete.** This slice brought the catalogue to 424 definitions and 244 relationships. The [freight tests](earth/test_freight.py) compare delivered tonnes, chilled receipts, shared rail slots, ferry turnaround and competing demands on a qualified fuel batch.

**[4D.6a · Material reuse and steel](earth/README.md#4d6a--material-reuse-and-steel) complete.** This slice brought the catalogue to 429 definitions and 267 relationships. The [steel tests](earth/test_steel.py) reproduce the 1,000-tonne public works comparison, including a reversal in hydrogen steel’s emissions advantage as electricity gets more carbon-intensive.

**[4D.6b · Cement, concrete and nonferrous recovery](earth/README.md#4d6b--cement-concrete-and-nonferrous-recovery) complete.** This slice brought the catalogue to 436 definitions and 291 relationships. The [materials tests](earth/test_materials.py) separate kiln chemistry from heat, compare lifetime clinker demand, and track qualified steelmaking slag and retired battery metals.

**[4D.6c · Industrial heat, hydrogen and synthesis](earth/README.md#4d6c--industrial-heat-hydrogen-and-synthesis) complete.** This brought the catalogue to 444 definitions and 319 relationships. The [industry tests](earth/test_industry.py) connect factory heat recovery to district heating, share one hydrogen stock across four uses and track carbon through fuel combustion.

**[4D.6d · Industrial capture, shared infrastructure and conversion](earth/README.md#4d6d--industrial-capture-shared-infrastructure-and-conversion) complete.** This brought the catalogue to 450 definitions and 342 relationships. [Transition tests](earth/test_transition.py) distinguish verified storage from atmospheric removal, trace a mill closure across three services and compare bridging options for delayed commissioning.

**[4D.7a · Farming and soil systems](earth/README.md#4d7a--farming-and-soil-systems) complete.** This brought the catalogue to 457 definitions and 367 relationships. [Farming tests](earth/test_farming.py) compare seed portfolios under drought, planting moisture after cover crops and nitrogen and phosphorus balances across a rotation.

**[4D.7b · Livestock, farm machinery and agrivoltaics](earth/README.md#4d7b--livestock-farm-machinery-and-agrivoltaics) complete.** This brought the catalogue to 462 definitions and 395 relationships. [Farm systems tests](earth/test_farm_systems.py) reconcile residue uses and manure phosphorus, schedule charging before rain and compare crop and solar output on equal land.

**[4D.7c · Food security, preservation and affordable diets](earth/README.md#4d7c--food-security-preservation-and-affordable-diets) complete.** This brought the catalogue to 468 definitions and 423 relationships. [Food tests](earth/test_food.py) trace storage losses, verified donations and reserve releases, then compare dietary adequacy across household budgets and shopping routes.

**[4D.7d · Freshwater accounting, irrigation and groundwater](earth/README.md#4d7d--freshwater-accounting-irrigation-and-groundwater) complete.** This brought the catalogue to 474 definitions and 450 relationships. [Water tests](earth/test_water.py) distinguish diversion from depletion, track delayed and degraded returns, and constrain pumping and managed recharge.

**[4D.7e · Safe supply, reuse and drought resilience](earth/README.md#4d7e--safe-supply-reuse-and-drought-resilience) completes 4D.7.** This brought the catalogue to 481 definitions and 484 relationships. [Water service tests](earth/test_water_services.py) compare household delivery, downstream effects of reuse, desalination during power interruptions, storm capacity and drought priorities.

**[4D.8a · Climate observations, carbon balance and regional decisions](earth/README.md#4d8a--climate-observations-carbon-balance-and-regional-decisions) complete.** This brought the catalogue to 487 definitions and 513 relationships. [Climate tests](earth/test_climate.py) cover gaps in observations, the 2023 global carbon balance, archived projections, attribution and water decisions under uncertain rainfall.

**[4D.8b · Emissions inventories and cumulative carbon budgets](earth/README.md#4d8b--emissions-inventories-and-cumulative-carbon-budgets) complete.** This brought the catalogue to 493 definitions and 539 relationships. [Emissions tests](earth/test_emissions.py) compare outsourced production, dated budget revisions and cumulative emissions on paths reaching net zero in the same year.

**[4D.8c · Methane, nitrous oxide and refrigerants](earth/README.md#4d8c--methane-nitrous-oxide-and-refrigerants) complete.** This brought the catalogue to 499 definitions and 564 relationships. [Gas tests](earth/test_gases.py) distinguish detection from repair, compare field and industrial N₂O, and follow recovered refrigerants across borders without double counting releases.

**[4D.8d · Ecosystem carbon, soils and biomass](earth/README.md#4d8d--ecosystem-carbon-soils-and-biomass) complete.** This brought the catalogue to 505 definitions and 595 relationships. [Land tests](earth/test_land.py) distinguish avoided losses from additional uptake, track fire and decay, and compare char and bioenergy with alternative land uses.

**[4D.8e · Engineered removal, storage and liability](earth/README.md#4d8e--engineered-removal-storage-and-liability) complete.** This brought the catalogue to 511 definitions and 618 relationships. [Removal tests](earth/test_removal.py) reproduce the cement district, compare mineral evidence with theoretical capacity, share constrained storage and track a release after insolvency.

**[4D.8f · Climate intervention research and governance](earth/README.md#4d8f--climate-intervention-research-and-governance) complete.** This closes 4D.8 (C1–C18) at 515 definitions and 636 relationships. [Research tests](earth/test_intervention.py) compare regional rainfall and termination risk, require affected-region consent and preserve a path without intervention.

**[4D.9a · Warnings and anticipatory assistance](earth/README.md#4d9a--warnings-and-anticipatory-assistance) complete.** This brought the catalogue to 520 definitions and 657 relationships. [Alert tests](earth/test_alerts.py) distinguish warning receipt, grant delivery and time to act, including false alarms under a shared budget.

**[4D.9b · Accessible evacuation and temporary shelter](earth/README.md#4d9b--accessible-evacuation-and-temporary-shelter) complete.** This brought the catalogue to 525 definitions and 677 relationships. [Evacuation tests](earth/test_evacuation.py) reproduce the riverside flood with shared vehicles, supported boarding, closure deadlines and staffed shelter limits.

**[4D.9c · Heat-health services and worker protection](earth/README.md#4d9c--heat-health-services-and-worker-protection) complete.** This brought the catalogue to 530 definitions and 699 relationships. [Heat tests](earth/test_heat.py) compare paid rest, shift timing and evening refuge access while tracking income, heat exposure and powered care separately.

**[4D.9d · Wildfire and smoke protection](earth/README.md#4d9d--wildfire-and-smoke-protection) complete.** This brought the catalogue to 536 definitions and 722 relationships. [Fire tests](earth/test_fire.py) track maintenance, residual vulnerability, habitat and carbon, then test simultaneous filtration and cooling in one shared refuge.

**[4D.9e · Urban drainage and river flooding](earth/README.md#4d9e--urban-drainage-and-river-flooding) complete.** This brought the catalogue to 542 definitions and 748 relationships. [Flood tests](earth/test_flood.py) show how drainage can shift the peak downstream and verify that identical supplied and simulated flows give the same results in [Two towns, one river](SCENARIOS.md#two-towns-one-river).

**[4D.9f · Coastal protection and adaptive pathways](earth/README.md#4d9f--coastal-protection-and-adaptive-pathways) complete.** This brought the catalogue to 547 definitions and 769 relationships. [Estuary tests](earth/test_coast.py) connect tide and river conditions to operating limits, land availability and review dates. Try [the council exercise](SCENARIOS.md#the-estuary-when-is-waiting-too-late).

**[4D.9g · Managed relocation and receiving communities](earth/README.md#4d9g--managed-relocation-and-receiving-communities) complete.** This brought the catalogue to 552 definitions and 793 relationships. [Relocation tests](earth/test_relocation.py) distinguish accepted offers, permanent moves and outcomes for movers, hosts and those staying. Try [One school place short](SCENARIOS.md#one-school-place-short).

**[4D.9h · Essential-service continuity and recovery logistics](earth/README.md#4d9h--essential-service-continuity-and-recovery-logistics) complete.** This closes A1–A10 at 557 definitions and 817 relationships. [Recovery tests](earth/test_recovery.py) compare repair priorities, shared failures, finite backup and unresolved outages. Try [Who gets the lights back first?](SCENARIOS.md#who-gets-the-lights-back-first).

**[4D.9i · Habitat protection and stewardship](earth/README.md#4d9i--habitat-protection-and-stewardship) complete.** E1 brings the catalogue to 562 definitions and 836 relationships. [Habitat tests](earth/test_habitat.py) separate legal designation, funded care and observed condition. Try [The last meadow or the larger reserve?](SCENARIOS.md#the-last-meadow-or-the-larger-reserve).

**[4D.9j · Habitat connectivity and climate refuges](earth/README.md#4d9j--habitat-connectivity-and-climate-refuges) complete.** E2 brings the catalogue to 566 definitions and 853 relationships. [Connectivity tests](earth/test_connectivity.py) distinguish potential routes from movement, occupancy, recruitment and genetic diversity. Try [Valley or ridge?](SCENARIOS.md#valley-or-ridge).

**[4D.9k · Native regeneration and active restoration](earth/README.md#4d9k--native-regeneration-and-active-restoration) complete.** E3 brings the catalogue to 569 definitions and 872 relationships. [Restoration tests](earth/test_restoration.py) distinguish area treated, survival after drought, natural recruitment and soil function. Try [Plant or let it grow?](SCENARIOS.md#plant-or-let-it-grow).

**4D.9l–p · Ecosystems complete.** The final five [ecosystem topics](missing/ecosystems.md) close 4D.9. The catalogue now has 588 definitions and 946 relationships. The executable examples accompany guided paper scenarios; there is no general game runner yet.

| Topic | Decision | Guided exercise |
|---|---|---|
| [E4 · Conservation collections](earth/README.md#4d9l--conservation-collections-and-species-recovery-decisions) | Represent more origins or secure independent backups | [Which collection survives?](SCENARIOS.md#which-collection-survives) |
| [E5 · River and wetland recovery](earth/README.md#4d9m--river-reconnection-and-wetland-recovery) | Reconnect, protect upstream habitat or address pollution | [What does the barrier do?](SCENARIOS.md#what-does-the-barrier-do) |
| [E6 · Living shorelines](earth/README.md#4d9n--living-shorelines-and-coastal-migration-space) | Reserve migration space and assess neighbouring risk | [Room for the marsh](SCENARIOS.md#room-for-the-marsh) |
| [E7 · Fisheries](earth/README.md#4d9o--fisheries-recovery-and-marine-protection) | Shift fishing effort or fund alternative work | [Where did the boats go?](SCENARIOS.md#where-did-the-boats-go) |
| [E8 · Reef resilience](earth/README.md#4d9p--reef-resilience-and-marine-heat-monitoring) | Reconsider recovery goals after successive heatwaves | [Has the reef returned?](SCENARIOS.md#has-the-reef-returned) |

**[4D.10a · Field reporting and usable warning time](earth/README.md#4d10a--field-reporting-and-usable-warning-time) complete.** Computing and fundamental science begins with 592 definitions and 959 relationships. [Reporting tests](earth/test_reporting.py) link gauge quality and delivery delays to actual evacuation capacity. Try [One more trip](SCENARIOS.md#one-more-trip).

**[4D.10b · Shared Earth observations and instrument continuity](earth/README.md#4d10b--shared-earth-observations-and-instrument-continuity) complete.** The catalogue now has 595 definitions and 973 relationships. [Observatory tests](earth/test_observatory.py) separate archive custody, instrument overlap, renewal and field corroboration. Try [Did the drought ease?](SCENARIOS.md#did-the-drought-ease).

**[4D.10c · Forecasting, machine learning and decision quality](earth/README.md#4d10c--forecasting-machine-learning-and-decision-quality) complete.** The catalogue has 597 definitions and 984 relationships. [Forecast tests](earth/test_forecasting.py) compare probability scores, electricity use and timely help under one seasonal budget per method. Try [Which warning would you buy?](SCENARIOS.md#which-warning-would-you-buy).

**[4D.10d · Public information and accessible digital assistance](earth/README.md#4d10d--public-information-and-accessible-digital-assistance) complete.** The catalogue has 601 definitions and 998 relationships. [Guidance tests](earth/test_guidance.py) compare digital answers, translated notices and staffed assistance against real transport and refuge constraints. Try [The library is closed](SCENARIOS.md#the-library-is-closed).

**[4D.10e · Predictive maintenance and asset diagnostics](earth/README.md#4d10e--predictive-maintenance-and-asset-diagnostics) complete.** The catalogue has 604 definitions and 1,012 relationships. [Maintenance tests](earth/test_maintenance.py) compare four strategies against the same pump failures, crew and spare stock. Try [One crew, two alarms](SCENARIOS.md#one-crew-two-alarms).

**[4D.10f · Computing efficiency, accelerators and rebound effects](earth/README.md#4d10f--computing-efficiency-accelerators-and-rebound-effects) complete.** The catalogue has 608 definitions and 1,026 relationships. [Computing tests](earth/test_computing.py) compare useful output, metered electricity, water limits and equipment emissions. Try [Where did the savings go?](SCENARIOS.md#where-did-the-savings-go).

**[4D.10g · Quantum sensing and experimental computing](earth/README.md#4d10g--quantum-sensing-and-experimental-computing) complete.** The catalogue has 611 definitions and 1,040 relationships. [Trial tests](earth/test_quantum.py) show how a city can save an excavation while a laboratory rejects a faster but costlier method. Try [Which quantum project should we fund?](SCENARIOS.md#which-quantum-project-should-we-fund).

**[4D.10h · Fundamental science and long-term research](earth/README.md#4d10h--fundamental-science-and-long-term-research) complete.** The catalogue has 615 definitions and 1,049 relationships. [Research tests](earth/test_research.py) separate fellowship continuity, completed training and verified reuse from urgent modelling work. Try [Who stays through the flood year?](SCENARIOS.md#who-stays-through-the-flood-year).

**[4D.10i · Space infrastructure and frontier energy research](earth/README.md#4d10i--space-infrastructure-and-frontier-energy-research) completes 4D.10.** The catalogue has 620 definitions and 1,059 relationships. [Frontier tests](earth/test_frontier.py) separate satellite service gaps from orbital power studies. Try [Power by the deadline](SCENARIOS.md#power-by-the-deadline).

**[4D.11a · Carbon charges and household dividends](earth/README.md#4d11a--carbon-charges-and-household-dividends) complete.** Economics and institutions begins with 624 definitions and 1,071 relationships. [Levy tests](earth/test_levy.py) reconcile actual receipts, renovation grants, household cash changes and outstanding claims. Try [One levy, two promises](SCENARIOS.md#one-levy-two-promises).

**[4D.11b · Emissions caps and allowance markets](earth/README.md#4d11b--emissions-caps-and-allowance-markets) complete.** The catalogue has 627 definitions and 1,081 relationships. [Registry tests](earth/test_allowances.py) track auctions, transfers, surrender, retirement and banking separately from physical emissions. Try [Who gets the spare hundred?](SCENARIOS.md#who-gets-the-spare-hundred).

**[4D.11c · Performance standards and phase-out schedules](earth/README.md#4d11c--performance-standards-and-phase-out-schedules) complete.** The catalogue has 630 definitions and 1,091 relationships. [Phase-out tests](earth/test_phaseout.py) compare sales restrictions, compulsory retirement and measured performance under limited inspection and installation capacity. Try [A deadline is not a heater](SCENARIOS.md#a-deadline-is-not-a-heater).

**[4D.11d · Development banks, guarantees and currency risk](earth/README.md#4d11d--development-banks-guarantees-and-currency-risk) complete.** The catalogue has 635 definitions and 1,102 relationships. [Finance tests](earth/test_finance.py) separate approvals, loans, guarantee calls and additional projects under shared delivery constraints. Try [Who carries the currency risk?](SCENARIOS.md#who-carries-the-currency-risk).

**[4D.11e · Long-term contracts, green bonds and procurement](earth/README.md#4d11e--long-term-contracts-green-bonds-and-procurement) complete.** The catalogue has 639 definitions and 1,113 relationships. [Procurement tests](earth/test_procurement.py) distinguish debt service, commissioned capacity and accepted steel deliveries. Try [What did the green bond buy?](SCENARIOS.md#what-did-the-green-bond-buy).

**[4D.11f · Utility governance and electricity tariffs](earth/README.md#4d11f--utility-governance-and-electricity-tariffs) complete.** The catalogue has 643 definitions and 1,124 relationships. [Tariff tests](earth/test_tariffs.py) compare household bills, arrears, service gaps and maintenance funding under four rate designs. Try [Who pays for the wires?](SCENARIOS.md#who-pays-for-the-wires).

**[4D.11g · Cooperative and community ownership](earth/README.md#4d11g--cooperative-and-community-ownership) complete.** The catalogue has 646 definitions and 1,134 relationships. [Ownership tests](earth/test_ownership.py) compare voting rights, construction overruns, reserves and household income from the same wind farm. Try [Whose wind farm?](SCENARIOS.md#whose-wind-farm).

**[4D.11h · Essential services and household income protection](earth/README.md#4d11h--essential-services-and-household-income-protection) complete.** The catalogue has 649 definitions and 1,146 relationships. [Benefit tests](earth/test_benefits.py) compare cash assistance, offline access, medical power continuity and finite emergency supply. Try [Paid but still without power](SCENARIOS.md#paid-but-still-without-power).

**[4D.11i · Rental incentives and renovation finance](earth/README.md#4d11i--rental-incentives-and-renovation-finance) completes P1–P9.** The catalogue has 652 definitions and 1,158 relationships. [Rental tests](earth/test_rentals.py) follow the original household separately from the renovated building and reconcile advances on sale. Try [Who keeps the savings?](SCENARIOS.md#who-keeps-the-savings).

**Next: 4D.11j — public delivery and regulatory capacity.** Compare staffing, contractor dependence, rework and backlogs under a fixed workload. See the [remaining roadmap](HANDOFF.md#provisional-roadmap).
