#!/usr/bin/env python3
"""Bounded, read-only native extraction for GGK T21 MECHANISM-ITERATION-R2.

The public script takes a game-root argument and publishes only small, source-
located projections. It never copies complete native members into the return.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile


APPID = "780310"
EXPECTED_BUILDID = "22623738"
EXPECTED_MANIFEST = "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"

RESOURCE_SPECS = [
    ("00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent", "items/loot/resources/biomass_plant_item"),
    ("00_win_data.zip", "entities/items/loot/resources/biomass_animal.ent", "items/loot/resources/biomass_animal_item"),
    ("00_win_data.zip", "entities/items/loot/resources/shard_carbonium.ent", "items/loot/resources/shard_carbonium_item"),
]

SPAWNER_SPECS = [
    ("00_win_data.zip", "entities/units/ground/mudroner_spawner.ent", "units/ground/mudroner_spawner"),
    ("00_win_data.zip", "entities/units/ground/spawner_wingmite.ent", "units/ground/spawner_wingmite"),
    ("00_win_data.zip", "entities/units/ground/baxmoth_spawner.ent", "units/ground/baxmoth_spawner"),
    ("03_win_data.zip", "entities/units/ground/spawner_swamp_plutrodon.ent", "units/ground/spawner_swamp_plutrodon"),
]

TARGET_SPECS = [
    ("00_win_data.zip", "entities/units/ground/mudroner.ent", "units/ground/mudroner"),
    ("00_win_data.zip", "entities/units/ground/wingmite.ent", "units/ground/wingmite"),
    ("00_win_data.zip", "entities/units/ground/baxmoth.ent", "units/ground/baxmoth"),
    ("00_win_data.zip", "entities/units/ground/egg_plutrodon.ent", "units/ground/egg_plutrodon"),
]

SUPPORT_SPECS = [
    ("00_win_data.zip", "lua/items/misc/resource_giver.lua", "resource_giver"),
    ("00_win_data.zip", "lua/units/ground/spawner.lua", "spawner"),
    ("00_win_data.zip", "lua/units/ground/egg.lua", "egg"),
    ("00_win_data.zip", "entities/units/ground/spawner_swamp.ent", "spawner_swamp_base"),
]


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def manifest_info(game_root: Path) -> dict:
    manifest = game_root.parent.parent / "appmanifest_780310.acf"
    raw = manifest.read_bytes()
    text = raw.decode("utf-8", "replace")
    m = re.search(r'"buildid"\s+"([0-9]+)"', text)
    return {
        "appid": APPID,
        "buildid": m.group(1) if m else None,
        "manifest_sha256": sha256(raw),
        "manifest_present": True,
        "buildid_matches_expected": bool(m and m.group(1) == EXPECTED_BUILDID),
        "manifest_matches_expected": sha256(raw) == EXPECTED_MANIFEST,
    }


class NativeReader:
    def __init__(self, game_root: Path):
        self.game_root = game_root
        self.packs = game_root / "packs"
        self._zips: dict[str, ZipFile] = {}

    def __enter__(self):
        for name in {a for a, _, _ in RESOURCE_SPECS + SPAWNER_SPECS + TARGET_SPECS + SUPPORT_SPECS}:
            self._zips[name] = ZipFile(self.packs / name)
        return self

    def __exit__(self, *_):
        for z in self._zips.values():
            z.close()

    def read(self, archive: str, member: str) -> tuple[bytes, dict]:
        z = self._zips[archive]
        info = z.getinfo(member)
        raw = z.read(member)
        occurrence = sum(1 for n in z.namelist() if n == member)
        locator = {
            "archive": archive,
            "member": member,
            "occurrence": occurrence,
            "bytes": len(raw),
            "sha256": sha256(raw),
            "zip_header_offset": info.header_offset,
            "qualification": "direct_local_zip_member",
        }
        return raw, locator


def matching_brace(lines: list[str], start: int) -> int:
    depth = 0
    started = False
    for idx in range(start, len(lines)):
        # Native definitions do not use brace-bearing strings in the selected
        # locators; stripping comments keeps the structural scan conservative.
        line = lines[idx].split("//", 1)[0]
        for ch in line:
            if ch == "{":
                depth += 1
                started = True
            elif ch == "}" and started:
                depth -= 1
                if depth == 0:
                    return idx
    raise ValueError(f"unclosed native block at line {start + 1}")


def locate_definition(text: str, native_name: str) -> dict:
    lines = text.splitlines()
    needle = re.compile(r'^\s*name\s+["\']' + re.escape(native_name) + r'["\']\s*$')
    name_line = next((i for i, line in enumerate(lines) if needle.search(line)), None)
    if name_line is None:
        raise KeyError(native_name)
    block_header = name_line
    while block_header >= 0 and not re.match(r'^\s*EntityBlueprint\s*$', lines[block_header]):
        block_header -= 1
    if block_header < 0:
        raise ValueError(f"EntityBlueprint header not found for {native_name}")
    end = matching_brace(lines, block_header)
    return {"start_line": block_header + 1, "name_line": name_line + 1, "end_line": end + 1, "lines": lines[block_header:end + 1]}


def first_field(lines: list[str], key: str, start: int = 0, end: int | None = None) -> dict | None:
    end = len(lines) if end is None else min(end, len(lines))
    pat = re.compile(r'^\s*' + re.escape(key) + r'\s+(.+?)\s*(?://.*)?$')
    for i in range(start, end):
        m = pat.match(lines[i])
        if m:
            token = m.group(1).strip()
            return {"line_offset": i + 1, "native_key": key, "native_token": token}
    return None


def all_fields(lines: list[str], keys: list[str]) -> dict[str, dict]:
    return {key: value for key in keys if (value := first_field(lines, key)) is not None}


def contexts(lines: list[str], line_numbers: list[int], radius: int = 1) -> list[dict]:
    chosen: set[int] = set()
    for n in line_numbers:
        for i in range(max(1, n - radius), min(len(lines), n + radius) + 1):
            chosen.add(i)
    return [{"line": i, "text": lines[i - 1]} for i in sorted(chosen)]


def line_hits(lines: list[str], terms: list[str]) -> list[int]:
    return [i for i, line in enumerate(lines, 1) if any(term in line for term in terms)]


def resource_projection(reader: NativeReader, archive: str, member: str, native_name: str) -> dict:
    raw, locator = reader.read(archive, member)
    text = raw.decode("utf-8", "replace")
    definition = locate_definition(text, native_name)
    block = definition["lines"]
    fields = all_fields(block, ["type_produced", "initial_amount", "item_bp", "script", "check_fitting"])
    relevant = line_hits(block, ["ResourceComponent", "type_produced", "initial_amount", "InventoryItemDesc", "item_bp", "LuaDesc", "script", "EffectGroup", "group"])
    return {
        "id": native_name,
        "locator": locator,
        "definition": {k: definition[k] for k in ("start_line", "name_line", "end_line")},
        "fields": fields,
        "relevant_context": contexts(block, relevant, radius=1),
        "qualified_role": "resource item declaration; static source projection",
    }


def spawner_projection(reader: NativeReader, archive: str, member: str, native_name: str) -> dict:
    raw, locator = reader.read(archive, member)
    text = raw.decode("utf-8", "replace")
    definition = locate_definition(text, native_name)
    block = definition["lines"]
    fields = all_fields(block, ["base_blueprint", "script", "blueprint", "amount_on_single_spawn", "max_spawn", "time_to_spawn", "unit_state_spawn", "max_spawn_distance", "spawn_type", "can_spawn_when_visible", "defend_radius"])
    relevant = line_hits(block, ["base_blueprint", "LuaDesc", "script", "UnitsSpawnerDesc", "blueprint", "amount_on_single_spawn", "max_spawn", "time_to_spawn", "unit_state_spawn", "max_spawn_distance", "spawn_type", "can_spawn_when_visible", "defend_radius"])
    return {
        "id": native_name,
        "locator": locator,
        "definition": {k: definition[k] for k in ("start_line", "name_line", "end_line")},
        "fields": fields,
        "relevant_context": contexts(block, relevant, radius=1),
        "qualified_role": "spawner declaration; static UnitsSpawnerDesc projection",
    }


def target_projection(reader: NativeReader, archive: str, member: str, native_name: str) -> dict:
    raw, locator = reader.read(archive, member)
    text = raw.decode("utf-8", "replace")
    definition = locate_definition(text, native_name)
    block = definition["lines"]
    fields = all_fields(block, ["base_blueprint", "health", "max_health", "type"])
    relevant = line_hits(block, ["base_blueprint", "HealthDesc", "health", "max_health", "TypeDesc", "type", "EggDesc", "time_to_hatch"])
    return {
        "id": native_name,
        "locator": locator,
        "definition": {k: definition[k] for k in ("start_line", "name_line", "end_line")},
        "fields": fields,
        "relevant_context": contexts(block, relevant, radius=1),
        "qualified_role": "exact configured target or egg declaration; not runtime identity",
    }


def script_projection(reader: NativeReader, archive: str, member: str, label: str) -> dict:
    raw, locator = reader.read(archive, member)
    lines = raw.decode("utf-8", "replace").splitlines()
    windows = {
        "resource_giver": [(11, 15), (30, 38), (58, 89)],
        "spawner": [(9, 35), (38, 48), (50, 65)],
        "egg": [(9, 29), (41, 43)],
    }.get(label, [])
    selected: list[dict] = []
    for start, end in windows:
        selected.extend({"line": i, "text": lines[i - 1]} for i in range(start, min(end, len(lines)) + 1))
    return {
        "label": label,
        "locator": locator,
        "line_count": len(lines),
        "selected_context": selected,
        "qualified_role": "small legal source context; full native member intentionally not published",
    }


def derive_joins(spawners: list[dict], targets: list[dict]) -> list[dict]:
    by_name = {x["id"]: x for x in targets}
    joins = []
    for sp in spawners:
        target = sp["fields"].get("blueprint", {}).get("native_token", "").strip('"')
        target_row = by_name.get(target)
        joins.append({
            "spawner": sp["id"],
            "configured_target": target,
            "target_observed": bool(target_row),
            "target_locator": target_row["locator"] if target_row else None,
            "join_status": "exact_selected_target" if target_row else "not_selected_in_bounded_target_set",
            "qualification": "static exact-name join only",
        })
    return joins


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    game_root = args.game_root.resolve()
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)

    with NativeReader(game_root) as reader:
        resources = [resource_projection(reader, *spec) for spec in RESOURCE_SPECS]
        spawners = [spawner_projection(reader, *spec) for spec in SPAWNER_SPECS]
        targets = [target_projection(reader, *spec) for spec in TARGET_SPECS]
        scripts = [script_projection(reader, *spec) for spec in SUPPORT_SPECS if spec[2] != "spawner_swamp_base"]
        base_raw, base_locator = reader.read(*SUPPORT_SPECS[-1][:2])
        base_text = base_raw.decode("utf-8", "replace")
        base_def = locate_definition(base_text, "units/ground/spawner_swamp_base")
        base_projection = {
            "id": "units/ground/spawner_swamp_base",
            "locator": base_locator,
            "definition": {k: base_def[k] for k in ("start_line", "name_line", "end_line")},
            "fields": all_fields(base_def["lines"], ["script"]),
            "relevant_context": contexts(base_def["lines"], line_hits(base_def["lines"], ["name ", "LuaDesc", "script"]), radius=1),
            "qualified_role": "base_blueprint resolver lead only",
        }
        scripts.append(base_projection)
        joins = derive_joins(spawners, targets)
        archive_fingerprints = {}
        for archive in sorted({a for a, _, _ in RESOURCE_SPECS + SPAWNER_SPECS + TARGET_SPECS + SUPPORT_SPECS}):
            # Do not hash multi-gigabyte package containers as part of the
            # bounded run; every consumed member has its own SHA-256 locator.
            stat = (game_root / "packs" / archive).stat()
            archive_fingerprints[archive] = {"bytes": stat.st_size, "qualification": "container metadata only; member hashes are authoritative"}

    result = {
        "schema": "ggk.t21.mechanism-iteration-r2.native-observations",
        "status": "bounded_static_native_projection_ready",
        "revision": manifest_info(game_root),
        "archive_fingerprints": archive_fingerprints,
        "scope": {
            "resource_items": ["biomass_plant_item", "biomass_animal_item", "shard_carbonium_item"],
            "spawners": [x[2] for x in SPAWNER_SPECS],
            "targets": [x[2] for x in TARGET_SPECS],
            "scripts": [x[2] for x in SUPPORT_SPECS],
        },
        "resources": resources,
        "spawners": spawners,
        "targets": targets,
        "scripts": scripts,
        "static_joins": joins,
        "limits": [
            "Initial_amount is a native ResourceComponent field, not proof of runtime credit.",
            "PlayerService/AddResourceAmount and EntityService removal are visible source calls; event scheduling and engine effects remain unknown.",
            "UnitsSpawnerDesc values are native declarations consumed by an engine component; time units, trigger, cap policy and actual spawn result remain unknown.",
            "Difficulty replacement is a static conditional; effective blueprint existence and runtime selection are not executed.",
            "All target joins are exact configured-name projections; no gameplay, Lua execution or executable launch was performed.",
        ],
    }
    (out / "SOURCE_OBSERVATIONS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stdout = {"status": result["status"], "resources": len(resources), "spawners": len(spawners), "targets": len(targets), "scripts": len(scripts), "joins": len(joins)}
    print(json.dumps(stdout, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

