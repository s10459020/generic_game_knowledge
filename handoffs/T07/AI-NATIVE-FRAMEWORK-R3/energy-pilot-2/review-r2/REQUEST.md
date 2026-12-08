# T07-R3-REVIEW-R2 — R3 contribution correction and bounded admission evidence

Status: ready; execute when user requests GGK continuation. This is a follow-up to the returned independent review, not a new formal TWINMOD Task or Check. Preserve all prior fixed returns.

## Fixed inputs
- R3 official specification: `ggk/GGK-AI-Native-Framework-R3.md` at `c1cd060eb93df82ece8c44fdf17bb955f6ca5f19`, SHA-256 `4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183`.
- Candidate baseline: `handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/manifest.json` at `4595d79c55d0e4e897ba1fd0faf67d022040dfa7`.
- Actual Codex return: `handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/cross-ai-return/` at `a1f96bf1e4ec4d41f00c394fc07b4206c6426d27`. Read INDEX, REVIEW, CONTRIBUTION, VERIFICATION, EXECUTION and relevant implementation/observations. Do not rely on report PASS alone.
- Existing prior datasets and fixed evidence referenced by baseline.

## Goal
Resolve the remaining concrete semantic/contract issues so the receiving research AI can evaluate bounded native-declaration registry admission and actual incremental reuse. Do not rerun the entire earlier experiment.

1. Check actual instance identity: K00 and K03 share a member path and semanticId but differ in archive. Preserve common member path for grouping, use snapshot/variant-qualified identity for a native-reference object, and keep effective runtime identity unresolved. Check whether Source search hits in the baseline cross into Analyze instead of referencing native acquisition/locator results. Propose or build minimal versioned corrections without rewriting old datasets.
2. Review all 16 returned candidate records and their three new definitions against R3, including explicit roles, native contexts, quantity semantics, complete references and actual evidence. Fix invalid AssetRef revisions/selectors (in particular the returned verification/execution refs using a knowledge revision rather than a fixed Git commit) by referencing the existing fixed return where appropriate. Do not introduce circular self-pins; a later fixed manifest can index the new payload.
3. Distinguish admitting a bounded native-declaration definition from proving effective runtime behavior. Recommend which definitions/instances are adequate within their explicit native scope and which remain candidate or unknown, with evidence and counterexamples. No unilateral registry promotion.
4. Execute targeted checks against the corrected candidate, including distinct variant identity, Source independence, exact ref/selector resolution, immutable prior records and actual duplicate handling. Preserve prior test evidence and state any tests not run. Return a corrected R3 contribution with explicit priorRef/reason for revisions, verification and execution record; use fixed references or clearly pending publication refs, with no invented effective units or routes.

Return directory: `handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/review-r2/return/`. Do not overwrite the prior return. Use branch `handoff/arc-06`. No fresh local acquisition needed unless a genuine authorized evidence gap warrants it. No restricted original publication. Ordinary fixes may be made in this scope without waiting for an extra handoff. If genuinely blocked, return a scoped blocker and any valid partial results. Stop after this deliverable; do not rerun a completed delivery merely because ACTIVE still points to it.
