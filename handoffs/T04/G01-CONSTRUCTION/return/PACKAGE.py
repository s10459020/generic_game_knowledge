from __future__ import annotations

import json
from pathlib import Path


def load(name: str) -> dict:
    return json.loads(Path(name).read_text(encoding="utf-8"))


def main() -> None:
    py, ps, cmp, diff = (load(x) for x in ("G01_PYTHON.json", "G01_POWERSHELL.json", "G01_COMPARE.json", "G01_DIFF.json"))
    native = {k: {"locator": v["locator"], "roots": v["roots"], "claims": v["claims"]} for k, v in py["native"].items()}
    evidence = {
        "status": "pass" if all(x.get("status") == "pass" for x in (py, ps, cmp, diff)) else "fail",
        "delivery": "ARC-06 / T04 / G01-CONSTRUCTION",
        "fixed_request": {"repository": "s10459020/generic_game_knowledge", "branch": "handoff/arc-06", "commit": "48d4153536b846b2e8b88a58a898964dbb786fa2", "path": "handoffs/T04/G01-CONSTRUCTION/REQUEST.md"},
        "authority_read": {"main_agents_commit": "dea2fa3c610c2f94d1771c5ca98eee095170f51b", "main_active_commit": "12a09f467b4892d113b803cbbbf97780ee3bb7c2", "note": "The fixed REQUEST governs this delivery scope; no ACTIVE item was broadened."},
        "revision": py["revision"],
        "scope": py["scope"],
        "native_observations": native,
        "native_same_name_diff": diff,
        "research_observations": {"locator": py["research"]["locator"], "relevant_nodes": py["research"]["relevant_nodes"]},
        "construction_consumers": py["consumers"],
        "construction_path": [
            {"step": "definition", "evidence": "native_static", "finding": "The selected building definitions expose a BuildingDesc configuration with a default entry, building_time, cost claims and require \"headquarters\"; the exact effective definition is not resolved across all pack precedence layers."},
            {"step": "blueprint_availability", "evidence": "research_static", "finding": "basic_structures requires buildings_handling and awards buildings/resources/carbonium_factory; basic_energy_production requires buildings_handling and awards buildings/energy/plant_biomass_powerplant."},
            {"step": "start_and_timer", "evidence": "consumer_static", "finding": "building_base registers StartBuildingEvent, BuildingBuildEvent and BuildingBuildEndEvent and calls BuildingService:CalculateBuildTime; building_creator has a BuildingService calculation path plus a data building_time fallback, GUI timer pause/resume, build_started observation and progress state."},
            {"step": "placement_and_spatial_state", "evidence": "partial_static", "finding": "The bounded creator slice contains floor/collision and wait_for_space/build_started candidates, but the engine predicate and actual placement state transition are unavailable."},
            {"step": "payment", "evidence": "unavailable", "finding": "The bounded native and consumer observations establish cost fields but do not establish the runtime resource deduction, reservation, refund or failure transaction."},
            {"step": "completion", "evidence": "partial_static", "finding": "BuildingBuildEndEvent, BuildingService:IsBuildingFinished and a finished-building component recreation path are present as candidates; runtime event ordering and engine truth are not proven."},
            {"step": "concrete_initial_state", "evidence": "unavailable", "finding": "No actual runtime initial state is asserted because gameplay, engine observation and Lua execution are prohibited by the fixed REQUEST."},
        ],
        "reusability": {"shared_static_candidates": ["BuildingDesc lookup", "BuildingService:CalculateBuildTime", "building_time fallback", "StartBuildingEvent/BuildingBuildEndEvent lifecycle", "research prerequisite/award relationship"], "object_specific": ["native cost values", "blueprint award", "03-pack ResistanceComponent addition", "actual engine resolution and payment behavior"]},
        "independent_verification": cmp,
        "limitations": ["No native payload or private filesystem path is included.", "No gameplay, Lua execution, modification, external guide or engine reverse engineering was performed.", "The delivery is a bounded static mechanism slice; it does not claim a complete runtime truth table where evidence is unavailable."],
    }
    Path("G01_EVIDENCE.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "native_cases": len(native), "research_nodes": len(py["research"]["relevant_nodes"]), "independent_checks": cmp["checks"]}, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if evidence["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

