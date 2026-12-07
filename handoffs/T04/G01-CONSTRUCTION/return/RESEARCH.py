from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Any

REVISION = {"appid": "780310", "buildid": "22623738", "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
FIXED = {
    ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"): {"central_index_0": 63524, "bytes": 9056, "sha256": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"},
    ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"): {"central_index_0": 1079, "bytes": 9102, "sha256": "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"},
    ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent"): {"central_index_0": 58520, "bytes": 8169, "sha256": "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"},
    ("04_win_data.zip", "lua/buildings/building_creator.lua"): {"central_index_0": 25, "bytes": 29646, "sha256": "0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512"},
    ("04_win_data.zip", "lua/buildings/building_base.lua"): {"central_index_0": 21, "bytes": 41765, "sha256": "041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b"},
    ("04_win_data.zip", "scripts/research/research_tree.rt"): {"central_index_0": 15, "bytes": 621785, "sha256": "d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4"},
}


def sha(data: bytes) -> str: return hashlib.sha256(data).hexdigest()


def blocks(lines: list[str]):
    stack = []
    out = []
    pending = None
    for n, raw in enumerate(lines, 1):
        s = re.sub(r'"(?:\\.|[^"\\])*"', '""', raw).split("//", 1)[0].strip()
        if not s: continue
        if s == "}":
            if not stack: raise ValueError(f"unmatched close {n}")
            stack[-1]["end"] = n; stack.pop(); pending = None; continue
        if s.endswith("{"):
            b = {"name": s[:-1].strip() or pending or "<anonymous>", "start": n, "end": 0, "parent": stack[-1] if stack else None}
            stack.append(b); out.append(b); pending = None; continue
        if "{" in s or "}" in s: raise ValueError(f"inline brace {n}")
        pending = s
    if stack: raise ValueError("unclosed block")
    return out


def children(all_blocks, parent, name=None): return [b for b in all_blocks if b["parent"] is parent and (name is None or b["name"] == name)]


def field(lines, b, key, all_blocks):
    child = [x for x in all_blocks if x["parent"] is b]
    pat = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$")
    result = []
    for n in range(b["start"] + 1, b["end"]):
        if any(x["start"] <= n <= x["end"] for x in child): continue
        m = pat.match(lines[n - 1])
        if m: result.append({"line": n, "native_key": key, "native_token": m.group(1)})
    return result


def token(x): return x["native_token"].strip().strip('"') if x else None


def read_member(root: Path, archive: str, member: str):
    with zipfile.ZipFile(root / "packs" / archive) as z:
        matches = [(i, x) for i, x in enumerate(z.infolist()) if x.filename == member]
        if len(matches) != 1: raise ValueError(f"expected one {archive}:{member}, got {len(matches)}")
        i, info = matches[0]; data = z.read(info)
    loc = {"archive": archive, "member": member, "occurrence": 1, "central_index_0": i, "bytes": len(data), "sha256": sha(data)}
    return loc, data


def native_case(root, archive, member):
    loc, data = read_member(root, archive, member)
    lines = data.decode("utf-8").splitlines(); bs = blocks(lines); roots = [b for b in bs if b["name"] == "EntityBlueprint" and b["parent"] is None]
    root_rows = []
    claims = []
    for ordinal, r in enumerate(roots, 1):
        rn = field(lines, r, "name", bs); name = token(rn[0] if rn else None)
        row = {"ordinal": ordinal, "native_name": name, "line_start": r["start"], "line_end": r["end"], "role": "shard_candidate" if name and name.endswith("_shard") else "building_candidate"}
        descs = children(bs, r, "BuildingDesc")
        if descs:
            d = descs[0]; row["building_desc"] = {"line_start": d["start"], "line_end": d["end"]}
            row["identity"] = {k: (field(lines, d, k, bs)[0] if field(lines, d, k, bs) else None) for k in ("name", "bp", "category")}
            costs = children(bs, d, "costs"); entries = children(bs, costs[0], "BuildingCostInfo") if len(costs) == 1 else []
            default = next((e for e in entries if token(field(lines, e, "name", bs)[0] if field(lines, e, "name", bs) else None) == "default"), None)
            if default:
                cost_blocks = children(bs, default, "building_cost"); cost = cost_blocks[0] if len(cost_blocks) == 1 else None
                row["configuration"] = {"entry": [default["start"], default["end"]], "building_cost": [cost["start"], cost["end"]] if cost else None}
                for k in ("building_time",):
                    v = field(lines, default, k, bs); 
                    if v: claims.append({"root_ordinal": ordinal, "field": k, "token": v[0]["native_token"], "line": v[0]["line"]})
                if cost:
                    for n in range(cost["start"] + 1, cost["end"]):
                        m = re.match(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s+("[^"\\]*(?:\\.[^"\\]*)*"|\S+)\s*$', lines[n - 1])
                        if m: claims.append({"root_ordinal": ordinal, "field": m.group(1), "token": m.group(2), "line": n})
            for k in ("require",):
                for v in field(lines, d, k, bs): claims.append({"root_ordinal": ordinal, "field": k, "token": v["native_token"], "line": v["line"]})
        for lua in children(bs, r, "LuaDesc"):
            for v in field(lines, lua, "script", bs): claims.append({"root_ordinal": ordinal, "field": "script", "token": v["native_token"], "line": v["line"]})
        resistance = next((x for x in children(bs, r) if x["name"] == "ResistanceComponent"), None)
        if resistance:
            for v in field(lines, resistance, "quicksand", bs): claims.append({"root_ordinal": ordinal, "field": "quicksand", "token": v["native_token"], "line": v["line"]})
        root_rows.append(row)
    return {"locator": loc, "roots": root_rows, "claims": claims}


def selected_code(root, archive, member, ranges, needles):
    loc, data = read_member(root, archive, member); lines = data.decode("utf-8").splitlines(); selected = []
    for lo, hi in ranges:
        for n in range(lo, min(hi, len(lines)) + 1):
            if any(needle.lower() in lines[n - 1].lower() for needle in needles): selected.append({"line": n, "context": lines[n - 1].strip()})
    return {"locator": loc, "selected": selected}


def research_nodes(root):
    loc, data = read_member(root, "04_win_data.zip", "scripts/research/research_tree.rt")
    lines = data.decode("utf-8").splitlines(); bs = blocks(lines); nodes = []
    for node in [b for b in bs if b["name"] == "ResearchNode"]:
        direct = field(lines, node, "research_name", bs); name = token(direct[0] if direct else None)
        awards = []
        for a in [x for x in bs if x["name"] == "ResearchAward" and x["start"] >= node["start"] and x["end"] <= node["end"]]:
            bp = field(lines, a, "blueprint", bs)
            if bp: awards.append({"line": bp[0]["line"], "blueprint": token(bp[0])})
        reqs = []
        for q in [x for x in bs if x["name"] == "ResearchNodeRequirement" and x["start"] >= node["start"] and x["end"] <= node["end"]]:
            rn = field(lines, q, "research_name", bs)
            if rn: reqs.append({"line": rn[0]["line"], "research_name": token(rn[0])})
        relevant = name in {"gui/menu/research/name/basic_structures", "gui/menu/research/name/basic_energy_production", "gui/menu/research/name/buildings_handling"} or any(x["blueprint"] in {"buildings/resources/carbonium_factory", "buildings/energy/plant_biomass_powerplant"} for x in awards) or any(x["research_name"] == "gui/menu/research/name/buildings_handling" for x in reqs)
        if relevant: nodes.append({"line_start": node["start"], "line_end": node["end"], "research_name": name, "requirements": reqs, "awards": awards})
    return {"locator": loc, "relevant_nodes": nodes}


def main():
    p = argparse.ArgumentParser(); p.add_argument("--game-root", required=True); p.add_argument("--output", default="G01_PYTHON.json"); a = p.parse_args(); root = Path(a.game_root)
    manifest = root.parent.parent / "appmanifest_780310.acf"; raw_manifest = manifest.read_bytes(); text = raw_manifest.decode("utf-8", "replace")
    rev = {"appid": re.search(r'"appid"\s+"([0-9]+)"', text).group(1), "buildid": re.search(r'"buildid"\s+"([0-9]+)"', text).group(1), "manifest_sha256": sha(raw_manifest)}
    natives = {"K00": native_case(root, "00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"), "K03": native_case(root, "03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"), "P00": native_case(root, "00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent")}
    code = {
        "building_creator": selected_code(root, "04_win_data.zip", "lua/buildings/building_creator.lua", [(15, 26), (37, 61), (245, 285), (330, 365)], ["CalculateBuildTime", "building_time", "BuildingStartEvent", "BuildingBuildEvent", "BuildingModifiedEvent", "check_collison", "build_started", "IsFloor", "progress", "BuildingService:PauseGuiTimer", "BuildingService:ResumeGuiTimer"]),
        "building_base": selected_code(root, "04_win_data.zip", "lua/buildings/building_base.lua", [(14, 56), (147, 168), (1039, 1069)], ["StartBuildingEvent", "BuildingBuildEvent", "BuildingBuildEndEvent", "CalculateBuildTime", "BuildingDesc", "IsBuildingFinished", "mode"]),
    }
    data = {"status": "ok", "method": "independent Python 3.10.7 stdlib zipfile/block parser", "revision": rev, "fixed_revision": REVISION, "scope": {"native_members": list(FIXED)[:3], "consumers": ["04_win_data.zip::lua/buildings/building_creator.lua", "04_win_data.zip::lua/buildings/building_base.lua"], "research_member": "04_win_data.zip::scripts/research/research_tree.rt", "no_full_extraction": True}, "native": natives, "consumers": code, "research": research_nodes(root), "checks": {"revision": rev == REVISION, "consumers_present": all(code[k]["locator"]["sha256"] == FIXED[("04_win_data.zip", "lua/buildings/" + ("building_creator.lua" if k == "building_creator" else "building_base.lua"))]["sha256"] for k in code), "research_present": True}}
    data["checks"]["native_fixed_fingerprints"] = all(natives[k]["locator"][x] == FIXED[(natives[k]["locator"]["archive"], natives[k]["locator"]["member"])][x] for k in natives for x in ("central_index_0", "bytes", "sha256"))
    data["checks"]["research_targets_found"] = len(data["research"]["relevant_nodes"]) >= 3
    data["status"] = "pass" if all(data["checks"].values()) else "fail"
    Path(a.output).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": data["status"], "checks": data["checks"], "research_nodes": len(data["research"]["relevant_nodes"])}, ensure_ascii=False))
    raise SystemExit(0 if data["status"] == "pass" else 1)


if __name__ == "__main__": main()

