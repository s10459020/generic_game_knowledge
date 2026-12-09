import argparse
import copy
import hashlib
import json
from pathlib import Path


def canon(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(v):
    return hashlib.sha256(canon(v).encode("utf-8")).hexdigest()


def relations(doc):
    return [c for c in doc["changes"]["analyze"]["analyze.claim"] if c["content"]["assertion"]["kind"] == "game.relationship"]


def has_relation(doc, needle):
    return any(needle in c["id"] for c in relations(doc))


def chain(doc, level):
    prefix = "riftbreaker:r23:claim:relation:crystal_collector" + ("" if level == "crystal_collector" else "_" + level.split("_")[-1])
    # IDs are exact source identities; query by the asserted parent blueprint instead of prose.
    a = [c for c in relations(doc) if c["id"].endswith(":declared-drone-blueprint") and c["content"]["assertion"]["content"]["attributes"].get("parentBlueprint") == "buildings/resources/" + level]
    b = [c for c in relations(doc) if c["id"].endswith(":base-resource-collector")]
    c = [c for c in relations(doc) if c["id"].endswith(":drone-crystal_collector:script")]
    return {"building": level, "buildingToDrone": [x["id"] for x in a], "droneToBase": [x["id"] for x in b], "droneToScript": [x["id"] for x in c], "complete": bool(a and b and c)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.out)
    doc = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    levels = ["crystal_collector", "crystal_collector_lvl_2", "crystal_collector_lvl_3"]
    base_chains = [chain(doc, x) for x in levels]
    removed_id = next(c["id"] for c in relations(doc) if c["id"].endswith(":drone-crystal_collector:script"))
    withdrawn = copy.deepcopy(doc)
    withdrawn["changes"]["analyze"]["analyze.claim"] = [c for c in relations(withdrawn) if c["id"] != removed_id] + [c for c in withdrawn["changes"]["analyze"]["analyze.claim"] if c["content"]["assertion"]["kind"] == "game.object"]
    withdrawn_chains = [chain(withdrawn, x) for x in levels]
    dependency = {"schema": "ggk.t20.ktc_native_autonomy_r23.dependency_test", "withdrawnClaim": removed_id, "before": base_chains, "after": withdrawn_chains, "pass": all(x["complete"] for x in base_chains) and all(not x["complete"] for x in withdrawn_chains), "meaning": "Removing the shared crystal-drone script edge makes the selected static chain unresolved; this is a candidate dependency test, not runtime dependency proof."}
    repeat_a, repeat_b = canon(doc), canon(copy.deepcopy(doc))
    repeat = {"schema": "ggk.t20.ktc_native_autonomy_r23.repeat_conflict_test", "repeat": {"sameCanonical": repeat_a == repeat_b, "hash": sha(doc)}, "pass": repeat_a == repeat_b}
    conflict = copy.deepcopy(doc)
    original = next(c for c in conflict["changes"]["analyze"]["analyze.claim"] if c["id"] == removed_id)
    mutated = copy.deepcopy(original)
    mutated["content"]["assertion"]["content"]["attributes"]["targetBlueprint"] = "units/drones/CONFLICTED"
    conflict["changes"]["analyze"]["analyze.claim"].append(mutated)
    seen, conflicting = {}, []
    for c in conflict["changes"]["analyze"]["analyze.claim"]:
        sig = canon(c["content"])
        if c["id"] in seen and seen[c["id"]] != sig:
            conflicting.append(c["id"])
        seen[c["id"]] = sig
    conflict_result = {"sameId": removed_id, "conflictingIds": sorted(set(conflicting)), "pass": removed_id in conflicting, "policy": "same candidate identity with different literal projection is rejected"}
    repeat["conflict"] = conflict_result
    app = json.loads((root / "APP_RESULT.json").read_text(encoding="utf-8"))
    app_consumption = {"schema": "ggk.t20.ktc_native_autonomy_r23.app_consumption", "question": app["question"], "savedRecord": "CONTRIBUTION.json", "chains": base_chains, "wrongVariant": app["wrongVariant"], "missingEvidence": app["missingEvidence"], "qualification": app["answer"]["qualification"], "effective": app["answer"]["effectiveCollectorMechanism"], "pass": all(x["complete"] for x in base_chains) and app["wrongVariant"]["result"] == "unsupported_wrong_variant" and app["missingEvidence"]["result"] == "unresolved_missing_link"}
    result = {"schema": "ggk.t20.ktc_native_autonomy_r23.consumer_tests", "counts": {"claims": len(doc["changes"]["analyze"]["analyze.claim"]), "definitions": len(doc["changes"]["game"]["game.definition"])}, "appConsumption": app_consumption, "dependency": dependency, "repeatConflict": repeat, "pass": app_consumption["pass"] and dependency["pass"] and repeat["pass"] and conflict_result["pass"]}
    (root / "APP_CONSUMPTION.json").write_text(json.dumps(app_consumption, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "DEPENDENCY_TEST.json").write_text(json.dumps(dependency, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "REPEAT_CONFLICT_TEST.json").write_text(json.dumps(repeat, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "CONSUMER_TESTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "app": app_consumption["pass"], "dependency": dependency["pass"], "repeat": repeat["pass"], "conflict": conflict_result["pass"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
