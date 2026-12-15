# GGK-C01 P1 D09 R4 — Wave Dispatch Entry and AI Attack-Target Semantics

**Delivery ID:** `GGK-C01-P1-D09-R4-WAVE-DISPATCH-AI-TARGET`
**Branch:** `handoff/arc-06` in `s10459020/generic_game_knowledge`
**Research policy:** GGK G04 full native-Source coverage / G06 strict original evidence. Source-only. Candidate-only.
**State:** REQUEST_FIXED / AWAIT_CODEX_START_ACK. REQUEST publication is not a Codex execution.

## Problem and origin (before research)
R3 `GGK-C01-P1-D09-R3-WAVE-DIRECTOR-TARGET-CHAIN` is candidate complete and readback verified, but its proven static facts have not yet established the executing wave dispatcher or actual unit attack-target selection. R3 obtained 24 `dom_waves` Lua occurrences and exact 360 logic targets (646 reference occurrences), plus `wave_ground:SelectSpawnPoint`, `UnitSpawnerService` toggles and `ChangeAIGroupsToAggressive` calls. R3 explicitly leaves (a) WaveGround graph node registration/dispatch, (b) SpawnerDesc → service argument semantics, (c) spawn-position / headquarters reference → concrete unit attack assignment, (d) aggressive state → attack-target scoring, and (e) effective loader/runtime semantics UNKNOWN.

## Goal and stopping conditions
Produce the minimum new *native* static evidence that discriminates competing hypotheses about:
1. Who registers and invokes actual attack-wave controllers; how events/timers/campaign state select `dom_waves` and `attack_level*.logic`; who passes fields to `wave_ground`; whether a concrete dispatch edge from scheduling to the R3 static wave graph exists.
2. How a generated unit receives or chooses its actual attack target (unit AI control logic, Lua graph script, AI group, events); separate *spawn-location target*, *wave-level target*, *aggression state*, and *actual per-unit attack target*.
3. Whether native source exposes explicit consumers of `SpawnerDesc` `amount/time/target` or only an opaque `UnitSpawnerService` engine boundary.

**Stop** once the explicit bounded caller→callee chain is closed or reaches an established opaque native-engine boundary with exact denominator. Do not repeat token searches without a changed hypothesis or credible new source.

## Fixed inputs / no repeats
- Authorized local The Riftbreaker source. AppID `780310`, historical BuildID `22623738`; verify current local manifest and archive identities before work. Stop on mismatched build; never silently splice results across builds.
- R3 parent INDEX at `handoffs/V01/GGK-C01-P1-D09-R3-WAVE-DIRECTOR-TARGET-CHAIN/return/INDEX.json`, blob SHA `ae5bc52746f8d8bf37e91285d96bb0eb2d0baefc`.
- R3 `WAVE_CONTROLLER_CHAIN.json` blob `f14a04195e50abde9760bf1940da247b1c0d1490`, `TARGET_SELECTION_CHAIN.json` blob `c9fdf176fa69211e6eab197bce6f5f05a983c9ad`, `SPAWNER_CONSUMER_CHAIN.json` blob `18570192eed476b90542ecbe73c20f54438d0426`.
- R3 independent checks `11/11 PASS` (398 source size/hash checks), 24 dom_waves paths, 360 unique logic paths, 646 references; **reuse** these, do not reread 360 logic targets wholesale.
- Prior `GGK-V01-G04-SPAWNER-EGG-CHAIN-R1` source projections: 19 native records reused in R3. No replay of unit/spawner catalog or full archive census.

## Ordered acquisition strategy

### A. Wave dispatch origin — prioritize strongest discriminators
- Starting from R3 `dom_waves_*.lua`, inspect their actual bindings/references in specific campaign/mode Lua controllers and mission startup or game mode scripts (candidate locator search is allowed with explicit denominator).
- Starting from `lua/graph/waves/wave_ground.lua`, inspect class registration, graph node type identifiers, direct constructor/dispatch paths and connected `attack_level*.logic` nodes/edges only as required to verify actual caller-to-callee continuity.
- Specifically differentiate a table of wave definitions from the scheduler that *selects and launches* a table entry; trace selection conditions, delays, counters, cancellation/retry branches only when source-visible.
- Bounded follow-up of direct callsites and producer/consumer interfaces; log each unresolved engine API as opaque, not “verified execution.”

### B. AI attack-target assignment — prioritize semantic disambiguation
- From R3 `wave_ground:SelectSpawnPoint` (target_name, target_type, search radii, `FindEntitiesByTarget`, `CreateDynamicSpawnPoints`), trace only target-relevant returned values and downstream callsites.
- From `lua/graph/enemies/enemies_change_ai_groups_to_aggressive.lua`, `UnitAggressiveStateEvent`, `EntityService:SetTeam(..., "wave_enemy")`, trace direct source consumers or handlers; determine if explicit attack-target ID/destination is assigned or whether engine controls it.
- Inspect relevant original entity AI components/behavior declarations in a narrowly chosen source window. Do not infer actual target scoring/priority merely from aggressive flags.
- Distinguish *position reference* (`headquarters` and radii), *attack objective*, *AI state transition*, *per-unit target selection* in separate evidence records.

### C. SpawnerDesc → UnitSpawnerService bridge
- From R3 `entity_spawner_toggle.lua`, `entity_find_spawner_and_toggle.lua`, pack03 `spawner.lua`, inspect only newly identified direct consumers or explicit native service parameter bindings. If service implementation is unavailable in allowed text original source, terminate as OPAQUE_ENGINE_BOUNDARY.

### D. Independent verification and minimal return
- For each *new* native occurrence, record archive/member/central directory ordinal or index, occurrence, file size, CRC32, SHA-256, and exact source line/function/parent/call/condition.
- Trace asserted cross-file edges with two-sided evidence; preserve negative search denominator; record discoveries distinct from hypotheses and incompatible competing interpretations.
- Independently re-read/verifier for new bounded source targets and record pass/fail, repair and residual uncertainty.
- Search only locally authorized native assets. **No internet, websites, wiki, lore, game execution, runtime probes, binary disassembly, full raw dump, publishing proprietary source bodies, or source-modification**.
- Do not create Goal/Task/Check/Target/Version/Review, update GGK R3 formal knowledge, or modify frozen method registry.

## Return contract
Create `handoffs/V01/GGK-C01-P1-D09-R4-WAVE-DISPATCH-AI-TARGET/return/`:
1. `START_ACK.json`: before substantive native research, timestamp/run/REQUEST blob/branch.
2. `INDEX.json`: completion status, build and source pins, bounded denominators, artifact SHA256, known/unknown and candidate-only status.
3. `DISPATCH_ENTRY_CHAIN.json`: actual dispatcher lookup, wave selection/trigger graphs and documented static edges; alternatives and opaque boundaries.
4. `AI_ATTACK_TARGET_CHAIN.json`: position/target/state semantics, verified consumers, missing unit-level attack-target selection rules.
5. `SPAWNER_SERVICE_BOUNDARY.json`: consumer chain and semantics vs engine opaque boundary.
6. `SOURCE_DENOMINATOR.json`: exact inspected original members + source identifiers, search scope, negative coverage.
7. `INDEPENDENT_CHECK.json`: independent reread checks, actual failures and reruns.
8. `EXECUTION.json`: actions, commands, observed failures and repair.
9. `READBACK.json`: Git remote branch/commit and all return-file Git blob readback match.

Use native local Git commit/push when functional; do not invoke the previously failing `github.create_file` alias. Protect any other worktree changes. Commit structured evidence metadata and short identifying excerpts only.

**Acceptance:** Each claimed edge points to original source path + lines/parent/function + matching consumer, no inference posed as runtime, new evidence genuinely discriminates R3 UNKNOWN edges, tests and remote readback pass. `COMPLETED_CANDIDATE_READBACK_VERIFIED` only after final remote validation. Otherwise candidly report partial/blocker state and STOP.
