# GGK T02 MVP-01 result

Task: T02 MVP-01
Main commit: c89748df80b2689b8ce8b7f95ada4fabd11e6685
AGENTS blob: 73d09676322cbaf323e52b8f9a26255cb2d5d6d6
ACTIVE blob: a793bda5bf68eb1bf89257f9ef5dc38cd075fee1
REQUEST: handoffs/T01-T02/MVP/REQUEST.md
REQUEST blob: 9331646a931409075c8e83f00aad326b09b406d3
Work branch: handoff/arc-06
Work start: c663bdba07a5ba78667a4c2335588e586bbb819b
Allowed return path: handoffs/T01-T02/return/MVP-01/

## First query

Question: what directly checkable native attributes are present for one Riftbreaker building, and where are they sourced?

Selected unit: 00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent, occurrence 1. Selection reused the existing local source and chose a building record whose native text contains an explicit BuildingDesc, requirement and cost block.

## CK005 — PASS_LOCAL

Minimal searchable index/query entry:

- identity: BuildingDesc, name "plant_biomass_powerplant"
- blueprint locator: "buildings/energy/plant_biomass_powerplant"
- category literal: "energy"
- requirement literal: require "headquarters"
- cost parent: costs -> BuildingCostInfo -> name "default"
- native cost/time literals: building_time 10; carbonium "100"; steel "20"
- source reference line: LuaDesc -> script "lua/buildings/resources/carbonium_factory.lua"
- source locator: 00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent
- source occurrence: 1; central index: 17,518; bytes: 8,169
- source SHA-256: a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7
- encoding: UTF-8; semantic_status: unparsed

The public evidence includes only the necessary short native ranges (lines 5–31 and 70–72) in RESULT.json. The full member remains local and is not submitted.

## CK006 — PASS_LOCAL

Independent static methods:

1. Python 3 standard-library zipfile read and line-range extraction.
2. PowerShell 7.7.0 / .NET 11.0.0 System.IO.Compression.FileSystem ZipArchive read and line-range extraction.

Both returned 8,169 bytes and the same SHA-256. The relevant ranges matched exactly, including:

- BuildingDesc identity and requirement.
- BuildingCostInfo default block.
- building_time literal 10.
- carbonium literal "100".
- steel literal "20".
- LuaDesc script reference.

No same-name ambiguity occurred for this selected member. No missing or invalid reference was asserted; the Lua path is retained as an unparsed native reference. No unit, runtime effect, inheritance, or game semantic was inferred.

## CK007 — PASS_LOCAL / public projection bounded

The query program in QUERY_MVP01.py autonomously reads the selected source and emits the searchable locator, occurrence, exact necessary line ranges, source fingerprint and unparsed status. Its output was independently checked by the PowerShell/.NET read. This is a usable local query-to-fact slice.

The public projection is intentionally limited to the necessary factual native lines. Complete original content and private paths remain outside the public repository. No formal Target, complete Wiki, or complete MVP claim is made.

## Execution and limits

- Existing source inventory and local legal path were reused; no full rescan, full extraction, authorization research, or C1 rerun was performed.
- Actual source snapshot retained from prior validated local source: AppID 780310, BuildID 22623738; manifest SHA-256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37.
- Human operations: 0.
- Gameplay or behavior observation: 0.
- Game update/save/config/modification: 0.
- No complete original member, private path, secret, or full log was published.
- semantic_status remains unparsed; the literal values are reported without asserting units or effective game meaning.

Stop after this first vertical slice. No broader game-system research or formal Wiki implementation was started.
