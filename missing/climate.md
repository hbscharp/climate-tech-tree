# Stage 3F · Climate science, mitigation and carbon removal

**14 December 2026 · 18 candidate capabilities.** [Roadmap](../README.md) · [ETS guide](ets-climate.md)

A city reports that its cement works captured 600 tonnes of CO₂ and a second plant took another 200 from the air. How much atmospheric carbon did the city actually remove? The answer depends on where the carbon came from, where it ended up and what it cost to move it.

- [C1–C9 · Climate evidence and mitigation](climate-evidence.md) — observations, models, inventories, budgets and non-CO₂ gases.
- [C10–C18 · Carbon removal, storage and climate intervention](carbon-removal.md) — land, engineered removal, storage stewardship and the limits of cooling.

## The original game already had climate policy

In `Alpha Centauri/alpha.txt`, lines 90 and 175 parameterise global warming. The Weather Paradigm accelerates terraforming (643). Under `#PROPOSALS`, Launch Solar Shade and Increase Solar Shade promise global cooling and falling seas, while Melt Polar Caps does the reverse (1107–1109). The interesting inheritance is collective decision-making about a shared atmosphere. Drop the assumption that sea level promptly follows a vote.

By 1999 Earth already had atmospheric monitoring, climate models, geological injection and international climate negotiations. Earth 2100 starts with imperfect knowledge and inherited warming. Better observations change what players can detect. Only changed physical flows alter the carbon balance. Cooling, CO₂ concentration, ocean chemistry and sea level need separate indicators.

## Evidence · three distinctions for the dashboard

**Annual weather versus sustained change.** [Indicators of Global Climate Change 2024, published in 2025](https://doi.org/10.5194/essd-17-2641-2025) estimated observed global surface warming relative to 1850–1900 at **1.52 °C in 2024**, versus **1.24 °C for 2015–2024** (reported interval 1.11–1.35 °C). Estimated human-induced warming for that decade was 1.22 °C (1.0–1.5 °C). Display annual shocks alongside the trend. One hot year is neither a sustained threshold crossing nor a reason to ignore immediate damage. The decade here is the study's reporting window, not a treaty compliance rule.

**Emissions versus atmospheric growth.** The [Global Carbon Budget 2024](https://doi.org/10.5194/essd-17-965-2025) estimated this balance for **2023**. Units are billion tonnes of **carbon**, not CO₂, per year. These are rounded estimates from one publication vintage, not permanently fixed coefficients.

| Global component | GtC/year ± reported 1σ |
| --- | ---: |
| Fossil and industrial emissions, including cement carbonation sink | 10.1 ± 0.5 |
| Net land-use change emissions | 1.0 ± 0.7 |
| Atmospheric increase | 5.9 ± 0.2 |
| Ocean uptake | 2.9 ± 0.4 |
| Land uptake | 2.3 ± 1.0 |

At displayed precision 10.1 + 1.0 = 5.9 + 2.9 + 2.3. The publication reports total anthropogenic emissions of **40.6 ± 3.2 GtCO₂**. Convert unrounded carbon masses by approximately 44/12; do not force rounded estimates to reproduce every decimal. About 53% of that year's input remained in the atmosphere. The rest was not a permanent offset purchased by emitters. The sink fractions vary; preserve measurement uncertainty and a budget imbalance rather than forcing exact closure in future data.

**Annual carbon balance versus remaining carbon budget.** The first reconstructs where carbon went. The second estimates how much additional cumulative net anthropogenic CO₂ is consistent with a specified warming limit and probability, conditional on other gases and feedbacks. Record estimate date, starting year, limit, likelihood and non-CO₂ assumptions. Never subtract global greenhouse gases in CO₂-equivalent directly from a CO₂-only budget. Do not subtract natural sinks again: the climate response behind that budget already includes them. Dividing the budget among regions is a political choice, not an observation.

## Worked decision · can the cement district claim net zero?

**Invented annual tonnes of CO₂, not technology performance estimates.** Hold delivered construction service constant. The reference plant would emit 1,000. In this simplified boundary all additional energy, construction and supply emissions are charged in the stated project costs; there are no other gases or displaced emissions. Compare successive portfolios, not independent credits to add together.

| Portfolio | Process CO₂ generated | Process CO₂ stored | Air CO₂ stored | Added supply emissions | Net CO₂ to atmosphere |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference | 1,000 | 0 | 0 | 0 | 1,000 |
| Lower clinker demand | 700 | 0 | 0 | 0 | 700 |
| Also capture kiln CO₂ | 700 | 590 | 0 | 40 | 150 |
| Also remove atmospheric CO₂ | 700 | 590 | 190 | 80 | 0 |

1. **Avoidance:** [I7–I8](industrial-materials.md) reduce required clinker. The 300 never generated is a comparison with the reference, not a withdrawal from the atmosphere.
2. **Source capture:** [I16](industrial-energy.md) captures 600 of 700; 100 escapes the stack and 10 is released before storage. With 40 supply emissions the district emits 150. The intervention avoids a further 550 versus the preceding row. None of the 590 stored came from ambient air.
3. **Removal:** direct air capture takes up 200, releases 10 before storage and incurs a further 40 supply emissions. Its net removal is **150**, balancing the residual. The table uses stored mass, so do not deduct the two handling losses again.
4. **Reversal:** suppose later monitoring detects a 60 t release from the air-derived store. In that later year book **+60**. With no other flows, cumulative net emissions since the final portfolio began are now +60 and remaining storage is 590 + 130 = **720**. This is a stress test, not a forecast leakage rate. The original year was balanced; the claim did not endure.

**Check from the atmosphere:** 100 stack + 10 kiln handling + 10 air handling + 80 supply − 200 gross air uptake = 0. The district stored 780, avoided 850 relative to the reference before removal, and removed 150 net. Never sum those three numbers. If the air plant's supply emissions instead rise to 200, it becomes a net emitter of 10 and the district emits 160. Recalculate actual grid effects before commissioning it.

## Design tests, not forecasts

| Year | Decision | Failure to test |
| --- | --- | --- |
| 2035 | Repair methane sources now or wait for improved satellites? | Cloud cover hides a release. Distinguish missing observations from zero emissions. |
| 2050 | Reserve scarce storage capacity for cement or direct air capture? | The clean electricity connection is delayed. Compare actual cumulative emissions and essential construction delivered. |
| 2100 | Renew a forest agreement or fund replacement after a fire? | The original seller no longer exists. Who monitors, pays and reports the reversal? |

Carry actual net flows forward each year, with gross emissions, removals and reversals visible. Track methane, nitrous oxide and fluorinated gases separately. Test [the proposed endgame](../retrospective/transcendent-thought.md) against accumulated emissions, ongoing liabilities and essential services after a shock. Net-zero CO₂ is not a reset of sea level, accumulated damage or non-CO₂ warming.
