# EXECUTION — ARC-06 CH3-E02

## Preflight

- main: 33e6e3920540f3ca8de6afca0c90e980dea76a9f
- AGENTS blob: 5b334eb509861003af4e239d667e00e76f833b93
- ACTIVE R19 blob: 3bfde94e2e85b54575eba249262ef59c53ee57b6
- REQUEST: 98bd22fad412fc0640fd032f301688bed97b365f / blob c635934c9e9aa7e51e9dd0b0de870539de6a88ba
- REVIEW: 80ff50fa548d1eb98c7d563b3607b77a99ae84e6 / blob a4f77ec43522327437d00ed80d81a936df28944c
- branch/head at start: handoff/arc-06 / 98bd22fad412fc0640fd032f301688bed97b365f
- tool versions: PowerShell 7.7.0; .NET Environment.Version 11.0.0; System.IO.Compression.FileSystem; SHA-256 System.Security.Cryptography.
- Actual private local roots are redacted as STEAM_ROOT/GAME_ROOT in this public record.

## Actual read-only operations and outcomes

1. Read appmanifest_780310.acf and valid_package_list.txt; AppID=780310, BuildID=22623738; manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`; package list SHA-256 `c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d`. Exit 0.
2. Opened the two fixed entries A/B read-only with .NET ZipFile, copied raw bytes in memory, UTF-8 decoded, counted lines, calculated SHA-256. A: 1662 bytes / 50 lines / hash `194c7d3150661c22064e56e4fe0891731f656a68e0635638472e6f8612376787`; B: 11069 bytes / 719 lines / hash `3845dcb1fa35e5aed6a4539ebc7adb6b2fd16743e739a698e245e27191db0fba`. Exit 0.
3. Scanned A/B literal requested terms and extracted quoted path-like references with integer line positions. Exit 0; results in SEARCH_RESULTS.json and REFERENCES.json.
4. Enumerated exact same-name candidates in 00/03/04 for the direct dependency `lua/buildings/building_base.lua`: 00 = 41819 bytes, hash `5ed93fe4b1c037967211f0d3e031cb3b0326ced9cb07eff360380bba8a69783e`, 1200 lines; 04 = 41765 bytes, hash `041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b`, 1198 lines. Exit 0.
5. Scanned the 00 and 04 building_base candidates for Q1-Q3 literal names and lifecycle identifiers. Exit 0; selected line positions in SEARCH_RESULTS.json.
6. Read only the resolved first-hop Lua graph entries necessary to follow B references, calculated bytes/SHA-256/line counts, and scanned the requested literal names. Exit 0; metadata and hit line positions in SEARCH_RESULTS.json.
7. Checked public license endpoints for this repository; no confirmed license response was available. No original A/B/script text or restricted derived text was written to public GitHub. Exit 0.

## Limits

No game launch/play/automation/behavior observation/update/save/config/original modification; no human data handling (human operation count 0); no permissions/share/repository/new tool/GGK changes; no semantic interpretation or Guide. Full necessary original A/B blocks were read from the authorized local source but withheld from public return because public transfer authorization was not confirmed.