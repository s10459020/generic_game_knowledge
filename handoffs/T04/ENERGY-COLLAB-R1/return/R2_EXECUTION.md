# ENERGY-COLLAB-R1 R2 execution record

## Tools

- Python 3.10.7, stdlib `zipfile`/parent-aware block parser.
- PowerShell 7.7.0 with .NET `System.IO.Compression.ZipArchive` and independent regex projection.
- Fixed local source through `GGK_GAME_ROOT`; no Lua execution.

## Commands and final output

```powershell
$env:GGK_GAME_ROOT='D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker'
python ENERGY_COLLAB_R2_TEST.py 2>&1 | Tee-Object -FilePath ENERGY_COLLAB_R2_TEST.raw.txt
python ENERGY_COLLAB_R2_ENGINE.py > ENERGY_COLLAB_R2_ENGINE.raw.json
pwsh -NoProfile -File .\ENERGY_COLLAB_R2_INDEPENDENT.ps1 `
  -GameRoot $env:GGK_GAME_ROOT -Output ENERGY_COLLAB_R2_INDEPENDENT.json `
  > ENERGY_COLLAB_R2_INDEPENDENT.raw.txt
python ENERGY_COLLAB_R2_PACKAGE.py
```

Final process results:

```text
Ran 5 tests ... OK
TEST_EXIT=0 ENGINE_EXIT=0 INDEPENDENT_EXIT=0 PACKAGE_EXIT=0
{"status":"pass","checks":{"revision_match":true,"P02_converter_match":true,"P03_converter_match":true,"P02_output_expectation":true,"P03_output_expectation":true,"network_unresolved":true,"resource_decrease_qualified":true,"tests_pass":true}}
```

## Errors and repairs

1. The first R2 test assumed `base_blueprint` was inside `BuildingDesc`; source structure placed it on the `EntityBlueprint` parent. The projection was corrected to retain both parent and child fields.
2. A test asserted a phrase narrower than the recorded qualification for network uncertainty; it was aligned to the actual preserved qualification.
3. The first reparse attempted the entity parser on Lua members while rebuilding core observations. The core filter was narrowed to K/P entity members; Lua members remain in the static scanner.
4. The first package comparison treated PowerShell’s source-to-row map as row objects. The comparison was corrected and rerun.

No native source or R1 return was changed by these repairs. The final run above was clean.

## Limits

The returned R2 files contain locators, hashes, selected line contexts, parent-aware projections, candidate qualifications, negative/unknown cases and raw test outputs. Native bytes, private local paths and broad unselected search output remain local.
