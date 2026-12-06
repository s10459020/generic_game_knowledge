# GGK T01/T02 R1 — CK001 / CK005 / CK006 / CK007

Task: GGK T01/T02 R1
Collaboration: GGK-COLLAB-20261205-R2
Main preflight: 71f7e17c6f997d7879b09993621cabac101abf54
AGENTS blob: 61f866ac0432fe0fabed6ea0b3c13b3adc0b6595
ACTIVE R24 blob: 552aa90315159267191b2009dc823d7279a276fb
REQUEST: 8d0a69903a81108f46899fb9a295dadf4d2e15d6 / 42aa3f6c727838627ef2ba882f042758ce580358
Work start: 8d0a69903a81108f46899fb9a295dadf4d2e15d6
Allowed return path: handoffs/T01-T02/return/R1/

## Scope

Only CK001, CK005, CK006 and CK007 were executed. Existing SRC-PREP-R1 metadata was reused; no full rescan, authorization research, CK002/003/004/008, T03/T04, semantic game interpretation, gameplay, or GGK implementation was performed.

## CK001 — PASS, bounded local gate

- Read-only local source root exists and is accessible; packs exists.
- AppID 780310 and BuildID 22623738 were read from the local manifest.
- Manifest SHA-256: 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37.
- Existing package-list SHA-256: c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d.
- Preservation: original source remained outside the public repository and was not modified; only bounded metadata/structural evidence was prepared for GitHub.
- Consumer path: the generic query runner in QUERY_R1.py successfully selected and read a local native member. No manual operation, game launch, update, save, config change, or mod change occurred.

## CK005 — PASS locally, bounded

Actual query: extension .gui and path containing hud, over the existing ZIP source set. Candidate set: 97 members. Selection was autonomous and lexicographic after enumeration, not a preselected answer:
00_win_data.zip::gui/hud/action_menu.gui

Observed read result: 53,886 bytes, UTF-8 decode succeeded, 2,960 lines, 495 opening and 495 closing braces, one occurrence. The result is a structural observation only; braces were not promoted to an AST and no GUI/game semantics were inferred.

## CK006 — PASS locally, direct independent comparison

The query consumer used a ZIP entry stream. A separate direct verifier used ZipFile.read on the same locator. Both returned:

- bytes: 53,886
- SHA-256: 51b71e78f56f364ce5958b47cc328e59306983b5c69f46b046e4eb947a1deef0
- brace counts: 495 / 495
- encoding: UTF-8

The comparison covered locator, occurrence, byte length, digest, encoding and bounded structural counts. No raw source text is included. No claim is made about semantic fields, inheritance, runtime behavior, or effective game values.

## CK007 — PARTIAL

The local available consumer executed autonomously and consumed the selected native entry, producing the bounded record in RESULT.json. This proves the local consumer path for this slice. The public repository contains only the evidence record and rerunnable safe query program; it does not provide the original game content to an independent research endpoint. Therefore complete research-side content consumption is not claimed.

## Execution and limits

Tools: PowerShell 7.7.0, .NET 11.0.0 / System.IO.Compression.FileSystem, Python 3 with zipfile and hashlib, GitHub connector.

Actual operations: remote main/branch/AGENTS/ACTIVE/REQUEST re-fetch; local manifest/package-list read; bounded candidate enumeration; selected ZIP entry read; independent direct read; result serialization; GitHub blob/tree/commit/fast-forward update; post-submit ref, diff, file and JSON readback.

Human operations: 0. Gameplay/behavior observation: 0. Game mutation: 0. Original content publication: 0.

Stop reason: CK001 gate succeeded, CK005 and CK006 completed locally, CK007 remains partial at the research-endpoint boundary. Stop without expanding scope.
