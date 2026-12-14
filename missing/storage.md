# 3A · Storage and flexible demand

[Stage 3A overview and game assumptions](electricity.md) · [Generation](generation.md) · [Grid](grid.md) · [ETS episode guide](ets-electricity.md)

These seven options have no dedicated node in the 77-entry tree. SMAC's Energy Bank improves the economy; it is not a battery. **Capital / lead / service** refer to the example project, not universal engineering values. S1–S3 store electricity for later delivery, S4 delivers heat or cooling, S5 stores a fuel, S6 changes the timing of use, and S7 coordinates existing resources. Do not count them all as generation.

## S1 · Stationary batteries

**Lithium-ion commercial at scale · Medium / short / medium**

Lithium-ion entered consumer markets before SMAC. [Long-run cell price declines](https://doi.org/10.1039/D0EE02681F) and subsequent scaling changed its grid role. The [US EIA](https://www.eia.gov/todayinenergy/detail.php?id=64705) reported over 26 GW of utility-scale battery power at end-2024, including 10.4 GW added that year. Those are not GWh. [ETS #134 and #168](ets-electricity.md) trace the move from brief grid services toward shifting energy across the day.

**Choice:** place storage near a solar farm or near a constrained neighborhood. Require cells, an inverter, controls, a connection and eventual collection. Lithium iron phosphate avoids nickel and cobalt in its cathode, not all critical inputs. Model sodium-ion as an alternative supplier and chemistry, not a free performance upgrade. Budget degradation, replacement and recovery; [recycling cannot supply today's first installation](../retrospective/high-energy-chemistry.md). Track usable MWh, maximum MW, charging emissions, losses and evening shortfall. Reserve for emergencies reduces what can be sold today.

## S2 · Multiday storage demonstrations

**Mixed maturity · High / medium / medium, with replacement uncertainty**

[Long-duration system modelling](https://doi.org/10.1038/s41560-021-00796-8) treats the costs of energy capacity, power capacity and efficiency separately. A flow battery can add tank volume without proportionally increasing its power equipment. Iron-air projects target longer discharge using a different chemistry. Neither name guarantees cheap delivered energy. [ETS #168 and #273](ets-electricity.md) include project announcements; an order is not operating history.

**Choice:** finance a pilot for several low-wind days or buy an interconnector. Require a site, conversion equipment, a chemistry-specific supply and maintenance chain, and time to recharge before the next event. For a hypothetical 10 MW / 1,000 MWh usable store, 100 hours is a full-charge limit at rated output, not a year-round guarantee. Track rare-event energy delivered, footprint, performance after repeated cycles and annualized cost per avoided shortage. Don't unlock fleet-scale pricing from a pilot.

## S3 · Pumped-storage hydropower

**Mature · High / long / very long**

Pre-existing technology. [DOE's overview](https://www.energy.gov/cmei/water/pumped-storage-hydropower) distinguishes open-loop schemes connected to natural waters from closed-loop sites. Require two reservoirs at different heights, water availability, civil works, pumps, turbines, environmental review and lines. Unlike a battery project, most capital is tied to a particular landscape. [ETS #168](ets-electricity.md) points to a pumped-hydro site atlas; technical sites are not consented projects.

**Choice:** repurpose reservoirs or construct a new pair. Treat pumping as load. Track usable head, stored energy, evaporation, drought restrictions, habitat effects and the time until first service. If a reservoir also has natural inflow, separate that generation from recovered pumping energy. A closed loop can still need makeup water.

## S4 · Thermal storage and district energy

**Commercial in suitable buildings and networks · Medium / short / long for an existing network's tank**

Hot-water tanks and chilled-water stores predate the transition. [ETS #170](ets-electricity.md) asks when shifting the heat service beats storing electricity. Require insulated storage, heat or cooling equipment, controls and suitable demand. Steel, insulation, space and pipework matter. A new district network is a separate, long civil project in Stage 3B.

**Choice:** heat water at midday or run equipment during the evening peak. Keep an inventory in **MWh of heat**, not electricity. At a hypothetical heat-pump coefficient of performance of 3, 1 MWh of electricity supplies 3 MWh of heat before tank losses. That tank cannot run a hospital scanner. Track comfort, standing losses, peak electricity avoided and bills for tenants. Compare with better insulation before building storage.

## S5 · Hydrogen as a seasonal reserve

**Industrial hydrogen established; clean power-to-power chains site-specific and emerging · High / long / mixed assets**

Industrial production is not evidence of economical seasonal electricity storage. Require low-emissions electricity, water, conversion equipment, a suitable store, transport and a route back to electricity. Check competing industrial demand for hydrogen. [ETS #192](ets-electricity.md) raises the accounting question: what supplied the extra electricity at the time and location of production? See also [the e-fuels review](https://doi.org/10.1038/s41558-021-01032-7).

**Choice:** reserve surplus for a rare winter shortage or supply [primary iron production](../retrospective/industrial-base.md). Multiply stage efficiencies; don't add them. With illustrative 70% conversion to stored fuel and 50% conversion back, 100 MWh in yields at most 35 MWh out before further losses. Record water use, storage availability, emissions, utilization and winter energy served. Don't assume cheap geological storage in every region or pay the same surplus to two projects.

## S6 · Flexible demand and managed charging

**Commercial programs; participation varies · Low / short / ongoing**

Utilities shifted some large loads before 1999. Connected EVs, water heaters and cooling systems broaden the option. Require tariffs or contracts, controllable equipment, metering and customer consent. [ETS #60 and #139](ets-electricity.md) distinguish scheduling charging from drawing electricity back out of a vehicle. Bidirectional operation needs separate equipment and agreement.

**Choice:** let drivers set departure and minimum charge requirements. Move charging within that window rather than cutting journeys. Track both the avoided peak and the rebound when devices resume, including local feeder capacity. Count unmet mobility or comfort as a service failure, not an efficiency saving. Share benefits with people without garages, smart appliances or flexible schedules.

## S7 · Virtual power plants

**Commercial aggregations; rules differ · Low incremental capital / short / ongoing**

[ETS #197 and #263](ets-electricity.md) describe coordinating distributed assets. Require willing participants, compatible controls, settlement rules, local network checks and an operating organization. A virtual power plant can aggregate batteries, controllable loads or available generation. It does not manufacture any of them. Budget administration, communications, privacy protection and participant payments; underlying equipment keeps its own cost and service life.

**Choice:** aggregate existing customer equipment before ordering a new peak plant. Credit only the change from a credible baseline during requested hours. Track delivered MW after opt-outs, customer savings and whether simultaneous recovery creates a second peak. If 10 MW of batteries already appear in S1, registering them in S7 adds **zero** installed MW. The benefit is coordinated availability.
