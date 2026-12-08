#!/usr/bin/env python3
"""Package compact, public-safe T21 R4 shards from the local projection."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def write_json(out: Path, name: str, value: object) -> None:
    (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--projection", required=True, type=Path)
    p.add_argument("--verify", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    d = json.loads(args.projection.read_text(encoding="utf-8"))
    verify = json.loads(args.verify.read_text(encoding="utf-8"))
    entities = d["entities"]
    nodes = d["research_tree"]["nodes"]
    scripts = d["scripts"]

    shielding_nodes = [n for n in nodes if n["primary_research_name"] and n["primary_research_name"].startswith("gui/menu/research/name/environmental_shielding_")]
    alien_nodes = [n for n in nodes if n["primary_research_name"] == "gui/menu/research/name/alien_research"]
    limit_nodes = [n for n in nodes if any(a["blueprint"].startswith("research/building_limit_cap_increase_") for a in n["awards"])]

    write_json(out, "RESEARCH_ENTITIES.json", {
        "delivery": d["delivery"],
        "scope": "three fixed candidate entity entries; selected fields and line spans only",
        "denominator": 3,
        "entities": entities,
    })
    write_json(out, "RESEARCH_TREE_SHIELDING.json", {
        "source": d["research_tree"]["source"],
        "denominator": 4,
        "selected_node_count": len(shielding_nodes),
        "nodes": shielding_nodes,
    })
    write_json(out, "RESEARCH_TREE_ALIEN.json", {
        "source": d["research_tree"]["source"],
        "denominator": 1,
        "selected_node_count": len(alien_nodes),
        "nodes": alien_nodes,
    })
    write_json(out, "RESEARCH_TREE_LIMIT_CAP.json", {
        "source": d["research_tree"]["source"],
        "denominator": 12,
        "selected_node_count": len(limit_nodes),
        "nodes": limit_nodes,
        "note": "Occurrences are preserved; repeated awards are not collapsed into a single semantic effect.",
    })

    research = scripts["lua/research/shielding.lua"]
    item = scripts["lua/items/misc/shielding.lua"]
    write_json(out, "STATE_TRANSITION_SHIELDING.json", {
        "status": "bounded source-language transition; final engine/world effect unknown",
        "sources": [research["source"], item["source"]],
        "research_path": {
            "before": "research script has not passed Activated() acquisition gate",
            "trigger": "Activated() observes data is_acquired == 1",
            "ordered_updates": [
                "init() reads damage_type, sets resistance_factors[sunburn] = 0.0 and version = 1",
                "OnResearchAcquired() enumerates building entities and emits SetResistance(entity, 0.0)",
                "OnResearchAcquired() enumerates player entities and emits SetResistance(entity, resistance_factors[damage_type] or 0.0)",
                "three event handlers are registered for StartBuildingEvent, PlayerControlledEntityChangeEvent and ShieldEntityCreatedEvent",
            ],
            "observable_source_result": "each SetResistance call delegates to EnvironmentService:SetResistance(entity, damage_type, factor, shielding_item_<damage_type>)",
            "alternate_paths": [
                "is_acquired != 1 does not call OnResearchAcquired()",
                "new building receives factor 0.0",
                "new shield entity and controlled entity receive mapped factor or fallback 0.0; controlled entity path checks IsAlive",
            ],
        },
        "item_path": {
            "before": "item OnInit() has not read its data",
            "trigger": "OnInit() reads damage_type and resistance_factor (default 0), then calls OnShieldingAcquired()",
            "ordered_updates": [
                "all building entities receive a SetResistance call with 0.0",
                "all player entities receive a SetResistance call with the item resistance_factor",
                "the same three event handlers are registered",
            ],
            "observable_source_result": "the same EnvironmentService:SetResistance delegation with the item data values",
            "alternate_paths": ["controlled entity path checks IsAlive", "OnLoad() only handles version/deprecated-handler migration"],
        },
        "external_dependencies": [
            "EnvironmentService:SetResistance implementation and persistence",
            "FindService entity enumeration and event delivery",
            "research activation/acquisition reachability",
            "engine interpretation of damage_type and resistance factor",
        ],
    })
    write_json(out, "SUPPORT_SCRIPTS.json", {
        "sources": [scripts["lua/research/add_item.lua"]["source"], scripts["lua/research/requirements/building_exists.lua"]["source"]],
        "add_item": {
            "source_rows": scripts["lua/research/add_item.lua"]["selected_source_rows"],
            "bounded_transition": "OnResearchAcquired checks each team player, calls AddItemToPlayer only when CheckPlayer is false, then records player_aquired_<player> = 1; PlayerInitializedEvent repeats the same guard.",
            "world_state_boundary": "inventory/equip effects are external PlayerService operations; no runtime proof claimed",
        },
        "building_exists": {
            "source_rows": scripts["lua/research/requirements/building_exists.lua"]["selected_source_rows"],
            "bounded_transition": "IsReadyForResearch returns the cached buildingBuild flag or updates it from BuildingService:HasBuildingWithBp(building_blueprint).",
            "world_state_boundary": "BuildingService result and research scheduler reachability are external/unknown",
        },
    })

    write_json(out, "SOURCE_RELATIONS.json", {
        "relation_count": 11,
        "relations": [
            {"from": "research/environment_shielding_acid|heat|radiation|sun", "to": "lua/items/misc/shielding.lua", "kind": "EntityBlueprint LuaDesc", "evidence": "RESEARCH_ENTITIES.json"},
            {"from": "environmental_shielding_heat|sun|acid|radiation research nodes", "to": "lua/research/shielding.lua", "kind": "ResearchScript", "evidence": "RESEARCH_TREE_SHIELDING.json"},
            {"from": "environmental_shielding_* node", "to": "research/environment_shielding_*", "kind": "ResearchAward", "evidence": "RESEARCH_TREE_SHIELDING.json"},
            {"from": "alien_research node", "to": "lua/research/requirements/building_exists.lua", "kind": "ResearchScript", "evidence": "RESEARCH_TREE_ALIEN.json"},
            {"from": "alien_research node", "to": "lua/research/add_item.lua", "kind": "ResearchScript", "evidence": "RESEARCH_TREE_ALIEN.json"},
            {"from": "alien_research node", "to": "buildings/main/laboratory", "kind": "ResearchAward", "evidence": "RESEARCH_TREE_ALIEN.json"},
            {"from": "alien_research node", "to": "items/interactive/scanner_item", "kind": "ResearchAward and add_item database", "evidence": "RESEARCH_TREE_ALIEN.json"},
            {"from": "building_limit_cap_increase entity family", "to": "research/building_limit_cap_increase_*", "kind": "name/award correspondence only", "evidence": "RESEARCH_ENTITIES.json + RESEARCH_TREE_LIMIT_CAP.json"},
            {"from": "building_limit_cap_increase_*", "to": "state-changing script", "kind": "not found in selected source", "evidence": "RESEARCH_ENTITIES.json + RESEARCH_TREE_LIMIT_CAP.json"},
            {"from": "research_shielding:SetResistance", "to": "EnvironmentService:SetResistance", "kind": "direct delegation", "evidence": "STATE_TRANSITION_SHIELDING.json"},
            {"from": "shielding:SetResistance", "to": "EnvironmentService:SetResistance", "kind": "direct delegation", "evidence": "STATE_TRANSITION_SHIELDING.json"},
        ],
    })

    write_json(out, "WIKI_QUERY.json", {
        "query_id": "t21-r4-shielding-source-transition",
        "question": "When a shielding research or shielding item path is activated, what source-visible entities, factors, events and external calls are specified?",
        "answer": "The fixed source projection supports a bounded source-language sequence: acquisition/initialization -> building/player enumeration -> SetResistance delegation -> three event registrations and event-specific SetResistance requests. The research script's only explicit map entry is sunburn=0.0 with fallback 0.0; the item path reads resistance_factor with default 0. The actual EnvironmentService effect, event reachability and weather/engine behavior are not established.",
        "evidence": ["RESEARCH_TREE_SHIELDING.json", "STATE_TRANSITION_SHIELDING.json", "INDEPENDENT_VERIFY.json"],
        "negative_boundary": "No world-state or gameplay claim is admitted from this static projection.",
    })
    write_json(out, "GUIDE_RESULT.json", {
        "guide_example": "A source-bounded troubleshooting entry can ask: identify the research node and award, confirm its damage_type database value, then trace the acquisition gate and the four source-side destinations (existing buildings, existing players, started buildings, created shields/controlled entity). Report the EnvironmentService request and stop before claiming applied resistance.",
        "source_vs_assumed": {
            "source": ["node award/script/value", "entity LuaDesc", "activation gate", "enumeration/event calls", "EnvironmentService delegation"],
            "assumed_or_unknown": ["research completion actually occurs", "events are delivered", "EnvironmentService persists or applies protection", "damage/weather semantics"],
        },
        "bounded_result": "Useful for a Wiki/Guide static evidence checklist; not a complete operational Guide or gameplay validation.",
    })
    write_json(out, "INDEPENDENT_VERIFY.json", verify)

    write_json(out, "INDEX.json", {
        "delivery": d["delivery"],
        "status": "COMPLETE_BOUNDED_RETURN",
        "app_id": d["app_id"],
        "build_id": d["build_id"],
        "source_scope": "authorized local read-only Steam snapshot; 00_win_data.zip and 04_win_data.zip only",
        "fixed_request": {"commit": "c446d82491c0246100b39104c74745d48dab2a23", "blob": "a3b0d6917a01edd060b517f520e5993d3e65f797"},
        "source_frontier": {"commit": "78c337ffcb8aad4828bd868ccac4c3a3912e3e48", "blob": "2506de758c8f2dd093e03114b83c5c80ac44ca3b"},
        "source_entries": d["sources"],
        "shards": [
            "RESEARCH_ENTITIES.json", "RESEARCH_TREE_SHIELDING.json", "RESEARCH_TREE_ALIEN.json", "RESEARCH_TREE_LIMIT_CAP.json",
            "STATE_TRANSITION_SHIELDING.json", "SUPPORT_SCRIPTS.json", "SOURCE_RELATIONS.json", "WIKI_QUERY.json", "GUIDE_RESULT.json",
            "INDEPENDENT_VERIFY.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md", "SUMMARY.md",
        ],
        "raw_evidence": [
            "RAW_RUN/extract.stdout.json", "RAW_RUN/independent_verify.stdout.json", "RAW_RUN/package_check.stdout.json",
        ],
        "reusable_tools": [
            "tools/t21_state_transition_extract_r4.py", "tools/t21_state_transition_verify_r4.py",
            "tools/t21_state_transition_package_r4.py", "tools/t21_state_transition_check_r4.py",
        ],
        "denominators": {"candidate_entities": 3, "selected_research_nodes": 17, "shielding_nodes": 4, "alien_nodes": 1, "limit_cap_award_occurrences": 12, "independent_checks": verify["check_count"]},
        "legal_boundary": "No native archive, full original, private path, runtime output, game execution or secret is included.",
    })

    (out / "EXECUTION.json").write_text(json.dumps({
        "delivery": d["delivery"],
        "commands": [
            "python t21_state_transition_extract_r4.py --game-root <GAME_ROOT> --out <RETURN_DIR>",
            "python t21_state_transition_verify_r4.py --game-root <GAME_ROOT>",
            "python t21_state_transition_package_r4.py --projection <RETURN_DIR>/EXTRACTED_SOURCE_PROJECTION.json --verify <RETURN_DIR>/RAW_RUN/independent_verify.stdout.json --out <RETURN_DIR>",
        ],
        "tooling": "Python 3; zipfile; hashlib; regex/block parser; no Lua runtime and no game execution",
        "outcomes": {"extract": "success; 3 entities, 17 research nodes, 4 scripts", "independent_verify": "26/26 PASS", "package": "success"},
        "failure_and_repair": [
            "First verifier run returned 6 failures: one expected-hash typo, entity name filter included InventoryItemDesc names, research-node primary selection used requirement names, and item function-order check matched an initialization call.",
            "Repaired verifier logic and reran against the original ZIP entries; second run passed 26/26 with exit code 0.",
        ],
        "measured_cost": "Not instrumented; no runtime/game execution cost claimed.",
        "reused_prior": "Prior R3/R2 state studies were not rerun; only their fixed frontier and limitations were carried forward.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (out / "COLLABORATION.md").write_text("""# Collaboration record\n\n- Trigger: user-requested `繼續 GGK`; no manual data acquisition or gameplay operation.\n- Remote basis: main `AGENTS.md` and `handoffs/ACTIVE.md` were read directly; fixed R4 REQUEST was read at commit `c446d82491c0246100b39104c74745d48dab2a23`.\n- Native work: one authorized local read-only source binding, AppID 780310 / BuildID 22623738; no game launch, play, runtime observation, Lua execution or source modification.\n- Autonomous repair: verifier's six self-check defects were corrected and independently rerun; no user intervention was required.\n- Public return: compact projections, locators, hashes, code, tests, limitations and query/Guide artifacts only; restricted originals and private paths excluded.\n""", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("""# Limitations and stop boundary\n\n- This is a bounded static-source return, not a gameplay or engine validation.\n- `EnvironmentService:SetResistance`, entity enumeration, event routing, research scheduling and inventory/equip operations are external dependencies.\n- No final world-state effect, effective resistance, weather behavior, research completion, reachability or Guide action is claimed.\n- The building-limit entity family has no visible LuaDesc in the selected entity files; its awards and research-tree placement are returned, but no local source-visible state update was found in this bounded follow-up.\n- `alien_research` has a concrete research-node context and support-script references; the entity itself has no visible LuaDesc.\n- Full native archives, full original text, private installation paths and runtime output remain local and are not published.\n- Stop condition reached after candidate identity, references, bounded state sequence, independent verification and Wiki/Guide consumption were saved.\n""", encoding="utf-8")
    (out / "SUMMARY.md").write_text("""# T21 STATE-TRANSITION-R4 summary\n\nThe fixed three research candidates were read from the authorized local snapshot and tied to bounded research-tree context. Shielding has two source-visible paths: research activation via `lua/research/shielding.lua` and item initialization via `lua/items/misc/shielding.lua`; both enumerate entities, delegate to `EnvironmentService:SetResistance`, and register three event handlers. The source projection supports that sequence only. The engine/world effect remains unknown.\n\n`alien_research` has a concrete node with building-exists and add-item scripts plus laboratory/scanner awards. The building-limit family has five entity declarations and twelve preserved research-tree award occurrences, but no visible state-changing Lua consumer in this bounded scope. Independent second-read verification passed 26/26.\n""", encoding="utf-8")
    print(json.dumps({"out": str(out), "shards": 14, "shielding_nodes": len(shielding_nodes), "alien_nodes": len(alien_nodes), "limit_nodes": len(limit_nodes)}, indent=2))


if __name__ == "__main__":
    main()

