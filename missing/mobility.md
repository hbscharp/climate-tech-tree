# Stage 3C · Transportation and mobility

**14 December 2026 · 16 candidate capabilities.** [Roadmap](../README.md) · [ETS reading guide](ets-mobility.md)

A town closes five neighbourhood clinics and opens a regional centre. Passenger-kilometres rise, electric car sales rise and the last bus home leaves before appointments finish. Did transport improve? Start with who gets care and gets home. Then compare travel time, expense, energy, construction and emissions.

- [T1–T8 · Everyday access](everyday-access.md) — destinations, streets, cycles, buses, rail, rural services and fares.
- [T9–T16 · Vehicles, freight and long-distance travel](vehicles-freight.md) — electric fleets and charging, deliveries, trucks, intermodal freight, ports, shipping and aviation.

## What was missing in 1999?

In `Alpha Centauri/alpha.txt`, Road has no technology prerequisite of its own (114), and the Planetary Transit System makes new bases start at size three (648). Transport infrastructure exists, but neither rule measures access to work or the cost of missing the last connection. [Doctrine: Mobility](../retrospective/doctrine-mobility.md) supplies the new objective; [Doctrine: Air Power](../retrospective/doctrine-air-power.md) distinguishes essential flying from trips with alternatives.

Walking networks, electric trains, trolleybuses, ferries and container terminals all predate 1999. The [IPCC transport assessment](https://doi.org/10.1017/9781009157926.012) brings together avoiding unnecessary travel, shifting modes and improving vehicles. These are parallel options. A short trip by adapted van can meet a need a new rail line cannot.

## Evidence and limits

- **Lifecycle comparison, 2020.** [Knobloch et al.](https://doi.org/10.1038/s41893-020-0488-7) examined 59 regions. Compare an electric car with what it replaces, including manufacture, electricity and fuel production. Replacing a petrol car and replacing a bicycle are different decisions. Sales enter the fleet over time; they are not the share of kilometres already electrified.
- **Travel behaviour, 2021.** [Brand et al.](https://doi.org/10.1016/j.trd.2021.102764) examined daily active travel and emissions in cities. Record the previous mode and any changes to other trips. A leisure ride does not automatically displace a car journey. Don't transfer urban results to remote villages without testing distances and routes.
- **Grid scenario, 2022.** [Powell et al.](https://doi.org/10.1038/s41560-022-01105-7) modelled the US Western Interconnection with 2035 generation. They found peak **net** electricity demand increases of up to **25%** under forecast adoption and **50%** in a full-electrification stress test. Greater daytime charging access could reduce storage requirements and emissions in that system. These are model results, not observed increases or instructions to charge everywhere at noon. Local transformer headroom and regional net load can point in different directions.

## Worked decision · 120 appointments, one day

Invented inputs, not observed mode averages. All 120 residents need one return trip. Require a confirmed appointment, an affordable outward and return journey, accessible vehicles and entrances, and at most 30 minutes each way including waits. Assume those conditions hold for the first comparison. The distant centre is 8 km each way; a local site is 2 km away. Include both directions. Cars draw 0.20 kWh per vehicle-km and buses 1.20 at the meter, already including charging losses. Assume no empty repositioning initially.

| Service | Passenger-km | Electric vehicle-km | Meter kWh | Uniform recharge over 2 h (kW) | Over 8 h (kW) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Distant, solo cars | 1,920 | 1,920 | 384 | 192 | 48 |
| Distant, two per car | 1,920 | 960 | 192 | 96 | 24 |
| Distant, bus with 20 riders each way | 1,920 | 96 | 115.2 | 57.6 | 14.4 |
| Local, solo cars | 480 | 480 | 96 | 48 | 12 |
| Local, 90 walk or wheel unpowered, 30 solo cars | 480 | 120 | 24 | 12 | 3 |

For the bus, six round trips × 16 km × 1.20 = 115.2 kWh. At **six** passengers the bus ties a solo electric car per passenger-km (1.20 / 6 = 0.20). At 20 passengers it does better, yet the shorter solo-car trip still uses less electricity than the distant bus trip. Add 24 empty bus-km and consumption rises to **144 kWh**. Compare the extra buildings, staffing, equipment and clinical quality of local care separately; this table cannot establish a lifecycle winner.

**Charging challenge.** Give all vehicles access to one illustrative connection with 30 kW spare, enough plugs and energy in their batteries for the day's routes. Recharge to the same starting state before the next departure. In two hours only the mixed local case fits; in eight, all but distant solo driving fit. These are flat loads, not guaranteed real peaks. A bus departing early may have a shorter window. Charge once under [S6](storage.md), check [N2](grid.md) and add concurrent [heating demand](buildings.md) before declaring spare capacity. A longer window reduces power, not energy.

**Break the access assumption.** If the last return bus leaves too early for 20 patients and no substitute exists, only 100 of 120 have a feasible round trip. Don't reward a lower meter reading. Retiming an existing departure might restore access with unchanged vehicle-km; adding one 16 km round trip costs another 19.2 kWh plus staffing. Check that rescheduling does not strand a different group.

## What to measure in play

1. Count residents with a feasible return journey for each essential purpose, including those making no journey today. Check opening times, step-free routes, seats, transfers, fares and accompanying carers. Report by district, income, disability and shift. Count each person once per purpose even if several routes qualify.
2. For freight count tonnes delivered on time and intact. Derive vehicle trips from payload, then include empty running, detours and refrigeration. Passenger-km and tonne-km describe activity, not welfare.
3. Charge construction, vehicle production and replacements when incurred. Include electricity at charging time, fuel supply, direct emissions and maintenance. Check total travel after adding capacity. Keep safety, air quality, noise, land and displacement visible alongside carbon.

| Scenario checkpoint | Decision and stress test |
| --- | --- |
| 2035 | The hospital starts a night shift. Change fares, extend the timetable or contract an accessible shuttle? Test a missed transfer. |
| 2050 | Electric freight and heating compete for a substation. Reschedule loading, expand the connection or reopen a rail siding? Check delivery deadlines during a cold spell. |
| 2100 | Flooding closes the fastest crossing. Can residents still reach care and can food arrive before it spoils? Compare a second crossing with distributed services. |
