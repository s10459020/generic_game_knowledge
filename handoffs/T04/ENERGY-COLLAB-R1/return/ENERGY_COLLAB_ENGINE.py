"""GGK ENERGY-COLLAB-R1 bounded four-domain seam.

Source reads only explicitly listed ZIP members. Analyze records native
observations and qualified candidates. Game builds a serializable view. App
operates only on that view. No native payload is emitted and no game/Lua code
is executed.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CONTRACT = "GGK-ENERGY-COLLAB-R1"
SCHEMA = "ENERGY-COLLAB-1"
REVISION = {"appid": "780310", "buildid": "22623738", "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}

TARGETS = {
    "K00": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", 63524, 9056, "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"),
    "K03": ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", 1079, 9102, "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"),
    "P00": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent", 58520, 8169, "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"),
    "K02": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_2.ent", 947, 4523, "c492480d74e769482b5480da64b1287ba9ba0269f63630e7052ead7b2e338518"),
    "K03L3": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory_lvl_3.ent", 7928, 4627, "75b3b3faf93cccd6bebe674f6199b5e84980c04eb4dd0a3c5073144053c4a289"),
    "BASE00": ("00_win_data.zip", "lua/buildings/building_base.lua", 59127, 41819, "5ed93fe4b1c037967211f0d3e031cb3b0326ced9cb07eff360380bba8a69783e"),
    "BASE04": ("04_win_data.zip", "lua/buildings/building_base.lua", 21, 41765, "041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b"),
    "K_SCRIPT": ("00_win_data.zip", "lua/buildings/resources/carbonium_factory.lua", 14584, 1662, "194c7d3150661c22064e56e4fe0891731f656a68e0635638472e6f8612376787"),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def seal(kind: str, content: Any, upstream: list[str], **extra: Any) -> dict[str, Any]:
    item = {"kind": kind, "contract": CONTRACT, "schema": SCHEMA, "revision": copy.deepcopy(REVISION), "content": content, "upstream": list(upstream), "status": "ok", "coverage": "partial", **extra}
    item["id"] = digest({k: v for k, v in item.items() if k != "id"})
    return item


@dataclass
class Block:
    name: str
    start: int
    end: int
    parent: "Block | None"


def blocks(lines: list[str]) -> list[Block]:
    stack: list[Block] = []
    result: list[Block] = []
    pending: str | None = None
    for no, raw in enumerate(lines, 1):
        structural = re.sub(r'"(?:\\.|[^"\\])*"', '""', raw).split("//", 1)[0].strip()
        if not structural:
            continue
        if structural == "}":
            if not stack:
                raise ValueError(f"unmatched close at {no}")
            stack[-1].end = no
            stack.pop()
            pending = None
        elif structural.endswith("{"):
            b = Block(structural[:-1].strip() or pending or "<anonymous>", no, 0, stack[-1] if stack else None)
            result.append(b)
            stack.append(b)
            pending = None
        elif "{" in structural or "}" in structural:
            raise ValueError(f"inline brace at {no}")
        else:
            pending = structural
    if stack:
        raise ValueError("unclosed block")
    return result


def children(all_blocks: list[Block], parent: Block, name: str | None = None) -> list[Block]:
    return [b for b in all_blocks if b.parent is parent and (name is None or b.name == name)]


def fields(lines: list[str], block: Block, key: str, all_blocks: list[Block]) -> list[dict[str, Any]]:
    direct = [b for b in all_blocks if b.parent is block]
    pattern = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$")
    out = []
    for no in range(block.start + 1, block.end):
        if any(b.start <= no <= b.end for b in direct):
            continue
        match = pattern.match(lines[no - 1])
        if match:
            out.append({"line": no, "native_key": key, "native_token": match.group(1).strip()})
    return out


def first(lines: list[str], block: Block, key: str, all_blocks: list[Block]) -> dict[str, Any] | None:
    values = fields(lines, block, key, all_blocks)
    return values[0] if values else None


def unquote(token: str | None) -> str | None:
    return token.strip().strip('"') if token else None


def manifest(root: Path) -> dict[str, str]:
    path = root.parent.parent / "appmanifest_780310.acf"
    raw = path.read_bytes()
    text = raw.decode("utf-8", "replace")
    appid = re.search(r'"appid"\s+"([0-9]+)"', text)
    buildid = re.search(r'"buildid"\s+"([0-9]+)"', text)
    if not appid or not buildid:
        raise ValueError("manifest_identity_missing")
    return {"appid": appid.group(1), "buildid": buildid.group(1), "manifest_sha256": sha(raw)}


class Source:
    @staticmethod
    def acquire(root: str | Path, source_id: str) -> dict[str, Any]:
        root = Path(root)
        observed = manifest(root)
        if observed != REVISION:
            raise ValueError({"reason": "source_revision_mismatch", "observed": observed, "expected": REVISION})
        archive, member, central, size, expected_sha = TARGETS[source_id]
        with zipfile.ZipFile(root / "packs" / archive) as zf:
            matches = [(i, info) for i, info in enumerate(zf.infolist()) if info.filename == member]
            if len(matches) != 1:
                raise ValueError(f"expected one member for {source_id}, got {len(matches)}")
            index, info = matches[0]
            data = zf.read(info)
        locator = {"source_id": source_id, "archive": archive, "member": member, "occurrence": 1, "central_index_0": index, "bytes": len(data), "sha256": sha(data), "qualification": "direct_local_zip_member"}
        if (index, len(data), sha(data)) != (central, size, expected_sha):
            raise ValueError({"reason": "fixed_fingerprint_mismatch", "locator": locator})
        item = seal("source_acquisition", {"locator": locator, "request": {"source_id": source_id, "mode": "exact_member"}}, [])
        item["native_bytes"] = data
        return item


def parse_entity(acquisition: dict[str, Any]) -> dict[str, Any]:
    loc = acquisition["content"]["locator"]
    lines = acquisition["native_bytes"].decode("utf-8").splitlines()
    all_blocks = blocks(lines)
    roots = [b for b in all_blocks if b.name == "EntityBlueprint" and b.parent is None]
    definitions = []
    for ordinal, root in enumerate(roots, 1):
        root_name = first(lines, root, "name", all_blocks)
        native_name = unquote(root_name["native_token"] if root_name else None)
        if not native_name:
            continue
        descs = children(all_blocks, root, "BuildingDesc")
        desc = descs[0] if descs else None
        converter_rows = []
        converters = children(all_blocks, root, "ResourceConverterDesc")
        if converters:
            conv = converters[0]
            for direction in ("in", "out"):
                side = children(all_blocks, conv, direction)
                if len(side) != 1:
                    continue
                for resource in children(all_blocks, side[0], "GameplayResource"):
                    resource_name = first(lines, resource, "resource", all_blocks)
                    value = first(lines, resource, "value", all_blocks)
                    if resource_name and value:
                        converter_rows.append({"direction": direction, "resource": unquote(resource_name["native_token"]), "value_token": value["native_token"], "line": {"resource": resource_name["line"], "value": value["line"]}, "block_lines": [resource.start, resource.end]})
        storage_rows = []
        for storage_desc in children(all_blocks, root, "ResourceStorageDesc"):
            for storages in children(all_blocks, storage_desc, "Storages"):
                for storage in children(all_blocks, storages, "Storage"):
                    resource = first(lines, storage, "resource", all_blocks)
                    maximum = first(lines, storage, "max", all_blocks)
                    if resource and maximum:
                        storage_rows.append({"resource": unquote(resource["native_token"]), "max_token": maximum["native_token"], "line": {"resource": resource["line"], "max": maximum["line"]}, "block_lines": [storage.start, storage.end]})
        desc_projection = None
        if desc:
            desc_projection = {"block_lines": [desc.start, desc.end], "fields": {key: fields(lines, desc, key, all_blocks) for key in ("name", "bp", "category", "base_blueprint", "buildable", "require", "resource_requirement")}}
            costs = children(all_blocks, desc, "costs")
            if costs:
                entries = children(all_blocks, costs[0], "BuildingCostInfo")
                default = next((x for x in entries if unquote((first(lines, x, "name", all_blocks) or {}).get("native_token")) == "default"), None)
                if default:
                    cost = children(all_blocks, default, "building_cost")
                    if cost:
                        desc_projection["default_cost"] = {"block_lines": [cost[0].start, cost[0].end], "fields": {key: fields(lines, cost[0], key, all_blocks) for key in ("building_time", "carbonium", "steel")}}
        scripts = []
        for lua in children(all_blocks, root, "LuaDesc"):
            scripts.extend(fields(lines, lua, "script", all_blocks))
        definitions.append({"ordinal": ordinal, "native_name": native_name, "root_lines": [root.start, root.end], "building_desc": desc_projection, "resource_converter": {"block_lines": [converters[0].start, converters[0].end], "direct_fields": {key: fields(lines, converters[0], key, all_blocks) for key in ("priority", "reset_interval")}, "rows": converter_rows} if converters else None, "resource_storage": storage_rows, "script_references": scripts})
    return {"source_id": loc["source_id"], "locator": loc, "line_count": len(lines), "definitions": definitions}


def parse_lua(acquisition: dict[str, Any]) -> dict[str, Any]:
    loc = acquisition["content"]["locator"]
    lines = acquisition["native_bytes"].decode("utf-8", "replace").splitlines()
    terms = ["BuildingPoweredEvent", "BuildingPowerOffEvent", "BuildingResourceGrantedEvent", "BuildingResourceMissingEvent", "IsBuildingPowered", "IsResourceSupplied", "ResourceConverter", "CalculateBuildTime"]
    selected = []
    for no, line in enumerate(lines, 1):
        matched = [term for term in terms if term.lower() in line.lower()]
        if matched:
            selected.append({"line": no, "terms": matched, "context": line.strip()})
    return {"source_id": loc["source_id"], "locator": loc, "line_count": len(lines), "selected": selected, "qualification": "bounded_static_consumer_scan"}


def analyze(acquisitions: list[dict[str, Any]]) -> dict[str, Any]:
    entities = [parse_entity(a) for a in acquisitions if a["content"]["locator"]["source_id"] in {"K00", "K03", "P00", "K02", "K03L3"}]
    consumers = [parse_lua(a) for a in acquisitions if a["content"]["locator"]["source_id"] in {"BASE00", "BASE04", "K_SCRIPT"}]
    definitions = {d["native_name"]: d for item in entities for d in item["definitions"] if d["building_desc"]}
    def main(name: str, source: str | None = None) -> dict[str, Any] | None:
        for item in entities:
            if source and item["source_id"] != source:
                continue
            for definition in item["definitions"]:
                if definition["native_name"] == name and definition["building_desc"]:
                    return definition
        return None
    k = main("buildings/resources/carbonium_factory", "K00")
    p = main("buildings/energy/plant_biomass_powerplant", "P00")
    observations = []
    for item in entities:
        for definition in item["definitions"]:
            if definition["resource_converter"]:
                observations.append({"source_id": item["source_id"], "native_name": definition["native_name"], "converter": definition["resource_converter"], "storage": definition["resource_storage"], "qualification": "direct_native_declaration"})
    candidates = []
    if k and p:
        krows = k["resource_converter"]["rows"]
        prows = p["resource_converter"]["rows"]
        k_in = [r for r in krows if r["direction"] == "in"]
        k_out = [r for r in krows if r["direction"] == "out"]
        p_in = [r for r in prows if r["direction"] == "in"]
        p_out = [r for r in prows if r["direction"] == "out"]
        candidates.extend([
            {"id": "C-K-CONVERSION", "claim": "K00 declares energy and carbon_vein inputs and carbonium output", "evidence": {"source_id": "K00", "inputs": k_in, "outputs": k_out}, "qualification": "native declaration; units, cycle and runtime execution unknown"},
            {"id": "C-P-CONVERSION", "claim": "P00 declares biomass_plant input and energy output", "evidence": {"source_id": "P00", "inputs": p_in, "outputs": p_out}, "qualification": "native declaration; units, cycle and runtime execution unknown"},
            {"id": "C-JOINT-TOKEN-MATCH", "claim": "P00 output token energy matches K00 input token energy", "evidence": {"producer": "P00", "consumer": "K00", "matched_resource": "energy"}, "qualification": "token compatibility candidate only; no connectivity, shared supply, activation, availability or runtime proof"},
        ])
    candidates.extend([
        {"id": "C-NET-RATE-BLOCKED", "claim": "100 minus 20 must not be reported as a valid net rate", "evidence": {"P00_output_token": "100", "K00_input_token": "20", "P00_reset_interval_token": "0.5"}, "qualification": "no native units, cycle semantics, throughput, scheduling or loss model established"},
        {"id": "C-POWER-CONSUMER", "claim": "building_base statically consumes powered/resource event names", "evidence": {"sources": [x["source_id"] for x in consumers], "selected_terms": sorted({term for x in consumers for row in x["selected"] for term in row["terms"]})}, "qualification": "event-handler/static consumer candidate; engine dispatch and state truth unavailable"},
    ])
    gaps = [
        "runtime rate units, cycle interval, throughput and priority arbitration are unresolved",
        "energy network connectivity, shared supply, buffering and distance/topology are unresolved",
        "biomass_plant and carbon_vein availability, depletion and transport are unresolved",
        "activation, power gating, resource shortage behavior and consumer scheduling are unresolved",
        "loader selection/variant precedence and effective runtime definition are unresolved",
        "no gameplay, Lua execution or engine reverse engineering was performed",
    ]
    return seal("analysis_result", {"observations": observations, "candidates": candidates, "gaps": gaps, "entities": entities, "consumers": consumers}, [a["id"] for a in acquisitions])


def public(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: public(v) for k, v in value.items() if k != "native_bytes"}
    if isinstance(value, list):
        return [public(x) for x in value]
    return value


class GameView:
    def __init__(self, analyses: list[dict[str, Any]]):
        if not analyses or any(a.get("kind") != "analysis_result" or a.get("revision") != REVISION for a in analyses):
            raise ValueError("invalid_analysis_input")
        content = {"analysis_ids": [a["id"] for a in analyses], "observations": [], "candidates": [], "gaps": [], "definitions": [], "consumers": []}
        for a in analyses:
            content["observations"].extend(copy.deepcopy(a["content"]["observations"]))
            content["candidates"].extend(copy.deepcopy(a["content"]["candidates"]))
            content["gaps"].extend(copy.deepcopy(a["content"]["gaps"]))
            content["definitions"].extend(copy.deepcopy(a["content"]["entities"]))
            content["consumers"].extend(copy.deepcopy(a["content"]["consumers"]))
        self.view = seal("game_view", content, [a["id"] for a in analyses], runtime_identity="unclaimed", semantic_authority="analysis_candidates_only")


class App:
    """GA/App operations consume a frozen Game view only."""
    def __init__(self, view: dict[str, Any]):
        if view.get("kind") != "game_view":
            raise ValueError("invalid_game_view")
        self.view = view

    def operation(self, name: str) -> dict[str, Any]:
        candidates = {x["id"]: x for x in self.view["content"]["candidates"]}
        if name == "describe_K_P":
            return {"status": "observed", "id": "APP-DESCRIBE", "content": {"candidates": [candidates["C-K-CONVERSION"], candidates["C-P-CONVERSION"]]}}
        if name == "joint_supply_candidate":
            return {"status": "candidate", "id": "APP-JOINT", "content": {"candidate": candidates["C-JOINT-TOKEN-MATCH"], "blocked_by": ["connectivity", "availability", "activation", "runtime scheduling"]}}
        if name == "net_rate":
            return {"status": "unknown", "id": "APP-NET-RATE", "content": candidates["C-NET-RATE-BLOCKED"]}
        if name == "consumer_evidence":
            return {"status": "partial", "id": "APP-CONSUMER", "content": candidates["C-POWER-CONSUMER"]}
        raise KeyError(name)


def pipeline(root: str | Path) -> tuple[list[dict[str, Any]], dict[str, Any], GameView, App]:
    acquisitions = [Source.acquire(root, source_id) for source_id in TARGETS]
    analysis = analyze(acquisitions)
    game = GameView([analysis])
    return acquisitions, analysis, game, App(game.view)


def main() -> int:
    root = os.environ.get("GGK_GAME_ROOT")
    if not root:
        raise SystemExit("GGK_GAME_ROOT is required")
    acquisitions, analysis, game, app = pipeline(root)
    result = {"source": {"revision": REVISION, "acquisitions": [public(a) for a in acquisitions]}, "analysis": public(analysis), "game": public(game.view), "app": {name: app.operation(name) for name in ("describe_K_P", "joint_supply_candidate", "net_rate", "consumer_evidence")}}
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
