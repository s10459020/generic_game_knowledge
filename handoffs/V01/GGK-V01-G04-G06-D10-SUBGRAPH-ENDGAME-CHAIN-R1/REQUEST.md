# GGK V01 G04/G06 D10 — Subgraph & Endgame Chain R1

## Objective
Continue from the verified Campaign Mainline R1 return. Reconstruct the bounded static reference closure downstream of `logic/campaigns/story/default.logic`, and locate the first explicit source-visible bridge from campaign progression to Rift/Mega Rift/ending/terminal/postgame behavior.

## Fixed evidence baseline
- Parent delivery: GGK-V01-G04-G06-D10-CAMPAIGN-MAINLINE-R1
- Verified target: packs/00_win_data.zip::logic/campaigns/story/default.logic
- SHA-256: 0e5a769292a501b8a23420bf0eb9e13c53ff1c2a5044febd648f0d0f2b19945d
- 19 declared graph references are the initial frontier.
- Do not reinterpret local mission `win` as campaign victory.

## Work
1. Acquire bounded structural projections for all 19 graph targets declared by default.logic.
2. For each graph, report:
   - exact source occurrence(s), hashes and pack identity;
   - nodes/edges relevant to progression;
   - declared graph/script/mission/event/research/global-variable references;
   - explicit incoming/outgoing progression role.
3. Recursively follow only references that can plausibly continue Campaign progression. Stop branches proven to be objective-only, discovery-only, DLC/update compatibility-only, or otherwise non-terminal.
4. Search the bounded reachable closure for explicit source-visible identifiers/paths concerning:
   - rift / rift_station / mega_rift / mega_rift_station;
   - ending / end / terminal / victory / win / postgame / stay / leave;
   - final missions, campaign completion, headquarters end-state.
5. If a bridge is found, continue until the next explicit boundary and provide the exact chain with source path + node/field/edge evidence.
6. If no bridge is found, report the exact closure boundary and unresolved denominator; do not infer from filenames or narrative knowledge.
7. Independently validate the final chain and negative claims.

## Constraints
Static read-only native evidence only. No runtime/game modification. No binary reverse engineering. No whole-archive raw dump. No guessed ordering from filenames or numeric suffixes. Preserve UNKNOWN. Do not create Goal/Task/Check/Target/Version/Review and do not admit anything to R3.

## Return
Create under `handoffs/V01/GGK-V01-G04-G06-D10-SUBGRAPH-ENDGAME-CHAIN-R1/return/`:
- START_ACK.json before long work
- INDEX.json
- SUBGRAPH_CLOSURE.json
- ENDGAME_CHAIN.json
- TARGET_DENOMINATOR.json
- INDEPENDENT_CHECK.json
- EXECUTION.json
- COLLABORATION.json
- READBACK.json

Acceptance: every asserted progression edge is traceable to exact static source evidence; terminal absence is bounded to an explicit inspected closure; readback hashes verify all return artifacts.
