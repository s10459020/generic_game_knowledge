# T20 TECH-PROVIDER-R19 collaboration record

- Primary execution: Codex, user-triggered continuation of the current `handoffs/ACTIVE.md` delivery.
- Authority read-set: latest `main` AGENTS/ACTIVE, fixed R19 REQUEST, fixed R3 manifest, T21 technology coverage/new-consumption records, and the R18 receiver review.
- Local source method: read-only extraction from the three selected native `research_tree.rt` zip members; observations carry target-specific archive/member/line/block evidence, while compact variant-scoped locator/acquisition records retain all exact target scopes without generic duplication; no original members are returned.
- Independent program: `tools/r19_independent.py` rederived target rows and exact line scopes from the original zip members in a separate process. Result: 45/45 equality, all five targets in each of 00/03/04.
- Independent AI review: delegated to a separate AI agent to inspect the saved candidate, native members and dependency evidence without editing candidate files. It returned `pass: true`; the review is saved as `AI_REVIEW.json` (SHA-256 `0b217a53c3508be57d25eb528e5566a3c4801333e7dfe065f22b38e9ca5f95c6`).
- Consumer: `tools/r19_consumer.py` reads `CONTRIBUTION.json` observation records and their exact `usedKnowledgeRefs`; it does not read `SEARCH_RESULTS.json`, use a candidate id as an answer, or rely on a fixed row position.
- Dependency test: `tools/r19_mutation.py` withdraws one decisive 04 base `gas_extractor` observation. Only the `gas_extractor` base-provider answer becomes unknown; other target answers remain invariant.
- Repair note: the first independent run failed because the extraction regex allowed a preceding blank line into the `ResearchNode` match. The code was repaired, rerun, and the failed and passing outputs are retained in the execution log.
- Collaboration limits: candidate-only, static declarations, no effective semantic acceptance or canonical promotion.
