#!/usr/bin/env python3
"""Package-level checks for T20/T21 RESOURCE-ACQUISITION-R10."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path

REQ = [
    "INDEX.json", "SOURCE_SHARDS.json", "SEARCH_RESULTS.json", "REFERENCE_CHAINS.json", "DIFF.json",
    "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "PACKAGE_CHECK.json",
    "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md",
]


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); args = ap.parse_args()
    root = Path(args.dir); checks = []; values = {}
    for name in REQ:
        ok = (root / name).is_file()
        checks.append({"name": f"required:{name}", "passed": ok, "detail": "exists" if ok else "missing"})
    for name in REQ:
        if name.endswith(".json") and (root / name).is_file():
            try:
                values[name] = json.loads((root / name).read_text(encoding="utf-8-sig"))
                checks.append({"name": f"json:{name}", "passed": isinstance(values[name], dict), "detail": "object"})
            except Exception as exc:
                checks.append({"name": f"json:{name}", "passed": False, "detail": type(exc).__name__})
    text = "\n".join(p.read_text(encoding="utf-8-sig", errors="replace") for p in root.rglob("*") if p.is_file())
    checks.append({"name": "public:no-private-root", "passed": not bool(re.search(r"[A-Za-z]:\\(?:Users|Gamer_Platform|Desktop|Windows)", text, re.I)), "detail": "private roots absent"})
    independent = values.get("INDEPENDENT_VERIFY.json", {})
    checks.append({"name": "independent:pass", "passed": independent.get("status") == "PASS" and independent.get("failed") == 0, "detail": f"status={independent.get('status')} failed={independent.get('failed')}"})
    index = values.get("INDEX.json", {})
    checks.append({"name": "index:delivery", "passed": index.get("delivery") == "T20/T21 RESOURCE-ACQUISITION-R10", "detail": index.get("delivery")})
    checks.append({"name": "index:scope", "passed": index.get("coverage", {}).get("allowlisted_body_members") == 25 and index.get("coverage", {}).get("search_archives") == 5, "detail": str(index.get("coverage"))})
    shards = values.get("SOURCE_SHARDS.json", {})
    checks.append({"name": "sources:bounded-members", "passed": len(shards.get("members", [])) == 25 and "full native originals" in shards.get("qualification", ""), "detail": f"members={len(shards.get('members', []))}"})
    searches = values.get("SEARCH_RESULTS.json", {}).get("queries", {})
    checks.append({"name": "search:required-queries", "passed": all(k in searches for k in ["biomass_plant", "biomass_animal", "resource_spawn", "player_credit", "loot_spawn", "loot_collect", "gatherable"]), "detail": f"queries={len(searches)}"})
    guide = values.get("GUIDE_RESULT.json", {})
    checks.append({"name": "guide:no-runtime", "passed": guide.get("no_runtime") is True, "detail": str(guide.get("no_runtime"))})
    checks.append({"name": "raw:first-failure-retained", "passed": (root / "RAW_RUN" / "independent_verify.initial_failure.stdout.json").is_file(), "detail": "initial verifier output retained"})
    checks.append({"name": "raw:final-output-retained", "passed": (root / "RAW_RUN" / "independent_verify.final.stdout.json").is_file(), "detail": "final verifier output retained"})
    checks.append({"name": "tools:reproducers", "passed": (root / "tools" / "t20_resource_acquisition_r10.py").is_file() and (root / "tools" / "t20_resource_acquisition_r10_verify.ps1").is_file(), "detail": "core and independent verifier present"})
    passed = sum(1 for x in checks if x["passed"]); failed = len(checks) - passed
    result = {"schema": "ggk.t20_t21.resource_acquisition_r10.package_check", "status": "PASS" if failed == 0 else "FAIL", "checks": checks, "passed": passed, "failed": failed}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
