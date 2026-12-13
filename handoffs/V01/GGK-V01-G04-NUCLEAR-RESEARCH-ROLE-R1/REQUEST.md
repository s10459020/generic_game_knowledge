# Fixed REQUEST — GGK-V01-G04-NUCLEAR-RESEARCH-ROLE-R1

**Delivery ID:** `GGK-V01-G04-NUCLEAR-RESEARCH-ROLE-R1`  
**Project contract:** GGK.RESEARCH/CONTRACT/AR-01@1.3; TWINMOD v3.5.3  
**Version / Goal:** V01 ACTIVE / G04 — RiftBreaker source and information coverage  
**Existing Task consumers:** GGK/V01-03 (typed parent evidence), GGK/V01-06 (static knowledge slice), GGK/V01-07 (static mechanism/condition slice where evidenced), GGK/V01-11 (local analysis-rule candidate). The resulting projection may later support V01-09, but does not prove independent new-context consumption.  
**Change policy:** This is one bounded handoff within existing Tasks. Do not create, rename, split, close, reweight, or replace any Goal, Task, Check, Target, dependency, Version, or Review. No formal Check closure or canonical knowledge adoption.

## 1. Research question

The existing F2 projection identifies nine candidate nuclear-energy ResearchNode windows, but flattens multiple `research_name` fields and does not prove typed ownership of cost, award, or script-parameter fields. Determine the exact format-specific typed ancestry and field roles for these nine already-selected windows only.

The result must distinguish:
- the ResearchNode's own identity from nested prerequisite ResearchNodeRequirement entries;
- each ResearchCost group and its amount/resource/count fields;
- each ResearchAward and its blueprint/visibility fields;
- ResearchScript ownership and typed script_database parameter key/value bindings;
- source provenance identity from the in-game subject/object identity.

Do not use the F2 `primaryNameCandidate` heuristic as a truth source. If the available static structure cannot settle a role, retain UNKNOWN.

## 2. Fixed source boundary and inputs

Use only the existing authorized static snapshot:
- AppID `780310`, BuildID `22623738`.
- `packs/00_win_data.zip` SHA-256 `b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba`.
- `packs/03_win_data.zip` SHA-256 `d90217e93946d4a2ae9f5e4473b59d32de59007a333a051bfee3103c50fa77e6`.
- Existing source anchor commit `8cbc5f11b48cff1674ab6c081227b475f8b418b0`.
- F2 projection: `handoffs/T20/V01-NATIVE-COVERAGE-R1/return/F2_TECH_DEFINITIONS.json`, blob `650f6f711a61208009616ddcf61fe54c28649e3d`, return commit `b613e1842bea4c6f9b5e4aabbb930ef55769e93e`.
- Receiver candidate: `/ggk/GGK-V01-G04-NUCLEAR-ENERGY-ROLE-BOUNDARY-R1.json`, SHA-256 `d6fd234d11089238a07a83abf4102a49f16a7743863244a92924fdef780ee337`.
- R5 technology integration: `/ggk/GGK-V01-G04-TECH-RESOURCE-INTEGRATION-R5.json`, SHA-256 `254e437b3159a894f5314a998484c2df8cfbeb2b49494327df9551e05e899b9e`.
- R6/R7 strategy: `/ggk/GGK-V01-G04-TECH-RESOURCE-STRATEGY-R6-R7.json`, SHA-256 `fd955fbb6dd89cc8218c8e6812df2c92a7cdbaa562df66dbc1a944f28c906d4a`.
- Existing 382-row BUILDINGS_01 projection: blob `a1b7f464f13c7ceab6daa96be24d8519d776213c`; preserve as a downstream identity/link candidate, do not re-extract its rows in this delivery.
- Refined experience candidate: `/ggk/GGK-P1-R14-RIFT-EXPERIENCE-REFINEMENT-R1.json`, SHA-256 `f632661dd72b809cacbb6c9ca61f874a1005dcf4e3eeef8ec1b4d3788710b1ab`.
- Frozen method registry blob `26e7bacc385ed213feb4c3291a6ed17288f59e5f`; method freeze SHA-256 `0e6a409d2944a422bf1c0893015323a1b7e5ab10e1940aa83b7dc3fd4c1921c2`. Reuse `M-NATIVE-BRACE-TEXT-v1`; use `M-LUA-STATIC-TEXT-v1` only if the relevant helper must be inspected. Do not modify the frozen registry.

Prior delivery `GGK-V01-G04-TECH-ROLE-CLOSURE-B01` is completed and must not be restarted. Its typed Supercooling ROLE_ANCESTRY is a method/example reference only, not proof of the nuclear node roles:
- B01 return INDEX blob `df089fe55f7a9c33fc9063e4e88fef185e7a030f`, payload commit `0ed5b2b82e82b52409a3088298013a49d9977828`, READBACK blob `6be1f0e81a905e3a459af4f65649dfc3df82a2a0`.
- B01 ROLE_ANCESTRY content SHA-256 `e67d687b8bfe658a392373183d7421d4d7201518ac5816bf71d4456c6704fa70`.
- B01 BINDINGS content SHA-256 `7a5867a5309af6a70dc99f149352e3bfa086e7530b2350eec71cc1abdc614ea2`.

If any fixed source/archive/member digest differs, stop only the affected branch, preserve unaffected results, and report the exact mismatch. No new source root, build, authorization, game execution, game modification, binary reverse engineering, or external game lore.

## 3. Exact nine windows — no full-tree scan

All are occurrence 1. Keep each archive/member/hash as a distinct provenance identity.

| Variant | Archive / member | Member SHA-256 | Level candidate | ResearchNode line span |
|---|---|---|---|---|
| base | packs/00_win_data.zip :: scripts/research/research_tree.rt | dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1 | lvl1 | 6072–6175 |
| base | same | same | lvl2 | 1242–1314 |
| base | same | same | lvl3 | 2476–2548 |
| survival | packs/00_win_data.zip :: scripts/research/research_tree_survival.rt | b09dd88bb8c75425988cb29664ec15aa225fbf320959b4c9000b231476f6dad5 | lvl1 | 4673–4731 |
| survival | same | same | lvl2 | 958–1016 |
| survival | same | same | lvl3 | 1891–1949 |
| open_campaign | packs/03_win_data.zip :: scripts/research/research_tree_open_campaign.rt | f39690bf874ef13e5874a0820f10853ab42595f5d7daf7acfb13325b230e566d | lvl1 | 6010–6113 |
| open_campaign | same | same | lvl2 | 1242–1314 |
| open_campaign | same | same | lvl3 | 2476–2548 |

Use the exact windows above. Do not enumerate or parse the full technology tree again.

## 4. Required bounded extraction

For each of the nine windows:

1. **Source and node identity**
   - Reconfirm exact archive/member occurrence and digest.
   - Preserve ResearchNode parent identity, start/end, depth, and exact ancestor path.
   - Identify which `research_name` field, if any, is the node's own direct name; identify each prerequisite only when its typed ResearchNodeRequirement ancestry is proven.
   - Do not choose a self-name by order, uniqueness, lexical suffix, or the F2 primary-name heuristic.

2. **Cost grouping**
   - Identify each typed ResearchCost block and prove which `amount`, `resource`, and `count` fields belong to that same block.
   - Preserve exact literal values and line/parent associations; do not zip parallel arrays or infer missing costs.
   - Distinguish explicit empty, absent in the bounded window, and not observed by the method.

3. **Award membership**
   - Identify each typed ResearchAward and its direct fields.
   - Determine whether each nuclear powerplant, uranium centrifuge, or uranium shard blueprint is actually inside a ResearchAward, and whether `is_visible` belongs to that same award.
   - Do not infer effective unlock, visibility behavior, or availability from declaration membership.

4. **Script and parameter binding**
   - Where a ResearchScript exists, prove its typed parent and the nearest script_database container.
   - Recover the exact typed StringData key/value pair and its parent/ancestor path; do not treat a lone `value` token as a parameter binding.
   - For the existing `lua/research/requirements/building_exists.lua` reference, inspect only the relevant static function/parameter read if needed to resolve the key. Record exact member identity and digest. Do not execute Lua.
   - If a level has no script or no database entry, distinguish observed-empty from unobserved.

5. **Variant comparison and experience use**
   - Compare base, survival, and open_campaign only after each field has a qualified role. Keep same-looking nodes separate unless source identity and exact evidence support a relation.
   - Apply R14 E02 to typed ancestry/structural containment; E03 to provenance vs subject identity; E04 to field-level role and subject-operand association; E06 to composition of role-qualified claims. Record which experience was selected, why it applies, what exact evidence it contributed, and any rejected method. Do not force an experience where no evidence is needed.
   - E01 and E05 were not exercised by R14; leave them unchanged. Do not invent a new experience or change the registry.

6. **Independent controls**
   - Independently recheck emitted parent/child spans, field ownership, cost grouping, award membership, and parameter binding using a second bounded static pass.
   - Include controls for a wrong parent, sibling child, same literal under a different owner, wrong archive/variant, and a field with no proven role.
   - Record the exact control inputs and results; do not use the produced projection as its own independent expected result.

## 5. Output and evidence

Return a compact, lawful factual projection; never publish raw proprietary member bodies or private local paths:
- `NUCLEAR_RESEARCH_ROLE_ANCESTRY.json`: all nine windows, exact source identity, typed parent IDs/ancestor paths, self/prerequisite/cost/award/script roles, literals and line spans, per-claim qualification and UNKNOWN.
- `NUCLEAR_SCRIPT_PARAMETER_BINDINGS.json`: only if the script/database association needs a separate projection; otherwise include it in ROLE_ANCESTRY.
- `VARIANT_ROLE_CONTROLS.json`: independent positive/negative controls and bounded second-pass results.
- Existing convention: `EXECUTION.json`, `COLLABORATION.json`, `RAW_RUN.json` as applicable; `return/INDEX.json` pins every artifact and records stage state; `READBACK.json` verifies all published paths.
- Record actual read scope, elapsed time/bytes/retries only when observable; unknown remains unknown. Do not claim cost savings without an equal-quality cold baseline.

Return each completed stage independently; a blocker in one member must not erase other completed windows. Read back every published return path and verify blob pins and JSON parsing.

## 6. Acceptance boundary

Candidate static evidence only. This does not establish actual research unlock, payment, loader selection, AND/OR prerequisite semantics, effective award processing, in-game availability, production rates, runtime behavior, or complete RiftBreaker coverage. Static building input/output declarations remain declarations, not per-time production or proof of operational availability.

Do not change GGK Goal/plan/Task/Check/Target/weights/dependencies, AI-Native R3, R14 registry, TWINMOD, source authorization, or prior fixed deliveries. Do not declare formal Check completion or canonical adoption.

## 7. Start and resume

This REQUEST is fixed and ready, not evidence that Codex has started. On user-triggered continuation, first read current main AGENTS/ACTIVE, this exact REQUEST and this delivery's INDEX. Before any long local operation, publish and read back a matching START_ACK in this same INDEX with delivery ID, exact request commit, unique run/attempt, actual timestamp/timezone or unknown, execution state, and return locator. Then execute without intermediate waiting. Do not fabricate ACK, run state, execution time, source access, or results. No background execution.
