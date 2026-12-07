"""R3 executable acceptance checks; emits only public projections."""
from __future__ import annotations
import json
import os
from pathlib import Path
import ENERGY_COLLAB_R3_ENGINE as R3

ROOT = Path(__file__).parent
OUT = ROOT / "ENERGY_COLLAB_R3_TEST_OUTPUT.json"

def check(name, fn):
    try:
        detail = fn()
        return {"name": name, "status": "pass", "detail": detail}
    except Exception as exc:
        return {"name": name, "status": "fail", "detail": str(exc)}

def main():
    game_root = os.environ.get("GGK_GAME_ROOT")
    if not game_root:
        raise SystemExit("GGK_GAME_ROOT is required")
    result = R3.run(game_root)
    expected = set(R3.CONVERTERS)
    tests = []
    tests.append(check("revision_and_seven_fixed_sources", lambda: {
        "revision": result["revision"], "sources": sorted(result["converter_projections"])
    } if result["revision"] == R3.REVISION and set(result["converter_projections"]) == expected and all(
        result["converter_projections"][k]["locator"]["sha256"] == R3.CONVERTERS[k][4] for k in expected
    ) else (_ for _ in ()).throw(AssertionError("revision/source mismatch"))))
    tests.append(check("python_parent_hierarchy", lambda: {
        "parents": {k: v["converter_block"] for k, v in result["converter_projections"].items()}
    } if all(v["converter_block"][1] > v["converter_block"][0] and v["rows"] for v in result["converter_projections"].values()) else (_ for _ in ()).throw(AssertionError("missing parent/rows"))))
    tests.append(check("bounded_connector_resource_contexts", lambda: {
        "native_contexts": sorted(result["connector_and_resource_contexts"]), "consumer_contexts": sorted(result["consumer_contexts"])
    } if {"ENERGY_CONNECTOR_ENT", "ENERGY_PYLON_ENT", "ENERGY_STORAGE_ENT", "RESOURCE_ENERGY", "RESOURCE_CARBON", "BIOMASS_ITEM"}.issubset(result["connector_and_resource_contexts"])
    and {"CREATOR00", "CREATOR04", "PYLON_LUA", "BUILDING_UTILS", "COMPRESSOR", "RIFT_STATION", "GHOST_LINE", "MECH"}.issubset(result["consumer_contexts"])
    else (_ for _ in ()).throw(AssertionError("bounded context missing"))))
    tests.append(check("execution_record_is_actual_shape", lambda: {
        "events": len(result["execution_log"]), "phases": [e["phase"] for e in result["execution_log"]]
    } if all(a["seq"] < b["seq"] for a, b in zip(result["execution_log"], result["execution_log"][1:]))
    and {"interpretation", "decomposition", "preflight", "analyze", "search", "decision", "stop"}.issubset({e["phase"] for e in result["execution_log"]})
    and any(e["outcome"] == "blocked" for e in result["execution_log"])
    else (_ for _ in ()).throw(AssertionError("execution record incomplete"))))
    tests.append(check("fail_closed_semantic_limits", lambda: {
        "unknowns": result["unknowns"], "independence": result["independence"]
    } if result["independence"]["independent_from_python"] and any("unit" in u for u in result["unknowns"]) and any("topology" in u for u in result["unknowns"])
    else (_ for _ in ()).throw(AssertionError("missing bounded unknowns"))))
    passed = sum(t["status"] == "pass" for t in tests)
    output = {"status": "pass" if passed == len(tests) else "fail", "passed": passed, "total": len(tests), "tests": tests, "contract": result["contract"], "revision": result["revision"]}
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(output, ensure_ascii=False, indent=2))
    if passed != len(tests):
        raise SystemExit(1)

if __name__ == "__main__":
    main()

