import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


ARCHIVE = "packs/00_win_data.zip"
ENTITIES = [
    "entities/buildings/resources/rare_element_mine.ent",
    "entities/buildings/resources/rare_element_mine_lvl_2.ent",
    "entities/buildings/resources/rare_element_mine_lvl_3.ent",
    "entities/buildings/resources/liquid_pump.ent",
    "entities/buildings/resources/liquid_pump_lvl_2.ent",
    "entities/buildings/resources/liquid_pump_lvl_3.ent",
    "entities/buildings/resources/liquid_compressor.ent",
    "entities/buildings/resources/liquid_compressor_lvl_2.ent",
    "entities/buildings/resources/liquid_compressor_lvl_3.ent",
    "entities/buildings/resources/liquid_decompressor.ent",
    "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
    "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
]
SCRIPTS = [
    "lua/buildings/resources/carbonium_factory.lua",
    "lua/buildings/resources/compressor.lua",
    "lua/buildings/resources/liquid_decompressor.lua",
]
SELECTED = ENTITIES + SCRIPTS


def sha(data):
    return hashlib.sha256(data).hexdigest()


def brace_end(lines, start):
    depth = 0
    quote = False
    escape = False
    for i in range(start, len(lines)):
        for c in lines[i]:
            if quote:
                if escape:
                    escape = False
                elif c == "\\":
                    escape = True
                elif c == '"':
                    quote = False
            elif c == '"':
                quote = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return i
    return len(lines) - 1


def block(lines, token):
    for i, line in enumerate(lines):
        if line.strip() == token:
            op = next((j for j in range(i, min(i + 3, len(lines))) if "{" in lines[j]), None)
            if op is not None:
                end = brace_end(lines, op)
                return {"token": token, "startLine": i + 1, "endLine": end + 1, "lines": [{"line": n + 1, "text": lines[n]} for n in range(i, end + 1)]}
    return None


def window(lines, start, radius=2):
    lo, hi = max(0, start - radius), min(len(lines), start + radius + 1)
    return {"startLine": lo + 1, "endLine": hi, "lines": [{"line": n + 1, "text": lines[n]} for n in range(lo, hi)]}


def hits(lines, patterns):
    out = []
    for i, line in enumerate(lines):
        matched = [p for p in patterns if p.lower() in line.lower()]
        if matched:
            out.append({"line": i + 1, "tokens": matched, "context": window(lines, i)})
    return out


def gameplay_resources(lines):
    out = []
    for i, line in enumerate(lines):
        if line.strip() == "GameplayResource":
            b = block(lines, "GameplayResource")
            # block() finds first block; use a local brace walk for this occurrence.
            op = next((j for j in range(i, min(i + 3, len(lines))) if "{" in lines[j]), None)
            if op is None:
                continue
            end = brace_end(lines, op)
            text = "\n".join(lines[i:end + 1])
            row = {"startLine": i + 1, "endLine": end + 1, "fields": {}, "lines": [{"line": n + 1, "text": lines[n]} for n in range(i, end + 1)]}
            for key in ["resource", "value", "family", "group", "specific_group", "attachment"]:
                m = re.search(r"\b" + re.escape(key) + r"\s+(?:string:)?\"?([^\"\s]+)", text, re.I)
                if m:
                    row["fields"][key] = m.group(1)
            out.append(row)
    return out


def projection(name, raw):
    lines = raw.decode("utf-8", "replace").splitlines()
    if name.endswith(".ent"):
        return {
            "lineCount": len(lines),
            "header": {"lines": [{"line": i + 1, "text": lines[i]} for i in range(min(8, len(lines)))]},
            "baseAndSelectors": hits(lines, ["name ", "base_blueprint", "require ", "resource_requirement", "one_vein_mode", "continous_local_production", "priority", "script ", "min_radius", "exclude_terrain_types"]),
            "buildingDesc": block(lines, "BuildingDesc"),
            "converterDesc": block(lines, "ResourceConverterDesc"),
            "storageDesc": block(lines, "ResourceStorageDesc"),
            "gameplayResources": gameplay_resources(lines),
        }
    return {
        "lineCount": len(lines),
        "functions": hits(lines, ["function ", "GetComponent", "last_ore_produced", "ReplaceProductionByCompressedItem", "GetResourceAmount", "OnItemEquippedEvent", "OnBuildingEnd"]),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    archive_path = Path(args.game_root) / ARCHIVE
    with zipfile.ZipFile(archive_path) as z:
        selected = []
        for member in SELECTED:
            infos = [x for x in z.infolist() if x.filename == member]
            occ = []
            for idx, info in enumerate(infos, 1):
                raw = z.read(info)
                occ.append({"occurrenceIndex": idx, "bytes": len(raw), "sha256": sha(raw), "projection": projection(member, raw)})
            selected.append({"member": member, "occurrenceCount": len(occ), "occurrences": occ})
    result = {
        "schema": "ggk.t20.resource_group_semantics_r25.source_extract",
        "archive": ARCHIVE,
        "archiveSha256": sha(archive_path.read_bytes()),
        "selectedMembers": selected,
        "coverage": {"selectedEntityGroups": ["rare_element_mine levels 1-3", "liquid_pump levels 1-3", "liquid_compressor levels 1-3", "liquid_decompressor levels 1-3"], "selectedScripts": SCRIPTS, "rootWideScan": False},
        "limits": ["Compact structural projections only; native originals remain local.", "Fields, grouping, and script calls are source-visible observations; ResourceConverterDesc grammar, engine selection, rates, and effective production remain unknown."]
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"archiveSha256": result["archiveSha256"], "selected": len(selected), "allUnique": all(x["occurrenceCount"] == 1 for x in selected)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
