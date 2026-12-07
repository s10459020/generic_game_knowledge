# T11 STATIC-01-R2 fixed acceptance result

Task: T11 STATIC-01-R2 — bounded real-source acceptance
Status: FAIL / partial evidence; no candidate modification
Main fixed-source commit: fc63c91ea8680b443bc93133727a25a7ddac53dd
AGENTS blob: 73d09676322cbaf323e52b8f9a26255cb2d5d6d6
ACTIVE blob: 2b1109c7b56cc0ece0fd2d6f59c9900e463203cb
REQUEST blob: e2d93775b77cd805858bbbdca613bd8d443b5992
Fixed candidate: handoffs/T08/STATIC-01/R2/STATIC_WIKI.py, blob 93b0840affe45092f7973bc1e4d390ec0d04d0e3
Fixed verifier: handoffs/T08/STATIC-01/R2/VERIFY_STATIC01.py, blob a939e5b4c4dd1f2e4af43faa047d056897c2132e
Fixed independent reader: handoffs/T08/STATIC-01/R2/INDEPENDENT_EXPECTED.ps1, blob cae76432fd3bff8ec5e9f9733c2e24ec9461999e
Work branch: handoff/arc-06
Work start: db12b14c876dbadffae63f014b3baebffc33849f
Allowed return path: handoffs/T11/return/STATIC-01-R2/

## Exact execution

The fixed files were fetched from the main commit into a temporary execution directory. No candidate source, game original or branch program was modified.

1. `pwsh -NoProfile -File ./INDEPENDENT_EXPECTED.ps1 -GameRoot GAME_ROOT | Set-Content -Encoding utf8 INDEPENDENT_RAW.json`
   - exit code: 0
   - output: preserved as `INDEPENDENT_RAW.json`
   - raw JSON bytes: 2,877
   - raw JSON SHA-256: `b57e3eb5a9c1ce3d17ef0f56cd4fe4968fbe97ec9efac306ecd33147d2145d85`
2. `python ./VERIFY_STATIC01.py --game-root GAME_ROOT --expected ./INDEPENDENT_RAW.json`
   - exit code: 1
   - output: preserved as `VERIFIED.json`
   - verified JSON bytes: 20,758
   - verified JSON SHA-256: `0d74699eba641f16634625261146c0a73c44c9db0b8c240fbf89975444a1056b`

Environment: Python 3.10.7, PowerShell 7.7.0, .NET 11.0.0. GAME_ROOT was the existing authorized local installation; its private path is not published.

## Independent source observation

The first command independently read AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`, and both requested members from `00_win_data.zip`.

- P `entities/buildings/energy/plant_biomass_powerplant.ent`, occurrence 1, central index 58520, 8169 bytes, SHA-256 `a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`.
- K `entities/buildings/resources/carbonium_factory.ent`, occurrence 1, central index 63524, 9056 bytes, SHA-256 `d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`.

The independent raw JSON is retained without conversion to the legacy expected shape; resources remain an ordered array.

## Fixed verifier result

- P: actual candidate status `ok`; 31 verifier checks passed and 0 failed, including contract version, source revision, member locator, digest, identity tokens, four block ranges, time, qualification, script, direct resource sequence, effective unknown, wrong revision and invalid occurrence.
- K: candidate returned `error` with the fixed diagnostic `expected one primary EntityBlueprint and one BuildingDesc block`; 2 checks passed and 3 failed. The K verification did not produce a candidate native comparison because the fixed candidate stopped at this diagnostic.
- Overall fixed verifier status: `fail`, exit 1.

This is an actual fixed-acceptance failure, not converted to PASS and not repaired in this task. `INDEPENDENT_RAW.json` and the complete fixed `VERIFIED.json` are the authoritative evidence files in this return.

## Boundary and stop

No candidate program was edited, patched, replaced, or rerun through an alternative implementation. No game original was modified, no gameplay or behavior observation occurred, and no semantic/effective game rule was inferred. The synthetic controls were not rerun because R2 fixed execution requires the independent real-source command followed by the fixed verifier. Stop with the concrete K diagnostic for research-side disposition.

