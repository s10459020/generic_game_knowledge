# GGK T02 MVP-02 result

Task: T02 MVP-02 — first bounded batch retrieval and verification
Status: completed local slice
Main commit: 90d231dc1782e3e9a97b83fea5a3389a7868746f
AGENTS blob: 73d09676322cbaf323e52b8f9a26255cb2d5d6d6
ACTIVE blob: 55f599f4b79cd31e40a1812f57d543f0fa0d38f4
Fixed REQUEST: handoffs/T01-T02/MVP/REQUEST-MVP-02.md
REQUEST blob: 5d6923ddc16f95f77f2003b2f326cbf9bdae45b4
Work branch: handoff/arc-06
Work start: cf5a584d79885c370b2197214379decd16b309e4
Allowed return path: handoffs/T01-T02/return/MVP-02/

## Scope completed

This delivery performs only the bounded MVP-02 work: rechecking the existing plant source, selecting the real carbonium_factory object as variable query material, providing a selectable query entry, and independently reading the same members with Python and PowerShell/.NET. No game semantics or product architecture was inferred.

## Source snapshot

- AppID: 780310
- BuildID: 22623738
- Manifest SHA-256: 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37
- Data archive queried: 00_win_data.zip
- Existing inventory: five *_win_data.zip archives; compact name/size inventory SHA-256 is ba35c78cca441f73125a6087254065ae4f4c36b52cfdac82e7e098a39bcd137d.

## P recheck and historical locator resolution

Current direct member lookup found one P entry at central_index_0=58520, 8,169 bytes, SHA-256 a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7. The old MVP-01 report recorded the same P bytes/hash but numeric central index 17,518. A direct current lookup of gui/hud/action_menu.gui gives central_index_0=17518, 53,886 bytes, SHA-256 51b71e78f56f364ce5958b47cc328e59306983b5c69f46b046e4eb947a1deef0. Therefore the current member-specific lookup distinguishes P from the GUI member; the old P numeric locator is retained as historical evidence and is not used as the current P locator. The current P bytes/hash are stable, and both independent methods agree on the current locator.

## Native batch

The public result contains only necessary native lines, not complete source members.

P: 00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent, occurrence 1, central index 58,520, 8,169 bytes, SHA-256 a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7.

- BuildingDesc; name "plant_biomass_powerplant"; blueprint/name literal "buildings/energy/plant_biomass_powerplant"; category "energy".
- require "headquarters".
- BuildingCostInfo, name "default", building_time 10, carbonium "100", steel "20".
- Native script reference: lua/buildings/resources/carbonium_factory.lua.

Variable object: 00_win_data.zip :: entities/buildings/resources/carbonium_factory.ent, occurrence 1, central index 63,524, 9,056 bytes, SHA-256 d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b.

- BuildingDesc; name "carbonium_factory"; blueprint/name literal "buildings/resources/carbonium_factory"; category "resources".
- require "headquarters".
- BuildingCostInfo, name "default", building_time 10, carbonium "50".
- Native resource_requirement "carbon_vein" and native resource literal "carbonium".
- Native script reference: lua/buildings/resources/carbonium_factory.lua.

Exact selected native lines, with original line numbers and whitespace, are in RESULT.json. Values remain literal/unparsed; no unit or effective-runtime claim is made.

## Independent verification

Python 3.10.7 zipfile and PowerShell 7.7.0/.NET 11.0.0 ZipArchive independently read both members. For both P and carbonium_factory, central index, byte count, SHA-256, and selected native lines matched exactly. This is a direct static comparison, not a comparison against the tested output.

The query entry was compiled and exercised for both objects. A caller-supplied pattern with no match returned an empty match list with exit 0; requesting occurrence 2 for a single-occurrence member returned exit 1 with "requested occurrence is not present".

## Public boundary and stop

Published files are REPORT.md, RESULT.json, and QUERY_MVP02.py only. Complete original members and private execution outputs remain in the authorized local source environment and are not copied to public GitHub. No gameplay, behavior observation, update/save/configuration change, manual operation, full-game exploration, Lua behavior study, or semantic interpretation was performed.

Stop after this bounded MVP-02 evidence slice; leave formal Check/Target/product adoption to the research side.

## Reproducible operations

Python query commands (replace GAME_ROOT with the authorized local game root):

    python QUERY_MVP02.py --game-root GAME_ROOT --archive 00_win_data.zip --member entities/buildings/energy/plant_biomass_powerplant.ent
    python QUERY_MVP02.py --game-root GAME_ROOT --archive 00_win_data.zip --member entities/buildings/resources/carbonium_factory.ent

Independent PowerShell/.NET operation: call System.IO.Compression.ZipFile.OpenRead on the same archive; enumerate Entries by exact FullName and 0-based index; copy the selected Entry stream to bytes; UTF-8 decode; hash with SHA256; and apply the same line patterns. The implementation used PowerShell 7.7.0 with .NET 11.0.0. Syntax was checked with python -m py_compile QUERY_MVP02.py.
