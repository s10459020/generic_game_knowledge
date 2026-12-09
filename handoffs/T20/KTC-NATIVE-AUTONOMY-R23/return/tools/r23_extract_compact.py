import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


SELECTED = [
    "entities/buildings/resources/crystal_collector.ent",
    "entities/buildings/resources/crystal_collector_lvl_2.ent",
    "entities/buildings/resources/crystal_collector_lvl_3.ent",
    "entities/units/drones/drone_crystal_collector.ent",
    "entities/units/drones/drone_resource_collector.ent",
    "lua/buildings/drone_spawner_building.lua",
    "lua/units/air/resource_harvester_drone.lua",
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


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


def named_block(lines, token):
    pat = re.compile(r"^\s*" + re.escape(token) + r"\s*$")
    for i, line in enumerate(lines):
        if pat.match(line.strip()):
            op = next((j for j in range(i, min(len(lines), i + 3)) if "{" in lines[j]), None)
            if op is not None:
                end = brace_end(lines, op)
                return {"token": token, "startLine": i + 1, "endLine": end + 1, "sha256": sha("\n".join(lines[i:end + 1]).encode()), "lines": [{"line": n + 1, "text": lines[n]} for n in range(i, end + 1)]}
    return None


def line_window(lines, start, end):
    return {"startLine": start + 1, "endLine": end, "lines": [{"line": n + 1, "text": lines[n]} for n in range(start, end)]}


def lua_function(lines, name):
    pat = re.compile(r"^\s*function\s+" + re.escape(name) + r"\s*\(")
    start = next((i for i, line in enumerate(lines) if pat.search(line)), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^function\s+", lines[i]) or re.match(r"^return\s+", lines[i])), len(lines))
    return {"function": name, **line_window(lines, start, end)}


def project(member, text):
    lines = text.splitlines()
    if member.endswith(".ent"):
        tokens = ["BuildingDesc", "ResourceConverterDesc", "LuaDesc"] if "buildings/resources/crystal_collector" in member else ["LuaDesc"]
        blocks = [b for t in tokens if (b := named_block(lines, t))]
        header = line_window(lines, 0, min(6, len(lines)))
        return {"lineCount": len(lines), "header": header, "blocks": blocks}
    if member.endswith("drone_spawner_building.lua"):
        names = ["drone_spawner_building:FillInitialParams", "drone_spawner_building:OnLoad", "drone_spawner_building:SpawnDrones", "drone_spawner_building:OnActivate", "drone_spawner_building:OnDeactivate"]
    else:
        names = ["harvester_drone:FillInitialParams", "harvester_drone:FindResourceVeinEntity", "harvester_drone:FindActionTarget", "harvester_drone:UnloadResource", "harvester_drone:OnUnloadExecute", "harvester_drone:OnHarvestExit", "harvester_drone:OnHarvestExecute"]
    return {"lineCount": len(lines), "functions": [f for name in names if (f := lua_function(lines, name))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    archive = Path(args.game_root) / "packs/00_win_data.zip"
    selected = []
    with zipfile.ZipFile(archive) as z:
        infos = {}
        for info in z.infolist():
            if info.filename in SELECTED:
                infos.setdefault(info.filename, []).append(info)
        for member in SELECTED:
            rows = []
            for info in infos.get(member, []):
                raw = z.read(info)
                text = raw.decode("utf-8", "replace")
                rows.append({"occurrenceIndex": len(rows), "member": info.filename, "fileSize": info.file_size, "memberSha256": sha(raw), "projection": project(member, text)})
            selected.append({"member": member, "occurrenceCount": len(rows), "occurrences": rows})
    result = {"schema": "ggk.t20.ktc_native_autonomy_r23.source_extract", "archive": "packs/00_win_data.zip", "archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba", "variant": "packs/00_win_data.zip", "selectedMembers": selected, "limits": ["Relevant native blocks/functions are projected with line ranges and member fingerprints; full native originals remain local and are not published.", "Script declarations and calls are source-visible only; effective runtime behavior is not admitted."]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"members": len(selected), "allUnique": all(x["occurrenceCount"] == 1 for x in selected), "memberHashes": {x["member"]: x["occurrences"][0]["memberSha256"] if x["occurrences"] else None for x in selected}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
