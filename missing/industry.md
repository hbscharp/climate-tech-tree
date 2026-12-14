# Stage 3D · Industrial decarbonization

**14 December 2026 · 18 candidate capabilities.** [Roadmap](../README.md) · [ETS guide](ets-industry.md)

The region needs steel for transmission towers before its new wind farms can deliver clean power to the steelworks. Which project gets the existing clean electricity? What keeps the rolling mill supplied while the new furnace is commissioned? Treat the years of overlap as a playable problem, not a change of icon on a factory.

- [I1–I10 · Materials and manufacturing](industrial-materials.md) — demand, recovery, steel, concrete and nonferrous metals.
- [I11–I18 · Heat, chemistry and industrial infrastructure](industrial-energy.md) — heat delivery, hydrogen, chemicals, carbon management and conversion planning.

## What was missing in 1999?

In `Alpha Centauri/alpha.txt`, [Industrial Base](../retrospective/industrial-base.md) is available from the start (252). Recycling Tanks give bonus resources (605); the Robotic Assembly Plant and Nanoreplicator give mineral bonuses (621–622). The Genejack Factory pairs output with a social cost (624). Earth 2100 keeps the tension between production and welfare but asks what material is available, of which grade, where, when and at whose expense.

Electric arc furnaces, ammonia synthesis, industrial electrolysis, metal recycling and heat recovery all existed by 1999. The [IPCC industry assessment](https://doi.org/10.1017/9781009157926.013) and [Rissman et al. (2020)](https://doi.org/10.1016/j.apenergy.2020.114848) provide sector context. Separate four questions: how much product is needed, what supplies the heat, which substances the reaction consumes, and what happens to the resulting carbon. A clean power contract answers only part of one question.

## Three findings that change the design

**2017 · Scrap is not interchangeable.** [Daehn et al.](https://doi.org/10.1021/acs.est.7b00997) describe how copper in steel scrap can constrain recycling. Once mixed into molten steel, copper was not commercially removable in the study's assessment. Separate wiring before shredding, route material to tolerant uses or dilute with primary iron. A region can simultaneously export scrap and need new iron.

**2023 · Electricity has an alternative use.** A [US power-system study](https://doi.org/10.1088/1748-9326/acacb5) found that subsidised grid electrolysis could induce higher emissions than conventional hydrogen under some rules. Matching demand hourly with additional, deliverable clean supply performed better in that model. It did not eliminate competition for scarce clean resources. Compare dispatch with and without the plant; do not assign a wind farm's full output to two buyers.

**2024 · A steel furnace can help supply cement.** [Dunant et al.](https://doi.org/10.1038/s41586-024-07338-8) demonstrated that recovered cement paste can partly replace flux in electric steel recycling. The resulting slag could meet Portland clinker specifications. Composition, recovery, furnace throughput and electricity supply matter. This is evidence for a joint production route, not evidence that every tonne of demolition rubble yields cement or that global supply is assured.

## Worked decision · steel for a public works programme

**Invented playtest values, not plant estimates.** Deliver the same structural service as 1,000 tonnes of specified new members for the same lifetime. In this case engineers certify 200 t of existing members for one-to-one reuse. These members are separate from the scrap stream. Of 500 t of suitable sorted scrap, 90% becomes acceptable product; record the remaining 50 t as residues outside this batch. That leaves 350 t of primary product. In a second case only 200 t of suitable scrap arrive, yielding 180 t and leaving 620 t primary. No borrowing from next year's demolitions.

| Route per tonne of accepted product | Electricity (MWh) | Other emissions (t CO₂e) |
| --- | ---: | ---: |
| Inspect and refit reused members | 0.1 | 0.05 |
| Scrap electric arc steel | 0.5 | 0.1 |
| Primary iron via electrolytic hydrogen plus electric melting | 3.5 | 0.2 |
| Conventional primary steel | 0.2 | 2.0 |

Use an illustrative cut-off at recovery: previously built assets carry no new production burden into this batch. Include collection, processing, fuel and feedstock burdens in the route factors; the hydrogen row already includes electrolysis. Exclude identical downstream work, new plant construction and any end-of-life credits. For a full investment decision restore construction, differing freight, displaced scrap users and timing.

| Accepted tonnes: reuse / scrap / H₂ / conventional | Electricity (MWh) | Other t CO₂e | Total at 50 kg CO₂e/MWh | Total at 700 kg CO₂e/MWh |
| --- | ---: | ---: | ---: | ---: |
| 0 / 0 / 0 / 1,000 | 200 | 2,000 | 2,010 | 2,140 |
| 200 / 450 / 0 / 350 | 315 | 755 | 770.75 | 975.5 |
| 200 / 450 / 350 / 0 | 1,470 | 125 | 198.5 | 1,154 |
| 200 / 180 / 620 / 0 | 2,280 | 152 | 266 | 1,748 |

Totals are tonnes CO₂e. Multiply MWh by kg CO₂e/MWh and divide by 1,000 before adding other emissions. For the third row: 20 + 225 + 1,225 = 1,470 MWh. On the cleaner supply, changing **only the remaining 350 t** from conventional to hydrogen steel saves 572.25 t CO₂e. On the dirtier supply it **adds 178.5 t**. Comparing only with the all-new baseline would hide that reversal by crediting the hydrogen plant with gains from reuse and scrap.

The two primary routes tie at (2.0 − 0.2) / (3.5 − 0.2) ≈ **0.545 t CO₂e/MWh** with these inputs alone. This is not a universal grid threshold. At a 1,500 MWh allocation the third portfolio fits; the fourth is short 780 MWh. Reserve more electricity, change the material plan, import verified product or postpone construction. An annual allocation is not evidence of hourly deliverability.

## A separate check · why a clean kiln still emits

For pure limestone, `CaCO₃ → CaO + CO₂`. Rounded molar masses give 100 units of carbonate → 56 of lime + 44 of CO₂. Thus decomposing 100 t of pure calcium carbonate releases about **44 t CO₂** even with emissions-free heat. This is per tonne of decomposed carbonate, **not** per tonne of clinker, cement or concrete. Count kiln energy separately. Avoiding decomposition, using less clinker and storing captured CO₂ act on different quantities.

## Scenario checkpoints, not forecasts

| Year | Decision | Failure test |
| --- | --- | --- |
| 2035 | Repair an ageing furnace or retire it before the replacement starts? | A grid connection slips two years. Check bridge orders, payroll, imports and cumulative emissions during overlap. |
| 2050 | Allocate limited clean hydrogen to iron, fertiliser or shipping? | A drought reduces water availability. Track displaced production and food prices, not just domestic factory emissions. |
| 2100 | Recover materials from a retiring district or keep its structures in use? | A flood damages the sorting facility. Do not claim both continued service and recovered material from the same structure. |

Follow [Planetary Economics](../retrospective/planetary-economics.md) for imported emissions and [The Will to Power](../retrospective/the-will-to-power.md) for worker and community choices. Report tonnes delivered to specification, shortages, cumulative emissions, power and water, jobs retained or replaced, exposure to pollution and public spending. An idle plant is not a productivity improvement.
