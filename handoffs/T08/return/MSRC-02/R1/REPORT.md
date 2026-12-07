# MSRC-02 R1 — multi-source knowledge engineering

Status: PASS. Fixed delivery `47f44ca0ca3a3fe0f4c270bfd092511d02ca94e9`; implementation base `9bc6d75dbfe19b3f0e1a066b1ad7272de9589573`; return path `handoffs/T08/return/MSRC-02/R1/`.

## Implemented seam

The returned `ENGINE.py` implements four bounded domains:

- SA reads exactly the three authorized native members and verifies AppID, BuildID, manifest hash, central index, byte count, and SHA-256. It does not extract the pack or perform a broad search.
- AG parses the acquired bytes into every `EntityBlueprint` root, preserves root order and line bounds, creates definition occurrences, native observations, claims, bounded-unlisted evidence, and rule references.
- GA builds a versioned serializable Knowledge View with acquisition/analysis lineage, five definition occurrences, three candidate groups, claims, adjudications, unknowns, and replay/integrity checks. K main, K shard, and P remain separate.
- App consumes only the frozen view. Query, Compare, Verify, Explain, explicit locator-plus-root resolution, native agreement/difference, and effective unknown are implemented without opening a ZIP or calling Analyze.

No fixed K/P answer branch is used. Candidate alignment is an explicit native-name rule and remains qualified as `unclaimed` runtime identity. Effective configuration/payment, precedence, units, and game semantics remain unknown.

## M01–M11 acceptance

`MSRC02_TEST.py` executed all eleven tests successfully:

| ID | Actual result |
|---|---|
| M01 | PASS — three real acquisitions match fixed locator/index/size/hash expectations |
| M02 | PASS — K00/K03/P00 produce 2/2/1 roots; five unique definition occurrences |
| M03 | PASS — K main, K shard, and P are three separate candidate groups |
| M04 | PASS — native C/time/require/script/steel tokens and bounded quicksand evidence retained |
| M05 | PASS — K C50 is two-source `observed_agreement`; P C100 is `observed`; effective modes are unknown |
| M06 | PASS — actual Query/Compare/Verify/Explain while Source, Analyze, and ZIP access were patched to fail |
| M07 | PASS — actual wrong BuildID/member calls reject; actual effective request returns unknown |
| M08 | PASS — synthetic changed token, same bytes/different position, short-name/full-name split, same-locator hash mismatch, context split, and missing field cases |
| M09 | PASS — tampered/missing references, cross-revision, duplicate replay, trace, and pollution checks |
| M10 | PASS — existing FACT-02-FW regression: 10 tests; existing FACT-02 R1 regression: 10 tests |
| M11 | PASS — serializable/rebuildable view, public acquisition projection, four-domain artifacts, raw outputs, and limits |

Real application results include: K candidate-group carbonium `observed_agreement` with two claims; P carbonium `observed`; K00/K03 carbonium `equal` as bounded native tokens; P/K carbonium `greater` as bounded native tokens only; K group C50 `supported`; C80 `contradicted`; K03 quicksand token `"0"`; K00 quicksand bounded unknown; effective configuration/payment unknown.

## Public boundary

The returned JSON contains locators, fingerprints, native tokens, structural positions, claims, candidate/adjudication evidence, and traces. It contains no complete native entry or native byte payload. Complete local capture/source material was not submitted to the public repository. No gameplay, Lua execution, runtime observation, game modification, or full extraction was performed.
