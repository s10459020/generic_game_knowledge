# GGK T02 C1-R2 result

Task: T02 C1-R2
Main commit: 154929f484333e83c47658c7e23f42e8b66e755d
AGENTS blob: 6302960ba5afe817335c876122d8a08924ee2c29
ACTIVE blob: 3c73c1cda311d4555c28aa692207a013fbde4110
REQUEST-R2: 80245a3b8ee5db6d7e480f1fdc25f79772d5bba3
Work branch: handoff/arc-06
Work start: 377d858100f513a8b88f3f20f7dff3ac86ab5878
Allowed return path: handoffs/T01-T02/return/C1-R2/

## Fixed inputs

Fetched from the same main commit without modification:

- read_native.py: 84309926e8f59396b919c4c8ea220001438fdd1c
- consume_bundle.py: bda246b09aff473b733e6f3693ec23468f0fcd08
- run_bundle.py: c2186335b8e03537ec1704eb923846026dbb2b58
- verify_native.py: 3e5275cc29e6a81c74c4f28da33f0f7b7f2146d0
- request-riftbreaker-candidate.json: b9802f41b960f53f15c6578706fbb60aec4c5732
- synthetic ZIP64 test: 3889dead23fc83b14017eb971fd847e809b713eb
- supplied synthetic result: 6f3f48cc4a0c12769f812d29fd7c64ffa53c9e93, 14/14 passed; not rerun per REQUEST-R2

## Real execution

Command, with private paths redacted:

python run_bundle.py --game-root GAME_ROOT --repo-root REPO_ROOT --private-dir PRIVATE_DIR --run-id T02-C1-R2 --request request-riftbreaker-candidate.json

Observed result:

- exit code: 2
- stopped stage: first_freeze
- stdout JSON: {"status":"rejected","code":"ZIP64_EOCD_MISMATCH","details":{"disk":0,"cd_disk":0,"n_disk":2092,"n":2092,"size":7287656,"off":4294967295}}
- stderr: empty
- exchange.zip: not created
- failure.json and request.json preserved in the external private run directory

Per REQUEST-R2, consume_bundle.py was not run because the runner did not create exchange.zip.

## Independent read-only diagnosis

No fixed program was changed. A separate standard-library diagnostic inspected ZIP metadata only:

- archive size: 7,793,598,234 bytes
- EOCD offset: 7,793,598,212
- ZIP64 locator present at the expected tail position
- ZIP64 EOCD record present
- legacy EOCD: n_disk=2092, n=2092, size=7,287,656, offset=0xffffffff
- ZIP64 EOCD: n_disk=67628, n=67628, size=7,287,656, offset=7,786,310,480
- Python zipfile independently reports central-directory start 7,786,310,480 and 67,628 members
- target member occurrence remains 1

The fixed verifier therefore reaches ZIP64 handling but rejects the real archive at its legacy/ZIP64 count comparison. This is the observed compatibility boundary; no conclusion beyond that diagnostic is asserted.

The existing R1 fixed reader result remains valid and was reused as instructed; no new search, enumeration, authorization work, or reader rerun was performed.

## Status and limits

- C1-R2 compatibility execution: PARTIAL/BLOCKED at fixed first_freeze.
- Real exchange package: not produced.
- Consumer: not executed by the conditional rule.
- CK005/CK006/CK007: not promoted; the R2 bundle contract did not complete.
- Original source remains private/local; no full member, base64, private path, or full execution log was published.
- Human operations 0; gameplay/behavior observation 0; game mutation 0; tool installation 0.

Stop at the first real fixed-program incompatibility. No verifier patch, substitute parser, request change, or scope expansion was performed.
