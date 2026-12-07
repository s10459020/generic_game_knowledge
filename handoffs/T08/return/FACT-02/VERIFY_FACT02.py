"""FACT-02 real-source and negative acceptance tests.

The expected source facts are supplied by the fixed independent reader
INDEPENDENT_RAW.json; this runner never edits the game installation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SERVICE = Path(__file__).with_name("FACT02_STATIC_WIKI.py")
if not SERVICE.is_file():
    SERVICE = Path(__file__).with_name("STATIC_WIKI.py")
sys.path.insert(0, str(SERVICE.parent))
import importlib.util

spec = importlib.util.spec_from_file_location("fact02_service", SERVICE)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = module
spec.loader.exec_module(module)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--appid", default="780310")
    parser.add_argument("--buildid", default="22623738")
    parser.add_argument("--manifest-sha256", default="4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37")
    parser.add_argument("--independent-raw")
    args = parser.parse_args()
    kwargs = {
        "expected_appid": args.appid,
        "expected_buildid": args.buildid,
        "expected_manifest_sha256": args.manifest_sha256,
    }
    game_root = args.game_root
    expected = load_json(Path(args.independent_raw) if args.independent_raw else Path(__file__).with_name("INDEPENDENT_RAW.json"))
    p = {"archive": "00_win_data.zip", "object_name": "plant_biomass_powerplant", "occurrence": 1, "configuration": "default", "mode": "native"}
    k = {"archive": "00_win_data.zip", "object_name": "carbonium_factory", "occurrence": 1, "configuration": "default", "mode": "native"}
    checks = {}

    q_p = module.query_source(game_root, **p, **kwargs)
    q_k = module.query_source(game_root, **k, **kwargs)
    checks["query_p_ok"] = q_p["status"] == "ok"
    checks["query_k_ok"] = q_k["status"] == "ok"
    checks["query_version"] = q_p.get("service_version") == "FACT-02-0.2" and q_p["contract_version"] == "MVP-Static-0.1"

    comparison = module.compare_sources(game_root, left=p, right=k, fields=("carbonium", "steel", "building_time", "require"), **kwargs)
    checks["compare_real"] = comparison["status"] == "ok"
    checks["compare_carbonium_greater"] = comparison["fields"]["carbonium"]["status"] == "greater"
    checks["compare_steel_unknown"] = comparison["fields"]["steel"]["status"] == "unknown"
    checks["compare_time_equal"] = comparison["fields"]["building_time"]["status"] == "equal"
    checks["compare_require_equal"] = comparison["fields"]["require"]["status"] == "equal"
    reverse = module.compare_sources(game_root, left=k, right=p, fields=("carbonium",), **kwargs)
    checks["compare_reverse_less"] = reverse["fields"]["carbonium"]["status"] == "less"

    supported = module.verify_claim(game_root, {
        **p, "field": "carbonium", "expected_raw_token": '"100"',
        "source_revision": {"appid": args.appid, "buildid": args.buildid, "manifest_sha256": args.manifest_sha256},
    })
    contradicted = module.verify_claim(game_root, {
        **p, "field": "carbonium", "expected_raw_token": '"999"',
        "source_revision": {"appid": args.appid, "buildid": args.buildid, "manifest_sha256": args.manifest_sha256},
    })
    missing = module.verify_claim(game_root, {
        **k, "field": "steel", "expected_raw_token": '"20"',
        "source_revision": {"appid": args.appid, "buildid": args.buildid, "manifest_sha256": args.manifest_sha256},
    })
    effective = module.verify_claim(game_root, {**p, "mode": "effective", "field": "carbonium", "expected_raw_token": '"100"'})
    checks["verify_supported"] = supported["status"] == "supported"
    checks["verify_contradicted"] = contradicted["status"] == "contradicted"
    checks["verify_missing_unknown"] = missing["status"] == "unknown"
    checks["verify_effective_unknown"] = effective["status"] == "unknown"

    explanation = module.explain_fact(game_root, **p, field="carbonium", **kwargs)
    explain_missing = module.explain_fact(game_root, **k, field="steel", **kwargs)
    checks["explain_trace"] = explanation["status"] == "ok" and explanation["trace"]["location"]["line"] == 27
    checks["explain_unknown_effective"] = any("effective payment" in item for item in explanation["unknowns"])
    checks["explain_missing_unknown"] = explain_missing["status"] == "unknown"

    wrong_revision = module.query_source(game_root, **p, expected_appid=args.appid, expected_buildid="wrong-build")
    bad_field = module.compare_sources(game_root, left=p, right=k, fields=("not_a_native_field",), **kwargs)
    effective_compare = module.compare_sources(game_root, left={**p, "mode": "effective"}, right=k, fields=("carbonium",), **kwargs)
    checks["wrong_revision_rejected"] = wrong_revision["status"] == "rejected"
    checks["bad_field_rejected"] = bad_field["status"] == "rejected"
    checks["effective_compare_unknown"] = effective_compare["status"] == "unknown"

    for name, case in expected["cases"].items():
        observed = q_p if name == "plant_biomass_powerplant" else q_k
        exp = case
        checks[f"independent_{name}_sha"] = observed["source"]["sha256"] == exp["sha256"]
        checks[f"independent_{name}_member"] = observed["source"]["member"] == exp["member"]
        checks[f"independent_{name}_time"] = observed["configuration"]["building_time"]["native_token"] == exp["building_time"]
    checks["independent_p_carbonium"] = q_p["configuration"]["field_status"]["carbonium"]["entries"][0]["native_token"] == '"100"'
    checks["independent_k_carbonium"] = q_k["configuration"]["field_status"]["carbonium"]["entries"][0]["native_token"] == '"50"'

    result = {
        "status": "pass" if all(checks.values()) else "fail",
        "service": str(SERVICE.name),
        "source_revision": expected["source_revision"],
        "checks": checks,
        "observed": {
            "query": {"p": q_p, "k": q_k},
            "compare": comparison,
            "compare_reverse": reverse,
            "verify": {"supported": supported, "contradicted": contradicted, "missing": missing, "effective": effective},
            "explain": {"p_carbonium": explanation, "k_steel": explain_missing},
            "negative": {"wrong_revision": wrong_revision, "bad_field": bad_field, "effective_compare": effective_compare},
        },
        "limitations": [
            "Real source only: direct native ZIP read with fixed AppID/BuildID/manifest fingerprint.",
            "Native tokens are not assigned units or effective runtime semantics.",
            "This runner does not execute the game or referenced Lua scripts.",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())


