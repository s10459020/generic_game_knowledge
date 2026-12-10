import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path


TARGET_BYTES = 48 * 1024


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_id(value):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def pack_records(records, kind, original_file, out_dir):
    chunks = []
    current = []
    for record in records:
        trial = {
            "schema": "ggk.r29.retrievable-evidence-chunk",
            "chunkId": "pending",
            "kind": kind,
            "originalProjectionFile": original_file,
            "records": current + [record],
            "coveredFields": sorted(set(k for r in current + [record] for k in r.get("_coveredFields", []))),
            "uncoveredFields": sorted(set(k for r in current + [record] for k in r.get("_uncoveredFields", []))),
        }
        if current and len(encoded(trial)) > TARGET_BYTES:
            chunks.append(current)
            current = [record]
        else:
            current.append(record)
    if current:
        chunks.append(current)

    out = []
    for n, rows in enumerate(chunks, 1):
        cid = f"{kind}-{n:04d}"
        clean_rows = []
        covered = set()
        uncovered = set()
        for row in rows:
            row = dict(row)
            covered.update(row.pop("_coveredFields", []))
            uncovered.update(row.pop("_uncoveredFields", []))
            clean_rows.append(row)
        obj = {
            "schema": "ggk.r29.retrievable-evidence-chunk",
            "chunkId": cid,
            "kind": kind,
            "originalProjectionFile": original_file,
            "records": clean_rows,
            "coveredFields": sorted(covered),
            "uncoveredFields": sorted(uncovered),
            "retrievalBoundary": "This chunk is independently parseable; missing fields are intentional and listed.",
        }
        raw = encoded(obj)
        if len(raw) > 65536:
            raise ValueError(f"chunk exceeds 64KiB: {cid} {len(raw)}")
        rel = Path("chunks") / kind / f"{cid}.json"
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        out.append({
            "chunkId": cid,
            "path": rel.as_posix(),
            "kind": kind,
            "bytes": len(raw),
            "sha256": sha_bytes(raw),
            "recordCount": len(clean_rows),
            "coveredFields": sorted(covered),
            "uncoveredFields": sorted(uncovered),
            "originalRefs": [
                r.get("originalProjectionRef") or r.get("originalObligationIndex")
                for r in clean_rows
            ],
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    source_path = Path(args.input)
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    source_raw = source_path.read_bytes()
    source = json.loads(source_raw.decode("utf-8"))
    original_file = source_path.name
    member_index_by_key = {}
    for i, member in enumerate(source["memberProjections"]):
        key = (
            member["archive"],
            member["member"],
            member.get("occurrenceIndex"),
            member.get("bytes"),
            member.get("sha256"),
        )
        member_index_by_key[key] = i

    member_records = []
    for i, member in enumerate(source["memberProjections"]):
        member_records.append({
            "originalMemberIndex": i,
            "originalProjectionRef": f"members[{i}]",
            "archive": member["archive"],
            "member": member["member"],
            "occurrenceIndex": member.get("occurrenceIndex"),
            "occurrenceCount": member.get("occurrenceCount"),
            "bytes": member.get("bytes"),
            "sha256": member.get("sha256"),
            "scope": member.get("scope"),
            "matchedObligations": member.get("matchedObligations", []),
            "projection": member.get("projection", {}),
            "_coveredFields": ["archive", "member", "occurrenceIndex", "occurrenceCount", "bytes", "sha256", "scope", "matchedObligations", "projection"],
            "_uncoveredFields": ["native original text", "runtime semantics"],
        })

    obligation_records = []
    unresolved_transport_refs = []
    for i, obligation in enumerate(source["obligations"]):
        resolved_members = []
        for member in obligation.get("observedMembers", []):
            member = dict(member)
            source_ref = member.pop("projectionRef", None)
            key = (
                member.get("archive"),
                member.get("member"),
                member.get("occurrenceIndex"),
                member.get("bytes"),
                member.get("sha256"),
            )
            resolved_index = member_index_by_key.get(key)
            member["sourceProjectionRef"] = source_ref
            if resolved_index is None:
                member["transportResolution"] = "unresolved"
                unresolved_transport_refs.append({
                    "obligationId": obligation["id"],
                    "sourceProjectionRef": source_ref,
                    "archive": member.get("archive"),
                    "member": member.get("member"),
                })
            else:
                member["projectionRef"] = f"members[{resolved_index}]"
                member["transportResolution"] = "archive/member/occurrence/bytes/sha256 exact"
            resolved_members.append(member)
        row = {
            "originalObligationIndex": i,
            "obligationId": obligation["id"],
            "group": obligation.get("group"),
            "requestedCoverage": obligation.get("requestedCoverage"),
            "status": obligation.get("status"),
            "readMethod": obligation.get("readMethod"),
            "observedMembers": resolved_members,
            "remainingProof": obligation.get("remainingProof", []),
            "_coveredFields": ["obligationId", "group", "requestedCoverage", "status", "readMethod", "observedMembers", "remainingProof", "sourceProjectionRef", "transportResolution"],
            "_uncoveredFields": ["native original text", "semantic interpretation", "runtime/gameplay"],
        }
        if obligation["id"] == "SR-ITEM-ACQUIRE-R27":
            row["literalReferenceSearch"] = obligation.get("literalReferenceSearch", {})
            row["_coveredFields"].append("literalReferenceSearch")
        obligation_records.append(row)

    chunks = []
    chunks.extend(pack_records(member_records, "members", original_file, out))
    chunks.extend(pack_records(obligation_records, "obligations", original_file, out))

    manifest = {
        "schema": "ggk.r29.receiver-transport-chunk-manifest",
        "status": "candidate",
        "originalProjection": {
            "path": original_file,
            "schema": source.get("schema"),
            "bytes": len(source_raw),
            "sha256": sha_bytes(source_raw),
            "utf8": True,
            "originalMemberProjectionCount": len(source["memberProjections"]),
            "originalObligationCount": len(source["obligations"]),
        },
        "chunkPolicy": {
            "targetBytes": TARGET_BYTES,
            "hardMaximumBytes": 65536,
            "chunkKinds": ["members", "obligations"],
            "wholeRecordsKeptTogether": True,
        },
        "chunks": chunks,
        "coverage": {
            "memberIndicesCovered": list(range(len(source["memberProjections"]))),
            "obligationIndicesCovered": list(range(len(source["obligations"]))),
            "obligationIdsCovered": [x["id"] for x in source["obligations"]],
            "ordering": "member and obligation original order preserved; occurrenceIndex retained",
            "omissions": [],
            "unresolvedTransportRefs": unresolved_transport_refs,
            "uncoveredFields": ["native original text", "semantic interpretation", "runtime/gameplay"],
        },
        "limits": [
            "Chunks are derived public projections, not native originals.",
            "Chunk integrity proves transport completeness for this projection only, not semantic truth.",
        ],
    }
    manifest_raw = encoded(manifest)
    (out / "R29_TRANSPORT_MANIFEST.json").write_bytes(manifest_raw)
    summary = {
        "schema": "ggk.r29.transport-summary",
        "status": "candidate",
        "originalProjection": manifest["originalProjection"],
        "chunkCount": len(chunks),
        "memberChunkCount": sum(x["kind"] == "members" for x in chunks),
        "obligationChunkCount": sum(x["kind"] == "obligations" for x in chunks),
        "maxChunkBytes": max([x["bytes"] for x in chunks] + [0]),
        "allUnder64KiB": all(x["bytes"] <= 65536 for x in chunks),
        "allMemberIndicesCovered": manifest["coverage"]["memberIndicesCovered"],
        "allObligationIdsCovered": manifest["coverage"]["obligationIdsCovered"],
        "omissions": [],
        "unresolvedTransportRefs": unresolved_transport_refs,
        "uncoveredFields": manifest["coverage"]["uncoveredFields"],
    }
    (out / "R29_TRANSPORT_SUMMARY.json").write_bytes(encoded(summary))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
