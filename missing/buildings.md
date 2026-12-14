# Stage 3B · Buildings, heating and cooling

**14 December 2026 · 16 candidate capabilities.** [Roadmap](../README.md) · [ETS reading guide](ets-buildings.md) · [Electricity accounting and project bands](electricity.md)

A cold apartment with the heating switched off can look exceptionally efficient on a utility bill. Start with the rooms people occupy, the conditions inside them and what households can afford. Then ask how much energy the building needs to provide safe conditions, what equipment supplies it and when that equipment must run.

- [B1–B8 · Building design and renovation](building-envelope.md): from shade and air quality to factory retrofits and enforceable standards.
- [B9–B16 · Heating, cooling and refrigeration](heating-cooling.md): from individual heat pumps to shared networks, cold chains and neighbourhood heat protection.

## What the original tree leaves out

In `Alpha Centauri/alpha.txt` the Hab Complex (626, `IndAuto`) and Habitation Dome (627, `Solids`) raise population limits. Housing exists, but those rules don't distinguish enough floor space from habitable floor space during a blackout. Keep the links to [industrial production](../retrospective/industrial-automation.md) and [durable structures](../retrospective/super-tensile-solids.md) without requiring either to discover shade or repair a roof.

By 1999, insulation, mechanical cooling, heat pumps and district heating were all established. The interesting changes include better evidence on health, specialised cooling surfaces, the climate impact of refrigerants and the possibility of coordinating many small loads. The [IPCC buildings assessment](https://doi.org/10.1017/9781009157926.011) distinguishes sufficiency, efficiency and renewables. In game terms: share an existing cooled library, reduce the heat entering it, or change what powers its chiller. Each decision affects a different quantity.

## Evidence that changes the score

**Field trial, 2007.** [Howden-Chapman and colleagues](https://doi.org/10.1136/bmj.39070.573032.80) studied 1,350 households in seven low-income New Zealand communities. Insulated homes used **81% as much energy** as controls while winter bedrooms averaged **0.5 °C warmer** and spent **1.7 fewer hours per day below 10 °C**. A small average change concealed a significant difference in time spent very cold. The study's threshold is a measurement, not a proposed safety standard. Neither the savings nor the temperature change should become a global retrofit bonus.

**Cost scenarios, 2025.** [Rosenow and colleagues](https://doi.org/10.1016/j.isci.2025.111784), via [ETS #243](ets-buildings.md), compared heat pumps with gas boilers in Great Britain. Performance, tariffs and the placement of levies changed ownership costs. Moving a levy to taxation changes who pays; it does not improve the compressor. Show the tenant's bill, landlord's investment and public cost separately.

## Worked decision · can 100 homes fit on the existing feeder?

All numbers below are invented for playtesting. The feeder has **200 kW spare for heating** throughout a cold day, after other uses. The 100 homes together need 300 kW of useful heat for the first 20 hours and 600 kW for the last four. A renovation reduces both loads by 25% at unchanged indoor conditions. A heat pump delivers 3 units of heat per unit of electricity in the first period and 2 in the colder period (coefficient of performance, COP). Resistance heat delivers 1 throughout. Assume sufficient equipment capacity, no auxiliary loads and no backup. These are unconstrained requirements, not deliveries when the feeder binds.

| Portfolio | Useful space heat (kWh) | First 20 h (kW electric) | Last 4 h (kW electric) | Daily electricity (kWh) | Fits? |
| --- | ---: | ---: | ---: | ---: | --- |
| Resistance | 8,400 | 300 | 600 | 8,400 | No |
| Heat pumps only | 8,400 | 100 | 300 | 3,200 | No |
| Renovation + heat pumps | 6,300 | 75 | 225 | 2,400 | No |
| Same + lossless tank | 6,300 | 85 | 150 | 2,300 | Yes |
| Same + 90% tank efficiency | 6,300 | 86.11 | 150 | 2,322.22 | Yes |

**Follow the heat.** After renovation the late load is 450 kW thermal. Running the pumps at 150 kW electric supplies 300 kW thermal. The tank supplies the remaining 150 × 4 = **600 kWh thermal**. Start and finish empty. At 90% delivery efficiency, charge 666.67 kWh thermal over 20 hours, requiring 33.33 kW thermal or 11.11 kW additional electricity demand at COP 3. Provide at least that charging capacity, adequate tank volume and 150 kW thermal discharge capacity. The table rounds only at the end.

**Why did shifting save electricity?** The pumps ran in warmer hours. At constant COP 2 the same lossy shift would instead *add* (666.67 − 600) / 2 = **33.33 kWh electric**. Lower peak, lower bills, lower emissions and lower energy use are four different tests. Dispatch against the actual hourly grid mix and tariff.

**Don't make renovation a gate.** With no renovation and COP 2 in the last four hours, the feeder can still supply 400 kW thermal. A larger store delivering 800 kWh at 200 kW thermal could cover the gap. Compare space, cost and charging headroom against the smaller store, a feeder upgrade or a shared heat network. The example does not prove which is cheapest. Count the store once under [S4](storage.md), scheduling under S6 and distribution capacity under [N2](grid.md).

## Scenario checkpoints, not forecasts

| Year | Decision | What to check afterwards |
| --- | --- | --- |
| 2035 | A boiler fails before the planned block renovation. Fund temporary heat, install a modular pump now or replace like for like? | Days without heat, later oversizing, fuel commitments and the [renter's bill](../retrospective/social-psych.md) |
| 2050 | A humid heatwave overlaps a power cut. Prioritise shaded homes, a backed-up public refuge or individual cooling? | Occupied hours outside locally defined heat and humidity limits, travel access, night temperatures and medicine losses |
| 2100 | A district heat supplier shuts down. Replace the source or retire sections of pipe as demand falls? | Remaining customers' charges, stranded assets, emissions and continuity through the next winter |

For each test report outcomes by neighbourhood and tenure. Count construction emissions when incurred, electricity and fuels when consumed, and refrigerant releases when they occur. Never credit avoided emissions for heating or cooling that households previously could not afford. Record newly safe homes as a gain in their own right.
