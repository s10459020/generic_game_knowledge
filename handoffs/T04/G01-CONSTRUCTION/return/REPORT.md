# ARC-06 T04 G01 — Construction mechanism research

Status: PASS for the bounded static delivery; runtime-complete construction truth is not claimed where the fixed request prohibits the required observation.

## Authority and scope

The fixed source was `handoffs/T04/G01-CONSTRUCTION/REQUEST.md` at commit `48d4153536b846b2e8b88a58a898964dbb786fa2` on `handoff/arc-06`. Main authority was read first: AGENTS commit `dea2fa3c610c2f94d1771c5ca98eee095170f51b` and ACTIVE commit `12a09f467b4892d113b803cbbbf97780ee3bb7c2`.

The work is limited to the requested construction slice: selected native definitions, direct construction consumers, research prerequisites/awards, same-name native comparison, and independent static verification. No gameplay, Lua execution, game modification, external guide, or engine reverse engineering was performed. No native payload or private local path is returned.

## Revision and source identity

Observed local revision: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`.

Selected members were read exactly once by each independent method. The public evidence records archive, member, occurrence, central-directory index, byte count, and SHA-256. The three native definitions are K00 Carbonium Factory, K03 same-name Carbonium Factory, and P00 biomass powerplant. Direct consumers are `lua/buildings/building_creator.lua` and `lua/buildings/building_base.lua`; the research source is `scripts/research/research_tree.rt`.

## Construction mechanism evidence

1. Native definition: the selected building definitions expose a `BuildingDesc` default configuration with `building_time`, cost claims, and `require "headquarters"`. The K00/K03 selected projections retain the observed cost/time and reference fields; P00 provides a comparison object with its own cost values. These are definition claims, not proof of runtime payment or timing semantics.
2. Blueprint availability: `basic_structures` has a `buildings_handling` requirement and awards `buildings/resources/carbonium_factory` at the reported node range. `basic_energy_production` has the same prerequisite and awards `buildings/energy/plant_biomass_powerplant`. The bounded parse also retained all six relevant nodes found by the rule, including the direct `buildings_handling` node.
3. Start and timing: `building_base.lua` registers `StartBuildingEvent`, `BuildingBuildEvent`, and `BuildingBuildEndEvent`, and calls `BuildingService:CalculateBuildTime`. `building_creator.lua` has a `BuildingService:CalculateBuildTime` path, a `building_time` fallback, GUI timer pause/resume around `wait_for_space`, `build_started` inspection, progress calculation, and a build-state completion branch.
4. Spatial/action candidates: the creator slice contains floor/collision-related setup and `wait_for_space`/`build_started` state handling. This is sufficient to identify the static candidate path, but not the engine predicate, actual placement decision, or resulting world state.
5. Completion candidates: `BuildingBuildEndEvent`, `BuildingService:IsBuildingFinished`, and finished-building component recreation are present in the base consumer. The event ordering and engine result are not established statically.

## Same-name difference

The exact line comparison found one non-equal opcode: K00 has an empty line at 138, while K03 inserts a `ResistanceComponent` block at lines 138–141 with projected field `quicksand = "0"`. The line counts are 425 and 428. The full native bytes are intentionally not included.

## Required boundaries and unresolved items

The following are explicitly unresolved rather than inferred: effective pack-precedence definition/mode, runtime resource reservation/deduction/refund, research completion/initial possession state, engine placement predicate, event ordering, and a concrete runtime initial state. The static result must not be read as proof that `building_time` is seconds, that a missing field is zero, or that a matching script establishes the complete mechanism.

The reusable slice is the static relation among `BuildingDesc`, `BuildingService:CalculateBuildTime`, the `building_time` fallback, construction event names, and research prerequisite/award relationships. Costs, pack-specific additions, and engine behavior remain object- or runtime-specific.

Machine-readable evidence and independent checks are in `EVIDENCE.json`. Execution and collaboration records are in `EXECUTION.md` and `COLLABORATION.md`.

