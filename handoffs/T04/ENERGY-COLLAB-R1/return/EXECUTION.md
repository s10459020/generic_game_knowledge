# ENERGY-COLLAB-R1 execution record

## Environment

- Python `3.10.7`
- PowerShell `7.7.0`
- Source root was supplied through `GGK_GAME_ROOT` and read with Python stdlib `zipfile`.
- Independent check used PowerShell/.NET `System.IO.Compression.ZipArchive` and regex, with no call into the Python parser.

## Commands and final results

```powershell
$env:GGK_GAME_ROOT='D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker'
python ENERGY_COLLAB_TEST.py 2>&1 | Tee-Object -FilePath ENERGY_COLLAB_TEST.raw.txt
pwsh -NoProfile -File .\ENERGY_COLLAB_INDEPENDENT.ps1 `
  -GameRoot $env:GGK_GAME_ROOT -Output ENERGY_COLLAB_INDEPENDENT.json `
  > ENERGY_COLLAB_INDEPENDENT.raw.txt
python ENERGY_COLLAB_PACKAGE.py
```

Final process results:

```text
Ran 7 tests ... OK
TEST_EXIT=0 INDEPENDENT_EXIT=0 PACKAGE_EXIT=0
{"status":"pass","independent_check":{"revision_match":true,"K00_rows_match":true,"K03_rows_match":true,"P00_rows_match":true,"independent_net_rate_blocked":true,"independent_joint_qualified":true}}
```

## Repairs during execution

1. The first test run exposed that the parser reports `GameplayResource` block start lines while the test expected field lines. K00/K03 and then P00 expectations were corrected to the actual parent-child block boundaries. No source data was changed.
2. The first test-summary writer attempted to call `.id()` on a `None` item produced by direct `TestSuite` iteration. It was replaced with the seven executed test IDs; the tests themselves were already passing.
3. The package writer contained an unused lookup against the acquisition envelope rather than its locator. That lookup was removed; package generation then passed.

These repairs are preserved in the returned scripts and were followed by the final full run above.

## Output and limits

The package output contains public projections only: locators, fingerprints, native field tokens, block/line positions, selected consumer contexts, candidate qualifications, gaps, App traces and test results. Complete native bytes, private absolute paths and broad raw search output remain local and are not returned.
