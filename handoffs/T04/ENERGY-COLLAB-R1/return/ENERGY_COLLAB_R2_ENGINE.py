"""ENERGY-COLLAB-R1 R2 bounded add-on.

Reuses the R1 Source/Analyze parser for the fixed core members and adds a
small exact-member static-reference scan. It emits locators, parent-aware
projections and qualified candidates; it never emits native bytes or runs Lua.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import zipfile
from pathlib import Path
from typing import Any

import ENERGY_COLLAB_ENGINE as R1

REVISION = R1.REVISION
EXTRA_TARGETS = {
    "P02": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent"),
    "P03": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent"),
    "BUILDING_UTILS": ("00_win_data.zip", "lua/utils/building_utils.lua"),
    "COMPRESSOR": ("00_win_data.zip", "lua/buildings/resources/compressor.lua"),
    "SWITCH": ("00_win_data.zip", "lua/misc/switch_tool.lua"),
    "RIFT_STATION": ("00_win_data.zip", "lua/buildings/main/rift_station.lua"),
    "MEGA_RIFT": ("00_win_data.zip", "lua/buildings/megastructures/mega_rift_station.lua"),
    "HEADQUARTERS": ("00_win_data.zip", "lua/buildings/main/headquarters.lua"),
    "MECH": ("00_win_data.zip", "lua/units/ground/mech.lua"),
    "ENERGY_CONNECTOR": ("00_win_data.zip", "lua/buildings/energy/energy_connector.lua"),
    "GHOST_LINE": ("00_win_data.zip", "lua/misc/ghost_building_line.lua"),
    "RIFT_STATION_03": ("03_win_data.zip", "lua/buildings/main/rift_station.lua"),
    "MEGA_RIFT_04": ("04_win_data.zip", "lua/buildings/megastructures/mega_rift_station.lua"),
}
TERMS = [
    "ResourceConverterComponent", "IsResourceSupplied", "IsBuildingPowered",
    "BuildingPoweredEvent", "BuildingPowerOffEvent", "BuildingResourceGrantedEvent",
    "BuildingResourceMissingEvent", "missing_resources", "TryDecreaseResourceByEntity",
    "GetResourceAmount", "GetResourceVeins", "ResourceService:", "energy_connector",
    "ActivateBuildingEvent", "DeactivateBuildingEvent", "DatabaseConcatenate",
    "GetBlueprint", "GetBlueprintName", "ReplaceProductionByCompressedItem",
    "ResourceConverter", "CheckAndFixBuildingConnection", "OperateBuildCosts",
]


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_exact(root: str | Path, source_id: str) -> dict[str, Any]:
    root = Path(root)
    if source_id not in EXTRA_TARGETS:
        raise ValueError({"reason": "unknown_source_id", "source_id": source_id})
    observed = R1.manifest(root)
    if observed != REVISION:
        raise ValueError({"reason": "source_revision_mismatch", "observed": observed, "expected": REVISION})
    archive, member = EXTRA_TARGETS[source_id]
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        matches = [(i, info) for i, info in enumerate(zf.infolist()) if info.filename == member]
        if len(matches) != 1:
            raise ValueError({"reason": "member_count", "source_id": source_id, "matches": len(matches)})
        index, info = matches[0]
        data = zf.read(info)
    locator = {"source_id": source_id, "archive": archive, "member": member, "occurrence": 1, "central_index_0": index, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "qualification": "direct_local_zip_member"}
    return {"locator": locator, "native_bytes": data}


def scan_lua(acquisition: dict[str, Any]) -> dict[str, Any]:
    loc = acquisition["locator"]
    lines = acquisition["native_bytes"].decode("utf-8", "replace").splitlines()
    hits = []
    for no, line in enumerate(lines, 1):
        matched = [term for term in TERMS if term.lower() in line.lower()]
        if matched:
            hits.append({"line": no, "terms": matched, "context": line.strip()})
    return {"source_id": loc["source_id"], "locator": loc, "line_count": len(lines), "hits": hits, "qualification": "bounded_static_reference_scan"}


def scan_entity(acquisition: dict[str, Any]) -> dict[str, Any]:
    wrapper = {"content": {"locator": acquisition["locator"]}, "native_bytes": acquisition["native_bytes"]}
    parsed = R1.parse_entity(wrapper)
    lines = acquisition["native_bytes"].decode("utf-8").splitlines()
    all_blocks = R1.blocks(lines)
    roots = [b for b in all_blocks if b.name == "EntityBlueprint" and b.parent is None]
    for definition, root in zip(parsed["definitions"], roots):
        definition["root_fields"] = {key: R1.fields(lines, root, key, all_blocks) for key in ("name", "base_blueprint")}
        descs = R1.children(all_blocks, root, "BuildingDesc")
        if descs and definition.get("building_desc"):
            costs = R1.children(all_blocks, descs[0], "costs")
            if costs:
                entries = R1.children(all_blocks, costs[0], "BuildingCostInfo")
                default = next((entry for entry in entries if R1.unquote((R1.first(lines, entry, "name", all_blocks) or {}).get("native_token")) == "default"), None)
                if default:
                    definition["building_desc"]["default_cost"]["entry_lines"] = [default.start, default.end]
                    definition["building_desc"]["default_cost"]["fields"]["building_time"] = R1.fields(lines, default, "building_time", all_blocks)
    return parsed


def run(root: str | Path) -> dict[str, Any]:
    core_acq, core_analysis, _, _ = R1.pipeline(root)
    extra = {source_id: read_exact(root, source_id) for source_id in EXTRA_TARGETS}
    p_variants = {source_id: scan_entity(extra[source_id]) for source_id in ("P02", "P03")}
    consumers = {source_id: scan_lua(extra[source_id]) for source_id in EXTRA_TARGETS if source_id not in {"P02", "P03"}}
    core_public = [R1.public(a) for a in core_acq]
    extra_public = [{"locator": item["locator"]} for item in extra.values()]
    core_entities = [scan_entity({"locator": a["content"]["locator"], "native_bytes": a["native_bytes"]}) for a in core_acq if a["content"]["locator"]["source_id"] in {"K00", "K03", "P00", "K02", "K03L3"}]
    observations = {
        "core_parent_hierarchy": core_entities,
        "biomass_variants": p_variants,
        "consumer_references": consumers,
    }
    candidates = [
        {"id": "R2-TRANSFER-COMPONENT", "claim": "Selected Lua observes ResourceConverterComponent fields or output metadata", "evidence": ["BUILDING_UTILS:68-75", "COMPRESSOR:20-35", "SWITCH:45-49"], "qualification": "static component/reference evidence; not proof of transfer or scheduling for K/P"},
        {"id": "R2-POWER-RESOURCE-GATE", "claim": "A selected comparative building gates work on IsResourceSupplied and IsBuildingPowered and can disable/pause", "evidence": ["RIFT_STATION:72-74", "RIFT_STATION:193-228", "MEGA_RIFT:133-140"], "qualification": "comparative consumer, not direct K/P runtime proof"},
        {"id": "R2-CONNECTOR-CANDIDATE", "claim": "energy_connector is built/found by blueprint in a bounded radius in debug graph code", "evidence": ["MECH:170-179", "ENERGY_CONNECTOR:1-13"], "qualification": "debug construction/search plus empty connector Lua; network graph semantics remain inaccessible"},
        {"id": "R2-RESOURCE-DECREASE-CANDIDATE", "claim": "TryDecreaseResourceByEntity is an observed energy-decrease API in Headquarters", "evidence": ["HEADQUARTERS:109"], "qualification": "unrelated consumer; not attributed to converter payment or K/P"},
        {"id": "R2-VARIANT-CHAIN", "claim": "P02 and P03 use base_blueprint links, buildable 0, and preserve biomass input/priority/reset while changing energy output/storage", "evidence": ["P02 lines 3-67", "P03 lines 3-67"], "qualification": "native variant projection; effective loader/selection and runtime inheritance unresolved"},
        {"id": "R2-BUILDING-CONFIG", "claim": "00/04 building consumers differ in selected CalculateBuildTime/owner and database concatenation contexts", "evidence": ["R1 BASE00/BASE04", "04 building_creator:15-25,47-61,105-112"], "qualification": "static version difference; no precedence or effective configuration claim"},
    ]
    gaps = [
        "No selected source exposes the engine implementation of ResourceConverterComponent transfer, topology, scheduling or unit conversion.",
        "IsResourceSupplied/IsBuildingPowered and missing-resource APIs are observed consumers/comparators, not K/P runtime results.",
        "energy_connector references are debug graph construction/search; connector behavior and network adjacency remain unresolved.",
        "TryDecreaseResourceByEntity is a real static energy-decrease call in Headquarters but is not evidence of converter payment.",
        "Loader selection, pack precedence, inheritance/merge and effective variant selection remain inaccessible in the bounded source.",
        "No gameplay, live observation, Lua execution, engine reverse engineering, full extraction or native payload publication.",
    ]
    source_index = {"core": core_public, "r2_extra": extra_public}
    return {"status": "pass", "contract": "GGK-ENERGY-COLLAB-R1-R2", "schema": "ENERGY-COLLAB-R2-1", "revision": REVISION, "source_index": source_index, "observations": observations, "candidates": candidates, "gaps": gaps, "operations": {"core_pipeline": "R1 Source/Analyze reused", "r2_exact_members": list(EXTRA_TARGETS), "public_bytes": False}, "id": digest({"revision": REVISION, "source_index": source_index, "observations": observations, "candidates": candidates, "gaps": gaps})}


def public(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: public(v) for k, v in value.items() if k != "native_bytes"}
    if isinstance(value, list):
        return [public(v) for v in value]
    return value


if __name__ == "__main__":
    root = os.environ.get("GGK_GAME_ROOT")
    if not root:
        raise SystemExit("GGK_GAME_ROOT is required")
    print(json.dumps(public(run(root)), ensure_ascii=False, sort_keys=True))
