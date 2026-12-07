"""T08 STATIC-01: bounded native configuration query.

This module rebuilds a small knowledge view from a local Riftbreaker data ZIP.
It intentionally reports native literals and evidence qualification only; it
does not infer effective payment or construction semantics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


CONTRACT_VERSION = "MVP-Static-0.1"

STATUS_EXIT = {
    "ok": 0,
    "unknown": 0,
    "supported": 0,
    "contradicted": 0,
    "unsupported": 2,
    "rejected": 3,
    "error": 4,
    "ambiguous": 5,
}


@dataclass
class Block:
    name: str
    start: int
    end: int | None = None
    parent: "Block | None" = None


def _error(status: str, diagnostic: str, **extra: Any) -> dict[str, Any]:
    result = {"status": status, "contract_version": CONTRACT_VERSION, "diagnostic": diagnostic}
    result.update(extra)
    return result


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _scan_blocks(lines: list[str]) -> tuple[list[Block], list[Block]]:
    """Bounded line-based grammar; fail closed on unsupported structural syntax."""
    stack: list[Block] = []
    result: list[Block] = []
    pending_name: str | None = None
    for line_no, line in enumerate(lines, 1):
        # Braces inside quoted tokens are data, not block delimiters.
        structural = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
        structural = structural.split("//", 1)[0].strip()
        braces = [char for char in structural if char in "{}"]
        if not braces:
            if structural:
                pending_name = structural
            continue
        if braces not in (["{"], ["}"], ["{", "}"]):
            raise ValueError(f"unsupported brace sequence at line {line_no}")
        if "{" in braces:
            before, after = structural.split("{", 1)
            if after.strip() not in {"", "}"}:
                raise ValueError(f"unsupported inline block content at line {line_no}")
            name = before.strip() or pending_name or "<anonymous>"
            block = Block(name=name, start=line_no, parent=stack[-1] if stack else None)
            stack.append(block)
            result.append(block)
            pending_name = None
        if "}" in braces:
            if not stack:
                raise ValueError(f"unmatched closing brace at line {line_no}")
            if "{" not in braces and structural != "}":
                raise ValueError(f"unsupported closing block syntax at line {line_no}")
            stack.pop().end = line_no
            pending_name = None
    return result, stack


def _inside(block: Block, parent: Block) -> bool:
    return block.start >= parent.start and (block.end or block.start) <= (parent.end or 10**9)


def _children(blocks: Iterable[Block], parent: Block, name: str | None = None) -> list[Block]:
    return [
        block
        for block in blocks
        if block.parent is parent and (name is None or block.name == name)
    ]


def _quoted_or_token(line: str, key: str) -> tuple[str, int] | None:
    match = re.match(rf"^\s*{re.escape(key)}\s+(.+?)\s*$", line)
    if not match:
        return None
    return match.group(1), 0


def _field_lines(lines: list[str], start: int, end: int, key: str) -> list[dict[str, Any]]:
    result = []
    pattern = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$")
    for number in range(start, min(end, len(lines)) + 1):
        match = pattern.match(lines[number - 1])
        if match:
            result.append({"line": number, "native_key": key, "native_token": match.group(1)})
    return result


def _resource_lines(lines: list[str], block: Block, blocks: list[Block]) -> tuple[list[dict[str, Any]], list[Block]]:
    result = []
    nested = [child for child in blocks if child.parent is block]
    pattern = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s+(\"[^\"]*\"|\S+)\s*$")
    for number in range(block.start + 1, min(block.end or block.start, len(lines))):
        if any(child.start <= number <= (child.end or child.start) for child in nested):
            continue
        match = pattern.match(lines[number - 1])
        if match and match.group(1) not in {"name", "building_time"}:
            result.append(
                {
                    "line": number,
                    "native_key": match.group(1),
                    "native_token": match.group(2),
                }
            )
    return result, nested


def _first_field(lines: list[str], block: Block, key: str) -> dict[str, Any] | None:
    found = _field_lines(lines, block.start + 1, block.end or block.start, key)
    return found[0] if found else None


def _direct_fields(lines: list[str], block: Block, key: str, blocks: list[Block]) -> list[dict[str, Any]]:
    return [item for item in _field_lines(lines, block.start + 1, block.end or block.start, key)
            if not any(child.parent is block and child.start <= item["line"] <= (child.end or child.start)
                       for child in blocks)]


def _single_field(
    lines: list[str],
    block: Block,
    key: str,
    blocks: list[Block] | None = None,
) -> dict[str, Any] | None | dict[str, Any]:
    found = (_direct_fields(lines, block, key, blocks) if blocks is not None
             else _field_lines(lines, block.start + 1, block.end or block.start, key))
    if len(found) > 1:
        return _error(
            "ambiguous",
            "multiple values found for a single-valued native field",
            native_key=key,
            candidates=found,
        )
    return found[0] if found else None


def _member_candidates(infos: list[zipfile.ZipInfo], object_name: str | None, member: str | None) -> list[tuple[int, zipfile.ZipInfo]]:
    result = []
    for index, info in enumerate(infos):
        if member is not None:
            match = info.filename == member
        else:
            match = (
                bool(object_name)
                and info.filename.startswith("entities/buildings/")
                and info.filename.endswith("/" + object_name + ".ent")
            )
        if match:
            result.append((index, info))
    return result


def _select_member(
    infos: list[zipfile.ZipInfo],
    object_name: str | None,
    member: str | None,
    occurrence: int | None,
) -> tuple[int, zipfile.ZipInfo, int] | dict[str, Any]:
    if occurrence is not None and (type(occurrence) is not int or occurrence < 1):
        return _error("error", "occurrence must be a positive 1-based integer", requested_occurrence=occurrence)
    candidates = _member_candidates(infos, object_name, member)
    if not candidates:
        return _error("error", "no matching native member", object_name=object_name, member=member)
    paths = {info.filename for _, info in candidates}
    if len(paths) > 1:
        return _error(
            "ambiguous", "multiple native member paths; provide an explicit member locator",
            object_name=object_name,
            candidates=[{"central_index_0": i, "member": info.filename} for i, info in candidates],
        )
    if occurrence is None and len(candidates) != 1:
        return _error(
            "ambiguous",
            "multiple matching native members; provide an explicit occurrence",
            object_name=object_name,
            member=member,
            matching_occurrences=len(candidates),
            candidates=[{"central_index_0": i, "member": info.filename} for i, info in candidates],
        )
    selected_occurrence = occurrence if occurrence is not None else 1
    if selected_occurrence < 1 or selected_occurrence > len(candidates):
        return _error(
            "error",
            "requested occurrence is not present",
            requested_occurrence=selected_occurrence,
            matching_occurrences=len(candidates),
        )
    index, info = candidates[selected_occurrence - 1]
    return index, info, selected_occurrence


def _parse_native(data: bytes, archive: str, member: str, occurrence: int, central_index: int) -> dict[str, Any]:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        return _error("error", f"native member is not UTF-8: {exc}")
    lines = text.splitlines()
    try:
        blocks, unclosed = _scan_blocks(lines)
    except ValueError as exc:
        return _error("error", f"native structure is malformed or unsupported: {exc}")
    if unclosed:
        return _error(
            "error",
            "native structure is incomplete; one or more blocks are unclosed",
            unclosed_blocks=[{"name": block.name, "line_start": block.start} for block in unclosed],
        )
    roots = [block for block in blocks if block.name == "EntityBlueprint" and block.parent is None]
    building_descs = [block for block in blocks if block.name == "BuildingDesc"]
    if len(building_descs) != 1:
        return _error("error", "expected one BuildingDesc block")
    building_desc = building_descs[0]
    owning_roots = [root for root in roots if building_desc.parent is root]
    if len(owning_roots) != 1:
        return _error(
            "ambiguous" if owning_roots else "error",
            "BuildingDesc does not identify one owning EntityBlueprint root",
            root_count=len(roots),
            owning_root_count=len(owning_roots),
        )
    root = owning_roots[0]
    identity_name = _single_field(lines, root, "name", blocks)
    desc_name = _single_field(lines, building_desc, "name", blocks)
    blueprint = _single_field(lines, building_desc, "bp", blocks)
    category = _single_field(lines, building_desc, "category", blocks)
    for field_value in (identity_name, desc_name, blueprint, category):
        if isinstance(field_value, dict) and field_value.get("status") in {"ambiguous", "error"}:
            return field_value
    for key, field_value in (("outer name", identity_name), ("BuildingDesc/name", desc_name)):
        if not field_value or not field_value.get("native_token", "").strip().strip('"'):
            return _error("error", "required native identity is missing", native_key=key)
    requirements = _direct_fields(lines, building_desc, "require", blocks)
    costs = _children(blocks, building_desc, "costs")
    if len(costs) != 1:
        return _error("error", "expected one costs block", block_count=len(costs))
    cost_parent = costs[0]
    cost_entries = _children(blocks, cost_parent, "BuildingCostInfo")
    config_entries = []
    for config_entry in cost_entries:
        name = _single_field(lines, config_entry, "name", blocks)
        if isinstance(name, dict) and name.get("status") in {"ambiguous", "error"}:
            return name
        if name and name["native_token"].strip().strip('"') == "default":
            config_entries.append(config_entry)
    if len(config_entries) == 0:
        return _error("error", "requested native configuration was not found", configuration="default")
    if len(config_entries) > 1:
        return _error("ambiguous", "multiple native default configurations were found", configuration="default")
    config_entry = config_entries[0]
    time_field = _single_field(lines, config_entry, "building_time", blocks)
    if isinstance(time_field, dict) and time_field.get("status") in {"ambiguous", "error"}:
        return time_field
    building_costs = _children(blocks, config_entry, "building_cost")
    if len(building_costs) != 1:
        return _error("error", "expected one building_cost block", block_count=len(building_costs))
    resource_block = building_costs[0]
    resources, nested_resource_blocks = _resource_lines(lines, resource_block, blocks)
    resource_names = {item["native_key"] for item in resources}
    queries = {}
    for field in sorted(resource_names | {"steel"}):
        observed = [item for item in resources if item["native_key"] == field]
        queries[field] = {
            "status": "observed" if observed else "unobserved",
            "entries": observed,
        }
    script_blocks = _children(blocks, root, "LuaDesc")
    references = []
    for script_block in script_blocks:
        references.extend(_direct_fields(lines, script_block, "script", blocks))
        for item in references:
            item["container"] = "LuaDesc"
    result = {
        "status": "ok",
        "contract_version": CONTRACT_VERSION,
        "scope": "selected native member and default configuration only",
        "evidence_qualification": {
            "observation": "direct_native_read",
            "structure": "bounded_parse",
            "independent_verification": "not_performed_by_query",
            "effective_semantics": "unknown",
            "unit_and_game_type": "unknown",
            "coverage": "partial",
        },
        "source": {
            "archive": archive,
            "member": member,
            "occurrence": occurrence,
            "central_index_0": central_index,
            "bytes": len(data),
            "sha256": _sha256(data),
            "encoding": "utf-8",
        },
        "identity": {
            "outer_path_native": identity_name,
            "object_name_native": desc_name,
            "blueprint_native": blueprint,
            "category_native": category,
            "block": {"name": "BuildingDesc", "line_start": building_desc.start, "line_end": building_desc.end},
        },
        "configuration": {
            "name": "default",
            "parent_path": ["BuildingDesc", "costs", "BuildingCostInfo", "building_cost"],
            "block": {"line_start": cost_parent.start, "line_end": cost_parent.end},
            "entry_block": {"line_start": config_entry.start, "line_end": config_entry.end},
            "building_cost_block": {"line_start": resource_block.start, "line_end": resource_block.end},
            "building_time": time_field or {"status": "unobserved"},
            "resources": resources,
            "field_status": queries,
            "unparsed_nested_blocks": [
                {"name": block.name, "line_start": block.start, "line_end": block.end}
                for block in nested_resource_blocks
            ],
        },
        "qualifications": requirements,
        "references": references,
        "unknowns": [
            "native tokens are not assigned units or effective runtime meaning",
            "effective payment and construction behavior are not established by this static slice",
        ],
    }
    if nested_resource_blocks:
        result["unknowns"].append(
            "nested blocks inside building_cost are retained as unparsed and are not counted as direct resources"
        )
    return result


def _manifest_info(game_root: Path) -> tuple[dict[str, str] | None, dict[str, Any] | None]:
    manifest = game_root.parent.parent / "appmanifest_780310.acf"
    if not manifest.is_file():
        return None, _error("error", "AppID manifest not found")
    raw = manifest.read_bytes()
    text = raw.decode("utf-8", "replace")
    appid = re.search(r'"appid"\s+"([0-9]+)"', text)
    buildid = re.search(r'"buildid"\s+"([0-9]+)"', text)
    if not appid or not buildid:
        return None, _error("error", "AppID manifest lacks appid or buildid")
    return {"appid": appid.group(1), "buildid": buildid.group(1), "sha256": _sha256(raw)}, None


def query_source(
    game_root: str | os.PathLike[str],
    *,
    archive: str = "00_win_data.zip",
    object_name: str | None = None,
    member: str | None = None,
    occurrence: int | None = None,
    configuration: str = "default",
    mode: str = "native",
    expected_appid: str | None = None,
    expected_buildid: str | None = None,
    expected_manifest_sha256: str | None = None,
    verify_version: bool = True,
) -> dict[str, Any]:
    if mode not in {"native", "effective"}:
        return _error("unsupported", "supported modes are native and effective", mode=mode)
    if configuration != "default":
        return _error("unsupported", "only the native default configuration is supported", configuration=configuration)
    root = Path(game_root)
    if not archive or "/" in archive or "\\" in archive or not archive.endswith(".zip"):
        return _error("rejected", "archive must be a ZIP basename inside packs")
    manifest_info = None
    if verify_version:
        manifest_info, failure = _manifest_info(root)
        if failure:
            return failure
        if expected_appid and manifest_info["appid"] != expected_appid:
            return _error("rejected", "AppID does not match requested source revision", expected_appid=expected_appid, actual_appid=manifest_info["appid"])
        if expected_buildid and manifest_info["buildid"] != expected_buildid:
            return _error("rejected", "BuildID does not match requested source revision", expected_buildid=expected_buildid, actual_buildid=manifest_info["buildid"])
        if expected_manifest_sha256 and manifest_info["sha256"] != expected_manifest_sha256:
            return _error("rejected", "manifest fingerprint does not match requested source revision")
    archive_path = root / "packs" / archive
    try:
        if archive_path.resolve().parent != (root / "packs").resolve():
            return _error("rejected", "archive is outside the selected packs directory")
        with zipfile.ZipFile(archive_path) as source:
            selected = _select_member(source.infolist(), object_name, member, occurrence)
            if isinstance(selected, dict):
                return selected
            central_index, info, selected_occurrence = selected
            data = source.read(info)
    except (OSError, zipfile.BadZipFile, KeyError) as exc:
        return _error("error", f"source archive could not be read: {exc}", archive=archive)
    result = _parse_native(data, archive, info.filename, selected_occurrence, central_index)
    if result.get("status") != "ok":
        return result
    result["query"] = {
        "object_name": object_name,
        "member": member,
        "configuration": configuration,
        "mode": mode,
    }
    if object_name:
        native_name = result["identity"]["object_name_native"]["native_token"].strip().strip('"')
        if native_name != object_name:
            return _error(
                "error",
                "requested object does not match BuildingDesc/name",
                requested_object_name=object_name,
                actual_object_name=native_name,
            )
    result["source_revision"] = manifest_info
    result["service_version"] = SERVICE_VERSION
    result["evidence_qualification"]["version"] = (
        "manifest_read_and_requested_fields_checked" if manifest_info else "not_verified"
    )
    if mode == "effective":
        return {
            "status": "unknown",
            "service_version": SERVICE_VERSION,
            "contract_version": CONTRACT_VERSION,
            "evidence_qualification": result["evidence_qualification"],
            "query": result["query"],
            "source": result["source"],
            "source_revision": result.get("source_revision"),
            "identity": result["identity"],
            "scope": "selected native member and default configuration only",
            "diagnostic": "effective payment or construction values are not established by native static evidence",
            "unknowns": result["unknowns"],
        }
    return result


from decimal import Decimal, InvalidOperation


SERVICE_VERSION = "FACT-02-0.2-R1"
FACT_FIELDS = ("carbonium", "steel", "building_time", "require")


def _fact_error(status: str, diagnostic: str, **extra: Any) -> dict[str, Any]:
    result = _error(status, diagnostic, **extra)
    result["service_version"] = SERVICE_VERSION
    return result


def _field_observation(result: dict[str, Any], field: str) -> tuple[str, dict[str, Any] | None]:
    """Return a bounded observation without turning absence into zero."""
    if field == "require":
        entries = result.get("qualifications", [])
        if len(entries) > 1:
            return "ambiguous", None
        return ("observed", entries[0]) if entries else ("unobserved", None)
    if field == "building_time":
        entry = result.get("configuration", {}).get("building_time")
        if not entry or entry.get("status") == "unobserved":
            return "unobserved", None
        return "observed", entry
    if field not in FACT_FIELDS:
        raise ValueError(f"unsupported FACT-02 field: {field}")
    entries = result.get("configuration", {}).get("field_status", {}).get(field, {}).get("entries", [])
    if len(entries) > 1:
        return "ambiguous", None
    return ("observed", entries[0]) if entries else ("unobserved", None)


def _native_token(entry: dict[str, Any] | None) -> str | None:
    if not entry or not isinstance(entry.get("native_token"), str):
        return None
    return entry["native_token"]


def _decimal_token(token: str) -> Decimal | None:
    raw = token.strip()
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        raw = raw[1:-1]
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", raw):
        return None
    try:
        return Decimal(raw)
    except InvalidOperation:
        return None


def _compare_native_tokens(left: str, right: str) -> dict[str, Any]:
    left_decimal = _decimal_token(left)
    right_decimal = _decimal_token(right)
    if (left_decimal is None) != (right_decimal is None):
        return {
            "status": "unknown",
            "diagnostic": "native tokens have incompatible numeric/text forms",
            "left_native_token": left,
            "right_native_token": right,
        }
    if left_decimal is not None and right_decimal is not None:
        relation = (left_decimal > right_decimal) - (left_decimal < right_decimal)
        return {
            "status": "equal" if relation == 0 else ("greater" if relation > 0 else "less"),
            "comparison_kind": "exact_decimal_token",
            "left_native_token": left,
            "right_native_token": right,
        }
    return {
        "status": "equal" if left == right else "different",
        "comparison_kind": "exact_native_text",
        "left_native_token": left,
        "right_native_token": right,
    }


def _source_revision_or_none(result: dict[str, Any]) -> dict[str, Any] | None:
    revision = result.get("source_revision")
    return revision if isinstance(revision, dict) else None


def _query_fact(
    game_root: str | os.PathLike[str],
    *,
    archive: str,
    object_name: str | None,
    member: str | None,
    occurrence: int | None,
    configuration: str,
    mode: str,
    expected_appid: str | None,
    expected_buildid: str | None,
    expected_manifest_sha256: str | None,
) -> dict[str, Any]:
    return query_source(
        game_root,
        archive=archive,
        object_name=object_name,
        member=member,
        occurrence=occurrence,
        configuration=configuration,
        mode=mode,
        expected_appid=expected_appid,
        expected_buildid=expected_buildid,
        expected_manifest_sha256=expected_manifest_sha256,
    )


_SELECTOR_KEYS = {"archive", "object_name", "member", "occurrence", "configuration", "mode", "source_revision"}

def _validate_fact_selector(side):
    if not isinstance(side, dict):
        return _fact_error("rejected", "selector must be an object")
    name, member = side.get("object_name"), side.get("member")
    if (name is None) == (member is None):
        return _fact_error("rejected", "choose exactly one object or member locator")
    if name is not None and (not isinstance(name, str) or not name or "/" in name or "\\" in name):
        return _fact_error("rejected", "invalid object locator")
    if member is not None and (not isinstance(member, str) or not member.startswith("entities/buildings/") or not member.endswith(".ent") or ".." in member.split("/") or "\\" in member):
        return _fact_error("rejected", "invalid native building member locator")
    archive = side.get("archive", "00_win_data.zip")
    if not isinstance(archive, str) or not archive.endswith(".zip") or "/" in archive or "\\" in archive:
        return _fact_error("rejected", "invalid archive locator")
    occurrence = side.get("occurrence")
    if occurrence is not None and (type(occurrence) is not int or occurrence < 1):
        return _fact_error("rejected", "invalid occurrence")
    if side.get("configuration", "default") != "default":
        return _fact_error("rejected", "unsupported configuration")
    if side.get("mode", "native") not in ("native", "effective"):
        return _fact_error("rejected", "unsupported mode")
    return None

def _merge_revision(request, constraints):
    keys = ("appid", "buildid", "manifest_sha256")
    if request is None:
        request = {}
    if not isinstance(request, dict) or set(request) - set(keys):
        return None, _fact_error("rejected", "invalid source revision")
    merged = {}
    for key in keys:
        requested, fixed = request.get(key), constraints.get(key)
        if any(value is not None and (not isinstance(value, str) or not value) for value in (requested, fixed)):
            return None, _fact_error("rejected", "invalid source revision value", field=key)
        if requested is not None and fixed is not None and requested != fixed:
            return None, _fact_error("rejected", "source revision conflicts with fixed constraint", field=key)
        merged[key] = requested if requested is not None else fixed
    return merged, None

def compare_sources(
    game_root: str | os.PathLike[str],
    *,
    left: dict[str, Any],
    right: dict[str, Any],
    fields: Iterable[str] = FACT_FIELDS,
    expected_appid: str | None = None,
    expected_buildid: str | None = None,
    expected_manifest_sha256: str | None = None,
) -> dict[str, Any]:
    """Compare two native observations only when their source context matches."""
    if isinstance(fields, (str, bytes)):
        return _fact_error("rejected", "fields must be a collection of native field names")
    try:
        selected_fields = list(fields)
    except TypeError:
        return _fact_error("rejected", "fields must be iterable")
    invalid = [field for field in selected_fields if not isinstance(field, str) or field not in FACT_FIELDS]
    if invalid:
        return _fact_error("rejected", "unsupported comparison field", fields=invalid)
    if not selected_fields:
        return _fact_error("rejected", "at least one comparison field is required")
    constraints = {"appid": expected_appid, "buildid": expected_buildid, "manifest_sha256": expected_manifest_sha256}
    normalized = []
    for side in (left, right):
        problem = _validate_fact_selector(side)
        if not problem and set(side) - _SELECTOR_KEYS:
            problem = _fact_error("rejected", "unsupported comparison selector attributes")
        if problem:
            return problem
        merged, problem = _merge_revision(side.get("source_revision"), constraints)
        if problem:
            return problem
        normalized.append((side, merged))
        if side.get("mode", "native") == "effective":
            return _fact_error("unknown", "effective comparison is not established by static evidence")
        if side.get("configuration", "default") != "default":
            return _fact_error("rejected", "only the native default configuration is supported")
    left_revision_request = normalized[0][1]
    right_revision_request = normalized[1][1]
    common, problem = _merge_revision(right_revision_request, left_revision_request)
    if problem:
        return problem
    def observe(side):
        return _query_fact(
            game_root, archive=side.get("archive", "00_win_data.zip"),
            object_name=side.get("object_name"), member=side.get("member"),
            occurrence=side.get("occurrence"), configuration="default", mode="native",
            expected_appid=common["appid"], expected_buildid=common["buildid"],
            expected_manifest_sha256=common["manifest_sha256"],
        )
    def key(side):
        return (side.get("archive", "00_win_data.zip"), side.get("object_name"),
                side.get("member"), side.get("occurrence"))
    left_result = observe(left)
    right_result = left_result if key(left) == key(right) else observe(right)
    if left_result.get("status") != "ok":
        return _fact_error(left_result.get("status", "error"), "left source query did not produce an observation", left=left_result, right=right_result)
    if right_result.get("status") != "ok":
        return _fact_error(right_result.get("status", "error"), "right source query did not produce an observation", left=left_result, right=right_result)
    left_revision = _source_revision_or_none(left_result)
    right_revision = _source_revision_or_none(right_result)
    if not left_revision or not right_revision or left_revision != right_revision:
        return _fact_error(
            "rejected",
            "comparison requires the same source revision",
            left_source_revision=left_revision,
            right_source_revision=right_revision,
        )
    comparisons: dict[str, Any] = {}
    for field in selected_fields:
        left_state, left_entry = _field_observation(left_result, field)
        right_state, right_entry = _field_observation(right_result, field)
        evidence = {
            "left": {"state": left_state, "entry": left_entry},
            "right": {"state": right_state, "entry": right_entry},
        }
        if "ambiguous" in (left_state, right_state):
            comparisons[field] = {
                "status": "ambiguous",
                "diagnostic": "multiple native values prevent a definite comparison",
                "evidence": evidence,
            }
            continue
        if left_state != "observed" or right_state != "observed":
            comparisons[field] = {
                "status": "unknown",
                "diagnostic": "missing or unobserved native field is not treated as zero",
                "evidence": evidence,
            }
            continue
        left_token = _native_token(left_entry)
        right_token = _native_token(right_entry)
        if left_token is None or right_token is None:
            comparisons[field] = {
                "status": "unknown",
                "diagnostic": "native token is unavailable",
                "evidence": evidence,
            }
            continue
        compared = (
            {"status": "equal" if left_token == right_token else "different",
             "comparison_kind": "exact_native_text", "left_native_token": left_token,
             "right_native_token": right_token}
            if field == "require" else _compare_native_tokens(left_token, right_token)
        )
        compared["evidence"] = evidence
        comparisons[field] = compared
    field_statuses = {item["status"] for item in comparisons.values()}
    overall = "ok"
    if "ambiguous" in field_statuses:
        overall = "ambiguous"
    elif "unknown" in field_statuses:
        overall = "unknown"
    return {
        "status": "ok",
        "service_version": SERVICE_VERSION,
        "contract_version": CONTRACT_VERSION,
        "operation": "compare",
        "overall_status": overall,
        "source_revision": left_revision,
        "configuration": "default",
        "fields": comparisons,
        "left_query": left_result,
        "right_query": right_result,
        "qualifications": {
            "comparison_scope": "same game source revision, archive/member occurrence, native default configuration, and field role",
            "numeric": "exact decimal token comparison only",
            "text": "exact native token comparison only",
            "effective_semantics": "unknown",
            "missing_values": "unknown, never zero",
        },
    }


def verify_claim(
    game_root: str | os.PathLike[str],
    claim: dict[str, Any],
    *,
    expected_appid: str | None = None,
    expected_buildid: str | None = None,
    expected_manifest_sha256: str | None = None,
) -> dict[str, Any]:
    if not isinstance(claim, dict):
        return _fact_error("rejected", "claim must be a JSON object")
    problem = _validate_fact_selector(claim)
    if problem:
        return problem
    if set(claim) - (_SELECTOR_KEYS | {"field", "expected_raw_token", "native_token", "effective"}):
        return _fact_error("rejected", "unsupported claim attributes")
    mode = claim.get("mode", "native")
    if mode != "native":
        return _fact_error("rejected", "claim mode must be native or effective", claim=claim)
    configuration = claim.get("configuration", "default")
    if configuration != "default":
        return _fact_error("rejected", "only the native default configuration is supported", claim=claim)
    field = claim.get("field")
    expected = claim.get("expected_raw_token", claim.get("native_token"))
    if not isinstance(field, str) or field not in FACT_FIELDS:
        return _fact_error("rejected", "claim field is unsupported", claim=claim)
    if not isinstance(expected, str):
        return _fact_error("rejected", "claim expected_raw_token must be a string", claim=claim)
    if "effective" in claim and type(claim["effective"]) is not bool:
        return _fact_error("rejected", "effective flag must be boolean")
    if "expected_raw_token" in claim and "native_token" in claim and claim["expected_raw_token"] != claim["native_token"]:
        return _fact_error("rejected", "conflicting expected tokens")
    revision, problem = _merge_revision(claim.get("source_revision"), {
        "appid": expected_appid, "buildid": expected_buildid,
        "manifest_sha256": expected_manifest_sha256})
    if problem:
        return problem
    if mode == "effective" or claim.get("effective") is True:
        return _fact_error("unknown", "effective claim cannot be verified from native static evidence", claim=claim)
    appid, buildid, manifest_sha = (revision[k] for k in ("appid", "buildid", "manifest_sha256"))
    object_name = claim.get("object_name")
    member = claim.get("member")
    if not object_name and not member:
        return _fact_error("rejected", "claim requires object_name or member", claim=claim)
    result = _query_fact(
        game_root,
        archive=claim.get("archive", "00_win_data.zip"),
        object_name=object_name,
        member=member,
        occurrence=claim.get("occurrence"),
        configuration=configuration,
        mode="native",
        expected_appid=appid,
        expected_buildid=buildid,
        expected_manifest_sha256=manifest_sha,
    )
    if result.get("status") != "ok":
        return _fact_error(result.get("status", "error"), "claim source could not be verified", claim=claim, query=result)
    state, entry = _field_observation(result, field)
    evidence = {"state": state, "entry": entry, "query": result}
    if state == "ambiguous":
        return _fact_error("ambiguous", "multiple native values prevent claim verification", claim=claim, evidence=evidence)
    if state != "observed":
        return _fact_error("unknown", "native field is unobserved; absence is not contradiction", claim=claim, evidence=evidence)
    actual = _native_token(entry)
    if actual is None:
        return _fact_error("unknown", "native token is unavailable", evidence=evidence)
    if actual == expected:
        return {
            "status": "supported",
            "service_version": SERVICE_VERSION,
            "contract_version": CONTRACT_VERSION,
            "operation": "verify",
            "claim": claim,
            "expected_raw_token": expected,
            "observed_raw_token": actual,
            "evidence": evidence,
            "qualification": "native single-value token matched exactly; effective semantics and units remain unknown",
        }
    return {
        "status": "contradicted",
        "service_version": SERVICE_VERSION,
        "contract_version": CONTRACT_VERSION,
        "operation": "verify",
        "claim": claim,
        "expected_raw_token": expected,
        "observed_raw_token": actual,
        "evidence": evidence,
        "qualification": "native single-value token contradicted the claim; this is not an effective-runtime conclusion",
    }


def explain_fact(
    game_root: str | os.PathLike[str],
    *,
    object_name: str | None = None,
    member: str | None = None,
    archive: str = "00_win_data.zip",
    occurrence: int | None = None,
    configuration: str = "default",
    field: str = "carbonium",
    mode: str = "native",
    expected_appid: str | None = None,
    expected_buildid: str | None = None,
    expected_manifest_sha256: str | None = None,
) -> dict[str, Any]:
    problem = _validate_fact_selector({"object_name": object_name, "member": member, "archive": archive,
        "occurrence": occurrence, "configuration": configuration, "mode": mode})
    if problem:
        return problem
    if mode == "effective":
        return _fact_error("unknown", "effective explanation is not established by native static evidence")
    if mode != "native":
        return _fact_error("rejected", "explain mode must be native or effective")
    if field not in FACT_FIELDS:
        return _fact_error("rejected", "unsupported explanation field", field=field)
    result = _query_fact(
        game_root,
        archive=archive,
        object_name=object_name,
        member=member,
        occurrence=occurrence,
        configuration=configuration,
        mode="native",
        expected_appid=expected_appid,
        expected_buildid=expected_buildid,
        expected_manifest_sha256=expected_manifest_sha256,
    )
    if result.get("status") != "ok":
        return _fact_error(result.get("status", "error"), "fact source could not be explained", query=result)
    state, entry = _field_observation(result, field)
    if state == "ambiguous":
        return _fact_error("ambiguous", "multiple native values prevent a single explanation", query=result)
    if state != "observed":
        return _fact_error("unknown", "native field is unobserved; no absence or zero is inferred", query=result)
    identity = result["identity"]
    source = result["source"]
    source_revision = result.get("source_revision")
    location: dict[str, Any] = {
        "archive": source["archive"],
        "member": source["member"],
        "occurrence": source["occurrence"],
        "field": field,
        "line": entry["line"],
    }
    if field == "require":
        location["block"] = identity["block"]
        statement = "The native qualification token is preserved literally; its condition semantics are not established."
    elif field == "building_time":
        location["block"] = result["configuration"]["entry_block"]
        statement = "The native building_time token is preserved literally; its unit and runtime construction semantics are unknown."
    else:
        location["block"] = result["configuration"]["building_cost_block"]
        statement = "The native resource token is preserved literally; its effective payment semantics and unit are unknown."
    references = [
        {
            "kind": "native_reference",
            "container": ref.get("container"),
            "native_key": ref.get("native_key"),
            "native_token": ref.get("native_token"),
            "line": ref.get("line"),
            "qualification": "reference only; script effects are not executed or inferred",
        }
        for ref in result.get("references", [])
    ]
    unknowns = list(result.get("unknowns", []))
    unknowns.extend([
        "condition semantics for require are unknown",
        "time unit and effective construction timing are unknown",
        "Lua or other referenced script effects are not executed",
        "effective payment, consumption, and runtime behavior are unknown",
    ])
    return {
        "status": "ok",
        "service_version": SERVICE_VERSION,
        "contract_version": CONTRACT_VERSION,
        "operation": "explain",
        "source_revision": source_revision,
        "identity": identity,
        "configuration": result["configuration"],
        "fact": {
            "field": field,
            "native_token": entry["native_token"],
            "statement": statement,
        },
        "trace": {
            "source": source,
            "location": location,
            "qualifications": result.get("qualifications", []),
            "references": references,
        },
        "unknowns": sorted(set(unknowns)),
        "scope": "bounded native static explanation; no game execution or semantic inference",
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--operation", choices=("query", "compare", "verify", "explain"), default="query")
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--archive", default="00_win_data.zip")
    parser.add_argument("--object-name")
    parser.add_argument("--member")
    parser.add_argument("--occurrence", type=int)
    parser.add_argument("--configuration", default="default")
    parser.add_argument("--mode", default="native")
    parser.add_argument("--field", default="carbonium")
    parser.add_argument("--appid", required=True)
    parser.add_argument("--buildid", required=True)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--left-archive", default="00_win_data.zip")
    parser.add_argument("--left-object-name")
    parser.add_argument("--left-member")
    parser.add_argument("--left-occurrence", type=int)
    parser.add_argument("--right-archive", default="00_win_data.zip")
    parser.add_argument("--right-object-name")
    parser.add_argument("--right-member")
    parser.add_argument("--right-occurrence", type=int)
    parser.add_argument("--fields", default="carbonium,steel,building_time,require")
    parser.add_argument("--claim-json")
    args = parser.parse_args()
    if args.operation == "query":
        if not args.object_name and not args.member:
            result = _error("error", "one of --object-name or --member is required")
        elif args.object_name and args.member:
            result = _error("error", "choose only one of --object-name or --member")
        else:
            result = query_source(
                args.game_root,
                archive=args.archive,
                object_name=args.object_name,
                member=args.member,
                occurrence=args.occurrence,
                configuration=args.configuration,
                mode=args.mode,
                expected_appid=args.appid,
                expected_buildid=args.buildid,
                expected_manifest_sha256=args.manifest_sha256,
            )
    elif args.operation == "compare":
        left_object = args.left_object_name or (args.object_name if args.left_member is None else None)
        right_object = args.right_object_name
        if not (args.left_object_name or args.left_member) or not (args.right_object_name or args.right_member):
            result = _fact_error("rejected", "compare requires left and right object/member locators")
        else:
            result = compare_sources(
                args.game_root,
                left={
                    "archive": args.left_archive,
                    "object_name": args.left_object_name,
                    "member": args.left_member,
                    "occurrence": args.left_occurrence,
                    "configuration": args.configuration,
                    "mode": args.mode,
                },
                right={
                    "archive": args.right_archive,
                    "object_name": right_object,
                    "member": args.right_member,
                    "occurrence": args.right_occurrence,
                    "configuration": args.configuration,
                    "mode": args.mode,
                },
                fields=[field.strip() for field in args.fields.split(",") if field.strip()],
                expected_appid=args.appid,
                expected_buildid=args.buildid,
                expected_manifest_sha256=args.manifest_sha256,
            )
    elif args.operation == "verify":
        if not args.claim_json:
            result = _fact_error("rejected", "--claim-json is required for verify")
        else:
            try:
                with open(args.claim_json, encoding="utf-8") as handle:
                    claim = json.load(handle)
            except (OSError, json.JSONDecodeError) as exc:
                result = _fact_error("rejected", f"claim JSON could not be read: {exc}")
            else:
                result = verify_claim(
                    args.game_root,
                    claim,
                    expected_appid=args.appid,
                    expected_buildid=args.buildid,
                    expected_manifest_sha256=args.manifest_sha256,
                )
    else:
        if not args.object_name and not args.member:
            result = _fact_error("rejected", "explain requires object_name or member")
        else:
            result = explain_fact(
                args.game_root,
                object_name=args.object_name,
                member=args.member,
                archive=args.archive,
                occurrence=args.occurrence,
                configuration=args.configuration,
                field=args.field,
                mode=args.mode,
                expected_appid=args.appid,
                expected_buildid=args.buildid,
                expected_manifest_sha256=args.manifest_sha256,
            )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return STATUS_EXIT.get(result.get("status", "error"), 4)


if __name__ == "__main__":
    raise SystemExit(main())


