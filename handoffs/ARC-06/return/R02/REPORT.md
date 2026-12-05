# ARC-06-R02 supplement-R1 Return

- task: ARC-06-R02; revision: supplement-R1
- collaboration_version: GGK-COLLAB-20261205-R2
- preflight_main_commit: f429fd92653baef171e4b4e3aacc987496a12cdf
- AGENTS_blob: 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f
- ACTIVE_blob: 11a4cae0ac51f80155ff52226ace8dbed20375c6
- request_commit: f03b96987ae7b39cd7c21dfb5c00a645f5ec7a1d
- review_commit/work_start_commit: a0aa8b6d052db0c831cb4410a9e5ac0ebae26308

This is only the fixed REVIEW-R02 supplement. The probe now parses manifest and package list, enumerates and fingerprints 13 scoped entries, structurally parses fields, counts research references, and computes a duplicate-field resolution matrix from actual entry text. The observation was produced read-only from the installed build.

Actual execution: AppID 780310, BuildID 22623738; manifest PASS; package-list PASS; 13/13 entries read and hashed; 12 entities plus research structurally parsed; research references PASS; carbonium/steel/storage duplicate matrix PASS; independent arithmetic PASS (10 assertions).

L01 PASS for this supplement: command, program, generated observation and failures are supplied. L02 PASS for bounded static cases with fixed before/after states and negative/unknown cases. L03 PASS for direct scoped locations and independent arithmetic. Current files contain no private absolute paths, original content, secrets or archives. No game launch or save mutation was performed. Formal research acceptance remains pending.
