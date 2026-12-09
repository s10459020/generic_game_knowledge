# Limitations

- R13 is an autonomous research trial, not formal R3 adoption, canonical closure or release.
- `exclude_terrain_types` is a native literal; it does not prove every other terrain is accepted or that a runtime placement succeeds.
- BuildingService calls expose source boundaries but not engine terrain, network, capacity, rate or research execution semantics.
- `building_time` is a source input to conditional build-time calculation, not guaranteed wall-clock time.
- `carbonium_factory.lua` was checked as a referenced script; absence of a converter call in this bounded member is not proof of complete engine semantics.
- No runtime/gameplay and no private/native-original publication.
