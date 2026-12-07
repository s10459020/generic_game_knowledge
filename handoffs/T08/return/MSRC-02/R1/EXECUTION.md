# MSRC-02 R1 execution record

Authority was re-read from remote main before implementation: `AGENTS.md` blob `357a0ad25bac859422a06ffaea662ca22367a4f2`; `handoffs/ACTIVE.md` blob `12a09f467b4892d113b803cbbbf97780ee3bb7c2`. The fixed request was read at `47f44ca0ca3a3fe0f4c270bfd092511d02ca94e9`.

Commands actually run:

```powershell
$env:GGK_GAME_ROOT = "<authorized local game installation>"
python -m py_compile MSRC02_ENGINE.py MSRC02_TEST.py
python MSRC02_TEST.py 2>&1 | Tee-Object -FilePath MSRC02_TEST.raw.txt
python MSRC02_RUN.py
python TEST_FW.py 2>&1 | Tee-Object -FilePath ..\MSRC02_FACT02_FW.raw.txt
python TEST_R1.py 2>&1 | Tee-Object -FilePath ..\MSRC02_FACT02_R1.raw.txt
```

The M01–M11 run exited 0 with 11 tests passing. FACT-02-FW exited 0 with 10 tests passing. FACT-02 R1 exited 0 with 10 tests passing. The synthetic ZIP test emitted only duplicate-name warnings for intentional same-member occurrence fixtures; assertions passed.

The real pipeline read only:

- `00_win_data.zip::entities/buildings/resources/carbonium_factory.ent`
- `03_win_data.zip::entities/buildings/resources/carbonium_factory.ent`
- `00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent`

The returned `DOMAIN/SOURCE.json`, `DOMAIN/ANALYZE.json`, `DOMAIN/GAME.json`, and `DOMAIN/APP.json` are public projections. `RAW/` preserves the test and regression stdout. Full native bytes remain local only.
