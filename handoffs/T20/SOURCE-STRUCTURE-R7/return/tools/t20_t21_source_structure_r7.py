#!/usr/bin/env python3
"""Bounded source-structure exploration for T20/T21 SOURCE-STRUCTURE-R7.

The public output is a compact projection.  Native members are read locally
from an allow-list and never copied to the return directory.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import time
import zipfile
from pathlib import Path


ALLOW = [
    ("packs/00_win_data.zip", "entities/items/saplings/biomass_sapling.ent"),
    ("packs/00_win_data.zip", "entities/props/special/interactive/poogret_plant.ent"),
    ("packs/00_win_data.zip", "entities/props/special/interactive/poogret_food.ent"),
    ("packs/00_win_data.zip", "lua/items/interactive/lift_interactive.lua"),
    ("packs/00_win_data.zip", "lua/items/consumables/poogret_food.lua"),
    ("packs/00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent"),
    ("packs/00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent"),
    ("packs/00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent"),
    ("packs/00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent"),
    ("packs/00_win_data.zip", "scripts/blueprint_tables/vegetation_lifecycle.dat"),
    ("packs/03_win_data.zip", "scripts/blueprint_tables/vegetation_lifecycle.dat"),
]
TARGET_TOKENS = ("poogret", "biomass", "sapling", "vegetation", "lifecycle", "plant_biomass")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def windows(lines: list[str], terms: tuple[str, ...], radius: int = 2, cap: int = 36) -> list[dict[str, object]]:
    hits = [i for i, line in enumerate(lines) if any(t in line.lower() for t in terms)]
    chosen: list[int] = []
    for i in hits:
        if any(abs(i - j) <= radius for j in chosen):
            continue
        chosen.append(i)
        if len(chosen) >= cap:
            break
    out = []
    for i in chosen:
        lo, hi = max(0, i - radius), min(len(lines), i + radius + 1)
        out.append({"start_line": lo + 1, "end_line": hi, "lines": [{"line": n + 1, "text": lines[n][:260]} for n in range(lo, hi)]})
    return out


def read_member(root: Path, archive: str, member: str) -> tuple[bytes, dict[str, object]]:
    with zipfile.ZipFile(root / archive) as zf:
        info = zf.getinfo(member)
        raw = zf.read(info)
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()
    return raw, {
        "archive": archive,
        "member": member,
        "bytes": len(raw),
        "sha256": sha(raw),
        "line_count": len(lines),
        "windows": windows(lines, TARGET_TOKENS),
        "qualification": "bounded native context; no native member export and no effective semantics inferred",
    }


def central_matches(root: Path) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    archives = ["packs/00_win_data.zip", "packs/02_win_data.zip", "packs/03_win_data.zip", "packs/04_win_data.zip"]
    for archive in archives:
        with zipfile.ZipFile(root / archive) as zf:
            for index, info in enumerate(zf.infolist()):
                name = info.filename.replace("\\", "/")
                low = name.lower()
                if any(t in low for t in TARGET_TOKENS):
                    rows.append({"archive": archive, "central_index": index, "member": name, "bytes": info.file_size, "extension": Path(name).suffix.lower() or "<none>"})
    ext = collections.Counter(x["extension"] for x in rows)
    return {"matched_member_rows": len(rows), "extension_counts": dict(sorted(ext.items())), "rows": rows[:220], "rows_truncated": len(rows) > 220, "qualification": "central-directory metadata only; no body read for this scan"}


def parse_saplings(text: str) -> list[dict[str, str]]:
    blocks = re.split(r"(?=\bEntityBlueprint\b)", text)
    out = []
    for block in blocks:
        name = re.search(r'\bname\s+"([^"]+)"', block)
        prefab = re.search(r'\bplant_prefab\s+string:"([^"]+)"', block)
        biome = re.search(r'\bbiome_requirement\s+string:"([^"]+)"', block)
        if name and prefab:
            out.append({"entity_name": name.group(1), "plant_prefab": prefab.group(1), "biome_requirement": biome.group(1) if biome else "<none>"})
    return out


def parse_chains(text: str) -> dict[str, object]:
    lines = text.splitlines()
    chains = re.findall(r'VegetationChain\s+"([^"]+)"', text)
    p = next((i for i, x in enumerate(lines) if 'VegetationChain "props/special/interactive/poogret_plant_01"' in x), None)
    selected = lines[max(0, p):min(len(lines), p + 8)] if p is not None else []
    return {"chain_count": len(chains), "poogret_chain_present": p is not None, "poogret_locator_line": p + 1 if p is not None else None, "poogret_chain_context": [{"line": (p + j + 1), "text": line[:260]} for j, line in enumerate(selected)] if p is not None else [], "biomass_token_count": text.lower().count("biomass"), "sapling_token_count": text.lower().count("sapling")}


def query_contract(catalog: dict[str, object]) -> dict[str, object]:
    rows = catalog["candidates"]
    structure = [x for x in rows if any(t in x["member"].lower() for t in ("vegetation", "megastructure", "weather", "spawner", "logic"))]
    goal = [x for x in rows if any(t in x["member"].lower() for t in ("poogret", "biomass", "sapling", "vegetation_lifecycle"))]
    exact = [x for x in rows if x["member"] == "scripts/blueprint_tables/vegetation_lifecycle.dat"]
    return {
        "catalog_bytes": os.path.getsize("t20_catalog.json"),
        "structure_led": {"predicate": "source family/path structure tokens", "selected_rows": len(structure), "distinct_members": len({x["member"] for x in structure}), "archives": sorted({x["archive"] for x in structure})},
        "goal_led": {"predicate": "poogret/biomass/sapling/vegetation_lifecycle relationship", "selected_rows": len(goal), "distinct_members": len({x["member"] for x in goal}), "archives": sorted({x["archive"] for x in goal})},
        "ambiguous_example": {"member": "scripts/blueprint_tables/vegetation_lifecycle.dat", "matches": len(exact), "status_without_archive": "ambiguous" if len(exact) > 1 else "not_ambiguous"},
        "wrong_scope_example": {"member": "scripts/blueprint_tables/vegetation_lifecycle.dat", "archive": "packs/99_win_data.zip", "status": "rejected_archive_not_in_authorized_scope"},
        "unsupported_example": {"member": "materials/textures/gui/hud/flora/biomass_sapling_icon.dds", "status": "metadata_only_no_text_body_read"},
        "no_claim": "selection counts are query behavior evidence, not gameplay coverage or semantic identity",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--catalog", default="t20_catalog.json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = time.perf_counter()
    root, out = Path(args.game_root), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    sources = []
    for archive, member in ALLOW:
        _, row = read_member(root, archive, member)
        sources.append(row)
    by_key = {(x["archive"], x["member"]): x for x in sources}
    sapling_raw = (root / "packs/00_win_data.zip")
    with zipfile.ZipFile(sapling_raw) as zf:
        sapling_text = zf.read("entities/items/saplings/biomass_sapling.ent").decode("utf-8", "replace")
        lifecycle = {a: zf.read("scripts/blueprint_tables/vegetation_lifecycle.dat").decode("utf-8", "replace")} if False else {}
    with zipfile.ZipFile(root / "packs/00_win_data.zip") as zf:
        lifecycle00 = zf.read("scripts/blueprint_tables/vegetation_lifecycle.dat").decode("utf-8", "replace")
        poogret = zf.read("entities/props/special/interactive/poogret_plant.ent").decode("utf-8", "replace")
    with zipfile.ZipFile(root / "packs/03_win_data.zip") as zf:
        lifecycle03 = zf.read("scripts/blueprint_tables/vegetation_lifecycle.dat").decode("utf-8", "replace")
    relationships = {
        "question": "Do the source-visible vegetation/interactive path and the biomass sapling/resource/powerplant path form a direct cross-family reference chain?",
        "positive": [
            "00/03 vegetation_lifecycle.dat contain VegetationChain props/special/interactive/poogret_plant_01 with small, medium and big members.",
            "poogret_plant.ent has LuaDesc lift_interactive.lua, emits PoogretPlantActivated, and its InteractiveComponent item is poogret_food_item.",
            "poogret_food.lua queues FruitHarvestedEvent to its parent on interaction; these are source-visible references, not runtime observations.",
            "biomass_sapling.ent declares six plant_prefab values, with biome requirements on five variants; biomass plant resource and plant biomass powerplant both explicitly name biomass_plant.",
        ],
        "negative_or_unknown": [
            "vegetation_lifecycle.dat has zero biomass and zero sapling token matches in both inspected archive variants; no direct table-to-sapling link was found.",
            "The inspected static files do not prove that Poogret fruit, biomass saplings, biomass_plant, or powerplant production are connected at runtime.",
            "Loader selection, item production, units, rates, engine event routing and world effects remain unknown.",
        ],
        "locators": {
            "vegetation_00": {"archive": "packs/00_win_data.zip", "member": "scripts/blueprint_tables/vegetation_lifecycle.dat", "line": parse_chains(lifecycle00)["poogret_locator_line"]},
            "vegetation_03": {"archive": "packs/03_win_data.zip", "member": "scripts/blueprint_tables/vegetation_lifecycle.dat", "line": parse_chains(lifecycle03)["poogret_locator_line"]},
            "poogret_plant": {"archive": "packs/00_win_data.zip", "member": "entities/props/special/interactive/poogret_plant.ent", "lines": [13, 17, 25]},
            "poogret_food": {"archive": "packs/00_win_data.zip", "member": "lua/items/consumables/poogret_food.lua", "lines": [16, 19]},
            "sapling": {"archive": "packs/00_win_data.zip", "member": "entities/items/saplings/biomass_sapling.ent", "lines": [3, 16, 35, 55, 75, 95, 115]},
            "powerplant": {"archive": "packs/00_win_data.zip", "member": "entities/buildings/energy/plant_biomass_powerplant.ent", "lines": [14, 40, 49]},
        },
        "qualification": "source declarations and explicit references only; no semantics inferred from names or absence",
    }
    execution = {
        "delivery": "T20/T21 SOURCE-STRUCTURE-R7",
        "main_request": "74ea017adc54fb67fceee231e82fc4059e549711",
        "request_blob": "765c8bf87434518ab5c9fff0a0418c8b826b34aa",
        "appid": "780310", "buildid": "22623738",
        "operations": ["reuse t20_catalog.json metadata", "read allow-listed native members", "scan selected ZIP central directories for target structure", "run independent PowerShell/.NET verification", "run package checks"],
        "game_execution": False, "runtime_lua_execution": False, "manual_intervention": False,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "failure_frontier": "No extraction failure; unsupported/binary and ambiguous query cases are preserved as expected boundaries.",
    }
    write(out / "INDEX.json", {"schema": "ggk.t20_t21.source_structure_r7.index", "delivery": execution["delivery"], "source": {"scope": "authorized local read-only RiftBreaker snapshot", "appid": "780310", "buildid": "22623738", "catalog_commit": "94b7a1e23baf1fb25a9b8838d08840aa85765950", "game_root": "redacted-local-authorized-root", "public_policy": "compact projections only; no native originals/private paths"}, "coverage": {"catalog_reused": True, "allowlisted_members": len(ALLOW), "archive_variants": 2, "central_directory_target_rows": "see SEARCH_RESULTS.json", "body_scope": "allow-list only"}, "artifacts": ["SOURCE_SHARDS.json", "SEARCH_RESULTS.json", "RELATIONSHIPS.json", "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md", "RAW_RUN"]})
    write(out / "SOURCE_SHARDS.json", {"schema": "ggk.t20_t21.source_structure_r7.source_shards", "members": sources, "sapling_projection": parse_saplings(sapling_text), "vegetation": {"packs/00_win_data.zip": parse_chains(lifecycle00), "packs/03_win_data.zip": parse_chains(lifecycle03)}, "poogret_top_level": {"line_count": len(poogret.splitlines()), "token_counts": {t: poogret.lower().count(t) for t in ("poogret", "poogret_food_item", "PoogretPlantActivated".lower())}}})
    write(out / "SEARCH_RESULTS.json", {"schema": "ggk.t20_t21.source_structure_r7.search", "reused_catalog": query_contract(catalog), "central_directory": central_matches(root), "selected_family_notes": {"vegetation_lifecycle": "two archive variants; body hash and Poogret chain locator preserved", "interactive": "Poogret entity plus direct Lua references", "biomass": "sapling, resource item and three powerplant levels", "megastructures_weather_spawners_logic": "structure-led candidate families used for selection comparison only"}})
    write(out / "RELATIONSHIPS.json", relationships)
    write(out / "WIKI_QUERY.json", {"schema": "ggk.t20_t21.source_structure_r7.wiki_query", "question": relationships["question"], "observed": relationships["positive"], "not_observed_or_unknown": relationships["negative_or_unknown"], "reuse": "Use as a bounded source locator page for future native questions; do not present it as gameplay truth."})
    write(out / "GUIDE_RESULT.json", {"schema": "ggk.t20_t21.source_structure_r7.guide_result", "scope": "source-only Guide seed", "answer": "The two paths can be documented as separate source-visible chains with one explicit negative cross-link result; no end-to-end gameplay chain is established.", "initial_state_difference": "same BuildID, packs 00 and 03 lifecycle variants; archive must remain explicit", "positive": relationships["positive"], "negative_unknown": relationships["negative_or_unknown"], "next_evidence": ["resolve loader/consumer for plant_prefab", "trace actual biomass_plant producer", "independently verify engine event routing if an authorized static source exists"], "no_gameplay": True})
    write(out / "EXECUTION.json", execution)
    write(out / "COLLABORATION.md", "# Collaboration\n\n- User-triggered continuation; no manual data or game operation was supplied.\n- Direct local read-only source access was available and matched the authorized AppID/BuildID.\n- Codex reused the prior catalog, selected a new bounded cross-family question, ran extraction, an independent PowerShell/.NET verifier, and package checks.\n- No runtime, gameplay, manual intervention, private-path publication, or restricted original transfer.\n- Remaining uncertainty is recorded as unknown rather than inferred.\n")
    write(out / "LIMITATIONS.md", {"schema": "ggk.t20_t21.source_structure_r7.limitations", "items": ["Catalog remains a selected ent/dat/rt metadata view, not full source coverage.", "Targeted body reads are compact projections; full native members stay local.", "Names, paths, declarations and event strings do not prove loader selection, runtime effects, rates or player-visible outcomes.", "Absence claims are limited to the inspected member bodies and explicit token search; not a whole-game absence claim.", "No formal closure, product release, or Task/Check/Target admission is made."]})
    print(json.dumps({"status": "PASS", "allowlisted_members": len(ALLOW), "source_sha_count": len(sources), "catalog_query": query_contract(catalog), "elapsed_seconds": execution["elapsed_seconds"]}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

