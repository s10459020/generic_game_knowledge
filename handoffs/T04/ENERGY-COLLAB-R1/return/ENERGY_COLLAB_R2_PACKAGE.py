from __future__ import annotations

import json
import os
from pathlib import Path

import ENERGY_COLLAB_R2_ENGINE as E

ROOT = Path(__file__).parent
OUT = ROOT / "ENERGY_COLLAB_R2_ARTIFACTS"
GAME_ROOT = Path(os.environ.get("GGK_GAME_ROOT", r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker"))


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def rows(result: dict, source_id: str) -> list[dict]:
    entity = result["observations"]["biomass_variants"][source_id]["definitions"][0]
    return [{"direction": x["direction"], "resource": x["resource"], "value": x["value_token"].strip('"'), "line": x["line"]["resource"]} for x in entity["resource_converter"]["rows"]]


def main() -> int:
    result = E.run(GAME_ROOT)
    independent = json.loads((ROOT / "ENERGY_COLLAB_R2_INDEPENDENT.json").read_text(encoding="utf-8"))
    test_output = json.loads((ROOT / "ENERGY_COLLAB_R2_TEST_OUTPUT.json").read_text(encoding="utf-8"))
    ind_rows = {source_id: [{"resource": x["resource"], "value": x["value"]} for x in source_rows] for source_id, source_rows in independent["converter_rows"].items()}
    expected = {source_id: [{"resource": x["resource"], "value": x["value"]} for x in rows(result, source_id)] for source_id in ("P02", "P03")}
    checks = {
        "revision_match": independent["revision"]["appid"] == E.REVISION["appid"] and independent["revision"]["buildid"] == E.REVISION["buildid"],
        "P02_converter_match": ind_rows["P02"] == expected["P02"],
        "P03_converter_match": ind_rows["P03"] == expected["P03"],
        "P02_output_expectation": independent["expectations"]["P02_output"] == "150",
        "P03_output_expectation": independent["expectations"]["P03_output"] == "200",
        "network_unresolved": independent["expectations"]["network"] == "unresolved",
        "resource_decrease_qualified": independent["expectations"]["resource_decrease"] == "comparative_only",
        "tests_pass": test_output["status"] == "pass" and test_output["tests"] == 5,
    }
    index = {
        "status": "pass" if all(checks.values()) else "fail",
        "delivery": "GGK ENERGY-COLLAB-R1 R2",
        "fixed_request": {"repository": "s10459020/generic_game_knowledge", "branch": "handoff/arc-06", "commit": "b4690128ef4ddf2c30438125a4d6ce4f328cf433", "path": "handoffs/T04/ENERGY-COLLAB-R1/REQUEST.md", "supersedes_original_scope_at": "87d63e856acc1f68868bb457a4b39013d3db5a95"},
        "agents_main_sha": "dea2fa3c610c2f94d1771c5ca98eee095170f51b",
        "parent_commit": "3c406ace22ee8947466275c11ff70741502c64fa",
        "baseline_revision": E.REVISION,
        "reused": ["handoffs/T04/ENERGY-COLLAB-R1/return/ENERGY_COLLAB_ENGINE.py", "handoffs/T04/ENERGY-COLLAB-R1/return/RESULT.json", "G01 R2 and WE R2 locators"],
        "scope": {"A": "core parent hierarchy, timing/priority/reset/storage and variants", "B": "bounded static consumer/reference scan", "C": "reusable projection and independent failure/static checks", "excluded": ["gameplay", "live observation", "modification", "engine reverse engineering", "full extraction", "restricted native publication"]},
        "new_return_files": ["R2_INDEX.json", "R2_OBSERVATIONS.json", "R2_RESULT.json", "R2_TEST_OUTPUT.json", "R2_INDEPENDENT.json", "R2_REPORT.md", "R2_EXECUTION.md", "R2_COLLABORATION.md", "ENERGY_COLLAB_R2_ENGINE.py", "ENERGY_COLLAB_R2_TEST.py", "ENERGY_COLLAB_R2_PACKAGE.py", "ENERGY_COLLAB_R2_INDEPENDENT.ps1", "R2_TEST.raw.txt", "R2_INDEPENDENT.raw.txt"],
        "legal_limit": "Only qualified locators, hashes, selected native tokens/line contexts, projection candidates and tests are public; original bytes/private paths remain local.",
    }
    OUT.mkdir(exist_ok=True)
    write(OUT / "R2_INDEX.json", index)
    write(OUT / "R2_OBSERVATIONS.json", E.public(result))
    write(OUT / "R2_RESULT.json", {"status": index["status"], "contract": result["contract"], "schema": result["schema"], "revision": E.REVISION, "checks": checks, "candidates": result["candidates"], "gaps": result["gaps"], "test_output": test_output})
    write(OUT / "R2_TEST_OUTPUT.json", test_output)
    write(OUT / "R2_INDEPENDENT.json", independent)
    print(json.dumps({"status": index["status"], "checks": checks, "out": str(OUT)}, ensure_ascii=False, separators=(",", ":")))
    return 0 if index["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
