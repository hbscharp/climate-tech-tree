# Stage 3E · Food, agriculture and freshwater

**14 December 2026 · 20 candidate capabilities.** [Roadmap](../README.md) · [ETS guide](ets-food-water.md)

A farmer installs drip irrigation and draws less from the river. A downstream town then has less water. Before declaring a bug, check where the old irrigation water went and what the farmer planted next.

- [F1–F8 · Farming and land](farming.md) — crop choices, soils, nutrients, livestock, machinery and shared land.
- [F9–F12 · Food security](food-security.md) — preservation, waste prevention, dietary choices and reserves.
- [W1–W8 · Freshwater](freshwater.md) — basin accounting, irrigation, groundwater, urban supply, reuse and drought allocation.

## What was missing in 1999?

`Alpha Centauri/alpha.txt` already has Farm and Kelp Farm (109), Soil Enricher (110), Condenser (121), Aquifer (124), Tree Farm and Hybrid Forest (615–616). [Gene Splicing](../retrospective/gene-splicing.md) lifts the nutrient limit. The missing decisions are who gets the water, whether yields survive bad seasons, how food reaches households and what today's harvest leaves in the soil. A well is access to a stock, not a source of new rainfall. A seed variety is not an unconditional land bonus.

## Evidence that changes the rules

- **Basin model, 2008.** [Ward and Pulido-Velazquez](https://doi.org/10.1073/pnas.0805554105) modelled the Upper Rio Grande. Irrigation subsidies could reduce return flows and recharge, increasing depletion even when applications fell. This is a conditional result, not an argument against drip irrigation everywhere.
- **Farm programme, 2005–2015, published 2018.** [Cui et al.](https://doi.org/10.1038/nature25785) reported about **20.9 million farmers in 452 Chinese counties** adopting improved management. Across maize, rice and wheat, average yield increases ranged from **10.8 to 11.5%** while nitrogen application fell **14.7 to 18.1%**. These are crop-specific programme results, not a universal response to cutting fertiliser. Fund local trials, advisers and farmer participation, not just equipment.
- **Monitoring, 2024.** [Jasechko et al.](https://doi.org/10.1038/s41586-023-06879-8) analysed **170,000 wells and 1,693 aquifer systems**. Rapid declines were widespread in dry farming regions, but the study also documented reversals following changes including managed recharge and policy reform. A water-level trend is not a volume: storage properties and aquifer area matter.

## Worked basin · whose water was saved?

Invented seasonal volumes in **million m³**. A river brings 150 past an upstream farm. There is no rain, import or change in storage in this simplified reach. All unconsumed water returns in usable condition above the downstream gauge during the same season. Crop transpiration and other evaporation are the only depletion. The downstream community and ecosystem together require 80 at the gauge; that is a scenario constraint, not a scientific minimum.

| Case | Diverted | Crop use | Other evaporation | Usable return | Depletion | At gauge |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Old system | 100 | 60 | 10 | 30 | 70 | 80 |
| Drip, same area | 80 | 60 | 5 | 15 | 65 | 85 |
| Drip, 20% more area | 96 | 72 | 6 | 18 | 78 | 72 |

**Check the balance:** diverted = crop use + other evaporation + return. Gauge flow = 150 − diverted + return = 150 − depletion. In the fixed-area case 20 less is diverted, but 15 less comes back. Only **5** is freed downstream. With expansion, diversion remains below the old 100 limit but the gauge is **8 short**. A diversion-only permit would miss that failure.

**Player decision:** reimburse equipment, pay for verified reductions in depletion, or protect a downstream flow while letting growers choose crops. With linear scaling of the upgraded system, 70 / 65 allows about **7.7%** expansion before breaching the gauge requirement. That uses the entire saving, leaving no drought margin. Compare farm income, food supplied, energy and downstream losses. Do not assume yield scales with water outside this example.

**Stress test:** if only half the fixed-area return reaches the gauge this season, current flow is 150 − 80 + 7.5 = **77.5**. The other 7.5 is in temporary storage, not consumed or available now. Release it only when it arrives. Track pollution, diversions below the gauge, recharge and natural stream discharge separately in a real basin. Water lost to an unusable saline sink differs from water returning to a neighbour.

## Worked harvest · grow more or lose less?

Invented figures for one staple of identical quality, with no stock change. Keep the denominator at each stage explicit.

| Portfolio | Harvest (t) | Survives storage | Survives distribution | Edible tonnes delivered |
| --- | ---: | ---: | ---: | ---: |
| Existing chain | 1,000 | 80% | 90% | 720 |
| Improve storage | 1,000 | 90% | 90% | 810 |
| Expand production | 1,125 | 80% | 90% | 810 |

Here, better storage delivers the same extra 90 t as a **12.5% larger harvest**. Compare warehouse energy, maintenance and spoilage during outages with the additional land, nitrogen and water needed to grow 125 t. Do not assume the two examples describe the same crop or basin. Delivery still does not guarantee affordability, nutritional adequacy or consumption. Record household waste separately.

## Cross-branch tests · scenarios, not forecasts

| Year | Decision | Measure after the shock |
| --- | --- | --- |
| 2035 | A gas price spike interrupts [I14 fertiliser](industrial-energy.md). Fund imports, local advice or a change in rotation? | Timely nutrients by farm size, next harvest, field losses and prices |
| 2050 | A dry summer coincides with a heatwave. Allocate water among crops, households, cooling and [G4 hydropower](generation.md). | Safe household supply, power shortfalls, crop losses and river flow at each reach; water through a turbine can continue downstream |
| 2100 | Two supplier regions fail together. Release reserves, redirect freight or support household purchases? | Months of affordable diets by district, depletion of reserves and ability to plant next season |

Keep food, feed, seed, fuel, exports, losses and closing stocks separate. Compare absolute methane, nitrous oxide and CO₂, including land conversion and imported inputs. Keep changes in soil carbon reversible and pass them to Stage 3F once. Stage 3G should reuse actual habitat and flow changes rather than awarding a second restoration benefit.
