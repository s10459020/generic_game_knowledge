# GGK-V01-G04-DRONE-BASE-HELPER-R1

## Delivery identity
- delivery_id: GGK-V01-G04-DRONE-BASE-HELPER-R1
- project/version: GGK / existing V01
- existing Tasks only: GGK/V01-03, GGK/V01-04, GGK/V01-06, GGK/V01-07, GGK/V01-11
- branch: handoff/arc-06
- return: handoffs/V01/GGK-V01-G04-DRONE-BASE-HELPER-R1/return/

## Why this bounded work exists
Unit Lifecycle Cross-System R1 established that:
- units/drones/drone_repellent explicitly references base_blueprint units/drones/drone_base;
- the exact drone_base member exists in pack00 and was acquired/pinned, but R1 did not return its typed component projection;
- lua/units/air/repellent_drone.lua directly requires lua/units/air/base_drone.lua, but R1 intentionally read only the six direct LuaDesc scripts.

This is the only newly confirmed exact base target and one-hop helper dependency with a clear next step. Do not reopen the unresolved phirian_base/darnot_base or 56 effect references without a new exact indexed candidate.

## Fixed inputs
- AppID/BuildID: 780310 / 22623738
- source anchor: 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- pack00 archive SHA-256: b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba
- frozen R14 method registry blob: 26e7bacc385ed213feb4c3291a6ed17288f59e5f
- frozen method registry SHA-256: 0e6a409d2944a422bf1c0893015323a1b7e5ab10e1940aa83b7dc3fd4c1921c2
- prior Unit Entity projection commit: 2ef4a751b36e1f103066d7b908133b1b6cb19748
- prior Unit Lifecycle Cross-System R1 payload commit: 088c8202f1e72bfb459f9f5ba4591077e076487d
- prior Unit Lifecycle R1 return INDEX blob: b6122376db15945ae382bc5f1ea806320626deb7

## Exact source pins

### drone_base target
- archive: packs/00_win_data.zip
- member: entities/units/drones/drone_base.ent
- occurrence: 1
- bytes: 1703
- CRC32: 3b5e9f15
- central_directory_index0: 45958
- SHA-256: 9f55ee2fd05516def90bbdb6fabbc5c7cc02417e388c7f93c721f3ad2a37f22f
- This member was exact-read in R1 but its typed component body was not returned. Reuse the same verified local acquisition if still available; otherwise read this one exact member once and verify the pin.

### repellent_drone context (reuse; do not re-read)
- Entity member pack00 SHA-256: de4ed723e59e5c73741abf4770d8b9981438b8730fd3c6caa7c971657bf84576
- Entity member pack03 SHA-256: 5d2390d07d7c31940ce37ad3ef774d3f6ec704ad016b690edb7c147fdeea3425
- Lua member: lua/units/air/repellent_drone.lua
- Lua SHA-256: c16c5cc66bb4328cd4d40d0d9ec3d2390f2bfc447392114f6c41770bd342bb2c
- Direct require: lua/units/air/base_drone.lua at repellent_drone.lua line 5.

## Bounded work
1. Produce a typed projection of the exact drone_base.ent member. Preserve source occurrence/hash/CRC/central index, EntityBlueprint names, typed owner paths, nested components, literal values and line spans.
2. Resolve only the exact direct require lua/units/air/base_drone.lua from repellent_drone.lua. Use exact member-path lookup across the fixed five archives; if found, read and statically project it once. If not found, preserve UNKNOWN and stop.
3. Build a typed relation map across:
   - units/drones/drone_repellent -> base_blueprint units/drones/drone_base;
   - repellent_drone.lua -> require lua/units/air/base_drone.lua;
   - exact typed component fields of drone_base versus already-returned drone_repellent pack00/pack03 fields.
4. Separate same-named fields by component owner and preserve pack00/pack03 identities. State only exact declaration and source evidence; do not infer effective inheritance, merge, runtime behavior or loader precedence.
5. Reuse the R1 static projection of repellent_drone.lua. Do not re-read the 6 R1 Lua members or the 12 prior native occurrences.
6. Only follow one-hop direct requires from base_drone.lua if the file explicitly requires a helper and an existing index identifies its exact member. Do not recursively explore helper trees.

## Boundaries
- No full archive scan, all-unit census, broad token search, runtime, game launch/modification, binary inspection or raw proprietary body publication.
- Do not revisit entity_mods applicability, phirian_base/darnot_base, 56 effect literals or template bodies in this delivery.
- No new Goal, Task, Check, Target or Version; no formal Check closure, canonical adoption or Version Review.
- Do not modify the frozen method registry.
- Do not infer effective inheritance from base_blueprint alone.

## Return
Return a compact typed drone_base projection, optional exact base_drone.lua static projection, relation map, independent positive/negative controls, execution evidence, unknowns and readback. Candidate return only.
