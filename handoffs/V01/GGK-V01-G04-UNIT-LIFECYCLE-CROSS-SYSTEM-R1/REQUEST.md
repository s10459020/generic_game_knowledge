# GGK-V01-G04-UNIT-LIFECYCLE-CROSS-SYSTEM-R1

## Delivery identity
- delivery_id: GGK-V01-G04-UNIT-LIFECYCLE-CROSS-SYSTEM-R1
- project/version: GGK / V01
- existing Tasks: GGK/V01-03, GGK/V01-04, GGK/V01-06, GGK/V01-07, GGK/V01-11
- branch: handoff/arc-06
- return: handoffs/V01/GGK-V01-G04-UNIT-LIFECYCLE-CROSS-SYSTEM-R1/return/

## Purpose
Deepen the already returned Unit Entity sample into a bounded static lifecycle and cross-system relation model. The receiver review shows that unit properties are split across concrete EntityBlueprints and base_blueprints, and that several direct scripts/templates/references remain unconsumed.

## Fixed inputs
- AppID/BuildID: 780310 / 22623738
- Source anchor: 8cbc5f11b48cff1674ab6c081227b475f8b418b0
- T20 catalog commit/index: 94b7a1e23baf1fb25a9b8838d08840aa85765950 / 92b771662f2a9ded60607ac73ec76ab7c025425d
- Reuse the exact archive pins and frozen R14 method registry from the prior fixed REQUEST:
  GGK-V01-G04-UNIT-ENTITY-MODIFIER-R1 @ ae829d6aa3b280126b3882868c0bbaf5232c2f0f
- Reuse its returned projections at payload commit 2ef4a751b36e1f103066d7b908133b1b6cb19748 and receiver review in Library; do not re-read the 13 native members.

## Bounded work
1. Statically inspect only these six Lua files directly referenced by the selected EntityBlueprints:
   - lua/units/ground/bomogan.lua
   - lua/units/ground/bomogan_bomb.lua
   - lua/units/ground/phirian.lua
   - lua/units/air/bitrid.lua
   - lua/units/air/repellent_drone.lua
   - lua/units/skills/resurrect.lua
2. Resolve exact direct references from the existing projections: unresolved base_blueprint targets (phirian_base, darnot_base, drone_base); resurrect summon_bp and biome_override unit targets; projectile/attack child references; state-machine template names; loot_award/effect/damage references only where the existing catalog or a direct source reference identifies an exact target.
3. Build a typed relation map from unit identity → base/child/script/template/projectile/loot/effect/biome/summon/damage references. Preserve source archive/member/occurrence/hash, owner path and source span for each claim. Reuse already-consumed spawner-egg knowledge rather than re-extracting it.
4. Describe only static lifecycle evidence found in the exact scripts and definitions. Distinguish unit health/destruction, projectile lifetime, summon/resurrection configuration and observed script control flow.

## Boundaries
- Resolve only exact direct references or already indexed targets; no full archive/token search and no all-unit census.
- Keep pack00/pack03 identities separate; do not infer effective loader precedence.
- Do not infer runtime behavior, damage formulas, effective inheritance or gameplay effects from names or static declarations alone.
- Keep entity_mods.dat applicability to units UNKNOWN unless new exact consumer/reference evidence appears; do not reopen its generic search.
- No runtime, game launch/modification, binary inspection or raw proprietary body publication.
- No new Goal, Task, Check, Target or Version; no formal Check closure or canonical adoption.

## Return
Return one compact structured lifecycle/cross-system projection, independent positive/negative controls, execution/limitations and readback evidence. Preserve unresolved relations explicitly.
