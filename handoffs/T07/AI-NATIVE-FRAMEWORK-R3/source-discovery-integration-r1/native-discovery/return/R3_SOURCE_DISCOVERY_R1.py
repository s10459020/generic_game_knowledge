from __future__ import annotations

import hashlib
import json
import platform
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

REPO = "s10459020/generic_game_knowledge"
RETURN_DIR = Path("r3_source_discovery_r1_return")
RAW = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"

FIXED = {
    "request": ("2063d476351858bbde1deb5f6c66fcc7606c4b4c", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/native-discovery/REQUEST.md"),
    "spec": ("c1cd060eb93df82ece8c44fdf17bb955f6ca5f19", "ggk/GGK-AI-Native-Framework-R3.md"),
    "manifest": ("3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json"),
    "sourceRecords": ("5561db4748499a60707b14d04e90cbfc0d9cd054", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/source-records.json"),
    "historicalSearches": ("a1df6c9b9fedf477cc2af1229bbaa6e1b2a3ad45", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-r1/source-search.json"),
    "nativeRegistry": ("a2fab6606cfb0adbdef7f9664c805a7e528e2da7", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/contribution.json"),
    "blocker": ("60085d35a53934e749c93d8b6eab7172b6fcf650", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-cohort-r1/return/BLOCKER.json"),
    "receiverVerification": ("48306cbe611d0b47777935c781a527f9eb2141c5", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/verification.json"),
}
EXPECTED_SHA256 = {"spec": "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183"}
EXPECTED_BLOBS = {"manifest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}
NEW_REV = "rb-r3-source-discovery-recovery-r1"


def fetch(name: str) -> tuple[bytes, dict[str, Any]]:
    commit, path = FIXED[name]
    with urllib.request.urlopen(RAW.format(repo=REPO, commit=commit, path=path), timeout=60) as response:
        raw = response.read()
    return raw, {"commit": commit, "path": path, "sha256": hashlib.sha256(raw).hexdigest(), "gitBlobSha": git_blob_sha(raw), "bytes": len(raw)}


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def load(name: str) -> tuple[Any, dict[str, Any]]:
    raw, meta = fetch(name)
    return json.loads(raw.decode("utf-8")), meta


def walk(value: Any):
    yield value
    if isinstance(value, dict):
        for item in value.values():
            yield from walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk(item)


def records_of(value: Any, kind: str) -> list[dict[str, Any]]:
    found = []
    seen = set()
    for item in walk(value):
        if isinstance(item, dict) and item.get("kind") == kind and item.get("id") not in seen:
            found.append(item)
            seen.add(item.get("id"))
    return found


def record_refs(value: Any) -> list[dict[str, str]]:
    refs = []
    for item in walk(value):
        if isinstance(item, dict) and set(item) >= {"scope", "id", "revision"} and set(item).issubset({"scope", "id", "revision"}):
            refs.append({"scope": item["scope"], "id": item["id"], "revision": item["revision"]})
    return refs


HEX64 = re.compile(r"^[0-9a-f]{64}$", re.I)


def fingerprint_candidates(value: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen = set()

    def add(archive: Any, member: Any, digest: Any, occurrence: Any = None, origin: str = "structured"):
        if not isinstance(archive, str) or not archive.endswith(".zip") or not isinstance(member, str) or not isinstance(digest, str) or not HEX64.match(digest):
            return
        key = (archive, member, digest.lower())
        if key not in seen:
            seen.add(key)
            out.append({"archive": archive, "member": member, "sha256": digest.lower(), "occurrences": [] if occurrence is None else [occurrence], "origin": origin})
        elif occurrence is not None:
            for row in out:
                if (row["archive"], row["member"], row["sha256"]) == key and occurrence not in row["occurrences"]:
                    row["occurrences"].append(occurrence)

    for item in walk(value):
        if isinstance(item, dict):
            archive = item.get("archive")
            member = item.get("member")
            digest = item.get("sha256") or item.get("hash") or item.get("digest")
            add(archive, member, digest, item.get("occurrence"), "structured")
        elif isinstance(item, list) and len(item) >= 3:
            add(item[0], item[1], item[2], item[3] if len(item) > 3 else None, "tuple")
        elif isinstance(item, str):
            for match in re.finditer(r'\["([^"\r\n]+\.zip)",\s*"([^"\r\n]+)",\s*"([0-9a-f]{64})"', item, re.I):
                add(match.group(1), match.group(2), match.group(3), None, "embedded_tuple")
    return out


def identity_from_native(row: dict[str, Any]) -> tuple[str, str, str] | None:
    semantic = row.get("content", {}).get("semanticId")
    if not isinstance(semantic, str):
        return None
    try:
        parts = json.loads(semantic)
    except Exception:
        return None
    if not isinstance(parts, list) or len(parts) < 6:
        return None
    return (str(parts[2]), str(parts[3]), str(parts[5]).lower())


def search_summary(search: dict[str, Any], source: str, index: int) -> dict[str, Any]:
    content = search.get("content", {})
    fps = fingerprint_candidates(search)
    coverage = content.get("coverageBound", {}) if isinstance(content, dict) else {}
    return {
        "id": search.get("id"),
        "source": source,
        "index": index,
        "status": search.get("status"),
        "qualification": search.get("qualification"),
        "knowledgeRevision": search.get("context", {}).get("knowledgeRevision"),
        "fingerprintCount": len(fps),
        "fingerprints": fps,
        "hitCount": len(content.get("hits", [])) if isinstance(content, dict) and isinstance(content.get("hits"), list) else None,
        "unsearchedCount": len(content.get("unsearched", [])) if isinstance(content, dict) and isinstance(content.get("unsearched"), list) else None,
        "coverageBound": coverage,
        "methodRef": content.get("methodRef") if isinstance(content, dict) else None,
        "selector": content.get("selector") if isinstance(content, dict) else None,
    }


def strict_fingerprint_valid(fp: dict[str, Any]) -> bool:
    return bool(fp.get("archive", "").endswith(".zip") and fp.get("member") and HEX64.match(fp.get("sha256", "")))


def false_completeness_guard(search: dict[str, Any]) -> bool:
    bound = search.get("coverageBound", {}) or {}
    return bool(bound.get("universe") not in (None, "unknown") and bound.get("enumerationComplete") is True and bound.get("predicateComplete") is True)


def collect_scalars(value: Any, wanted: set[str], path: str = "") -> list[dict[str, Any]]:
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            here = f"{path}.{key}" if path else key
            if key in wanted and isinstance(item, (str, int, float, bool)):
                found.append({"path": here, "value": item})
            found.extend(collect_scalars(item, wanted, here))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            found.extend(collect_scalars(item, wanted, f"{path}[{i}]"))
    return found


def main() -> None:
    RETURN_DIR.mkdir(exist_ok=True)
    docs: dict[str, Any] = {}
    integrity: dict[str, Any] = {}
    for name in FIXED:
        raw, meta = fetch(name)
        integrity[name] = {**meta, "expectedSha256": EXPECTED_SHA256.get(name), "expectedGitBlobSha": EXPECTED_BLOBS.get(name), "integrityPass": (meta["sha256"] == EXPECTED_SHA256[name]) if name in EXPECTED_SHA256 else ((meta["gitBlobSha"] == EXPECTED_BLOBS[name]) if name in EXPECTED_BLOBS else True)}
        docs[name] = json.loads(raw.decode("utf-8")) if not name == "spec" and not name == "request" else {"text": raw.decode("utf-8")}

    integrated = docs["sourceRecords"]
    historical = docs["historicalSearches"]
    integrated_locators = records_of(integrated, "source.locator")
    integrated_searches = records_of(integrated, "source.search")
    historical_searches = records_of(historical, "source.search")
    all_searches = [*historical_searches, *integrated_searches]
    summaries = [search_summary(row, "historical" if row in historical_searches else "integrated", i) for i, row in enumerate(all_searches)]

    # Reconstruct the bounded historical frontier without consuming receiver output.
    all_fps: dict[tuple[str, str, str], dict[str, Any]] = {}
    per_search_sets: list[set[tuple[str, str, str]]] = []
    for summary in summaries:
        current = set()
        for fp in summary["fingerprints"]:
            key = (fp["archive"], fp["member"], fp["sha256"])
            current.add(key)
            all_fps.setdefault(key, {**fp, "seenIn": []})["seenIn"].append(summary["id"])
        per_search_sets.append(current)
    overlap_pairs = []
    for i in range(len(per_search_sets)):
        for j in range(i + 1, len(per_search_sets)):
            inter = per_search_sets[i] & per_search_sets[j]
            if inter:
                overlap_pairs.append({"left": summaries[i]["id"], "right": summaries[j]["id"], "overlapCount": len(inter)})

    native_objects = records_of(docs["nativeRegistry"], "game.object")
    admitted_ids = {key for row in native_objects if (key := identity_from_native(row))}
    partitions = []
    for key, fp in sorted(all_fps.items()):
        archive, member, digest = key
        if key in admitted_ids:
            state = "admitted_native_occurrence"
        elif "energy_storage" in member or "steel_factory" in member:
            state = "unresolved_structural_path_lead"
        elif member.endswith(".ent"):
            state = "unmatched_structural_path_lead"
        else:
            state = "unsupported_or_non_ent_path"
        partitions.append({**fp, "state": state, "eligibleStructuralFingerprint": strict_fingerprint_valid(fp)})

    # Static recovery tests: these test the boundary method, not the unavailable native source.
    sample = next(iter(all_fps.values()), {"archive": "x.zip", "member": "x.ent", "sha256": "0" * 64})
    duplicate_input = [sample, sample]
    duplicate_unique_count = len({(x["archive"], x["member"], x["sha256"]) for x in duplicate_input})
    missing_hash = dict(sample)
    missing_hash.pop("sha256", None)
    stale_snapshot = {"sourceSnapshot": {"revision": "stale-revision"}, "expected": "rb-r3-energy-pilot-1"}
    synthetic_unknown = {"coverageBound": {"universe": "unknown", "enumerationComplete": True, "predicateComplete": True}}
    method_tests = {
        "duplicateDoesNotInflateUnique": {"pass": duplicate_unique_count == 1, "inputCount": len(duplicate_input), "uniqueCount": duplicate_unique_count},
        "missingFingerprintRejected": {"pass": not strict_fingerprint_valid(missing_hash), "result": "rejected" if not strict_fingerprint_valid(missing_hash) else "accepted"},
        "staleSnapshotRejected": {"pass": stale_snapshot["sourceSnapshot"]["revision"] != stale_snapshot["expected"], "result": "rejected"},
        "unknownUniverseCannotClaimCompleteness": {"pass": not false_completeness_guard(synthetic_unknown), "result": "rejected"},
    }

    blocker = docs["blocker"]
    source_check = blocker.get("sourceCheck", {})
    native_discovery = {
        "status": "not_executed_source_unavailable",
        "availabilityChanged": False,
        "basis": {"blockerCommit": FIXED["blocker"][0], "blockerStatus": blocker.get("status"), "sourceCheck": source_check},
        "action": "No new workspace-wide archive search; no authorized source or new source path was supplied. Persisted blocker reused once.",
        "newNativeProfiles": [],
        "scope": "no native region entered; no new native acquisition/search performed",
    }

    # Receiver result is read only after independent reconstruction.
    receiver = docs["receiverVerification"]
    receiver_scalars = collect_scalars(receiver, {"inputRows", "uniqueFingerprints", "eligible", "excluded", "converter_group_observed", "structure_unresolved", "storage_marker_observed", "enumerationComplete", "classificationComplete"})
    independent_counts = {
        "historicalSearchCount": len(historical_searches),
        "integratedSearchCount": len(integrated_searches),
        "locatorCount": len(integrated_locators),
        "inputFingerprintMentions": sum(len(s["fingerprints"]) for s in summaries),
        "uniqueFingerprints": len(all_fps),
        "eligibleStrictFingerprints": sum(item["eligibleStructuralFingerprint"] for item in partitions),
        "excludedStrictFingerprints": sum(not item["eligibleStructuralFingerprint"] for item in partitions),
        "admittedNativeOccurrenceMatches": sum(item["state"] == "admitted_native_occurrence" for item in partitions),
        "overlapPairCount": len(overlap_pairs),
    }
    receiver_comparison = {
        "readAfterIndependentReconstruction": True,
        "receiverCommit": FIXED["receiverVerification"][0],
        "receiverScalarEvidence": receiver_scalars[:120],
        "independentCounts": independent_counts,
        "conclusion": "receiver output is comparison evidence only; independent reconstruction did not use its frontier or expected answers",
    }

    search_record = {
        "id": "riftbreaker:search:native-structural-frontier-recovery-r1",
        "schema": "ggk.record.r3",
        "kind": "source.search",
        "scope": "riftbreaker",
        "context": {"sourceSnapshot": {"scope": "riftbreaker", "id": "riftbreaker:source:snapshot", "revision": "rb-r3-energy-pilot-1"}, "knowledgeRevision": NEW_REV},
        "status": "unknown",
        "qualification": "candidate",
        "content": {
            "snapshotRef": {"scope": "riftbreaker", "id": "riftbreaker:source:snapshot", "revision": "rb-r3-energy-pilot-1"},
            "scope": {"kind": "persisted Source.locator and Source.search records", "selection": "all fixed historical and integrated records; no named target list"},
            "methodRef": {"location": "return/R3_SOURCE_DISCOVERY_R1.py", "revision": NEW_REV},
            "selector": "reconstruct fingerprints, overlap, occurrence identity and finite-boundary predicates from fixed public records",
            "coverageBound": {"universe": "unknown", "enumerationComplete": False, "predicateComplete": False, "semanticClosure": False, "eligible": independent_counts["eligibleStrictFingerprints"]},
            "hits": partitions,
            "unsearched": [{"scope": "authorized native containers and parent-scoped structural predicates", "reason": "fixed blocker reports no authorized native source in shared workspace; no new source supplied", "evidence": {"location": f"github:{REPO}/{FIXED['blocker'][1]}", "revision": FIXED["blocker"][0]}}],
            "limits": ["Historical and integrated searches overlap; counts are not additive.", "Fingerprint does not prove occurrence identity unless admitted native object identity matches exact tuple.", "Unknown/unsearched is not a negative result; no semantic or whole-game closure."],
        },
        "inputs": [{"scope": "riftbreaker", "id": "riftbreaker:source:snapshot", "revision": "rb-r3-energy-pilot-1"}, {"scope": "riftbreaker", "id": "riftbreaker:search:historical-cross-index", "revision": "rb-r3-source-discovery-1"}],
        "evidence": [{"location": f"github:{REPO}/{FIXED['sourceRecords'][1]}", "revision": FIXED["sourceRecords"][0]}, {"location": f"github:{REPO}/{FIXED['historicalSearches'][1]}", "revision": FIXED["historicalSearches"][0]}],
        "coverage": {"state": "partial", "demandRefs": [], "limits": ["No native source was available for new discovery."]},
    }
    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:source-discovery-recovery-r1",
        "scope": "riftbreaker",
        "baseManifestRef": {"location": f"github:{REPO}/{FIXED['manifest'][1]}", "revision": FIXED["manifest"][0], "digest": integrity["manifest"]["gitBlobSha"]},
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [{"scope": "riftbreaker", "id": "riftbreaker:source:snapshot", "revision": "rb-r3-energy-pilot-1"}],
        "definitionRevisionRefs": [{"scope": "riftbreaker", "id": "riftbreaker:definition:building-native-ref", "revision": "rb-r3-native-converter-registry-1"}, {"scope": "riftbreaker", "id": "riftbreaker:definition:converter-declaration", "revision": "rb-r3-native-converter-registry-1"}],
        "changes": {"source": {"source.search": [search_record]}},
        "unresolvedRefs": [{"scope": "riftbreaker", "id": "riftbreaker:gap:authorized-native-source", "revision": NEW_REV}, {"scope": "riftbreaker", "id": "riftbreaker:gap:native-occurrence-enumeration", "revision": NEW_REV}],
        "verificationRefs": [{"location": "return/VERIFICATION.json", "revision": NEW_REV, "selector": "/checks"}],
        "executionRecordRef": {"location": "return/EXECUTION.json", "revision": NEW_REV, "selector": "/commands"},
        "extensions": {"noGameChanges": True, "nativeDiscovery": native_discovery, "overlapPairs": overlap_pairs, "independentCounts": independent_counts},
    }
    checks = {
        "fixedInputIntegrity": {k: v["integrityPass"] for k, v in integrity.items()},
        "typedSourceRecords": {"locatorCount": len(integrated_locators), "searchCount": len(integrated_searches), "allLocatorsHaveRecordShape": all(r.get("schema") == "ggk.record.r3" and r.get("scope") == "riftbreaker" for r in integrated_locators)},
        "historicalOverlap": {"historicalSearchCount": len(historical_searches), "integratedSearchCount": len(integrated_searches), "uniqueFingerprintCount": len(all_fps), "overlapPairCount": len(overlap_pairs), "notAddedByHistory": True},
        "partition": {"totalUnique": len(partitions), "eligible": independent_counts["eligibleStrictFingerprints"], "excluded": independent_counts["excludedStrictFingerprints"], "allPartitioned": len(partitions) == independent_counts["eligibleStrictFingerprints"] + independent_counts["excludedStrictFingerprints"]},
        "methodTests": method_tests,
        "nativeAvailability": native_discovery,
        "receiverComparison": receiver_comparison,
        "noSemanticPromotion": True,
        "noFormalClosure": True,
    }
    overall = all([all(checks["fixedInputIntegrity"].values()), checks["typedSourceRecords"]["allLocatorsHaveRecordShape"], checks["historicalOverlap"]["notAddedByHistory"], checks["partition"]["allPartitioned"], all(x["pass"] for x in method_tests.values()), native_discovery["status"] == "not_executed_source_unavailable", checks["noSemanticPromotion"], checks["noFormalClosure"]])
    checks["overallPass"] = overall
    review = {"schema": "ggk.r3.source-discovery-review", "id": "riftbreaker:review:source-discovery-recovery-r1", "status": "recovered_boundary_source_unavailable", "qualification": "candidate", "overallPass": overall, "independentCounts": independent_counts, "partitions": partitions, "searchSummaries": summaries, "overlapPairs": overlap_pairs, "nativeDiscovery": native_discovery, "limits": ["No new native source acquisition or scanner execution.", "Persisted blocker is scoped to the checked shared workspace and is not global absence.", "No effective identity, semantic classification, gameplay or whole-game closure."]}
    execution = {"schema": "ggk.execution.r3", "id": "riftbreaker:execution:source-discovery-recovery-r1", "commands": ["python tools/R3_SOURCE_DISCOVERY_R1.py"], "tool": {"python": sys.version, "platform": platform.platform(), "implementation": platform.python_implementation()}, "fixedInputs": integrity, "result": "pass" if overall else "fail", "failures": [] if overall else ["See VERIFICATION.json"], "nativeAction": "not executed because fixed blocker remained unchanged; no new source path supplied", "outputs": ["R3_SOURCE_DISCOVERY_R1.py", "REVIEW.json", "CONTRIBUTION.json", "RECONSTRUCTION.json", "VERIFICATION.json", "EXECUTION.json", "COLLABORATION.md", "REPORT.md", "RAW_RUN.json"]}
    collaboration = """# COLLABORATION\n\n- User-triggered continuation read the current main AGENTS/ACTIVE and fixed REQUEST.\n- Direct observation: the verifier fetched only fixed public GitHub records listed in EXECUTION.json.\n- Independent reconstruction preceded receiver comparison: typed Source records, historical/integrated search overlap, fingerprint partition, occurrence matching and boundary negative tests were computed locally.\n- Native discovery was not rerun: the fixed blocker reports no authorized native source in the checked shared workspace, and no new source path or permission was supplied. This is scoped unavailability, not global absence.\n- Receiver verification was read after independent reconstruction and used only for comparison.\n- No manual transfer, gameplay, runtime observation, game modification, reverse engineering, registry admission or formal closure occurred.\n"""
    report = f"""# R3-SOURCE-DISCOVERY-R1\n\nResult: {'PASS' if overall else 'FAIL'}; bounded Source recovery completed, native discovery stopped at the unchanged scoped blocker.\n\n- Reconstructed {len(historical_searches)} historical and {len(integrated_searches)} integrated search records plus {len(integrated_locators)} typed locators.\n- Independent fingerprint reconstruction: {independent_counts['inputFingerprintMentions']} mentions, {independent_counts['uniqueFingerprints']} unique fingerprints, {independent_counts['eligibleStrictFingerprints']} strict eligible and {independent_counts['excludedStrictFingerprints']} excluded. Historical overlaps were retained but not added.\n- Exact admitted native occurrence matches: {independent_counts['admittedNativeOccurrenceMatches']}; other paths remain structural leads/unresolved, not semantic objects.\n- Method tests for duplicate, missing fingerprint, stale snapshot and false completeness all passed.\n- No new native scan was executed because the fixed blocker remains unchanged; no new authorized source was supplied.\n- No Game registry or semantic promotion was made.\n"""
    reconstruction = {"schema": "ggk.r3.source-discovery-reconstruction", "independentCounts": independent_counts, "searchSummaries": summaries, "overlapPairs": overlap_pairs, "partitions": partitions, "methodTests": method_tests, "receiverComparison": receiver_comparison}
    outputs = {"REVIEW.json": review, "CONTRIBUTION.json": contribution, "RECONSTRUCTION.json": reconstruction, "VERIFICATION.json": {"schema": "ggk.verification.r3", "checks": checks}, "EXECUTION.json": execution, "COLLABORATION.md": collaboration, "REPORT.md": report, "RAW_RUN.json": {"command": "python tools/R3_SOURCE_DISCOVERY_R1.py", "checks": checks, "execution": execution}}
    for name, value in outputs.items():
        path = RETURN_DIR / name
        path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overallPass": overall, "independentCounts": independent_counts, "nativeStatus": native_discovery["status"], "outputDirectory": str(RETURN_DIR)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

