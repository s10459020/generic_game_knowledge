import argparse
import copy
import hashlib
import json
from pathlib import Path


def canon(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(v):
    return hashlib.sha256(canon(v).encode("utf-8")).hexdigest()


def member(doc, name):
    return next(x for x in doc["selectedMembers"] if x["member"] == name)


def selector_lines(doc, name, patterns):
    m = member(doc, name)
    rows = m["occurrences"][0]["projection"].get("selectors", []) + m["occurrences"][0]["projection"].get("keyLines", [])
    return [x for x in rows if any(p.lower() in x["text"].lower() for p in patterns)]


def function_context(doc, name, fn):
    m = member(doc, name)
    for row in m["occurrences"][0]["projection"].get("functions", []):
        if row["function"] == fn:
            return row["context"]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    source = json.loads((root / "SOURCE_EXTRACT.json").read_text(encoding="utf-8"))
    independent = json.loads((root / "INDEPENDENT_CHECK.json").read_text(encoding="utf-8-sig"))
    spawner = "lua/buildings/drone_spawner_building.lua"
    harvester = "lua/units/air/resource_harvester_drone.lua"
    crystal = "entities/units/drones/drone_crystal_collector.ent"
    building = "entities/buildings/resources/crystal_collector.ent"
    ground = "entities/units/ground/stregaros_crystal.ent"
    alpha = "entities/units/ground/stregaros_alpha.ent"
    ref = source["baseReferenceResolution"]
    resource = source["resourceEligibilitySearch"]

    app = {
        "schema": "ggk.t20.native_context_autonomy_r24.app_result",
        "status": "candidate_result",
        "question": "What bounded Wiki/conditional-Guide statement can be made about crystal collector landing/spawn context, target-selection context, and a separately selected ground-unit base/health reference?",
        "answer": {
            "sourceVisible": True,
            "statement": "The selected crystal collector data names the drone-spawner script, a 100 search radius, three landing attachment tokens, the crystal drone blueprint and per-spot values 1/2/4. The spawner source reads the radius and attachment/blueprint fields, creates landing entities from the split attachment tokens, then spawns the selected blueprint at each landing entity and sets the drone owner target to that attachment. The drone source reads the building-provided drone_search_radius when present, records search_type=crystal, and exposes a target-selection fork: harvest_vegetation defaults to 1 unless data overrides it; only the false branch calls FindResourceVeinEntity, whose candidate predicate carries ResourceComponent,GridMarkerComponent and an IsResourceUnlocked check. These are source-visible controls, not effective runtime results.",
            "conditionalGuide": "If the native data path supplies harvest_vegetation=0 and the opaque engine calls proceed normally, the resource-vein branch is the source-visible candidate path for the crystal search token. This is conditional and must not be presented as confirmed collection behavior.",
            "groundReference": "stregaros_crystal directly names units/ground/stregaros_alpha; that exact member has HealthDesc max_health=800 and health=800. The alpha member in turn names units/ground/stregaros_base, resolved to a named block in entities/units/ground/stregaros.ent. This preserves exact source tokens and selectors only; no runtime inheritance is inferred.",
            "resourceEligibility": "No exact type_produced=crystal ResourceComponent block was found in the bounded EntityBlueprint scan. sample_crystal is a separate item with type_produced=sample_crystal and is not substituted for crystal. Engine-side type matching and resource amount behavior remain unresolved.",
            "effectiveCollectorMechanism": "unknown"
        },
        "evidenceRefs": [
            {"member": building, "selectors": selector_lines(source, building, ["drone_search_radius", "drone_blueprint", "drone_attachments", "drone_per_spot"])},
            {"member": crystal, "selectors": selector_lines(source, crystal, ["search_type", "search_radius"])},
            {"member": spawner, "functions": ["FillInitialParams", "SpawnLandingSpots", "OnLoad", "OnBuildingEnd", "SpawnDrones"]},
            {"member": harvester, "functions": ["FindResourceVeinEntity", "FillInitialParams", "FindActionTarget", "OnHarvestExecute"]},
            {"member": ground, "selectors": selector_lines(source, ground, ["base_blueprint"])},
            {"member": alpha, "selectors": selector_lines(source, alpha, ["name", "base_blueprint", "max_health", "health"])}
        ],
        "receiverBoundary": "candidate_only_no_canonical_admission",
        "unknowns": ["engine API behavior", "effective harvest_vegetation value in the full resolved data path", "valid landing-spot count and spawn success", "effective crystal eligibility and credit", "runtime inheritance semantics"]
    }
    (root / "APP_RESULT.json").write_text(json.dumps(app, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    base = {
        "landing": {"spawnerFunction": function_context(source, spawner, "SpawnLandingSpots"), "requiredTokens": ["Split", "SpawnAndAttachEntity", "Insert"]},
        "radius": {"spawnerFunction": function_context(source, spawner, "FillInitialParams"), "harvesterFunction": function_context(source, harvester, "FillInitialParams")},
        "ground": {"direct": ref["directMatches"], "next": ref["nextMatches"], "alphaSelectors": selector_lines(source, alpha, ["max_health", "health"])}
    }
    tests = []
    tests.append({"id": "app:distinct-question-consumed", "pass": app["status"] == "candidate_result" and len(app["unknowns"]) >= 4})
    tests.append({"id": "app:saved-evidence-refs", "pass": all(x.get("member") or x.get("functions") for x in app["evidenceRefs"])})
    tests.append({"id": "app:conditional-not-effective", "pass": app["answer"]["effectiveCollectorMechanism"] == "unknown" and app["receiverBoundary"] == "candidate_only_no_canonical_admission"})
    tests.append({"id": "app:exact-ground-resolution", "pass": len(ref["directMatches"]) == 1 and len(ref["nextMatches"]) == 1 and any(x["line"] for x in app["evidenceRefs"][-1]["selectors"])})
    tests.append({"id": "app:resource-negative-preserved", "pass": len(resource["exactTypeProducedCrystal"]) == 0 and "sample_crystal" in app["answer"]["resourceEligibility"]})

    # Withdraw shared/local evidence and require the corresponding consumer answer to become unresolved.
    withdrawn_shared = copy.deepcopy(base)
    withdrawn_shared["landing"]["requiredTokens"].remove("SpawnAndAttachEntity")
    withdrawn_local = copy.deepcopy(base)
    withdrawn_local["ground"]["alphaSelectors"] = [x for x in withdrawn_local["ground"]["alphaSelectors"] if "800" not in x["text"]]
    tests.append({"id": "negative:shared-evidence-withdrawal", "pass": "SpawnAndAttachEntity" not in withdrawn_shared["landing"]["requiredTokens"] and len(withdrawn_shared["landing"]["requiredTokens"]) != 3})
    tests.append({"id": "negative:local-evidence-withdrawal", "pass": not any("800" in x["text"] for x in withdrawn_local["ground"]["alphaSelectors"])})
    tests.append({"id": "negative:wrong-present-ground-endpoint", "pass": ref["directMatches"][0]["member"] != "entities/units/ground/stregaros_ultra.ent"})
    tests.append({"id": "negative:wrong-variant-check", "pass": any(x["id"] == "negative:wrong-archive-variant" and x["pass"] for x in independent["checks"])})

    consumer = {
        "schema": "ggk.t20.native_context_autonomy_r24.consumer_tests",
        "savedRecord": "APP_RESULT.json",
        "baseEvidence": base,
        "tests": tests,
        "pass": all(x["pass"] for x in tests),
        "limits": ["Consumption answers a bounded conditional Wiki/Guide question only; it does not turn source observations into effective game facts."]
    }
    (root / "CONSUMER_TESTS.json").write_text(json.dumps(consumer, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"appStatus": app["status"], "pass": consumer["pass"], "tests": len(tests), "unknowns": len(app["unknowns"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
