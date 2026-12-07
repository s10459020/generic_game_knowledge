# GGK ENERGY-COLLAB-R1 R2 — bounded native evidence supplement

Status: PASS for the revised A–C assignment. This is an incremental return; R1 files remain unchanged and valid.

## Authority

- Revised request: `handoffs/T04/ENERGY-COLLAB-R1/REQUEST.md`
- Revised request commit: `b4690128ef4ddf2c30438125a4d6ce4f328cf433`
- Branch head used as parent: `3c406ace22ee8947466275c11ff70741502c64fa`
- Main `AGENTS.md`: `dea2fa3c610c2f94d1771c5ca98eee095170f51b`
- Fixed game revision: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`

## A — parent hierarchy, timing and variants

R1 Source/Analyze was reused for K00, K03, P00, K02 and K03L3. R2 reparses the `EntityBlueprint` parent, `BuildingDesc`, default `BuildingCostInfo`, `ResourceConverterDesc` (`in`/`out` → `GameplayResource`) and `ResourceStorageDesc` (`Storages` → `Storage`) boundaries. It preserves field line and block positions rather than bare numbers.

The added P02/P03 projections are exact local members:

- P02: `00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent`, central index 55143, 3687 bytes, SHA-256 `00d63e206dda412bfbe0e3dd68ca3dd15604710f75f8d001c2799f8c24bfce48`; root `base_blueprint` points to P00, `buildable "0"`, converter biomass_plant `1` → energy `150`, priority `9`, reset `0.5`, energy storage max `150`; default building_time `10`.
- P03: central index 921, 3692 bytes, SHA-256 `36bf4999c156da61318a03625f895b5eade3e49f400d2ebbdc2793bbd657ff1d`; root `base_blueprint` points to P02, `buildable "0"`, converter biomass_plant `1` → energy `200`, priority `9`, reset `0.5`, energy storage max `200`; default building_time `10`.

These are native variant projections. They do not establish loader selection, inheritance/merge precedence, effective runtime definition, units or throughput.

## B — bounded consumer/reference follow-up

The R2 scan follows actual source references and records locators, SHA-256, line numbers and contexts in `R2_OBSERVATIONS.json`:

- `building_utils.lua:68–75` reflects `ResourceConverterComponent.resources_radius`; `compressor.lua:20–35` reads `last_ore_produced`; `switch_tool.lua:45–49` filters converter-component entities and reads `BuildingDesc.disableable`. These are component/metadata consumers, not proof of K/P transfer.
- `rift_station.lua:72–74,193–228,302–323` and `mega_rift_station.lua:133–140,191–205` provide comparative static gates using `IsResourceSupplied`, `IsBuildingPowered`, missing-resource reads, disable/pause behavior and powered events. They are not K/P runtime observations.
- `headquarters.lua:109` contains a real `TryDecreaseResourceByEntity(..., "energy", ...)` call. It is explicitly classified as an unrelated comparative consumer, not converter payment evidence.
- `mech.lua:170–179` queues `buildings/energy/energy_connector` and finds that blueprint in a radius under debug energy-graph code. `energy_connector.lua:1–13` contains only a building subclass and `OnDestroy`; network adjacency/transfer logic is not exposed there.
- `ghost_building_line.lua:46,49–70,83` supplies bounded connection-check/build-cost/blueprint-database references. It does not disclose the engine implementation of connection or cost operations.
- 00/04 building-base and creator variants retain the known event/activation/power/resource handlers and `CalculateBuildTime`/`DatabaseConcatenate` differences; no pack precedence is claimed.

## C — reusable projection and independent checks

`ENERGY_COLLAB_R2_ENGINE.py` reuses the R1 exact Source/Analyze path and adds a bounded exact-member scanner. It is fail-closed on revision and unknown member IDs, preserves parent fields, and removes native bytes from its public projection. A separate PowerShell/.NET `ZipArchive` script independently checked P02/P03 converter rows and key consumer categories.

The R2 result is evidence for ChatGPT integration, not a new Game authority, App engine or cross-domain schema. Unknowns and counterexamples remain explicit: engine transfer, topology, scheduling, unit conversion, availability, output blocking, activation behavior, loader/merge rules and runtime semantics remain inaccessible.

Final R2 tests: 5/5 pass; independent comparison pass. No gameplay, live observation, modification, engine reverse engineering, full extraction or restricted original publication occurred.
