# ARC-06-R02 supplement-R2 / minimal experiment v1

Task: ARC-06-R02. Collaboration: GGK-COLLAB-20261205-R2.
Preflight main: b32959d08c28aa7ab52b8ee7682de4196cf56abd.
AGENTS blob: 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f.
ACTIVE R09 blob: c51eb814fcdf61549c76aec27eb0c98cb56868ce.
REQUEST-R02-S2: 37c9bad34971e93f301fcc3613b48e2fe8134694 / blob 078c98928de5556bd32221cbb8ecc604c997cb75.
Work start: 37c9bad34971e93f301fcc3613b48e2fe8134694.
Fixed material blob: 5c9127fdad4861c1c9d26a87ccd39c7b0c8c9051; SHA256 fe7749e5a806efbd3850fb3720c104b8c6a77268c50c246f4b0d9e70b756fc2a.

## Gate results

G1 PASS. The fixed material SHA matched. The first probe attempt exited 1 on an unexpected UTF-8 BOM parse issue; that failure is retained in the sidecar. The corrected same-entrypoint rerun exited 0, stdout was captured directly, and the raw output hash/exit/stderr are recorded. No observation was hand-written as the probe output.

G2 PASS. The same synthetic probe executed F01-F12. Its generated JSON was compared byte/structure-wise by the supplied acceptance gate against the fixed independent expected cases and a claimed copy. Gate: version=true, output=true, cases=true, failures=true, hash_kind=true, scope=SYNTHETIC_ONLY. Gate self-test: 8/8.

G3 PASS_WITH_UNKNOWN. Direct local original-entry checks covered T01-T09. T01-T07 and T09 passed; T08 is UNKNOWN because static original fields do not establish runtime placement or production period. No game launch, update, save mutation, original-content publication, second source, or archive occurred.

## Stop-condition handling

G2 passed, so G3 was allowed. G3 had a usable local original and independent arithmetic, so it was not blocked. T08 remains UNKNOWN exactly as required; no completion claim is made for runtime behavior or formal research acceptance.
