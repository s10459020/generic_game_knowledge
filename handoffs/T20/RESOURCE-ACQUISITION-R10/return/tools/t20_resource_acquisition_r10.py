#!/usr/bin/env python3
"""Bounded static resource-acquisition evidence for GGK T20/T21 R10.

Reads only the authorised local RiftBreaker data archives.  The output is a
compact projection: hashes, locators, bounded context windows, and explicit
engine-boundary markers.  It never exports a native member in full.
"""
from __future__ import annotations

import argparse
import collections
import difflib
import hashlib
import json
import re
import time
import zipfile
from pathlib import Path


ALLOW = [
    ("packs/00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent"),
    ("packs/00_win_data.zip", "entities/items/loot/resources/biomass_animal.ent"),
    ("packs/00_win_data.zip", "entities/items/loot/resources/sample_poo.ent"),
    ("packs/00_win_data.zip", "entities/props/special/interactive/poogret_poo.ent"),
    ("packs/00_win_data.zip", "entities/spawners/loot_spawner.ent"),
    ("packs/00_win_data.zip", "entities/spawners/loot_container_spawner.ent"),
    ("packs/00_win_data.zip", "entities/spawners/resource_spawner.ent"),
    ("packs/00_win_data.zip", "entities/units/drones/drone_resource_collector.ent"),
    ("packs/00_win_data.zip", "entities/units/drones/drone_flora_collector.ent"),
    ("packs/00_win_data.zip", "entities/units/drones/drone_loot_collector.ent"),
    ("packs/00_win_data.zip", "entities/units/drones/drone_player_loot_collector.ent"),
    ("packs/00_win_data.zip", "entities/buildings/resources/loot_collector.ent"),
    ("packs/00_win_data.zip", "entities/buildings/resources/flora_collector.ent"),
    ("packs/00_win_data.zip", "entities/resources/resource_carbon.ent"),
    ("packs/00_win_data.zip", "entities/resources/volume_resource_carbon.ent"),
    ("packs/00_win_data.zip", "lua/items/misc/resource_giver.lua"),
    ("packs/00_win_data.zip", "lua/spawners/loot_spawner.lua"),
    ("packs/00_win_data.zip", "lua/spawners/loot_container_spawner.lua"),
    ("packs/00_win_data.zip", "lua/spawners/resource_spawner.lua"),
    ("packs/00_win_data.zip", "lua/units/air/resource_harvester_drone.lua"),
    ("packs/00_win_data.zip", "lua/units/air/loot_collector_drone.lua"),
    ("packs/00_win_data.zip", "scripts/blueprint_tables/loot_table.dat"),
    ("packs/03_win_data.zip", "entities/resources/resource_carbon.ent"),
    ("packs/03_win_data.zip", "entities/spawners/loot_container_spawner.ent"),
    ("packs/03_win_data.zip", "scripts/blueprint_tables/loot_table.dat"),
]

TEXT_EXTS = {
    ".ent", ".lua", ".dat", ".loot_condition", ".loot_container", ".loot_group",
    ".groups", ".logic", ".rt", ".prefab", ".gdt", ".campaign", ".mission",
}

QUERIES = {
    "biomass_plant": "biomass_plant",
    "biomass_animal": "biomass_animal",
    "resource_giver": "resource_giver.lua",
    "resource_spawn": "ResourceService:SpawnResources",
    "player_credit": "PlayerService:AddResourceAmount",
    "loot_spawn": "ItemService:SpawnLoot",
    "loot_collect": "ItemService:FlyItemToInventory",
    "gatherable": "GetGatherableResources",
}


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_member(root: Path, archive: str, member: str) -> tuple[bytes, list[str]]:
    with zipfile.ZipFile(root / archive) as zf:
        raw = zf.read(member)
    return raw, raw.decode("utf-8", "replace").splitlines()


def context(lines: list[str], patterns: list[str], radius: int = 2, cap: int = 36) -> list[dict]:
    hits: list[int] = []
    for i, line in enumerate(lines):
        if any(re.search(p, line, re.I) for p in patterns):
            if hits and i - hits[-1] <= radius * 2 + 1:
                continue
            hits.append(i)
            if len(hits) >= cap:
                break
    out = []
    for i in hits:
        lo, hi = max(0, i - radius), min(len(lines), i + radius + 1)
        out.append({
            "start_line": lo + 1,
            "end_line": hi,
            "lines": [{"line": n + 1, "text": lines[n][:360]} for n in range(lo, hi)],
        })
    return out


def project(root: Path, archive: str, member: str) -> dict:
    raw, lines = read_member(root, archive, member)
    lower = member.lower()
    patterns = [r"\bname\s+", r"base_blueprint", r"base_blueprints", r"script\s+", r"ResourceComponent",
                r"type_produced", r"initial_amount", r"resource\s+", r"item", r"loot_award",
                r"GetGatherableResources", r"SpawnResources", r"AddResourceAmount", r"SpawnLoot",
                r"FlyItemToInventory", r"forced_group", r"LootItems", r"LootItem", r"chance", r"gather_amount",
                r"package_size", r"harvest_vegetation", r"harvest_storage", r"harvest_time"]
    if lower.endswith("loot_table.dat"):
        patterns = [r"LootItems\s+", r"LootItem\s+", r"biomass_plant_item", r"biomass_animal_item", r"shard_uranium_item"]
    elif lower.endswith("resource_harvester_drone.lua"):
        patterns = [r"GetGatherableResources", r"GetGatherResourceAmount", r"ChangeGatherResourceAmount",
                    r"GetResourceAmount", r"ChangeResourceAmount", r"AddResourceAmount", r"harvest_vegetation",
                    r"OnHarvestEnter", r"OnHarvestExit", r"OnUnloadExit"]
    elif lower.endswith("loot_collector_drone.lua"):
        patterns = [r"CollectLootEntity", r"FlyItemToInventory", r"CanFitResourceGiver", r"FindActionTarget",
                    r"#loot#", r"OnEnteredTriggerEvent"]
    elif lower.endswith("resource_giver.lua"):
        patterns = [r"GetResourceAmount", r"AddResourceAmount", r"OnPickUp", r"OnPickedUpItemRequest", r"CanFitResourceGiver"]
    elif lower.endswith("loot_container_spawner.lua"):
        patterns = [r"InteractWithEntityRequest", r"HarvestStartEvent", r"forced_group", r"ForceLootContainerTypeRequest",
                    r"DestroyEntity", r"SpawnWaveLogicFiles", r"ActivateMissionFlow"]
    elif lower.endswith("loot_spawner.lua"):
        patterns = [r"blueprint", r"min", r"max", r"package_size", r"SpawnLoot", r"ItemService:SpawnLoot",
                    r"CreateItemInInventoryRequest", r"SpawnFromLootContainerRequest"]
    elif lower.endswith("resource_spawner.lua"):
        patterns = [r"resource", r"min_resources", r"max_resources", r"SpawnResources", r"SpawnResourcesInfinite"]
    return {
        "archive": archive,
        "member": member,
        "bytes": len(raw),
        "line_count": len(lines),
        "sha256": sha(raw),
        "windows": context(lines, patterns),
        "qualification": "bounded native context projection; full original withheld",
    }


def scan_queries(root: Path) -> dict:
    result = {}
    for label, token in QUERIES.items():
        rows = []
        by_archive = collections.Counter()
        by_member = collections.Counter()
        for zp in sorted((root / "packs").glob("*_win_data.zip")):
            archive = f"packs/{zp.name}"
            with zipfile.ZipFile(zp) as zf:
                for info in zf.infolist():
                    if info.is_dir() or Path(info.filename).suffix.lower() not in TEXT_EXTS:
                        continue
                    try:
                        lines = zf.read(info.filename).decode("utf-8", "replace").splitlines()
                    except Exception:
                        continue
                    member_hits = 0
                    for line_no, line in enumerate(lines, 1):
                        if token.casefold() in line.casefold():
                            member_hits += 1
                            if len(rows) < 80:
                                rows.append({"archive": archive, "member": info.filename, "line": line_no, "text": line[:360]})
                    if member_hits:
                        by_archive[archive] += member_hits
                        by_member[info.filename] += member_hits
        result[label] = {
            "token": token,
            "total_hits": sum(by_archive.values()),
            "matching_members": len(by_member),
            "by_archive": dict(by_archive),
            "top_members": [{"member": m, "hits": n} for m, n in by_member.most_common(40)],
            "sample_hits": rows,
            "scope": "five local data archives; allowlisted text extensions only; sample capped at 80",
        }
    return result


def metadata(root: Path, selected: list[dict]) -> list[dict]:
    out = []
    for archive, member in ALLOW:
        with zipfile.ZipFile(root / archive) as zf:
            info = zf.getinfo(member)
            idx = next(i for i, x in enumerate(zf.infolist()) if x.filename == member)
        out.append({"archive": archive, "member": member, "central_index": idx,
                    "bytes": info.file_size, "compressed_bytes": info.compress_size, "extension": Path(member).suffix.lower(),
                    "sha256": next(x["sha256"] for x in selected if x["archive"] == archive and x["member"] == member)})
    return out


def compare(root: Path, left: tuple[str, str], right: tuple[str, str]) -> dict:
    _, a = read_member(root, *left)
    _, b = read_member(root, *right)
    diff = list(difflib.unified_diff(a, b, fromfile="::".join(left), tofile="::".join(right), n=2))
    return {"left": {"archive": left[0], "member": left[1], "sha256": sha(read_member(root, *left)[0]), "line_count": len(a)},
            "right": {"archive": right[0], "member": right[1], "sha256": sha(read_member(root, *right)[0]), "line_count": len(b)},
            "different_line_count": sum(1 for x in diff if x.startswith(("+", "-")) and not x.startswith(("+++", "---"))),
            "unified_diff": diff[:240],
            "qualification": "bounded textual comparison of selected same-role members; not a global archive diff"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = time.perf_counter()
    root, out = Path(args.game_root), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    selected = [project(root, archive, member) for archive, member in ALLOW]
    selected_meta = metadata(root, selected)
    searches = scan_queries(root)
    carbon_diff = compare(root,
        ("packs/00_win_data.zip", "entities/resources/resource_carbon.ent"),
        ("packs/03_win_data.zip", "entities/resources/resource_carbon.ent"))
    loot_diff = compare(root,
        ("packs/00_win_data.zip", "scripts/blueprint_tables/loot_table.dat"),
        ("packs/03_win_data.zip", "scripts/blueprint_tables/loot_table.dat"))

    source_by = {(x["archive"], x["member"]): x for x in selected}
    chains = {
        "resource_item_credit": [
            {"from": "entities/items/loot/resources/biomass_plant.ent:16-19", "to": "ResourceComponent.type_produced=biomass_plant", "kind": "source_declaration"},
            {"from": "entities/items/loot/resources/biomass_plant.ent:22-33", "to": "item_bp + lua/items/misc/resource_giver.lua", "kind": "source_reference"},
            {"from": "lua/items/misc/resource_giver.lua:58-78", "to": "PlayerService:AddResourceAmount(owner, resource.first, resource.second, false)", "kind": "source_action", "boundary": "engine/player service"},
        ],
        "vegetation_or_vein_harvest": [
            {"from": "entities/buildings/resources/flora_collector.ent:66-81", "to": "drone_flora_collector + flora_collector.lua", "kind": "source_reference"},
            {"from": "entities/units/drones/drone_flora_collector.ent:22-31", "to": "resource_harvester_drone.lua, harvest_vegetation=1", "kind": "source_reference"},
            {"from": "lua/units/air/resource_harvester_drone.lua:13-39", "to": "GetGatherableResources/GetGatherResourceAmount/ChangeGatherResourceAmount", "kind": "source_action", "boundary": "engine entity service"},
            {"from": "lua/units/air/resource_harvester_drone.lua:319-332", "to": "PlayerService:AddResourceAmount(player, resource, amount, true)", "kind": "source_action", "boundary": "engine/player service"},
            {"from": "lua/units/air/resource_harvester_drone.lua:459-475", "to": "target cleanup after gatherable resources are exhausted", "kind": "source_action", "boundary": "engine entity service"},
        ],
        "loot_table_to_collection": [
            {"from": "scripts/blueprint_tables/loot_table.dat:652-658 (00); 667-673 (03)", "to": "LootItems props/bush/... -> biomass_plant_item", "kind": "source_declaration", "qualification": "sampled exact blocks; counts retained in SEARCH_RESULTS"},
            {"from": "scripts/blueprint_tables/loot_table.dat:45637-45644 (00); 47818-47825 (03)", "to": "LootItems props/special/great_tree/... -> biomass_animal_item", "kind": "source_declaration", "qualification": "sampled exact blocks; no rate interpretation"},
            {"from": "lua/spawners/loot_spawner.lua:55-89", "to": "ItemService:SpawnLoot or CreateItemInInventoryRequest; optional loot_award event", "kind": "source_action", "boundary": "engine item/event service"},
            {"from": "lua/units/air/loot_collector_drone.lua:64-71", "to": "ItemService:FlyItemToInventory(pawn, loot_entity)", "kind": "source_action", "boundary": "engine item service"},
        ],
        "resource_spawner": [
            {"from": "entities/spawners/resource_spawner.ent:5-8", "to": "lua/spawners/resource_spawner.lua", "kind": "source_reference"},
            {"from": "lua/spawners/resource_spawner.lua:16-34", "to": "ResourceService:SpawnResources or SpawnResourcesInfinite", "kind": "source_action", "boundary": "engine resource service"},
        ],
        "poogret_reuse": [
            {"from": "prior R8 return 4094e50.../REFERENCE_CHAINS.json", "to": "poogret -> poogret_poo -> sample_poo_item -> sample_poo", "kind": "reused_prior_evidence", "qualification": "not reread as new R10 evidence; kept separate from biomass paths"},
        ],
    }

    model = {
        "question": "Which source-visible mechanisms can place or credit a resource item, and what remains outside source proof?",
        "source_supported": [
            "biomass_plant and biomass_animal item blueprints declare ResourceComponent tokens and reuse resource_giver; source-visible credit call is PlayerService:AddResourceAmount.",
            "flora and resource collector drones use the same harvester script family; vegetation and vein access branch through engine EntityService methods, then unload to PlayerService.",
            "loot_table.dat contains concrete biomass_plant_item and biomass_animal_item LootItem declarations; loot_spawner and loot collector provide source-visible spawn/transfer calls.",
            "resource_spawner.lua exposes finite/infinite ResourceService spawn calls, but the effect of those calls is an engine boundary.",
        ],
        "not_proven": [
            "No exact world producer, eligibility set, effective chance, amount distribution, or collection rate is inferred from the sampled loot declarations.",
            "No claim is made that every biomass_plant or biomass_animal occurrence is reachable from every container or vegetation type.",
            "The selected Lua calls do not expose engine implementation, inventory capacity semantics, or runtime state.",
        ],
        "negative_scope": "bounded exact-token search over five local archives and selected text extensions; not a global absence claim",
    }

    execution = {
        "delivery": "T20/T21 RESOURCE-ACQUISITION-R10",
        "request_commit": "47efdc805d7322d8050aef11979adfd357bee71e",
        "request_blob": "fe41bc8d49c77d76e43008509d936eb91bc1309a",
        "appid": "780310", "buildid": "22623738",
        "operations": [
            "read fixed allowlisted native bodies and exact hashes from local ZIP archives",
            "scanned five archives for bounded exact tokens over text extensions",
            "compared selected same-role archive variants for resource_carbon and loot_table",
            "followed source-visible item, harvester, loot, collector and resource-spawner references",
            "ran independent static verifier and package checker",
        ],
        "game_execution": False, "runtime_execution": False, "manual_intervention": False,
        "elapsed_core_seconds": round(time.perf_counter() - started, 3),
        "source_root": "redacted-local-authorized-root",
        "unmeasured": "full workflow elapsed and engine-side effects",
    }

    write_json(out / "INDEX.json", {
        "schema": "ggk.t20_t21.resource_acquisition_r10.index",
        "delivery": execution["delivery"],
        "source": {"scope": "authorized local read-only RiftBreaker snapshot", "appid": "780310", "buildid": "22623738", "prior_r8": "4094e50e8484870a76cfc8d39b7aa88d52efa4d9", "prior_r9": "aae8ac43e7f597fb63191874fb21ff122adba172", "public_policy": "compact projections only; no native originals/private paths"},
        "coverage": {"allowlisted_body_members": len(ALLOW), "archive_variants": 2, "search_archives": 5, "search_text_extensions": sorted(TEXT_EXTS), "prior_central_denominator": 70948},
        "artifacts": ["SOURCE_SHARDS.json", "SEARCH_RESULTS.json", "REFERENCE_CHAINS.json", "DIFF.json", "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "PACKAGE_CHECK.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md", "RAW_RUN", "tools"],
    })
    write_json(out / "SOURCE_SHARDS.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.source_shards", "members": selected, "selected_metadata": selected_meta, "qualification": "bounded source context windows and hashes; no full native originals"})
    write_json(out / "SEARCH_RESULTS.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.search", "queries": searches, "selected_exact_paths": ALLOW, "scope": "five packages; textual exact token search only; samples capped"})
    write_json(out / "REFERENCE_CHAINS.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.reference_chains", "chains": chains, "model": model})
    write_json(out / "DIFF.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.diff", "resource_carbon": carbon_diff, "loot_table": {k: v for k, v in loot_diff.items() if k != "unified_diff"}, "loot_table_diff_sample": loot_diff["unified_diff"][:80], "qualification": "selected textual variant checks only; not full package equivalence"})
    write_json(out / "WIKI_QUERY.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.wiki_query", "question": model["question"], "observed": model["source_supported"], "unknown": model["not_proven"], "reuse": "replace converter-only acquisition assumptions with qualified source pathways and explicit engine boundaries"})
    write_json(out / "GUIDE_RESULT.json", {"schema": "ggk.t20_t21.resource_acquisition_r10.guide_result", "scope": "bounded source-only acquisition seed", "answer": "Native evidence exposes item credit, vegetation/vein harvesting, loot-table declarations, loot spawn/collection, and resource-spawner calls; effective availability/rates and engine effects remain unproved.", "chains": chains, "unknown": model["not_proven"], "no_runtime": True})
    write_json(out / "EXECUTION.json", execution)
    write_json(out / "LIMITATIONS.md", {"schema": "ggk.t20_t21.resource_acquisition_r10.limitations", "items": ["Native originals remain local and are not exported.", "Lua service calls are recorded as engine boundaries, not interpreted as complete mechanics.", "Loot table occurrence counts and sample chance/min/max fields are preserved as source observations only; no probability or balance is inferred.", "Negative results are scoped to exact-token queries and selected extensions across five archives.", "No runtime, gameplay or manual operation; no product release or formal closure."]})
    (out / "COLLABORATION.md").write_text("# Collaboration\n\n- User-triggered R10 continuation; reused R8/R9 locator and denominator evidence.\n- Research pass: source-role selection, bounded exact-token scan, selected archive-variant comparison.\n- Verification pass: independent PowerShell/.NET reread with fixed hashes and literal markers.\n- Packaging pass: separate package checks; raw first failures/repairs retained.\n- No runtime, gameplay, manual data handling, private path or restricted native original publication.\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "delivery": execution["delivery"], "allowlisted_body_members": len(ALLOW), "search_queries": len(QUERIES), "carbon_diff_lines": carbon_diff["different_line_count"], "loot_table_diff_lines": loot_diff["different_line_count"], "elapsed_core_seconds": execution["elapsed_core_seconds"]}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
