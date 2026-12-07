from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


def load(name: str) -> dict:
    return json.loads(Path(name).read_text(encoding="utf-8"))


def locator(py: dict, key: str) -> dict:
    return py["targets"][key]["locator"]


def contexts(py: dict, key: str) -> list[dict]:
    return py["consumers"][key]["selected"]


def compact_native(py: dict, key: str) -> dict:
    rows = []
    for root in py["targets"][key]["roots"]:
        rows.append({"ordinal": root["ordinal"], "native_name": root.get("native_name"), "line_start": root["line_start"], "line_end": root["line_end"], "building_desc": root.get("building_desc"), "building_fields": root.get("building_fields"), "costs": root.get("costs"), "resource_converter": root.get("resource_converter"), "resource_converter_claims": root.get("resource_converter_claims")})
    return {"locator": locator(py, key), "line_count": py["targets"][key]["line_count"], "roots": rows}


def main() -> None:
    py, ps, cmp = load("G01_R2_PYTHON.json"), load("G01_R2_POWERSHELL.json"), load("G01_R2_COMPARE.json")
    hits = py["keyword_search"]["hits"]
    term_counts = Counter(term for hit in hits for term in hit["terms"])
    cost_api_hits = [h for h in hits if any(t in h["terms"] for t in ("PayRepairCosts", "OperateSellCosts"))]
    evidence = {
        "status": "pass" if py["status"] == ps["status"] == cmp["status"] == "pass" else "fail",
        "delivery": "ARC-06 / T04 / G01-CONSTRUCTION R2",
        "fixed_request": {"repository": "s10459020/generic_game_knowledge", "branch": "handoff/arc-06", "commit": "fb2a83a00f6bd2d272879eb91fa361a41920f9dd", "path": "handoffs/T04/G01-CONSTRUCTION/REQUEST.md", "supersedes": "48d4153536b846b2e8b88a58a898964dbb786fa2"},
        "historical_baseline": "d692e1340b98d41e8a34832792505beadbb24a93",
        "authority": {"main_agents_commit": "dea2fa3c610c2f94d1771c5ca98eee095170f51b"},
        "revision": py["revision"],
        "obligations": {
            "O02": {"status": "partial", "sources": ["K00", "K03", "K02", "K03L3", "00_creator", "04_creator", "00_base", "04_base"], "observation": "Carbonium Factory and same-name pack definition projections expose BuildingDesc identity, require headquarters and default cost blocks; level-2/3 definitions expose base_blueprint and buildable=0. The 00/04 creator and base consumers are distinct hashed versions with small static differences. No loader selection or pack precedence rule was observed.", "context": {"native": {k: compact_native(py, k) for k in ("K00", "K03", "K02", "K03L3")}, "consumers": {k: contexts(py, k) for k in ("00_creator", "04_creator", "00_base", "04_base")}}, "verification": "Both independent methods matched all 17 target locators and consumer contexts.", "limitation": "Effective mode/definition remains unresolved; 03 is not assumed to override 00."},
            "O03": {"status": "partial", "sources": ["K00", "K03", "K02", "K03L3", "research_00", "research_03", "research_04", "building_exists"], "observation": "The native projections expose require headquarters; K00/K03/K02/K03L3 expose resource_requirement carbon_vein. All three research-tree copies contain basic_structures requiring buildings_handling and awarding the Carbonium Factory, while building_exists.lua calls HasBuildingWithBp. No acquired-research or runtime initial-state fact is available.", "context": {"native": {k: compact_native(py, k) for k in ("K00", "K03", "K02", "K03L3")}, "research": py["research"], "consumer": contexts(py, "building_exists")}, "verification": "Python block parser and PowerShell line read matched source locators and target contexts.", "limitation": "Prerequisite/unlock references are static candidates; initial state and engine enforcement remain unknown."},
            "O04": {"status": "partial", "sources": ["K00", "P00", "K02", "K03L3", "ghost"], "observation": "Observed default cost claims are K00/K03 carbonium 50, P00 carbonium 100 plus steel 20, K02 carbonium 150 and K03L3 carbonium 400. Ghost status reflection exposes missing_resources and separate CBF flags before BuildBuildingRequest. The keyword scan found PayRepairCosts/OperateSellCosts only in repair/sell tools, not a construction payment call.", "context": {"native": {k: compact_native(py, k) for k in ("K00", "P00", "K02", "K03L3")}, "consumer": contexts(py, "ghost"), "unrelated_cost_api_hits": cost_api_hits}, "verification": "Native fields and ghost contexts were independently matched; payment search was bounded to Lua members and recorded with locators.", "limitation": "Definition cost is not proof of payment, reservation, refund, or quantity semantics; BuildBuildingRequest engine handling is unavailable."},
            "O05": {"status": "partial", "sources": ["ghost", "00_creator", "04_creator", "00_base", "04_base"], "observation": "ghost.lua calls CheckGhostFloorStatus/CheckGhostBuildingStatus, interprets CBF_CAN_BUILD/CBF_ONE_GRID_FLOOR/CBF_OVERRIDES and queues BuildBuildingRequest. Creator/base consumers use build_started, collision/floor candidates, IsBuildingSpaceOccupied, wait_for_space, EnablePhysics and timer pause/resume.", "context": {"ghost": contexts(py, "ghost"), "creator_00": contexts(py, "00_creator"), "creator_04": contexts(py, "04_creator"), "base_00": contexts(py, "00_base"), "base_04": contexts(py, "04_base")}, "verification": "Python and PowerShell selected contexts matched after duplicate-line normalization.", "limitation": "The engine's placement predicate, request dispatch and world-state result are not statically exposed."},
            "O06": {"status": "partial", "sources": ["K00", "P00", "00_creator", "04_creator", "00_base", "04_base"], "observation": "Creator versions call BuildingService:CalculateBuildTime and read a building_time fallback; the 00 version calls the service with parent while 04 passes parent and owner. Base versions call CalculateBuildTime; creator progress is current duration divided by state duration limit and fast-forward adds event delta time.", "context": {"native": {k: compact_native(py, k) for k in ("K00", "P00")}, "creator_00": contexts(py, "00_creator"), "creator_04": contexts(py, "04_creator"), "base_00": contexts(py, "00_base"), "base_04": contexts(py, "04_base")}, "verification": "Independent method matched both creator/base locators and selected lines.", "limitation": "No unit interpretation is asserted; token 10 is not treated as seconds and service-side multipliers/semantics are not resolved."},
            "O07": {"status": "unresolved", "sources": ["ghost", "00_base", "04_base"], "observation": "The only directly visible pre-action resource signal is missing_resources in the ghost status object; the base lifecycle contains resource granted/missing event handlers but no construction cost deduction call in the bounded consumers. Payment state transition is engine-side or outside the checked direct path.", "context": {"ghost": contexts(py, "ghost"), "base_00": contexts(py, "00_base"), "base_04": contexts(py, "04_base"), "search_terms": py["keyword_search"]["terms"], "term_counts": dict(term_counts)}, "verification": "Independent static read plus bounded Lua keyword scan; unrelated repair/sell APIs are retained as negative qualification.", "limitation": "No payment success/failure mutation, reservation, refund, or quantity semantics can be claimed."},
            "O08": {"status": "partial", "sources": ["00_base", "04_base", "00_creator", "04_creator", "construct_objective"], "observation": "Base consumers register BuildingBuildEndEvent and test BuildingService:IsBuildingFinished before queuing InteractiveComponent recreation; creators exit the building state at progress >=1 or reflected mode==2 and recreate mesh/skeleton components. construct_building.lua counts finished buildings by type/blueprint/name and finishes an objective at progress_max.", "context": {"base_00": contexts(py, "00_base"), "base_04": contexts(py, "04_base"), "creator_00": contexts(py, "00_creator"), "creator_04": contexts(py, "04_creator"), "objective": contexts(py, "construct_objective")}, "verification": "Independent context comparison passed; no runtime event observation performed.", "limitation": "Event ordering, instance creation truth, activation ordering and completion side effects remain unknown."},
        },
        "source_locators": {k: locator(py, k) for k in py["targets"]},
        "same_name_diff": py["same_name_diff"],
        "independent_verification": cmp,
        "search_summary": {"keyword_counts": dict(term_counts), "cost_api_hits": cost_api_hits, "negative_qualification": py["payment_search_summary"]["negative_qualification"]},
        "limitations": ["No gameplay, Lua execution, game modification, exhaustive extraction, native payload publication, private path or engine reverse engineering.", "Static candidates are not promoted to runtime truth.", "No concrete initial state or complete construction path is manufactured."],
    }
    Path("G01_R2_EVIDENCE.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": evidence["status"], "obligations": {k: v["status"] for k, v in evidence["obligations"].items()}, "sources": len(evidence["source_locators"])}, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if evidence["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

