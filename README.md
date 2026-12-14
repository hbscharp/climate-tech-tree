# From Alpha Centauri to Earth 2100

[Resume the project: current checkpoint, research workflow and roadmap](HANDOFF.md)

## 1. Establish the 1999 baseline

Browse [the research index](index.md) or use [the graph](smac.json), keyed by the game's technology IDs. Run `python extract.py` here with Python 3.9+ to regenerate both. The script reads the adjacent installation without modifying it. Game text comes from Firaxis Games' `Alpha Centauri/TECHSHORTS.txt`; rules and research weights come from `Alpha Centauri/alpha.txt`, not the expansion or wiki. The installed text may reflect patches rather than the original release.

`slot` is the zero-based row number including disabled rows. `requires` lists direct prerequisites (all required); `leads_to` is the reverse relation. Tier is computed, not a research cost or forecast. Each entry has one editorial research track for browsing. Neither the track nor the short in-game description establishes what was technically possible in 1999.

## 2. Check the predictions

**Retrospective complete: 77 of 77 active base-game technologies.** Each article separates the historical claim from an Earth 2100 design proposal. Coverage counts entries reviewed, not predictions fulfilled.

### Stage 2A — first three case studies

| Retrospective | What to measure in Earth 2100 |
| --- | --- |
| [Industrial Automation](retrospective/industrial-automation.md) | Homes retrofitted, not robots installed |
| [Synthetic Fossil Fuels](retrospective/synthetic-fossil-fuels.md) | Lifecycle emissions avoided per unit of clean power |
| [Fusion Power](retrospective/fusion-power.md) | Reliable net electricity exported, not experimental energy gain |

The future dates in these articles are scenario checkpoints, not deployment forecasts. Each case uses selected dated evidence, not an exhaustive literature review.

### Stage 2B — computing and intelligence

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Information Networks](retrospective/information-networks.md) | Keep observations usable during storms |
| [Planetary Networks](retrospective/planetary-networks.md) | Reach people outside the digital network |
| [Polymorphic Software](retrospective/polymorphic-software.md) | Update grid forecasts when demand changes |
| [Optical Computers](retrospective/optical-computers.md) | Compare energy per useful forecast across hardware |
| [Pre-Sentient Algorithms](retrospective/pre-sentient-algorithms.md) | Turn additional warning time into protection |
| [Digital Sentience](retrospective/digital-sentience.md) | Make public services accessible without encouraging misplaced trust |
| [Self-Aware Machines](retrospective/self-aware-machines.md) | Schedule maintenance before water service fails |
| [Sentient Econometrics](retrospective/sentient-econometrics.md) | Compare who benefits and who pays for climate policy |

**Dependency change:** In SMAC, Digital Sentience gates both Self-Aware Machines and Sentient Econometrics. In Earth 2100, equipment diagnostics and economic analysis can develop independently. Neither requires a conscious machine. Optical hardware is an optional upgrade, not a prerequisite for learning systems.

### Stage 2C — ecology, economics and wellbeing

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Centauri Ecology](retrospective/centauri-ecology.md) | Establish a baseline before building |
| [Ecological Engineering](retrospective/ecological-engineering.md) | Compare floodplain restoration with intact protection |
| [Adv. Ecological Engineering](retrospective/advanced-ecological-engineering.md) | Connect habitats and measure recovery over decades |
| [Environmental Economics](retrospective/environmental-economics.md) | Decide who pays for watershed protection |
| [Planetary Economics](retrospective/planetary-economics.md) | Distinguish real emissions cuts from outsourced production |
| [Centauri Empathy](retrospective/centauri-empathy.md) | Give residents practical ways to sustain shade and cooling |
| [Centauri Meditation](retrospective/centauri-meditation.md) | Share authority to revise rules when ecosystems change |
| [Eudaimonia](retrospective/eudaimonia.md) | Maintain minimum living standards within ecological limits |

**Dependency change:** A local survey can lead to restoration without gene splicing. Coordination across landholders, not fusion, enables connected landscapes. Wellbeing is a goal from the start, not a late-game discovery. Test the whole branch on one river: who gives up land upstream, who avoids flooding downstream, and who pays for protection over time?

### Stage 2D — materials and industry

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Industrial Base](retrospective/industrial-base.md) | Allocate reusable structures, steel scrap and clean power |
| [Applied Physics](retrospective/applied-physics.md) | Stock spares or qualify a local repair workshop |
| [High Energy Chemistry](retrospective/high-energy-chemistry.md) | Balance evening power sales with emergency storage |
| [Superconductor](retrospective/superconductor.md) | Weigh urban cable capacity against cooling costs |
| [Silksteel Alloys](retrospective/silksteel-alloys.md) | Choose materials for the actual conditions at a crossing |
| [Nanometallurgy](retrospective/nanometallurgy.md) | Spend scarce copper where longer life matters |
| [Frictionless Surfaces](retrospective/frictionless-surfaces.md) | Compare contact improvements with whole-pump efficiency |
| [Organic Superlubricant](retrospective/organic-superlubricant.md) | Reduce wear and the consequences of fluid leaks |
| [Super Tensile Solids](retrospective/super-tensile-solids.md) | Qualify lightweight structures for a lifetime of service |
| [Nanominiaturization](retrospective/nanominiaturization.md) | Balance water sensing against repair capacity |
| [Industrial Nanorobotics](retrospective/industrial-nanorobotics.md) | Remanufacture products or recover their raw materials |

**Dependency change:** Let product standards and repair skills unlock remanufacturing without molecular assemblers. Track materials by grade and retirement year. A city recovering from a flood cannot use steel still supporting another building, or recover tomorrow's batteries to fill today's shortage.

### Stage 2E — life sciences and human development

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Biogenetics](retrospective/biogenetics.md) | Share research benefits without excluding underserved clinics |
| [Gene Splicing](retrospective/gene-splicing.md) | Compare crop performance with storage and food access |
| [Bio-Engineering](retrospective/bio-engineering.md) | Keep specialty care within reach during floods |
| [Secrets of the Human Brain](retrospective/secrets-of-the-human-brain.md) | Protect learning during extreme heat |
| [Neural Grafting](retrospective/neural-grafting.md) | Keep assistive devices and support available after displacement |
| [Mind/Machine Interface](retrospective/mind-machine-interface.md) | Let residents request help and correct misunderstood messages |
| [Biomachinery](retrospective/biomachinery.md) | Maintain device-dependent care during outages |
| [Retroviral Engineering](retrospective/retroviral-engineering.md) | Honor long-term care commitments across jurisdictions |
| [Homo Superior](retrospective/homo-superior.md) | Reduce workplace heat exposure without shifting costs onto workers |
| [Centauri Genetics](retrospective/centauri-genetics.md) | Distinguish population recovery from recovery of genetic diversity |

**Dependency change:** Give health services, food security and conservation independent paths. An accessible warning system need not wait for a cortical implant, and habitat protection need not wait for genetic engineering. Test the health branch with a flood that closes a referral hospital: can residents request help, reach alternatives and continue care after moving?

### Stage 2F — fundamental physics and space exploration

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Nonlinear Mathematics](retrospective/nonlinear-mathematics.md) | Stress-test water supplies against different sequences of dry years |
| [Applied Relativity](retrospective/applied-relativity.md) | Separate rising seas from sinking ground |
| [Advanced Subatomic Theory](retrospective/advanced-subatomic-theory.md) | Check drought maps against field observations |
| [Photon/Wave Mechanics](retrospective/photon-wave-mechanics.md) | Judge cooling surfaces by indoor heat exposure |
| [Probability Mechanics](retrospective/probability-mechanics.md) | Decide when a flood warning warrants early action |
| [Quantum Machinery](retrospective/quantum-machinery.md) | Test survey instruments separately from computing claims |
| [Quantum Power](retrospective/quantum-power.md) | Allocate high-efficiency solar modules where roof space is scarce |
| [Superstring Theory](retrospective/superstring-theory.md) | Fund basic science without promising specific hardware |
| [Unified Field Theory](retrospective/unified-field-theory.md) | Combine coastal and river flood models without hiding uncertainty |
| [Monopole Magnets](retrospective/monopole-magnets.md) | Compare new rail corridors with upgrades to existing lines |
| [Orbital Spaceflight](retrospective/orbital-spaceflight.md) | Sustain regional water records across satellite generations |
| [Advanced Spaceflight](retrospective/advanced-spaceflight.md) | Compare orbital power proposals with terrestrial alternatives |

**Dependency change:** Earth observation, transport and solar electricity don't require speculative physics. Test the branch with a coastal drought: satellite data reveal regional water loss, local surveys measure subsidence, and the player must decide whether to curb pumping before a flood. Better observations change what the player knows; only action changes the outcome.

### Stage 2G — society, economics and political institutions

| Retrospective | Earth 2100 decision |
| --- | --- |
| [Social Psych](retrospective/social-psych.md) | Make a heating policy affordable for renters as well as owners |
| [Industrial Economics](retrospective/industrial-economics.md) | Test whether efficiency actually reduces total extraction |
| [Ethical Calculus](retrospective/ethical-calculus.md) | See how discount rates change which flood projects get built |
| [Intellectual Integrity](retrospective/intellectual-integrity.md) | Preserve projections and audit policy outcomes |
| [Cyberethics](retrospective/cyberethics.md) | Let households challenge decisions about cooling assistance |
| [Doctrine: Mobility](retrospective/doctrine-mobility.md) | Measure essential services reachable without a car |
| [Doctrine: Flexibility](retrospective/doctrine-flexibility.md) | Keep coastal options open without missing construction deadlines |
| [Doctrine: Initiative](retrospective/doctrine-initiative.md) | Release relief funds before a forecast flood |
| [Doctrine: Loyalty](retrospective/doctrine-loyalty.md) | Reach isolated residents without demanding obedience |
| [Doctrine: Air Power](retrospective/doctrine-air-power.md) | Cut aviation emissions while preserving essential access |
| [Advanced Military Algorithms](retrospective/advanced-military-algorithms.md) | Compare relief efficiency with service to the worst-served district |
| [The Will to Power](retrospective/the-will-to-power.md) | Negotiate who bears the cost of industrial closures |

**Dependency change:** Treat institutions as commitments that need funding and review. Test the branch with a forecast flood: a warning arrives five days ahead, but funds require a vote, some households lack bank accounts, and the last bus leaves tomorrow. Track when residents can actually leave, not just when an alert was sent. The doctrine articles are civilian redesigns, not predictions about the original applications.

### Stage 2H — speculative physics and the endgame

| Retrospective | What survives the comparison? |
| --- | --- |
| [Matter Compression](retrospective/matter-compression.md) | Distinguish density, strength and useful freight capacity |
| [Graviton Theory](retrospective/graviton-theory.md) | Measure gravity without claiming graviton detection |
| [Applied Gravitonics](retrospective/applied-gravitonics.md) | Use elevation rather than cancel gravity |
| [Singularity Mechanics](retrospective/singularity-mechanics.md) | Learn from shared observatories, not a view inside a singularity |
| [Controlled Singularity](retrospective/controlled-singularity.md) | Stress-test a grid that never gets its promised breakthrough |
| [Temporal Mechanics](retrospective/temporal-mechanics.md) | Show how long today's investment commits future residents |
| [Matter Transmission](retrospective/matter-transmission.md) | Send designs while accounting for local materials |
| [Matter Editation](retrospective/matter-editation.md) | Separate atomic transformations from industrial supply |
| [Centauri Psi](retrospective/centauri-psi.md) | Distinguish ecological exchange from intention |
| [Secrets of Alpha Centauri](retrospective/secrets-of-alpha-centauri.md) | Separate real exoplanets from the fictional planetary mind |
| [Secrets of Creation](retrospective/secrets-of-creation.md) | Separate empirical questions from choices about values |
| [Threshold of Transcendence](retrospective/threshold-of-transcendence.md) | Publish common social and ecological qualification tests |
| [Transcendent Thought](retrospective/transcendent-thought.md) | Test whether progress holds through a decade of shocks |

**Proposed endgame:** Cooperate on a public balance sheet, then demonstrate that every district can recover essential services without exceeding ecological budgets or relying on speculative technology. The ten-year window is a gameplay proposal, not a scientific constant. No changes to the historical graph or original game rules.

### Review method

- Identify the actual capability from the game, not just its title. Check the Datalinks and unlocks.
- Establish what existed by 1999, then date subsequent milestones. Cite primary sources and record the review date.
- Separate scientific demonstration, commercial availability and deployment at scale. Mark analogues explicitly; do not score a philosophical idea as an engineering failure.
- Ask which climate problem it addresses, compared with what alternative, and at what energy, land, material or social cost.

## 3. Identify missing technologies

Compare the 77 entries with climate capabilities that lack a dedicated node. Distinguish an omission from an existing terrain improvement, facility or technology under another name.

### Stage 3A — clean electricity and energy storage

[Start with the 1999–2025 comparison and worked island grid](missing/electricity.md). The research catalogue has 20 candidates, not a finalized progression tree:

- [Generation](missing/generation.md) — seven options, including alternative paths to dependable low-carbon supply.
- [Grid delivery and institutions](missing/grid.md) — six capabilities from local connections to reliability planning.
- [Storage and flexible demand](missing/storage.md) — seven ways to shift supply or demand, with explicit limits on double counting.
- [Energy Transition Show reading guide](missing/ets-electricity.md) — episode references, evidence boundaries and questions to test.

**Next: Stage 3B — buildings, heating and cooling.** Compare reducing heat demand, changing the energy source and shifting when equipment runs. Reuse Stage 3A's electricity and thermal storage accounts.

## 4. Design the Earth tree

Keep proposed Earth capabilities separate from the historical graph. For each, specify prerequisites, what can be deployed, who benefits, the time to scale and a measurable outcome. Include both emissions reduction and adaptation. Test a pathway that succeeds without speculative breakthroughs.
