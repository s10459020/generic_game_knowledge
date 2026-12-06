# EXECUTION — ARC-06 CH1-E01

## Preflight

- main: c5a68e93fd0f28ef3f0ac3ad43c7f2f71fc35263
- AGENTS blob: 5b334eb509861003af4e239d667e00e76f833b93
- ACTIVE R17 blob: 3bfde94e2e85b54575eba249262ef59c53ee57b6
- REQUEST: 57d3cc02200b32702f776656e7bd9b9ad65a1e91 / blob 88dedbd2d009259864dad4f3dfad9a755e0e3a22
- REVIEW: 096b45c95325f8625dc1b6bd200bf9fa983278db / blob 506873a944dbf7f15157d839ef9be742ef4cc6aa
- branch: handoff/arc-06
- work start: 57d3cc02200b32702f776656e7bd9b9ad65a1e91
- tool/runtime: Windows PowerShell; .NET System.IO.Compression.FileSystem; SHA-256 via System.Security.Cryptography; no installation or elevation.

## Commands actually executed

The actual commands used authorized local roots; private absolute roots are redacted here as STEAM_ROOT/GAME_ROOT for public storage.

1. `Get-Content -Raw STEAM_ROOT/steamapps/appmanifest_780310.acf`; regex extraction of appid/buildid; `Get-FileHash -Algorithm SHA256` for manifest and `GAME_ROOT/packs/valid_package_list.txt`. Exit 0. Observed AppID 780310, BuildID 22623738; manifest SHA-256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37; package-list SHA-256 c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d.
2. `[IO.Compression.ZipFile]::OpenRead` for packs/00_win_data.zip, packs/03_win_data.zip and packs/04_win_data.zip; `GetEntry` for all four fixed entries; copied selected bytes in memory; calculated bytes/SHA-256; UTF-8 decoded for line-preserving ranges. Exit 0; all four found.
3. Read original line ranges: research_tree 2672–2743 and 2745–2834; plant 1–32, 34–55, 57–68; each carbonium entry 1–32, 34–60, 64, 91–112. Exit 0.
4. Literal line scan over targeted related entries for BuildingDesc, building_cost, building_time, resource_requirement, ResourceConverterDesc, ResourceStorageDesc, carbon_vein, biomass_plant. Targeted entries and hit lines are in SEARCH_RESULTS.json. Exit 0.
5. Bounded text-entry pass over the three archives: extensions .ent/.lua/.rt/.logic/.bindings/.cfg/.xml/.txt, entry size <= 2097152 bytes; counts were collected but no full-game interpretation was made. Exit 0.
6. Complete decoded line comparison of the two specified carbonium entries. Exit 0; exact added block recorded in DIFF.json.
7. Quoted path-like reference extraction from the three specified building entries and exact candidate ZIP-entry existence checks in the three searched archives. Resolved and unresolved results are in DIFF.json. Exit 0.

## Restrictions and omissions

No game launch/play/automation/behavior observation; no original/update/save/config modification; no human data handling (human operation count 0); no permissions/share/repository changes; no semantic interpretation, inference, arithmetic, Guide, GGK implementation or full-system exploration. Full original entries are not public-returned. Omitted lines and unresolved references are explicitly marked; no summary is used as a substitute for an omitted complete original file.