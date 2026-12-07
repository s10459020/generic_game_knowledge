from __future__ import annotations

import json
from pathlib import Path


def load(name: str) -> dict:
    return json.loads(Path(name).read_text(encoding="utf-8-sig"))


def same_locator(a: dict, b: dict) -> bool:
    return all(a.get(k) == b.get(k) for k in ("archive", "member", "occurrence", "central_index_0", "bytes", "sha256"))


def unique_rows(rows: list[dict]) -> list[dict]:
    out = []
    seen = set()
    for row in rows:
        key = (row.get("line"), row.get("context"))
        if key not in seen:
            out.append(row); seen.add(key)
    return out


def main() -> None:
    py, ps = load("G01_R2_PYTHON.json"), load("G01_R2_POWERSHELL.json")
    ps_targets = {x["id"]: x["locator"] for x in ps["targets"]}
    target_locators_equal = all(same_locator(py["targets"][k]["locator"], ps_targets[k]) for k in ps_targets)
    consumer_keys = ["00_creator", "04_creator", "00_base", "04_base", "ghost", "construct_objective", "building_exists", "carbonium_script", "building_script"]
    consumer_context_equal = all(unique_rows(py["consumers"][k]["selected"]) == unique_rows(ps["consumers"][k]["selected"]) for k in consumer_keys)
    research_locators_equal = all(same_locator(py["research"][k]["locator"], ps["research"][k]["locator"]) for k in ("research_00", "research_03", "research_04"))
    research_targets_present = all(len(py["research"][k]["nodes"]) == 3 and len(ps["research"][k]["selected"]) >= 3 for k in ("research_00", "research_03", "research_04"))
    checks = {
        "python_pass": py.get("status") == "pass" and all(py.get("checks", {}).values()),
        "powershell_pass": ps.get("status") == "pass" and all(ps.get("checks", {}).values()),
        "fixed_revision_equal": py.get("revision") == ps.get("revision"),
        "target_locators_equal": target_locators_equal,
        "consumer_context_equal": consumer_context_equal,
        "research_locators_equal": research_locators_equal,
        "research_targets_present": research_targets_present,
        "methods_distinct": py.get("method") != ps.get("method"),
        "obligations_o02_o08_present": all(py["consumers"][k]["selected"] for k in ("00_creator", "04_creator", "00_base", "04_base", "ghost", "construct_objective", "building_exists")),
    }
    result = {"status": "pass" if all(checks.values()) else "fail", "method": "Python-vs-PowerShell independent static comparison", "checks": checks, "targets_checked": len(ps_targets), "consumer_files_checked": len(consumer_keys), "research_files_checked": 3}
    Path("G01_R2_COMPARE.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

