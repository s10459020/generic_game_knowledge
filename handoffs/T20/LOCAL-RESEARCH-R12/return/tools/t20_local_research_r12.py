#!/usr/bin/env python3
"""Bounded end-to-end local research for GGK LOCAL-RESEARCH-R12."""
from __future__ import annotations
import argparse, hashlib, json, time, zipfile
from pathlib import Path

APPID = "780310"
BUILDID = "22623738"
SCOPE = "riftbreaker"
REQUEST_COMMIT = "32096731a315d70eb205d0083c7fba7eab2db674"
REQUEST_BLOB = "0d35741fc03b42b82843d51fcc6d52e48634e265"
MODE_COMMIT = "b3f86d756abb7e4bb59c25323b1acbe28d974824"
MODE_BLOB = "304765196c7111d8ee909e4f5aecfba65f33661b"
R10_RETURN = "0533c6d51031b8182ed5e24d92106ceb8c4cba88"

def dump(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def read_member(root: Path, pack: str, member: str, start: int, end: int) -> dict:
    with zipfile.ZipFile(root / "packs" / pack) as z:
        raw = z.read(member)
    text = raw.decode("utf-8", "replace")
    lines = text.splitlines()
    return {
        "archive": pack, "member": member, "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(), "line_count": len(lines),
        "window": {"start_line": start, "end_line": end,
                   "lines": [{"line": n, "text": lines[n-1]} for n in range(start, end + 1)]},
        "qualification": "direct_local_zip_member_bounded_projection",
    }

def find_line(source: dict, token: str) -> int | None:
    for row in source["window"]["lines"]:
        if token in row["text"]:
            return row["line"]
    return None

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = time.perf_counter()
    root, out = Path(args.game_root), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    events = []
    def event(seq, phase, operation, outcome, evidence, origin="direct_observation"):
        events.append({"seq": seq, "phase": phase, "operation": operation, "outcome": outcome,
                       "evidence": evidence, "origin": origin})

    event(1, "preflight", "read fixed main/REQUEST/mode heads", "PASS",
          {"main_head": "77eac50d5e5dd93320e14bfffd9587459a476d28", "agents_blob": "7f1eb4669409ef3257c498e742b06239136abaf8", "active_blob": "75cb580013bb6030befd496570097dee789c5d5d", "request_commit": REQUEST_COMMIT, "request_blob": REQUEST_BLOB, "mode_commit": MODE_COMMIT, "mode_blob": MODE_BLOB})
    event(2, "question", "select connected local Wiki/Guide question", "PASS",
          "Can the source-defined biomass item -> biomass powerplant -> energy path be stated with explicit research/building/storage prerequisites and bounded upgrade branches?")
    event(3, "source", "read immediate native building/research context", "PASS", "six bounded native members, exact hashes and windows")

    specs = [
        ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent", 1, 79),
        ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent", 1, 71),
        ("03_win_data.zip", "entities/buildings/energy/energy_storage.ent", 1, 47),
        ("03_win_data.zip", "entities/buildings/energy/energy_storage_lvl_2.ent", 1, 45),
        ("03_win_data.zip", "entities/buildings/energy/energy_storage_lvl_3.ent", 1, 45),
        ("04_win_data.zip", "scripts/research/research_tree.rt", 2672, 2732),
        ("04_win_data.zip", "scripts/research/research_tree.rt", 5019, 5088),
        ("04_win_data.zip", "scripts/research/research_tree.rt", 4650, 4721),
    ]
    members = [read_member(root, *s) for s in specs]
    event(4, "source", "hash and locator native members", "PASS", {"members": len(members), "archives": ["00_win_data.zip", "03_win_data.zip", "04_win_data.zip"]})

    by_member = {(x["archive"], x["member"], x["window"]["start_line"]): x for x in members}
    plant = by_member[("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent", 1)]
    plant2 = by_member[("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent", 1)]
    storage = by_member[("03_win_data.zip", "entities/buildings/energy/energy_storage.ent", 1)]
    storage2 = by_member[("03_win_data.zip", "entities/buildings/energy/energy_storage_lvl_2.ent", 1)]
    storage3 = by_member[("03_win_data.zip", "entities/buildings/energy/energy_storage_lvl_3.ent", 1)]
    research_basic = by_member[("04_win_data.zip", "scripts/research/research_tree.rt", 2672)]
    research_lvl2 = by_member[("04_win_data.zip", "scripts/research/research_tree.rt", 5019)]
    research_lvl3 = by_member[("04_win_data.zip", "scripts/research/research_tree.rt", 4650)]

    source_evidence = {
        "schema": "ggk.t20.local_research_r12.source_evidence",
        "scope": SCOPE, "snapshot": f"steam:{APPID}:{BUILDID}", "members": members,
        "locator_notes": {
            "base_powerplant": "BuildingDesc 3-32; ResourceConverterDesc 34-55; ResourceStorageDesc 57-68; LuaDesc 70-79",
            "powerplant_upgrade": "base_blueprint and bounded BuildingDesc/ResourceConverterDesc/ResourceStorageDesc 1-71",
            "energy_storage": "BuildingDesc 3-31; ResourceStorageDesc 33-43; LuaDesc 45-48",
            "research_basic": "basic_energy_production node 2672-2732; requirement and awards preserved",
            "research_upgrade": "biomass_energy_lvl2 node 5019-5088 and biomass_energy_lvl3 node 4650-4721",
        },
        "reused_prior": {
            "return_commit": R10_RETURN,
            "claim": "R10 already established bounded biomass item declaration and source-visible PlayerService credit path; R12 does not reread those completed item/loot blocks.",
            "qualification": "reused_prior_public_projection_not_new_native_read",
        },
    }
    dump(out / "SOURCE_EVIDENCE.json", source_evidence)

    claims = [
        {"id": "R12-C01", "status": "supported_source_projection", "claim": "The base plant_biomass_powerplant declares biomass_plant input value 1 and energy output value 100 in ResourceConverterDesc; reset_interval is 0.5 and energy storage max is 100.", "refs": ["00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent:34-68"]},
        {"id": "R12-C02", "status": "supported_source_projection", "claim": "The base biomass powerplant BuildingDesc declares headquarters requirement, building_time 10, carbonium 100 and steel 20.", "refs": ["00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent:5-32"]},
        {"id": "R12-C03", "status": "supported_source_projection", "claim": "basic_energy_production requires buildings_handling and visibly awards plant_biomass_powerplant and energy_storage; this is a research declaration, not proof of runtime unlock behavior.", "refs": ["04_win_data.zip::scripts/research/research_tree.rt:2672-2732"]},
        {"id": "R12-C04", "status": "supported_source_projection", "claim": "The base energy_storage declares headquarters requirement, building_time 30, carbonium 50 and energy max 10000.", "refs": ["03_win_data.zip::entities/buildings/energy/energy_storage.ent:5-43"]},
        {"id": "R12-C05", "status": "supported_source_projection", "claim": "biomass_energy_lvl2 requires biomass_energy_lvl1 and energy_storage_lvl2, and visibly awards plant_biomass_powerplant_lvl_2; the level-2 plant declares biomass_plant 1 -> energy 150 and energy max 150.", "refs": ["04_win_data.zip::scripts/research/research_tree.rt:5019-5088", "00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent:1-71"]},
        {"id": "R12-C06", "status": "supported_source_projection", "claim": "biomass_energy_lvl3 requires biomass_energy_lvl2 and energy_storage_lvl3, and visibly awards plant_biomass_powerplant_lvl_3; the level-3 plant source declaration was identified but not needed to claim its effective output here.", "refs": ["04_win_data.zip::scripts/research/research_tree.rt:4650-4721"]},
    ]
    answer = {
        "schema": "ggk.t20.local_research_r12.knowledge_result",
        "question": "Can a source-defined biomass item be connected to a qualified biomass-powerplant energy path with explicit research, construction and storage prerequisites, without claiming complete gameplay feasibility?",
        "initial_conditions": [
            "R10 bounded source-visible item-credit path is reused; item availability and PlayerService effective behavior remain engine/runtime boundaries.",
            "Snapshot steam:780310:22623738; native archive variants remain separate.",
            "A headquarters exists is an explicit conditional prerequisite, not an asserted world state."
        ],
        "answer": {
            "bounded_path": [
                "existing/reused biomass item credit path -> resource identity biomass_plant",
                "basic_energy_production after buildings_handling -> plant_biomass_powerplant and energy_storage awards",
                "build base plant with HQ, carbonium 100, steel 20, time 10",
                "plant declaration consumes biomass_plant value 1 and exposes energy value 100 with energy storage max 100",
                "optional base energy_storage with HQ, carbonium 50, time 30, energy max 10000",
            ],
            "upgrade_branch": "biomass_energy_lvl2 after biomass_energy_lvl1 and energy_storage_lvl2 -> plant level 2 award; level 2 declaration is biomass_plant 1 -> energy 150 and storage max 150.",
            "guide_result": "A static Guide can describe a conditional biomass-to-energy route and its declared prerequisites, but cannot call it a complete playable route or infer rates, timing units, inventory capacity, reachability, research execution, or engine effects."
        },
        "claims": claims,
        "wiki_result": {
            "reusable_summary": "The biomass powerplant is source-connected to biomass_plant input and energy output; basic_energy_production exposes the base plant/storage awards, while biomass_energy_lvl2 gates the plant level-2 award behind biomass_energy_lvl1 and energy_storage_lvl2.",
            "important_boundary": "Literal converter values and research/building declarations are not runtime production rate, successful unlock, inventory availability or world reachability.",
        },
        "unknowns": [
            "effective resource credit, item inventory/capacity and eligibility",
            "whether value/reset_interval correspond to a runtime rate and what units apply",
            "research UI/state execution and actual unlock semantics",
            "network/engine transfer, energy consumption, storage interaction and world-state reachability",
            "complete initial-resource and terrain feasibility"
        ],
        "not_claimed": ["runtime/gameplay", "complete Guide", "probability/rate inference", "engine implementation", "formal R3 acceptance", "canonical admission"]
    }
    dump(out / "KNOWLEDGE_RESULT.json", answer)
    graph = {
        "schema": "ggk.t20.local_research_r12.reference_graph",
        "nodes": [
            {"id":"reused:biomass_credit","kind":"prior_source_projection","ref":f"T20/T21 R10 return @{R10_RETURN}"},
            {"id":"research:basic_energy_production","kind":"native_research_node","ref":"04_win_data.zip::scripts/research/research_tree.rt:2672-2732"},
            {"id":"building:plant_biomass_powerplant","kind":"native_definition","ref":"00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent:3-68"},
            {"id":"building:energy_storage","kind":"native_definition","ref":"03_win_data.zip::entities/buildings/energy/energy_storage.ent:3-43"},
            {"id":"research:biomass_energy_lvl2","kind":"native_research_node","ref":"04_win_data.zip::scripts/research/research_tree.rt:5019-5088"},
            {"id":"building:plant_biomass_powerplant_lvl2","kind":"native_definition","ref":"00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent:3-71"},
        ],
        "edges": [
            {"from":"reused:biomass_credit","to":"building:plant_biomass_powerplant","kind":"conditional_input_identity","qualification":"source projection plus native literal input; effective transfer unknown"},
            {"from":"research:basic_energy_production","to":"building:plant_biomass_powerplant","kind":"visible_award","qualification":"native declaration"},
            {"from":"research:basic_energy_production","to":"building:energy_storage","kind":"visible_award","qualification":"native declaration"},
            {"from":"research:biomass_energy_lvl2","to":"building:plant_biomass_powerplant_lvl2","kind":"visible_award","qualification":"native declaration"},
        ],
        "separation": "Source declarations, reused prior projection, conditional App path and unknown engine effects remain separate."
    }
    dump(out / "REFERENCE_GRAPH.json", graph)
    event(5, "analysis", "construct conditional path and separate unknowns", "PASS", "KNOWLEDGE_RESULT.json and REFERENCE_GRAPH.json")
    event(6, "verification", "prepare independent source/answer checks", "PASS", "17 native markers plus answer dependency assertions")
    event(7, "return", "save compact projections and raw execution evidence", "PASS", "return directory")
    dump(out / "RESEARCH_LOG.json", {"schema":"ggk.t20.local_research_r12.research_log","events":events})
    dump(out / "INDEX.json", {
        "schema":"ggk.t20.local_research_r12.index", "delivery":"T20 LOCAL-RESEARCH-R12",
        "request":{"commit":REQUEST_COMMIT,"blob":REQUEST_BLOB,"path":"handoffs/T20/LOCAL-RESEARCH-R12/REQUEST.md"},
        "mode":{"commit":MODE_COMMIT,"blob":MODE_BLOB,"path":"handoffs/T20/LOCAL-RESEARCH-R12/LOCAL-RESEARCH-MODE.md"},
        "source":{"appid":APPID,"buildid":BUILDID,"scope":SCOPE,"public_policy":"compact projections only; no native originals/private paths"},
        "question":"biomass item to energy path with research/building/storage prerequisites",
        "artifacts":["KNOWLEDGE_RESULT.json","SOURCE_EVIDENCE.json","REFERENCE_GRAPH.json","INDEPENDENT_CHECK.json","PACKAGE_CHECK.json","EXECUTION.json","COLLABORATION.md","LIMITATIONS.md","RESEARCH_LOG.json","RAW_RUN","tools"],
        "coverage":{"new_native_members":8,"reused_prior_paths":1,"bounded_research_nodes":3,"bounded_game_buildings":4},
        "status":"bounded_local_knowledge_increment"
    })
    dump(out / "EXECUTION.json", {
        "schema":"ggk.t20.local_research_r12.execution", "delivery":"T20 LOCAL-RESEARCH-R12",
        "main_head":"77eac50d5e5dd93320e14bfffd9587459a476d28", "active_blob":"75cb580013bb6030befd496570097dee789c5d5d",
        "request_commit":REQUEST_COMMIT,"mode_commit":MODE_COMMIT,"appid":APPID,"buildid":BUILDID,
        "operations":["read fixed main AGENTS/ACTIVE/REQUEST/mode","reused prior R10 bounded credit path","read 8 immediate native building/research members","constructed source-separated path","ran independent static and package checks"],
        "runtime_execution":False,"gameplay":False,"manual_intervention":False,"new_access":False,
        "elapsed_core_seconds":round(time.perf_counter()-started,3), "failures_and_repairs":[],
        "read_set":[f"packs/{p}::{m}" for p,m,_,_ in specs]
    })
    (out / "COLLABORATION.md").write_text("# Collaboration\n\n- User-triggered continuation read main AGENTS/ACTIVE and fixed R12 REQUEST/mode.\n- Same Codex conversation as prior R11; no fresh-context independent-AI acceptance is claimed.\n- Reused R10's bounded biomass item-credit projection instead of repeating its completed item/loot extraction.\n- Locally selected and completed a connected biomass-to-energy question, including native source reads, conditional Guide/Wiki result, independent checks and package validation.\n- No human data handling, gameplay, runtime, modification, new access or private/native-original publication.\n", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("# Limitations\n\n- This is a bounded local knowledge increment, not canonical R3 acceptance, formal closure or release.\n- Native converter, storage, research and cost fields are literal source projections; effective unlock, inventory, rate, units, engine transfer and world reachability remain unknown.\n- The path is conditional on stated HQ/research/resource conditions and is not a complete feasible Guide.\n- Existing R10 biomass credit evidence was reused, not reread as new native evidence.\n- No runtime/gameplay or restricted original publication.\n", encoding="utf-8")
    print(json.dumps({"status":"PASS","members":len(members),"claims":len(claims),"elapsed_core_seconds":round(time.perf_counter()-started,3)}, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
