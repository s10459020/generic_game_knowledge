#!/usr/bin/env python3
"""T20 WIKI-COHORT-R1: bounded native weapon cohort extraction.

The program reads only the already-qualified local Steam snapshot.  It parses
the native brace records in weapon definitions and common tables, preserving
archive/member/occurrence/line evidence while publishing projections only.
It never writes native members or launches/modifies the game.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DATA_RE = re.compile(r"^packs/(\d+)_win_data\.zip$", re.I)
WEAPON_RE = re.compile(r"^entities/items/weapons/(.+)\.ent$")
TABLES = {
    "weapon_stats": "scripts/blueprint_tables/weapon_stats.dat",
    "crafting_table": "scripts/blueprint_tables/crafting_table.dat",
    "weapon_charge_factors": "scripts/blueprint_tables/weapon_charge_factors.dat",
    "weapon_mods": "scripts/blueprint_tables/weapon_mods.dat",
}
RESEARCH_RE = re.compile(r"^scripts/research/.*\.rt$")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def lines(raw: bytes) -> list[str]:
    return raw.decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n").splitlines()


def brace_end(ls: list[str], start: int) -> int:
    depth = 0
    seen = False
    for i in range(start, len(ls)):
        depth += ls[i].count("{") - ls[i].count("}")
        seen = seen or "{" in ls[i]
        if seen and depth == 0:
            return i
    return len(ls) - 1


def block_after_label(ls: list[str], label: str, start: int = 0) -> list[dict[str, Any]]:
    out = []
    for i in range(start, len(ls)):
        if ls[i].strip() != label:
            continue
        j = i + 1
        while j < len(ls) and not ls[j].strip():
            j += 1
        if j < len(ls) and ls[j].strip() == "{":
            end = brace_end(ls, j)
            out.append({"start": i + 1, "open": j + 1, "end": end + 1, "lines": ls[i : end + 1]})
    return out


def scalar(line: str) -> tuple[str, str] | None:
    m = re.match(r"^\s*([A-Za-z_][\w]*)\s+(?:\"([^\"]*)\"|([^\s{}]+))", line)
    if not m:
        return None
    return m.group(1), m.group(2) if m.group(2) is not None else m.group(3)


def first_scalars(ls: list[str], names: set[str]) -> dict[str, str]:
    out = {}
    for line in ls:
        kv = scalar(line)
        if kv and kv[0] in names and kv[0] not in out:
            out[kv[0]] = kv[1]
    return out


def all_scalars(ls: list[str], names: set[str]) -> list[dict[str, Any]]:
    out = []
    for i, line in enumerate(ls, 1):
        kv = scalar(line)
        if kv and kv[0] in names:
            out.append({"key": kv[0], "value": kv[1], "line": i})
    return out


def named_top_records(ls: list[str]) -> list[dict[str, Any]]:
    """Find path/record labels followed by a brace, excluding type labels."""
    out = []
    for i, line in enumerate(ls):
        label = line.strip()
        if not label or label.startswith("//") or label in {"EntityBlueprint", "EntityBlueprints"}:
            continue
        if not re.match(r"^[A-Za-z0-9_./-]+$", label):
            continue
        j = i + 1
        while j < len(ls) and not ls[j].strip():
            j += 1
        if j < len(ls) and ls[j].strip() == "{":
            end = brace_end(ls, j)
            out.append({"key": label, "start": i + 1, "end": end + 1, "lines": ls[i : end + 1]})
    return out


def refs(ls: list[str]) -> list[dict[str, Any]]:
    keys = {"base_blueprint", "item_bp", "ammo_blueprint", "blueprint", "script", "name", "description", "icon", "bigger_icon"}
    out = []
    for i, line in enumerate(ls, 1):
        kv = scalar(line)
        if kv and kv[0] in keys and ("/" in kv[1] or kv[0] in {"base_blueprint", "item_bp", "ammo_blueprint", "script"}):
            out.append({"key": kv[0], "value": kv[1], "line": i})
    return out


def parse_entity(raw: bytes) -> dict[str, Any]:
    ls = lines(raw)
    entities = []
    for block in block_after_label(ls, "EntityBlueprint"):
        b = block["lines"]
        vals = first_scalars(b, {"name", "base_blueprint"})
        if not vals.get("name", "").startswith("items/weapons/"):
            continue
        inv = block_after_label(b, "InventoryItemDesc")
        burst = block_after_label(b, "BurstWeaponComponent")
        charge = block_after_label(b, "ChargeWeaponComponent")
        row: dict[str, Any] = {
            "name": vals["name"],
            "base_blueprint": vals.get("base_blueprint"),
            "source_line": block["start"],
            "references": refs(b),
        }
        if inv:
            iv = first_scalars(inv[0]["lines"], {"type", "subtype", "name", "holding_pose", "item_bp", "icon", "bigger_icon", "description", "drop_weight", "predict"})
            row["inventory"] = iv
        if burst:
            bv = first_scalars(burst[0]["lines"], {"ammo_blueprint", "muzzles_per_fire", "burst_rate", "burst_column_spacing", "muzzle_flash_effect"})
            row["burst"] = bv
        if charge:
            levels = []
            for cb in block_after_label(charge[0]["lines"], "ChargeLevel"):
                levels.append({"source_line": cb["start"], "values": first_scalars(cb["lines"], {"name", "ammo_blueprint", "charge_time_start", "charge_time_end", "charge_muzzle_idx", "burst_rate_factor", "burst_column_spacing_factor", "burst_column_angle_factor"})})
            row["charge_levels"] = levels
        entities.append(row)
    return {"line_count": len(ls), "entities": entities}


def parse_weapon_stats(raw: bytes, wanted_bases: set[str]) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for rec in named_top_records(ls):
        key = rec["key"]
        if not key.startswith("items/weapons/"):
            continue
        base = key[len("items/weapons/") :].removesuffix("_item")
        if base not in wanted_bases:
            continue
        w = block_after_label(rec["lines"], "WeaponItemDesc")
        if not w:
            continue
        desc = first_scalars(w[0]["lines"], {"ammo_storage", "damage_type", "rarity"})
        stats = []
        for sb in block_after_label(w[0]["lines"], "WeaponStatDef"):
            vals = first_scalars(sb["lines"], {"default_value", "min_value", "max_value", "stat_features", "stat_type"})
            if vals:
                vals["source_line"] = rec["start"] + sb["start"] - 1
                stats.append(vals)
        out.append({"key": key, "source_line": rec["start"], "description": desc, "stats": stats})
    return out


def parse_charge(raw: bytes) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for rec in named_top_records(ls):
        if not rec["key"].startswith("items/weapons/"):
            continue
        levels = []
        for cb in block_after_label(rec["lines"], "ChargeLevel"):
            vals = first_scalars(cb["lines"], {"name", "damage_value_factor", "fire_per_shot_factor", "fire_per_burst_factor", "damage_splash_factor", "ammo_speed_factor", "ammo_cost_factor", "beam_range", "ammo_homing_factor", "damage_penetration_factor"})
            vals["source_line"] = rec["start"] + cb["start"] - 1
            levels.append(vals)
        out.append({"key": rec["key"], "source_line": rec["start"], "levels": levels})
    return out


def parse_crafting(raw: bytes, wanted_bases: set[str]) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for i, line in enumerate(ls):
        key = line.strip()
        if not key.startswith("items/weapons/") or not key.endswith("_item"):
            continue
        j = i + 1
        while j < len(ls) and not ls[j].strip():
            j += 1
        if j >= len(ls) or ls[j].strip() != "{":
            continue
        end = brace_end(ls, j)
        base = key[len("items/weapons/") : -len("_item")]
        if base not in wanted_bases:
            continue
        costs = []
        for cb in block_after_label(ls[i : end + 1], "ResearchCost"):
            vals = first_scalars(cb["lines"], {"count", "resource"})
            vals["source_line"] = i + cb["start"]
            costs.append(vals)
        unique = first_scalars(ls[i : end + 1], {"is_unique"})
        out.append({"key": key, "source_line": i + 1, "costs": costs, "is_unique": unique.get("is_unique")})
    return out


def parse_mods(raw: bytes) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for rec in named_top_records(ls):
        if not rec["key"].startswith("items/loot/weapon_mods/"):
            continue
        b = block_after_label(rec["lines"], "WeaponModDesc")
        vals = first_scalars(b[0]["lines"], {"function_type", "max_value", "min_value", "rarity", "stat_type", "value_type"}) if b else {}
        out.append({"key": rec["key"], "source_line": rec["start"], "values": vals})
    return out


def comparisons(occurrences: list[dict[str, Any]], table_obs: dict[str, Any]) -> dict[str, Any]:
    """Produce compact cross-source conflict/variant evidence without merging."""
    native_variants = []
    by_path: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in occurrences:
        by_path[row["path_identifier"]].append({"archive": row["archive"], "member": row["member"], "occurrence": row["occurrence"], "sha256": row["sha256"], "bytes": row["bytes"], "definition_count": row["definition_count"]})
    for path, rows in sorted(by_path.items()):
        if len(rows) > 1:
            native_variants.append({"path_identifier": path, "sources": rows, "different_sha256": len({x["sha256"] for x in rows}) > 1})
    table_variants = []
    for table_name in ("weapon_stats", "crafting_table", "weapon_charge_factors"):
        by_key: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for source in table_obs.get(table_name, []):
            for row in source["rows"]:
                by_key[row["key"]].append({"archive": source["archive"], "member": source["member"], "row": row})
        for key, rows in sorted(by_key.items()):
            signatures = {sha256(json.dumps(x["row"], ensure_ascii=False, sort_keys=True).encode()) for x in rows}
            if len(rows) > 1:
                table_variants.append({"table": table_name, "key": key, "source_count": len(rows), "different_projection": len(signatures) > 1, "sources": [{"archive": x["archive"], "row_signature": sha256(json.dumps(x["row"], ensure_ascii=False, sort_keys=True).encode()), "selected_fields": ({"description": x["row"].get("description"), "stats": x["row"].get("stats", [])[:4]} if table_name == "weapon_stats" else {k: x["row"].get(k) for k in ("levels", "costs", "is_unique") if k in x["row"]})} for x in rows]})
    return {"schema": "ggk.t20.wiki-cohort.comparisons.r1", "native_definition_variants": native_variants, "table_variants": table_variants, "qualification": "source versions remain separate; no effective precedence or gameplay semantic merge"}


def search_research(zips: list[tuple[str, zipfile.ZipFile]], bases: set[str]) -> list[dict[str, Any]]:
    hits = []
    for archive, zf in zips:
        for member in zf.namelist():
            if not RESEARCH_RE.match(member):
                continue
            ls = lines(zf.read(member))
            for i, line in enumerate(ls):
                # Keep only actual blueprint references, not incidental
                # substrings in research display names or icon paths.
                m = re.search(r'\bblueprint\s+"(items/weapons/[^"/]+)"', line)
                if not m:
                    continue
                token = m.group(1)
                base = token[len("items/weapons/") :].removesuffix("_item")
                if base not in bases:
                    continue
                hits.append({"archive": archive, "member": member, "line": i + 1, "blueprint": token, "text": line.strip()[:220], "qualification": "native textual reference hit; research applicability/effective unlock not inferred"})
    return hits


def package_paths(game_root: Path) -> list[str]:
    p = game_root / "packs" / "valid_package_list.txt"
    rows = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        rel = line.strip().replace("\\", "/")
        if DATA_RE.match(rel) and (game_root / rel).is_file() and rel not in rows:
            rows.append(rel)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("game_root")
    ap.add_argument("output_dir")
    args = ap.parse_args()
    root = Path(args.game_root).resolve()
    out = Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    packages = package_paths(root)
    opened: list[tuple[str, zipfile.ZipFile]] = []
    try:
        for rel in packages:
            opened.append((rel, zipfile.ZipFile(root / rel)))
        occurrences = []
        all_defs = []
        for archive, zf in opened:
            counts = Counter()
            for index, info in enumerate(zf.infolist()):
                m = WEAPON_RE.match(info.filename.replace("\\", "/"))
                if not m or info.is_dir():
                    continue
                member = info.filename.replace("\\", "/")
                counts[member] += 1
                raw = zf.read(info)
                parsed = parse_entity(raw)
                base = m.group(1)
                occurrences.append({"archive": archive, "member": member, "occurrence": counts[member], "central_index": index, "bytes": info.file_size, "crc32": f"{info.CRC:08x}", "sha256": sha256(raw), "path_identifier": f"entities/items/weapons/{base}", "definition_count": len(parsed["entities"]), "line_count": parsed["line_count"], "definitions": parsed["entities"]})
                all_defs.extend(parsed["entities"])
        bases = {x["path_identifier"].split("/")[-1] for x in occurrences}
        table_obs: dict[str, Any] = {"weapon_stats": [], "crafting_table": [], "weapon_charge_factors": [], "weapon_mods": []}
        table_sources = []
        for archive, zf in opened:
            for name, member in TABLES.items():
                if member not in zf.namelist():
                    continue
                raw = zf.read(member)
                table_sources.append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha256(raw)})
                if name == "weapon_stats":
                    table_obs[name].append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha256(raw), "rows": parse_weapon_stats(raw, bases)})
                elif name == "crafting_table":
                    table_obs[name].append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha256(raw), "rows": parse_crafting(raw, bases)})
                elif name == "weapon_charge_factors":
                    table_obs[name].append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha256(raw), "rows": parse_charge(raw)})
                elif name == "weapon_mods":
                    table_obs[name].append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha256(raw), "rows": parse_mods(raw)})
        research = search_research(opened, bases)
        compare = comparisons(occurrences, table_obs)
        localization_paths = [m for _, zf in opened for m in zf.namelist() if any(x in m.casefold() for x in ("localization", "localisation", "loc/", "locales"))]
        result = {
            "schema": "ggk.t20.wiki-cohort.r1",
            "delivery": "T20 WIKI-COHORT-R1",
            "status": "actual_native_weapon_cohort_projection",
            "source": {"scope": "riftbreaker", "appid": "780310", "buildid": "22623738", "operation": "read-only ZIP member reads and bounded native parser", "game_root": "redacted-local-authorized-root"},
            "coverage": {"data_archives": len(packages), "weapon_occurrences": len(occurrences), "weapon_path_identifiers": len(bases), "definition_blocks": sum(x["definition_count"] for x in occurrences), "debug_prefix_candidates": sum(1 for x in bases if x.startswith("debug_")), "same_path_groups": len([k for k, v in Counter(x["path_identifier"] for x in occurrences).items() if v > 1]), "table_sources": len(table_sources), "research_hits": len(research), "localization_path_hits": len(localization_paths)},
            "qualification": {"path_identity": "native path candidate; parsed definitions and keys are source observations, not effective runtime identity", "numeric_values": "typed lexical values copied from native fields; units/effective runtime semantics not inferred", "variants": "archive/member/occurrence and internal blueprint names remain separated; no precedence merge"},
            "occurrences": occurrences,
            "table_sources": table_sources,
            "table_observations": table_obs,
            "research_references": research,
            "localization_search": {"matching_paths": localization_paths, "status": "no matching localization path in the five data archives" if not localization_paths else "paths found; token resolution not performed"},
            "limits": ["Full native members remain local and are not exported.", "No game launch, modification, behavioral observation or external lore was used.", "Absent fields are not zero; unparsed/effective applicability remains unknown.", "Research hits are textual references, not proof of unlock or availability.", "This is a bounded weapon cohort, not a whole-game roster."],
        }
        index = {k: v for k, v in result.items() if k not in {"occurrences", "table_observations", "research_references"}}
        index["artifacts"] = {"occurrences": "WEAPON_OCCURRENCES.json", "tables": "TABLE_OBSERVATIONS.json", "research": "RESEARCH_REFERENCES.json", "comparisons": "COMPARISONS.json", "summary": "SUMMARY.json", "query": "t20_wiki_query.py", "verification": "t20_wiki_verify.py"}
        (out / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / "WEAPON_OCCURRENCES.json").write_text(json.dumps({"schema": "ggk.t20.wiki-cohort.weapon-occurrences.r1", "occurrences": occurrences}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / "TABLE_OBSERVATIONS.json").write_text(json.dumps({"schema": "ggk.t20.wiki-cohort.table-observations.r1", "table_sources": table_sources, "table_observations": table_obs}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / "RESEARCH_REFERENCES.json").write_text(json.dumps({"schema": "ggk.t20.wiki-cohort.research-references.r1", "references": research}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / "COMPARISONS.json").write_text(json.dumps(compare, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        summary = {"weapon_occurrences": len(occurrences), "weapon_path_identifiers": len(bases), "definition_blocks": result["coverage"]["definition_blocks"], "table_sources": len(table_sources), "research_hits": len(research), "native_variant_groups": len(compare["native_definition_variants"]), "table_variant_rows": len(compare["table_variants"]), "weapon_stats_rows": sum(len(x["rows"]) for x in table_obs["weapon_stats"]), "crafting_rows": sum(len(x["rows"]) for x in table_obs["crafting_table"]), "charge_rows": sum(len(x["rows"]) for x in table_obs["weapon_charge_factors"]), "mod_rows": sum(len(x["rows"]) for x in table_obs["weapon_mods"])}
        (out / "SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    finally:
        for _, zf in opened:
            zf.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

