# Earth 2100 · Playing and teaching through scenarios

Design proposal for 4E–5, not an implemented mode or a licensing commitment. A player should be able to spend their entire time with Earth 2100 playing guided scenarios, without starting a campaign. A class should be able to start with a consequential decision, not a tour of the technology catalogue.

## Build your own game

**Start with “What would you like to manage?” rather than a map of everything.** A custom game can be a permanent way to play, not a step towards managing the planet. A player can explore one difficult problem in depth or manage a broad portfolio with extensive delegation. Scope is independent of difficulty.

A **module** offers a set of decisions, such as scheduling buses. A **scenario** combines modules in one place and time with shared resources, events and objectives. A **campaign** links scenarios over time. Playing a heat lesson followed by a transport lesson is not the same as making the last bus determine whether anyone can use the cooling centre tonight.

### A player builds a game

1. **Pick an interest and a place.** Start from a preset or a blank selection. Choose “Keep public buildings usable during a heatwave” in one district. The opening view shows the hall, residents and a timetable, not the full technology graph.
2. **Add interests in any compatible combination.** Offer “Manage the bus service” and “Manage backup electricity” with a preview of the decisions each adds. The player can choose either, both or neither. Show unavailable combinations with a reason and a suggested fix.
3. **Choose what counts.** Select a main question, a few indicators and optional constraints, or play without a win condition. For example, maximise occupied hours meeting both air and temperature limits while preserving the last clinic journey. Keep unmet needs visible; removing a service from player control must not remove its users from the denominator.
4. **Preview and save.** Show what the player controls, what runs automatically, what is fixed and which trade-offs the game cannot represent. Save the selection as a named, shareable preset. A teacher can lock certain assumptions and let students choose the rest.

### One hall, different games

| Player manages | New decision | What stays outside player control |
|---|---|---|
| Heat and smoke | Allocate a finite electricity allowance between cooling and filtration | Published bus timetable and hourly power allowance |
| Also transport | Move the last bus or redirect an accessible vehicle from another duty | Same power allowance |
| Also electricity instead of transport | Schedule battery use against an outage and other critical loads | Same bus timetable |
| All three | Coordinate the return journey, cooling and filtration with other district services | Supplied weather and smoke sequence; no need to simulate global climate |

The two middle rows are alternatives, not difficulty levels. A player interested in electricity and public transport alone could instead start at a bus depot and manage charging against scheduled departures. The hall need not exist in that game.

### How modules fit together

For each required input, choose **one source**: a player-managed module, a delegated module following a visible policy, or a supplied condition such as a timetable, price or power limit. Delegation responds to events. A supplied condition need not run a hidden simulation, but must state what it cannot respond to. If a power allowance is fixed, installing a battery elsewhere cannot silently increase it. An unrelated system with no required exchange can be omitted entirely.

- **Replace, never add.** Selecting electricity replaces the supplied power allowance with actual allocations. Selecting transport replaces the timetable provider. Do not award a second supply, fleet or budget. Use one owner for each changing stock and one identity for each shared asset, place and population.
- **Connect decisions, not whole catalogues.** Declare inputs and outputs with units, location, interval and timing. A daily energy total cannot stand in for hourly power availability. Offer an explicit conversion rule where justified or reject the combination. Catalogue prerequisites are not instructions to turn on every related management screen.
- **Resolve competition before play.** If several modules need the same resource, name the allocation policy or give the decision to the player. If two scenarios prescribe different initial states for the same asset, ask which to keep. Never let module loading order decide.
- **Keep one clock and one outcome record.** Align event times, settle shared allocations once and derive each report from the same results. Preserve module versions, supplied conditions, delegation rules and objective choices with the replay. Do not combine incompatible victory rules by default.

**First composition test:** reproduce the evening refuge with a fixed timetable. Replace it with a transport module issuing the identical trips; admissions must be unchanged. Move the last accessible return from 21:59 to 22:00; the four-hour visit should become feasible if seats and staffing permit. Repeat with delegated transport issuing those same trips. Then replace the power allowance with an identical dispatch and check that no extra energy appears. Reject a second provider for the same supply. These are proposed acceptance tests, not an implemented scenario builder.

## First paper prototype: Six trips before the river rises

**Brief for players · 15–20 minutes · no prior lessons.** You are the district planning team before flood season. Your budget buys one improvement. A drill identified 400 residents who can use ordinary places and 80 who need supported boarding. A warning gives 210 minutes. Mobilisation takes 30; every complete fleet trip takes another 30. The shelter can receive everyone. The warning reaches 360 ordinary and 60 supported travellers. Each trip has 80 places, including eight supported places. Supported passengers board first. Others can use spare supported places, not vice versa.

- **Fund neighbourhood visits.** Reach all 480 people. Keep the same vehicles.
- **Adapt the fleet.** Double supported places to 16 per trip within the same 80. Keep the same outreach.

Before seeing the result, name a priority, choose an investment and predict **who will still be waiting**. Make one decision as a team. No countdown clock is needed.

**Facilitator reveal · keep separate in the player view.** These invented outcomes come from the [flood tests](earth/test_evacuation.py). Equal upgrade cost is a lesson assumption, not a cost estimate. Reached residents are ready at the start; this is not the delayed-grant variant.

| Plan | Ordinary admitted / 400 | Supported admitted / 80 | Total admitted | Lower of the two admission rates |
|---|---:|---:|---:|---:|
| Current service | 360 | 48 | 408 | 60% |
| Visits only | 400 | 48 | 448 | 60% |
| Adaptation only | 360 | 60 | 420 | 75% |
| Both, for comparison only | 400 | 80 | 480 | 100% |

**Debrief.** Visits admit 28 more residents overall than adaptation. Adaptation admits 12 more supported residents than visits. Which result would you defend at a public meeting? What evidence could change your recommendation? Show the two groups side by side before discussing any aggregate. Neither policy is the answer key. A learner can complete the lesson with either choice by identifying the constraint, quantifying the trade-off and defending or revising the decision.

**Replay.** Rewind to the same decision with the same weather and switch investments. Then fund both and move road closure 30 minutes earlier. Only five trips finish: 320 ordinary and 80 supported residents arrive. Where did the new limit appear? Count people still exposed, not predicted deaths.

## Evening refuge: what did the backup protect?

**Guided comparison · 10 minutes.** A resident needs a powered aid and a cool place from 18:00 to 22:00. The hall has a trained team and space. The last accessible bus leaves at 21:59. Will buying more cooling equipment help this resident tonight? Ask the learner to identify the first barrier and name one change that removes it.

**Reveal after the decision.** The resident cannot book the full visit. Move the return to 22:00 and compare two service records: one shows an hour above the room limit but continuous aid power; the other shows a cool room but two hours without the aid. Ask which facts the statement “the refuge stayed open” omits. The records are illustrative, not equivalent-cost alternatives or medical advice. Use the [heat example](earth/README.md#4d9c--heat-health-services-and-worker-protection) for the figures. In independent play, hide the prompts, not the timetable or the two service indicators.

## Smoke and heat: when did both services work?

**Guided comparison · 10 minutes.** Two people spend four hours in a refuge. The operator says that cooling met its target for three hours and indoor particles met their target for three hours. Can the class tell how long both targets were met? Ask for the best and worst possible overlap before showing the hourly records.

**Facilitator reveal.** If both failures coincide, the overlap is three hours. If they occur in different hours, it is two. The [worked hall](earth/README.md#4d9d--wildfire-and-smoke-protection) misses the particle target first and the temperature target second. Only four of eight occupant-hours meet both targets. Replay with continuous filtration and an exhausted spare supply. Ask what failed this time: electricity, supplies, or access? Keep the hourly evidence available even when hints are disabled.

## Two towns, one river

**Composable exercise · 15–25 minutes.** Two councils share a bridge gauge. The lower channel carries 100 m³ each hour. The upper town receives 120 m³ of runoff in the first hour, and a separate lower tributary contributes 40 m³ in that hour. Both then run dry. The upper council wants to double drainage from 60 to 120 m³ per hour. Ask each team to draw three hourly bars before deciding whether to support the upgrade.

- **Lower town only:** supply bridge volumes of 120, 0, 0 m³. Compare a defence carrying an extra 40 m³/h with a connected floodplain holding 60 m³ and returning up to 30 m³/h. Where does any excess go?
- **Upper town only:** manage the drains and a 60 m³ detention park. The downstream response stays automatic. Can the council keep its streets dry without increasing the peak at the bridge?
- **Both towns:** replace the supplied bridge record with the upper town’s actual discharge. Split responsibility between teams or let one player coordinate. Do not add the record and the simulated discharge. Give each team the same timeline and a report for both towns.

**Facilitator reveal.** Faster drains alone shift 60 m³ of ponding from the upper streets to the lower town. The defence sends a higher peak onwards. The park and floodplain can give the same final discharge sequence, but different communities give up land. Who should pay? Replay with a second storm before the park empties. The [worked comparison](earth/README.md#4d9e--urban-drainage-and-river-flooding) and [tests](earth/test_flood.py) exercise the fixed-versus-linked input; the team interface is a proposal.

## The Estuary: when is waiting too late?

**Council exercise · 20 minutes.** It is 2030. The council meets every ten years. Under three conditional futures the existing barrier first misses its service target in 2095, 2075 or 2060. A replacement takes five years of investigation and twenty more years to deliver. Housing development will occupy the proposed alignment at the start of 2040 unless the council reserves it or commits to the project earlier. No probabilities are assigned.

1. Choose whether to commit now, reserve land, commission a survey, combine the preparatory actions or wait. Name the trade-off, including the opportunity cost of tying up land. Which paths can your decision still accommodate at the 2040 review?
2. At that review, test the higher-rise path. Does the alignment remain available? Can the project still be delivered on time? Distinguish the engineering deadline from the last meeting at which the council can act.
3. Replay a two-hour high tide with a working barrier but unavailable pumps. The river adds 100 and 60 m³; the inland buffer holds 100 m³. Does a taller crest solve the problem?

**Facilitator reveal.** The higher path requires a decision by 2035 without prior studies. The last regular meeting is therefore 2030. Reserving the land and finishing studies before the next review allows a 2040 decision and 2060 commissioning. Either preparatory measure alone falls short in this particular case. Under the pump outage, 60 m³ exceeds the buffer even without overtopping. Discuss which risks justify early commitment rather than grading players on whether they guessed a future correctly.

**Composable variant.** Use a supplied river sequence or link the [two towns](#two-towns-one-river). Compare the same mouth flows first, then change the upstream plan. The [worked calculations](earth/README.md#4d9f--coastal-protection-and-adaptive-pathways) use invented inputs. Land prices, habitat outcomes and population relocation are not calculated here.

## One school place short

**Council exercise · 15 minutes.** The estuary council has three suitable vacant homes and 60 units for moving support. Three households accept: three renters with one pupil need 20 units; two owners with one pupil need 25; one resident without formal title needs 15. Consider them in that order. The receiving district has ten clinic enrolments and three school places, including four clinic and two school places already used by local residents. Another household declines and one appeals. Neither decision may be overridden.

1. Which consenting households can move together this phase? Would another home, more moving funds or one additional school place change the result? Try reversing the first two offers. Who waits now?
2. Reveal the [matched follow-up](earth/README.md#4d9g--managed-relocation-and-receiving-communities) for the original order. Compare departures with reduced exposure, remaining income, work, care and community ties. Ask each team to name a problem a report on the old district alone would miss.
3. Give one team responsibility for the receiving district and another for maintaining services at origin. What obligations remain after the last moving grant is spent?

**Facilitator reveal.** Four people move with three school places, six with four. In the first case only three movers leave assessed exposure. The household declining relocation loses its clinic journey; an existing host household faces higher housing costs. Ask for a revised plan, not a maximum departure count. The [tests](earth/test_relocation.py) also allow the same clinic access observations to come from a transport schedule or a supplied record.

## Who gets the lights back first?

**Emergency council · 15 minutes.** East has 900 households and West has 100. One repair team can restore East after two hours and West after 24 hours, or restore both after five hours. Ask the council to choose a plan and justify its measure of success. What would the public report at hour 12 say under each plan?

**Second briefing.** The western clinic has four hours of tested backup. Its illustrative service target allows at most one consecutive hour without power. Revisit the choice. Could the council keep the original plan by arranging another independent supply? How long would it have to last? A neighbouring crew may be requested, but a regional storm might keep it at home.

**Facilitator reveal.** East loses 4,200 household-hours versus 5,000 under Both. Yet its clinic faces 20 hours without power versus one. To meet the target under East with continuous backup from hour zero, the clinic would need 23 hours of coverage, 19 more than it has. Compare a fixed backup profile with the [shared battery calculation](earth/README.md#4d9h--essential-service-continuity-and-recovery-logistics). Ask what happens to the water pump if the clinic takes priority. These are invented service targets, not medical advice.

## The last meadow or the larger reserve?

**Local stewardship council · 15 minutes.** You have 100 budget units and ten field days. Either agreement needs 60 in compensation, 40 for annual care and ten days each year. Both communities have authorised the proposed access terms. Choose between 100 ha of native meadow and 500 ha of woodland. Write down what you want the agreement to achieve.

**Second briefing.** Without action, the area meeting the meadow condition test is expected to fall from 90 to 50 ha this year. Woodland in good condition would fall from 450 to 440 ha. Would you change your vote? What if seasonal access to the meadow has not been agreed?

**Facilitator reveal.** Show the [follow-up surveys](earth/README.md#4d9i--habitat-protection-and-stewardship). Protecting the meadow leaves 85 ha in good condition. Ask how a loss of five can also mean 35 saved. The neighbouring grassland comes in 15 ha below expectation, leaving +20 across the landscape versus +8 under the woodland plan. Ask what evidence would distinguish displaced grazing from drought.

**Replay.** Withhold the neighbour survey. Which claims can the council still publish? Then reveal 130 ha instead of 155: the landscape difference becomes −5. Finally, offer only 39 units next year. The reserve remains designated, but neither agreement can fund care. All figures are illustrative.

## Valley or ridge?

**Habitat planning board · 15 minutes.** A woodland species can cross up to 100 m of exposed ground between resting places. You have 20 units and four field days for upkeep. Spend it all on a bridge across a 90 m gap to the valley, or split it equally between an 80 m gap to a grove and another 100 m to a cool ridge. Both destinations support breeding today. The grove offers shelter but no breeding sites. Draw the routes and choose one. What would you monitor?

**Second briefing.** Under a warmer climate, the valley no longer supports breeding. The grove might lose its shelter in drought. An unwanted organism on the ridge can cross 120 m at a time and also rests in the grove. Which risks does each plan leave? What changes if only three field days remain?

**Facilitator reveal.** With shelter, the grove makes both the outward journey and unwanted return passage possible. Without shelter, the focal species cannot complete the second leg. Three days cannot cover both links or the bridge. Now show the [repeat surveys](earth/README.md#4d9j--habitat-connectivity-and-climate-refuges): crossings fall from 12 to five while recruitment rises from zero to three. Ask whether fewer crossings prove failure, or whether three recruits prove long-term success.

**Linked play.** Give the board 120 units and 14 days before [core habitat care](earth/habitat.py). Spend 100 and ten there, then use only the balance for links. Compare against the standalone decision. Do not pay again to assess a second species on the same maintained network.

## Plant or let it grow?

**Restoration council · 15 minutes.** You have 60 units and six field days. Spend them helping native woodland regenerate across 60 ha at a forest edge, or planting 600 locally raised plants across 15 ha of a former extraction pit. Both communities agree. The edge has nearby seed trees; the pit has none. Choose a site and name two things you will measure three years later.

**Second briefing.** The pit soil is still compacted. Can the nursery solve that problem? Would you move the stock to a nearby native grassland instead? Replay with the soil repaired by an earlier programme and the same remaining budget. Decide how to fund care next year if it needs ten units and two days.

**Facilitator reveal.** Show the [survey table](earth/README.md#4d9k--native-regeneration-and-active-restoration). Of 600 marked plants, 480 survive the first survey and 300 remain after drought. The pit also has three natural recruits per hectare. Should those recruits count towards survival? Which site is now closer to intact woodland? Ask why that answer alone cannot tell us which treatment would work better on a third site.

**Linked play.** Start with 80 units and ten days. Spend 20 and four on [passage maintenance](earth/connectivity.py) before allocating the balance. If that passage leads to the pit, what evidence would convince you that seeds now reach it? A line on a map is not enough.

## Which collection survives?

**Conservation trustees · 15 minutes.** Your annual allowance is 30 units and three curator days. Each holding needs ten units and one day. The valley centre can maintain material from the north, south and island populations. An upland centre can maintain an independent second copy from the north. Choose three holdings. Now imagine a long outage disables the whole valley centre. Would a second refrigerator in the same building have changed your decision?

**Second briefing.** The island holding is a living collection. What if ordinary seed storage is unsuitable for this species? A proposal to move the species into a cooler catchment has passed independent ecological review, but the recipient community has not agreed. Choose whether to defer or decline. What evidence would you seek before reconsidering?

**Facilitator reveal.** The [two budgets](earth/README.md#4d9l--conservation-collections-and-species-recovery-decisions) trade three represented origins without backup for two with one independently backed up. Neither measures diversity within an origin. A favourable review cannot substitute for consent. Even with clearance, wild surveys show presence, zero observed recruits and then a missed recruitment count. Ask what the trustees can honestly claim.

## What does the barrier do?

**Basin council · 15 minutes.** Spend 80 of 100 units on one priority including monitoring: safeguard an intact upstream wetland, address an identified pollution source or reopen a blocked river connection. The barrier also supplies power and flood protection. Which services and agreements must be checked before work begins?

**Replay.** Upstream pollution is now controlled and replacement services are agreed. Show the [seasonal observations](earth/README.md#4d9m--river-reconnection-and-wetland-recovery) after reconnection. Ask one group to report progress since degradation and another to assess the gap to an intact wetland. Did the river spend too few or too many days on the floodplain? What else would you need to know?

**Facilitator reveal.** Native share rises from 20% to 50%, still 30 percentage points below the intact site. Inundation lasts five days longer than at the reference. Replace the final downstream peak of 0.4 m with a [flood exercise](earth/test_wetlands.py) result of 0.8 m, against 0.6 m initially. The ecological gain remains, but the downstream safety conclusion changes.

## Room for the marsh

**Coastal planning hearing · 15 minutes.** A marsh occupies a 20 m strip rising 1 cm per metre inland. Relative sea level rises 10 cm while sediment adds 4 cm and erosion removes 2 cm. Decide how much land to reserve behind the marsh. The developer offers only three metres. How wide a suitable strip would remain?

**Second briefing.** Two surveys find 12 m then 16 m of restored cover. For this exercise, count only the width confirmed twice. Compare the [hybrid shoreline and barrier](earth/README.md#4d9n--living-shorelines-and-coastal-migration-space) with a bare shoreline under one storm. Invite the neighbouring town and the fishing cooperative to respond.

**Facilitator reveal.** Eight metres of migration space retain the full width; three leave 15 m. The hybrid reduces local crest exceedance from 30 to 3 cm but neighbouring depth rises from 10 to 16 cm. Fishing access falls from 100 to 85 days. Ask who should negotiate the next design. Carry the 85 days into the next exercise instead of adding a second access allowance.

## Where did the boats go?

**Fishery council · 15 minutes.** A household fishes four days in a nursery and six outside it. Patrols cover all four nursery days. Compare moving those four days outside with paying three units per day for four days of alternative work. Recorded catches are 20 and 12 kg respectively. Each kg earns one unit. Four kg are exported in either case. A daily fish and grain basket costs three units. The household has no other cash and the market has ten grain portions.

**Facilitator reveal.** [Both plans](earth/README.md#4d9o--fisheries-recovery-and-marine-protection) record two kg per fishing day. Only the second reduces total fishing effort. Earnings of 20 versus 24 buy six versus eight complete diet days. Increase exports to ten kg in the second plan. Even with extra cash, only two fish portions remain locally. Ask which stock observations would be needed to claim recovery.

**Linked replay, longer season.** One boat needs the same landing for both grounds. Ten nursery days plus 80 outside days fit the original 100-day season. After the [marsh decision](#room-for-the-marsh), only 85 are available. Moving effort alone fails. Can five days of alternative work funded by 15 units make the revised season feasible?

## Has the reef returned?

**Reef board · 15 minutes.** You have 70 units but only three team days. Each option needs all three days: protect a cooler refuge for 30, reduce runoff at the bay for 40, or run a 12 m² restoration trial for 60. Only 10 m² is authorised for trials. Choose a plan and specify how you will judge success after a second marine heatwave.

**Second briefing.** Reveal only the managed bay's coral cover: 60%, 32%, 44%, 20%, 60%. The heatwaves occur at the second and fourth observations. The comparison plot ends at 42%. Write a public statement, then reveal the [full surveys](earth/README.md#4d9p--reef-resilience-and-marine-heat-monitoring).

**Facilitator reveal.** Water is clearer and cover has returned. Massive corals now dominate instead of branching forms. Structural relief falls from 45 to 22 cm, fish richness from 30 to 19 species and fishing income from 1,000 to 760. An independent assessment finds the historic community infeasible over this planning horizon. Revise the statement and choose a defensible objective for the next funding round. What can local action still accomplish under shared warming and acidification?

## One more trip

**Upstream and downstream councils · 15 minutes.** Replay [Six trips before the river rises](#first-paper-prototype-six-trips-before-the-river-rises) with 480 residents, full outreach and 80 places per convoy. The upstream observer takes a reading 240 minutes before the road closes. Manual reporting takes 40 minutes, telemetry ten. Allow 15 minutes for interpretation, five for radio outreach and 30 to mobilise. Each complete trip takes 30 minutes. How many people can reach shelter under each plan?

**Second briefing.** The automatic report comes from the right gauge but uses an old reference level. The manual report is valid. Would you still pay to keep the manual channel staffed? Replay with both reports valid but the radio announcement one minute later. Finally, ask whether either channel may relay the reading across the border without a sharing agreement.

**Facilitator reveal.** The [linked replay](earth/README.md#4d10a--field-reporting-and-usable-warning-time) leaves 150 or 180 minutes for travel. That allows five or six complete cycles: 400 or 480 arrivals. The bad automatic report leaves only the manual option. A one-minute delay reduces 180 to 179, costing the last trip. Neither route bypasses sharing rights. Ask which investment would give the sixth trip a margin for delay.

## Did the drought ease?

**Basin council · 15 minutes.** A partner will leave the regional observatory at the end of March. You have 40 units. Keeping the old records and calibration history costs 10, overlapping the instruments costs 20 and renewing the replacement service costs 30. Choose contracts and explain what you will still be able to report in June. Would you ask for another 20 units?

**First briefing.** The old instrument reports storage changes of 0, −4 and −8 mm from January through March. The replacement reports −4, −8 and −12 mm from April through June. A newspaper calls April the turning point. Can you defend that headline? Which readings would your plan actually retain?

**Facilitator reveal.** Replay with all 60 units. During February and March the replacement recorded +4 and 0 mm alongside the old instrument. It read 8 mm higher both times. On a common basis April is −12 mm, a further 4 mm decline. The [worked comparison](earth/README.md#4d10b--shared-earth-observations-and-instrument-continuity) ends at −20 mm. Ask why a subscription alone would not have resolved the apparent rebound.

**Independent check.** Reveal a June field estimate of −14 mm. The exercise allows 2 mm disagreement. Publish both estimates and flag the difference. Replay with the field visit missing instead: what changed about the evidence, and what changed about the water itself?

## Which warning would you buy?

**Emergency procurement board · 15 minutes.** Show the [four forecast cases](earth/README.md#4d10c--forecasting-machine-learning-and-decision-quality) without the results table. Each district has ten residents who need assistance if the event occurs. Trigger at 50% or above. You have 200 units for the season and each grant costs ten. Choose a service using probability error and electricity use. Which district might object?

**Second briefing.** The physical forecast arrives 120 minutes before the deadline. The learned forecast and the equal blend arrive 90 minutes before it. Approval and outreach take 20 minutes in parallel, delivery takes 20 more, and people need 60 minutes to act. Count payments separately from timely assistance. Would you change your purchase? What if the learned service could deliver ten minutes sooner?

**Facilitator reveal.** The learned forecast has the best average probability score but misses the hills event. Its valley grants arrive too late to act. The blend triggers on both events but is also late. The physical service gets timely grants to all 20 people across the two events. Saving ten minutes on the learned service helps ten people in the valley without changing its probability score.

**Replay.** Lower the threshold to 40% for all alternatives. The physical service now triggers on every case. A false alarm spends 100 units, the first real event spends the rest and the hills receive no grants on the final event. Ask whether the next investment should improve forecasts, shorten delivery or expand the emergency fund.

## The library is closed

**Heatwave information desk · 15 minutes.** At 17:20 the library is closed. The hall has five cooled places for 18:00–20:00. The only bus leaves at 17:40 with five seats and a return trip. Five people ask for directions. A and B use the English digital guide or phone. C uses the Spanish guide, a translated notice or phone. D uses the notice or phone. E has only the phone. Use each person's first available option in that order.

**First briefing.** The bilingual digital guide still lists the library from a 16:50 check. A Spanish notice checked at 17:15 and a bilingual adviser checked at 17:20 give the hall address. The adviser takes eight minutes per call, in A–E order, until 17:44. Compare each channel alone. Which one gives the most answers? Which gets the most people to the hall?

**Second briefing.** Combine all three, suppressing records more than 25 minutes old at answer time. Write down who speaks to the adviser and when each call finishes. Then correct the digital listing at 17:20. Who benefits even though they cannot use the digital guide?

**Facilitator reveal.** In the [linked exercise](earth/README.md#4d10d--public-information-and-accessible-digital-assistance), unchecked digital guidance sends three people to the wrong site. The notice alone and the phone alone each get two people to the hall. The combined plan gives five correct answers but E finishes at 17:44. After the update E is first in the phone queue and finishes at 17:28. All five can attend. Replay with three staffed places or an inaccessible entrance. What should the city measure besides response volume?

## One crew, two alarms

**Water utility dispatch · 15 minutes.** Three pumps serve 10 households (A), 100 (B) and 40 (C). You have one crew, two replacement seals and a 12-hour shift. Each inspection shuts a pump for two hours, including preventive repair if needed. A breakdown takes four hours to repair. Finish work already started; then handle breakdowns before inspections. The predictive dashboard flags A and B together at hour zero. Decide which goes first and state your rule before seeing the inspection results.

**Facilitator reveal.** A is healthy. B will fail at hour 1 unless isolated for repair first. At hour 4 another alert flags C, which has been faulty since hour 3 and will fail at hour 8. Draw the crew timeline. Multiply each pump's offline hours by the households it serves, including planned inspections. Which failure did the dashboard miss?

**Replay.** The dashboard missed neither fault. Taking A first costs 600 household-hours of service; taking B first costs 300. Compare [four strategies](earth/README.md#4d10e--predictive-maintenance-and-asset-diagnostics) on the same history. A fixed schedule visits B at 0 and C at 2; the condition monitor flags B at 0 and C at 4. A visit can detect only faults present on arrival. Why is C's scheduled inspection too early?

**Linked challenge.** Remove one seal. Which alarm is now impossible to act on fully? Then give B a backup route through A, but put both on the same electricity feeder. Use [the service continuity tests](earth/test_maintenance.py) to distinguish pump downtime from household water interruptions.

## Where did the savings go?

**Forecast centre procurement board · 15 minutes.** Your existing fleet delivers 100 accepted forecasts using 1,000 kWh. Efficient electronics delivers the same workload in 600 kWh. A specialised accelerator finishes ten minutes faster than the efficient system but uses 700 kWh. All three meet the 50-minute deadline and the same quality requirement. Choose a bid. What additional information would make the fastest option worth buying?

**Second briefing.** The research team requests 180 forecasts. Each efficient run needs 5 kWh of active electricity. Keeping extra equipment powered raises period idle use from 100 to 180 kWh. Your electricity allowance is 1,000 kWh and your cooling water allowance is 1.8 m³. Each efficient attempt consumes 0.01 m³. Would the plan fit if spare capacity on existing machines kept idle use unchanged?

**Facilitator reveal.** The [meter comparison](earth/README.md#4d10f--computing-efficiency-accelerators-and-rebound-effects) shows 1,080 kWh with extra powered equipment, or 1,000 kWh with existing headroom. Both consume 1.8 m³. The first uses 120% of the expected savings, the second 100%. Ask whether releasing electricity for other users or generating 80 additional forecasts better serves the district.

**Replay.** Return to 100 forecasts. Electricity emits 0.4 kg CO₂e/kWh; making the replacement and retiring the old fleet adds 200 kg CO₂e once. Compare the acquisition period with the next period. Then use [Which warning would you buy?](#which-warning-would-you-buy) to ask whether an earlier result changes who gets timely help. Count each computing load only once.

## Which quantum project should we fund?

**City engineer · 10 minutes.** After a flood, six streets A–F need assessment. You have 110 credits and four inspection slots. A conventional survey costs 10 and flags A, B, C, E in order. Adding gravity measurements brings the survey price to 30 and changes the queue to B, E, D. Each excavation costs 25 and closes one street for two days. Choose a queue and write down which streets will remain unverified before opening the inspection records.

**Materials laboratory · 5 minutes, playable separately.** Two candidate materials must each score at least 0.95 within 50 minutes. Conventional software takes 40 minutes each, 20 kWh total and one staff hour. Experimental runs take 25 minutes each, but X needs a retry. The batch uses 24 kWh and two staff hours including the failure. Both final scores are 0.95. Electricity costs 0.5 credits/kWh and labour 20/hour. Would you switch for lower operating costs?

**Facilitator reveal.** Only B and E contain confirmed hazards. Both queues find both. The [trial accounts](earth/README.md#4d10g--quantum-sensing-and-experimental-computing) show that avoiding one clear excavation saves 25 against a survey premium of 20 and cuts closures from eight to six street-days. The laboratory pays 52 instead of 30. Ask each team what evidence, if any, the other team's result supplies for its own decision.

**Replay.** Limit the city to two digs. Which hazard does the conventional queue miss? Now move the hazard at B to F without changing either queue. What would the city learn if it never checked unflagged streets? Separately, tighten the laboratory deadline to 49 minutes. Charge the retry even though X now misses the deadline.

## Who stays through the flood year?

**Research council · 15 minutes.** A flood office can handle one urgent modelling request each year. Five arrive this year. Rank them before allocating four discretionary credits. Each extra request costs one credit. Two university fellows, A and B, each need two credits to stay for a year. Each supervises one student who needs two uninterrupted years before assessment. You may renew both, one or neither. Tell the districts whose requests will expire unanswered.

**Second year.** Only one new request arrives. You have four fresh credits. A lapsed placement cannot be renewed in this exercise. Each eligible student now passes an independent assessment. How many students finish? Would you have allocated the first grant differently knowing the second year's demand?

**Facilitator reveal.** The [two-year comparison](earth/README.md#4d10h--fundamental-science-and-long-term-research) leaves four, two or zero urgent requests unanswered in year one. Renew every remaining fellow and two, one or zero students finish. No team produces a reusable method during the grant. Ask whether training alone justified the forgone modelling work. A completed model is not a count of lives saved.

**Optional archive round.** An earlier grant produced a method independently checked for rivers. Two districts use it for rivers and a third tries it on the coast. How many distinct verified methods were reused? One, even if the current council funded no fellows. Replay with neither student passing, or delegate the flood office and supply its available slots instead. Keep the same budget rules.

## Power by the deadline

**Grid review panel · 15 minutes.** A community needs 1 MW in each of four hours. The terrestrial solar and battery bid covers every hour for 240 credits and 120 kg CO₂e. A space solar bid quotes 200 credits and 100 kg CO₂e before a separate 40-credit disposal provision. It delivers 1 MW in hours two and four only: construction runs late and a later outage interrupts service. Either team can buy up to 1 MW of backup each hour for 80 credits and 400 kg CO₂e per MWh. Which bid would you advance for further review?

**Facilitator reveal.** Both supply 4 MWh with backup. The [hourly comparison](earth/README.md#4d10i--space-infrastructure-and-frontier-energy-research) gives 60 versus 100 credits/MWh and 30 versus 225 kg CO₂e/MWh. Just 1 MWh of potential terrestrial service is forgone during construction. The other backup hour is an outage. Ask why adding the forgone energy as another emissions charge would double count the gap.

**Replay.** Cut available backup to 0.5 MW in hour three. Can the panel still compare prices for the promised service? Then try an orbital bid that delivers 1.5 MW every hour for 160 credits plus disposal. What happens to the excess without storage or another customer? Would a cheaper bid justify overlooking an absent debris plan?

**Independent service round.** A district needs satellite imagery, navigation and communications. Navigation works and a local radio link restores communications. Which service is still missing? Use the gap in [Did the drought ease?](#did-the-drought-ease) without changing the underlying water balance. This round needs no power simulation.

## One levy, two promises

**Council budget meeting · 15 minutes.** Sixty homes emit 2 tonnes of heating CO₂ each; forty emit 7 each. Everyone stays warm. At 50 credits per tonne, how much can the council return equally to all 100 homes? Assume full collection and no other changes. Announce the dividend before opening the renovation proposal.

**Second briefing.** Crews can renovate 20 of the 40 high emitters before winter. Each falls to 2 tonnes, costs 1,000 credits and saves 250 in fuel purchases this year. The grant is 600; the occupant must contribute 400 upfront. Choose a smaller dividend or request outside funds to keep your announcement. Ask a renovated household and a neighbour still waiting to compare their first-year spending changes against no policy.

**Facilitator reveal.** The [two ledgers](earth/README.md#4d11a--carbon-charges-and-household-dividends) show why keeping the 200-credit dividend takes 17,000 outside credits: grants cost 12,000 and receipts fall by 5,000. Returning only the remainder pays 30 each. The renovated household spends 100 + 400 − 250 − 30 = 220 extra; the waiting neighbour spends 350 − 30 = 320 extra. Both plans use the same crews and save the same fuel.

**Replay.** Thirty applicants have only 399 credits available. Can a year-end dividend help them sign today? Ten completions leave 350 tonnes and a 115-credit dividend. Ask whether a larger dividend means the policy worked better. Then restore all 20 completions and interrupt one payment route: reserve the missing 30 or deliver it offline, never both. For a smaller game, supply available crew slots rather than running construction scheduling.

## Who gets the spare hundred?

**Heating operator, plant manager and registrar · 15 minutes.** The region issues 1,000 allowances, each covering one tonne of CO₂. Heating receives 400 free and the plant buys 600 at auction for 30 credits each. Both previously emitted exactly their allocations. Supply the [renovation](#one-levy-two-promises) result or simply hand the heating team a card showing 300 tonnes this year. The plant offers 40 credits each for the spare 100. Should heating sell, bank or cancel them?

**Separate decisions.** Before revealing the plant's emissions, record whether the trade happened. Then give the plant either a 600-tonne or a 700-tonne production card. Each operator must surrender its own allowances. Who receives the auction money? Who receives the sale proceeds? Can the region meet its aggregate target while one operator is in breach?

**Facilitator reveal.** The [registry replay](earth/README.md#4d11b--emissions-caps-and-allowance-markets) gives the treasury 18,000 and, if sold, heating 4,000. The plant's output determines whether regional emissions are 900 or 1,000 tonnes. At 700 without a trade, the plant owes 100 units even if heating holds 100 spare. At 600, cancelling spare units prevents later use but does not remove another 100 tonnes from the air.

**Replay.** Start from 900 tonnes with heating banking 100. Issue the same awards next year. Heating again emits 300, sells all 200 spare units and the plant emits 800. Compare the two-year sum with two years of 1,000. Then cut the new free allocation to 300: how much can the plant now emit without a breach? Keep the opening bank.

## A deadline is not a heater

**Housing office · 15 minutes.** Four homes A–D each have a restricted boiler installed in 2035 with 25 years of life. In 2050, choose between banning new sales and requiring retirement. You can inspect three homes in alphabetical order and replace one heater. All four apply in that order. Each replacement costs 1,000 credits. A has 999; B, C and D each have 1,000. Who gets a replacement? Who is still waiting, and whose compliance is unknown?

**Facilitator reveal.** A sales ban leaves the working boilers in place until 2060 in this exercise. Under the retirement rule, A cannot pay, B replaces a boiler with ten years left, C lacks an installer and D is unchecked. If unresolved boilers keep running, three still burn fuel. If inspectors shut down A and C, how will those families stay warm? Revisit the [household contribution problem](#one-levy-two-promises).

**Cold-hour replay.** Each home needs 6 kWh of heat in one hour. B's approved heat pump supplies three units of heat per unit of electricity but has only 1 kW of feeder capacity. The [commissioning test](earth/README.md#4d11c--performance-standards-and-phase-out-schedules) leaves B short by 3 kWh of heat. What changes if the feeder can supply 2 kW? Do not count a cold home as an efficiency improvement.

**Policy replay.** Give A an exception through the end of 2050. Who can now be inspected, and what happens in 2051? Alternatively, set a performance limit of 0.125 kg CO₂e per kWh of delivered heat. A conversion supplies all 6 kWh with 0.75 kg CO₂e. Does it qualify, and when will the converted boiler still need replacement?

## Who carries the currency risk?

**Development bank, utility and private lender · 15 minutes.** A grid project needs 1,000 local credits. It will have 1,200 available after operating expenses at the end of year one. Choose a public grant, a local development loan or a private foreign loan with an 80% public guarantee. Both loans charge 10% for one year. The guarantee covers unpaid principal, not interest, and pays at most 800 local credits. Who advances the money? What would you record as public expenditure today?

**Shock card.** The project works as planned, but one unit of foreign currency now costs 50% more in local credits. Tariffs have not changed. Calculate debt service in local credits, paying interest first. Would granting the loan directly in foreign currency instead protect the borrower?

**Facilitator reveal.** The [settlement](earth/README.md#4d11d--development-banks-guarantees-and-currency-risk) requires 1,100 locally or 1,650 on foreign debt. The foreign borrower pays 150 interest and 1,050 principal. The guarantee calls for 360 of the missing 450, leaving 90 with the lender if paid. The guarantee shifts the loss; it does not reduce the borrower's bill. A foreign public loan leaves the public lender with the full shortfall.

**Replay.** Two utilities suffer the same shock. The guarantor has 500 liquid credits and cannot borrow today. Divide the 720 in calls proportionally. What remains unpaid? Separately, revisit [A deadline is not a heater](#a-deadline-is-not-a-heater). Give A one extra credit and keep one installer. Who gains, who waits, and how many more homes have working replacements? Repeat with a second installer.

## What did the green bond buy?

**Treasury team · 10 minutes.** Issue 100,000 credits for five years at 4% annual interest, repaying principal at maturity. Allocate 40,000 to refinancing, 35,000 to solar expansion and 25,000 to a site awaiting grid connection. Draw 40,000, 30,000 and 10,000 respectively. Only the expansion opens: 3 MW, of which 1 MW would have opened anyway. Report unallocated and unspent funds, additional capacity and the final year's payment.

**Independent purchasing team · 10 minutes.** Tender three annual steel deliveries, minimum 80 and maximum 100 tonnes each. Require verified intensity at most 0.5 t CO₂e/t and on-time, conforming steel. An unqualified mill bids 5 credits/t. Two qualified bids are fixed at 11 or half-indexed at 10. Choose at the published index of 1 before opening the next card. No borrowing is required for this round.

**Shock card.** The index rises to 1.4, so the indexed half of the price rises 40%. You need only 60 tonnes. The winner offers 80 conforming tonnes at 0.4 t CO₂e/t. How much is payable? How many tonnes remain surplus? Replay with the same lot arriving late, or without verified emissions.

**Facilitator reveal.** The [two ledgers](earth/README.md#4d11e--long-term-contracts-green-bonds-and-procurement) show zero unallocated, 20,000 unspent, 2 additional MW and 104,000 due in year five. The indexed winner charges 12 per tonne. Pay 960, including 240 for the 20 surplus tonnes. Two future minimum orders total 160 tonnes. A failed delivery earns no invoice under these terms. For an industrial replay, order 100 tonnes each year but delay the qualified line's grid connection until year three. Which promised revenues can the [development bank](#who-carries-the-currency-risk) safely rely on?

## Who pays for the wires?

**Utility board and household representatives · 15 minutes.** Operations need 10 credits and maintenance needs 6. Energy costs a separate 1 per imported kWh. Daytime and evening imports in two one-hour periods are 1/1 for a renter, 0/3 for a solar home, 2/2 for a rural home and 4/3 for an EV household. The solar home serves another 2 kWh locally. Choose a network tariff before learning who can pay.

**Rate cards.** Charge 4 per connection, 1 per imported kWh, 1.6 per kW of each customer's own peak, or 0.1 per daytime kWh and 1.7 per evening kWh. Calculate each bill including energy. Is the sum of customer peaks the same as the network peak?

**Facilitator reveal.** All four [tariffs](earth/README.md#4d11f--utility-governance-and-electricity-tariffs) bill 16 for the wires. The renter has only 5 credits available, everyone else 20. The fixed tariff leaves 1 unpaid and only 5 for maintenance after energy and operations. Try a 3-credit connection charge and a public payment of 4. Who now carries the cost?

**Independent replays.** Under usage pricing, give the rural home 2 kWh of daytime rooftop supply. What happens to maintenance funding and evening demand? Reset, then shift 1 kWh of EV charging from evening to day under time-of-use pricing. Compare the new peak with the cash available. Finally, ask how you would distinguish a home using solar during an outage from one simply going without electricity. Supply the meter cards directly or link a household electricity simulation, never both.

## Whose wind farm?

**Town meeting · 15 minutes.** A wind farm needs 1,000 credits. In a cooperative, household A can invest 750 and B can invest 250. C wants the minimum share of 100 but has only 60. D does not apply. An outside developer offers a quarter of distributable income to a fund shared equally by all four homes. The municipality could instead own the whole project. Decide what matters most: local income, the number of households receiving it, or control over the project.

**Sales card.** The farm delivers 125 kWh at 2 credits/kWh. Pay 50 in operating costs and reserve 40 for maintenance before distributing income. Compare the three proposals. Now let the cooperative vote on the same 25% fund. A votes no; B, C and D vote yes. First count only members, then let each household vote. Who changes the outcome?

**Facilitator reveal.** The [distribution table](earth/README.md#4d11g--cooperative-and-community-ownership) gives A and B 120 and 40 under the cooperative. A tied member vote fails. A resident majority passes the fund, changing household receipts to 100, 40, 10 and 10. The outside developer distributes only 40 locally but reaches every home. The municipality retains 160 without promising any household a payment.

**Replay.** Construction costs rise by 200 before the first sale. Investors must cover the increase in proportion to their shares. A has 900 total and B has 275. How much is missing? Separately, hold financing fixed and cut delivered energy to 40 kWh. Can anyone still receive a dividend? For a linked round, bring in [Who pays for the wires?](#who-pays-for-the-wires) and ask whether paying a non-member 10 credits changes an outage already recorded at their home.

## Paid but still without power

**Service agency · 15 minutes.** You have 16 credits for a two-hour emergency. Electricity costs 2 credits/kWh. Four homes each need 1 kWh per hour; C also needs 1 kWh per hour for medical equipment. A, B and C can buy their full needs. D can collect cash offline but has no utility account or retail electricity supply. In A–D order, incomes are 100, 101, 80 and 60. Only B starts with electricity money: 1 credit.

**Choose a policy.** Pay 4 to everyone, or pay 4 to each home with income at or below 100 plus an extra 4 to C. Pay before the first hour. Each home buys what it can for the current hour, powering medical equipment first. Count fully served household-hours, unmet kWh and medical interruptions separately. Who is worse off at income 101 than at 100?

**Facilitator reveal.** The [service comparison](earth/README.md#4d11h--essential-services-and-household-income-protection) shows five of eight household-hours fully supplied under universal support and four under targeting. Targeting cuts unmet electricity from 4 to 3.5 kWh and prevents C's second-hour medical power interruption. Both policies pay 16. Which outcome would you prioritise?

**Replay.** Under targeting, give responders a separate 1 kWh each hour, allocated after household purchases. Try D first, then B first. Does the same total conceal a different household losing service? Separately, delay A's payment until hour two or close D's offline desk. Distinguish late payment, an outstanding entitlement and an electricity shortage. A cash-only game can use supplied grid limits; a linked game can replace those limits with actual available power.

## Who keeps the savings?

**Tenant, landlord and housing office · 15 minutes.** A household has 1,000 credits for a winter month's rent and energy. It pays 800 in rent and 200 for energy. The landlord can contribute 3,000 towards a 10,000 renovation. The council offers a 4,000 grant and a 3,000 advance repayable on sale. Both parties must agree. Negotiate a permitted rent increase before revealing the winter bills.

**First winter.** The building uses 250 instead of 500 kWh. Its bill falls to 100 and uncomfortable occupied hours fall from 30 to five. The landlord charges 920 rent. Is the household better off? Compare an increase limit of 50 that is respected with the same limit that is ignored. How much would the tenant challenge? If only 2,200 is recoverable when the building sells, what remains due to the council?

**Facilitator reveal.** The [two comparisons](earth/README.md#4d11i--rental-incentives-and-renovation-finance) give 1,020 combined costs at the observed rent and 950 if the limit is respected. The excess rent is 70. The unpaid advance balance is 800. Now reveal that the original household moved and pays 900 rent plus 180 for energy elsewhere, with 40 uncomfortable hours. Which results belong to the building, and which to the original residents?

**One-crew replay.** Choose between the first home and a second using 400 kWh with 65 uncomfortable hours. Both tenants want work and would stay. Reveal afterwards that both renovations would reach 250 kWh and five uncomfortable hours. Which allocation saves more energy? Which restores more comfortable hours? Repeat with no inspector available or with the original tenant's forwarding address unknown.

## Three independent choices

| Setting | Example options | What changes |
|---|---|---|
| Guidance | Guided, adviser on request, independent | Prompts, explanations, suggested comparisons and pauses. Never change the outcome of identical actions. |
| Responsibility | One decision, linked services, whole region | Which decisions the player owns. State what is fixed or delegated, show its costs and allow inspection. |
| Challenge | Practice, standard, stress test | Declared world assumptions such as budget, staffing, spare capacity or forecast uncertainty. Keep physical rules and accounting unchanged. |

For the flood, practice can fund both improvements; standard funds one; a stress test can narrow the safe window. Publish the changed assumptions before play, not the future event realisation. A guided stress test and an independent practice run are both valid. Offer named presets rather than requiring setup. Accessibility, readable units, pause and screen-reader alternatives belong to every preset. A lesson's value judgement or assessment rubric is separate from difficulty.

## What a scenario pack needs

1. **Identity and prerequisites:** stable ID, version, compatible model version, language, estimated time, learning question and optional prior lessons. Permit direct entry and a self-contained starting state.
2. **World:** reference [catalogue IDs](earth/catalogue.json), supply local assets, obligations, constraints and data sources. Distinguish hypothetical values from observed evidence. Avoid copying simulation logic into lesson content.
3. **Decisions:** specify what is visible at each point, allowed actions, costs, delegated policies and the next decision trigger. Branch on measured outcomes, not a prescribed sequence of clicks. Include a route forward after a poor result.
4. **Events and replay:** keep future events separate from the player's forecast. Record scenario and rules versions, starting state, selected settings, decisions and event sequence. Replay the same external conditions to compare policies; label a changed-weather run separately.
5. **Evidence and completion:** define the metrics, population denominators, outcome breakdowns, reflection prompts and a stopping point. Separate finishing a lesson, meeting a service target and demonstrating understanding. Do not grant a campaign victory for passing a lesson.
6. **Teaching materials:** separate student briefing, optional hints, facilitator notes, alternative defensible answers and worked arithmetic. Validate references, costs, reachable endings and example outcomes before distributing a pack.

## Educational use and licensing

A school could assign a single scenario or a sequence, e.g. [school solar](earth/README.md) → [false alarms and relief funding](earth/test_alerts.py) → the flood → [cement and carbon claims](earth/test_removal.py). Each can stand alone. In a longer class, different teams can represent residents, transport operators and the treasury, then compare decisions under the same conditions.

Prioritise an offline lesson pack, printable briefing, shared-screen facilitation and a local export of decisions, outcome tables and written reasoning. A teacher should be able to change the budget or add a local case without editing Python. Default to no student accounts or telemetry. A roster, LMS integration or institutional reporting would be a separate product and privacy decision, not a simulation requirement.

Keep rights to the engine, scenario text, datasets and third-party illustrations separate. Record attribution and redistribution permissions per pack. Do not ship original game text or private research notes with a classroom edition. Decide institutional terms and pricing separately from gameplay.

## Prototype gate

Before choosing a general scenario format, run the flood on paper with first-time players. Can they make a choice without seeing the graph, explain the difference between reached and admitted, and revise a plan after replay? Then try the school feeder case: if the same briefing, decision, comparison and debrief structure works for both, prototype the smallest shared runner. A later 4G check should confirm that changing guidance alone never changes simulated outcomes.
