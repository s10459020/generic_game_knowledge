# T08 STATIC-01 result

Task: T08 STATIC-01 — bounded Wiki native-configuration query
Status: completed local slice
Main commit: d4130a09dd4dc684036a516e7a8065385dc8f902
AGENTS blob: 73d09676322cbaf323e52b8f9a26255cb2d5d6d6
ACTIVE blob: 0aae5bad1e715f3550cb4416b949e5918c740d14
REQUEST blob: daee390543221a579c4d71fcc677e384011ec7f7
CONTRACT blob: d9891e467071481cc66b9058876e423b600eb170
Work branch: handoff/arc-06
Work start: e47eb6140b637b16387d60669c409657ede2d3a2
Allowed return path: handoffs/T08/return/STATIC-01/

## Delivered boundary

The return contains a small executable Source → Analyze → Game → App slice. `STATIC_WIKI.py` reads the authorized local ZIP, locates a requested building by object name or exact member, parses the primary EntityBlueprint/BuildingDesc/costs/BuildingCostInfo/building_cost structure, and returns a machine-readable native view with source, line ranges, original tokens, qualification and unknowns. It is data-driven for the selected P/K material; it does not contain P/K answer branches or copy complete source members.

`TEST_STATIC01.py` exercises both real objects and explicitly marked temporary synthetic cases. `INDEPENDENT_EXPECTED.json` was prepared by a separate PowerShell/.NET ZipArchive read of the original ZIP before the Python test comparison; it contains the actual source locators, fingerprints, native values and context ranges, not only PASS/hash.

## Fixed source and real results

- AppID: 780310
- BuildID: 22623738
- Manifest SHA-256: `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`
- Queried archive: `00_win_data.zip`
- Python: 3.10.7
- PowerShell: 7.7.0
- .NET runtime: 11.0.0

P, `plant_biomass_powerplant`, occurrence 1:

- member: `entities/buildings/energy/plant_biomass_powerplant.ent`
- central index 0: 58520; bytes: 8169
- SHA-256: `a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`
- native identity: outer path `"buildings/energy/plant_biomass_powerplant"`; object `"plant_biomass_powerplant"`; blueprint `"buildings/energy/plant_biomass_powerplant"`; category `"energy"`
- default cost: `building_time 10`, `carbonium "100"`, `steel "20"`
- qualification: `require "headquarters"` at line 15

K, `carbonium_factory`, occurrence 1:

- member: `entities/buildings/resources/carbonium_factory.ent`
- central index 0: 63524; bytes: 9056
- SHA-256: `d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`
- native identity: outer path `"buildings/resources/carbonium_factory"`; object `"carbonium_factory"`; blueprint `"buildings/resources/carbonium_factory"`; category `"resources"`
- default cost: `building_time 10`, `carbonium "50"`
- `steel` is `unobserved` in the selected `building_cost` block; it is not converted to zero
- qualification: `require "headquarters"` at line 15

The complete selected block ranges, original line numbers and native tokens are in `RESULT.json` and the independent material. Native numeric tokens remain lexical values; no units, effective payment, construction time or runtime behavior is asserted.

## Query and test evidence

Reproducible native queries, replacing `GAME_ROOT` with the authorized local game root:

    python STATIC_WIKI.py --game-root GAME_ROOT --object-name plant_biomass_powerplant --appid 780310 --buildid 22623738 --manifest-sha256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37
    python STATIC_WIKI.py --game-root GAME_ROOT --object-name carbonium_factory --appid 780310 --buildid 22623738 --manifest-sha256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37

Self-test command:

    python TEST_STATIC01.py --game-root GAME_ROOT --expected INDEPENDENT_EXPECTED.json

Observed self-test output: `status=pass`. It verified variable P/K lookup, independent expected comparison, unobserved K steel, effective-mode unknown, wrong BuildID rejection, wrong archive without fallback, wrong locator, unsupported mode, and controlled duplicate-member ambiguity. `python -m py_compile STATIC_WIKI.py TEST_STATIC01.py` exited 0. The synthetic duplicate ZIP emits the standard Python duplicate-name warning while intentionally testing ambiguity; the test still passes.

The independent method used PowerShell/.NET `System.IO.Compression.ZipFile.OpenRead`, exact member enumeration, direct stream-to-byte extraction, UTF-8 decoding, SHA-256 and independent line regex/context collection. Its saved expected output is not generated from the query program.

## Limits and stop

Only the bounded default native configuration view was implemented. Effective/runtime questions return `unknown`; unsupported modes, wrong revisions, missing locators, malformed sources and ambiguous matches are separate diagnostics. No full original member, private path, secret or complete game data was published. No gameplay, behavior observation, game modification, Lua behavior study, full-game scan, T04 scenario, Guide or formal T11 acceptance was performed. Stop after this T08 engineering slice.

