# ENERGY-COLLAB-R1 R3 bounded evidence report

Status: PASS for the bounded R3 evidence contract. This return contains public projections and locators only; native bytes are not returned.

## Scope and source

The fixed source identity was AppID `780310`, BuildID `22623738`, manifest SHA256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`. R3 reused the valid R1/R2 locators and covered seven converter definitions: K00, K03, P00, K02, K03L3, P02 and P03.

For each definition, both the Python projection and the independent PowerShell/.NET brace-stack parser located the same `EntityBlueprint -> ResourceConverterDesc -> in/out -> GameplayResource` hierarchy, direction, resource, value token, parent positions and direct `priority`/`reset_interval` fields. The independent comparison passed 7/7.

The bounded native context set includes `energy_connector.ent`, `energy_pylon.ent`, `energy_storage.ent`, energy/carbon/biomass metadata, and the selected Lua/building consumers. The projections preserve source archive, member, central index, byte length and SHA256, plus line-level static hits. The package does not include native payload bytes.

## Evidence boundaries

Observed declarations include an energy connector `ResourceStorageDesc` with energy storage and `distribution_radius 5`; an energy pylon `ResourceConverterDesc` consuming energy value `50`, an energy storage declaration and `long_range_connect 1`; and resource metadata/reference fields for energy, biomass and `carbon_vein`.

These are declarations and static references only. R3 does not claim the unit of `value` or `reset_interval`, cycle throughput, physical adjacency, resource radius, graph membership, transfer behavior, scheduling, blocking, or effective loader/variant selection. `distribution_radius` and `long_range_connect` are deliberately not treated as equivalent. Engine behavior remains inaccessible under the request boundaries.

## Independent verification

The independent parser used .NET `ZipArchive` and a separate brace-stack implementation rather than the Python block parser. It checked all seven fixed fingerprints and matched the Python projections after normalizing only representation-level direct-field token objects. The first package comparison reported only that representation mismatch; the comparison was repaired to compare native tokens, then passed 7/7. No expected native fact was changed.

The executable checks passed 5/5. Chronological execution events and the repair are in `R3_EVENT_LOG.json` and `R3_EXECUTION.md`.

