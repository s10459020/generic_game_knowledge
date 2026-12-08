# GGK R2 — fixed manifest access and continuation
2026-12-08. Read-only integration of existing accepted GGK AI-Native R3 knowledge, not a new admission or canonical schema. Preserve original R2 and manifest.

## Fixed assets and actual evidence
- manifest-access.json @ 9cc4183fbeeeb22e1c18b58cdb135c77cc26dbeb blob 6ae20e6038f3f70a0d4d4299e83f403580e99598: connector independently fetched all 15 dataset assets by fixed commit, verified their Git blob identity, resolved all 75 dataset selectors (two explicit legacy composites), checked declared record counts. 597 record occurrences across datasets, 234 active records including 231 ok/supported, 2 observed historical source searches, 1 candidate app question. 8 definitions + 93 Game instances. 2448 reference occurrences from active records' content/inputs resolve in declared datasets, including 1085 references to non-active records; no unresolved or conflicting exact refs in that scope. Does not mean every external AssetRef has been independently reread or that candidate facts are true.
- continuation.json @ e1000ca7f84b3a4fd1763cd017eb138cf7482252 blob 53f6e6af1d39bf7ab1cb48151df9f7448aa39a83: actual connector-side use of four qualified records, two open demands.
- continuation-r2.json @ 706068775ff75003be043da2a31a08b53d5f3bba blob 70928cf5a180bda9d6a0db2aa13f3f958a46e421: separate tool invocation recovered the fixed access reference and prior goal/results/demands, fetched three additional qualified records from two assets, preserved prior work. Same ChatGPT turn, not independent AI/new chat.
- manifest_sync.py @ 5f55ef867718d914b3b42d273e410c42a86fadd3 blob 079f05a23d7b5328f54fcea7b1b00680cb6f31f2 SHA256 d2e35ac48358527c95e8962c51fc64ad9f6180ec46d21bf1baca10797c1c702f.
- test_sync.py @ 7683fb1a9cab474ac5530ed29d74ce5e5c562fac blob 0bc48b1cb0782dc2ecaa15a9adafd139b099f6ba SHA256 2bd4bbf3934a90af6157857270466493166a1a3b46de940836ed56df589f51f3. Actual local test: test_real_subset_roundtrip_and_conflict PASS, 1 test in 0.971s; real two-record historical subset in synthetic local Git/manifest fixture. Initial import 2, repeat 0, exact record resolution, separate Python CLI query P00 steel 20, persisted question, K00 carbonium 50, invalid blob rejected without workspace mutation, wrong revision unknown. Exact local tested source/test blobs confirmed equal to saved GitHub files.
- Full local sync of 231 supported records NOT executed: current local environment cannot resolve api.github.com and has no fixed repository object store. The full connector-side asset/selector/reference check is real but not the same as executing the full Python sync. No actual new native root or new game accessed.

## Use
In a lawful local repository checkout containing these fixed Git objects, use Python 3.9+ and Git. Run from this directory:
```
python test_sync.py
python ../receiver-r2/workspace_r2.py <new-workspace> init riftbreaker "Continue existing knowledge"
python manifest_sync.py <repo-root> <new-workspace> sync
python ../receiver-r2/workspace_r2.py <new-workspace> query riftbreaker:property:default-build-entry-projection:K02 carbonium
python ../receiver-r2/workspace_r2.py <new-workspace> status
```
Use existing R2 workspace if compatible; no init overwrite. Sync validates all pinned dataset files and selectors before committing; stores existing supported records only, all other dataset locators remain available via fixed manifest and resolve (scope, id, revision). It retains the original R2 workspace, rejects conflicts/different manifest without explicit migration. A complete run should report supported 231, active 234, datasets 75; repeated sync should insert 0. Do not treat these expected counts as actual full-run evidence until measured. CLI query remains exact ID/field based, not autonomous semantic inference. New AI should first read this entry and the latest continuation record, not reconstruct from the original chat. Source operations use only actually bound lawful roots. No automatic network access, no new admission, no disclosure of private paths or restricted originals.
