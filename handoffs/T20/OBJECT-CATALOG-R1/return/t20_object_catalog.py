#!/usr/bin/env python3
"""Breadth-first, read-only native object catalog for GGK T20.

Only ZIP central-directory metadata is enumerated for the broad pass.  A small
allow-listed representative set is read with a strict byte cap.  The output
contains relative locators, hashes and bounded observations, never full native
members.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import zipfile
from pathlib import Path, PurePosixPath


DATA_RE = re.compile(r"^packs/(\d+)_win_data\.zip$", re.I)
TEXT_EXTS = {".ent", ".rt", ".dat", ".lua", ".txt", ".cfg", ".json"}
REPRESENTATIVE_PATHS = [
    "entities/buildings/energy/plant_biomass_powerplant.ent",
    "entities/buildings/resources/carbonium_factory.ent",
    "entities/items/loot/resources/biomass_plant.ent",
    "entities/resources/resource_carbon.ent",
    "scripts/research/research_tree.rt",
]
MARKERS = (
    "BuildingDesc", "ResourceConverterDesc", "ResourceStorageDesc", "Research",
    "require", "award", "resource", "value", "name", "variant",
)
MAX_REP_BYTES = 2 * 1024 * 1024
MAX_CONTEXT_LINES = 14
MAX_LINE_CHARS = 240


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def json_write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def family_for(member: str) -> str:
    p = PurePosixPath(member)
    parts = p.parts
    if len(parts) >= 2 and parts[0] == "entities":
        return "/".join(parts[:2])
    if parts:
        return parts[0]
    return "<root>"


def candidate_kind(member: str) -> str | None:
    p = PurePosixPath(member)
    suffix = p.suffix.lower()
    if len(p.parts) >= 2 and p.parts[0] == "entities" and suffix == ".ent":
        return "entity-definition-candidate"
    if member.startswith("scripts/research/") and suffix in {".rt", ".lua"}:
        return "research-source-candidate"
    if member.startswith("scripts/blueprint_tables/") and suffix in TEXT_EXTS:
        return "blueprint-table-candidate"
    return None


def read_app_manifest(steam_root: Path) -> dict[str, str]:
    raw = (steam_root / "steamapps" / "appmanifest_780310.acf").read_text(encoding="utf-8", errors="replace")
    def field(name: str) -> str:
        m = re.search(r'"' + re.escape(name) + r'"\s+"([^"]+)"', raw)
        return m.group(1) if m else "unknown"
    return {"appid": field("appid"), "buildid": field("buildid"), "manifest_sha256": sha256(raw.encode("utf-8"))}


def package_anchor(game_root: Path) -> dict[str, object]:
    p = game_root / "packs" / "valid_package_list.txt"
    raw = p.read_bytes()
    lines = [x.strip().replace("\\", "/") for x in raw.decode("utf-8", errors="replace").splitlines() if x.strip()]
    return {"path": "packs/valid_package_list.txt", "sha256": sha256(raw), "bytes": len(raw), "lines": len(lines), "unique_lines": len(set(lines))}


def data_packages(game_root: Path) -> list[str]:
    rows = []
    for line in (game_root / "packs" / "valid_package_list.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        rel = line.strip().replace("\\", "/")
        if DATA_RE.match(rel) and (game_root / rel).is_file() and rel not in rows:
            rows.append(rel)
    return rows


def bounded_context(raw: bytes) -> dict[str, object]:
    text = raw.decode("utf-8", errors="replace")
    lines = text.splitlines()
    selected = []
    for number, line in enumerate(lines, 1):
        if any(marker.casefold() in line.casefold() for marker in MARKERS):
            selected.append({"line": number, "text": line[:MAX_LINE_CHARS], "truncated": len(line) > MAX_LINE_CHARS})
            if len(selected) >= MAX_CONTEXT_LINES:
                break
    return {"line_count": len(lines), "selected_lines": selected, "selection": "bounded marker lines only; not a native member export"}


def build_catalog(game_root: Path, output: Path) -> dict[str, object]:
    game_root = game_root.resolve()
    packages = data_packages(game_root)
    # GAME_ROOT is SteamRoot/steamapps/common/<game>; climb to SteamRoot.
    app = read_app_manifest(game_root.parent.parent.parent)
    anchor = package_anchor(game_root)
    all_members = 0
    candidate_count = 0
    candidate_rows: list[dict[str, object]] = []
    package_rows = []
    occurrences: dict[str, list[dict[str, object]]] = collections.defaultdict(list)
    representatives: list[dict[str, object]] = []
    rep_seen: set[tuple[str, str, int]] = set()

    for package in packages:
        archive_path = game_root / package
        with zipfile.ZipFile(archive_path) as zf:
            infos = zf.infolist()
            all_members += len(infos)
            occurrence_counter: collections.Counter[str] = collections.Counter()
            local_candidates = 0
            for index, info in enumerate(infos):
                name = info.filename.replace("\\", "/")
                occurrence_counter[name] += 1
                kind = candidate_kind(name)
                if kind is None or info.is_dir():
                    continue
                local_candidates += 1
                candidate_count += 1
                row = {
                    "archive": package,
                    "member": name,
                    "occurrence": occurrence_counter[name],
                    "central_index": index,
                    "bytes": info.file_size,
                    "compressed_bytes": info.compress_size,
                    "crc32": f"{info.CRC:08x}",
                    "family": family_for(name),
                    "kind": kind,
                    "identifier": name.rsplit(".", 1)[0],
                    "identity_qualification": "native path candidate; not runtime identity",
                }
                candidate_rows.append(row)
                occurrences[name].append({"archive": package, "occurrence": occurrence_counter[name], "central_index": index, "bytes": info.file_size})
                key = (package, name, occurrence_counter[name])
                if name in REPRESENTATIVE_PATHS and key not in rep_seen and info.file_size <= MAX_REP_BYTES:
                    with zf.open(info) as handle:
                        raw = handle.read(MAX_REP_BYTES + 1)
                    if len(raw) <= MAX_REP_BYTES:
                        representatives.append({
                            "archive": package,
                            "member": name,
                            "occurrence": occurrence_counter[name],
                            "central_index": index,
                            "bytes": len(raw),
                            "sha256": sha256(raw),
                            "family": family_for(name),
                            "context": bounded_context(raw),
                            "qualification": "bounded native declaration observation; no effective semantics inferred",
                        })
                        rep_seen.add(key)
            package_rows.append({"archive": package, "central_entries": len(infos), "candidate_entries": local_candidates, "archive_bytes": archive_path.stat().st_size})

    families = collections.Counter(row["family"] for row in candidate_rows)
    same_name = [{"member": name, "occurrences": rows} for name, rows in sorted(occurrences.items()) if len(rows) > 1]
    result = {
        "schema": "ggk.t20.object-catalog.r1",
        "delivery": "T20 OBJECT-CATALOG-R1",
        "status": "actual_native_bounded_catalog",
        "source": {
            "scope": "riftbreaker",
            "appid": app["appid"],
            "buildid": app["buildid"],
            "manifest_sha256": app["manifest_sha256"],
            "package_anchor": anchor,
            "game_root": "redacted-local-authorized-root",
            "operations": "read-only ZIP central-directory enumeration plus bounded representative reads",
        },
        "coverage": {
            "packages": package_rows,
            "data_package_count": len(packages),
            "raw_central_members": all_members,
            "candidate_entries": candidate_count,
            "distinct_candidate_identifiers": len({(x["member"], x["archive"]) for x in candidate_rows}),
            "families": dict(sorted(families.items())),
            "unsearched": "non-data packs, binary payloads and loader/runtime behavior were not semantically decoded",
            "failure_frontier": [],
        },
        "candidates": candidate_rows,
        "same_name_variants": same_name,
        "representative_observations": representatives,
        "provenance": {
            "source_policy": "T20 actual authorized local snapshot; no public native originals",
            "fixed_source_map": {"commit": "d4986086c6d3df52ecdf8a6da7389c37d50dfba6", "blob": "56cdbf3662deebd86299f9298647e2daccf54c93"},
            "historical_search_lead": {"commit": "a1df6c9b9fedf477cc2af1229bbaa6e1b2a3ad45", "blob": "6de9c4184cee14a0a7061ab9b0e88462b6aa0761"},
        },
        "limits": [
            "Candidate path and file stem are not proven gameplay object identity.",
            "Same-name rows preserve archive and occurrence; no variant merge was performed.",
            "Literal declarations do not establish units, loader selection, rates, connectivity, unlocks or runtime effects.",
            "The full native member contents remain local and are not included in the public projection.",
        ],
    }
    json_write(output, result)
    return {"packages": len(packages), "central_members": all_members, "candidate_entries": candidate_count, "families": dict(sorted(families.items())), "representatives": len(representatives), "same_name_groups": len(same_name)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("game_root")
    p.add_argument("output")
    args = p.parse_args()
    summary = build_catalog(Path(args.game_root), Path(args.output))
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

