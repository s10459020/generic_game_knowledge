import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


TOKENS = [
    "SpawnLandingSpots", "LandingSpot", "landing_spot", "landing", "attachment",
    "radius", "ResourceComponent", "GridMarkerComponent", "IsResourceUnlocked",
    "GetGatherableResourceAmount", "GetResourceAmount", "AddResourceAmount",
    "UpdateResourceStorage", "FindResourceVeinEntity", "FindActionTarget",
    "search_type", "health", "Health", "ground_unit_base", "ground_unit",
    "resource_item", "ResourceItem", "OnHarvest", "OnUnload", "GetResource",
    "resource_eligibility", "ResourceEligibility", "target_selection",
]

NAME_HINTS = ("building", "drone", "resource", "unit", "ground", "base", "landing", "spawn", "harvest", "health", "item", "target", "component")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def context(lines, i, radius=3):
    lo, hi = max(0, i - radius), min(len(lines), i + radius + 1)
    return {"startLine": lo + 1, "endLine": hi, "lines": [{"line": n + 1, "text": lines[n]} for n in range(lo, hi)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    archive = Path(args.game_root) / "packs/00_win_data.zip"
    results = []
    candidate_names = []
    scanned = 0
    with zipfile.ZipFile(archive) as z:
        infos = [x for x in z.infolist() if not x.is_dir()]
        for info in infos:
            name = info.filename
            low = name.lower()
            if low.endswith((".lua", ".ent", ".rt")) and any(h in low for h in NAME_HINTS):
                candidate_names.append(name)
        for name in sorted(set(candidate_names)):
            info = next((x for x in infos if x.filename == name), None)
            if info is None:
                continue
            raw = z.read(info)
            text = raw.decode("utf-8", "replace")
            lines = text.splitlines()
            hits = []
            for i, line in enumerate(lines):
                lowline = line.lower()
                matched = [t for t in TOKENS if t.lower() in lowline]
                if matched:
                    hits.append({"line": i + 1, "tokens": matched, "context": context(lines, i)})
            if hits:
                scanned += 1
                results.append({"member": name, "bytes": len(raw), "sha256": sha(raw), "lineCount": len(lines), "hits": hits})
    result = {
        "schema": "ggk.t20.native_context_autonomy_r24.exploration",
        "archive": "packs/00_win_data.zip",
        "archiveSha256": sha(archive.read_bytes()),
        "candidateMemberCount": len(set(candidate_names)),
        "membersWithHits": scanned,
        "tokens": TOKENS,
        "results": results,
        "limits": [
            "Name-hinted text members were scanned for bounded discovery; this is not a root-wide recovery or catalog.",
            "Hit text is source context only; engine API behavior and runtime inheritance remain unresolved."
        ]
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidateMemberCount": result["candidateMemberCount"], "membersWithHits": scanned, "archiveSha256": result["archiveSha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
