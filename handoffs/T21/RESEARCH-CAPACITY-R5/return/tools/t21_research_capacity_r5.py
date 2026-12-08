#!/usr/bin/env python3
"""Bounded R5 extraction for T21 research identity and capacity references.

Reads only the fixed, already-authorized local snapshot.  It emits compact
source-qualified projections and never publishes native archives or paths.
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
TREE = "scripts/research/research_tree.rt"
CAPACITY_SCRIPT = "lua/research/limit_increase.lua"
ENTITY_FILES = [
    "entities/research/building_limit_cap_increase.ent",
    "entities/research/alien_research.ent",
]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_entry(root: Path, archive: str, entry: str) -> tuple[bytes, dict]:
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        data = zf.read(entry)
    return data, {"archive": archive, "entry": entry, "bytes": len(data), "sha256": digest(data)}


def blocks(lines: list[str], header: str) -> list[tuple[int, int, list[str]]]:
    out = []
    for start, row in enumerate(lines):
        if row.strip() != header:
            continue
        depth = 0
        for pos in range(start, len(lines)):
            depth += lines[pos].count("{") - lines[pos].count("}")
            if pos > start and depth == 0:
                out.append((start + 1, pos + 1, lines[start : pos + 1]))
                break
    return out


def quote(text: str, key: str) -> list[dict]:
    rx = re.compile(r'^\s*' + re.escape(key) + r'\s+"([^"]*)"')
    return [{"line": i + 1, "value": m.group(1)} for i, row in enumerate(text.splitlines()) if (m := rx.search(row))]


def primary_name(block: list[str]) -> tuple[str | None, list[dict]]:
    candidates = []
    depth = 0
    for i, row in enumerate(block):
        before = depth
        depth += row.count("{") - row.count("}")
        if m := re.search(r'^\s*research_name\s+"([^"]+)"', row):
            candidates.append({"relative_line": i + 1, "value": m.group(1), "depth": before})
    if not candidates:
        return None, []
    minimum = min(x["depth"] for x in candidates)
    primary = next(x["value"] for x in candidates if x["depth"] == minimum)
    return primary, candidates


def sub_blocks(block: list[str], header: str, base_line: int) -> list[tuple[int, int, list[str]]]:
    return [(base_line + s - 1, base_line + e - 1, part) for s, e, part in blocks(block, header)]


def costs(node: list[str], base: int) -> list[dict]:
    result = []
    for start, end, part in sub_blocks(node, "ResearchCost", base):
        row = {"line_start": start, "line_end": end}
        for key in ("amount", "resource", "count"):
            m = re.search(r'^\s*' + key + r'\s+"([^"]*)"', "\n".join(part), re.M)
            if m:
                row[key] = m.group(1)
        result.append(row)
    return result


def script_block(part: list[str], start: int, end: int) -> dict:
    name = re.search(r'script_name\s+"([^"]+)"', "\n".join(part))
    data = []
    current = {}
    for i, row in enumerate(part, start):
        if m := re.search(r'value\s+"([^"]+)"', row):
            current["value"] = m.group(1)
            current["line"] = i
        if m := re.search(r'key\s+"([^"]+)"', row):
            current["key"] = m.group(1)
            current["line"] = min(current.get("line", i), i)
        if "key" in current and "value" in current:
            data.append(current)
            current = {}
    return {"line_start": start, "line_end": end, "script_name": name.group(1) if name else None, "database": data}


def node_projection(start: int, end: int, node: list[str]) -> dict:
    primary, names = primary_name(node)
    reqs = []
    for rs, re_, part in sub_blocks(node, "ResearchNodeRequirement", start):
        name = re.search(r'research_name\s+"([^"]+)"', "\n".join(part))
        category = re.search(r'research_category\s+"([^"]+)"', "\n".join(part))
        reqs.append({"line_start": rs, "line_end": re_, "research_name": name.group(1) if name else None, "category": category.group(1) if category else None})
    scripts = [script_block(part, s, e) for s, e, part in sub_blocks(node, "ResearchScript", start)]
    awards = []
    for s, e, part in sub_blocks(node, "ResearchAward", start):
        bp = re.search(r'blueprint\s+"([^"]+)"', "\n".join(part))
        visible = re.search(r'is_visible\s+"([^"]+)"', "\n".join(part))
        awards.append({"line_start": s, "line_end": e, "blueprint": bp.group(1) if bp else None, "is_visible": visible.group(1) if visible else None})
    flags = [m.group(1) for m in re.finditer(r'research_flags\s+"([^"]+)"', "\n".join(node))]
    return {
        "line_start": start,
        "line_end": end,
        "primary_research_name": primary,
        "all_research_name_rows": [{"line": start + x["relative_line"] - 1, "value": x["value"], "depth": x["depth"]} for x in names],
        "requirements": reqs,
        "costs": costs(node, start),
        "scripts": scripts,
        "awards": awards,
        "flags": flags,
        "icon": next((m.group(1) for m in re.finditer(r'icon\s+"([^"]+)"', "\n".join(node))), None),
    }


def source_rows(text: str, needles: tuple[str, ...]) -> list[dict]:
    return [{"line": i, "text": row.strip()} for i, row in enumerate(text.splitlines(), 1) if any(n in row for n in needles)]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    root = args.game_root

    tree_data, tree_src = read_entry(root, "04_win_data.zip", TREE)
    tree_lines = tree_data.decode("utf-8").splitlines()
    all_nodes = [node_projection(s, e, part) for s, e, part in blocks(tree_lines, "ResearchNode")]
    selected = [n for n in all_nodes if any(a["blueprint"] and a["blueprint"].startswith("research/building_limit_cap_increase_") for a in n["awards"])]
    selected += [n for n in all_nodes if n["primary_research_name"] in {"gui/menu/research/name/alien_research", "gui/menu/research/name/environmental_shielding_heat", "gui/menu/research/name/environmental_shielding_sun", "gui/menu/research/name/environmental_shielding_acid", "gui/menu/research/name/environmental_shielding_radiation"}]
    selected.sort(key=lambda n: n["line_start"])

    direct_names = {r["research_name"] for n in selected for r in n["requirements"] if r["research_name"]}
    needed_names = direct_names | {
        "gui/menu/research/name/alien_research_lvl1",
        "gui/menu/research/name/basic_structures",
        "gui/menu/research/name/headquarters_lvl7",
    }
    extended = [n for n in all_nodes if n["primary_research_name"] in needed_names]
    # Include all actual node occurrences for the requested names, while keeping
    # the R4 selected set separately numbered.

    entities = []
    for entry in ENTITY_FILES:
        data, src = read_entry(root, "00_win_data.zip", entry)
        names = [x["value"] for x in quote(data.decode("utf-8"), "name") if x["value"].startswith("research/")]
        entities.append({"source": src, "blueprints": names})

    cap_data, cap_src = read_entry(root, "00_win_data.zip", CAPACITY_SCRIPT)
    cap_text = cap_data.decode("utf-8")
    script_projection = {
        "source": cap_src,
        "line_count": len(cap_text.splitlines()),
        "selected_source_rows": source_rows(cap_text, ("function ", "Assert", "limit_name", "increase_amount", "IsReadyForResearch", "OnResearchAcquired", "BuildingService")),
    }

    capacity_occurrences = []
    for n in selected:
        matching = [a for a in n["awards"] if a["blueprint"] and a["blueprint"].startswith("research/building_limit_cap_increase_")]
        refs = [s for s in n["scripts"] if s["script_name"] == CAPACITY_SCRIPT]
        for award in matching:
            capacity_occurrences.append({"node": n["primary_research_name"], "node_lines": [n["line_start"], n["line_end"]], "award": award, "script_refs": refs})

    result = {
        "delivery": "T21 RESEARCH-CAPACITY-R5",
        "app_id": APP_ID,
        "build_id": BUILD_ID,
        "sources": [tree_src, cap_src] + [e["source"] for e in entities],
        "selected_nodes": selected,
        "selected_node_count": len(selected),
        "extended_nodes": extended,
        "extended_node_count": len(extended),
        "entities": entities,
        "capacity_script": script_projection,
        "capacity_occurrences": capacity_occurrences,
    }
    (out / "R5_EXTRACTED.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "selected_nodes": len(selected),
        "extended_nodes": len(extended),
        "capacity_occurrences": len(capacity_occurrences),
        "capacity_script_sha256": cap_src["sha256"],
        "tree_sha256": tree_src["sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()

