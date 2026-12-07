from __future__ import annotations

import json
from pathlib import Path


FIXED = {
    "K00": {"archive": "00_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "central_index_0": 63524, "bytes": 9056, "sha256": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"},
    "K03": {"archive": "03_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "central_index_0": 1079, "bytes": 9102, "sha256": "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"},
    "P00": {"archive": "00_win_data.zip", "member": "entities/buildings/energy/plant_biomass_powerplant.ent", "central_index_0": 58520, "bytes": 8169, "sha256": "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"},
    "building_creator": {"archive": "04_win_data.zip", "member": "lua/buildings/building_creator.lua", "central_index_0": 25, "bytes": 29646, "sha256": "0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512"},
    "building_base": {"archive": "04_win_data.zip", "member": "lua/buildings/building_base.lua", "central_index_0": 21, "bytes": 41765, "sha256": "041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b"},
    "research_tree": {"archive": "04_win_data.zip", "member": "scripts/research/research_tree.rt", "central_index_0": 15, "bytes": 621785, "sha256": "d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4"},
}


def py_locs(d: dict) -> dict:
    out = {k: v["locator"] for k, v in d["native"].items()}
    out.update({k: v["locator"] for k, v in d["consumers"].items()})
    out["research_tree"] = d["research"]["locator"]
    return out


def ps_locs(d: dict) -> dict:
    return {x["id"]: x["locator"] for x in d["targets"]}


def same_locator(a: dict, b: dict) -> bool:
    keys = ("archive", "member", "central_index_0", "bytes", "sha256")
    return all(a.get(k) == b.get(k) for k in keys) and ("occurrence" not in b or a.get("occurrence") == b["occurrence"])


def main() -> None:
    py = json.loads(Path("G01_PYTHON.json").read_text(encoding="utf-8"))
    ps = json.loads(Path("G01_POWERSHELL.json").read_text(encoding="utf-8"))
    pl, sl = py_locs(py), ps_locs(ps)
    locators_equal = all(same_locator(pl[k], sl[k]) and same_locator(pl[k], FIXED[k]) for k in FIXED)
    contexts_equal = py["consumers"]["building_creator"]["selected"] == ps["consumers"]["building_creator"] and py["consumers"]["building_base"]["selected"] == ps["consumers"]["building_base"]
    research_targets = {x["research_name"] for x in py["research"]["relevant_nodes"]}
    checks = {
        "python_pass": py.get("status") == "pass" and all(py.get("checks", {}).values()),
        "powershell_pass": ps.get("status") == "pass" and all(ps.get("checks", {}).values()),
        "fixed_revision_equal": py.get("revision") == ps.get("revision") == py.get("fixed_revision"),
        "fixed_locators_equal": locators_equal,
        "consumer_context_equal": contexts_equal,
        "research_tree_locator_equal": same_locator(pl["research_tree"], sl["research_tree"]) and same_locator(pl["research_tree"], FIXED["research_tree"]),
        "research_targets_present": {"gui/menu/research/name/basic_structures", "gui/menu/research/name/basic_energy_production", "gui/menu/research/name/buildings_handling"} <= research_targets,
        "methods_distinct": py.get("method") != ps.get("method"),
    }
    result = {"status": "pass" if all(checks.values()) else "fail", "method": "Python-vs-PowerShell independent static comparison", "checks": checks, "locators_checked": list(FIXED), "research_nodes_checked": len(py["research"]["relevant_nodes"])}
    Path("G01_COMPARE.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

