# GGK T02 R1-S1 — CK005 / CK006 / CK007 supplement

Task: GGK T02 R1-S1
Collaboration: GGK-COLLAB-20261205-R2
Main preflight: 0bb8fbe8c01dd6427da16285560b7660558b633b
AGENTS blob: 61f866ac0432fe0fabed6ea0b3c13b3adc0b6595
ACTIVE R25 blob: 357025ffa176e1fb6c362fb2880036f6e4dcc0cc
REQUEST: 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1 / a5f6d9d964c1479f1c5930dcca9d19899b27f4fa
REVIEW: 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1 / d85684cd446d02f4fb637dbafb5f6c8f73bc64b9
Work start: 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1
Reused R1: a71ef37cbaad3e0ab0dd077be993b44489dd24ef
Allowed return path: handoffs/T01-T02/return/R1-S1/

## CK005 — PASS_LOCAL

The fixed R1 locator and occurrence were reused without re-selection:
00_win_data.zip::gui/hud/action_menu.gui, occurrence 1.

The bounded native structure query consumed the complete selected entry and retained, in local execution, the native block/property order, parent depth, repeated keys, literal-value lengths and value digests, and bounded context. Public evidence intentionally omits literal values and private source text.

Observed structural result:

- 53,886 bytes; UTF-8; 2,959 physical lines (the earlier R1 newline-plus-one convention reports 2,960).
- 495 balanced native block pairs; 977 property records; no unclosed braces.
- 1 root block at line 1 and ordered nested context beginning root -> navigation -> edges -> down -> Pair_String_String; first 24 block boundaries and depths are in STRUCTURE_INDEX.json.
- Type/key counts, depth histogram, block-order digest and property-order digest are recorded. Repeated keys are retained in the local record and aggregate counts are public.
- No AST, GUI semantic interpretation, runtime behavior, inheritance, or game-value claim was made.

## CK006 — PASS_LOCAL

The query consumer used ZipFile.open. The independent verifier used a separate ZipFile.read path and independently rebuilt the structure summary before comparison. All checked fields matched:

locator, occurrence, byte length, SHA-256, UTF-8 decoding, physical line count, balanced structure, block count, property count, block-type counts, property-key counts, block order, property order, first bounded block context, and depth histogram.

Both methods returned 53,886 bytes and SHA-256 51b71e78f56f364ce5958b47cc328e59306983b5c69f46b046e4eb947a1deef0. Bytes were equal. The independent run reported all_checked=true.

Literal values were checked locally by length and per-value digest but are not published. This is the lawful minimum public evidence boundary, not a claim that the public repository contains the original content.

## CK007 — PASS_LOCAL / RESEARCH-ENDPOINT LIMITED

A local available Python consumer autonomously read and queried the selected native entry, then passed the result to a separate direct verifier. Concrete input, output, structure summary and rerun program are preserved in this return.

The research endpoint can independently rerun the verifier only in the same authorized local-source environment. The public return does not carry original source text or literal values. Therefore local content consumption is demonstrated; public cross-endpoint original-content consumption is not claimed.

## Execution and stop

Actual operations: re-fetch R25 authorities; reuse R1 locator and source; stream-read the entry; direct-read the same entry; parse native block/property boundaries without executing embedded content; compare independent summaries; serialize safe evidence; submit and read back.

Tools: Python 3, zipfile, hashlib, regex/collections; GitHub connector. Human operations 0; gameplay/observation 0; game mutation 0; installation/tool changes 0.

No CK001 re-run, full enumeration, authorization re-research, new sample, CK002/003/004/008, T03/T04, or semantic research was performed. Stop after CK005/006/007 supplement.
