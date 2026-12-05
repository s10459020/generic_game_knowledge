# ARC-06-R02 Return

- game: The Riftbreaker
- scope: basic_structures, basic_energy_production, carbonium/steel factories, plant biomass powerplant, energy storage and upgrades
- request_commit: f03b96987ae7b39cd7c21dfb5c00a645f5ec7a1d
- main_commit: 42f401998ba4b79335052fc11acf3a3508327c29
- AGENTS_blob: 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f
- ACTIVE_blob: 11a4cae0ac51f80155ff52226ace8dbed20375c6
- collaboration_version: GGK-COLLAB-20261205-R2

## Delivery
R02 adds a rerunnable read-only native enumeration/parser, a source-resolution register, exact case inputs and expected answers, safe observation, and independent arithmetic checks. It supplements L01 and L02 with concrete results and records L03 as supplemented by direct installed-source evidence plus independent computation. R02 has no private-archive requirement.

## Actual checks
- Installed Steam build: AppID 780310, BuildID 22623738; manifest/package index read successfully.
- Selected 13 native entries were enumerated, opened and hashed successfully: research tree plus 12 scoped entity definitions.
- Duplicate key-field equivalence check: PASS for carbonium_factory, steel_factory, energy_storage across relevant package copies; full bytes remain distinct.
- Independent arithmetic/static assertion test: PASS, 10 assertions; build totals Carbonium 150 and Steel 20 for the guide case; plant energy field 100; research references checked.
- No game launch, save mutation, memory inspection, or original-content archive was performed.

## Checklist
- [x] L01 rerunnable native enumeration and structural parsing
- [x] L01 reference tracking and safe observation
- [x] L02 exact initial state, quantities, conditions, endpoint, negative/unknown cases
- [x] L03 direct original evidence and independent computation
- [x] output files limited to handoffs/ARC-06/return/R02/
- [x] R01 preserved
- [ ] research-side review/acceptance (no REVIEW-R02 was present at execution time)

## Limits
Static definitions establish costs, requirements, converter pairs, storage caps and upgrade links. Runtime placement, actual production cadence, UI unlock timing, and terminal upgrade behavior remain unknown unless tested in-game. The selected package entries are evidence references, not copied game content.
