# T20 CROSS-FAMILY-WIKI-R1 execution

Authority read directly from remote `main` before execution:

- main HEAD `b2580a46c3c9c601070d669013dd7ab5e9533b10`
- `AGENTS.md` blob `ad7fb2a1dad6af1c4d1e90f4088d3e1fbdaff0a2`
- `ACTIVE.md` blob `1aa12e6779e48d71be91cd916a19ac2d7d25c18b`
- fixed REQUEST commit `05bebbf50abad1ab3d29039b995935d23dd67c45`, blob `bd3389a31bad7511d1520f75ddb812d166ebb8ca`
- fixed source frontier commit `78c337ffcb8aad4828bd868ccac4c3a3912e3e48`, blob `2506de758c8f2dd093e03114b83c5c80ac44ca3b`
- prior weapon cohort reused at `8f622daf6dbd0409454bf5392a414dc086d689e8`

Runtime: Python 3.10.7, PowerShell 7.7.0. Existing authorized Steam binding was reused read-only; AppID `780310`, BuildID `22623738`.

Commands actually run:

```text
python t20_cross_family.py <resolved-game-root> t20_cross_return_r2
python t20_cross_family_verify.py <resolved-game-root> t20_cross_return_r2 --output VERIFY.stdout.json
python t20_cross_family_query.py t20_cross_return_r2 --family building --id carbonium_factory --output QUERY_BUILDING.json
python t20_cross_family_query.py t20_cross_return_r2 --family unit --id phirian_boss_cryo --output QUERY_UNIT.json
python t20_cross_family_query.py t20_cross_return_r2 --family research --id basic_energy_production --output QUERY_RESEARCH.json
python t20_cross_family_query.py t20_cross_return_r2 --family building --id definitely_absent_identifier --output QUERY_MISSING.json
python t20_cross_family_query.py t20_cross_return_r2 --family research --id carbonium_factory --output QUERY_INCOMPATIBLE.json
```

Actual summary:

```json
{"packages":5,"definition_rows":1590,"research_nodes":123,"relationships":5384,"entity_mod_rows":76,"crafting_rows":808,"variant_groups":206}
```

Independent verification returned `status=verified`. It directly reread six native specimens: biomass powerplant, carbonium factory from pack 03, phirian boss, biomass item, research tree and entity mods. It checked original numeric/textual markers and separately reloaded every public chunk.

