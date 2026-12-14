# Fixed REQUEST — GGK-V01-G04-LIQUID-RESOURCE-RESOLUTION-R1

**Delivery ID:** \`GGK-V01-G04-LIQUID-RESOURCE-RESOLUTION-R1\`  
**Project contract:** GGK.RESEARCH/CONTRACT/AR-01@1.3; TWINMOD v3.5.3  
**Version / Goal:** V01 ACTIVE / G04 with G06 boundary evidence  
**Existing Task scope:** GGK/V01-03 (typed parent and exact native acquisition), GGK/V01-04 (native reference relations), GGK/V01-06 (static knowledge slice), GGK/V01-07 (mechanism slice), GGK/V01-11 (analysis-rule candidate).  
**Authorization:** User explicitly requested acquisition of the five named native definitions and tracing the mission/resource generator and Liquid Pump resource resolution on 2026-12-14.  
**Change policy:** One bounded handoff within existing Tasks. Do not create, rename, split, close, reweight, or replace any Goal, Task, Check, Target, dependency, Version, or Review. No formal Check closure or canonical knowledge adoption.

## 1. Research question

Obtain the exact native definitions for:

- \`resource_magma.ent\`
- \`volume_resource_magma.ent\`
- \`resource_morphium.ent\`
- \`volume_resource_morphium.ent\`
- \`volume_random_resources_liquid.ent\`

Then trace, using static source evidence only, how these resource definitions are created, selected, resolved, and exposed to the Liquid Pump.

The requested “mission/task generator” is treated as the mission-generation entry \`lua/missions/mission_generator.lua\`; also inspect the separately identified resource-volume spawner \`lua/spawners/resource_spawner.lua\`. Do not assume these two components are the same or directly connected. Establish their actual relationship only from exact references and call sites.

The result must distinguish:

1. native resource identity/definition from a volume instance or random-volume template;
2. declared resource token from the actual resolved resource object;
3. mission generation from resource-volume spawning;
4. finite and infinite spawning paths;
5. world resource volume from Liquid Pump input group, local storage, and player stock/credit;
6. declared Liquid Pump requirements from the actual selection/parser rule;
7. a Lua-visible static call from engine behavior that is not available in the permitted source boundary.

Do not infer behavior from filenames, matching strings, list order, field names, or numeric values. If the actual resolver is not present in accessible static text, preserve the exact unresolved boundary rather than guessing.

## 2. Fixed source boundary and reuse

Use only the already authorized local static snapshot:

- AppID \`780310\`, BuildID \`22623738\`.
- Source anchor: \`8cbc5f11b48cff1674ab6c081227b475f8b418b0\`.
- Exact archive pins:
  - \`packs/00_win_data.zip\` — \`b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba\`
  - \`packs/01_win_data.zip\` — \`332c6f41eac0fc5b60a01ef3d5b09a666d86a3a5c37ed59c1d31f8b3399612bc\`
  - \`packs/02_win_data.zip\` — \`fb9a51a5dec2ba6a5ccb0d39a9b3c7044a404f8b7163e64b5adc9a1f276d199b\`
  - \`packs/03_win_data.zip\` — \`d90217e93946d4a2ae9f5e4473b59d32de59007a333a051bfee3103c50fa77e6\`
  - \`packs/04_win_data.zip\` — \`ec426b0c62a1c0a20d0766b5bcc4e23ef60d7a08802d2148156db7724f7baa44\`

If a fixed archive digest differs, stop only the affected source branch and report the exact mismatch. Do not silently switch builds or snapshots.

### Reuse prior evidence; do not repeat it

**R25 — RESOURCE-GROUP-SEMANTICS-R25**
- Return INDEX: \`handoffs/T20/RESOURCE-GROUP-SEMANTICS-R25/return/INDEX.json\`.
- Payload commit: \`0b2dfed3634e12a82652a32bcf82942c4dc0033f\`; INDEX closure: \`2e2da8aff514071020e48e2f9cad4c6839236956\`.
- Reuse its 15 selected members, especially:
  - \`entities/buildings/resources/liquid_pump.ent\` — SHA-256 \`3ab471bf25023f57ecd1546d834282e0fc31b8ae4397ec259107fcec3dfb8226\`
  - \`entities/buildings/resources/liquid_pump_lvl_2.ent\` — SHA-256 \`5d2202bf2bd22102f0e5e37b936ac761158287ce3577464cf1d5e73ddeecca10\`
  - \`entities/buildings/resources/liquid_pump_lvl_3.ent\` — SHA-256 \`a9faeb371d36d10d5f8e9f0061623fd50877a51ae281986645915ccb7f09f5ec\`
- Existing Liquid Pump facts are only bounded declarations: the pipe-delimited \`resource_requirement\`, \`ResourceConverterDesc\` input/output rows, \`priority\`, \`one_vein_mode\`, and storage declarations. R25 did not prove effective engine selection, resource identity resolution, activation, rate, flow, or live transfer.
- R25 selected 15 members from \`packs/00_win_data.zip\`, including pump/compressor/decompressor levels 1–3 and three Lua members. Do not re-extract or re-verify those 15 members unless a new exact dependency requires a specific span.

**R26 — R6-INDEPENDENT-CANDIDATE-CONSUMPTION-R26**
- Return INDEX: \`handoffs/T21/R6-INDEPENDENT-CANDIDATE-CONSUMPTION-R26/return/INDEX.json\`.
- Payload commit: \`f9f42208b9b47288e6eea96e637268dacbcc3030\`; INDEX closure: \`bd4472969d2cbe7a8403a355de816d8a636538eb\`.
- Reuse its bounded 34-check consumer result. It is candidate consumption in a non-isolated context, not independent-AI acceptance and not native parser proof.

**Existing resource-spawner projection**
- Library: \`/ggk/GGK-V01-SOURCE-FRONTIER-R6.json\`.
- Exact member: \`lua/spawners/resource_spawner.lua\`.
- Prior SHA-256: \`baa7aa07f93ca7c9176f725886811056f83ad256364cde9a67d96ff4aa61b5e1\`.
- Previously observed span: lines 16–34; finite/infinite \`ResourceService\` spawn calls, resource token, and default target blueprint. Prior analysis explicitly lacked the complete branch predicate/minimum and did not prove volume generation as player stock. Reuse this locator; re-read only the necessary exact function/helper spans if needed.

**Existing mission generator candidate**
- \`lua/missions/mission_generator.lua\`, previously selected in the bounded R3 extraction, prior SHA-256 \`b503721a530b6d25c6997e96923460b7039821dbe03a7a491bfa392777469ff7\`.
- Treat this as a candidate source pin; re-confirm exact archive/member/digest before use. Inspect only relevant functions and direct references.

## 3. Bounded native acquisition

1. Use exact basename/member-path lookup for the five requested \`.ent\` names against the five pinned archive central directories only. This is a bounded index lookup, not a full archive scan or bulk extraction.
2. Preserve each distinct archive/member/occurrence separately. If the same path appears in more than one archive or has multiple occurrences, do not merge identities; report each digest and the evidence supporting selection.
3. Read only the exact selected members. Preserve full original bodies only in the authorized local source location; the public return must contain field-level projections, not restricted original bodies.
4. For each member, record exact archive/member path, occurrence, byte length, SHA-256, line count, and exact line spans for every projected fact.
5. Preserve typed parent/ancestor ownership and all relevant blocks/fields, including (where present) \`EntityBlueprint\`, \`base_blueprint\`, resource/volume descriptors, \`GameplayResource\`, generation/selection fields, resource token, quantity/limits, finite/infinite flags, template/target blueprint references, \`LuaDesc\`, and direct references. Do not assume these block names or fields exist; report actual source structure.
6. Identify the precise relation between each resource definition and volume definition. If no explicit relation exists in the selected native definitions, keep the relation unresolved.

## 4. Generator and Liquid Pump resolution trace

### A. Mission generation and resource-volume spawning

- Inspect only the relevant exact function spans in \`lua/missions/mission_generator.lua\` and \`lua/spawners/resource_spawner.lua\`.
- Establish whether the mission generator directly calls the resource spawner, selects the five target definitions, creates resource-volume objects, or delegates to another named helper. Do not assume a connection.
- For \`resource_spawner.lua\`, resolve the exact branch predicate and parameters controlling finite versus infinite spawning, \`resource\`, \`is_infinite\`, \`max_resources\`, \`ResourceService:SpawnResources(...)\`, \`SpawnResourcesInfinite(...)\`, and the default target blueprint. Preserve actual function and line ownership.
- Follow only direct statically referenced helper functions needed to establish the path. Do not recursively scan unrelated scripts or search all source files.
- Distinguish the requested resource definition from the actual target volume blueprint. Identify whether \`volume_random_resources_liquid.ent\` participates in the same path, a separate path, or no proven path within the bounded source scope.

### B. Liquid Pump

Reuse R25's exact Liquid Pump base/level-2/level-3 projections. The base definition's \`LuaDesc\` points to \`lua/buildings/building.lua\`; inspect that exact script only if it contains the direct behavior needed to resolve the pump.

- Trace \`resource_requirement\` from its owning native block to an exact parser/consumer, if available.
- Trace \`one_vein_mode\` and \`priority\` from their owning \`ResourceConverterDesc\` to an exact parser/consumer, if available.
- Trace the \`GameplayResource\` input/output rows, \`group\`, \`specific_group\`, \`family\`, \`value\`, and \`attachment\` through the directly referenced static implementation, if available.
- Determine whether the five declared vein tokens map to the native Magma/Morphium resource and volume definitions. Require an explicit typed/reference/consumer link; name similarity is insufficient.
- Determine whether the actual implementation selects one eligible vein, how it identifies an eligible object, how it maps the selected resource into local storage, and what the relevant output means. Claim only what the accessible static source proves.
- If the parser/resolver is engine-native or absent from the authorized text sources, report the final known Lua/native boundary and leave the effective selection semantics UNKNOWN. Do not inspect binaries, decompile, run the game, or infer engine behavior.

## 5. Required analysis distinctions

The final analysis must keep these as separate stages unless an exact source link proves otherwise:

\`mission/task selection → resource token/definition → volume/template selection → volume spawning → world resource identity → Liquid Pump eligibility lookup → converter input/output mapping → local storage → player stock/credit\`

Do not imply that every stage exists in one call chain. Mark every unproven edge. In particular:
- a \`ResourceService\` spawn call is not proof of a player's inventory/stock credit;
- a \`resource_requirement\` string is not proof of OR/AND semantics;
- \`one_vein_mode = 1\` is not proof of one-site selection behavior;
- \`GameplayResource\` input/output rows do not prove effective pairing or throughput;
- a volume/template definition does not prove world generation frequency, map availability, or resource yield.

## 6. Return package and verification

Return only the minimum useful projection package:
- \`RESOURCE_DEFINITION_PROJECTION.json\` — five exact native member identities, typed structures, field values, ancestry, line spans and direct references.
- \`GENERATOR_AND_PUMP_TRACE.json\` — bounded function spans, direct call/reference edges, input/output identities, branch conditions and proven/unproven stages.
- \`INDEPENDENT_CHECK.json\` — exact pin/member/parent/line/reference consistency checks and negative controls against name-only matches, wrong snapshots, unproven edges and inferred semantics.
- \`RAW_RUN.json\` — actual commands/actions, read-set, archive/member pins, errors, retries and timings.
- \`EXECUTION.json\` and \`COLLABORATION.json\` — actual execution state and delivery record.
- \`INDEX.json\` — fixed source pins, exact payload paths/hashes, qualification and readback state.

The public return is projection-only. Do not publish raw proprietary member bodies, private installation paths, secrets, or unrelated archive contents. Keep the complete original bodies locally in the authorized location. Public facts must be sufficient to independently inspect the claims without reproducing restricted source.

Read back every returned file from the fixed branch and verify blob SHA, JSON parse, referenced payload existence and INDEX consistency. Do not claim a run, check, or readback that did not occur.

## 7. Hard boundaries

- Authorized local static text read-only access only; user-triggered execution.
- No game launch, gameplay, runtime observation, game modification, binary inspection/decompilation, external game-lore substitution, full archive scan, bulk extraction, or unrelated source search.
- No private path in public artifacts.
- No raw restricted source body in public artifacts.
- No new Goal, Task, Check, Target, dependency, Version, Review, canonical admission, or formal Check closure.
- Reuse R25/R26/R6 evidence and avoid repeating their completed work.
- If a direct resolver cannot be found in the bounded static source set, stop that branch at the exact unknown boundary; do not expand into an unrestricted engine search.

## 8. Completion condition

This handoff is complete when the five named native definitions have exact, hash-pinned, typed projections and the bounded generator/Liquid Pump trace either proves the relevant static resolution path or identifies the exact point where the authorized source ends. A cleanly documented UNKNOWN is a valid result; unsupported engine semantics are not required or permitted.
