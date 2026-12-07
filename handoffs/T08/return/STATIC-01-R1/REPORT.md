# T08 STATIC-01-R1 result

Task: T08 STATIC-01-R1 — required defect repair, regression and T11 preparation
Status: completed local repair slice; T11 acceptance not claimed
Main commit: 8b2a70012dc45f5c8a5e57df31fcf2431571dd45
AGENTS blob: 73d09676322cbaf323e52b8f9a26255cb2d5d6d6
ACTIVE blob: 7b6d18af722963d5d6e2074c5a27ddd2743e5b3d
REQUEST blob: 2afea42420bb98e794262fc63411ba7de40d07c0
CONTRACT blob: d9891e467071481cc66b9058876e423b600eb170
Work branch: handoff/arc-06
Work start: d825084540b2a84c633f132518cca5575bcb9c8e
Allowed return path: handoffs/T08/return/STATIC-01-R1/

## Repair delivered

The repaired `STATIC_WIKI.py` remains a bounded, data-driven native query. It now:

1. rejects an unclosed native structure before returning identity or cost;
2. reports duplicate single-valued fields such as `building_time` as `ambiguous`;
3. scans only direct children of `building_cost`, while retaining nested blocks as `unparsed_nested_blocks` instead of counting their fields;
4. rejects zero, negative and out-of-range occurrence values, while allowing an explicitly selected valid duplicate occurrence;
5. validates requested object name against the selected `BuildingDesc/name` and preserves distinct outer path, short object name and blueprint tokens;
6. preserves source revision and scope in `effective: unknown` responses.

The real query outputs are captured from the repaired program in `REAL_QUERY_OUTPUTS.json`; they are not manually reconstructed. The independent expected material remains separate and is produced by `INDEPENDENT_EXPECTED.ps1`, which reads the original ZIP directly with PowerShell/.NET `ZipArchive` and does not import the Python implementation.

## Real source and independent comparison

- AppID: 780310
- BuildID: 22623738
- Manifest SHA-256: `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`
- Archive: `00_win_data.zip`
- Python: 3.10.7
- PowerShell: 7.7.0
- .NET runtime: 11.0.0

P `plant_biomass_powerplant`, occurrence 1: central index 58520, 8169 bytes, SHA-256 `a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`. Native default values are `building_time 10`, `carbonium "100"`, `steel "20"`.

K `carbonium_factory`, occurrence 1: central index 63524, 9056 bytes, SHA-256 `d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`. Native default values are `building_time 10`, `carbonium "50"`; steel is `unobserved`, not zero.

The independent method compared source member, occurrence, central index, bytes, digest, outer path, short object name, blueprint, category, require, script reference, parent block ranges, time and complete direct resource sequence for both real objects. The fixed expected material is `INDEPENDENT_EXPECTED.json`; the executable method is `INDEPENDENT_EXPECTED.ps1`.

## Regression and acceptance-prep tests

Command:

    python TEST_STATIC01.py --game-root GAME_ROOT --expected INDEPENDENT_EXPECTED.json

The actual captured output is in `TEST_OUTPUT.json`. Exit code was 0 and status was `pass`. Real checks covered P/K variable lookup and full independent comparison. Controlled synthetic checks covered normal time7/carbonium9 control, missing final brace, duplicate building_time, nested steel under an extra child block, duplicate member with explicit occurrence selection, same filename across different member paths, occurrence 0/negative/out-of-range, object/member mismatch, wrong BuildID, wrong archive without fallback, wrong locator, effective unknown with source revision/scope, and unsupported mode. `python -m py_compile STATIC_WIKI.py TEST_STATIC01.py` exited 0.

Synthetic ZIP fixtures are explicitly test-only and are not game evidence. The real P/K values and source fingerprints come from the authorized local source and independent direct reader.

## Boundary and stop

This is a T08 repair and T11 preparation slice, not T11 acceptance, complete Wiki, Guide, effective payment/construction logic or full-game parser. No complete original member, private path, secret, gameplay, behavior observation, game update, save/config change, Lua behavior study or unrelated scan was performed. Stop after the requested repair, regression and independent evidence preparation.

