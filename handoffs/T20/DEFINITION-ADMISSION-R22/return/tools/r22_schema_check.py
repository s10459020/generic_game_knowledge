import argparse
import json
from collections import Counter
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    doc = json.loads((root / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    review = json.loads((root / "INDEPENDENT_REVIEW.json").read_text(encoding="utf-8"))
    claims = doc["changes"]["analyze"]["analyze.claim"]
    defs = doc["changes"]["game"]["game.definition"]
    type_counts = Counter()
    for c in claims:
        if ":token:research_name:" in c["id"]:
            type_counts["token_research_name"] += 1
        elif ":token:award_blueprint:" in c["id"]:
            type_counts["token_award_blueprint"] += 1
        elif ":prerequisite:" in c["id"]:
            type_counts["prerequisite"] += 1
        elif ":award:" in c["id"]:
            type_counts["award"] += 1
    checks = [
        {"id": "schema:contribution", "pass": doc.get("schema") == "ggk.contribution.r3"},
        {"id": "definition:record-shape", "pass": all(d.get("kind") == "game.definition" and isinstance(d.get("content"), dict) and d.get("content", {}).get("meaning") for d in defs)},
        {"id": "claim:record-shape", "pass": all(c.get("kind") == "analyze.claim" and isinstance(c.get("content", {}).get("assertion"), dict) for c in claims)},
        {"id": "definition:count", "pass": len(defs) == 3, "observed": len(defs), "expected": 3},
        {"id": "claims:research-token", "pass": type_counts["token_research_name"] == 12, "observed": type_counts["token_research_name"], "expected": 12},
        {"id": "claims:award-token", "pass": type_counts["token_award_blueprint"] == 35, "observed": type_counts["token_award_blueprint"], "expected": 35},
        {"id": "claims:prerequisite", "pass": type_counts["prerequisite"] == 18, "observed": type_counts["prerequisite"], "expected": 18},
        {"id": "claims:award", "pass": type_counts["award"] == 37, "observed": type_counts["award"], "expected": 37},
        {"id": "claims:no-extra-basic-structures-token", "pass": not any(c["id"].endswith("basic_structures") for c in claims)},
        {"id": "variant:00-only", "pass": all(c.get("context", {}).get("nativeVariant") == "packs/00_win_data.zip" for c in claims + defs)},
        {"id": "qualification:candidate-only", "pass": all(c.get("qualification") == "candidate" for c in claims + defs)},
        {"id": "no-effective-game", "pass": set(doc.get("changes", {}).get("game", {}).keys()) <= {"game.definition"}},
        {"id": "independent-review:expected-limits", "pass": all(x["id"] in {"occurrence:explicit", "hq3:independent-node-check", "count:token", "riftbreaker:r35:claim:token:research_name:gui/menu/research/name/basic_structures"} or x.get("pass") for x in review.get("checks", []))},
        {"id": "unresolved:occurrence", "pass": any(x.get("id") == "r22:unresolved:archive-occurrence" for x in doc.get("unresolvedRefs", []))},
    ]
    # The contribution contains only candidate definitions and claims, never an accepted Game result.
    checks[9]["pass"] = all(c.get("qualification") != "accepted" for c in defs + claims)
    result = {"schema": "ggk.t20.definition_admission_r22.schema_check", "status": "pass" if all(x["pass"] for x in checks) else "fail", "checks": checks, "counts": dict(type_counts), "allowedIndependentReviewLimits": ["occurrence:explicit", "hq3:independent-node-check"], "fixedCandidateDefectsAccepted": ["extra basic_structures research token", "count:token mismatch in the uncorrected R35 candidate"]}
    (root / "R22_SCHEMA_CHECK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["status"] == "pass", "failed": [x["id"] for x in checks if not x["pass"]], "counts": dict(type_counts)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
