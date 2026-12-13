# GGK-V01-G04-UNIT-ENTITY-MODIFIER-R1

## Delivery identity
- delivery_id: GGK-V01-G04-UNIT-ENTITY-MODIFIER-R1
- project: GGK
- version: V01 (existing; no new Version)
- existing tasks: GGK/V01-03, GGK/V01-04, GGK/V01-06, GGK/V01-07, GGK/V01-11
- branch: handoff/arc-06
- return: handoffs/V01/GGK-V01-G04-UNIT-ENTITY-MODIFIER-R1/return/
- purpose: establish a bounded native knowledge slice for unit EntityBlueprint properties and determine whether the pre-indexed entity_mods.dat table has any exact, typed relation to selected unit entities or direct consumers.

## Why this work is needed
G04 is prioritizing full native source/information coverage. The existing spawner-egg chain only covered a small set of spawn/egg/unit links and must not be repeated. The fixed T20 OBJECT-CATALOG-R1 projection identifies a much larger unit candidate frontier (595 occurrences / 563 unique unit member paths) and a separate entity_mods.dat table candidate. Neither the catalog paths nor the table name prove effective roster membership or a unit-modifier relationship.

The selected sample deliberately spans several unit structure families and archive variants. The goal is to learn actual native structure and field roles, then build only relations directly supported by source evidence. Do not treat this sample as a unit census.

## Fixed source identity and reusable inputs
- AppID/BuildID: 780310 / 22623738
- source anchor: 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- T20 catalog commit: 94b7a1e23baf1fb25a9b8838d08840aa85765950
- T20 catalog index blob: 92b771662f2a9ded60607ac73ec76ab7c025425d
- T20 catalog manifest: 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37
- package anchor packs/valid_package_list.txt SHA-256: c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d
- frozen R14 method registry blob: 26e7bacc385ed213feb4c3291a6ed17288f59e5f
- frozen method registry SHA-256: 0e6a409d2944a422bf1c0893015323a1b7e5ab10e1940aa83b7dc3fd4c1921c2
- archive SHA pins:
  - packs/00_win_data.zip: b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba
  - packs/01_win_data.zip: 332c6f41eac0fc5b60a01ef3d5b09a666d86a3a5c37ed59c1d31f8b3399612bc
  - packs/02_win_data.zip: fb9a51a5dec2ba6a5ccb0d39a9b3c7044a404f8b7163e64b5adc9a1f276d199b
  - packs/03_win_data.zip: d90217e93946d4a2ae9f5e4473b59d32de59007a333a051bfee3103c50fa77e6
  - packs/04_win_data.zip: ec426b0c62a1c0a20d0766b5bcc4e23ef60d7a08802d2148156db7724f7baa44
- Existing spawner-egg delivery: GGK-V01-G04-SPAWNER-EGG-CHAIN-R1; final return commit 9a9711a2002a7786e9bc27d52c25f90d18d2f120; INDEX blob eaac46c9ccc97a2b1958fa8417b8914b18c8442a. Do not repeat its 17 native members or its kermon/plutrodon/canoptrix/arachnoid/ice-spawner samples.

## Exact bounded source members

### Entity modifier table
- archive: packs/00_win_data.zip
- member: scripts/blueprint_tables/entity_mods.dat
- bytes: 76356
- CRC32: 4e00a20e
- central_directory_index: 52092
- occurrence: 1
- catalog chunk: t20_catalog_candidates_11.json
- catalog chunk blob: 2e4552ed2ac23a7fd00dda96829561378c27db89

### Unit entity definitions (7 unique paths / 12 archive occurrences)
1. entities/units/ground/bomogan.ent
   - pack00: bytes 12707, CRC32 76cafaec, central index 12505, occurrence 1
   - pack03: bytes 12704, CRC32 74a59e3b, central index 241, occurrence 1
2. entities/units/ground/bomogan_ultra.ent
   - pack00: bytes 5846, CRC32 3bf73a67, central index 27147, occurrence 1
   - pack03: bytes 5843, CRC32 2b545664, central index 592, occurrence 1
3. entities/units/ground/phirian_boss_cryo.ent
   - pack00: bytes 6374, CRC32 eaab9802, central index 255, occurrence 1
4. entities/units/air/darnot_alpha.ent
   - pack00: bytes 1207, CRC32 6311da21, central index 591, occurrence 1
5. entities/units/drones/drone_repellent.ent
   - pack00: bytes 1484, CRC32 bccff8f5, central index 27640, occurrence 1
   - pack03: bytes 1523, CRC32 d2295d3d, central index 1380, occurrence 1
6. entities/units/skills/resurrect.ent
   - pack00: bytes 4398, CRC32 8a6114bf, central index 8431, occurrence 1
   - pack03: bytes 4464, CRC32 d5927fd1, central index 484, occurrence 1
7. entities/units/elite_base.ent
   - pack00: bytes 3274, CRC32 bf549eb9, central index 46025, occurrence 1
   - pack03: bytes 3702, CRC32 f779acfd, central index 2643, occurrence 1

The fixed catalog also lists scripts/blueprint_tables/entity_stats.dat in pack00 as 0 bytes (CRC32 00000000, central index 8410). Record this as an empty catalog member if relevant; do not treat it as a usable populated stats table or infer global absence.

## Bounded work

### A. Native entity projections
1. Read only the exact 12 unit member occurrences listed above and the single entity_mods.dat member.
2. Preserve AppID/BuildID, archive SHA, member path, occurrence, bytes, CRC32, computed SHA-256, and exact central-directory locator.
3. Parse each entity as a typed structure. Preserve parent/child ancestry, repeated fields, source order, exact values, and field source spans. Do not flatten away typed owners.
4. Keep pack00 and pack03 occurrences separate even when member paths match. Compare only fields with equivalent typed owner and role; do not infer effective loader precedence.

### B. Entity modifier relationship
1. Parse entity_mods.dat rows into a compact typed projection with exact key, source line, all field names, literal values and row identity.
2. Determine whether table rows connect to selected unit entities through an exact item/entity key, typed reference, owner relationship or direct consumer. The table name and lexical token overlap are not evidence of a relation.
3. Inspect only scripts/helpers directly referenced by the selected entity definitions or already pre-indexed exact consumers. Do not search every archive member for generic tokens.
4. If no direct relation is found within the fixed scope, return an explicit bounded unknown; do not expand to loot tables or all unit files without a separate evidence-based need.

### C. Apply R14 experience boundaries
- E02: use only where native typed ancestry/owner structure actually exists; do not apply to flat rows.
- E03: separate source provenance identity (archive/member/occurrence/hash) from unit/entity/game-object identity.
- E04: establish each field's semantic role and each subject-operand relation independently; names alone do not prove roles.
- E06: compose table/entity/script claims only after exact typed references or direct consumer evidence establish the relation.
- E01/E05 are optional and should not be forced if their triggering conditions do not occur.
Do not modify the frozen method registry or claim canonical experience adoption.

### D. Independent controls
At minimum include:
- same member path in pack00/pack03 remains two source identities;
- wrong archive/member/occurrence is rejected;
- wrong typed parent/owner is rejected;
- a matching token or key suffix without an explicit relation does not create a join;
- entity_mods row with no exact unit relation remains unjoined;
- zero-byte entity_stats.dat is not treated as a populated table;
- missing or ambiguous references remain UNKNOWN rather than being filled by names or model assumptions.

## Required output
- UNIT_ENTITY_PROJECTIONS.json — exact typed projections for the seven selected paths / twelve occurrences.
- ENTITY_MODS_TABLE.json — compact typed rows and source identity for entity_mods.dat.
- ENTITY_MODS_RELATIONS.json — exact proven links and rejected/unknown candidate links; if none, state bounded search coverage and unresolved result.
- INDEPENDENT_CHECK.json — independent positive/negative controls and actual results.
- EXECUTION.json, COLLABORATION.json, RAW_RUN.json, VERIFY.json, READBACK.json and final INDEX.json.

Return only compact, source-pinned structured projections and necessary evidence. Do not publish raw proprietary member bodies, full original files, private local paths, secrets or restricted data.

## Acceptance boundaries
- No full archive scan or enumeration of all 563 unit candidate paths.
- No re-run of the spawner-egg chain or the 49-weapon WIKI cohort.
- No runtime, game launch, game modification, binary inspection or external game sources.
- No inference that entity_mods applies to units unless exact native relationship evidence exists.
- No merging pack00/pack03 same-path members or claiming effective variant precedence.
- No new Goal, Task, Check, Target or Version; no formal Check closure, canonical Game adoption or Version Review.
- Keep all unknowns explicit and preserve useful partial results.

## Execution and return
- Initial state is READY_NOT_STARTED / attempt 0. Do not fabricate START_ACK.
- On user-triggered Codex continuation, publish and remotely read back a matching START_ACK in this delivery's INDEX before the first long operation.
- Continue autonomously through bounded extraction, independent controls, compact artifact publication and final readback. Do not wait for ChatGPT between substeps.
- ChatGPT will consume the candidate return at a meaningful research node; execution PASS is not receiver acceptance or canonical adoption.
