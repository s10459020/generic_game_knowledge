# OP04B execution record

Remote authority was read at main HEAD `be0236847e9fe9b455e5089a76a005157574a3b3`; the fixed OP04B request was read at commit `2ceb27151df412c5176f3d662db7a81105f8b1c9`. The selected branch was `handoff/arc-06` at that base before execution.

## Actual operations

1. Fetched the 15 fixed asset commits plus the manifest/index commits from GitHub into an isolated local Git repository. No synthetic commit or original game file was created.
2. Ran the fixed `test_sync.py`: `1/1` passed.
3. Created a new workspace with `workspace_r2.py init`.
4. Ran fixed `manifest_sync.py ... sync`: `inserted=231`, `supported=231`, `active=234`, `datasets=75`.
5. Ran the same sync again: `inserted=0`; status showed `history=231`, `candidates=0`.
6. In separate Python CLI processes, queried a selected supported declaration and a new unknown demand; both results were persisted in the workspace.
7. Resolved exact `scope/id/revision` for `riftbreaker:source:definition @ rb-r3-energy-pilot-1`; it was located in a `candidate` dataset and explicitly not treated as active truth.
8. Ran a corrupted-blob sync attempt. It was rejected with `fixed asset blob mismatch`; workspace bytes remained unchanged.

Raw stdout and error evidence are in `RAW_RUN/`. The full local workspace is not published and can be rebuilt from the fixed inputs.

## Re-run

Use the fixed scripts and inputs from the indexed commits, fetch the actual Git objects, create a fresh workspace, run the sync, then run the two query commands and the exact resolver. Do not use the raw outputs as a substitute for executing the commands.

