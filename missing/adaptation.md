# Stage 3G · Adaptation and ecosystem recovery

**14 December 2026 · 18 candidate capabilities.** [Roadmap](../README.md) · [ETS guide](ets-adaptation.md)

The town has an earlier flood forecast, enough bus seats for everyone and a shelter on high ground. Can everyone actually get there? The same question applies to nature: a patch of suitable habitat may exist beyond a road that the species cannot cross.

- [A1–A10 · Adaptation and recovery](adaptation-services.md) — warnings, accessible evacuation, heat, smoke, fire, flood, coast, relocation and essential services.
- [E1–E8 · Ecosystems and biodiversity](ecosystems.md) — protection, connectivity, recovery, conservation collections, rivers, coasts and marine systems.

## What the original tree leaves out

`Alpha Centauri/alpha.txt` already offers Forest (113), Raise Land (125), the Pressure Dome (628), Centauri Preserve and Temple of Planet (633–634). The Pressure Dome follows [Doctrine: Flexibility](../retrospective/doctrine-flexibility.md). Retain the choice of where to invest, but replace permanent submersion protection and generic ecology bonuses with measured changes in exposure, service and habitat condition. Neither a new wall nor a reserve boundary removes the need for maintenance.

By 1999 flood barriers, public warnings, reserves and restoration programmes were familiar. The [IPCC impacts and adaptation assessment](https://doi.org/10.1017/9781009325844) frames the harder problems: changing hazards, unequal vulnerability, limits to adaptation and interventions that shift risk. Give each locality a hazard, people and assets exposed, and the means to respond. Report risk remaining after action, including losses transferred downstream or to future residents.

## Three different kinds of evidence

- **Field experiment, 2019.** In an [18-year pine savanna experiment](https://doi.org/10.1126/science.aax8992), Damschen and colleagues found **14% more plant species** in connected patches than in unconnected patches by the end of monitoring. The difference accumulated over time. This is neither 14% per year nor a universal bonus for drawing a corridor.
- **Modelled counterfactual, 2020.** [The Global Flood Protection Benefits of Mangroves](https://doi.org/10.1038/s41598-020-61136-6) estimated that losing existing mangroves would expose **15 million more people to flooding annually** worldwide and valued avoided property damage at **over US$65 billion per year**. This comparison removes existing habitat. It does not predict the benefit of planting a hectare today or guarantee protection during a particular storm.
- **Planning decision, 2023.** The [Thames Estuary 2100 update](https://www.gov.uk/guidance/major-updates-to-thames-estuary-2100-from-2012-to-2023) brought the choice of an end-of-century option forward from 2050 to **2040** for operation by **2070** under that plan. A decision deadline is not a forecast of when a barrier fails. Land, approvals and procurement consume time before construction begins.

## Worked flood · when 480 places do not serve 480 residents

Invented, deterministic scenario for testing decisions, not an emergency plan. A riverside district has 480 residents needing public transport: 400 can use ordinary places, 80 need supported boarding and travel. Everyone else has already left. Assume one safe destination with staffed capacity for all, no other passengers, and a firm completion deadline. A warning arrives 120 or 210 minutes before that deadline. Mobilisation takes 30 minutes. Each subsequent 30-minute slot delivers one complete fleet load, including loading, travel and turnaround. Count completed slots only.

The ordinary fleet offers **80 usable places per slot, of which 8 support assisted travel**. Use these for residents needing support first. Other passengers can use unfilled supported places; the reverse is not possible. An adapted fleet offers 16 supported places within the same total, assuming adequate staff and unchanged journey times. The cases with limited outreach reach only 360 ordinary and 60 supported travellers in time; assume all reached residents are ready when service starts.

| Case | Warning min | Slots | Supported places/slot | Reachable ordinary / supported | Delivered ordinary / supported | Still exposed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 120 | 3 | 8 | 360 / 60 | 216 / 24 | 240 |
| Earlier warning | 210 | 6 | 8 | 360 / 60 | 360 / 48 | 72 |
| Earlier + full outreach | 210 | 6 | 8 | 400 / 80 | 400 / 48 | 32 |
| Earlier + adapted fleet only | 210 | 6 | 16 | 360 / 60 | 360 / 60 | 60 |
| Earlier + outreach + adapted fleet | 210 | 6 | 16 | 400 / 80 | 400 / 80 | 0 |

**Check:** slots = floor((warning − 30) / 30), bounded below by zero. Supported deliveries are limited by both people reached and supported capacity. Ordinary deliveries take the lesser of reachable demand and remaining places. In the third row, six loads offer 480 places but only 48 can accommodate the 80 people needing support. The final row works because 16 unused supported places across the six loads can serve ordinary passengers. Count passengers, not messages or boardings. Remaining exposure is not a fatality estimate.

**Break the plan:** let the road close 30 minutes sooner in the final case. Five loads carry 80 supported and 320 ordinary passengers, leaving **80 exposed**. Funding a nearer safe refuge, pre-positioning vehicles or shortening mobilisation might matter more than another forecast upgrade. In a full simulation check actual pickup geography, carer places, lost communications and shelter staffing before promising capacity. Use [C4](climate-evidence.md) for forecasts, [T6](everyday-access.md) for vehicles and [A1–A2](adaptation-services.md) for coordination; never count the same bus twice.

## Worked recovery · the last household or total outage?

Two invented repair plans serve 1,000 households without electricity. Under **Plan East**, 900 regain power after 2 hours and 100 after 24: 900 × 2 + 100 × 24 = **4,200 household-hours** without service. Under **Plan Both**, all regain power after 5 hours: **5,000 household-hours**. The first plan minimises total disruption of the two; the second cuts the longest outage from 24 to 5 hours. Neither tells us whether a clinic lost refrigeration or residents dependent on powered care had backup. Show both measures and test essential-service deadlines separately. [ETS #150](ets-adaptation.md) motivates keeping routine reliability distinct from recovery after a severe event.

## Scenario checkpoints, not forecasts

| Year | Choice | Test after the decision |
| --- | --- | --- |
| 2035 | Upgrade a waterfront barrier or preserve a future setback corridor? | Housing costs, induced development behind the barrier and time left to change course |
| 2050 | A wildfire coincides with heat and a power interruption. Move residents or keep a refuge open locally? | Travel access, indoor air and temperature, backup duration and care continuity |
| 2100 | A restored wetland is flooded again before it matures. Expand it, repair infrastructure or relocate exposed services? | Habitat condition against both degraded and intact references, displaced risk, and time to restore service |

A local intervention can save lives without cutting global emissions. Count that benefit directly. Conversely, do not erase local risk because a region meets its carbon budget. Link the [endgame stress test](../retrospective/transcendent-thought.md) to outcomes for the slowest-recovering communities and ecosystems, not just average recovery.
