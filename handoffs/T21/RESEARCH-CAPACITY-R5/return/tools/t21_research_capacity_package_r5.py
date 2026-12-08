#!/usr/bin/env python3
"""Build compact public-safe R5 return shards from the local extraction."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def node_map(nodes: list[dict]) -> dict[str, dict]:
    return {n["primary_research_name"]: n for n in nodes if n.get("primary_research_name")}


def subtotal(nodes: list[dict]) -> dict:
    out = {}
    for node in nodes:
        for cost in node.get("costs", []):
            resource = cost.get("resource")
            if not resource:
                continue
            out.setdefault(resource, 0)
            out[resource] += int(cost.get("count", "0"))
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--extracted", required=True, type=Path)
    p.add_argument("--verify", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    data = json.loads(args.extracted.read_text(encoding="utf-8"))
    verify = json.loads(args.verify.read_text(encoding="utf-8"))
    selected = data["selected_nodes"]
    extended = data["extended_nodes"]
    by_name = node_map(selected + extended)
    capacity = data["capacity_occurrences"]

    dump(out / "ROLE_MAPPING_SELECTED.json", {
        "denominator": 17,
        "role_rule": "primary_research_name is the minimum-depth research_name in the ResearchNode; requirements are only ResearchNodeRequirement children; all same-name rows at node scope are preserved but not prerequisites",
        "self_candidates_after_repair": 0,
        "nodes": selected,
    })
    dump(out / "CAPACITY_OCCURRENCES.json", {
        "denominator": 12,
        "source": data["capacity_script"]["source"],
        "occurrences": capacity,
        "normalized_values": {
            "research/building_limit_cap_increase_comms_hub": {"limit_name": "communications_hub", "increase_amount": "1", "occurrences": 4},
            "research/building_limit_cap_increase_ammo_storage": {"limit_name": "ammo_storage", "increase_amount": "2", "occurrences": 2},
            "research/building_limit_cap_increase_traps": {"limit_name": "traps", "increase_amount": "25", "occurrences": 2},
            "research/building_limit_cap_increase_research_lab": {"limit_name": "laboratory", "increase_amount": "1", "occurrences": 4},
        },
    })
    dump(out / "CAPACITY_SCRIPT.json", {
        "source": data["capacity_script"]["source"],
        "selected_source_rows": data["capacity_script"]["selected_source_rows"],
        "source_visible_sequence": {
            "before": "limit_increase node has not initialized its data",
            "init": ["Assert HasString(limit_name)", "read limit_name with default empty string", "read increase_amount with default 1"],
            "readiness": "IsReadyForResearch returns true",
            "acquired": "OnResearchAcquired calls BuildingService:IncreaseBuildingLimits(limitName, limitIncrease)",
            "observable_result": "a source-visible BuildingService request with the node's database values",
        },
        "negative_or_unknown": [
            "missing limit_name reaches an Assert in init; no local recovery branch is visible",
            "missing increase_amount uses the source default 1",
            "research acquisition invocation, BuildingService implementation and effective capacity persistence are external",
            "the script contains no local false readiness branch",
        ],
    })

    lab_names = [
        "gui/menu/research/name/alien_research_lvl2",
        "gui/menu/research/name/alien_research_lvl3",
        "gui/menu/research/name/alien_research_lvl4",
        "gui/menu/research/name/alien_research_lvl5",
    ]
    path_nodes = [by_name[name] for name in lab_names if name in by_name]
    graph_names = [
        "gui/menu/research/name/alien_research_lvl1",
        "gui/menu/research/name/alien_research_lvl2",
        "gui/menu/research/name/alien_research_lvl3",
        "gui/menu/research/name/alien_research_lvl4",
        "gui/menu/research/name/alien_research_lvl5",
        "gui/menu/research/name/headquarters_lvl3",
        "gui/menu/research/name/headquarters_lvl4",
        "gui/menu/research/name/headquarters_lvl5",
        "gui/menu/research/name/headquarters_lvl6",
        "gui/menu/research/name/headquarters_lvl7",
        "gui/menu/research/name/basic_structures",
        "gui/menu/research/name/alien_research",
    ]
    graph = []
    for name in graph_names:
        n = by_name.get(name)
        if n:
            graph.append({"primary": name, "line": n["line_start"], "requirements": n["requirements"], "costs": n["costs"], "awards": n["awards"], "scripts": n["scripts"]})
    candidate_subtotal_names = [
        "gui/menu/research/name/alien_research_lvl3",
        "gui/menu/research/name/alien_research_lvl2",
        "gui/menu/research/name/headquarters_lvl4",
        "gui/menu/research/name/headquarters_lvl3",
        "gui/menu/research/name/headquarters_lvl5",
    ]
    candidate_nodes = [by_name[name] for name in candidate_subtotal_names if name in by_name]
    dump(out / "LAB_PATH.json", {
        "question": "Which exact source-visible capacity request does each research-lab award node carry, and what direct requirements surround those awards?",
        "lab_award_nodes": path_nodes,
        "direct_requirement_graph": graph,
        "requested_contexts": {name: by_name.get(name, {}).get("line_start") for name in ["gui/menu/research/name/alien_research_lvl1", "gui/menu/research/name/basic_structures", "gui/menu/research/name/headquarters_lvl7"]},
        "candidate_count_subtotal": {
            "nodes": candidate_subtotal_names,
            "declared_count_by_resource": subtotal(candidate_nodes),
            "interpretation": "arithmetic over declared count fields only; not a payment, cost, affordability or complete legal path",
        },
        "known_vs_unknown": {
            "known": ["node primary role", "ResearchNodeRequirement children", "ResearchCost resource/count/amount fields", "ResearchAward blueprint", "limit_name and increase_amount database values"],
            "unknown": ["loader/effective payment semantics", "research completion scheduler", "BuildingService capacity persistence", "whether all prerequisite conditions are sufficient in runtime", "complete legal research sequence"],
        },
    })
    dump(out / "SOURCE_RELATIONS.json", {
        "relations": [
            {"from": "research/building_limit_cap_increase_* awards", "to": "lua/research/limit_increase.lua", "kind": "ResearchScript reference in all 12 selected nodes", "evidence": "CAPACITY_OCCURRENCES.json"},
            {"from": "lua/research/limit_increase.lua", "to": "BuildingService:IncreaseBuildingLimits", "kind": "direct source call", "evidence": "CAPACITY_SCRIPT.json"},
            {"from": "research/building_limit_cap_increase_* entity names", "to": "ResearchAward blueprints", "kind": "name/award identity correspondence", "evidence": "ROLE_MAPPING_SELECTED.json"},
            {"from": "alien_research_lvl2..5", "to": "research-lab capacity awards", "kind": "four direct node awards", "evidence": "LAB_PATH.json"},
            {"from": "alien_research_lvl2..5", "to": "alien_research_lvl1 and headquarters_lvl4..7 chain", "kind": "ResearchNodeRequirement", "evidence": "LAB_PATH.json"},
            {"from": "alien_research", "to": "headquarters_lvl3", "kind": "building_exists script database", "evidence": "ROLE_MAPPING_SELECTED.json"},
        ],
        "archive_scope": "limit_increase.lua present in 00_win_data.zip; targeted lookup found no matching entry in 03_win_data.zip or 04_win_data.zip",
    })
    dump(out / "WIKI_QUERY.json", {
        "new_question": "For each research-lab capacity award, what exact limit_name/increase_amount request is source-defined, and which direct research-node requirements surround it?",
        "answer": "All four lab-capacity award nodes reference lua/research/limit_increase.lua with limit_name=laboratory and increase_amount=1. Their direct requirements are alien_research_lvl1 + headquarters_lvl4, alien_research_lvl2 + headquarters_lvl5, alien_research_lvl3 + headquarters_lvl6, and alien_research_lvl4 + headquarters_lvl7 respectively. The script then delegates to BuildingService:IncreaseBuildingLimits; effective capacity is not established.",
        "evidence": ["CAPACITY_OCCURRENCES.json", "CAPACITY_SCRIPT.json", "LAB_PATH.json", "INDEPENDENT_VERIFY.json"],
        "adds": "Repairs R4's role error and supplies the omitted direct capacity consumer/database chain.",
    })
    dump(out / "GUIDE_RESULT.json", {
        "bounded_guide": "To answer whether the lab-capacity request is source-supported, locate the ResearchNode primary (not a nested requirement), verify the ResearchAward, read its limit_increase.lua database pair, then enumerate only its ResearchNodeRequirement children. Report the BuildingService request and stop before claiming the lab cap changed or that declared count fields were paid.",
        "worked_example": {
            "node": "gui/menu/research/name/alien_research_lvl5",
            "award": "research/building_limit_cap_increase_research_lab",
            "database": {"limit_name": "laboratory", "increase_amount": "1"},
            "direct_requirements": ["gui/menu/research/name/alien_research_lvl4", "gui/menu/research/name/headquarters_lvl7"],
            "stop_boundary": "BuildingService effect, scheduler reachability and complete prerequisite legality remain unknown",
        },
        "shared_evidence": ["LAB_PATH.json", "CAPACITY_OCCURRENCES.json", "CAPACITY_SCRIPT.json"],
    })
    dump(out / "INDEPENDENT_VERIFY.json", verify)

    dump(out / "INDEX.json", {
        "delivery": "T21 RESEARCH-CAPACITY-R5",
        "status": "COMPLETE_BOUNDED_RETURN",
        "app_id": data["app_id"],
        "build_id": data["build_id"],
        "fixed_input": {
            "main_head": "d2eacb22dda8feb2dca98b2eb2f918eeb09b02f3",
            "agents_blob": "f81d5cb6402b3405a32694725a69ec1adc4ad530",
            "active_blob": "dea8e4853a0b6700d5de8783c8c6bc345e6ba1dd",
            "request_commit": "7a13d037ba970d36fd8a8d1a6bb8ffbc1cc81990",
            "request_blob": "8d34d5201e8c1cad1e245848c80092c622cfd590",
            "prior_r4_review": "a8e6bc512f6515be93a2b2c0d0f8fb25a095c9f9",
            "prior_r4_lab_paths": "2ad0e62eaa991ddfdf15cd814619f905857a1ec4",
        },
        "source_entries": data["sources"],
        "denominators": {"selected_nodes": 17, "capacity_occurrences": 12, "lab_award_nodes": len(path_nodes), "extended_context_nodes": len(extended), "independent_checks": verify["check_count"]},
        "shards": ["ROLE_MAPPING_SELECTED.json", "CAPACITY_OCCURRENCES.json", "CAPACITY_SCRIPT.json", "LAB_PATH.json", "SOURCE_RELATIONS.json", "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md", "SUMMARY.md"],
        "raw_evidence": ["RAW_RUN/extract.stdout.json", "RAW_RUN/independent_verify.initial_failure.stdout.json", "RAW_RUN/independent_verify.stdout.json", "RAW_RUN/package_check.stdout.json"],
        "tools": ["tools/t21_research_capacity_r5.py", "tools/t21_research_capacity_verify_r5.py", "tools/t21_research_capacity_package_r5.py", "tools/t21_research_capacity_check_r5.py"],
        "legal_boundary": "No archive, full original, private path, runtime output, game execution or secret is included.",
    })

    (out / "EXECUTION.json").write_text(json.dumps({
        "delivery": "T21 RESEARCH-CAPACITY-R5",
        "commands": [
            "python t21_research_capacity_r5.py --game-root <GAME_ROOT> --out <RETURN_DIR>",
            "python t21_research_capacity_verify_r5.py --game-root <GAME_ROOT>",
            "python t21_research_capacity_package_r5.py --extracted <RETURN_DIR>/R5_EXTRACTED.json --verify <RETURN_DIR>/RAW_RUN/independent_verify.stdout.json --out <RETURN_DIR>",
            "python t21_research_capacity_check_r5.py --return-dir <RETURN_DIR>",
        ],
        "tooling": "Python 3; zipfile; hashlib; independent brace-depth parsers; no game/Lua runtime",
        "outcomes": {"extract": "success; 17 selected nodes, 19 extended nodes, 12 capacity occurrences", "independent_verify": "13/13 PASS after repair", "package_integrity": "recorded in RAW_RUN/package_check.stdout.json"},
        "failure_and_repair": [
            "Initial independent verifier had one expectation mismatch because native limit_increase.lua uses `return true` without a semicolon.",
            "Saved initial failing output, corrected only the verifier predicate, reran original ZIP reads, and obtained 13/13 PASS.",
        ],
        "cost": "No fabricated wall-time or efficiency claim; command timing not instrumented.",
        "intervention": "User-triggered run; no manual native data or gameplay operation.",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "COLLABORATION.md").write_text("""# Collaboration record\n\n- Trigger: user-requested `繼續 GGK`.\n- Remote basis read directly: main AGENTS/ACTIVE and fixed R5 REQUEST; no reliance on stale conversation state.\n- Native source: existing authorized AppID 780310 / BuildID 22623738 local read-only binding.\n- Work was limited to correcting ResearchNode role parsing, following the omitted `limit_increase.lua` chain, relevant lab-path context, independent static checks and bounded Wiki/Guide consumption.\n- No manual data acquisition, game launch, runtime observation, Lua execution, source modification or user intervention occurred.\n- Initial verifier failure and repair are preserved in RAW_RUN and EXECUTION.\n""", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("""# Limits and stop boundary\n\n- The R5 return repairs source-structure roles and adds the omitted `limit_increase.lua` consumer chain; it does not establish a runtime world-state capacity change.\n- `BuildingService:IncreaseBuildingLimits`, research scheduling, payment/loader semantics and effective capacity persistence are external.\n- ResearchCost `amount` and `count` fields are preserved separately. The candidate subtotal is arithmetic over declared `count` fields only, not payment or affordability.\n- Direct ResearchNodeRequirement edges are source-context evidence, not a complete legal research route.\n- Four lab awards are verified as source-visible requests with `limit_name=laboratory` and `increase_amount=1`; no claim is made that the request executes or changes a live cap.\n- Full native archives, private paths and runtime outputs remain excluded from public return.\n- Stop condition: requested role repair, 12 direct references, lab context, independent checks and shared Wiki/Guide evidence are saved.\n""", encoding="utf-8")
    (out / "SUMMARY.md").write_text("""# T21 RESEARCH-CAPACITY-R5 summary\n\nR4's 17 selected ResearchNodes were reparsed with block-depth roles: each node's primary `research_name` is separated from its nested `ResearchNodeRequirement` children; the previous 17 self-name candidates are no longer treated as prerequisites.\n\nAll 12 capacity award occurrences reference `lua/research/limit_increase.lua`. Independent original reads verify the database pairs: communications_hub/1 (4), ammo_storage/2 (2), traps/25 (2), laboratory/1 (4). The script requires `limit_name`, defaults `increase_amount` to 1, reports ready, and delegates to `BuildingService:IncreaseBuildingLimits`; the final engine effect remains unknown.\n\nThe four laboratory awards form a bounded source graph through alien_research_lvl1..5 and headquarters_lvl4..7. A five-node declared-count subtotal is preserved as arithmetic only. Independent verification passed 13/13 after one verifier-only repair; no gameplay or runtime was used.\n""", encoding="utf-8")
    print(json.dumps({"out": str(out), "selected": len(selected), "capacity": len(capacity), "lab_nodes": len(path_nodes)}, indent=2))


if __name__ == "__main__":
    main()

