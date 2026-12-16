# Earth 2100 · Stage 4A — What belongs in the technology network?

[Research index](README.md) · [Stage 3 inventory](README.md#stage-3-inventory) · [Next steps](HANDOFF.md)

**Design decision:** research expands what people know how to do. It does not install anything. A region can adopt an existing design without inventing it locally, lose the ability to operate equipment without forgetting the science, and improve living standards without discovering anything new.

The player should be able to select an unmet need and ask: **What can I do now? What is stopping the next step? What would research change?** These are three different queries, not three levels of a single progress bar.

## 1. Give each concept one job

Use five kinds of reusable definition. They can all appear in the network, but only a question with an unresolved technical or scientific result belongs in the research queue. The examples below illustrate classification, not final Earth IDs.

| Kind | Question | Example | What changes in play? |
| --- | --- | --- | --- |
| Knowledge | What is understood or demonstrated? | Evidence that a tandem cell design retains performance under relevant conditions | A study narrows uncertainty, rules out a design or supports a new option. It need not succeed. |
| Capability | Who can reliably perform a task, at what scale? | A qualified installation team or a laboratory able to test modules | Train, contract, share or lose capacity. A team can be occupied elsewhere. |
| Project | What can an actor undertake at a site or in a programme? | Fit a school roof, reinforce a feeder or restore a wetland | Commit time and inputs. Completion can create, change or retire an asset, capability or ecosystem condition. |
| Institution | Who may act, who pays and what obligations persist? | A connection agreement, rental rule or community operating charter | Adopt, administer, enforce, revise or let lapse. A legal right is not physical capacity. |
| Operation | What can run repeatedly with available inputs? | Generate solar power, dispatch stored energy or staff a cooling refuge | Use existing capacity to provide a measured flow or service during a particular interval. |

**Research is an activity, not a synonym for all five kinds.** Represent a research effort as a project whose potential output is knowledge. Training for an established task builds capability. Testing whether an installed system meets an existing standard qualifies that installation. A field trial could do both, but the results must be recorded separately. An unsuccessful trial may be informative without qualifying a product.

**A facility is an asset, not a discovery.** The catalogue describes a type of facility and the projects and operations associated with it. A particular array at a school is an asset in a scenario. A standing forest, a workforce, a carbon stock and a treasury balance also persist between turns, but need different units and rules. Do not turn each building, worker or tonne into a new graph node.

**A service is delivered; an outcome is evaluated.** Electricity delivered to a school is a flow. Safe classroom hours depend on that electricity, weather, ventilation, occupancy and other conditions. A policy can help obtain the service, but cannot claim the resulting hours a second time. A target such as universal access is a test over outcomes, never an unlock.

### What earns a separate definition?

1. Split a candidate where the player can make independent decisions or one part can fail while another still works. A grid connection can be approved before the transformer arrives.
2. Reuse a definition when the same task or physical stock serves several branches. A battery supporting a clinic and a virtual power plant retains one identity and one charge state.
3. Use a variant when only parameters differ. Split variants if they introduce a distinct operating requirement or choice, such as islanded service rather than a larger ordinary grid-tied array.
4. Keep descriptive facts, resources, hazards and metrics outside the prerequisite graph. A hot summer changes demand; it is not a technology required to learn cooling.
5. If the only effect is a percentage bonus, identify the process that changes and the comparison case. If neither can be named, retain the idea as a research note rather than a playable definition.

## 2. Separate the catalogue from the world

| Layer | Belongs here | Does not follow automatically |
| --- | --- | --- |
| Evidence | Source, date, scale, confidence, limitations and historical analogue | A laboratory result is not a regional deployment rate. |
| Reusable catalogue | Definitions, available actions, relationships, required conditions and possible outputs | A project type is not a funded order. |
| Scenario state | Date and place, actors, accessible designs, operating rights, staff, assets, inventories, commitments and hazards | Global availability does not grant every region a supplier or licence. |
| Results | Actual flows, service delivered, costs, distribution, emissions and changes in ecological condition | A completed project is not proof of a benefit. |

Track **evidence maturity**, **regional access** and **available scale** independently. The [Stage 3A bands](missing/electricity.md) are illustrative project settings, not measured lifetimes for every region. A commercially available module can be imported; local module manufacturing is necessary only for the local-production route. An inherited asset may continue functioning after imports stop, until a replacement or service is needed. Check access when the action needs it, not retroactively.

For every requirement specify the actor, place, phase and scope. A national licence, an idle crew in another district and a spare transformer on the wrong feeder are not interchangeable. A region may have multiple qualifying providers. Borrowed equipment and contracted labour must come from an identifiable source.

## 3. Give relationships precise meanings

Read each row from the **action being considered**. Keep evidence links separate from gameplay rules. A line in the research tree must never imply that everything connected by it is compulsory.

| Relationship | Meaning | Example |
| --- | --- | --- |
| Requires | All mandatory conditions must hold at the named phase. | Grid export needs applicable authorisation and a usable connection. |
| Alternative route | Satisfy any one complete route. Each route may have several requirements. | Obtain modules through a supplier with delivery, **or** through qualified local production with inputs. |
| Improves | Changes a specific performance limit, cost or delay; not a gate. | Higher efficiency may help an area-limited roof. |
| Consumes or reserves | Draws down a stock or occupies shared capacity for a time. | Construction consumes cable; the crew becomes available again when released. |
| Produces or changes | Creates a defined result in the appropriate account. | Commissioning adds an asset. Operating it supplies electricity. |
| Retires | Withdraws the selected asset’s capability when retirement takes effect. | Closing one station leaves other stations, technical knowledge and stewardship duties intact. |
| Governs | Specifies permission, payment, priority or obligations for a scoped action. | A tariff sets export compensation; it does not create export capacity. |
| Measures | Provides evidence about state or outcomes. | A meter reports export; it does not generate power. |

**Timing matters.** Check eligibility to start, conditions for commissioning and requirements during operation separately. An unavailable input can block one route, reduce throughput or halt an operation. Name which. A lost maintenance contract does not erase the installation or its underlying science.

**Avoid false cycles.** A manufacturing plant needs electricity and may later supply parts for a larger grid. Existing supply or imports can start that process. Test whether there is a feasible starting route, not whether the whole network is acyclic. A closed set of mandatory prerequisites with no inherited or external entry is a design error. Resource competition and feedback through later outcomes are not research prerequisites.

**Substitution is relative to a service.** A battery and insulation may both reduce evening grid demand, but insulation cannot supply a medical device. Compare portfolios at the same service requirement, duration and location. Do not encode a universal 'replaces' edge.

## 4. Worked slice · a school roof on a constrained feeder

The school wants lower electricity purchases and a room that remains usable in a heat emergency. These are separate objectives. Begin with [G1](missing/generation.md), [N2–N5](missing/grid.md), [S1 and S7](missing/storage.md), [P4 and P7](missing/policy-finance.md) and [B16](missing/heating-cooling.md). [Quantum Power](retrospective/quantum-power.md) suggests an optional tandem research question, not an inherited prerequisite.

| Player decision | Classification | What changes, and what does not? |
| --- | --- | --- |
| Investigate tandem durability | Research project → knowledge | May qualify a design for further development. Conventional modules remain available. |
| Buy commercial modules and contract installers | Procurement and available capability | Reserves equipment and crew time. No new local factory or invention required. |
| Finance the school project through a cooperative or public lender | Alternative institutional arrangements | Allocates risk and payment. Neither organisation is a universal construction prerequisite. |
| Install and commission the array | Project → asset | Adds rated capacity at this roof. No annual energy is credited on installation. |
| Accept a limited export agreement | Institution governing operation | Restricts exports by time and site. A feeder upgrade is an alternative to accepting curtailment, not a prerequisite for all PV. |
| Run the array | Operation → electricity flows | Weather and equipment determine available output; local use, export and curtailment share that output. |
| Provide outage service | Separate operating mode | Requires tested island capability, adequate supply and critical-load coverage. A battery alone does not establish that capability. |
| Open a heat refuge | Staffed service → outcome | Check actual indoor conditions, access and hours open. The array alone cannot declare residents protected. |

### Acceptance cases for the Stage 4B prototype

Illustrative inputs, not engineering parameters. Use a one-hour interval, constant rates, no losses and no battery unless stated. In daylight the commissioned array can supply 80 kW AC, the school requests 30 kW and the agreed grid export limit is 20 kW. Assume local service takes priority. The first two rows are eligibility checks; the rest test a commissioned site.

| Case | Given | Expected answer |
| --- | --- | --- |
| Imported equipment | No module factory, but an accessible supplier, delivery, funded order, suitable site, permissions and qualified installers | Installation can start. No tandem research is needed. |
| Competing projects | Two sites request the same single crew for the entire interval | At most one starts with that crew. The other is waiting for labour, not undiscovered science. |
| Normal daylight | Grid online, limited export | 30 kWh used locally + 20 exported + 30 curtailed = 80 available. |
| More efficient modules | Same loads and limit, 100 kW available instead | Still 50 kWh delivered; 50 curtailed. Efficiency alone does not relieve this bottleneck. |
| Reinforced connection | Original array; physical capacity **and** agreement now allow 50 kW export | 30 kWh local + 50 exported, zero curtailed. Changing paperwork alone cannot raise a binding physical limit. |
| Grid outage | Original daylight case, ordinary grid-following installation without island capability | No electricity delivered from the array during the outage. The asset remains installed. |
| Night backup | Tested island, 20 kWh usable storage, 10 kW discharge limit, 15 kW critical demand for one hour, no generation | 10 kWh served, 5 unmet, 10 remain. A full energy inventory did not guarantee adequate power. |
| Aggregation | Register that same battery under S7 | Zero additional installed kW or kWh. Energy already dispatched cannot be offered again. |

The interface should distinguish **known but inaccessible**, **waiting for resources**, **ready to build**, **installed but unavailable** and **operating under a limit**. These describe particular actions and sites, not a permanent global state of solar technology. For example: “Export limited to 20 kW by the connection agreement. Another 30 kW is available at noon. Compare local use, storage or a revised connection.”

## 5. Check the vocabulary outside electricity

| Source case | What the classification must preserve |
| --- | --- |
| [B9 heat pumps](missing/heating-cooling.md) + [P9 rental finance](missing/policy-finance.md) | An owner can finance installation another way. A grant changes who pays, not the compressor's efficiency. Count the retrofit once. |
| [A2 evacuation](missing/adaptation-services.md) + [T6 transport](missing/everyday-access.md) | Reserve actual accessible vehicles and staff. A seat reserved for evacuation cannot simultaneously serve a regular route. Count safe arrivals. |
| [E2 habitat connectivity](missing/ecosystems.md) | A land agreement and a crossing can be complete while ecological recovery is still uncertain. Measure occupancy over time, not a permanent species bonus. |
| [C18 intervention research](missing/carbon-removal.md) | Knowledge can improve oversight without authorising deployment or creating a carbon credit. A viable pathway must remain without intervention. |
| [I6 ore electrolysis](missing/industrial-materials.md) | A failed development programme must not block conventional recycling, reuse or other viable supply routes. |

## 6. Contract for the next stages

- **4B · Schema and pilot.** Represent the five definition kinds, scoped relationships and source provenance separately from example world state. Use the school cases as executable checks where applicable. Keep arithmetic fixtures separate from the research catalogue; do not implement the full simulator yet.
- **4C · Reconciliation.** Account for every historical ID and Stage 3 ID. Allow one-to-many and many-to-one mappings. Record why an item was retained, split, merged, treated as an analogy or left out. A historical analogue never imports the original game's prerequisites automatically.
- **4D–4G · Network and progression.** Expand relationships, design the player-facing view, specify inherited starting conditions and validate reachability, alternative routes and resource conflicts. Keep a pathway that does not require speculative breakthroughs or one prescribed political system.

The original `smac.json`, the 144 research references and the future Earth catalogue have different purposes. Preserve all three identities. No final node count, file format, research cost, turn length or victory threshold is selected here.
