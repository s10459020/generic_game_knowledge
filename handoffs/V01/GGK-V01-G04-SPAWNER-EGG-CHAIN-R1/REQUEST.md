# Fixed REQUEST — GGK-V01-G04-SPAWNER-EGG-CHAIN-R1

**Delivery ID:** `GGK-V01-G04-SPAWNER-EGG-CHAIN-R1`  
**Project contract:** `GGK.RESEARCH/CONTRACT/AR-01@1.3` — adopted with TWINMOD v3.5.3  
**Version / Goal:** V01 ACTIVE / G04 (RiftBreaker source and information coverage)  
**Existing Task consumers:** `V01-06` static knowledge slice; `V01-07` mechanism knowledge slice; `V01-11` local analysis-rule extraction.  
**Task/Check policy:** This is one bounded handoff within existing Tasks. Do not create, rename, split, close, or reweight any Task, Check, Target, Goal, dependency, Version, or Review.

## 1. Research question

Using the already-authorized RiftBreaker snapshot, obtain the minimum exact native evidence needed to establish the static spawner → egg → unit candidate chain for the ice cohort, verify how the shared egg/spawner scripts relate to those declarations, and correct the prior name-only join false negatives without claiming runtime loader or gameplay behavior.

This is a new targeted acquisition, not a reissue of R1 or R14. Do not repeat the full 76,742-member census, 4,603-entry object catalog, or 412-row unit projection.

## 2. Fixed source boundary and inputs

Use only the existing authorized local source snapshot:

- AppID `780310`, BuildID `22623738`.
- Existing source/commit anchor: `8cbc5f11b48cff1674ab6c081227b475f8b418b0`.
- T20 OBJECT-CATALOG-R1 index blob: `ee201773cc2e5d1447e7461e899ec13a0e6df1b6`.
- Existing UNITS_01 projection blob: `57c8d1fa086c0e314f2801bbd174a176fc3c09c9` (412 rows; 360 distinct member groups).
- Relevant candidate chunks: 03 `870765be748245da03e6ea3b50477fe0d45614d8`; 05 `e644e92344dbb82c0d5fa16d328f2d65bc7c4e32`; 13 `ed4e7d55e686d0e7452eb96ab2fa12c4dfbe0ab4`; 14 `17aa407771ccf74cefb59963e6afa2d675d5bbbb`; 15 `5e756d54576beeac88304bb475d2a344dc89d9fa`; 16 `1bcf384a48be5184b7df8a50d367307633435c84`.
- Prior receiver-derived reconciliation: `/ggk/GGK-G04-UNIT-SPAWNER-R2.json`, SHA-256 `4b850f8797a8400e5046884d32c786bbde2ca0bf11f86eb5f7e1234f2412b2f7`. Its findings are lookup hypotheses and selection guidance, not native-body proof.
- Prior candidate source projection: `/ggk/GGK-G04-UNIT-SPAWNER-R1.json`, SHA-256 `5f7363e0922c24db45e98962869563517bd18468dcb866ac87adc928e310d0aa`.
- Reusable R14 method registry: blob `26e7bacc385ed213feb4c3291a6ed17288f59e5f`, frozen experience SHA-256 `0e6a409d2944a422bf1c0893015323a1b7e5ab10e1940aa83b7dc3fd4c1921c2`. Reuse `M-NATIVE-BRACE-TEXT-v1` and `M-LUA-STATIC-TEXT-v1`; do not edit or silently revise the frozen method registry.

No new source root, build, authorization, game execution, game modification, binary reverse engineering, or external game lore.

## 3. Exact members to inspect

Use the candidate catalog only to locate members. Verify exact native occurrences in the authorized local archives and preserve every occurrence; do not assume a candidate path is a runtime identity.

### Ice spawner chain — pack 03 candidates

- `entities/units/ground/spawner_kermon_ice.ent` — 515 bytes, central index 378, CRC32 `e00d144e`, occurrence 1; projection SHA-256 `852439d49ac8135244c00140ffb29407510dfaac0c715bd62f6383805ddf39ad`.
- `entities/units/ground/egg_kermon_ice.ent` — 805 bytes, central index 2006, CRC32 `ab3397da`, occurrence 1; native SHA-256 not yet obtained.
- `entities/units/ground/spawner_plutrodon_ice.ent` — 521 bytes, central index 1604, CRC32 `a0ff46cc`, occurrence 1; projection SHA-256 `34a6b68cba00ddd515e846fdee868299971f5010358ef029929dcd25f5b1542b`.
- `entities/units/ground/egg_plutrodon_ice.ent` — 823 bytes, central index 739, CRC32 `b58d53c9`, occurrence 1; native SHA-256 not yet obtained.
- `entities/units/ground/spawner_granan_ice.ent` — 15,240 bytes; projection SHA-256 `ff882acdcbb0a559fde230c51524e7397a8ae5a286ebe6561096dfdf64ef0cb5`; it is the declared base_blueprint target of both ice spawners.

### Path/name mismatch controls

Inspect only the relevant typed declaration windows in these already-indexed members:

- pack 00: `entities/units/ground/egg_canoptrix.ent`, `entities/units/ground/egg_arachnoid_sentinel.ent`, `entities/units/ground/canoptrix.ent`, `entities/units/ground/arachnoid_sentinel.ent`.
- pack 03: `entities/units/ground/egg_canoptrix.ent`, `entities/units/ground/egg_arachnoid_sentinel.ent`.

The existing projection shows the pack-00 target members declare names `units/ground/canoptrix_base` and `units/ground/arachnoid_sentinel_base`, while the egg blueprint tokens are `units/ground/canoptrix` and `units/ground/arachnoid_sentinel`. Verify this against exact native parent blocks; do not collapse path identity and declared name.

### Shared scripts

Find exact authorized occurrences of:

- `lua/units/ground/egg.lua`
- `lua/units/ground/spawner.lua`

Use targeted exact-member lookup across the existing data archives only. If multiple archive occurrences exist, preserve each archive/member/occurrence/hash and compare only the relevant functions. Do not assume these scripts are in the same archive as the entity definitions.

### One-hop target resolution

For each inspected egg definition, read its actual blueprint reference(s). If a target unit member can be located by the existing candidate catalog, perform only a one-hop lookup of that exact target member's identity, declared name, base relation, and relevant parent block. Preserve same-archive and cross-archive candidates separately. Do not recursively expand the whole unit graph.

## 4. Required extraction and analysis

1. For every native member actually read, record archive, exact member path, central-directory index, occurrence, uncompressed/compressed bytes when available, CRC32, SHA-256, and exact build/source anchor.
2. Use `M-NATIVE-BRACE-TEXT-v1` for native brace text: preserve ordered typed blocks, parent start/end lines, nesting depth, duplicate declarations, and exact field line/value/parent associations. At minimum capture `name`, `base_blueprint`, `script`, `SpawnerDesc` fields, `blueprint` references, and all fields necessary to distinguish the selected egg/spawner variants.
3. Use `M-LUA-STATIC-TEXT-v1` for the two scripts: identify only the relevant function/handler declarations, line spans, fields read/written, branch conditions, and calls/targets that explain how the static declarations are consumed. This is a line/token/static analysis only; never execute Lua.
4. Reconcile four separate identity axes: native member identity, path_identifier, typed definition.name, and blueprint reference token. A match under `entities/{blueprint}.ent` is a candidate path relation only until the native member is read. Preserve multiple definitions in one member and multiple archive occurrences.
5. For the two ice children, compare their exact typed parent blocks with `spawner_granan_ice`. Report what is explicitly declared by the child versus the base. Do not infer that `base_blueprint` automatically inherits or overrides a script/field unless the available static source explicitly establishes the rule.
6. For the canoptrix/arachnoid controls, establish whether the prior four `unresolved` results were caused by a name-only join, a cross-archive candidate, or a genuine absent member. Keep the outcome per source occurrence.
7. Independently recheck brace/token balance and all emitted line/parent references using a second bounded static pass. Include negative controls for wrong archive, wrong member, wrong occurrence, and a same-path/different-declared-name case.

## 5. Output

Return one compact `SPAWNER_EGG_CHAIN.json` containing:

- exact source identities and method IDs/revisions;
- typed parent/field evidence and line spans;
- spawner → egg, base → child, egg → unit candidate relations;
- relevant script function/branch evidence;
- per-relation qualification (same-archive candidate, cross-archive candidate, body-verified static reference, or UNKNOWN);
- corrected path/name join outcomes;
- independent checks, negative controls, actual execution events/cost when observable;
- explicit unknowns and next minimal evidence.

Use the existing handoff convention: `return/INDEX.json` with stage state and artifact pins, `EXECUTION.json`, `COLLABORATION.json`, `RAW_RUN.json`, and `READBACK.json` as needed. Keep raw proprietary member bodies and private local paths local; return only the minimum lawful factual projection. Directly read back every published return path and verify blob pins and JSON parsing.

## 6. Acceptance boundary

This delivery can support a bounded static source-to-knowledge candidate. It does **not** prove effective loader selection, blueprint inheritance semantics, spawn timing, hatch behavior, actual gameplay effects, or all-game coverage. Do not claim these from declarations or function names alone.

Do not change GGK Goal/plan/Task/Check/Target/weights/dependencies, GGK-KNOWLEDGE R3, the frozen R14 methods, TWINMOD, or any other framework. Do not declare a formal Check passed or adopt canonical Game knowledge. Preserve all previous results and limitations.

## 7. Start and resume

This REQUEST is fixed and ready, not evidence that Codex has started. On the user's trigger, first read current main AGENTS/ACTIVE and this exact REQUEST; reconcile this delivery's INDEX. Before any long local operation, publish and read back a matching `START_ACK` in the same `return/INDEX.json` with delivery ID, exact request commit, unique run/attempt, timestamp/timezone or unknown, execution state, and return locator. Then execute without intermediate waiting. Do not fabricate ACK, run state, execution time, or local-source access. If a source member cannot be read, report the exact unavailable operation and preserve all completed evidence; do not repeat the full census.
