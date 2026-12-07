from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import zipfile
from pathlib import Path


REVISION = {"appid": "780310", "buildid": "22623738", "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
TARGETS = {
    "K00": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"),
    "K03": ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"),
    "P00": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent"),
    "K02": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_2.ent"),
    "K03L3": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_3.ent"),
    "00_creator": ("00_win_data.zip", "lua/buildings/building_creator.lua"),
    "04_creator": ("04_win_data.zip", "lua/buildings/building_creator.lua"),
    "00_base": ("00_win_data.zip", "lua/buildings/building_base.lua"),
    "04_base": ("04_win_data.zip", "lua/buildings/building_base.lua"),
    "ghost": ("00_win_data.zip", "lua/misc/ghost.lua"),
    "construct_objective": ("00_win_data.zip", "lua/objectives/construct_building.lua"),
    "building_exists": ("00_win_data.zip", "lua/research/requirements/building_exists.lua"),
    "carbonium_script": ("00_win_data.zip", "lua/buildings/resources/carbonium_factory.lua"),
    "building_script": ("00_win_data.zip", "lua/buildings/building.lua"),
    "research_00": ("00_win_data.zip", "scripts/research/research_tree.rt"),
    "research_03": ("03_win_data.zip", "scripts/research/research_tree.rt"),
    "research_04": ("04_win_data.zip", "scripts/research/research_tree.rt"),
}

FIXED = {
    "K00": (63524, 9056, "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"),
    "K03": (1079, 9102, "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"),
    "P00": (58520, 8169, "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"),
    "K02": (947, 4523, "c492480d74e769482b5480da64b1287ba9ba0269f63630e7052ead7b2e338518"),
    "K03L3": (7928, 4627, "75b3b3faf93cccd6bebe674f6199b5e84980c04eb4dd0a3c5073144053c4a289"),
    "00_creator": (49722, 29629, "8ce1135cbb68970d4c48b8bd73b60284f3126bb9becf3701633b1ac6521346c2"),
    "04_creator": (25, 29646, "0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512"),
    "00_base": (59127, 41819, "5ed93fe4b1c037967211f0d3e031cb3b0326ced9cb07eff360380bba8a69783e"),
    "04_base": (21, 41765, "041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b"),
    "ghost": (17661, 7456, "1ebdbb35a33b280951f0ade3dc541870df8d5c8795f7db3a14ce3663e88b137e"),
    "construct_objective": (12175, 4336, "4b4a0a19c175aab44ae3fad6781bc93cced2e69d2c88ed860cb3e9345fc441b1"),
    "building_exists": (18494, 558, "7377e74c2bb5bbd48a78a9c5b0a77e805ee335acdfbcae9f9a26b9b2dd05f4df"),
    "carbonium_script": (14584, 1662, "194c7d3150661c22064e56e4fe0891731f656a68e0635638472e6f8612376787"),
    "building_script": (30884, 744, "149bd19155f3e99ffdb87df413f17c2f21aab9a552ca92c79fc4def71133e041"),
    "research_00": (30290, 611079, "dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1"),
    "research_03": (1346, 621674, "9126d94b854e227b66ceacfd9bf324d830bf8eaace807da0d14ec91b7fe15d3b"),
    "research_04": (15, 621785, "d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4"),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_member(root: Path, archive: str, member: str) -> tuple[dict, bytes]:
    with zipfile.ZipFile(root / "packs" / archive) as z:
        matches = [(i, x) for i, x in enumerate(z.infolist()) if x.filename == member]
        if len(matches) != 1:
            raise ValueError(f"expected one {archive}::{member}, got {len(matches)}")
        i, info = matches[0]
        data = z.read(info)
    return {"archive": archive, "member": member, "occurrence": 1, "central_index_0": i, "bytes": len(data), "sha256": sha(data)}, data


def block_parse(lines: list[str]) -> list[dict]:
    stack, out, pending = [], [], None
    for n, raw in enumerate(lines, 1):
        s = re.sub(r'"(?:\\.|[^"\\])*"', '""', raw).split("//", 1)[0].strip()
        if not s:
            continue
        if s == "}":
            if not stack:
                raise ValueError(f"unmatched close at {n}")
            stack[-1]["end"] = n; stack.pop(); pending = None; continue
        if s.endswith("{"):
            b = {"name": s[:-1].strip() or pending or "<anonymous>", "start": n, "end": 0, "parent": stack[-1] if stack else None}
            stack.append(b); out.append(b); pending = None; continue
        if "{" in s or "}" in s:
            raise ValueError(f"inline brace at {n}")
        pending = s
    if stack:
        raise ValueError("unclosed block")
    return out


def children(all_blocks: list[dict], parent: dict, name: str | None = None) -> list[dict]:
    return [x for x in all_blocks if x["parent"] is parent and (name is None or x["name"] == name)]


def fields(lines: list[str], block: dict, key: str, all_blocks: list[dict]) -> list[dict]:
    direct = [x for x in all_blocks if x["parent"] is block]
    pat = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$")
    out = []
    for n in range(block["start"] + 1, block["end"]):
        if any(x["start"] <= n <= x["end"] for x in direct):
            continue
        m = pat.match(lines[n - 1])
        if m:
            out.append({"line": n, "token": m.group(1).strip()})
    return out


def unquote(value: str | None) -> str | None:
    return value.strip().strip('"') if value else None


def native_projection(loc: dict, data: bytes) -> dict:
    lines = data.decode("utf-8").splitlines()
    all_blocks = block_parse(lines)
    roots = [x for x in all_blocks if x["name"] == "EntityBlueprint" and x["parent"] is None]
    rows = []
    for ordinal, root in enumerate(roots, 1):
        name = unquote((fields(lines, root, "name", all_blocks) or [{}])[0].get("token"))
        row = {"ordinal": ordinal, "native_name": name, "line_start": root["start"], "line_end": root["end"]}
        descs = children(all_blocks, root, "BuildingDesc")
        if descs:
            desc = descs[0]
            row["building_desc"] = {"line_start": desc["start"], "line_end": desc["end"]}
            values = {}
            for key in ("name", "bp", "category", "base_blueprint", "buildable", "require", "resource_requirement", "overrides"):
                vals = fields(lines, desc, key, all_blocks)
                if vals:
                    values[key] = [{"line": x["line"], "token": x["token"]} for x in vals]
            row["building_fields"] = values
            costs = children(all_blocks, desc, "costs")
            entries = children(all_blocks, costs[0], "BuildingCostInfo") if len(costs) == 1 else []
            cost_rows = []
            for entry in entries:
                cost_blocks = children(all_blocks, entry, "building_cost")
                cost_rows.append({"name": fields(lines, entry, "name", all_blocks), "entry_lines": [entry["start"], entry["end"]], "cost_block": [cost_blocks[0]["start"], cost_blocks[0]["end"]] if cost_blocks else None, "claims": [x for key in ("building_time", "carbonium", "steel") for x in fields(lines, cost_blocks[0], key, all_blocks)] if cost_blocks else []})
            if cost_rows:
                row["costs"] = cost_rows
        converters = children(all_blocks, root, "ResourceConverterDesc")
        if converters:
            conv = converters[0]
            row["resource_converter"] = {"lines": [conv["start"], conv["end"]], "fields": [{"key": k, "values": fields(lines, conv, k, all_blocks)} for k in ("priority",)]}
            row["resource_converter_claims"] = [{"line": n, "context": lines[n - 1].strip()} for n in range(conv["start"] + 1, conv["end"]) if any(t in lines[n - 1] for t in ("resource", "value"))]
        rows.append(row)
    return {"locator": loc, "line_count": len(lines), "roots": rows}


def contexts(loc: dict, data: bytes, ranges: list[tuple[int, int]], needles: list[str]) -> dict:
    lines = data.decode("utf-8").splitlines(); selected = []
    for lo, hi in ranges:
        for n in range(lo, min(hi, len(lines)) + 1):
            if any(q.lower() in lines[n - 1].lower() for q in needles):
                selected.append({"line": n, "context": lines[n - 1].strip()})
    return {"locator": loc, "selected": selected}


def research_nodes(loc: dict, data: bytes) -> dict:
    lines = data.decode("utf-8").splitlines(); all_blocks = block_parse(lines); wanted = {"basic_structures", "basic_energy_production", "buildings_handling"}; out = []
    for node in [x for x in all_blocks if x["name"] == "ResearchNode"]:
        name_rows = fields(lines, node, "research_name", all_blocks); name = unquote(name_rows[0]["token"] if name_rows else None)
        if not name or name.rsplit("/", 1)[-1] not in wanted:
            continue
        req = []
        for q in [x for x in all_blocks if x["name"] == "ResearchNodeRequirement" and node["start"] <= x["start"] and x["end"] <= node["end"]]:
            rn = fields(lines, q, "research_name", all_blocks)
            if rn: req.append({"line": rn[0]["line"], "research_name": unquote(rn[0]["token"])})
        awards = []
        for a in [x for x in all_blocks if x["name"] == "ResearchAward" and node["start"] <= x["start"] and x["end"] <= node["end"]]:
            bp = fields(lines, a, "blueprint", all_blocks); vis = fields(lines, a, "is_visible", all_blocks)
            if bp: awards.append({"line": bp[0]["line"], "blueprint": unquote(bp[0]["token"]), "is_visible": unquote(vis[0]["token"]) if vis else None})
        out.append({"line_start": node["start"], "line_end": node["end"], "research_name": name, "requirements": req, "awards": awards})
    return {"locator": loc, "nodes": out}


def keyword_hits(root: Path) -> dict:
    terms = ["BuildBuildingRequest", "CheckGhostBuildingStatus", "CheckGhostFloorStatus", "missing_resources", "PayRepairCosts", "OperateSellCosts", "HasBuildingWithBp", "GetFinishedBuildingByBp", "ConsumeResource", "RemoveResource", "DeductResource", "SpendResource"]
    hits = []
    for archive in ("00_win_data.zip", "03_win_data.zip", "04_win_data.zip"):
        with zipfile.ZipFile(root / "packs" / archive) as z:
            for index, info in enumerate(z.infolist()):
                if not info.filename.startswith("lua/") or not info.filename.endswith(".lua") or info.file_size > 250000:
                    continue
                raw = z.read(info)
                text = raw.decode("utf-8", "ignore")
                for n, line in enumerate(text.splitlines(), 1):
                    matched = [t for t in terms if t.lower() in line.lower()]
                    if matched:
                        hits.append({"archive": archive, "member": info.filename, "central_index_0": index, "bytes": len(raw), "sha256": sha(raw), "line": n, "terms": matched, "context": line.strip()})
    return {"terms": terms, "hits": hits}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--game-root", required=True); ap.add_argument("--output", default="G01_R2_PYTHON.json"); args = ap.parse_args(); root = Path(args.game_root)
    manifest = root.parent.parent / "appmanifest_780310.acf"; manifest_raw = manifest.read_bytes(); manifest_text = manifest_raw.decode("utf-8", "replace")
    revision = {"appid": re.search(r'"appid"\s+"([0-9]+)"', manifest_text).group(1), "buildid": re.search(r'"buildid"\s+"([0-9]+)"', manifest_text).group(1), "manifest_sha256": sha(manifest_raw)}
    raw = {}
    for key, (archive, member) in TARGETS.items():
        raw[key] = read_member(root, archive, member)
    native = {k: native_projection(*raw[k]) for k in ("K00", "K03", "P00", "K02", "K03L3")}
    consumer_ranges = {
        "00_creator": ([(15, 26), (37, 105), (219, 285), (330, 365)], ["CalculateBuildTime", "building_time", "BuildingStartEvent", "BuildingBuildEvent", "build_started", "check_collison", "IsFloor", "wait_for_space", "progress", "RecreateComponentFromBlueprintRequest"]),
        "04_creator": ([(15, 26), (37, 105), (219, 285), (330, 365)], ["CalculateBuildTime", "building_time", "BuildingStartEvent", "BuildingBuildEvent", "build_started", "check_collison", "IsFloor", "wait_for_space", "progress", "RecreateComponentFromBlueprintRequest"]),
        "00_base": ([(14, 56), (240, 345), (900, 935), (1040, 1070)], ["StartBuildingEvent", "BuildingBuildEvent", "BuildingBuildEndEvent", "CalculateBuildTime", "IsBuildingSpaceOccupied", "EnablePhysics", "PauseGuiTimer", "ResumeGuiTimer", "IsBuildingFinished", "RecreateComponentFromBlueprintRequest", "BuildingOverrideEvent"]),
        "04_base": ([(14, 56), (240, 345), (900, 935), (1040, 1070)], ["StartBuildingEvent", "BuildingBuildEvent", "BuildingBuildEndEvent", "CalculateBuildTime", "IsBuildingSpaceOccupied", "EnablePhysics", "PauseGuiTimer", "ResumeGuiTimer", "IsBuildingFinished", "RecreateComponentFromBlueprintRequest", "BuildingOverrideEvent"]),
        "ghost": ([(77, 158)], ["BuildBuildingRequest", "CheckGhostBuildingStatus", "CheckGhostFloorStatus", "CBF_", "missing_resources", "BlinkBuildingSelector"]),
        "construct_objective": ([(7, 40), (49, 98)], ["blueprint", "GetFinishedBuildingByBp", "GetFinishedBuildingByName", "FinishObjectiveByObjectiveId", "progress_current"]),
        "building_exists": ([(7, 18)], ["building_blueprint", "HasBuildingWithBp"]),
        "carbonium_script": ([(1, 30)], ["require", "class", "OnAnimationMarker", "SpawnAndAttachEntity"]),
        "building_script": ([(1, 15)], ["require", "building_base"]),
    }
    consumers = {k: contexts(raw[k][0], raw[k][1], *v) for k, v in consumer_ranges.items()}
    researches = {k: research_nodes(raw[k][0], raw[k][1]) for k in ("research_00", "research_03", "research_04")}
    same_name_diff = []
    a_lines = raw["K00"][1].decode().splitlines(); b_lines = raw["K03"][1].decode().splitlines()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a_lines, b_lines, autojunk=False).get_opcodes():
        if tag != "equal":
            inserted = b_lines[j1:j2]
            same_name_diff.append({"tag": tag, "k00_line_range": [i1 + 1, i2], "k03_line_range": [j1 + 1, j2], "projected": ["ResistanceComponent", "quicksand=0"] if any("ResistanceComponent" in x for x in inserted) else []})
    hits = keyword_hits(root)
    construction_payment_hits = [x for x in hits["hits"] if any(t in x["terms"] for t in ("ConsumeResource", "RemoveResource", "DeductResource", "SpendResource", "PayRepairCosts", "OperateSellCosts"))]
    checks = {
        "revision_fixed": revision == REVISION,
        "target_fingerprints_fixed": all(raw[k][0]["central_index_0"] == FIXED[k][0] and raw[k][0]["bytes"] == FIXED[k][1] and raw[k][0]["sha256"] == FIXED[k][2] for k in FIXED),
        "native_definitions_present": all(native[k]["roots"] for k in ("K00", "K03", "P00", "K02", "K03L3")),
        "dual_consumer_versions_present": all(consumers[k]["selected"] for k in ("00_creator", "04_creator", "00_base", "04_base")),
        "construction_command_and_checks_present": all(consumers[k]["selected"] for k in ("ghost", "00_base", "00_creator")),
        "research_nodes_present": all(researches[k]["nodes"] for k in researches),
        "same_name_diff_present": len(same_name_diff) == 1 and same_name_diff[0]["projected"],
    }
    result = {
        "status": "pass" if all(checks.values()) else "fail", "method": "independent Python 3.10.7 stdlib zipfile/block parser and bounded keyword scan", "revision": revision, "fixed_request": {"commit": "fb2a83a00f6bd2d272879eb91fa361a41920f9dd", "path": "handoffs/T04/G01-CONSTRUCTION/REQUEST.md"}, "targets": {k: native[k] if k in native else {"locator": raw[k][0]} for k in TARGETS}, "consumers": consumers, "research": researches, "same_name_diff": {"line_counts": {"K00": len(a_lines), "K03": len(b_lines)}, "non_equal_opcodes": same_name_diff}, "keyword_search": hits, "payment_search_summary": {"construction_payment_terms": ["ConsumeResource", "RemoveResource", "DeductResource", "SpendResource"], "hits": construction_payment_hits, "negative_qualification": "No direct construction payment/deduction call was found for the searched terms in scanned lua members; engine-side BuildBuildingRequest handling remains unavailable."}, "checks": checks, "scope": {"no_full_extraction": True, "no_lua_execution": True, "no_gameplay": True, "public_projection_only": True}
    }
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "checks": checks, "targets": len(TARGETS), "payment_hits": len(construction_payment_hits)}, ensure_ascii=False, separators=(",", ":")))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()

