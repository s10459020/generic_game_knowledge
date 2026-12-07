# ARC-06 T04 G01-CONSTRUCTION R2 — local evidence bundle

Status: PASS for the R2 engineering/evidence delivery. O02–O08 are indexed below with static evidence, qualifications, and checked-but-unresolved gaps. This is not a complete mechanism conclusion and does not manufacture a runtime initial state.

## Fixed authority

The fixed source is `handoffs/T04/G01-CONSTRUCTION/REQUEST.md` at commit `fb2a83a00f6bd2d272879eb91fa361a41920f9dd`, which supersedes the R1 request at `48d4153536b846b2e8b88a58a898964dbb786fa2`. The historical evidence baseline named by R2 is `d692e1340b98d41e8a34832792505beadbb24a93`. Main `AGENTS.md` was read at `dea2fa3c610c2f94d1771c5ca98eee095170f51b`.

Observed revision is AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`.

## Evidence coverage

The bundle uses 17 exact native/script locators, including both 00 and 04 versions of `building_creator.lua` and `building_base.lua`, the 00-pack ghost/build-objective/research helper paths, 00/03/04 research trees, Carbonium Factory base/level definitions, and P00. The public result contains locators, hashes, line/block positions, selected contexts, rule relationships, and negative qualifications only; no native payloads or private paths.

### O02 — mode, definition selection, precedence

K00 and K03 expose the same Carbonium Factory identity and default definition projection. K02 and K03L3 expose `base_blueprint` links to the preceding level and `buildable "0"`. The 00 and 04 construction consumers are distinct source members with different hashes and small static differences, including the `CalculateBuildTime` call signature. No loader selection or pack precedence rule is visible in the checked source, so 03-overrides-00 is not assumed.

### O03 — requirements and unlock references

The native projections expose `require "headquarters"`; K00/K03/K02/K03L3 also expose `resource_requirement "carbon_vein"`. All three research-tree copies contain `basic_structures` requiring `buildings_handling` and awarding the Carbonium Factory, and the bounded `building_exists.lua` helper calls `BuildingService:HasBuildingWithBp`. These are static references. Research-acquired state and a concrete initial state are unavailable.

### O04 — cost, payment/check, identity and quantity

Observed default definition cost claims are K00/K03 carbonium 50, P00 carbonium 100 plus steel 20, K02 carbonium 150, and K03L3 carbonium 400. The native `ResourceConverterDesc` blocks are retained as a separate class of evidence: for example, K00 contains energy 20 and carbon_vein 1 inputs and carbonium 1 output; this is not treated as construction payment. `ghost.lua` exposes `missing_resources` in the result of the building-status check. The bounded keyword scan found `PayRepairCosts` and `OperateSellCosts` only in repair/sell paths, not a construction payment call. Payment/reservation/refund and quantity semantics remain engine-side or unresolved.

### O05 — construction command, placement checks, action conditions

`ghost.lua` calls `BuildingService:CheckGhostFloorStatus` or `CheckGhostBuildingStatus`, interprets CBF status flags, and queues `BuildBuildingRequest`. The creator/base consumers expose `build_started`, floor/collision candidates, `IsBuildingSpaceOccupied`, `wait_for_space`, `EnablePhysics`, and GUI timer pause/resume. This establishes a static request/check candidate path, not the engine predicate or world-state result.

### O06 — duration, units, progress

Both creator variants call `BuildingService:CalculateBuildTime` and have a `building_time` fallback. The 00 creator passes parent; the 04 creator passes parent and owner. The base variants call the service, while creator progress is derived from current state duration and the fast-forward event contributes delta time. No unit interpretation is made: token `10` is not declared to be seconds, and service-side multipliers remain unresolved.

### O07 — observable payment/state update

The static path exposes `missing_resources` before the build request and lifecycle resource-granted/resource-missing handlers in the base consumer, but no direct construction deduction or payment-success mutation was found in the bounded Lua search. Repair/sell APIs are recorded as unrelated negative evidence. No payment transaction, reservation, refund, or failure-state truth is claimed.

### O08 — completion event, instance/state effects

The base variants register `BuildingBuildEndEvent` and test `BuildingService:IsBuildingFinished` before queuing `RecreateComponentFromBlueprintRequest` for `InteractiveComponent`. The creator variants exit the building state at progress ≥ 1 or reflected mode 2 and recreate mesh/skeleton components. `construct_building.lua` counts finished buildings by type/blueprint/name and completes an objective at `progress_max`. Runtime event ordering and completion side effects remain unavailable.

## Independent verification

Python stdlib ZIP/block parsing and a separate PowerShell/.NET `ZipArchive` read independently matched all 17 locators, fixed fingerprints, consumer contexts, research locators, and required O02–O08 candidate contexts. The exact K00/K03 line comparison still reports one projected inserted `ResistanceComponent` block with `quicksand=0`; no 03 precedence claim is made.

See `G01_R2_EVIDENCE.json` for the machine-readable obligations, `G01_R2_EXECUTION.md` for commands/results, and `G01_R2_COLLABORATION.md` for the collaboration record.

