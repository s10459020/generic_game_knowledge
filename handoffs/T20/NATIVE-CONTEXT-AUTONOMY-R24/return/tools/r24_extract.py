import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


ARCHIVE = "packs/00_win_data.zip"
SELECTED = [
    "entities/buildings/resources/crystal_collector.ent",
    "entities/buildings/resources/crystal_collector_lvl_2.ent",
    "entities/buildings/resources/crystal_collector_lvl_3.ent",
    "entities/units/drones/drone_crystal_collector.ent",
    "entities/units/drones/drone_base.ent",
    "lua/buildings/drone_spawner_building.lua",
    "lua/units/air/resource_harvester_drone.lua",
    "entities/units/ground/stregaros_crystal.ent",
    "entities/units/ground/stregaros_alpha.ent",
    "entities/units/ground/stregaros.ent",
    "entities/items/loot/resources/sample_crystal.ent",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def window(lines, start, end):
    start = max(1, start)
    end = min(len(lines), end)
    return {"startLine": start, "endLine": end, "lines": [{"line": i, "text": lines[i - 1]} for i in range(start, end + 1)]}


def exact_hits(lines, patterns):
    out = []
    for i, line in enumerate(lines, 1):
        if any(re.search(p, line, re.I) for p in patterns):
            out.append({"line": i, "text": line})
    return out


def lua_windows(name, lines):
    if name.endswith("drone_spawner_building.lua"):
        ranges = [("FillInitialParams", 16, 23), ("SpawnLandingSpots", 32, 42), ("OnLoad", 47, 59), ("OnBuildingEnd", 88, 91), ("SpawnDrones", 105, 125)]
    else:
        ranges = [("FindBestVegetationEntity", 46, 114), ("FindResourceVeinEntity", 116, 161), ("FillInitialParams", 163, 182), ("OnInit", 184, 190), ("FindActionTarget", 267, 297), ("OnUnloadEnter", 307, 317), ("UnloadResource", 319, 333), ("OnHarvestExecute", 434, 457), ("OnHarvestExit", 459, 475)]
    return [{"function": f, "context": window(lines, s, e)} for f, s, e in ranges if s <= len(lines)]


def entity_projection(name, raw, lines):
    return {
        "header": window(lines, 1, min(8, len(lines))),
        "selectors": exact_hits(lines, [r"\bname\s+", r"\bbase_blueprint", r"\bscript\s+", r"\bsearch_type", r"\bdrone_search_radius", r"\bdrone_attachments", r"\bdrone_per_spot", r"\bdrone_blueprint", r"\bHealthDesc", r"\bmax_health", r"\bhealth\s+", r"\bResourceComponent", r"\btype_produced"]),
    }


def exact_name_matches(zips, token):
    matches = []
    pattern = re.compile(r"^\s*name\s+[\"']?" + re.escape(token) + r"[\"']?\s*$", re.I)
    for zpath, z in zips:
        for info in z.infolist():
            if info.is_dir() or not info.filename.endswith(".ent"):
                continue
            raw = z.read(info)
            lines = raw.decode("utf-8", "replace").splitlines()
            for i, line in enumerate(lines, 1):
                if pattern.match(line.strip()):
                    matches.append({"archive": zpath.name, "member": info.filename, "line": i, "text": line, "memberSha256": sha(raw)})
    return matches


def resource_component_scan(z):
    type_matches = []
    exact = []
    blocks = 0
    for info in z.infolist():
        if info.is_dir() or not info.filename.endswith(".ent"):
            continue
        raw = z.read(info)
        lines = raw.decode("utf-8", "replace").splitlines()
        for i, line in enumerate(lines):
            if re.search(r"\bResourceComponent\b", line):
                blocks += 1
                for j in range(i + 1, min(len(lines), i + 15)):
                    if re.search(r"\btype_produced\b", lines[j], re.I):
                        m = re.search(r"type_produced\s+\"?([^\"\s]+)", lines[j], re.I)
                        value = m.group(1) if m else None
                        row = {"member": info.filename, "componentLine": i + 1, "typeLine": j + 1, "typeValue": value, "context": window(lines, i + 1, j + 1)}
                        if value and "crystal" in value.lower():
                            type_matches.append(row)
                        if value == "crystal":
                            exact.append(row)
                        break
    return {"resourceComponentBlockCount": blocks, "typeProducedContainingCrystal": type_matches, "exactTypeProducedCrystal": exact}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    archive_path = root / ARCHIVE
    archives = sorted((root / "packs").glob("*_win_data.zip"))
    zips = [(p, zipfile.ZipFile(p)) for p in archives]
    try:
        z = next(z for p, z in zips if p.name == "00_win_data.zip")
        selected = []
        for member in SELECTED:
            infos = [x for x in z.infolist() if x.filename == member]
            occurrences = []
            for idx, info in enumerate(infos, 1):
                raw = z.read(info)
                text = raw.decode("utf-8", "replace")
                lines = text.splitlines()
                if member.endswith(".lua"):
                    projection = {"lineCount": len(lines), "functions": lua_windows(member, lines), "keyLines": exact_hits(lines, [r"SpawnLandingSpots", r"SpawnAndAttachEntity", r"drone_search_radius", r"drone_attachments", r"drone_per_attachment", r"SpawnEntity", r"SetCurrentTarget", r"search_type", r"ResourceComponent", r"GridMarkerComponent", r"IsResourceUnlocked", r"GetResourceAmount", r"GetGatherableResourceAmount", r"harvest_vegetation", r"FindEntitiesByPredicateInRadius"])}
                else:
                    projection = {"lineCount": len(lines), **entity_projection(member, raw, lines)}
                occurrences.append({"occurrenceIndex": idx, "bytes": len(raw), "sha256": sha(raw), "projection": projection})
            selected.append({"member": member, "occurrenceCount": len(occurrences), "occurrences": occurrences})
        result = {
            "schema": "ggk.t20.native_context_autonomy_r24.source_extract",
            "archive": ARCHIVE,
            "archiveSha256": sha(archive_path.read_bytes()),
            "selectedMembers": selected,
            "baseReferenceResolution": {
                "directToken": "units/ground/stregaros_alpha",
                "directMatches": exact_name_matches(zips, "units/ground/stregaros_alpha"),
                "nextToken": "units/ground/stregaros_base",
                "nextMatches": exact_name_matches(zips, "units/ground/stregaros_base"),
                "limits": ["Direct name/header token resolution is recorded; no runtime inheritance is inferred."]
            },
            "resourceEligibilitySearch": resource_component_scan(z),
            "limits": [
                "Only the fixed authorized local data packs were read; full originals remain local.",
                "Lua calls, predicate fields, and data selectors are source-visible observations; engine API semantics and effective branch execution remain unknown.",
                "Absence of an exact type_produced crystal match in scanned EntityBlueprint ResourceComponent blocks is a bounded search result, not proof that no engine-side crystal classification exists."
            ]
        }
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"archiveSha256": result["archiveSha256"], "selected": len(selected), "allUnique": all(x["occurrenceCount"] == 1 for x in selected), "stregarosAlphaMatches": len(result["baseReferenceResolution"]["directMatches"]), "stregarosBaseMatches": len(result["baseReferenceResolution"]["nextMatches"]), "exactCrystalResourceTypes": len(result["resourceEligibilitySearch"]["exactTypeProducedCrystal"])}, ensure_ascii=False))
    finally:
        for _, handle in zips:
            handle.close()


if __name__ == "__main__":
    main()
