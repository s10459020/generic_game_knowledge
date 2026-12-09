import argparse
import hashlib
import json
from pathlib import Path


def canon(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    c = json.loads((root / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    s = json.loads((root / "SOURCE_EVIDENCE.json").read_text(encoding="utf-8"))
    consumer = json.loads((root / "CONSUMER_TESTS.json").read_text(encoding="utf-8"))
    defs = c["changes"]["game"]["game.definition"]
    claims = c["changes"]["analyze"]["analyze.claim"]
    selected = {x["member"]: x["sha256"] for x in s["selectedMembers"]}
    checks = [
        {"id": "schema:r3", "pass": c["schema"] == "ggk.contribution.r3" and c["frameworkRevision"] == "AI-Native-R3"},
        {"id": "definitions:shape", "pass": len(defs) == 1 and all(d["kind"] == "game.definition" and d["qualification"] == "candidate" and d["content"]["definitionId"] and d["content"]["definitionRevision"] and d["content"]["validation"] for d in defs)},
        {"id": "claims:unique-and-shaped", "pass": len(claims) == len({x["id"] for x in claims}) and all(x["kind"] == "analyze.claim" and x["qualification"] == "candidate" and x["definitionRef"]["id"] and x["evidence"] and x["coverage"]["limits"] for x in claims)},
        {"id": "claims:source-variant", "pass": all(x["context"]["nativeVariant"] == "packs/00_win_data.zip" for x in claims)},
        {"id": "evidence:member-digests", "pass": all((e["location"].split("local:packs/00_win_data.zip/", 1)[1] in selected) and e["digest"] == selected[e["location"].split("local:packs/00_win_data.zip/", 1)[1]] for x in claims for e in x["evidence"] if e["location"].startswith("local:packs/00_win_data.zip/"))},
        {"id": "relationships:exact-participants", "pass": all(len(x["content"]["assertion"]["content"].get("participants", [])) >= 2 and all(p.get("id") and p.get("token") for p in x["content"]["assertion"]["content"]["participants"]) for x in claims if x["content"]["assertion"]["kind"] == "game.relationship")},
        {"id": "candidate-only:no-acceptance", "pass": c["extensions"]["status"] == "candidate_only_not_effective_game" and all(x["qualification"] != "accepted" for x in defs + claims)},
        {"id": "consumption:pass", "pass": consumer["pass"]},
    ]
    failed = [x["id"] for x in checks if not x["pass"]]
    result = {"schema": "ggk.t20.native_context_autonomy_r24.record_check", "status": "pass" if not failed else "fail", "checks": checks, "failed": failed, "counts": {"definitions": len(defs), "claims": len(claims), "relationships": sum(x["content"]["assertion"]["kind"] == "game.relationship" for x in claims), "objects": sum(x["content"]["assertion"]["kind"] == "game.object" for x in claims)}}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["status"] == "pass", "failed": failed, "counts": result["counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
