# Stage 3A · Clean electricity and energy storage

**Research review: 14 December 2026 · 20 candidate capabilities, not 20 inventions.** [Project roadmap](../README.md) · [Energy Transition Show reading guide](ets-electricity.md)

A city can produce enough electricity in a year and still lose power every evening. Give the player three separate decisions: **what to build, how to deliver it, and what can wait**. Start with the grid and expertise a region actually has. A technology already available in 2025 may need financing, permission or crews rather than another discovery.

| Catalogue | Candidate projects and institutions |
| --- | --- |
| [Generation · G1–G7](generation.md) | Solar PV, onshore wind, offshore wind, hydro, conventional and next-generation geothermal, civil nuclear |
| [Delivery · N1–N6](grid.md) | Transmission, distribution, connection agreements, grid-forming inverters, community microgrids, reliability and market rules |
| [Storage and flexibility · S1–S7](storage.md) | Stationary batteries, multiday storage, pumped hydro, thermal storage, hydrogen reserve, demand flexibility, virtual power plants |

IDs are local research references, not changes to `smac.json`. The following are deliberately separate: **observations** from published data, **model scenarios** with explicit assumptions and **game rules** to test. The [ETS guide](ets-electricity.md) connects each discussion to design questions and identifies where claims require independent calibration.

## What was actually missing in 1999?

In `Alpha Centauri/alpha.txt`, the `#TECHNOLOGY` list is only part of the game. Energy also appears as terrain yield, a unit component, a facility or an economic abstraction.

| Original rule | Interpretation for Earth 2100 |
| --- | --- |
| Solar Collector and Tidal Harness have `None` as their own technology prerequisite (112); Formers still require Centauri Ecology (575) | Renewable energy was present. Explicit PV deployment, weather profiles and connections were not dedicated research nodes. Tidal remains a possible coastal extension. |
| Echelon Mirror and Thermal Borehole follow Ecological Engineering (122–123); Geothermal Shallows is a landmark (1127) | Analogues for concentrating sunlight and heat resources, not a simulation of wells, financing or electrical networks. |
| Fission Plant (377), Fusion Power (261), Orbital Power Transmitter (638) | A unit reactor, a research node and a speculative facility are not interchangeable with civilian generation. No fusion or orbital prerequisite. |
| Energy Bank (609) gives an economy bonus | A financial facility does not shift noon generation into the evening. Make storage a physical inventory. |
| No distinct base-tree nodes for wind farms, hydroelectric systems, grid operations or demand flexibility | Add these services explicitly. Ordinary transmission does not require [superconductivity](../retrospective/superconductor.md). |

## Observations · what changed?

World electricity generated, TWh. The figures are electricity, not all energy, installed capacity or firm capacity.

| Source | 1999 | 2024 | 2025 |
| --- | ---: | ---: | ---: |
| Solar, all technologies | 0.91 | 2,142.65 | 2,778.64 |
| Wind, onshore and offshore | 21.23 | 2,509.50 | 2,713.14 |
| Hydropower | 2,600.47 | 4,433.65 | 4,434.97 |
| Nuclear | 2,523.71 | 2,777.11 | 2,811.57 |
| Coal + gas + oil | 9,498.80 | 18,275.51 | 18,234.29 |
| **All sources** | **14,926.27** | **30,930.23** | **31,772.35** |

[OWID generation by source](https://ourworldindata.org/grapher/electricity-prod-source-stacked) and [total generation](https://ourworldindata.org/grapher/electricity-generation), world series, Ember (2026) and other sources. Selected rows omit bioenergy and other renewables; the historical series also differ in coverage, so use the published total rather than inferring it from the displayed rows. Figures are rounded after summing. See [Ember's 2026 review](https://ember-energy.org/latest-insights/global-electricity-review-2026/) and ETS #274.

Wind and solar rose from **0.15% to 17.28%** of electricity between 1999 and 2025. In 2025 they added 839.63 TWh over 2024, nearly the entire 842.12 TWh increase in total production. Combined coal, gas and oil fell 41.22 TWh, although gas alone rose. That's one year of absolute reduction, not proof of permanent decline. Score changes in fossil output and emissions, not new clean capacity alone.

## Model scenario · what exactly does “90% solar and batteries” buy?

[Tom Brown's February 2026 model](https://nworbmot.org/blog/solar-battery-world.html), discussed in ETS #273, estimates that with its **2030 assumptions** solar and batteries could supply 90% of electricity at a total cost below €80/MWh for 80% of the world's population, with a storable fuel providing the remainder. That is not 90% of all energy, 90% self-sufficiency every hour, or a promise of zero emissions.

The inputs include €384/kW peak solar, €157/kWh battery energy plus €177/kW inverter, 96% battery round-trip efficiency and 5% cost of capital, in **2020 euros**. Solar includes €50/kW for transformer and connection but no wider grid expansion. The model optimizes with the final backup fraction free and adds backup costs afterwards. Test other financing costs, network upgrades, fuel emissions and darker winters before adopting a result. Compare ETS #188 on the last fraction of supply and [firm-resource scenarios](https://doi.org/10.1016/j.joule.2018.08.006).

## Worked game test · an island with enough electricity and an evening shortage

Illustrative arithmetic, **not** the episode's model. The island needs 1 MW continuously. Eight sunny hours come first, then sixteen dark hours. PV delivers its stated output throughout the sunny block and zero otherwise. Storage starts empty, can charge or discharge at 2 MW and retains 90% of incoming energy as usable output. Its listed MWh are deliverable. No imports, backup, degradation or line losses. Direct use has priority.

| Case | Daylight PV | Usable store | PV generated | Direct use | Charge input | Delivered later | Curtailed | Unserved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · no storage | 3 MW | 0 MWh | 24 | 8 | 0 | 0 | 16 | 16 |
| B · smaller store | 3 MW | 8 MWh | 24 | 8 | 8.89 | 8 | 7.11 | 8 |
| C · larger store | 3 MW | 16 MWh | 24 | 8 | 16 | 14.4 | 0 | 1.6 |
| D · more PV, same charger | 3.25 MW | 16 MWh | 26 | 8 | 16 | 14.4 | 2 | 1.6 |
| E · D plus 2.25 MW charge limit | 3.25 MW | 16 MWh | 26 | 8 | 17.78 | 16 | 0.22 | 0 |

All flow columns are MWh. Charge input = minimum of surplus, charge MW × 8 hours and free usable capacity / 0.90. Output cannot exceed stored energy, night demand or discharge MW × 16 hours. Losses are charge input minus stored gain. **Case D wastes extra panels for this particular day because the charger, not the tank, is limiting.** In case E, shifting 2 MWh of night demand into the sunny period would instead let the original 2 MW charger deliver the remaining 14 MWh. Check that the load really can move.

E ends empty. An overcast day immediately afterward has no inherited reserve. A real scenario must carry state of charge across days, use multiple weather years and compare the same final reserve across portfolios. Annual matching alone cannot establish reliability.

## Proposed rules, not empirical parameters

- **Build sequence:** proposal → site and community agreement → connection and finance → construction → operating test → service → refurbishment or retirement. Some steps overlap. Never award output to a queue entry. Existing assets start in service with remaining life. Off-grid sites need local commissioning, not permission from a distant transmission operator.
- **Project settings:** capital is low for program administration, medium for modular or local construction, high for major civil works or large up-front risk. These categories are not cost per delivered MWh. Illustrative lead after approvals: short up to 2 years, medium over 2 through 6, long over 6. Service before major renewal: medium 10–20 years, long over 20 through 40, very long over 40. Mixed assets have separate clocks; ongoing programs require annual staffing. Calibrate for a specific region before using these as rules. These are not investment estimates.
- **Accounting:** track electricity and heat separately. For each interval, available output + delivered imports + storage discharge + unmet demand = requested load after shifting + storage charge + sent exports + internal losses + curtailment. Record losses once, not at both ends. Shifted demand must return by its deadline. Track delivered service, peak MW, unserved MWh, longest critical interruption, household bills and lifecycle emissions including backup. Do not count inventory as primary generation.
- **Victory test:** compare portfolios at the same service level, with no compulsory fusion, new nuclear, hydrogen or universal grid connection. A cheap system that drops clinical loads is not equivalent to a reliable one. Compare normal years with a cold low-wind week, a dry hydro year and a storm that isolates a town. Record who pays and who loses service.

## Hand-off to the next branches

Stage 3B supplies hourly heating and cooling needs, insulation and district pipes. Stage 3C supplies travel deadlines and EV availability. Stage 3D competes for clean power, hydrogen and materials. Later climate accounting must distinguish total system emissions from customer contracts. These are interfaces, not extra generators or duplicate research prerequisites.
