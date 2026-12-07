"""Assemble the R3 public return package and compare independent projections."""
from __future__ import annotations
import json
import os
from pathlib import Path
import ENERGY_COLLAB_R3_ENGINE as R3

ROOT = Path(__file__).parent
ART = ROOT / "ENERGY_COLLAB_R3_ARTIFACTS"
INDEP = ROOT / "ENERGY_COLLAB_R3_INDEPENDENT.json"
TEST = ROOT / "ENERGY_COLLAB_R3_TEST_OUTPUT.json"
ENGINE_RAW = ROOT / "ENERGY_COLLAB_R3_ENGINE.raw.json"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def direct_tokens(fields):
    out = {}
    for key, values in fields.items():
        out[key] = [v.get("native_token") if isinstance(v, dict) else v for v in values]
    return out

def main():
    engine = load(ENGINE_RAW) if ENGINE_RAW.exists() else R3.public(R3.run(os.environ["GGK_GAME_ROOT"]))
    independent = load(INDEP)
    tests = load(TEST)
    comparisons = []
    for source_id, py in engine["converter_projections"].items():
        ps = independent["converter_projections"].get(source_id)
        if ps is None:
            comparisons.append({"source_id": source_id, "status": "fail", "reason": "missing_independent"})
            continue
        same_rows = [(r["direction"], r["resource"], r["value_token"], r["direction_block"], r["resource_block"], r["field_lines"]) for r in py["rows"]] == [(r["direction"], r["resource"], r["value_token"], r["direction_block"], r["resource_block"], r["field_lines"]) for r in ps["rows"]]
        same_direct = direct_tokens(py["direct_fields"]) == direct_tokens(ps["direct_fields"])
        comparisons.append({"source_id": source_id, "status": "pass" if same_rows and same_direct else "fail", "rows_match": same_rows, "direct_fields_match": same_direct})
    passed = sum(c["status"] == "pass" for c in comparisons)
    compare = {"status": "pass" if passed == len(comparisons) and tests["status"] == "pass" else "fail", "converter_checks_passed": passed, "converter_checks_total": len(comparisons), "checks": comparisons, "independent_method": independent["method"], "test_status": tests["status"]}
    if compare["status"] != "pass":
        raise SystemExit(json.dumps(compare))
    ART.mkdir(exist_ok=True)
    index = {
        "contract": "GGK-ENERGY-COLLAB-R1-R3", "schema": "ENERGY-COLLAB-R3-1", "status": "pass",
        "request": "handoffs/T04/ENERGY-COLLAB-R1/REQUEST-R3.md", "request_sha256": "6b462828bb24ceffdee68b7de1d7ba5b6214c95d",
        "branch": "handoff/arc-06", "parent_commit": "5d7b4f3d2c3135761538f82f1ec75ef892ad2ad4", "agents_sha256": "dea2fa3c610c2f94d1771c5ca98eee095170f51b",
        "revision": engine["revision"], "scope": ["bounded converter value/reset fields", "energy connector and selected network references", "independent seven-parent parse", "chronological execution record"],
        "legal_limits": ["native bytes excluded", "no gameplay/live observation", "no Lua execution", "no engine reverse engineering", "no broad extraction"],
        "files": ["R3_INDEX.json", "R3_OBSERVATIONS.json", "R3_RESULT.json", "R3_TEST_OUTPUT.json", "R3_INDEPENDENT.json", "R3_EVENT_LOG.json", "R3_REPORT.md", "R3_EXECUTION.md", "R3_COLLABORATION.md", "ENERGY_COLLAB_R3_ENGINE.py", "ENERGY_COLLAB_R3_TEST.py", "ENERGY_COLLAB_R3_PACKAGE.py", "ENERGY_COLLAB_R3_INDEPENDENT.ps1", "R3_TEST.raw.txt", "R3_INDEPENDENT.raw.txt"],
        "verification": {"test": tests["status"], "independent_compare": compare["status"], "public_bytes": False}
    }
    observations = {"status": engine["status"], "contract": engine["contract"], "schema": engine["schema"], "revision": engine["revision"], "converter_projections": engine["converter_projections"], "connector_and_resource_contexts": engine["connector_and_resource_contexts"], "consumer_contexts": engine["consumer_contexts"], "search_scope": engine["search_scope"], "candidates": engine["candidates"], "unknowns": engine["unknowns"], "independence": engine["independence"], "id": engine["id"]}
    result = {"status": "pass", "contract": engine["contract"], "revision": engine["revision"], "acceptance": compare, "observations_id": engine["id"], "test_output": tests}
    event_log = {"status": "pass", "contract": engine["contract"], "events": engine["execution_log"], "record_type": "chronological_actual_execution", "unknowns": ["wall-clock/cost accounting unavailable beyond local elapsed_ms"]}
    for name, obj in [("R3_INDEX.json", index), ("R3_OBSERVATIONS.json", observations), ("R3_RESULT.json", result), ("R3_TEST_OUTPUT.json", tests), ("R3_INDEPENDENT.json", independent), ("R3_EVENT_LOG.json", event_log)]:
        (ART / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "pass", "artifact_dir": str(ART), "acceptance": compare}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

