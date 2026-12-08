#!/usr/bin/env python3
"""Package compact public-safe R6 HQ upgrade evidence."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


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
    entities = data["entities"]
    by_level = {}
    for e in entities:
        by_level.setdefault(e["level"], []).append(e)

    dump(out / "HQ_DEFINITIONS.json", {
        "denominator": 14,
        "archive_variants": ["00_win_data.zip", "02_win_data.zip"],
        "definitions": entities,
        "qualification": "selected native declaration fields; hashes and archive context preserved; no loader precedence or effective inheritance inferred",
    })
    chain = []
    for level in range(1, 8):
        for e in by_level[level]:
            chain.append({
                "level": level,
                "archive": e["source"]["archive"],
                "entry": e["source"]["entry"],
                "sha256": e["source"]["sha256"],
                "identity": e["name"],
                "base_blueprint": e["base_blueprint"],
                "upgrade": e["building_desc"]["upgrade"],
                "buildable": e["building_desc"]["buildable"],
                "costs": e["building_desc"]["costs"],
                "health": e["health"],
                "energy": e["resource_converter"],
                "lua_script": e["lua_desc"]["script"],
            })
    dump(out / "UPGRADE_CHAIN.json", {
        "level_count": 7,
        "occurrence_count": 14,
        "chain": chain,
        "source_visible_chain": [f"buildings/main/headquarters_lvl_{i} -> buildings/main/headquarters_lvl_{i+1}" for i in range(1, 7)],
        "terminal": "buildings/main/headquarters_lvl_7 has no BuildingDesc upgrade field",
        "boundary": "This is a declaration chain; it does not prove upgrade trigger, payment, replacement, completion or live identity.",
    })

    script_names = [
        "lua/buildings/main/headquarters.lua",
        "lua/buildings/building_base.lua",
        "lua/buildings/building.lua",
        "lua/buildings/building_creator.lua",
        "lua/utils/building_utils.lua",
    ]
    dump(out / "SOURCE_CONSUMERS.json", {
        "sources": [data["scripts"][name]["source"] for name in script_names],
        "hq_completion": {
            "source_rows": data["scripts"]["lua/buildings/main/headquarters.lua"]["selected_source_rows"],
            "sequence": [
                "OnBuildingEnd spawns/attaches the headquarters portal",
                "registers EnteredTriggerEvent",
                "sets player energy level from BuildingService:GetBuildingLevel(self.entity)",
                "creates a radar component from the HQ range database value",
            ],
            "upgrade_branch": "not present in headquarters.lua; no GetUpgrading or upgrade-start call is source-visible there",
        },
        "base_lifecycle": {
            "source_rows": data["scripts"]["lua/buildings/building_base.lua"]["selected_source_rows"],
            "sequence": [
                "register BuildingBuildEndEvent to _OnBuildingEnd",
                "_OnBuildingEnd calls the overridable OnBuildingEnd",
                "BuildingModifiedEvent uses the base modification hook",
                "OnLoad migrates the BuildingBuildEndEvent handler and loads missing blueprint database keys",
            ],
        },
        "creator_upgrade_transition": {
            "source_rows": data["scripts"]["lua/buildings/building_creator.lua"]["selected_source_rows"],
            "before": "building creator receives BuildingStartEvent",
            "trigger_input": "_OnBuild reads evt:GetUpgrading()",
            "ordered_updates": [
                "sets self.upgrading to the event flag",
                "if true, attaches building_upgrade effect",
                "if true and timer threshold applies, attaches upgrade_timer GUI material",
                "enters the ordinary creator state machine",
                "_OnBuildingExit resets self.upgrading=false",
            ],
            "external": ["event producer and GetUpgrading semantics", "BuildingService timer/visual operations", "actual blueprint replacement and payment"],
        },
        "component_recreation": "building_creator emits RecreateComponentFromBlueprintRequest for mesh/skeleton components at build exit; this is not proof of building blueprint identity replacement.",
    })
    dump(out / "RESEARCH_CONTEXT.json", {
        "source": data["research_tree"]["source"],
        "denominator": 11,
        "nodes": data["research_tree"]["nodes"],
        "building_gate_summary": [
            {"research": "alien_research", "script": "building_exists.lua", "building_blueprint": "buildings/main/headquarters_lvl_3"},
            {"research": "headquarters_lvl4", "script": "building_exists.lua", "building_blueprint": "buildings/main/headquarters_lvl_3"},
            {"research": "headquarters_lvl5", "script": "building_exists.lua", "building_blueprint": "buildings/main/headquarters_lvl_4"},
            {"research": "headquarters_lvl6", "script": "building_exists.lua", "building_blueprint": "buildings/main/headquarters_lvl_5"},
            {"research": "headquarters_lvl7", "script": "building_exists.lua", "building_blueprint": "buildings/main/headquarters_lvl_6"},
        ],
        "negative_finding": "alien_research_lvl5 requires the research name headquarters_lvl7, but its selected node has no building_exists.lua script database for a physical HQ7 predicate.",
        "role_rule": "primary research name is the node-scope minimum-depth research_name; only nested ResearchNodeRequirement children are prerequisites.",
    })
    dump(out / "SEARCH_RESULTS.json", data["targeted_search"])
    dump(out / "WIKI_QUERY.json", {
        "new_question": "Does the alien_research_lvl5 -> headquarters_lvl7 research requirement prove that a physical HQ7 must already exist before the research/laboratory-cap path can proceed?",
        "answer": "The source supports a research-node requirement on the name headquarters_lvl7 and a separate HQ7 research node whose own building_exists script checks headquarters_lvl6. The alien_research_lvl5 node has no building_exists script for physical HQ7. Therefore the returned evidence separates research-name dependency from physical building-existence predicate; it does not prove HQ7 existence is or is not required elsewhere in the engine.",
        "evidence": ["RESEARCH_CONTEXT.json", "HQ_DEFINITIONS.json", "SOURCE_CONSUMERS.json", "INDEPENDENT_VERIFY.json"],
        "reuse": "This prevents a Guide from treating a research award, a physical HQ definition, and a BuildingService upgrade request as the same transition.",
    })
    dump(out / "GUIDE_RESULT.json", {
        "bounded_example": {
            "initial_state": "Stipulated source-only state: an HQ definition at level 2, with no claim that a live HQ2 instance exists.",
            "question": "What can be stated about the next HQ upgrade?",
            "supported": ["HQ2 BuildingDesc names HQ3 as upgrade", "HQ3 has its own declared default BuildingCostInfo", "creator has a source-visible upgrading flag branch when the event supplies true"],
            "insufficient": ["actual player action/selection", "payment acceptance", "physical replacement of the HQ entity", "completion timing in a live world", "HasBuildingWithBp history/cache"],
            "stop": "Report a conditional source transition and stop at the external event/BuildingService boundary.",
        },
        "definition_arithmetic": {
            "hypothesis": "If one only sums declared default definition fields for target levels 3-6 from a stipulated HQ2 start",
            "declared_subtotal": {"carbonium": 30000, "steel": 30000, "building_time": 480},
            "qualification": "pure arithmetic over source fields; not actual upgrade payment, affordability, time unit or sufficient condition",
        },
        "shared_evidence": ["UPGRADE_CHAIN.json", "SOURCE_CONSUMERS.json", "RESEARCH_CONTEXT.json"],
    })
    dump(out / "INDEPENDENT_VERIFY.json", verify)
    dump(out / "INDEX.json", {
        "delivery": "T21 BUILDING-UPGRADE-R6",
        "status": "COMPLETE_BOUNDED_RETURN",
        "app_id": "780310",
        "build_id": "22623738",
        "fixed_input": {
            "main_head": "ab726b41e86b4cac53b000e313c04dc25347dce0",
            "agents_blob": "7f1eb4669409ef3257c498e742b06239136abaf8",
            "active_blob": "938e5225da378e3af94aafc8e09b68e37722f93f",
            "request_commit": "5d013e3759824ebded617bfb8875da4e8f107480",
            "request_blob": "943545368a875c84abab1889ecb45d6e8199b6f5",
            "hq_frontier": "69eb221396277808b7d105a73d464fa18a4b6ef7",
            "r5_receiver_review": "df0fef98f4e989a678262ae4d2935506aed36ead",
            "r5_building_gate_join": "1873779e9700ef0f8de0246d6ae90eda67b7f860",
        },
        "source_scope": "authorized local read-only AppID780310 BuildID22623738; 00/02 HQ definitions, 04 research tree, targeted 00 scripts",
        "denominators": {"hq_definitions": 14, "archive_variants": 2, "levels": 7, "research_nodes": 11, "targeted_search_hits": data["targeted_search"]["hit_count"], "independent_checks": verify["check_count"]},
        "shards": ["HQ_DEFINITIONS.json", "UPGRADE_CHAIN.json", "SOURCE_CONSUMERS.json", "RESEARCH_CONTEXT.json", "SEARCH_RESULTS.json", "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md", "SUMMARY.md"],
        "raw_evidence": ["RAW_RUN/extract.stdout.json", "RAW_RUN/independent_verify.initial_failure.stdout.json", "RAW_RUN/independent_verify.stdout.json", "RAW_RUN/package_check.stdout.json"],
        "tools": ["tools/t21_building_upgrade_r6.py", "tools/t21_building_upgrade_verify_r6.py", "tools/t21_building_upgrade_package_r6.py", "tools/t21_building_upgrade_check_r6.py"],
        "legal_boundary": "No full original, archive, private path, runtime output, gameplay or secret is included.",
    })
    (out / "EXECUTION.json").write_text(json.dumps({
        "delivery": "T21 BUILDING-UPGRADE-R6",
        "commands": [
            "python t21_building_upgrade_r6.py --game-root <GAME_ROOT> --out <RETURN_DIR>",
            "python t21_building_upgrade_verify_r6.py --game-root <GAME_ROOT>",
            "python t21_building_upgrade_package_r6.py --extracted <RETURN_DIR>/R6_EXTRACTED.json --verify <RETURN_DIR>/RAW_RUN/independent_verify.stdout.json --out <RETURN_DIR>",
            "python t21_building_upgrade_check_r6.py --return-dir <RETURN_DIR>",
        ],
        "tooling": "Python 3; zipfile; hashlib; brace-depth and targeted token parsers; no game/Lua runtime",
        "outcomes": {"extract": "success; 14 HQ definitions, 11 research nodes, 29 targeted hits", "independent_verify": "36/36 PASS after repair", "package_integrity": "recorded in RAW_RUN/package_check.stdout.json"},
        "failure_and_repair": [
            "Initial independent verifier had two expectation errors in its synthetic upgrade-chain list, expecting a nonexistent HQ8 after HQ7.",
            "Saved initial failure, corrected only the verifier expectation to match the six declared edges ending at HQ7, reran original reads, and obtained 36/36 PASS.",
        ],
        "cost": "No fabricated timing or efficiency claim; command timing not instrumented.",
        "intervention": "User-triggered; no manual native data or gameplay operation.",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "COLLABORATION.md").write_text("""# Collaboration record\n\n- Trigger: user-requested `繼續 GGK`.\n- Remote main AGENTS, ACTIVE and fixed R6 REQUEST were read directly.\n- Reused R5 HQ frontier and gate projections, then reread consequential 00/02 HQ declarations, 04 research contexts and targeted 00 scripts locally.\n- No manual data acquisition, game launch, runtime observation, Lua execution, source modification or user intervention occurred.\n- Initial verifier repair is preserved in RAW_RUN and EXECUTION.\n""", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("""# Limits and stop boundary\n\n- `BuildingDesc.upgrade` is a source declaration; it does not prove the trigger, payment, loader resolution, physical entity replacement or live completion.\n- `building_creator` proves only an event-supplied upgrading flag branch, visual effect/timer requests and a reset; the event producer and BuildingService semantics are external.\n- `headquarters.lua` completion consumes `BuildingService:GetBuildingLevel` and creates portal/radar/energy effects, but shows no local upgrade-start or blueprint replacement operation.\n- Research names, awards, physical HQ definitions and building-exists predicates remain separate evidence types. HQ7 is a research requirement in alien5; no physical HQ7 predicate is visible in that selected node.\n- Definition costs and the 2→3…6→7 chain are declaration arithmetic only, not actual upgrade payment or sufficient eligibility.\n- Full originals, private paths, runtime output and gameplay are excluded.\n- Stop condition: direct upgrade declarations, source-visible consumer/event chain, research integration, independent checks and bounded Wiki/Guide use were saved.\n""", encoding="utf-8")
    (out / "SUMMARY.md").write_text("""# T21 BUILDING-UPGRADE-R6 summary\n\nFourteen HQ definitions across 00/02 preserve seven levels and two archive variants. Each level 1–6 declares the next HQ blueprint in `BuildingDesc.upgrade`; level 7 is terminal in the selected files. `headquarters.lua` handles completion effects and level lookup, while `building_creator.lua` reacts to `evt:GetUpgrading()` with an upgrade effect/timer branch and resets the local flag at build exit. No selected Lua source proves the upgrade trigger, payment or physical blueprint replacement.\n\nResearch context preserves the five building-exists gates for HQ3–6 and the separate alien5 requirement on the research name HQ7. The alien5 node has no physical HQ7 `building_exists.lua` consumer. This is a bounded negative/unknown result, not proof that no engine-side condition exists.\n\nIndependent original-context verification passed 36/36 after one verifier-only repair; package integrity is recorded separately.\n""", encoding="utf-8")
    print(json.dumps({"out": str(out), "entities": len(entities), "research_nodes": len(data["research_tree"]["nodes"]), "search_hits": data["targeted_search"]["hit_count"]}, indent=2))


if __name__ == "__main__":
    main()

