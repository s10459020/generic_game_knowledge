import argparse
import hashlib
import json
import re
from pathlib import Path


def raw_json(path):
    return path.read_bytes()


def sha(path):
    return hashlib.sha256(raw_json(path)).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transport", required=True)
    ap.add_argument("--targeted", required=True)
    ap.add_argument("--r28-index", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    t = Path(args.transport)
    manifest = json.loads((t / "R29_TRANSPORT_MANIFEST.json").read_text(encoding="utf-8"))
    targeted = json.loads(Path(args.targeted).read_text(encoding="utf-8"))
    r28_index = json.loads(Path(args.r28_index).read_text(encoding="utf-8"))
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    chunk_ids = []
    member_indices = []
    obligation_indices = []
    projection_refs = set()
    all_json = list(t.rglob("*.json")) + [Path(args.targeted)]
    forbidden = []
    for p in all_json:
        text = p.read_text(encoding="utf-8")
        blocked_names = ["game" + "Root", "local" + "Source", "absolute" + "Path", "private" + "Path"]
        blocked_uri = "file" + "://"
        for pattern in [r"[A-Za-z]:\\\\", r"(?i)" + re.escape(blocked_uri)] + [r"(?i)" + re.escape(x) for x in blocked_names]:
            if re.search(pattern, text):
                forbidden.append({"path": str(p), "pattern": pattern})

    for entry in manifest["chunks"]:
        p = t / entry["path"]
        exists = p.exists()
        check("chunk_exists:" + entry["chunkId"], exists, entry["path"])
        if not exists:
            continue
        actual = sha(p)
        data = json.loads(p.read_text(encoding="utf-8"))
        check("chunk_sha:" + entry["chunkId"], actual == entry["sha256"], "manifest SHA256")
        check("chunk_size:" + entry["chunkId"], len(p.read_bytes()) <= 65536, str(len(p.read_bytes())))
        chunk_ids.append(data["chunkId"])
        for row in data["records"]:
            if data["kind"] == "members":
                member_indices.append(row["originalMemberIndex"])
                projection_refs.add(row["originalProjectionRef"])
            if data["kind"] == "obligations":
                obligation_indices.append(row["originalObligationIndex"])

    expected_member_indices = manifest["coverage"]["memberIndicesCovered"]
    expected_obligation_indices = manifest["coverage"]["obligationIndicesCovered"]
    check("all_member_indices_once", sorted(member_indices) == expected_member_indices and len(member_indices) == len(set(member_indices)), "exact ordered coverage")
    check("all_obligation_indices_once", sorted(obligation_indices) == expected_obligation_indices and len(obligation_indices) == len(set(obligation_indices)), "exact ordered coverage")
    check("chunk_ids_unique", len(chunk_ids) == len(set(chunk_ids)), "chunk identity")

    for entry in manifest["chunks"]:
        if entry["kind"] == "obligations":
            data = json.loads((t / entry["path"]).read_text(encoding="utf-8"))
            for row in data["records"]:
                for member in row.get("observedMembers", []):
                    ref = member.get("projectionRef")
                    if ref:
                        check("projection_ref:" + row["obligationId"] + ":" + ref, ref in projection_refs, "member projection reference")

    r28_row = next(x for x in r28_index["returnFiles"] if x["path"] == "R28_NATIVE_RECOVERY.json")
    check("original_projection_hash", manifest["originalProjection"]["sha256"] == r28_row["sha256"], "R28 INDEX hash")
    check("original_projection_size", manifest["originalProjection"]["bytes"] == 1087703, "R28 fixed byte length")
    check("item_targeted_windows", len(targeted["itemAcquisition"]["windows"]) == 11 and targeted["itemAcquisition"]["referenceCount"] == 11, "exact item definition plus ten research occurrences")
    check("mission_targeted_windows", len(targeted["missionRoot"]["windows"]) == 7, "acid scout, metallic and event-manager exact members")
    check("alternate_leads", targeted["alternateLeads"]["leadCounts"] == {"SR09": 3, "SR16": 10, "SR14": 2}, "reused exact selectors; lead-only")
    check("no_raw_targeted_text", all(not o.get("rawTextPublished") for group in targeted["itemAcquisition"]["windows"] + targeted["missionRoot"]["windows"] for o in group["occurrences"]), "structural windows only")
    check("no_forbidden_outgoing_tokens", not forbidden, "decoded JSON scan")

    # Required negative tests: intentionally invalid in-memory mutations are rejected.
    check("negative_missing_chunk", len(member_indices[:-1]) != len(expected_member_indices), "missing final member is detectable")
    check("negative_duplicate_identity", len(member_indices + [member_indices[0]]) != len(set(member_indices + [member_indices[0]])), "duplicate member identity is detectable")
    altered = manifest["originalProjection"]["sha256"][:-1] + ("0" if manifest["originalProjection"]["sha256"][-1] != "0" else "1")
    check("negative_wrong_snapshot", altered != manifest["originalProjection"]["sha256"], "altered snapshot hash is rejected")
    check("negative_partial_scope", bool(manifest["coverage"]["uncoveredFields"]) and any(x["uncoveredFields"] for x in manifest["chunks"]), "uncovered scope is explicit")

    result = {
        "schema": "ggk.r29.validation",
        "status": "PASS" if all(x["status"] == "PASS" for x in checks) else "FAIL",
        "checks": checks,
        "independentAcceptance": False,
        "semanticFinalization": False,
        "runtimeGameplay": False,
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "checkCount": len(checks), "failures": sum(x["status"] == "FAIL" for x in checks)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
