#!/usr/bin/env python3
"""Bounded, read-only extractor for T21 STATE-TRANSITION-R4.

The input root is supplied at runtime.  The public output contains hashes,
locators and minimal source-qualified projections; it never copies a native
archive or embeds a private installation path.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


APP_ID = "780310"
BUILD_ID = "22623738"
TREE_ENTRY = "scripts/research/research_tree.rt"
ENTITY_ENTRIES = [
    "entities/research/shielding.ent",
    "entities/research/building_limit_cap_increase.ent",
    "entities/research/alien_research.ent",
]
SCRIPT_ENTRIES = [
    "lua/research/shielding.lua",
    "lua/items/misc/shielding.lua",
    "lua/research/add_item.lua",
    "lua/research/requirements/building_exists.lua",
]
TARGET_AWARDS = (
    "research/environment_shielding_",
    "research/building_limit_cap_increase_",
)
TARGET_NAMES = (
    "gui/menu/research/name/environmental_shielding_",
    "gui/menu/research/name/building_limit_cap_increase_",
    "gui/menu/research/name/alien_research",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_entry(root: Path, archive: str, entry: str) -> tuple[bytes, dict]:
    archive_path = root / "packs" / archive
    with zipfile.ZipFile(archive_path) as zf:
        data = zf.read(entry)
        names = set(zf.namelist())
    return data, {
        "archive": archive,
        "entry": entry,
        "bytes": len(data),
        "sha256": sha(data),
        "archive_entry_present": entry in names,
    }


def line_rows(text: str, patterns: tuple[str, ...]) -> list[dict]:
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(pattern in line for pattern in patterns):
            rows.append({"line": number, "text": line.strip()})
    return rows


def balanced_blocks(lines: list[str], header: str) -> list[tuple[int, int, list[str]]]:
    result = []
    for start, line in enumerate(lines):
        if line.strip() != header:
            continue
        depth = 0
        end = None
        for pos in range(start, len(lines)):
            depth += lines[pos].count("{") - lines[pos].count("}")
            if pos > start and depth == 0:
                end = pos
                break
        if end is not None:
            result.append((start + 1, end + 1, lines[start : end + 1]))
    return result


def quoted_rows(lines: list[str], key: str) -> list[dict]:
    pattern = re.compile(r'^\s*' + re.escape(key) + r'\s+"([^"]*)"')
    return [
        {"line_offset": i + 1, "key": key, "value": match.group(1)}
        for i, line in enumerate(lines)
        if (match := pattern.search(line))
    ]


def project_entity(text: str, locator: dict) -> dict:
    lines = text.splitlines()
    defs = []
    for start, end, block in balanced_blocks(lines, "EntityBlueprint"):
        bp = re.search(r'^\s*name\s+"([^"]+)"', "\n".join(block), re.M)
        if not bp:
            continue
        if not any(x in bp.group(1) for x in ("research/environment_shielding_", "research/building_limit_cap_increase_", "research/alien_research")):
            continue
        interesting = []
        for i, row in enumerate(block, start):
            if re.search(r'\b(base|base_blueprint|type|name|persistent|persistant|add_after_obtaining|add_quality|bigger_icon|LuaDesc|script|damage_type|resistance_factor)\b', row):
                interesting.append({"line": i + 1, "text": row.strip()})
        defs.append({
            "blueprint": bp.group(1),
            "line_start": start,
            "line_end": end,
            "selected_fields": interesting,
        })
    return {"source": locator, "definition_count": len(defs), "definitions": defs}


def cost_blocks(block: list[str]) -> list[dict]:
    result = []
    for start, end, part in balanced_blocks(block, "ResearchCost"):
        values = {}
        for key in ("amount", "resource", "count"):
            match = re.search(r'^\s*' + key + r'\s+"([^"]*)"', "\n".join(part), re.M)
            if match:
                values[key] = match.group(1)
        if values:
            result.append({"relative_line_start": start, "relative_line_end": end, **values})
    return result


def research_projection(text: str) -> list[dict]:
    lines = text.splitlines()
    selected = []
    for start, end, block in balanced_blocks(lines, "ResearchNode"):
        body = "\n".join(block)
        names = [{"line": start + i, "value": m.group(1)} for i, row in enumerate(block) if (m := re.search(r'research_name\s+"([^"]+)"', row))]
        primary = None
        if names:
            min_indent = min(len(block[n["line"] - start - 1]) - len(block[n["line"] - start - 1].lstrip()) for n in names)
            primary = next((n["value"] for n in names if len(block[n["line"] - start - 1]) - len(block[n["line"] - start - 1].lstrip()) == min_indent), names[0]["value"])
        if not (any(award in body for award in TARGET_AWARDS) or (primary and (primary.startswith("gui/menu/research/name/environmental_shielding_") or primary == "gui/menu/research/name/alien_research"))):
            continue
        scripts = []
        for i, row in enumerate(block):
            if m := re.search(r'script_name\s+"([^"]+)"', row):
                scripts.append({"line": start + i, "script_name": m.group(1)})
        awards = []
        for i, row in enumerate(block):
            if m := re.search(r'blueprint\s+"([^"]+)"', row):
                if m.group(1).startswith("research/") or m.group(1) in ("buildings/main/laboratory", "items/interactive/scanner_item"):
                    awards.append({"line": start + i, "blueprint": m.group(1)})
        requirements = []
        for i, row in enumerate(block):
            if m := re.search(r'research_name\s+"([^"]+)"', row):
                category = None
                for next_row in block[i + 1 : i + 4]:
                    c = re.search(r'research_category\s+"([^"]+)"', next_row)
                    if c:
                        category = c.group(1)
                        break
                requirements.append({"line": start + i, "research_name": m.group(1), "category": category})
        selected.append({
            "line_start": start,
            "line_end": end,
            "primary_research_name": primary,
            "flags": [m.group(1) for m in re.finditer(r'research_flags(?:\s+"([^"]*)")?', body) if m.group(1)],
            "requirements": requirements,
            "costs": cost_blocks(block),
            "scripts": scripts,
            "awards": awards,
            "icons": [{"line": start + i, "icon": m.group(1)} for i, row in enumerate(block) if (m := re.search(r'icon\s+"([^"]+)"', row))],
            "source_line_count": end - start + 1,
        })
    return selected


def script_projection(text: str, locator: dict) -> dict:
    lines = text.splitlines()
    patterns = (
        "function ", "self.", "EnvironmentService", "FindService", "RegisterHandler",
        "PlayerService", "IsAlive", "OnResearchAcquired", "OnShieldingAcquired",
    )
    return {
        "source": locator,
        "line_count": len(lines),
        "selected_source_rows": line_rows(text, patterns),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    root = args.game_root
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    sources = []
    entity_by_path = {}
    for entry in ENTITY_ENTRIES:
        data, locator = read_entry(root, "00_win_data.zip", entry)
        text = data.decode("utf-8")
        entity_by_path[entry] = project_entity(text, locator)
        sources.append(locator)

    tree_data, tree_locator = read_entry(root, "04_win_data.zip", TREE_ENTRY)
    tree_text = tree_data.decode("utf-8")
    tree_rows = research_projection(tree_text)

    scripts = {}
    for entry in SCRIPT_ENTRIES:
        archive = "04_win_data.zip" if entry == TREE_ENTRY else "00_win_data.zip"
        data, locator = read_entry(root, archive, entry)
        scripts[entry] = script_projection(data.decode("utf-8"), locator)
        sources.append(locator)

    result = {
        "delivery": "T21 STATE-TRANSITION-R4",
        "app_id": APP_ID,
        "build_id": BUILD_ID,
        "scope": "bounded native source projection; no runtime execution",
        "sources": sources + [tree_locator],
        "entities": entity_by_path,
        "research_tree": {
            "source": tree_locator,
            "selected_node_count": len(tree_rows),
            "nodes": tree_rows,
        },
        "scripts": scripts,
    }
    (out / "EXTRACTED_SOURCE_PROJECTION.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "entity_definitions": {k: v["definition_count"] for k, v in entity_by_path.items()},
        "research_nodes": len(tree_rows),
        "scripts": list(scripts),
        "source_hashes": {s["entry"]: s["sha256"] for s in sources + [tree_locator]},
    }, indent=2))


if __name__ == "__main__":
    main()

