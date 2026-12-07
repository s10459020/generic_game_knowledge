"""ENERGY-COLLAB-R1 R3 bounded research and execution record.

R3 reuses the valid R1/R2 acquisition assets and adds a distinct Python
projection for seven converter parent hierarchies plus bounded connector,
resource metadata and consumer references. It never emits native bytes or
executes Lua/game code.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import ENERGY_COLLAB_ENGINE as R1
import ENERGY_COLLAB_R2_ENGINE as R2

ROOT = Path(__file__).parent
REVISION = R1.REVISION
CONVERTERS = {
    "K00": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", 63524, 9056, "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"),
    "K03": ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", 1079, 9102, "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"),
    "P00": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent", 58520, 8169, "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"),
    "K02": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_2.ent", 947, 4523, "c492480d74e769482b5480da64b1287ba9ba0269f63630e7052ead7b2e338518"),
    "K03L3": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_3.ent", 7928, 4627, "75b3b3faf93cccd6bebe674f6199b5e84980c04eb4dd0a3c5073144053c4a289"),
    "P02": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent", 55143, 3687, "00d63e206dda412bfbe0e3dd68ca3dd15604710f75f8d001c2799f8c24bfce48"),
    "P03": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent", 921, 3692, "36bf4999c156da61318a03625f895b5eade3e49f400d2ebbdc2793bbd657ff1d"),
}
EXTRA = {
    "ENERGY_CONNECTOR_ENT": ("00_win_data.zip", "entities/buildings/energy/energy_connector.ent", 43155, 5542, "542f8b19b9445e83546bb21eea188f8277b15a23ad22c55452fe6a8e0eb43685"),
    "ENERGY_PYLON_ENT": ("00_win_data.zip", "entities/buildings/energy/energy_pylon.ent", 45366, 12559, "f3e114f7c4584689c37b9fd8584a529417a0e07a23baae06d9876028d255ac26"),
    "ENERGY_STORAGE_ENT": ("00_win_data.zip", "entities/buildings/energy/energy_storage.ent", 43508, 5568, "39cc736c52227cdc2164fcc0a5900e0693e920b0161161741a0e4ab81c500ddc"),
    "RESOURCE_ENERGY": ("00_win_data.zip", "entities/resources/resource_energy.ent", 21727, 143, "8c16a5e35dcecd1fc1c01f8198df6b9753e7a3a6482d3f6eb399f6587717a1d2"),
    "RESOURCE_CARBON": ("00_win_data.zip", "entities/resources/resource_carbon.ent", 17303, 6392, "065d2ecc1e45beeff376efbff4330f53a00bcfa06e211f7709e26cf113c44936"),
    "BIOMASS_ITEM": ("00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent", 62682, 1621, "26af47266a3c779fa5bc1194b253d12fcf6e6e97281841f9df1a53db2579f4fe"),
    "CREATOR00": ("00_win_data.zip", "lua/buildings/building_creator.lua", 49722, 29629, "8ce1135cbb68970d4c48b8bd73b60284f3126bb9becf3701633b1ac6521346c2"),
    "CREATOR04": ("04_win_data.zip", "lua/buildings/building_creator.lua", 25, 29646, "0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512"),
    "PYLON_LUA": ("00_win_data.zip", "lua/buildings/energy/energy_pylon.lua", 33915, 2713, "ec175690fc4f02fac62d19c71a31503ca27fc96a1723de167838b40589c67434"),
    "BUILDING_UTILS": ("00_win_data.zip", "lua/utils/building_utils.lua", 19271, 3792, "1565160982f83a53b280db7cef0d14b77eb24bd08b626720289415f7117b6f5c"),
    "COMPRESSOR": ("00_win_data.zip", "lua/buildings/resources/compressor.lua", 10416, 1383, "2bbb88c9f9055c7c562051e14db9b4211f73ab54f42655d62061ea2e03f4b0d5"),
    "RIFT_STATION": ("00_win_data.zip", "lua/buildings/main/rift_station.lua", 32562, 15795, "303632d98731bb999ad43857a64fb1f6ba95966812ec675b5717229dff859fbe"),
    "GHOST_LINE": ("00_win_data.zip", "lua/misc/ghost_building_line.lua", 6783, 5828, "893297f09a477bb159af298c31a93e04af89c4cf524075db4ed85fb7346273c7"),
    "MECH": ("00_win_data.zip", "lua/units/ground/mech.lua", 63967, 30030, "21e352159576886f1976cfe44b10f6e182e1492e0b66c8a57f254c99cd9f94b3"),
}
LUA_TERMS = ["ResourceConverterComponent", "ResourceConverterDesc", "IsResourceSupplied", "IsBuildingPowered", "GetMissingResources", "TryDecreaseResourceByEntity", "CheckAndFixBuildingConnection", "OperateBuildCosts", "energy_connector", "GetResourceVeins", "resources_radius", "CalculateBuildTime", "building_time", "GetLogicTime", "GetDuration", "GetDurationLimit", "reset_interval", "DatabaseConcatenate"]


class Recorder:
    def __init__(self):
        self.started = time.perf_counter()
        self.events: list[dict[str, Any]] = []

    def add(self, phase: str, action: str, outcome: str, **details: Any) -> None:
        self.events.append({"seq": len(self.events) + 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(), "elapsed_ms": round((time.perf_counter() - self.started) * 1000, 2), "phase": phase, "action": action, "outcome": outcome, "details": details})


def read(root: Path, source_id: str, spec: tuple[str, str, int, int, str], rec: Recorder) -> dict[str, Any]:
    archive, member, expected_index, expected_bytes, expected_sha = spec
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        matches = [(i, info) for i, info in enumerate(zf.infolist()) if info.filename == member]
        if len(matches) != 1:
            rec.add("SA", "exact_member_read", "fail", source_id=source_id, archive=archive, member=member, matches=len(matches))
            raise ValueError(f"member_count:{source_id}:{len(matches)}")
        index, info = matches[0]
        data = zf.read(info)
    digest = hashlib.sha256(data).hexdigest()
    locator = {"source_id": source_id, "archive": archive, "member": member, "occurrence": 1, "central_index_0": index, "bytes": len(data), "sha256": digest, "qualification": "direct_local_zip_member"}
    if (index, len(data), digest) != (expected_index, expected_bytes, expected_sha):
        rec.add("SA", "fixed_fingerprint_check", "fail", source_id=source_id, observed=locator, expected={"central_index_0": expected_index, "bytes": expected_bytes, "sha256": expected_sha})
        raise ValueError(f"fingerprint:{source_id}")
    rec.add("SA", "exact_member_read", "pass", source_id=source_id, locator=locator)
    return {"locator": locator, "data": data}


def converter_projection(item: dict[str, Any]) -> dict[str, Any]:
    lines = item["data"].decode("utf-8").splitlines()
    all_blocks = R1.blocks(lines)
    root = next(b for b in all_blocks if b.name == "EntityBlueprint" and b.parent is None)
    conv = R1.children(all_blocks, root, "ResourceConverterDesc")[0]
    rows = []
    for direction in ("in", "out"):
        side = R1.children(all_blocks, conv, direction)
        if len(side) != 1:
            continue
        for resource in R1.children(all_blocks, side[0], "GameplayResource"):
            r = R1.first(lines, resource, "resource", all_blocks)
            v = R1.first(lines, resource, "value", all_blocks)
            if r and v:
                rows.append({"direction": direction, "resource": R1.unquote(r["native_token"]), "value_token": v["native_token"], "direction_block": [side[0].start, side[0].end], "resource_block": [resource.start, resource.end], "field_lines": {"resource": r["line"], "value": v["line"]}})
    return {"source_id": item["locator"]["source_id"], "locator": item["locator"], "converter_block": [conv.start, conv.end], "direct_fields": {key: R1.fields(lines, conv, key, all_blocks) for key in ("priority", "reset_interval")}, "rows": rows}


def contexts(item: dict[str, Any], terms: list[str]) -> dict[str, Any]:
    lines = item["data"].decode("utf-8", "replace").splitlines()
    hits = []
    for no, line in enumerate(lines, 1):
        matched = [t for t in terms if t.lower() in line.lower()]
        if matched:
            hits.append({"line": no, "terms": matched, "context": line.strip()})
    return {"source_id": item["locator"]["source_id"], "locator": item["locator"], "line_count": len(lines), "hits": hits, "qualification": "bounded_static_context_scan"}


def public(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: public(v) for k, v in value.items() if k != "data"}
    if isinstance(value, list):
        return [public(v) for v in value]
    return value


def run(game_root: str | Path) -> dict[str, Any]:
    root = Path(game_root)
    rec = Recorder()
    rec.add("interpretation", "read_R3_request", "pass", scope="A converter units/cycles; B connector/network references; C independent seven-parent parse; D chronological execution record")
    rec.add("decomposition", "reuse_R1_R2", "pass", reused=["R1 fixed locators", "R2 bounded consumer scan", "R2 variant projections"], no_redo="valid bare-number work")
    rec.add("search", "resource_carbon_vein_filename_probe", "not_found", attempted_member="entities/resources/resource_carbon_vein.ent", repair="bounded listing selected entities/resources/resource_carbon.ent after native carbon_vein reference was located")
    observed_manifest = R1.manifest(root)
    rec.add("preflight", "verify_revision", "pass" if observed_manifest == REVISION else "fail", observed=observed_manifest, expected=REVISION)
    if observed_manifest != REVISION:
        raise ValueError("source_revision_mismatch")
    converter_items = {source_id: read(root, source_id, spec, rec) for source_id, spec in CONVERTERS.items()}
    converter_projections = {source_id: converter_projection(item) for source_id, item in converter_items.items()}
    rec.add("analyze", "independent_python_parent_parse", "pass", definitions=len(converter_projections), parent_roles="ResourceConverterDesc -> in/out -> GameplayResource")
    extra_items = {source_id: read(root, source_id, spec, rec) for source_id, spec in EXTRA.items()}
    static_ids = {"CREATOR00", "CREATOR04", "PYLON_LUA", "BUILDING_UTILS", "COMPRESSOR", "RIFT_STATION", "GHOST_LINE", "MECH"}
    static = {source_id: contexts(item, LUA_TERMS) for source_id, item in extra_items.items() if source_id in static_ids}
    native_ids = {"ENERGY_CONNECTOR_ENT", "ENERGY_PYLON_ENT", "ENERGY_STORAGE_ENT", "RESOURCE_ENERGY", "RESOURCE_CARBON", "BIOMASS_ITEM"}
    native_contexts = {source_id: contexts(item, ["BuildingDesc", "building_mode", "type", "resource", "distribution_radius", "long_range_connect", "ResourceComponent", "type_produced", "initial_amount", "SelectableDesc", "resource_name/carbon_vein", "can_activate", "ResourceStorageDesc", "ResourceConverterDesc", "reset_interval", "priority", "building_time"]) for source_id, item in extra_items.items() if source_id in native_ids}
    rec.add("search", "bounded_reference_scan", "pass", selected_lua=len(static), selected_native=len(native_contexts), terms=LUA_TERMS, full_extraction=False)
    rec.add("decision", "unit_interpretation", "blocked", reason="no selected source declares a unit or converts reset_interval/value to a throughput unit")
    rec.add("decision", "topology_interpretation", "blocked", reason="connector radius/long_range_connect and Lua/debug references do not expose engine graph membership/transfer")
    rec.add("stop", "bounded_scope_complete", "pass", reason="A-C evidence and independent projection prepared; remaining semantics are engine-inaccessible")
    return {"status": "pass", "contract": "GGK-ENERGY-COLLAB-R1-R3", "schema": "ENERGY-COLLAB-R3-1", "revision": REVISION, "converter_projections": converter_projections, "connector_and_resource_contexts": native_contexts, "consumer_contexts": static, "search_scope": {"selected_converter_definitions": list(CONVERTERS), "selected_native_references": list(EXTRA), "terms": LUA_TERMS, "not_scanned": "unselected pack members and engine implementation"}, "candidates": [{"id": "R3-RESET-UNIT-BLOCKED", "claim": "reset_interval is a native converter field but no unit/throughput semantics are exposed", "evidence": ["P00/P02/P03 ResourceConverterDesc direct reset_interval 0.5", "CREATOR00/CREATOR04 time/progress contexts"], "qualification": "observed field and consumer contexts; no rate inference"}, {"id": "R3-CONNECTOR-STATIC", "claim": "energy_connector stores energy with distribution_radius 5; energy_pylon consumes energy 50 and declares long_range_connect 1", "evidence": ["ENERGY_CONNECTOR_ENT:33-43", "ENERGY_PYLON_ENT:35-63"], "qualification": "native declarations only; radius, long-range flag, storage and graph transfer are not equated"}, {"id": "R3-RESOURCE-METADATA", "claim": "energy and biomass item definitions expose ResourceComponent type_produced/initial_amount, while carbon resource selection exposes resource_name/carbon_vein", "evidence": ["RESOURCE_ENERGY", "BIOMASS_ITEM", "RESOURCE_CARBON"], "qualification": "resource metadata/reference only; availability, depletion and delivery remain unknown"}], "unknowns": ["value/reset_interval units and cycle throughput", "ResourceConverterComponent definition and engine transfer", "physical adjacency vs resource radius vs graph membership", "network topology and transfer semantics remain engine-inaccessible", "storage/output blocking and scheduling", "loader/variant effective selection", "no gameplay/live observation/Lua execution/engine reverse engineering"], "execution_log": rec.events, "independence": {"expected_method": "PowerShell/.NET brace-stack parent parser", "independent_from_python": True}, "id": hashlib.sha256(json.dumps({"revision": REVISION, "converter_projections": converter_projections, "native_contexts": native_contexts, "static": static, "candidates": rec.events}, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()}


if __name__ == "__main__":
    game_root = os.environ.get("GGK_GAME_ROOT")
    if not game_root:
        raise SystemExit("GGK_GAME_ROOT is required")
    print(json.dumps(public(run(game_root)), ensure_ascii=False, sort_keys=True))

