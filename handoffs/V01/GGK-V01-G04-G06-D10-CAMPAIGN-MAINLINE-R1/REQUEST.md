# GGK-V01-G04-G06-D10-CAMPAIGN-MAINLINE-R1

## Authority and objective
User-authorized GGK V01 D10 research under the 2026-12-15 P05 baseline.
Primary goals: G04 game knowledge + G06 information boundary.
Existing V01 Task/Check graph remains unchanged.

Trace the exact static campaign-level control structure behind:
- packs/02_win_data.zip :: campaigns/story/story.campaign
- CampaignDef field line 7: script = logic/campaigns/story/default.logic

The immediate objective is to acquire and qualify the target `logic/campaigns/story/default.logic`, reconstruct its bounded graph/typed structure and explicit references, and determine what can actually be supported about mainline campaign progression, mission selection/activation, and terminal/end-state candidates.

## Fixed evidence already established
- AppID 780310
- BuildID 22623738
- Source anchor 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- story.campaign occurrence:
  - archive: packs/02_win_data.zip
  - member: campaigns/story/story.campaign
  - occurrenceIndex: 1
  - occurrenceCount: 1
  - bytes: 789
  - sha256: 58accc68aa6b1b207c24f6a531aa1f2d2b1ce0bc7a13594b37ceab3846e78a04
  - parent: CampaignDef lines 1-35
  - direct field: line 7 script = logic/campaigns/story/default.logic
- Existing Coverage Guidance demand `demand:6d71ac18f5d7eb709a30` requires all eligible target occurrences, actual field/parent context, scope/version and loader-unknown preservation.
- Existing selected family reports 3 members but only 1 returned projection; remaining candidate identities are unknown and must not be guessed.
- Existing D10 receiver model: /ggk/GGK-V01-G04-G06-D10-MISSION-ENDSTATE-MODEL-R1.json
- Existing acid_scout evidence proves only a local mission graph operand `mission_result=win`; it does NOT prove campaign victory, Rift/Mega Rift Station activation, or postgame state.
- Do not restart completed/cancelled deliveries. This delivery supersedes the not-started broad frontier delivery for current ACTIVE focus; the broad delivery remains deferred, not cancelled.

## Stage A — exact target denominator
Using existing archive central-directory/source-universe indexes:
1. Enumerate every eligible occurrence of the exact member path:
   `logic/campaigns/story/default.logic`
   across all authorized installed data packs.
2. Report archive, member, occurrence index/count, bytes, SHA-256/CRC if available, and duplicate/variant relationships.
3. If the exact target is absent from all eligible containers, return a qualified negative result and stop semantic reconstruction.
4. Do not substitute same-basename or nearby `.logic` files.

## Stage B — bounded structural projection
For every eligible target occurrence:
- identify encoding/grammar family
- parse typed blocks/nodes, exact IDs, direct fields, parent spans, and explicit graph connections/references
- preserve exact original tokens/values needed for the projection
- report malformed/unknown/unparsed residuals separately
- distinguish duplicate-identical vs variant-different occurrences

Do not publish the raw full original body.

## Stage C — mainline reference graph
From only explicit fields/connections in the target:
- enumerate referenced mission/logic/script/objective/campaign resources
- resolve exact path-valued targets across eligible authorized containers
- preserve ambiguity and multiple occurrences
- classify edges only as declared/static candidates unless stronger static evidence exists
- do not infer order from file order, names, proximity or common game knowledge

Produce a graph projection with at minimum:
- node identity
- source occurrence
- node type/parent
- explicit outgoing/incoming edges
- referenced target identity
- qualification
- unresolved endpoint reason

## Stage D — campaign progression and terminal candidates
Determine which of the following are statically supported, unsupported, or unknown:
1. campaign initialization/start node(s)
2. mission selection/activation nodes or explicit mission references
3. branching/condition nodes and exact operands
4. explicit objective/event transitions at campaign level
5. explicit references to Rift Station / Mega Rift Station or related endgame mission resources
6. terminal/end-state nodes, mission/campaign result operands, or postgame/stay/leave candidates
7. relation, if any, between campaign-level nodes and previously studied acid_scout mission-level terminal evidence

Important:
- local mission `mission_result=win` is not campaign victory unless an explicit static bridge proves it.
- voice-over/media file names are not game-state proof.
- engine/runtime behavior remains UNKNOWN unless directly represented in authorized static source.

## Stage E — selected family completion
The existing V01 selected campaign/selection family reported 3 selected members but returned only story.campaign.
Using the same fixed source universe and selection basis if recoverable:
- identify the remaining two candidate member identities without guessing
- return bounded original structural projections for them if authorized and materially relevant
- if the selection algorithm/context cannot recover their identities, state that explicitly and preserve the family-completion gap

## Stage F — independent validation
Independently verify:
- exact target occurrence denominator
- duplicate/variant identity
- node/parent spans
- explicit graph edge counts
- exact path target resolution
- terminal candidate classification

Include positive and negative controls and actual retries/failures.

## Constraints
- Read-only static research only.
- No gameplay/runtime observation or game modification.
- No executable reverse engineering or binary inspection.
- No whole-archive content scan; central-directory/index enumeration is allowed.
- No raw full original publication.
- Unknown remains unknown; no filename/common-sense semantic substitution.
- No new Goal/Task/Check/Target/Version/Review.
- No formal R3 Game admission or Check closure.

## Existing V01 responsibilities supported
As applicable only:
- V01-01 / CK-V01-01
- V01-02 / CK-V01-02
- V01-03 / CK-V01-03
- V01-04 / CK-V01-04
- V01-06 / CK-V01-06
- V01-07 / CK-V01-07
- V01-08 / CK-V01-08
- V01-11 / CK-V01-11
Do not close any Check.

## Return contract
Return under:
handoffs/V01/GGK-V01-G04-G06-D10-CAMPAIGN-MAINLINE-R1/return/

Minimum:
- INDEX.json
- CAMPAIGN_MAINLINE.json
- TARGET_DENOMINATOR.json
- INDEPENDENT_CHECK.json
- EXECUTION.json
- COLLABORATION.json
- READBACK.json

INDEX must pin request commit/blob, source binding, exact target denominator, stage status, major supported findings, unknowns, limits, and artifact hashes.

Before the first long operation publish and remotely read back START_ACK in the shared return index/status, then continue autonomously to a useful bounded result without waiting for ChatGPT.
