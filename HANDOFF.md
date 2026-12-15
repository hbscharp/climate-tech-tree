# Earth 2100 — how to resume

Start with the [research index and review method](README.md). The project asks two different questions: how did the 1999 game's predictions fare, and what capabilities would let an Earth society flourish within environmental limits through 2100? Keep the historical record separate from the original game design proposals.

## Current checkpoint

**Stages 1–3, [4A](DESIGN.md), 4B and [4C.1–8](earth/README.md#reconciliation) complete. Next: 4D — dependency relationships.** Work in stages and update this checkpoint and the README after each batch. The Git root is `climate-tech-tree/`; the original installation and scraped wiki are outside it.

[Stage 4C audit](earth/README.md#stage-4c-audit): 144/144 candidates and 77/77 historical entries, 221 decisions, no pending or excluded sources. All 376 Earth definitions have provenance. The 879 citations are not edges. The only 14 relationships are the school pilot. Preserve its 20 original IDs, alternative supply routes, optional financing and tested resource constraints. Run `.venv/Scripts/python.exe earth/validate.py --audit --pending`, `earth/pilot.py` and `-m unittest discover -s earth -v` with the repository virtual environment.

**Suggested 4D.1:** read [relationship semantics](DESIGN.md#3-give-relationships-precise-meanings), `earth/catalogue.schema.json`, `earth/validate.py` and `earth/pilot.py`. Compare the pilot endpoint and phase restrictions with the first electricity connections before bulk editing. Start from a small tested slice: existing or imported supply versus local construction, shared capacity and the distinction between delivering and measuring power. Keep state, stocks and outcomes outside the definition graph. Document any schema extension and test both accepted and rejected relationships. Leave player-facing progression to 4E, initial regional state to 4F and full reachability to 4G.

[Endgame proposal](earth/README.md#a-shared-assessment-not-a-race): `Thresh` and `TranT` are analogies for shared assessment and repeatable durability review. The reporting compact, evidence check and durability review are reusable definitions. Scenario-specific qualification and victory tests are not technologies. The ten-year lookback and recovery deadlines are illustrative; no endgame simulation has been implemented.

## Research workflow

- Use [3A](missing/electricity.md) for the overview, comparison bands and worked-example format. Add grouped catalogues and an [ETS guide](missing/ets-electricity.md) under `missing/`. Link relevant retrospectives. Check original facilities and improvements before calling something absent.
- Search the user's Energy Transition Show notes **read-only** at `C:/src/attic/ETS/eps/episodes` if available. Recursively search `episode-*.md` (UTF-8) by filename and content. The eight `missing/ets-*.md` guides record the selected readings for Stage 3. Match episode titles, dates and public URLs to frontmatter. Follow leads to papers or statistics; distinguish observations from model results. Do not copy the archive into the project.
- Record maturity, infrastructure, materials, skills, timing, maintenance, alternatives, environmental costs and who benefits. Separate knowing how from being able to build, operate and renew. Regions can inherit capabilities. Track actual services and absolute impacts, not equipment purchases. Avoid counting the same asset twice.
- Check relative links, unique IDs, citations and example arithmetic. Label illustrative assumptions and scenario dates. Preserve the original installation; `smac.json` and `index.md` are generated historical data, not the new tree.

## Provisional roadmap

| Stage | Focus |
| --- | --- |
| 4A | [Technology ontology and design principles](DESIGN.md) — complete |
| 4B | [Structured database, schemas and school pilot](earth/README.md) — complete |
| 4C.1 | Electricity and reconciliation format — complete |
| 4C.2 | Buildings and transportation — complete |
| 4C.3 | Industry, materials and manufacturing — complete |
| 4C.4 | Agriculture, food, water and life sciences — complete |
| 4C.5 | Climate science, adaptation and ecology — complete |
| 4C.6 | Computing, communications, fundamental science and space — complete |
| 4C.7 | Economics, institutions and political philosophy — complete |
| 4C.8 | Endgame and completeness audit — complete |
| 4D | Connect prerequisites, alternatives, complementary investments and shared constraints |
| 4E | Design research branches and player-facing progression |
| 4F | Define starting conditions and regional differences |
| 4G | Validate reachability, cycles, alternative routes and unintended bottlenecks |
| 5 | Design mechanics and simulation; stress-test the [proposed endgame](retrospective/transcendent-thought.md) |
| 6 | Visualize the historical tree, present capabilities and possible futures |

Stage 3 is the research corpus; Stage 4C defines the Earth catalogue. Dependencies beyond the pilot, progression, balance and final victory rules remain open.
