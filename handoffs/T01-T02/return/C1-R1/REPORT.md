# GGK T02 C1-R1 result

Task: T02 C1-R1
Main AGENTS: bf57dc8e4a292ddea60c6b3f9ad524fdeafcd6ea
AGENTS blob: 6302960ba5afe817335c876122d8a08924ee2c29
ACTIVE blob: 7fb04851a1fb27f5c19fb3260488df384ce4a06c
Fixed REQUEST: handoffs/T01-T02/C1/REQUEST.md
REQUEST blob: c2007bf5d2538ba41b47eca9d38fd1040a77adcb
Work branch: handoff/arc-06
Work start: 36022716a5a74fafa9bccc941e2acb5e98fba0cf
Allowed return path: handoffs/T01-T02/return/C1-R1/

## Fixed inputs

The four main C1 programs were fetched without modification:

- read_native.py: 84309926e8f59396b919c4c8ea220001438fdd1c
- consume_bundle.py: bda246b09aff473b733e6f3693ec23468f0fcd08
- run_bundle.py: c2186335b8e03537ec1704eb923846026dbb2b58
- verify_native.py: 50cc21f3420a7b758fb056617d2a10b690660d0b
- request-riftbreaker-candidate.json: b9802f41b960f53f15c6578706fbb60aec4c5732

No program was edited.

## Actual execution

Fixed command 1, with private paths redacted:

python run_bundle.py --game-root GAME_ROOT --repo-root REPO_ROOT --private-dir PRIVATE_DIR --run-id T02-C1-R1 --request REQUEST_JSON

- exit: 2
- stopped stage: first_freeze
- stdout result: status=rejected, code=UNSUPPORTED_ZIP_VARIANT
- stderr: empty
- exchange.zip: not created
- failure.json and request.json were preserved in the external private run directory

Fixed command 2:

python consume_bundle.py --bundle PRIVATE_RUN/exchange.zip --private-dir PRIVATE_CONSUMER --start 0 --end 4096

- exit: 2
- result: PACKAGE_OR_READ_ERROR
- reason: exchange.zip did not exist after the fixed runner stopped

The fixed failure is from verify_native.py's independent ZIP reader. The source archive's ZIP variant is unsupported by that verifier; no verifier, runner, request, archive or game file was changed or bypassed.

## Successful local partial

The unmodified fixed read_native.py was run directly with the same request:

- exit: 0
- artifact: private-only native.json
- locator: 00_win_data.zip::gui/hud/action_menu.gui
- occurrence: 1; matching occurrences: 1; central index: 17518
- size: 53886
- SHA-256: 51b71e78f56f364ce5958b47cc328e59306983b5c69f46b046e4eb947a1deef0
- encoding: utf-8; complete_member: true; semantic_status: unparsed
- bytes query: [0, 4096] observed
- literal navigation: one hit [19,29), context [0,285)
- literal gui_path: two hits [2352,2360) and [2686,2694), contexts [2096,2616) and [2430,2950)

The complete native.json, including raw/base64 content, remains in the external authorized private run directory and is not in this public repository.

## Check status and limits

- CK005: PARTIAL. Fixed reader located and read the complete member and literal queries, but C1's required fixed freeze/read/compare bundle did not complete because verify_native.py rejected the ZIP variant before freeze.
- CK006: BLOCKED for the fixed C1 contract. No independent freeze, two-round compare, or exchange package exists; no substituted verifier was used.
- CK007: BLOCKED for the fixed C1 package consumer. consume_bundle.py correctly rejected the absent exchange. Local read_native succeeded, but that is not a valid C1 exchange-consumer result.
- Human operations: 0.
- Gameplay/behavior observation: 0.
- Game update/save/config/modification: 0.
- Tool installation or fixed-program modification: 0.
- No raw original content, base64 payload, private path, or full execution log was published.

Stop reason: fixed verifier incompatibility is the first blocking operation. Preserve the successful read_native evidence and stop without modifying the fixed C1 programs, changing the request, replacing the verifier, or expanding scope.
