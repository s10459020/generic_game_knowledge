# GGK-C01 P1 D09 R3 — Wave Director, Spawner Consumers & Target Selection

**Delivery ID:** `GGK-C01-P1-D09-R3-WAVE-DIRECTOR-TARGET-CHAIN`
**Repository / branch:** `s10459020/generic_game_knowledge` / `handoff/arc-06`
**Research goals:** G04 full source coverage; G06 source-evidence discipline.
**Status:** REQUEST_FIXED; AWAIT_CODEX_START_ACK. This request alone is not a Codex execution.
**Scope:** One bounded continuation inside the existing GGK-C01 P1 D09 research, not a new Goal/Version/Task/Review.

## Problem and origin
D09 R1–R2 found static creature/spawner evidence, 36 candidate spawner chains, and distinct archive variants, but no proven linkage from wave scheduling to spawning and no verified enemy attack-target selection. A spawner's declared `target`, `amount`, and `time` fields cannot by themselves establish wave directing, target choice, or effective spawn rate. The missing evidence is the original consuming/control call chain.

## Fixed native baseline
- The Riftbreaker Steam AppID 780310, historical BuildID 22623738. Confirm the currently accessible local authorized source snapshot matches before use. If it does not, report mismatch and STOP; do not silently merge builds.
- Reuse `GGK-V01-G04-SPAWNER-EGG-CHAIN-R1/return/INDEX.json` and `SPAWNER_EGG_CHAIN.json`, verified candidate static evidence: 17 native members; 2 Lua scripts; spawner→egg and egg→unit candidate chains. Do NOT reacquire these exact native members unless a specific missing parent/consumer context requires it.
- Reuse existing GGK Source projections `riftbreaker-state-run01.json` and `riftbreaker-intro-map-r3.json` selectors T17–T19. Historical bounded finding: 12 same-name cross-archive spawner pairs, 7 changed declarations; occurrence cohorts 21 and 15; runtime precedence unverified.
- Use existing frozen native parsing methods where applicable; do not modify method registry.
- Follow only original native game assets and their traceable static projections. No external websites, game lore, wiki, online verification, runtime execution, binary reverse-engineering, or bulk raw dump.

## Research questions / prioritized work
1. **Spawner consumer bridge.** Starting from exact `SpawnerDesc` fields, referenced script handlers and direct users, find all *bounded relevant* original consumers of declared amount/time/target fields. Trace functions, calls, arguments, conditions, and downstream selectors. Distinguish spawner destination, spawn owner, wave target, and attack target unless native code proves equivalence.
2. **Wave director / attack-wave orchestration.** Locate source-visible event graphs, Lua controllers, and entity/script declarations that actually select or trigger wave generation. Start with references and callers, then use narrowly scoped name/token lookup only as needed. Return the bounded search denominator, exact positive/negative searches, and candidate-to-confirmed transitions. Cover scheduling/trigger, wave composition, spawning location, generation quantity and retry/cancel paths insofar as original source exposes them.
3. **Target-selection bridge.** Locate calls that assign an attack destination or unit target, distinguish AI state/behavior-tree declarations from engine-opaque operations, and test for direct references from wave director to generated unit target selection. For each asserted link, provide both source and consumer evidence.
4. **Archive/loader selection.** Preserve all occurrences of encountered same-path members, exact archive identities and hashes; do not assert effective priority/inheritance without actual original loader evidence. Highlight differences capable of changing conclusions.
5. **Cross-system chain.** Attempt the narrow chain `wave trigger → wave controller → spawner selection → unit creation → AI/target assignment`; mark each edge VERIFIED_STATIC, CANDIDATE_ONLY, or UNKNOWN. Never invent a bridge to make the chain complete.
6. **Independent validation.** Re-parse independent exact member bytes where possible; check source SHA-256, line/parent associations, referenced member identity, declared-vs-inferred links, and closure denominator. Check negative findings only against the actual inspected scope.

## Evidence contract
- Every source claim: original archive + member path, central-directory occurrence/index when available, uncompressed size/CRC32/SHA-256, line spans, typed parent/function, exact field/call and matching consumer.
- Separate `NATIVE_DECLARATION`, `NATIVE_CALL_EDGE`, `OPAQUE_ENGINE_BOUNDARY`, `INFERENCE`, `NOT_FOUND_IN_BOUNDED_SCOPE`, `UNKNOWN`.
- Native asset filenames and graph node names are locator candidates, not proof of executable behavior.
- Do not claim confirmed wave frequency, effective threat strength, targeting rules, or game outcomes from static declarations alone.
- If no meaningful new source access is possible, report a bounded blocker with precise locator/search attempts; do not repeat prior scans.
- No raw proprietary full source bodies committed; return structured metadata, short necessary excerpts/identifiers, hashes, and line references only.
- No formal R3 knowledge admission or GGK Version Review; preserve existing research states.

## Required return and acceptance
Create `handoffs/V01/GGK-C01-P1-D09-R3-WAVE-DIRECTOR-TARGET-CHAIN/return/` and submit:
- `INDEX.json` — status, fixed request SHA, build, all artifact hashes, unresolved bounds.
- `START_ACK.json` — recorded before substantive native work; timestamp, run identity, scope.
- `SOURCE_TARGETS.json` — exact bounded denominator, native occurrences, negative searches.
- `WAVE_CONTROLLER_CHAIN.json` — events/functions/edges with source-grade classifications.
- `SPAWNER_CONSUMER_CHAIN.json` — traced field reads, writers, dispatch, resolved consumers.
- `TARGET_SELECTION_CHAIN.json` — attack destination/target assignment and opaque AI boundary.
- `INDEPENDENT_CHECK.json` — independent checks, explicit pass/fail counts, limitations.
- `EXECUTION.json` — actual actions, observed failures and repairs, no fictitious tool calls.
- `READBACK.json` — remote branch/commit and blob checks after Git push.

**Acceptance:** Native source chain claims must be cross-referenced to exact original evidence. Unresolved edges must remain UNKNOWN. Verify GitHub remote artifacts and INDEX by readback. Report `COMPLETED_CANDIDATE_READBACK_VERIFIED` only upon successful checks; otherwise report the actual incomplete/blocker state.

## Execution environment
Prefer native local read-only inspection plus local Git commit/push on `handoff/arc-06`. Do not call the previously unavailable alias `github.create_file`; only use tools actually registered within Codex. Preserve other uncommitted work and avoid destructive Git operations.
