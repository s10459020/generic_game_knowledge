import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path


MAX_BYTES = 48 * 1024
FIELD_WINDOW = 300


def raw(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(value):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def add_chunk(out, chunks, chunk_id, target_id, kind, selector, record, covered, uncovered):
    obj = {
        "schema": "ggk.r29.targeted-evidence-chunk",
        "chunkId": chunk_id,
        "targetId": target_id,
        "kind": kind,
        "fieldSelector": selector,
        "record": record,
        "coveredFields": covered,
        "uncoveredFields": uncovered,
    }
    data = raw(obj)
    if len(data) > 65536:
        raise ValueError(f"targeted chunk too large: {chunk_id} {len(data)}")
    path = out / "chunks" / f"{chunk_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    chunks.append({
        "chunkId": chunk_id,
        "path": path.relative_to(out).as_posix(),
        "targetId": target_id,
        "kind": kind,
        "fieldSelector": selector,
        "bytes": len(data),
        "sha256": digest(data),
        "coveredFields": covered,
        "uncoveredFields": uncovered,
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    source_path = Path(args.input)
    source_data = source_path.read_bytes()
    source = json.loads(source_data.decode("utf-8"))
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    chunks = []
    target_ids = []
    sequence = 0

    groups = [
        ("item", source["itemAcquisition"]["windows"]),
        ("mission", source["missionRoot"]["windows"]),
    ]
    for prefix, windows in groups:
        for w_index, window in enumerate(windows, 1):
            target_id = f"{prefix}-{w_index:04d}"
            target_ids.append(target_id)
            for o_index, occurrence in enumerate(window["occurrences"], 1):
                identity = {
                    "archive": window["archive"],
                    "member": window["member"],
                    "occurrenceIndex": occurrence["occurrenceIndex"],
                    "occurrenceCount": occurrence["occurrenceCount"],
                    "bytes": occurrence["bytes"],
                    "sha256": occurrence["sha256"],
                    "selector": occurrence["selector"],
                    "targetGroup": occurrence.get("targetGroup"),
                    "lineCount": occurrence["lineCount"],
                    "literal": occurrence.get("literal"),
                    "literalLineNumbers": occurrence.get("literalLineNumbers", []),
                    "braceCounts": occurrence.get("braceCounts"),
                    "rawTextPublished": False,
                }
                sequence += 1
                add_chunk(
                    out,
                    chunks,
                    f"target-{sequence:04d}-identity",
                    target_id,
                    "identity",
                    f"occurrences[{o_index-1}].identity",
                    identity,
                    ["archive", "member", "occurrenceIndex", "occurrenceCount", "bytes", "sha256", "selector", "targetGroup", "lineCount", "literal", "literalLineNumbers", "braceCounts"],
                    ["selectorLineHits", "parentMarkers", "native original text", "semantic interpretation"],
                )
                for field, values in occurrence.get("selectorLineHits", {}).items():
                    for start in range(0, len(values), FIELD_WINDOW):
                        sequence += 1
                        add_chunk(
                            out,
                            chunks,
                            f"target-{sequence:04d}-selectors",
                            target_id,
                            "selector-lines",
                            f"occurrences[{o_index-1}].selectorLineHits.{field}[{start}:{min(start+FIELD_WINDOW, len(values))}]",
                            {"archive": window["archive"], "member": window["member"], "occurrenceIndex": occurrence["occurrenceIndex"], "field": field, "lines": values[start:start+FIELD_WINDOW]},
                            ["archive", "member", "occurrenceIndex", "field", "lines"],
                            ["parentMarkers", "native original text", "semantic interpretation"],
                        )
                markers = occurrence.get("parentMarkers", [])
                for start in range(0, len(markers), FIELD_WINDOW):
                    sequence += 1
                    add_chunk(
                        out,
                        chunks,
                        f"target-{sequence:04d}-parents",
                        target_id,
                        "parent-markers",
                        f"occurrences[{o_index-1}].parentMarkers[{start}:{min(start+FIELD_WINDOW, len(markers))}]",
                        {"archive": window["archive"], "member": window["member"], "occurrenceIndex": occurrence["occurrenceIndex"], "lines": markers[start:start+FIELD_WINDOW]},
                        ["archive", "member", "occurrenceIndex", "lines"],
                        ["selectorLineHits", "native original text", "semantic interpretation"],
                    )

    manifest = {
        "schema": "ggk.r29.targeted-chunk-manifest",
        "status": "candidate",
        "originalTargetedProjection": {
            "path": source_path.name,
            "bytes": len(source_data),
            "sha256": digest(source_data),
            "itemWindowCount": len(source["itemAcquisition"]["windows"]),
            "itemReferenceCount": source["itemAcquisition"]["referenceCount"],
            "missionWindowCount": len(source["missionRoot"]["windows"]),
            "leadCounts": source["alternateLeads"]["leadCounts"],
        },
        "chunkPolicy": {"targetBytes": MAX_BYTES, "hardMaximumBytes": 65536, "fieldWindowSize": FIELD_WINDOW},
        "chunks": chunks,
        "coverage": {
            "targetIds": target_ids,
            "targetOrderPreserved": True,
            "omissions": [],
            "uncoveredFields": ["native original text", "semantic interpretation", "runtime/gameplay"],
        },
    }
    (out / "R29_TARGETED_MANIFEST.json").write_bytes(raw(manifest))
    summary = {
        "schema": "ggk.r29.targeted-chunk-summary",
        "status": "candidate",
        "originalTargetedProjection": manifest["originalTargetedProjection"],
        "chunkCount": len(chunks),
        "maxChunkBytes": max(x["bytes"] for x in chunks),
        "allUnder64KiB": all(x["bytes"] <= 65536 for x in chunks),
        "targetIds": target_ids,
        "omissions": [],
        "uncoveredFields": manifest["coverage"]["uncoveredFields"],
    }
    (out / "R29_TARGETED_SUMMARY.json").write_bytes(raw(summary))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
