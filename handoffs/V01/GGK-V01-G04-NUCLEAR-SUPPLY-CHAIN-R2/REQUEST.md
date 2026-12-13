# Fixed REQUEST — GGK-V01-G04-NUCLEAR-SUPPLY-CHAIN-R2

**Delivery ID:** `GGK-V01-G04-NUCLEAR-SUPPLY-CHAIN-R2`  
**Project contract:** GGK.RESEARCH/CONTRACT/AR-01@1.3; TWINMOD v3.5.3  
**Version / Goal:** V01 ACTIVE / G04 — RiftBreaker source and information coverage  
**Existing Task scope:** GGK/V01-03 (typed parent evidence), GGK/V01-04 (native reference relations), GGK/V01-06 (static knowledge slice), GGK/V01-07 (mechanism slice), GGK/V01-11 (local analysis-rule candidate). May support V01-09, but does not perform its independent consumer test.  
**Change policy:** One bounded handoff within existing Tasks. Do not create, rename, split, close, reweight, or replace any Goal, Task, Check, Target, dependency, Version, or Review. No formal Check closure or canonical knowledge adoption.

## 1. Research question

Continue the nuclear-energy knowledge slice from the completed `GGK-V01-G04-NUCLEAR-RESEARCH-ROLE-R1` and its receiver review. Establish, from exact native static evidence, how the selected rare-element mine and its site requirements relate to the uranium supply path, the uranium centrifuge, nuclear-plant construction, and nuclear-plant operation. Connect only the already identified supercoolant branch where the native declarations support it.

The research must distinguish:
- mine site eligibility declarations from actual site availability;
- a pipe-delimited `resource_requirement` literal from proven AND/OR/selection semantics;
- converter inputs, outputs, selectors and typed parent ownership from inferred positional pairings;
- mission resource-site declarations from effective map generation or active mission state;
- uranium ore production from uranium conversion and construction-cost consumption;
- research award references from effective unlock/payment;
- construction costs from operating inputs and declared outputs;
- numeric declaration values from production rates, time units, storage throughput and live resource transfer.

The main unresolved questions are the rare-mine `one_vein_mode` resolver, the exact input/output binding rule, the selected mission's site objects and their context, and whether any accessible static helper explains the relevant semantics. If native text does not prove a role or mechanism, preserve UNKNOWN. Do not infer engine behavior from field names, list order, a pipe separator, or synthetic countermodels.

## 2. Fixed source boundary

Use the authorized historical snapshot only:
- AppID `780310`, BuildID `22623738`.
- `packs/00_win_data.zip` SHA-256 `b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba`.
- `packs/01_win_data.zip` SHA-256 `332c6f41eac0fc5b60a01ef3d5b09a666d86a3a5c37ed59c1d31f8b3399612bc`.
- `packs/02_win_data.zip` SHA-256 `fb9a51a5dec2ba6a5ccb0d39a9b3c7044a404f8b7163e64b5adc9a1f276d199b`.
- `packs/03_win_data.zip` SHA-256 `d90217e93946d4a2ae9f5e4473b59d32de59007a333a051bfee3103c50fa77e6`.
- `packs/04_win_data.zip` SHA-256 `ec426b0c62a1c0a20d0766b5bcc4e23ef60d7a08802d2148156db7724f7baa44`.
- Source anchor: `8cbc5f11b48cff1674ab6c081227b475f8b418b0`.
- Existing bounded R3 extraction commit: `91671ced7c5e997ea8ac950efa6fdaa103758993`; A_STAGE blob `f402a765fe7b58300c8c18b0af70f6e14fb0a0f3`; B_STAGE blob `02e57721302b481464a96d7e2e3b5c3187fb7a153c13d185da8bd0c15f427911` (if the supplied blob differs from the remote fixed path, use the remote path's actual SHA and report the discrepancy).
- Existing industrial projection: `GGK-MP-B1-INDUSTRIAL-R1.json`; use as a locator/candidate only and re-read exact native members only where this request requires role/ancestry confirmation.
- Existing rare-mine receiver projection: `GGK-MP-B1-NATIVE-REISSUE-01-RECEIVER-R1.json`, derived from the R3 reissue; candidate only.
- Existing nuclear typed-role return: `GGK-V01-G04-NUCLEAR-RESEARCH-ROLE-R1`, payload commit `9fa74852c16f5d62147f794de98cda91acdbc39d`; receiver assessment `/ggk/GGK-V01-G04-NUCLEAR-CHAIN-R2-RECEIVER-REVIEW.json`.
- Existing four-countermodel result: `riftbreaker-run03-results.json`, RARE cohort SHA-256 `483441e62caac361070b60724a5f6e40fe5dc82846528a5448c32aaeea747259`. It is model-derived, not native mechanism proof. Do not repeat its four countermodels or relabel them as observations.
- Existing B01 Supercooling typed-role return is completed; reuse its ResearchAward evidence as a candidate link only. Do not restart B01.

### Exact native members already located

All listed identities are occurrence 1. Reconfirm exact archive/member/digest before use.

**Rare-element mine**
- `packs/00_win_data.zip :: entities/buildings/resources/rare_element_mine.ent` — SHA-256 `700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c`.
- `packs/00_win_data.zip :: entities/buildings/resources/rare_element_mine_lvl_2.ent` — SHA-256 `376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2`.
- `packs/00_win_data.zip :: entities/buildings/resources/rare_element_mine_lvl_3.ent` — SHA-256 `4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be`.

**Selected Acid mission definitions**
- `packs/00_win_data.zip :: missions/survival/acid.mission` — SHA-256 `b33af8cd4f8aaaaf36da8924b78872c60846e90bc2b2a92212e512e2449d3ce5`.
- `packs/03_win_data.zip :: missions/campaigns/open/headquarters_acid.mission` — SHA-256 `ba8a41fd9ebab9cf0bb731513e00fc0a94a67404728e31e6eb3ef0d475b38a9d`.
- `packs/03_win_data.zip :: lua/missions/campaigns/open/headquarters/headquarters_acid.lua` — SHA-256 `1e29bef5543d191cd8a2c859886735997a8330888fa0cf653db7d07674e78b06`.
- The survival mission references `lua/missions/survival/survival_acid.lua`; that exact member was not present in the previously selected A_STAGE members. Perform an exact member-path lookup across the five pinned archives only. Do not infer absence if the path is not found.

**Existing mission helpers already selected in the bounded R3 extraction**
- `packs/00_win_data.zip :: lua/missions/mission_generator.lua` — SHA-256 `b503721a530b6d25c6997e96923460b7039821dbe03a7a491bfa392777469ff7`.
- `packs/00_win_data.zip :: lua/missions/v2/event_manager.lua` — SHA-256 `7123e4617b2913312716e5e09ffe3eb55baf655782f0f43a9f8342e16a28504c`.
Inspect only the relevant static functions/field consumers needed to understand the selected mission resource entries. Do not execute Lua.

**Uranium conversion, nuclear plant and supercoolant refinery**
- `packs/00_win_data.zip :: entities/buildings/resources/uranium_centrifuge.ent` — SHA-256 `df40163fc3e176cd7bab8b1f2f8daf6a1826aa05c43fcf857de1db6dc641bbd6`.
- `packs/00_win_data.zip :: entities/buildings/resources/uranium_centrifuge_lvl_2.ent` — SHA-256 `2b0b025b17b7deb80a319b6c4390222ed38b62d25be6f740d6403f925a5abbb5`.
- `packs/00_win_data.zip :: entities/buildings/resources/uranium_centrifuge_lvl_3.ent` — SHA-256 `fb0073711fdb565915a453820abef7b4799145ab009c1ec9bc0a9f4feb45bfc8`.
- `packs/00_win_data.zip :: entities/buildings/energy/nuclear_powerplant.ent` — SHA-256 `af166743e6272da625a96f83f0b0d27fe1c104bec1d0dd5d3d28cb70a3a8e170`.
- `packs/00_win_data.zip :: entities/buildings/energy/nuclear_powerplant_lvl_2.ent` — SHA-256 `c34e1267e3c99a24211c9d85ad2c871e93ceb95685c2948a8df3d28de993a840`.
- `packs/00_win_data.zip :: entities/buildings/energy/nuclear_powerplant_lvl_3.ent` — SHA-256 `f32ef462a7729a037ad2e132de9245949c5d046887ab680face5a04505ea2aba`.
- `packs/00_win_data.zip :: entities/buildings/resources/supercoolant_refinery.ent` — SHA-256 `a47f09360ae3ecf6dec8e4e0241c221de8c38aae62ed5f3fe997b192e465bb03`.
- `packs/00_win_data.zip :: entities/buildings/resources/supercoolant_refinery_lvl_2.ent` — SHA-256 `9ac6cdfa4d63c01e7a248e9afce49b0ba05bf44c6080e374aa1846787a247c68`.
- `packs/00_win_data.zip :: entities/buildings/resources/supercoolant_refinery_lvl_3.ent` — SHA-256 `38917cbfc95550cc9adaeab9374e36c6a2f3603e2e6fbb9d6ff5225715bec541`.

If a fixed source/archive/member digest differs, stop only the affected branch, preserve unaffected work, and report the exact mismatch. No new build, source root, authorization, game execution, game modification, binary reverse engineering, external game lore, raw proprietary member-body publication or private paths.

## 3. Required bounded research

### A. Rare-element mine: native structure and selection
For the three exact rare-mine members:
- Preserve EntityBlueprint, BuildingDesc, ResourceConverterDesc and each GameplayResource child with exact parent IDs/ancestor paths and source line spans.
- Prove which inputs and outputs belong to the same ResourceConverterDesc and identify any explicit output-to-input selector or mapping.
- Locate `one_vein_mode`, `priority`, `resource_requirement`, and any related direct fields with exact typed ownership.
- Determine whether `resource_requirement` is parsed as alternatives, conjunction, ordered selection, or another rule only if an exact accessible parser/resolver/helper or explicit native field association proves it.
- Do not infer a one-site/all-sites rule from the value `1`, from the pipe separator, or from input/output order.
- Compare L1/L2/L3 changes while preserving exact source identity; no positional pairing if the lists are not explicitly linked.

### B. Mission site objects and mode boundary
For the two fixed Acid mission members:
- Identify each resource-site child object, its parent type, direct resource token, coordinate/region/terrain fields, count/quantity, and any other fields that determine the declared site object.
- Establish which of the four rare site tokens occur in each of these two bounded mission definitions and preserve the exact object-level association.
- Inspect the referenced mission Lua scripts only for the functions/arguments that create, select, or bind these resource-site objects. Inspect the exact survival script only if located by the bounded member-path lookup.
- Reconcile the mission's resource objects with the rare mine's `resource_requirement` and converter inputs without claiming that a mission object is actually generated, available, reachable or active.
- Treat the selected Survival Acid and Open Campaign Acid missions as two named examples, not a global biome/mission census.

### C. Uranium and nuclear cross-system chain
Use the nine fixed building members and existing R1/B01 research-role returns:
- Reconfirm typed parent ownership for uranium centrifuge L1-L3, nuclear powerplant L1-L3 and supercoolant refinery L1-L3 where needed.
- Separate each building's construction-cost rows, converter inputs, converter outputs, storage fields, reset_interval, priority and upgrade/base_blueprint fields.
- Join only exact shared resource identifiers:
  1. rare-element mine declared output `uranium_ore` → centrifuge declared input `uranium_ore`;
  2. centrifuge declared output `uranium` → nuclear-plant construction-cost resource `uranium`;
  3. refinery declared output `supercoolant` → nuclear-plant declared input `supercoolant`;
  4. nuclear-plant declared input `water` and output `energy`.
- Preserve the energy inputs required by the mine, centrifuge and refinery. Do not claim the nuclear plant can bootstrap itself or calculate a net energy balance unless a common time basis and complete required inputs are proven.
- Keep ResearchCost, ResearchAward, building construction cost and operating input/output as four distinct roles. Reuse the R1 typed ResearchAward and B01 Supercooling award evidence; do not repeat their extraction.
- Keep Base/Survival same-archive relations separate from Open Campaign cross-archive references. Do not infer loader precedence, inheritance or active mode.

### D. Static helper discovery and mechanism boundary
- Inspect only the exact mission helpers and any directly referenced static helper required to resolve the named fields.
- If a parser/resolver is not directly referenced, use a bounded exact-token/member lookup within the five pinned archives for `one_vein_mode`, `resource_requirement`, `reset_interval`, and the relevant resource converter identifiers. Return only candidate member paths, archive/member digests and small typed context. Do not perform a full-tree extraction, broad unrelated scan, binary inspection or decompilation.
- If no accessible text helper resolves the semantics, record the specific bounded search scope and UNKNOWN; do not claim global source exhaustion.

### E. Independent validation and experience use
- Independently validate parent/child ancestry, mission resource-site ownership, converter grouping, and cross-system joins with a second bounded static pass that does not use the emitted projection as its own expected result.
- Include wrong-parent, sibling-child, wrong archive/variant, same-token/different-owner, missing-member and unproven-mapping negative controls.
- Apply existing R14 experience E02 (typed ancestry), E03 (source vs subject identity), E04 (field/operand role) and E06 (bounded composition) only where useful. Record the exact experience contribution and any rejected method. Do not create a new experience or modify the frozen registry.
- Reuse the prior RARE countermodels only as a record of unresolved competing interpretations; do not re-run or promote them.

## 4. Expected result

Publish a compact factual projection, not raw member bodies:
- `RARE_MINE_TYPED_STRUCTURE.json`: three levels, exact source identities, typed ancestry, input/output groups, one_vein_mode, resource_requirement and unknowns.
- `ACID_MISSION_RESOURCE_SITES.json`: exact mission identities, per-site typed parent/field context, resource tokens and bounded mode comparison; include script identity/association and only relevant static helper findings.
- `NUCLEAR_SUPPLY_CHAIN.json`: uranium, centrifuge, plant and supercoolant typed declarations; construction vs operation roles; exact resource-token joins; mode and time-basis boundaries.
- `INDEPENDENT_CHECK.json`: second-pass results and positive/negative controls.
- Existing convention: `EXECUTION.json`, `COLLABORATION.json`, `RAW_RUN.json` as applicable; `return/INDEX.json` pins every artifact and records stage state; `READBACK.json` verifies all published paths.
- Record actual elapsed time, bytes, retries and read scope only when observable. Unknown remains unknown.

Return completed stages independently; a missing helper or mission member must not erase other completed work. Read back every published path and verify blob pins and JSON parsing.

## 5. Acceptance boundary

Candidate static evidence only. This delivery does not establish actual site generation, effective mine placement, one-vein runtime selection, resource consumption/credit, unit/time basis, throughput, storage behavior, live transfer, effective research unlock/payment, loader selection, active mode, gameplay balance, or complete RiftBreaker coverage. No formal Check closure or canonical adoption.

Do not change GGK Goal/plan/Task/Check/Target/weights/dependencies, AI-Native R3, R14 registry, TWINMOD, source authorization, or prior fixed deliveries. Do not restart R1 or B01.

## 6. Start and resume

This REQUEST is fixed and ready, not evidence that Codex has started. On user-triggered continuation, first read current main AGENTS/ACTIVE, this exact REQUEST and this delivery's INDEX. Before any long local operation, publish and read back a matching START_ACK in this same INDEX with delivery ID, exact request commit, unique run/attempt, actual timestamp/timezone or unknown, execution state, and return locator. Then execute without intermediate waiting. Do not fabricate ACK, run state, execution time, source access, or results. No background execution.
