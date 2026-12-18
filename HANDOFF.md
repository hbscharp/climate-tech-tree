# Earth 2100 — how to resume

Start with the [research index and review method](README.md). The project asks two different questions: how did the 1999 game's predictions fare, and what capabilities would let an Earth society flourish within environmental limits through 2100? Keep the historical record separate from the original game design proposals.

## Current checkpoint

**Stages 1–3, [4A](DESIGN.md), 4B, [4C](earth/README.md#reconciliation) and [4D through 4D.11i](earth/README.md#stage-4d--dependency-network) complete. Next: 4D.11j — public delivery and regulatory capacity.** Work in stages and update this checkpoint and the README after each batch. The Git root is `climate-tech-tree/`; the original installation and scraped wiki are outside it.

[Stage 4C audit](earth/README.md#stage-4c-audit): 144/144 candidates and 77/77 historical entries. Current snapshot: 652 definitions, 1,199 provenance links and 1,158 relationships touching 634 definitions (14 original, 15 in 4D.1, 27 in 4D.2, 12 in 4D.3a, 23 in 4D.3b, 16 in 4D.3c, 22 in 4D.4a, 18 in 4D.4b, 19 in 4D.4c, 26 in 4D.5a, 24 in 4D.5b, 28 in 4D.5c, 23 in 4D.6a, 24 in 4D.6b, 28 in 4D.6c, 23 in 4D.6d, 25 in 4D.7a, 28 in 4D.7b, 28 in 4D.7c, 27 in 4D.7d, 34 in 4D.7e, 29 in 4D.8a, 26 in 4D.8b, 25 in 4D.8c, 31 in 4D.8d, 23 in 4D.8e, 18 in 4D.8f, 21 in 4D.9a, 20 in 4D.9b, 22 in 4D.9c, 23 in 4D.9d, 26 in 4D.9e, 21 in 4D.9f, 24 in 4D.9g, 24 in 4D.9h, 19 in 4D.9i, 17 in 4D.9j, 19 in 4D.9k, 16 in 4D.9l, 16 in 4D.9m, 14 in 4D.9n, 12 in 4D.9o, 16 in 4D.9p, 13 in 4D.10a, 14 in 4D.10b, 11 in 4D.10c, 14 in 4D.10d, 14 in 4D.10e, 14 in 4D.10f, 14 in 4D.10g, 9 in 4D.10h, 10 in 4D.10i, 12 in 4D.11a, 10 in 4D.11b, 10 in 4D.11c, 11 in 4D.11d, 11 in 4D.11e, 11 in 4D.11f, 10 in 4D.11g, 12 in 4D.11h and 12 in 4D.11i). Provenance is not dependency. Run `.venv/Scripts/python.exe earth/validate.py --audit --pending`, `earth/pilot.py` and `-m unittest discover -s earth -v` with the repository virtual environment. Current suite: 767 tests.

**4D.3c checkpoint:** the [72-hour case](earth/README.md#4d3c--grid-forming-support-microgrids-and-reliability) separates tested islanding from actual supply. `earth/test_reliability.py` verifies that extra empty capacity does not avert eight hours without critical electricity. The original school snapshots are unchanged. Electrical service alone does not establish safe indoor conditions.

**4D.4a checkpoint:** [building fabric and ventilation](earth/README.md#4d4a--building-fabric-and-ventilation) covers B1–B8. `earth/test_envelope.py` derives 300/600 and 225/450 kW thermal for 100 homes before/after renovation. No blanket renovation bonus. `design_load` gives steady requirements, not delivered heat or a temperature trajectory.

**4D.4b checkpoint:** [heating schedules](earth/README.md#4d4b--heat-pumps-district-heating-and-thermal-storage) reproduce the 100-home cases. A 200 kWh thermal tank fits the renovated homes on 200 kW; a 600 kWh tank allows a 150 kW peak. `earth/heating.py` accounts separately for cycle and standing losses. District heat after internal reuse must be reconciled with I11/I17 later.

**4D.4c checkpoint:** the [heatwave replay](earth/README.md#4d4c--cooling-extreme-heat-and-indoor-safety) uses hourly `critical_served_kwh` from the shared 72-hour outage. Compare hourly closing temperatures, not universal safety limits. The unshaded refuge peaks at hour 56, eight hours after electricity returns. `earth/test_cooling.py` also covers cold storage, chilled mains, smoke, staffing and access. Allocation is one-way; no feedback to battery dispatch.

**4D.5a checkpoint:** [everyday access](earth/README.md#4d5a--everyday-access) covers T1–T8. `earth/test_access.py` reproduces the five 120-appointment comparisons. `audit_day` allocates complete trips in order and counts every scheduled vehicle movement once. Bookings are not observed visits. `flat_recharge` is only an aggregate screen; meter values already include charging losses.

**4D.5b checkpoint:** [electric fleets and charging](earth/README.md#4d5b--electric-fleets-and-charging) covers T9–T10. `earth/vehicles.py` uses physical pack IDs, whole-hour bays and battery-side trip energy. Carry the returned registry forward. Export protects all trips declared in the supplied horizon. `earth/test_vehicles.py` couples the clinic fleet to real heating rows; the larger tank and earlier charging both work under different schedules.

**4D.5c checkpoint:** [freight, shipping and aviation](earth/README.md#4d5c--freight-shipping-and-aviation) covers T11–T16. `earth/test_freight.py` links truck dispatch to battery and cold-room records. Rail paths and port capacity are shared. Reconcile qualified fuel allocations with I15 production later; unallocated demand is not supply.

**4D.6a checkpoint:** [material reuse and steel](earth/README.md#4d6a--material-reuse-and-steel) covers I1–I6. `earth/steel.py` screens one proposal, not actual dispatch. Share arc furnace output across scrap and primary iron. Route electricity already includes electrolysis. Hold reuse and scrap constant to isolate the primary-route emissions crossover. `earth/test_steel.py` reproduces all four public works portfolios.

**4D.6b checkpoint:** [cement, concrete and nonferrous recovery](earth/README.md#4d6b--cement-concrete-and-nonferrous-recovery) covers I7–I10. `earth/materials.py` separates kiln chemistry from heat, counts lifetime placements and limits recovered clinker to qualified material from completed compatible steel heats. The battery registry transitions `recycling` to `processed`; keep qualified, off-grade and lost metal separate.

**4D.6c checkpoint:** [industrial heat, hydrogen and synthesis](earth/README.md#4d6c--industrial-heat-hydrogen-and-synthesis) covers I11–I15. `earth/industry.py` links internal heat use to district exports and electrolyser headroom. Preserve one H₂ inventory across competing withdrawals; do not add electrolysis twice to steel factors. Carbon in fuel is temporary, not durable removal.

**4D.6d checkpoint:** [industrial capture, shared infrastructure and conversion](earth/README.md#4d6d--industrial-capture-shared-infrastructure-and-conversion) completes I16–I18. `earth/transition.py` separates retained and verified process CO₂ from removal. Compare annual schedules at equal deliveries. Mill closure tests reuse heat, rail and clinker fixtures. Defer wider monitoring and liability to 4D.8.

**4D.7a checkpoint:** [farming and soil systems](earth/README.md#4d7a--farming-and-soil-systems) covers F1–F5. `earth/farming.py` tests seed and moisture limits, planted-area fixation, approved recovery and separate N/P balances. Carry net closing stocks, not gross fixation. Apply each delivery only once.

**4D.7b checkpoint:** [livestock, farm machinery and agrivoltaics](earth/README.md#4d7b--livestock-farm-machinery-and-agrivoltaics) completes F6–F8. `earth/farm_systems.py` separates feed from fuel and cover, routes collected P through recovery, and checks electrical duties and shared parcel output. A pump shift can increase completed work and total electricity. Count delivered solar once after curtailment.

**4D.7c checkpoint:** [food security, preservation and affordable diets](earth/README.md#4d7c--food-security-preservation-and-affordable-diets) covers F9–F12. `earth/food.py` separates planting seed, expiring reserves, sequential losses, verified donations and household purchases. Adequate days depend on stock, affordability, travel, preparation and the nutrients actually eaten.

**4D.7d checkpoint:** [freshwater accounting, irrigation and groundwater](earth/README.md#4d7d--freshwater-accounting-irrigation-and-groundwater) covers W1–W3. `earth/water.py` uses m³, not million m³. Carry `Stores` forward; distinguish usable supply from physical gauge flow, and verified recharge from gross transfers. Pumping uses only allocated pump energy. Check diversion and downstream service independently.

**4D.7e checkpoint:** [safe supply, reuse and drought resilience](earth/README.md#4d7e--safe-supply-reuse-and-drought-resilience) completes W4–W8 and all 20 Stage 3E candidates. `earth/water_services.py` separates metered delivery from verified service, reuse from displaced freshwater, product storage from electricity and environmental flow from tank withdrawals. Carry actual spill, releases and service gaps into later assessments.

**4D.8a checkpoint:** [climate observations, carbon balance and regional decisions](earth/README.md#4d8a--climate-observations-carbon-balance-and-regional-decisions) covers C1–C4. `earth/climate.py` separates coverage from weather, annual GtC flows from allowances, and forcing mismatch from model error. Attribution frequencies are not operational forecasts or scenario weights. Water replays use equal opening stocks and explicit pre-releases.

**4D.8b checkpoint:** [inventories and cumulative budgets](earth/README.md#4d8b--emissions-inventories-and-cumulative-carbon-budgets) covers C5–C6. `earth/emissions.py` allocates direct source tonnes once, distinguishes report vintages and integrates linear rates including temporary budget exceedances. Only complete net anthropogenic CO₂ inventories roll the ledger forward. Natural sinks, CO₂-equivalent and projected removals are not extra credits or debits.

**4D.8c checkpoint:** [methane, nitrous oxide and refrigerants](earth/README.md#4d8c--methane-nitrous-oxide-and-refrigerants) covers C7–C9. `earth/gases.py` separates survey coverage, confirmation and completed repair, converts field N₂O-N by 44/28 and carries a named refrigerant bank through changes of custody. Record actual releases in tonnes per gas via `earth/emissions.py`; do not post recovery or lifetime decay as a CO₂ credit.

**4D.8d checkpoint:** [ecosystem carbon, soils and biomass](earth/README.md#4d8d--ecosystem-carbon-soils-and-biomass) covers C10–C13. `earth/land.py` compares physical drawdown with alternative stock changes, routes residue surplus once and keeps CH₄ distinct. `earth/transition.py` now shares `storage_route` across kiln and biomass; do not count regrowth twice or treat storage as automatic certified removal.

**4D.8e checkpoint:** [engineered removal, storage and liability](earth/README.md#4d8e--engineered-removal-storage-and-liability) covers C14–C17. `earth/removal.py` shares a hub across origins, separates mineral and air retention from eligible claims and tracks custody after retirement. The [cement district](missing/climate.md) balances in 2050 but books a 60 t release in 2080 despite insolvency. Never count stored industrial carbon as removal or repair funding as replacement.

**4D.8f checkpoint:** [climate intervention research and governance](earth/README.md#4d8f--climate-intervention-research-and-governance) closes 4D.8 (C1–C18). `earth/intervention.py` compares matched regional snapshots only after review. Research can be refused or halted. No deployment, carbon credit or requirement for other actions. A research halt is distinct from modelled termination.

**4D.9a checkpoint:** [warnings and anticipatory assistance](earth/README.md#4d9a--warnings-and-anticipatory-assistance) covers A1. `earth/alerts.py` separates trigger, accessible contact, delegated authority, whole grants and remaining action time. Carry remaining funds across events. The 480-person example shares A2’s population, not its travel assumptions.

**4D.9b checkpoint:** [accessible evacuation and temporary shelter](earth/README.md#4d9b--accessible-evacuation-and-temporary-shelter) covers A2. `earth/evacuation.py` reproduces the [worked flood](missing/adaptation.md) using named vehicle and driver rosters, complete cycles and shared reception capacity. A separate A1 replay admits 400 despite 480 timely grants. Callers keep ordinary T6 schedules separate from evacuated loads.

**4D.9c checkpoint:** [heat-health services and worker protection](earth/README.md#4d9c--heat-health-services-and-worker-protection) covers A3. `earth/heat.py` compares shift timing, paid rest and evening refuge access. `audit_day` now optionally reserves shared places with both journeys. A cool room does not guarantee powered care. See the evening exercise in [SCENARIOS.md](SCENARIOS.md).

**4D.9d checkpoint:** [wildfire and smoke protection](earth/README.md#4d9d--wildfire-and-smoke-protection) covers A4–A5. `earth/fire.py` selects supplied local fire footprints, posts carbon once via C10 and reuses A3 bookings for a shared refuge. Count simultaneous particle and temperature passes, not separate service totals.

**4D.9e checkpoint:** [urban drainage and river flooding](earth/README.md#4d9e--urban-drainage-and-river-flooding) covers A6–A7. `earth/flood.py` uses W7 `catchment` in `earth/water_services.py`, carries flood stocks forward and compares supplied versus simulated hourly flows at a common gauge. [Two towns, one river](SCENARIOS.md#two-towns-one-river) exercises module substitution without a general scenario runner.

**4D.9f checkpoint:** [coastal protection and adaptive pathways](earth/README.md#4d9f--coastal-protection-and-adaptive-pathways) covers A8. `earth/coast.py` accepts one A7 hydrograph, checks marine and inland failures separately and distinguishes survey completion, securing land, decision and commissioning. [The Estuary](SCENARIOS.md#the-estuary-when-is-waiting-too-late) compares conditional futures, not predictions.

**4D.9g checkpoint:** [managed relocation and receiving communities](earth/README.md#4d9g--managed-relocation-and-receiving-communities) covers A9. `earth/relocation.py` checks voluntary whole-household moves against shared resources and follows movers, hosts and those staying. [One school place short](SCENARIOS.md#one-school-place-short) compares additional capacity with actual exposure and care outcomes.

**4D.9h checkpoint:** [essential-service continuity and recovery logistics](earth/README.md#4d9h--essential-service-continuity-and-recovery-logistics) closes A1–A10. `earth/recovery.py` reproduces the [two repair plans](missing/adaptation.md), separates household-hours from critical service gaps and checks mutual aid, spares and shared failures. [Who gets the lights back first?](SCENARIOS.md#who-gets-the-lights-back-first) is the seventh guided exercise. Natural Git checkpoint before ecosystems.

**4D.9i checkpoint:** [E1 habitat protection and stewardship](earth/README.md#4d9i--habitat-protection-and-stewardship) separates designation, annual care and survey evidence in [habitat.py](earth/habitat.py). The eighth exercise, [The last meadow or the larger reserve?](SCENARIOS.md#the-last-meadow-or-the-larger-reserve), tests how missing or adverse neighbouring observations affect a landscape claim.

**4D.9j checkpoint:** [E2 habitat connectivity and climate refuges](earth/README.md#4d9j--habitat-connectivity-and-climate-refuges) in [connectivity.py](earth/connectivity.py) takes E1’s remaining funds and field days or an equivalent allowance. [Valley or ridge?](SCENARIOS.md#valley-or-ridge) is the ninth exercise. Maintain links once, assess each species and climate independently and compare with repeat surveys.

**4D.9k checkpoint:** [E3 native regeneration and active restoration](earth/README.md#4d9k--native-regeneration-and-active-restoration) in [restoration.py](earth/restoration.py) uses the remaining E2 budget or a standalone allowance. [Plant or let it grow?](SCENARIOS.md#plant-or-let-it-grow) is the tenth exercise. Diagnose site constraints before allocating care and nursery stock. Compare marked survivors, natural recruits, native cover and soil function independently of carbon stocks.

**4D.9l–p checkpoint:** E4–E8 complete the [ecosystems series](missing/ecosystems.md). The eight ecosystem batches add 31 definitions, 129 relationships and 91 tests after A10. All E-sourced definitions participate. The ecosystem checkpoint (`e124f50`) brought the guided exercises to fifteen; the final five of that batch are below.

| Batch | Executable boundary | Scenario |
|---|---|---|
| [4D.9l · E4](earth/conservation.py) | Viable origins and independent backups; review eligibility is not wild recovery | [Which collection survives?](SCENARIOS.md#which-collection-survives) |
| [4D.9m · E5](earth/wetlands.py) | Check lost barrier services and compare degraded and intact sites; A7 can supply peak depth | [What does the barrier do?](SCENARIOS.md#what-does-the-barrier-do) |
| [4D.9n · E6](earth/shoreline.py) | A8 tide, barrier and land motion; confirm habitat before crediting wave attenuation | [Room for the marsh](SCENARIOS.md#room-for-the-marsh) |
| [4D.9o · E7](earth/fisheries.py) | E6 landing access constrains both grounds; F12 assesses affordable diets | [Where did the boats go?](SCENARIOS.md#where-did-the-boats-go) |
| [4D.9p · E8](earth/reef.py) | Matched surveys across shared heat events; restored cover need not restore the community | [Has the reef returned?](SCENARIOS.md#has-the-reef-returned) |

**4D.10a checkpoint:** [Field reporting and usable warning time](earth/README.md#4d10a--field-reporting-and-usable-warning-time) links [reporting.py](earth/reporting.py) to A1 and A2. [One more trip](SCENARIOS.md#one-more-trip) is the sixteenth guided exercise. Replace the supplied forecast once; keep local outreach, fleet and shelter limits independent of telemetry.

**4D.10b checkpoint:** [Shared Earth observations and instrument continuity](earth/README.md#4d10b--shared-earth-observations-and-instrument-continuity) separates archive custody, overlap and renewal in [observatory.py](earth/observatory.py). [Did the drought ease?](SCENARIOS.md#did-the-drought-ease) is the seventeenth exercise. An instrument change can reverse the apparent direction of a trend. Preserve raw, comparable and field-confirmed values separately; never change W1 storage from a coverage gap.

**4D.10c checkpoint:** [Forecasting and decision quality](earth/README.md#4d10c--forecasting-machine-learning-and-decision-quality) compares supplied physical, learned and blended forecasts with [A1 assistance](earth/alerts.py). [Which warning would you buy?](SCENARIOS.md#which-warning-would-you-buy) is exercise 18. Score common outputs but count costs and outcomes on every case. The seasonal budget carries across districts and resets only between alternatives.

**4D.10d checkpoint:** [Public information and accessible digital assistance](earth/README.md#4d10d--public-information-and-accessible-digital-assistance) links [guidance.py](earth/guidance.py) to the existing A3 refuge and transport checks. [The library is closed](SCENARIOS.md#the-library-is-closed) is exercise 19. Keep the directory separate from actual operating conditions. Direct calls and referrals share one adviser; five correct answers can still mean only four feasible visits.

**4D.10e checkpoint:** [Predictive maintenance and asset diagnostics](earth/README.md#4d10e--predictive-maintenance-and-asset-diagnostics) in [maintenance.py](earth/maintenance.py) shares one roster and stock between preventive work and emergency repairs. [One crew, two alarms](SCENARIOS.md#one-crew-two-alarms) is exercise 20. Use supplied alarms, not future failure times, to dispatch. A10 checks redundant routes; W4 checks pressure-dependent verified service.

**4D.10f checkpoint:** [Computing efficiency and rebound](earth/README.md#4d10f--computing-efficiency-accelerators-and-rebound-effects) in [computing.py](earth/computing.py) replaces 4D.10c run energy and delay rather than adding a second meter. [Where did the savings go?](SCENARIOS.md#where-did-the-savings-go) is exercise 21. Compare matching useful outputs first; report expansion, idle loads and one-time equipment impacts separately.

**4D.10g checkpoint:** [Quantum trials](earth/README.md#4d10g--quantum-sensing-and-experimental-computing) in [quantum.py](earth/quantum.py) keep audit findings out of dispatch and charge failed attempts without awarding production. Exercise 22, [Which quantum project should we fund?](SCENARIOS.md#which-quantum-project-should-we-fund), supports two independent decisions.

**4D.10h checkpoint:** [Fundamental science](earth/README.md#4d10h--fundamental-science-and-long-term-research) in [research.py](earth/research.py) separates renewal decisions from evidence review. Exercise 23, [Who stays through the flood year?](SCENARIOS.md#who-stays-through-the-flood-year), trades urgent modelling against uninterrupted placements. Archived methods remain reviewable after a funding lapse.

**4D.10i checkpoint — 4D.10 complete:** [Space infrastructure](earth/README.md#4d10i--space-infrastructure-and-frontier-energy-research) in [frontier.py](earth/frontier.py) separates usable services from speculative generation. Exercise 24, [Power by the deadline](SCENARIOS.md#power-by-the-deadline), uses storage dispatch, finite backup and orbital duties. A study generates no electricity and does not gate terrestrial projects or authorise solar intervention.

**4D.11a checkpoint:** [Carbon charges](earth/README.md#4d11a--carbon-charges-and-household-dividends) in [levy.py](earth/levy.py) reproduce the [institutions study](missing/institutions.md). Exercise 25, [One levy, two promises](SCENARIOS.md#one-levy-two-promises), separates 17,000 in outside funding from 15,000 in net resource cost. Use actual post-work tonnes once, not the levy as a physical multiplier.

**4D.11b checkpoint:** [Emissions caps](earth/README.md#4d11b--emissions-caps-and-allowance-markets) in [allowances.py](earth/allowances.py) use direct CO₂ from one registered source per operator. Exercise 26, [Who gets the spare hundred?](SCENARIOS.md#who-gets-the-spare-hundred), links renovation to annual banking and surrender. Preserve account deficits, keep private trades out of treasury receipts and never count cancellation as removal.

**4D.11c checkpoint:** [Phase-out schedules](earth/README.md#4d11c--performance-standards-and-phase-out-schedules) in [phaseout.py](earth/phaseout.py) separate inspection, funding, installation and service. Exercise 27, [A deadline is not a heater](SCENARIOS.md#a-deadline-is-not-a-heater), contrasts a ten-year early retirement with conversion and a sales restriction. A compliant pump can still leave half the heat demand unmet.

**4D.11d checkpoint:** [Development finance](earth/README.md#4d11d--development-banks-guarantees-and-currency-risk) in [finance.py](earth/finance.py) separates cash, exposure, draw, functioning assets and repayment. Exercise 28, [Who carries the currency risk?](SCENARIOS.md#who-carries-the-currency-risk), compares simultaneous calls with available cash. Include unfunded neighbours in the baseline when a grant shifts a scarce installation slot.

**4D.11e checkpoint:** [Procurement](earth/README.md#4d11e--long-term-contracts-green-bonds-and-procurement) in [procurement.py](earth/procurement.py) keeps debt separate from accepted deliveries. Exercise 29, [What did the green bond buy?](SCENARIOS.md#what-did-the-green-bond-buy), compares refinancing and commissioning, then indexed steel orders. Use qualified plant output once; accepted emissions are a subset of production emissions.

**4D.11f checkpoint:** [Utility tariffs](earth/README.md#4d11f--utility-governance-and-electricity-tariffs) in [tariffs.py](earth/tariffs.py) separate billing from collection, maintenance funding and physical access. Exercise 30, [Who pays for the wires?](SCENARIOS.md#who-pays-for-the-wires), holds service constant before replaying self-supply and flexible demand. Import dedicated bus readings once, not shared network totals per home.

**4D.11g checkpoint:** [Community ownership](earth/README.md#4d11g--cooperative-and-community-ownership) in [ownership.py](earth/ownership.py) separates entry, votes, equity, project reserves and distributions. Exercise 31, [Whose wind farm?](SCENARIOS.md#whose-wind-farm), compares members and non-members. A dividend changes income, not metered service or existing arrears.

**4D.11h checkpoint:** [Essential services](earth/README.md#4d11h--essential-services-and-household-income-protection) in [benefits.py](earth/benefits.py) compare prepaid electricity access, household-hours and medical interruptions. Exercise 32, [Paid but still without power](SCENARIOS.md#paid-but-still-without-power), includes an offline claimant outside the utility register. Emergency supply has a separate physical limit.

**4D.11i checkpoint — P1–P9 complete:** [Rental renovations](earth/README.md#4d11i--rental-incentives-and-renovation-finance) in [rentals.py](earth/rentals.py) separate capital, commissioning and original tenant outcomes. Exercise 33, [Who keeps the savings?](SCENARIOS.md#who-keeps-the-savings), compares rent conditions, moves and competing crew priorities. Never substitute a new tenant's bill for missing follow-up.

**Suggested 4D.11j:** begin [P10–P18](missing/governance.md) with public delivery and regulatory capacity. Compare staff, delegated work, rework, missing surveys and contractor failure under the same budget. Link delivery capacity to existing queues without allocating staff twice. Keep state outside the graph and leave progression to 4E, inherited regional state to 4F and full reachability to 4G.

[Endgame proposal](earth/README.md#a-shared-assessment-not-a-race): `Thresh` and `TranT` are analogies for shared assessment and repeatable durability review. The reporting compact, evidence check and durability review are reusable definitions. Scenario-specific qualification and victory tests are not technologies. The ten-year lookback and recovery deadlines are illustrative; no endgame simulation has been implemented.

**Playability direction (4E–5):** [Build your own game](SCENARIOS.md#build-your-own-game) makes selectable, composable interests a first-class play mode alongside guided scenarios and offline educational packs. Separate scope from difficulty. Test swapping fixed timetables and power allowances for delegated or player-controlled services without changing outcomes for identical inputs or double-counting assets. Test the one-investment flood decision on paper, then the school feeder, before specifying a general scenario runner. This is a proposal, not an implemented mode. Continue 4D.11j next.

## Research workflow

- Use [3A](missing/electricity.md) for the overview, comparison bands and worked-example format. Add grouped catalogues and an [ETS guide](missing/ets-electricity.md) under `missing/`. Link relevant retrospectives. Check original facilities and improvements before calling something absent.
- Search the user's Energy Transition Show notes **read-only** at `C:/src/attic/ETS/eps/episodes` if available. Recursively search `episode-*.md` (UTF-8) by filename and content. The eight `missing/ets-*.md` guides record the selected readings for Stage 3. Match episode titles, dates and public URLs to frontmatter. Follow leads to papers or statistics; distinguish observations from model results. Do not copy the archive into the project.
- Record maturity, infrastructure, materials, skills, timing, maintenance, alternatives, environmental costs and who benefits. Separate knowing how from being able to build, operate and renew. Regions can inherit capabilities. Track actual services and absolute impacts, not equipment purchases. Avoid counting the same asset twice.
- Check relative links, unique IDs, citations and example arithmetic. Label illustrative assumptions and scenario dates. Preserve the original installation; `smac.json` and `index.md` are generated historical data, not the new tree.

## Provisional roadmap

| Stage | Focus |
| --- | --- |
| 4A | [Technology ontology and design principles](DESIGN.md) — complete |
| 4B | [Structured database, schemas and school pilot](earth/README.md) — complete |
| 4C.1 | Electricity and reconciliation format — complete |
| 4C.2 | Buildings and transportation — complete |
| 4C.3 | Industry, materials and manufacturing — complete |
| 4C.4 | Agriculture, food, water and life sciences — complete |
| 4C.5 | Climate science, adaptation and ecology — complete |
| 4C.6 | Computing, communications, fundamental science and space — complete |
| 4C.7 | Economics, institutions and political philosophy — complete |
| 4C.8 | Endgame and completeness audit — complete |
| 4D | Connect prerequisites, alternatives, complementary investments and shared constraints — in progress |
| 4D.1 | Solar, wind and grid connections — complete |
| 4D.2 | Hydropower, geothermal and civil nuclear generation — complete |
| 4D.3a | Chronological electricity storage — complete |
| 4D.3b | Thermal storage, hydrogen, demand flexibility and aggregation — complete |
| 4D.3c | Grid-forming support, microgrids and reliability — complete |
| 4D.4a | Building fabric and ventilation — complete |
| 4D.4b | Heat pumps, district heating and thermal storage — complete |
| 4D.4c | Cooling, extreme heat, indoor safety and resilient buildings — complete |
| 4D.5a | Everyday access — complete |
| 4D.5b | Electric road fleets, charging and grid integration — complete |
| 4D.5c | Freight, logistics, shipping and aviation — complete |
| 4D.6a | Material efficiency, repair, scrap grading and steel — complete |
| 4D.6b | Cement, concrete and nonferrous recovery — complete |
| 4D.6c | Industrial heat, hydrogen, ammonia and synthetic fuels — complete |
| 4D.6d | Industrial carbon capture, infrastructure and conversion — complete |
| 4D.7a | Farming and soil systems — complete |
| 4D.7b | Livestock, farm machinery and agrivoltaics — complete |
| 4D.7c | Food security, distribution, preservation and nutrition — complete |
| 4D.7d | Freshwater accounting, irrigation and allocation — complete |
| 4D.7e | Treatment, reuse, desalination and drought resilience — complete |
| 4D.8a | Climate observations, carbon-cycle evidence and modelling — complete |
| 4D.8b | Emissions inventories and cumulative carbon budgets — complete |
| 4D.8c | Methane, nitrous oxide and fluorinated gases — complete |
| 4D.8d | Ecosystem carbon removal, soil carbon and biomass pathways — complete |
| 4D.8e | Engineered removal, geological storage, verification and reversal — complete |
| 4D.8f | Climate intervention research and governance — complete |
| 4D.9a | Warnings and anticipatory assistance — complete |
| 4D.9b | Accessible evacuation and temporary shelter — complete |
| 4D.9c | Heat-health services and worker protection — complete |
| 4D.9d | Wildfire and smoke protection — complete |
| 4D.9e | Urban drainage and river flooding — complete |
| 4D.9f | Coastal protection and adaptive pathways — complete |
| 4D.9g | Managed relocation and receiving communities — complete |
| 4D.9h | Essential-service continuity and recovery logistics — complete |
| 4D.9i | Habitat protection and stewardship — complete |
| 4D.9j | Habitat connectivity and climate refuges — complete |
| 4D.9k | Native regeneration and active restoration — complete |
| 4D.9l | Conservation collections and species recovery decisions — complete |
| 4D.9m | River reconnection and wetland recovery — complete |
| 4D.9n | Living shorelines and coastal migration space — complete |
| 4D.9o | Fisheries recovery and marine protection — complete |
| 4D.9p | Reef resilience and marine heat monitoring — complete |
| 4D.10a | Field reporting and usable warning time — complete |
| 4D.10b | Shared Earth observations and instrument continuity — complete |
| 4D.10c | Forecasting, machine learning and decision quality — complete |
| 4D.10d | Public information and accessible digital assistance — complete |
| 4D.10e | Predictive maintenance and asset diagnostics — complete |
| 4D.10f | Computing efficiency, accelerators and rebound effects — complete |
| 4D.10g | Quantum sensing and experimental computing — complete |
| 4D.10h | Fundamental science and long-term research — complete |
| 4D.10i | Space infrastructure and frontier energy research — complete |
| 4D.11a | Carbon charges and household dividends — complete |
| 4D.11b | Emissions caps and allowance markets — complete |
| 4D.11c | Performance standards and phase-out schedules — complete |
| 4D.11d | Development banks, guarantees and currency risk — complete |
| 4D.11e | Long-term contracts, green bonds and procurement — complete |
| 4D.11f | Utility governance and electricity tariffs — complete |
| 4D.11g | Cooperative and community ownership — complete |
| 4D.11h | Essential services and household income protection — complete |
| 4D.11i | Rental incentives and renovation finance — complete |
| 4D.11j | Public delivery and regulatory capacity |
| 4D.11 remainder | Economics and institutions |
| 4D.12 | Endgame and dependency audit |
| 4E | Design research branches and player-facing progression |
| 4F | Define starting conditions and regional differences |
| 4G | Validate reachability, cycles, alternative routes and unintended bottlenecks |
| 5 | Design mechanics and simulation; stress-test the [proposed endgame](retrospective/transcendent-thought.md) |
| 6 | Visualize the historical tree, present capabilities and possible futures |

Stage 3 is the research corpus; Stage 4C defines the Earth catalogue. Remaining dependencies, progression, balance and final victory rules remain open.
