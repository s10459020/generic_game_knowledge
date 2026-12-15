# GGK-V01-G04-G06-BROAD-HIGH-PRIORITY-FRONTIER-R1

## Authority and objective
User-authorized GGK V01 broad game-knowledge research under the 2026-12-15 P05 baseline.
Primary goals: G04 game knowledge + G06 information boundary. Existing V01 Task graph remains unchanged.

Build a bounded, evidence-preserving broad native-information frontier across the five P05 high-priority candidate content domains:
- D01 game rules / global mode and initialization rules
- D02 world / environment / biome / region rules
- D07 player / item / equipment / ability information
- D09 combat / defense / threat information
- D10 mission / progression / objective / end-state information

These D labels are planning candidates, not native truth categories. Do not classify solely from filenames or tokens.

## Fixed project/source inputs
- Repository: s10459020/generic_game_knowledge
- Branch for this delivery: handoff/arc-06
- AppID: 780310
- BuildID: 22623738
- Source anchor: 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- Reuse existing V01 source universe / archive indexes and previous native projections where sufficient.
- Reuse completed delivery evidence; especially do not re-run:
  - GGK-V01-G04-G06-COMPRESSED-ITEM-LIFECYCLE-R1
  - GGK-V01-G04-LIQUID-RESOURCE-RESOLUTION-R1
  - GGK-V01-G04-UNIT-LIFECYCLE-CROSS-SYSTEM-R1
  - GGK-V01-G04-UNIT-ENTITY-MODIFIER-R1
  - cancelled GGK-V01-G04-NUCLEAR-RESOLVER-AND-SHARD-LOOKUP-R1
- Library is formal management authority; GitHub is delivery/return transport.

## Existing V01 responsibilities supported
Use only existing formal tasks/checks as applicable:
- V01-01 / CK-V01-01 source-universe denominator and exclusions
- V01-02 / CK-V01-02 heterogeneous structure-family identification
- V01-03 / CK-V01-03 typed parent / exact-value preservation
- V01-04 / CK-V01-04 exact reference relationship identification
- V01-05 / CK-V01-05 independent source consumption
- V01-06 / CK-V01-06 bounded static knowledge
- V01-08 / CK-V01-08 bounded coverage/frontier adjudication
- V01-11 / CK-V01-11 reusable analysis-rule extraction
Do not close any Check.

## Stage A — broad frontier census
Using existing central-directory/source-universe indexes first, identify candidate native text/source families plausibly relevant to the five priority domains.
For each selected family report:
- exact source scope and denominator method
- archive/member occurrence count and unique member count
- content/grammar signature when available
- whether previously consumed by an existing GGK delivery
- unresolved/unknown remainder
Do not perform a whole-archive content scan. Directory/index enumeration is allowed; actual file reads must be bounded to selected text candidates.

## Stage B — representative unconsumed native samples
Choose at least one materially distinct, previously unconsumed text/native family for each domain when evidence supports such a family.
Prefer families that expose actual structure, rules, state, relationships, objectives, equipment, combat or world semantics.
If a domain cannot be supported by a qualified family from the accessible static source, return UNKNOWN with the evidence for why.

For each chosen family:
- preserve exact archive/member identity, parent/typed structure, relevant original tokens/values and context
- distinguish declarations from effective behavior
- retain duplicate/variant/version context
- do not infer semantics from field order, co-location or names alone

## Stage C — exact references and cross-domain relation candidates
Resolve explicit path-valued or identity-valued references within the selected bounded scope.
Return:
- exact source endpoint
- exact target candidates/occurrences
- qualification and ambiguity
- cross-domain relation candidate only when evidence supports it
No basename-only or token-only joins.

## Stage D — bounded knowledge/frontier projection
Produce a compact projection that separates:
- directly observed native facts
- supported static candidate meaning
- hypotheses
- unknowns
- missing but necessary context
- genuinely unobserved / inaccessible / out-of-scope
For each of the five domains, state what is now supported and what remains insufficient for broader game understanding.

## Stage E — independent validation
Use an independent static method where practical to verify denominators, identities, parent scope and selected references.
Include positive and negative controls.
Report actual failures/retries instead of silently repairing history.

## Constraints
- Read-only static research.
- No gameplay/runtime observation, modification, executable reverse engineering or binary inspection.
- No full archive extraction or raw original publication.
- Public GitHub return contains only legal, compact factual projections, locators, hashes and scripts necessary to verify the work.
- Unknown is preserved; no common-sense substitution.
- No new Goal/Task/Check/Target/Version/Review.
- No formal R3 Game admission or Check closure.
- Do not create a new framework/taxonomy from the five D labels.
- Stop deepening one family once its bounded question is answered; continue other independent stages.

## Return contract
Return under:
handoffs/V01/GGK-V01-G04-G06-BROAD-HIGH-PRIORITY-FRONTIER-R1/return/

Minimum:
- INDEX.json
- BROAD_FRONTIER.json
- INDEPENDENT_CHECK.json
- EXECUTION.json
- COLLABORATION.json
- READBACK.json

INDEX must include fixed request commit/blob, source binding, stage status, selected denominators, new-vs-reused evidence counts, major findings, unknowns and limits.

Before the first long operation publish and remotely read back START_ACK in the shared return index/status, then continue autonomously to a useful bounded result without waiting for ChatGPT.
