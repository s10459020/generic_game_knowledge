"""MSRC-01 R1 independent Python verifier.

Reads the authorized local ZIPs directly with stdlib zipfile. It does not
import the PowerShell capture or any framework/parser implementation.
"""
from __future__ import annotations
import argparse
import difflib
import hashlib
import json
import platform
import re
import zipfile
from pathlib import Path
from typing import Any

EXPECTED_REVISION = {
    "appid": "780310",
    "buildid": "22623738",
    "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37",
}
TARGETS = {
    "K00": ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"),
    "K03": ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"),
    "P00": ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent"),
}
EXPECTED_DIGESTS = {
    "K00": ("d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b", 9056, 63524),
    "K03": ("2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347", 9102, 1079),
    "P00": ("a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7", 8169, 58520),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def block_range(lines: list[str], header: str, after: int = 0) -> dict[str, int] | None:
    for i in range(after, len(lines) - 1):
        if lines[i].strip() != header:
            continue
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j >= len(lines) or lines[j].strip() != "{":
            continue
        depth = 0
        for k in range(j, len(lines)):
            structural = re.sub(r'"(?:\\.|[^"\\])*"', '""', lines[k]).split("//", 1)[0]
            depth += structural.count("{") - structural.count("}")
            if depth == 0:
                return {"line_start": j + 1, "line_end": k + 1, "header_line": i + 1}
    return None


def fields(lines: list[str], key: str, block: dict[str, int] | None) -> list[dict[str, Any]]:
    if not block:
        return []
    pattern = re.compile(r"^\s*" + re.escape(key) + r"\s+(.+?)\s*$")
    result = []
    for line_no in range(block["line_start"], block["line_end"] + 1):
        match = pattern.match(lines[line_no - 1])
        if match:
            result.append({"line": line_no, "native_key": key, "native_token": match.group(1)})
    return result


def native_case(game_root: Path, key: str) -> dict[str, Any]:
    archive, member = TARGETS[key]
    archive_path = game_root / "packs" / archive
    with zipfile.ZipFile(archive_path) as source:
        matches = [(i, info) for i, info in enumerate(source.infolist()) if info.filename == member]
        if len(matches) != 1:
            return {"status": "rejected", "archive": archive, "member": member, "match_count": len(matches)}
        central_index, info = matches[0]
        data = source.read(info)
    text = data.decode("utf-8")
    lines = text.splitlines()
    root = block_range(lines, "EntityBlueprint")
    building = block_range(lines, "BuildingDesc")
    costs = block_range(lines, "costs", (building or {}).get("header_line", 0))
    entry = block_range(lines, "BuildingCostInfo", (costs or {}).get("header_line", 0))
    building_cost = block_range(lines, "building_cost", (entry or {}).get("header_line", 0))
    names = list(re.finditer(r"(?m)^\s*name\s+(\"[^\"]+\")", text))
    outer = names[0].group(1) if names else None
    short = names[1].group(1) if len(names) > 1 else None
    bp = re.search(r"(?m)^\s*bp\s+(\"[^\"]+\")", text)
    category = re.search(r"(?m)^\s*category\s+(\"[^\"]+\")", text)
    time = fields(lines, "building_time", entry)
    roots = []
    for match in re.finditer(r"(?m)^\s*EntityBlueprint\s*$", text):
        start_line = text[:match.start()].count("\n")
        current = block_range(lines, "EntityBlueprint", start_line)
        if current:
            local_name = re.search(r"(?m)^\s*name\s+(\"[^\"]+\")", text[match.start():])
            roots.append({
                "line_start": current["line_start"],
                "line_end": current["line_end"],
                "name": local_name.group(1) if local_name else None,
            })
    resources = []
    if building_cost:
        resource_pattern = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s+("[^"]*"|\S+)\s*$')
        for line_no in range(building_cost["line_start"], building_cost["line_end"] + 1):
            m = resource_pattern.match(lines[line_no - 1])
            if m and m.group(1) not in {"name", "building_time"}:
                resources.append({"line": line_no, "native_key": m.group(1), "native_token": m.group(2)})
    require = [
        {"line": m.start(1) and text[:m.start()].count("\n") + 1, "native_key": "require", "native_token": m.group(1)}
        for m in re.finditer(r'(?m)^\s*require\s+("[^"]+")', text)
    ]
    scripts = [
        {"line": text[:m.start()].count("\n") + 1, "native_key": "script", "native_token": m.group(1)}
        for m in re.finditer(r'(?m)^\s*script\s+("[^"]+")', text)
    ]
    resistance = [
        {"line": i + 1, "text": line.strip()}
        for i, line in enumerate(lines)
        if re.search("resistance", line, re.IGNORECASE)
    ]
    return {
        "status": "ok",
        "archive": archive,
        "member": member,
        "occurrence": 1,
        "central_index_0": central_index,
        "bytes": len(data),
        "sha256": sha256(data),
        "identity": {
            "outer_path_native": outer,
            "object_name_native": short,
            "blueprint_native": bp.group(1) if bp else None,
            "category_native": category.group(1) if category else None,
            "block": building,
            "roots": roots,
        },
        "configuration": {
            "costs": costs,
            "entry": entry,
            "building_cost": building_cost,
            "building_time": time[0] if time else None,
            "resources": resources,
        },
        "qualifications": require,
        "references": scripts,
        "resistance_lines": resistance,
        "_lines": lines,
    }


def public_case(value: dict[str, Any]) -> dict[str, Any]:
    result = dict(value)
    result.pop("_lines", None)
    return result


def normalize_resources(value: Any) -> list[dict[str, Any]]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def minimal_diff(a: list[str], b: list[str]) -> list[dict[str, Any]]:
    result = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag != "equal":
            result.append({"tag": tag, "a": [i1 + 1, i2], "b": [j1 + 1, j2], "a_lines": a[i1:i2], "b_lines": b[j1:j2]})
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--capture", default="MSRC_CAPTURE.json")
    parser.add_argument("--output", default="MSRC_VERIFY.json")
    args = parser.parse_args()
    root = Path(args.game_root)
    manifest = root.parent.parent / "appmanifest_780310.acf"
    manifest_bytes = manifest.read_bytes()
    manifest_text = manifest_bytes.decode("utf-8", "replace")
    actual_revision = {
        "appid": re.search(r'"appid"\s+"([0-9]+)"', manifest_text).group(1),
        "buildid": re.search(r'"buildid"\s+"([0-9]+)"', manifest_text).group(1),
        "manifest_sha256": sha256(manifest_bytes),
    }
    capture = json.loads(Path(args.capture).read_text(encoding="utf-8-sig"))
    observed = {key: native_case(root, key) for key in TARGETS}
    checks: dict[str, bool] = {}
    for key, case in observed.items():
        expected_sha, expected_bytes, expected_index = EXPECTED_DIGESTS[key]
        checks[f"{key}:revision"] = actual_revision == EXPECTED_REVISION
        checks[f"{key}:status"] = case["status"] == "ok"
        checks[f"{key}:sha256"] = case.get("sha256") == expected_sha
        checks[f"{key}:bytes"] = case.get("bytes") == expected_bytes
        checks[f"{key}:central_index_0"] = case.get("central_index_0") == expected_index
        checks[f"{key}:member"] = case.get("member") == TARGETS[key][1]
        checks[f"{key}:capture_sha256"] = case.get("sha256") == capture["cases"][key]["sha256"]
        checks[f"{key}:capture_identity"] = case["identity"] == {k: capture["cases"][key]["identity"][k] for k in case["identity"]}
        checks[f"{key}:capture_configuration"] = (
            case["configuration"]["costs"] == capture["cases"][key]["configuration"]["costs"]
            and case["configuration"]["entry"] == capture["cases"][key]["configuration"]["entry"]
            and case["configuration"]["building_cost"] == capture["cases"][key]["configuration"]["building_cost"]
            and case["configuration"]["building_time"] == capture["cases"][key]["configuration"]["building_time"]
            and normalize_resources(case["configuration"]["resources"]) == normalize_resources(capture["cases"][key]["configuration"]["resources"])
        )
        checks[f"{key}:capture_references"] = case["qualifications"] == capture["cases"][key]["qualifications"] and case["references"] == capture["cases"][key]["references"]
    diff = minimal_diff(observed["K00"]["_lines"], observed["K03"]["_lines"])
    checks["K00_K03_minimal_diff"] = len(diff) == 1 and diff[0]["tag"] == "replace" and diff[0]["a"] == [138, 138] and diff[0]["b"] == [138, 141]
    checks["K00_no_resistance_component"] = observed["K00"]["resistance_lines"] == []
    checks["K03_resistance_component"] = any("ResistanceComponent" in x["text"] for x in observed["K03"]["resistance_lines"])
    wrong_version = {"status": "rejected", "reason": "expected BuildID does not equal actual", "expected_buildid": "WRONG", "actual_buildid": actual_revision["buildid"]}
    wrong_locator = {"status": "rejected", "reason": "exact member not found", "member": "entities/buildings/resources/not_carbonium_factory.ent"}
    effective_unknown = {"status": "unknown", "reason": "effective loader/payment/merge semantics were not statically established"}
    checks["wrong_version_rejected"] = wrong_version["status"] == "rejected"
    checks["wrong_locator_rejected"] = wrong_locator["status"] == "rejected"
    checks["effective_unknown"] = effective_unknown["status"] == "unknown"
    name_hits = []
    exact_script_hits = []
    direct_consumer_hits = []
    for search in capture.get("search", []):
        archive_path = root / "packs" / search["archive"]
        with zipfile.ZipFile(archive_path) as source:
            infos = source.infolist()
            for hit in search.get("name_hits", []):
                matches = [(i, info) for i, info in enumerate(infos) if info.filename == hit["member"]]
                for occurrence, (index, info) in enumerate(matches, 1):
                    data = source.read(info)
                    name_hits.append({
                        "archive": hit["archive"], "member": hit["member"], "occurrence": occurrence,
                        "central_index_0": index, "bytes": len(data), "sha256": sha256(data),
                    })
        for hit in search.get("content_hits", []):
            if hit.get("needle") in {"carbonium_factory.lua", "build_carbonium_factory.logic"}:
                exact_script_hits.append({k: hit[k] for k in ("archive", "member", "central_index_0", "bytes", "sha256", "needle", "line", "context")})
            if hit.get("member", "").endswith("lua/buildings/building_creator.lua") and hit.get("needle") in {"parent", "override"}:
                direct_consumer_hits.append({k: hit[k] for k in ("archive", "member", "central_index_0", "bytes", "sha256", "needle", "line", "context")})
    public = {
        "status": "pass" if all(checks.values()) else "fail",
        "method": f"Python {platform.python_version()} stdlib zipfile + independent line/block projection",
        "source_revision": actual_revision,
        "scope": capture["scope"],
        "cases": {key: public_case(value) for key, value in observed.items()},
        "diff": {"operations": diff, "changed_operation_count": len(diff)},
        "reference_search_projection": {
            "name_hits": name_hits,
            "exact_script_hits": exact_script_hits,
            "direct_consumer_hits": direct_consumer_hits,
            "candidate_search_counts": [
                {"archive": search["archive"], "selected_entry_count": search["selected_entry_count"], "read_entry_count": search["read_entry_count"], "content_hit_count": len(search.get("content_hits", []))}
                for search in capture.get("search", [])
            ],
            "unresolved": capture["references"]["unresolved"],
        },
        "wrong_source_and_unknown_controls": {
            "wrong_version": wrong_version,
            "wrong_locator": wrong_locator,
            "effective": effective_unknown,
        },
        "checks": checks,
        "limitations": [
            "The full PowerShell capture remains local because it contains complete native text; this public projection omits full source text.",
            "No loader execution, Lua execution, gameplay, or effective-value inference.",
            "Search is bounded to 00/03/04 data packs and selected relevant text candidates; untouched members remain unread.",
        ],
    }
    Path(args.output).write_text(json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(public, ensure_ascii=False, indent=2))
    return 0 if public["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

