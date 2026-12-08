#!/usr/bin/env python3
"""Bounded R6 HQ upgrade/award/source-chain extractor."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


TREE = "scripts/research/research_tree.rt"
HQ_LEVELS = ["headquarters"] + [f"headquarters_lvl_{i}" for i in range(2, 8)]
HQ_PATHS = [f"entities/buildings/main/{n}.ent" for n in HQ_LEVELS]
SCRIPT_PATHS = [
    "lua/buildings/main/headquarters.lua",
    "lua/buildings/building_base.lua",
    "lua/buildings/building.lua",
    "lua/buildings/building_creator.lua",
    "lua/utils/building_utils.lua",
]
RESEARCH_NAMES = {
    "gui/menu/research/name/alien_research",
    "gui/menu/research/name/alien_research_lvl1",
    "gui/menu/research/name/alien_research_lvl2",
    "gui/menu/research/name/alien_research_lvl3",
    "gui/menu/research/name/alien_research_lvl4",
    "gui/menu/research/name/alien_research_lvl5",
    "gui/menu/research/name/headquarters_lvl3",
    "gui/menu/research/name/headquarters_lvl4",
    "gui/menu/research/name/headquarters_lvl5",
    "gui/menu/research/name/headquarters_lvl6",
    "gui/menu/research/name/headquarters_lvl7",
}
SEARCH_TOKENS = ("GetUpgrading", "BuildingBuildEndEvent", "BuildingModifiedEvent", "RecreateComponentFromBlueprintRequest", "upgrade")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(root: Path, archive: str, entry: str) -> tuple[bytes, dict]:
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        data = zf.read(entry)
    return data, {"archive": archive, "entry": entry, "bytes": len(data), "sha256": sha(data)}


def blocks(lines: list[str], header: str) -> list[tuple[int, int, list[str]]]:
    result = []
    for start, line in enumerate(lines):
        if line.strip() != header:
            continue
        depth = 0
        for end in range(start, len(lines)):
            depth += lines[end].count("{") - lines[end].count("}")
            if end > start and depth == 0:
                result.append((start + 1, end + 1, lines[start : end + 1]))
                break
    return result


def first_value(text: str, key: str) -> str | None:
    m = re.search(r'^\s*' + re.escape(key) + r'\s+"?([^"\s}]+)"?', text, re.M)
    return m.group(1) if m else None


def rows(text: str, keys: tuple[str, ...]) -> list[dict]:
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if any(k in line for k in keys):
            out.append({"line": i, "text": line.strip()})
    return out


def entity_projection(data: bytes, source: dict, level: int) -> dict:
    text = data.decode("utf-8")
    lines = text.splitlines()
    building = next((part for _, _, part in blocks(lines, "BuildingDesc")), [])
    lua = next((part for _, _, part in blocks(lines, "LuaDesc")), [])
    costs = []
    for start, end, part in blocks(building, "BuildingCostInfo"):
        body = "\n".join(part)
        costs.append({
            "line_start": start,
            "line_end": end,
            "name": first_value(body, "name"),
            "building_time": first_value(body, "building_time"),
            "carbonium": first_value(body, "carbonium"),
            "steel": first_value(body, "steel"),
        })
    energy = []
    for _, _, part in blocks(lines, "GameplayResource"):
        body = "\n".join(part)
        energy.append({"resource": first_value(body, "resource"), "value": first_value(body, "value")})
    lua_db = []
    for i, line in enumerate(lua):
        if m := re.search(r'(?:string|float|int):"([^"]+)"', line):
            lua_db.append({"line_relative": i + 1, "value": m.group(1), "text": line.strip()})
    return {
        "level": level,
        "source": source,
        "name": first_value(text, "name"),
        "base_blueprint": first_value(text, "base_blueprint"),
        "building_desc": {
            "buildable": first_value("\n".join(building), "buildable"),
            "bp": first_value("\n".join(building), "bp"),
            "upgrade": first_value("\n".join(building), "upgrade"),
            "limit": first_value("\n".join(building), "limit"),
            "limit_name": first_value("\n".join(building), "limit_name"),
            "mission_mode": first_value("\n".join(building), "mission_mode"),
            "costs": costs,
        },
        "resource_converter": energy,
        "lua_desc": {"script": first_value("\n".join(lua), "script"), "database_values": lua_db},
        "health": {"max_health": first_value("\n".join(next((part for _, _, part in blocks(lines, "HealthDesc")), [])), "max_health")},
        "selected_source_rows": rows(text, ("base_blueprint", "BuildingDesc", "buildable", "upgrade", "BuildingCostInfo", "building_time", "carbonium", "steel", "ResourceConverterDesc", "GameplayResource", "LuaDesc", "script", "max_health")),
    }


def primary_name(node: list[str]) -> tuple[str | None, list[dict]]:
    depth = 0
    names = []
    for i, line in enumerate(node):
        before = depth
        depth += line.count("{") - line.count("}")
        if m := re.search(r'^\s*research_name\s+"([^"]+)"', line):
            names.append({"line_relative": i + 1, "value": m.group(1), "depth": before})
    if not names:
        return None, []
    d = min(x["depth"] for x in names)
    return next(x["value"] for x in names if x["depth"] == d), names


def node_projection(start: int, end: int, node: list[str]) -> dict:
    primary, names = primary_name(node)
    reqs = []
    for rs, re_, part in [(start + s - 1, start + e - 1, p) for s, e, p in blocks(node, "ResearchNodeRequirement")]:
        body = "\n".join(part)
        reqs.append({"line_start": rs, "line_end": re_, "research_name": first_value(body, "research_name"), "category": first_value(body, "research_category")})
    scripts = []
    for ss, se, part in [(start + s - 1, start + e - 1, p) for s, e, p in blocks(node, "ResearchScript")]:
        body = "\n".join(part)
        pairs = []
        vals = re.findall(r'value\s+"([^"]+)"', body)
        keys = re.findall(r'key\s+"([^"]+)"', body)
        for key, value in zip(keys, vals):
            pairs.append({"key": key, "value": value})
        scripts.append({"line_start": ss, "line_end": se, "script_name": first_value(body, "script_name"), "database": pairs})
    awards = []
    for ss, se, part in [(start + s - 1, start + e - 1, p) for s, e, p in blocks(node, "ResearchAward")]:
        body = "\n".join(part)
        awards.append({"line_start": ss, "line_end": se, "blueprint": first_value(body, "blueprint"), "is_visible": first_value(body, "is_visible")})
    cost_rows = []
    for ss, se, part in [(start + s - 1, start + e - 1, p) for s, e, p in blocks(node, "ResearchCost")]:
        body = "\n".join(part)
        cost_rows.append({"line_start": ss, "line_end": se, "resource": first_value(body, "resource"), "count": first_value(body, "count"), "amount": first_value(body, "amount")})
    return {"line_start": start, "line_end": end, "primary": primary, "all_names": [{**n, "line": start + n["line_relative"] - 1} for n in names], "requirements": reqs, "scripts": scripts, "awards": awards, "costs": cost_rows}


def script_projection(data: bytes, source: dict) -> dict:
    text = data.decode("utf-8")
    keys = ("function ", "RegisterHandler", "GetUpgrading", "upgrading", "BuildingBuildEndEvent", "BuildingStartEvent", "BuildingModifiedEvent", "RecreateComponentFromBlueprintRequest", "BuildingService:", "OnBuildingEnd", "OnBuildingStart", "OnBuildingExit", "OnBuild")
    return {"source": source, "line_count": len(text.splitlines()), "selected_source_rows": rows(text, keys)}


def targeted_search(root: Path, archive: str) -> list[dict]:
    hits = []
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        candidates = [n for n in zf.namelist() if n.startswith(("lua/buildings/", "lua/utils/", "lua/player/", "lua/research/")) and n.endswith(".lua")]
        for entry in candidates:
            text = zf.read(entry).decode("utf-8", errors="replace")
            for line_no, line in enumerate(text.splitlines(), 1):
                if any(token in line for token in SEARCH_TOKENS):
                    hits.append({"archive": archive, "entry": entry, "line": line_no, "text": line.strip()})
    return hits


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    root, out = args.game_root, args.out
    out.mkdir(parents=True, exist_ok=True)

    entities = []
    for archive in ("00_win_data.zip", "02_win_data.zip"):
        for level, entry in enumerate(HQ_PATHS, 1):
            data, source = read(root, archive, entry)
            entities.append(entity_projection(data, source, level))

    scripts = {}
    for entry in SCRIPT_PATHS:
        data, source = read(root, "00_win_data.zip", entry)
        scripts[entry] = script_projection(data, source)

    tree_data, tree_source = read(root, "04_win_data.zip", TREE)
    nodes = [node_projection(s, e, part) for s, e, part in blocks(tree_data.decode("utf-8").splitlines(), "ResearchNode")]
    research = [n for n in nodes if n["primary"] in RESEARCH_NAMES]
    search = targeted_search(root, "00_win_data.zip")

    result = {
        "delivery": "T21 BUILDING-UPGRADE-R6",
        "app_id": "780310",
        "build_id": "22623738",
        "entities": entities,
        "scripts": scripts,
        "research_tree": {"source": tree_source, "nodes": research, "node_count": len(research)},
        "targeted_search": {"archive": "00_win_data.zip", "tokens": SEARCH_TOKENS, "hit_count": len(search), "hits": search},
    }
    (out / "R6_EXTRACTED.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"entities": len(entities), "research_nodes": len(research), "search_hits": len(search), "scripts": list(scripts)}, indent=2))


if __name__ == "__main__":
    main()

