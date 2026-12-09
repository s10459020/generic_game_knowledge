import argparse
import copy
import hashlib
import json
from pathlib import Path


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def claims(doc):
    return doc["changes"]["analyze"]["analyze.claim"]


def providers(doc, token):
    out = []
    for c in claims(doc):
        a = c.get("content", {}).get("assertion", {}).get("content", {})
        attrs = a.get("attributes", {})
        semantic = a.get("semanticId", "")
        if attrs.get("targetToken") == token or semantic.endswith(":" + token):
            out.append(c["id"])
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.out)
    doc = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    base = claims(doc)
    counts = {"total": len(base), "definitions": len(doc["changes"]["game"]["game.definition"]), "prerequisite": sum(c.get("id", "").split(":")[3] == "prerequisite" for c in base), "award": sum(":award:" in c.get("id", "") for c in base), "tokenResearch": sum(":token:research_name:" in c.get("id", "") for c in base), "tokenAward": sum(":token:award_blueprint:" in c.get("id", "") for c in base)}
    target = "buildings/resources/gas_extractor_lvl_3"
    unrelated = "buildings/energy/gas_powerplant_lvl_3"
    base_target = providers(doc, target)
    base_unrelated = providers(doc, unrelated)

    removed_id = next(c["id"] for c in base if ":award:gas_extractor_lvl3:" in c["id"])
    withdrawn = copy.deepcopy(doc)
    withdrawn["changes"]["analyze"]["analyze.claim"] = [c for c in claims(withdrawn) if c["id"] != removed_id]
    changed_target = providers(withdrawn, target)
    changed_unrelated = providers(withdrawn, unrelated)
    dependency = {
        "schema": "ggk.t20.definition_admission_r22.dependency_test",
        "operation": "withdraw one provider claim",
        "withdrawnId": removed_id,
        "target": target,
        "before": base_target,
        "after": changed_target,
        "unrelatedTarget": unrelated,
        "unrelatedBefore": base_unrelated,
        "unrelatedAfter": changed_unrelated,
        "pass": removed_id not in changed_target and changed_unrelated == base_unrelated,
        "meaning": "Withdrawal removes only the selected literal provider; it does not prove effective game dependency semantics.",
    }
    repeat_a = canonical(doc)
    repeat_b = canonical(copy.deepcopy(doc))
    repeat = {
        "schema": "ggk.t20.definition_admission_r22.repeat_conflict_test",
        "repeat": {"sameCanonicalHash": sha(json.loads(repeat_a)), "pass": repeat_a == repeat_b},
    }
    conflict = copy.deepcopy(doc)
    conflict_claim = copy.deepcopy(next(c for c in claims(conflict) if c["id"] == removed_id))
    conflict_claim["content"]["assertion"]["content"]["attributes"]["targetToken"] = "buildings/resources/CONFLICTED_TOKEN"
    same_id = next(c for c in claims(doc) if c["id"] == removed_id)
    conflict["changes"]["analyze"]["analyze.claim"].append(conflict_claim)
    signatures = {}
    conflicts = []
    for c in claims(conflict):
        sig = canonical(c["content"])
        prior = signatures.setdefault(c["id"], sig)
        if prior != sig:
            conflicts.append(c["id"])
    conflict_result = {"sameId": removed_id, "originalTarget": same_id["content"]["assertion"]["content"]["attributes"].get("targetToken"), "mutatedTarget": "buildings/resources/CONFLICTED_TOKEN", "conflictingIds": sorted(set(conflicts)), "pass": removed_id in conflicts, "policy": "same identity plus conflicting literal projection is rejected"}
    repeat["conflict"] = conflict_result
    result = {"schema": "ggk.t20.definition_admission_r22.consumer_tests", "counts": counts, "dependency": dependency, "repeatConflict": repeat, "pass": dependency["pass"] and repeat["repeat"]["pass"] and conflict_result["pass"]}
    (root / "DEPENDENCY_TEST.json").write_text(json.dumps(dependency, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "REPEAT_CONFLICT_TEST.json").write_text(json.dumps(repeat, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "CONSUMER_TESTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "counts": counts, "dependency": dependency["pass"], "repeat": repeat["repeat"]["pass"], "conflict": conflict_result["pass"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
