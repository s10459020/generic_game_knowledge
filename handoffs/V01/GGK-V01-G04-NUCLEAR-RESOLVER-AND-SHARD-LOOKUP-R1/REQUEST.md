# GGK-V01-G04-NUCLEAR-RESOLVER-AND-SHARD-LOOKUP-R1

## Delivery identity
- delivery_id: GGK-V01-G04-NUCLEAR-RESOLVER-AND-SHARD-LOOKUP-R1
- project: GGK
- version: V01 (existing; no new Version)
- existing tasks: GGK/V01-03, GGK/V01-04, GGK/V01-06, GGK/V01-07, GGK/V01-11
- branch: handoff/arc-06
- return: handoffs/V01/GGK-V01-G04-NUCLEAR-RESOLVER-AND-SHARD-LOOKUP-R1/return/
- purpose: resolve only the remaining high-value static evidence gap from the accepted-as-candidate R2 return: (a) locate the definition/role of shard_uranium_item; (b) determine whether a legally available, pre-indexed static helper/consumer resolves BuildingDesc.resource_requirement and ResourceConverterDesc.one_vein_mode.

## Why this work is needed
R2 established the typed rare-mine input/output structure and exact literals:
- BuildingDesc.resource_requirement = uranium_ore_vein|titanium_vein|palladium_vein|cobalt_vein
- ResourceConverterDesc.one_vein_mode = "1"
The bounded selected-member search found no direct parser/resolver. Survival Acid has two uranium_ore_vein and two titanium_vein ResourceVolume declarations; Open Acid's selected rare-site set has neither. Until resolver semantics are known, mine-site eligibility cannot be adjudicated.
R1 also found a typed ResearchAward for items/loot/resources/shard_uranium_item in Base/Open L1 but not Survival L1. Its item definition and resource role remain unknown.

## Fixed source identity and reusable inputs
- AppID/BuildID: 780310 / 22623738
- source anchor: 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- prior native extraction commit: 91671ced7c5e997ea8ac950efa6fdaa103758993
- R14 method registry blob: 26e7bacc385ed213feb4c3291a6ed17288f59e5f
- frozen method registry SHA-256: 0e6a409d2944a422bf1c0893015323a1b7e5ab10e1940aa83b7dc3fd4c1921c2
- archive pins:
  - packs/00_win_data.zip: b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba
  - packs/01_win_data.zip: 332c6f41eac0fc5b60a01ef3d5b09a666d86a3a5c37ed59c1d31f8b3399612bc
  - packs/02_win_data.zip: fb9a51a5dec2ba6a5ccb0d39a9b3c7044a404f8b7163e64b5adc9a1f276d199b
  - packs/03_win_data.zip: d90217e93946d4a2ae9f5e4473b59d32de59007a333a051bfee3103c50fa77e6
  - packs/04_win_data.zip: ec426b0c62a1c0a20d0766b5bcc4e23ef60d7a08802d2148156db7724f7baa44
- completed R2 payload commit: d9fbe6e8f0f59e0517b30b05ef3bfd0d5e26f252
- R2 return INDEX branch blob at review: e1d1c6d982458ad9c776053b6efe67e62f9c8f0e
- R2 payload artifacts are immutable and must be reused, not re-extracted:
  - RARE_MINE_TYPED_STRUCTURE.json blob c3d109abed78ddab0b95204d29e5c08550032669
  - ACID_MISSION_RESOURCE_SITES.json blob 4b8caacc3380851d534c4f3ab877840c40468e57
  - NUCLEAR_SUPPLY_CHAIN.json blob 863f00bf7d1973d4d076cf32499971a75510dec6
  - INDEPENDENT_CHECK.json blob 1ddd23335834a1cff00babff677c2ba89e37ba5c
  - READBACK.json blob f602a33a0137c392bbfd83753960262a846f0f42
- R1 typed nuclear research-role return payload: 9fa74852c16f5d62147f794de98cda91acdbc39d
- B01 Supercooling return payload: 0ed5b2b82e82b52409a3088298013a49d9977828

## Bounded work

### A. shard_uranium_item exact member lookup
1. Use the fixed archive central-directory/member index for the five pinned archives to locate exact member path/basename candidates for items/loot/resources/shard_uranium_item.
2. If a candidate exists, read only that exact member and preserve archive/member/occurrence/digest plus typed parent/child ancestry, item type, declared resource/effect references, and any exact uranium_ore/uranium references.
3. Do not infer that the item supplies uranium from its name or ResearchAward token. If no exact member path is found, report the exact path-lookup scope and result; do not claim global absence outside that scope.

### B. resource_requirement / one_vein_mode resolver boundary
1. Reuse the exact R2 rare-mine field occurrences and owner identities. Do not re-extract the 18 R2 members.
2. Inspect only pre-existing source/token indexes or candidate helper/consumer members already locatable from the fixed extraction index. Search exact tokens resource_requirement and one_vein_mode in those bounded candidates.
3. If a pre-existing index identifies a small set of relevant static members, read only those members and show exact field consumption, typed owner, branches and returned value/selection logic.
4. If no pre-existing index/candidate member list exists, or the resolver is only in engine/binary code, stop at UNRESOLVED_WITHIN_STATIC_SCOPE. Do not decompress or search every archive member, do not inspect binaries, and do not use runtime/game execution.
5. Preserve all interpretations as UNKNOWN unless direct static resolver logic demonstrates them. In particular, do not infer AND/OR/alternative semantics from the pipe separator or infer semantics from one_vein_mode=1.

## Required output
- SHARD_ITEM_LOOKUP.json — exact path lookup and, if found, the smallest typed item definition projection.
- RESOLVER_LOOKUP.json — bounded helper/consumer search and exact source evidence, or explicit UNRESOLVED_WITHIN_STATIC_SCOPE with search coverage.
- INDEPENDENT_CHECK.json — positive and negative controls for item identity, archive/member identity, wrong-parent rejection, and any discovered resolver behavior. Do not repeat the R2 four countermodels.
- EXECUTION.json, COLLABORATION.json, RAW_RUN.json, VERIFY.json, READBACK.json and final INDEX.json.
All returned JSON must be UTF-8 parseable and use fixed source pins. Keep the output small; do not publish raw proprietary member bodies or private paths.

## Acceptance boundaries
- Source identity remains tied to the fixed AppID/BuildID and five archive SHA pins; no new installation root or source authorization.
- Exact member/path identity is separate from item/gameplay identity.
- A token hit is not a resolver, and a matching name is not proof of semantic relation.
- No runtime, game launch, game modification, binary inspection, full-tree/full-archive scan, raw original publication, private path, or external game source.
- Do not repeat R2 member extraction, R1 research-role extraction, or B01.
- Do not create or close any Goal, Task, Check, Target or Version; no canonical Game adoption and no method-registry change.
- If the bounded search finds no resolver, return that limitation cleanly; do not expand scope without a new decision.

## Execution and return
- Before the first long operation, publish and remotely read back START_ACK in this delivery's INDEX with delivery_id, request_commit, run/attempt, timestamp/timezone, status and return locator.
- Continue autonomously through the bounded lookup, independent controls, artifact readback and final INDEX. Do not wait for ChatGPT between substeps.
- ChatGPT will consume the returned artifacts at a meaningful research node; ACK alone is not completion.
