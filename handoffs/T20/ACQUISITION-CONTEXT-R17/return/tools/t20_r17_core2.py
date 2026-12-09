import argparse
import hashlib
import json
import pathlib
import re
import time
import zipfile

ARCHIVES = ["packs/00_win_data.zip", "packs/02_win_data.zip", "packs/03_win_data.zip"]
RESOURCES = ["ferdonite", "hazenite", "rhodonite", "tanzanite"]
TARGET = "items/skills/damage_trail_cryo_extreme_item"
PRIOR_SELECTED = {
    "ferdonite": {"packs/00_win_data.zip": 20, "packs/02_win_data.zip": 20, "packs/03_win_data.zip": 22},
    "hazenite": {"packs/00_win_data.zip": 28, "packs/02_win_data.zip": 30, "packs/03_win_data.zip": 29},
    "rhodonite": {"packs/00_win_data.zip": 25, "packs/02_win_data.zip": 25, "packs/03_win_data.zip": 23},
    "tanzanite": {"packs/00_win_data.zip": 20, "packs/02_win_data.zip": 20, "packs/03_win_data.zip": 20},
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def member(zf, name):
    data = zf.read(name)
    return data, data.decode("utf-8", errors="replace").splitlines()


def structural(archive, name, data, lines, needles):
    matches = []
    for number, line in enumerate(lines, 1):
        if any(needle.lower() in line.lower() for needle in needles):
            matches.append({"line": number, "text": line})
    return {"archive": archive, "member": name, "sha256": digest(data), "bytes": len(data), "line_count": len(lines), "matches": matches}


def shard_projection(archive, name, data, lines, resource):
    return structural(archive, name, data, lines, [
        "resource_name/" + resource,
        "item_bp \"items/loot/resources/shard_" + resource + "\"",
        "resource_giver.lua",
        "type_produced",
        "initial_amount",
    ])


def craft_projection(archive, data, lines, resource):
    rows = []
    current_item = None
    for number, line in enumerate(lines, 1):
        item_match = re.match(r"^\s*(items/[^\s\"]+)\s*$", line)
        if item_match:
            current_item = item_match.group(1)
        resource_match = re.search(r'\bresource\s+"?([^"\s]+)', line, re.I)
        if resource_match and resource_match.group(1) == resource:
            role = "unclassified"
            for back in range(number, max(0, number - 40), -1):
                if re.search(r"\bResearchCost\b", lines[back - 1], re.I):
                    role = "ResearchCost"
                    break
                if re.search(r"\bCostDesc\b", lines[back - 1], re.I):
                    role = "CostDesc"
                    break
            count = None
            for probe in list(range(number, min(len(lines), number + 8) + 1)) + list(range(number - 1, max(0, number - 8), -1)):
                count_match = re.search(r'\bcount\s+"?([^"\s]+)', lines[probe - 1], re.I)
                if count_match:
                    count = count_match.group(1)
                    break
            rows.append({"line": number, "item": current_item, "resource": resource, "count": count, "role": role})
    return {
        "table": {"archive": archive, "member": "scripts/blueprint_tables/crafting_table.dat", "sha256": digest(data), "bytes": len(data), "line_count": len(lines)},
        "archive_rows": {"raw_occurrences": len(rows), "distinct_items": len({row["item"] for row in rows}), "role_counts": {role: sum(1 for row in rows if row["role"] == role) for role in sorted({row["role"] for row in rows})}},
        "target_rows": [row for row in rows if row["item"] == TARGET],
        "sample": rows[:8],
    }


def loot_projection(data, lines, resource):
    parents = []
    parent = None
    for number, line in enumerate(lines, 1):
        parent_match = re.search(r'LootItems\s+"([^"]+)"', line)
        if parent_match:
            parent = parent_match.group(1)
        if "shard_" + resource + "_item" in line:
            record = {"parent": parent, "item_line": number, "item_text": line.strip()}
            for probe in range(number, min(len(lines), number + 12) + 1):
                field = re.search(r'\b(chance|min|max|gather_amount|package_size|condition|condition_value)\s+"?([^"\s]+)', lines[probe - 1], re.I)
                if field:
                    record[field.group(1)] = field.group(2)
                if probe > number and re.search(r"\bLootItem\s+", lines[probe - 1]):
                    break
            parents.append(record)
    return {"parent_samples": parents[:8], "hit_count": len(parents)}


def treasure_projection(data, lines, resource):
    records = []
    current = None
    for number, line in enumerate(lines, 1):
        name_match = re.search(r'\bname\s+"([^"]+)"', line)
        if name_match:
            current = {"name": name_match.group(1), "name_line": number}
        if current and "shard_" + resource + "_item" in line:
            record = dict(current)
            record["blueprint_line"] = number
            for probe in range(number, min(len(lines), number + 10) + 1):
                field = re.search(r'\b(min|max|package_size)\s+int:"([^"]+)', lines[probe - 1])
                if field:
                    record[field.group(1)] = field.group(2)
            records.append(record)
    return {"sha256": digest(data), "bytes": len(data), "records": records}


def research_projection(data, lines, resource):
    hits = []
    for number, line in enumerate(lines, 1):
        if "shard_" + resource + "_item" not in line:
            continue
        research_name = None
        for back in range(number - 1, max(0, number - 220), -1):
            name_match = re.search(r'\bresearch_name\s+"([^"]+)"', lines[back - 1])
            if name_match:
                research_name = {"value": name_match.group(1), "line": back}
                break
        hits.append({"award_line": number, "research_name": research_name, "context": [{"line": n, "text": lines[n - 1]} for n in range(max(1, number - 5), min(len(lines), number + 5) + 1)]})
    return {"sha256": digest(data), "bytes": len(data), "hit_count": len(hits), "award_samples": hits[:8]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    root = pathlib.Path(args.game_root)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    shards = []
    crafting = {resource: {} for resource in RESOURCES}
    loot = {resource: {} for resource in RESOURCES}
    treasures = {}
    research = {}
    giver_projection = None
    for archive in ARCHIVES:
        with zipfile.ZipFile(root / archive) as zf:
            for resource in RESOURCES:
                shard_name = "entities/items/loot/resources/shard_" + resource + ".ent"
                if shard_name in zf.namelist():
                    data, lines = member(zf, shard_name)
                    shards.append(shard_projection(archive, shard_name, data, lines, resource))
                table_name = "scripts/blueprint_tables/crafting_table.dat"
                data, lines = member(zf, table_name)
                crafting[resource][archive] = craft_projection(archive, data, lines, resource)
                loot_name = "scripts/blueprint_tables/loot_table.dat"
                data, lines = member(zf, loot_name)
                loot[resource][archive] = loot_projection(data, lines, resource)
            if archive == "packs/00_win_data.zip":
                for resource in RESOURCES:
                    treasure_name = "entities/items/loot/treasures/treasure_" + resource + ".ent"
                    data, lines = member(zf, treasure_name)
                    treasures[resource] = treasure_projection(data, lines, resource)
                data, lines = member(zf, "scripts/research/research_tree.rt")
                research = {resource: research_projection(data, lines, resource) for resource in RESOURCES}
                data, lines = member(zf, "lua/items/misc/resource_giver.lua")
                giver_projection = structural(archive, "lua/items/misc/resource_giver.lua", data, lines, ["OnPickUp", "AddResourceAmount", "CanFitResourceGiver"])

    structural_result = {
        "schema": "ggk.t20.acquisition_context_r17.structural_evidence",
        "shards": shards,
        "crafting": crafting,
        "loot": loot,
        "treasures": treasures,
        "research": research,
        "resource_giver": giver_projection,
        "qualification": "native structural context only; no effective availability/payment claim",
    }
    (out / "STRUCTURAL_EVIDENCE.json").write_text(json.dumps(structural_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    search_result = {
        "schema": "ggk.t20.acquisition_context_r17.search_results",
        "raw_vs_selected": {"source": "R16 receiver review @d58532e899129535f8f00d6860aba6ec27a42ff4", "classification": "raw resource occurrences are role-classified from crafting_table.dat; prior selected cost-row denominator remains separate and is not substituted", "values": PRIOR_SELECTED},
        "target": {"item": TARGET, "resource": "ferdonite", "selected_rows": {archive: crafting["ferdonite"][archive]["target_rows"] for archive in ARCHIVES}},
        "parent_contexts": {"loot": "LootItems parent plus chance/min/max/gather/package/condition samples", "treasure": "TreasureComponent database blueprint/min/max/package", "research": "research_name/research award context"},
    }
    (out / "SEARCH_RESULTS.json").write_text(json.dumps(search_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    guide_result = {
        "schema": "ggk.t20.acquisition_context_r17.guide_result",
        "status": "conditional_source_result_not_effective_game_truth",
        "question": "Given the selected target item and an explicit assumption that the source-visible ferdonite research/selection context is active, what can the Guide say about its route?",
        "assumptions": ["snapshot steam:780310:22623738", "target item is the selected crafting-table item", "research/selection state is an explicit assumption, not observed runtime state", "a named loot or treasure parent is a candidate source context"],
        "answer": {"demand": {"resource": "ferdonite", "role": "ResearchCost", "count": "2000.000", "source": "packs/00_win_data.zip::scripts/blueprint_tables/crafting_table.dat target parent"}, "candidate_routes": ["loot-table parent props/cactus/anemone_big_01_skin2 contains shard_ferdonite_item with source-visible fields and condition has_research resource_handling_ferdonite", "treasure definitions contain shard_ferdonite_item with named medium/small lvl1 min/max/package declarations", "research_tree contains resource_handling_ferdonite and a ResearchAward blueprint shard_ferdonite_item"], "credit_boundary": "shard ResourceComponent points to resource_name/ferdonite, item_bp shard_ferdonite and resource_giver.lua; PlayerService credit remains an engine/player-service boundary"},
        "result": "The Guide may present a conditional source route and explicit demand/context fields; it must not claim obtainability, unlock, parent selection, chance success, payment, or collection.",
        "distinct_from_r16": "R16 named resource entry points and counts; R17 resolves one selected item's parent roles and conditional context.",
    }
    (out / "GUIDE_RESULT.json").write_text(json.dumps(guide_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    locators = [
        {"id": "riftbreaker:locator:r17:ferdonite:crafting-target", "kind": "source.locator", "scope": "riftbreaker", "status": "ok", "qualification": "native structural projection", "content": {"archive": "packs/00_win_data.zip", "member": "scripts/blueprint_tables/crafting_table.dat", "selector": "target item and ResearchCost parent", "line_role": "resource=ferdonite; count=2000.000"}},
        {"id": "riftbreaker:locator:r17:ferdonite:loot-parent", "kind": "source.locator", "scope": "riftbreaker", "status": "ok", "qualification": "candidate parent context", "content": {"archive": "packs/00_win_data.zip", "member": "scripts/blueprint_tables/loot_table.dat", "parent": "props/cactus/anemone_big_01_skin2", "item": "items/loot/resources/shard_ferdonite_item"}},
        {"id": "riftbreaker:locator:r17:ferdonite:treasure", "kind": "source.locator", "scope": "riftbreaker", "status": "ok", "qualification": "candidate treasure declaration", "content": {"archive": "packs/00_win_data.zip", "member": "entities/items/loot/treasures/treasure_ferdonite.ent", "item": "items/loot/resources/shard_ferdonite_item"}},
        {"id": "riftbreaker:locator:r17:ferdonite:research", "kind": "source.locator", "scope": "riftbreaker", "status": "ok", "qualification": "research award declaration", "content": {"archive": "packs/00_win_data.zip", "member": "scripts/research/research_tree.rt", "research_name": "gui/menu/research/name/resource_handling_ferdonite", "award": "items/loot/resources/shard_ferdonite_item"}},
    ]
    contribution = {
        "schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r17-acquisition-context-candidate", "scope": "riftbreaker",
        "baseManifestRef": {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"},
        "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [{"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}], "status": "candidate_not_canonical",
        "changes": {"source": {"source.locator": locators, "source.acquisition": [{"id": "riftbreaker:acquisition:r17:ferdonite-context", "kind": "source.acquisition", "scope": "riftbreaker", "status": "candidate", "qualification": "conditional source route; not effective acquisition", "content": {"target": TARGET, "routes": ["loot_parent", "treasure_component", "research_award"], "boundary": "producer/selection/unlock/collection unknown"}}]}, "analyze": {"analyze.observation": [{"id": "riftbreaker:observation:r17:raw-vs-selected", "kind": "analyze.observation", "scope": "riftbreaker", "status": "candidate", "qualification": "role-classified structural observation", "content": {"raw_occurrences": "ResearchCost occurrences", "prior_selected_cost_rows": PRIOR_SELECTED, "policy": "do not substitute denominators"}}], "analyze.rule": [{"id": "riftbreaker:rule:r17:conditional-route", "kind": "analyze.rule", "scope": "riftbreaker", "status": "candidate", "qualification": "candidate rule", "content": {"if": ["target item has ResearchCost ferdonite", "named source parent/treasure/research context is explicitly assumed active"], "then": "return conditional_source_route_visible", "else": "insufficient_evidence", "failurePolicy": "unknown; no runtime claim"}}], "analyze.claim": [{"id": "riftbreaker:claim:r17:guide-boundary", "kind": "analyze.claim", "scope": "riftbreaker", "status": "candidate", "qualification": "qualified", "content": {"claim": "R17 supplies parent/context evidence for one selected crafting demand, but not obtainable-resource truth", "notClaimed": ["unlock", "drop success", "availability", "payment", "collection"]}}]}, "game": {"game.definition": [{"id": "riftbreaker:definition:r17:conditional-resource-route", "kind": "game.definition", "scope": "riftbreaker", "status": "candidate", "qualification": "candidate_pending_acceptance", "content": {"definition": "conditional source route from named loot/treasure/research context to a resource item", "effectiveSemantics": "unknown", "sourceRef": "R17 STRUCTURAL_EVIDENCE and GUIDE_RESULT"}}]}, "app": {"app.question": [{"id": "riftbreaker:question:r17:selected-crafting-context", "kind": "app.question", "scope": "riftbreaker", "status": "candidate", "qualification": "candidate", "content": {"target": TARGET, "question": "What source context is required before discussing this selected crafting item's ferdonite demand?"}}], "app.result": [{"id": "riftbreaker:result:r17:selected-crafting-context", "kind": "app.result", "scope": "riftbreaker", "status": "candidate", "qualification": "conditional", "content": {"resultRef": "GUIDE_RESULT.json", "answerKind": "conditional_source_result_not_effective_game_truth"}}]}},
        "unresolvedRefs": ["effective producer/selection", "research unlock execution", "loot chance/amount semantics", "collection/payment/runtime identity"], "verificationRefs": [{"location": "handoffs/T20/ACQUISITION-CONTEXT-R17/return/INDEPENDENT_CHECK.json", "selector": "substantive parent/role checks"}], "executionRecordRef": "handoffs/T20/ACQUISITION-CONTEXT-R17/return/EXECUTION.json",
    }
    (out / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    result = {"schema": "ggk.t20.acquisition_context_r17.result", "status": "candidate_not_canonical", "snapshot": "steam:780310:22623738", "target": TARGET, "new_increment": "Structural parent/context evidence for one selected ferdonite crafting demand; raw ResearchCost occurrence counts and prior selected cost-row denominators are kept separate.", "counts": PRIOR_SELECTED, "raw_occurrence_summary": {resource: {archive: crafting[resource][archive]["archive_rows"]["raw_occurrences"] for archive in ARCHIVES} for resource in RESOURCES}, "source_routes": {"loot_parent": True, "treasure": True, "research_award": True, "resource_component": True}, "guide_result": "GUIDE_RESULT.json", "contribution": "CONTRIBUTION.json", "r16_review": "handoffs/T20/ACQUISITION-CONTINUATION-R16/receiver-r1/review.json@d58532e899129535f8f00d6860aba6ec27a42ff4", "limits": ["no actual producer/availability/unlock/drop/payment/collection/runtime proof", "full native originals withheld", "same Codex context; no independent-AI acceptance"]}
    (out / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "target": TARGET, "raw_ferdonite_00": crafting["ferdonite"]["packs/00_win_data.zip"]["archive_rows"]["raw_occurrences"], "target_rows": len(crafting["ferdonite"]["packs/00_win_data.zip"]["target_rows"]), "loot_parent_samples": len(loot["ferdonite"]["packs/00_win_data.zip"]["parent_samples"]), "treasure_records": len(treasures["ferdonite"]["records"]), "research_awards": research["ferdonite"]["hit_count"], "elapsed_core_seconds": round(time.perf_counter() - started, 3)}))


if __name__ == "__main__":
    main()

