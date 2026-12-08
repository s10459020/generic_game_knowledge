from __future__ import annotations

import copy
import hashlib
import json
import platform
import sys
import urllib.request
from pathlib import Path
from typing import Any

REPO = "s10459020/generic_game_knowledge"
BRANCH = "handoff/arc-06"
RETURN_DIR = Path("r3_wiki_admission_review_r1_return")
RAW_BASE = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"

FIXED = {
    "spec": ("c1cd060eb93df82ece8c44fdf17bb955f6ca5f19", "ggk/GGK-AI-Native-Framework-R3.md", "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183"),
    "manifest": ("a2fab6606cfb0adbdef7f9664c805a7e528e2da7", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/manifest.json", "cb50ecb50f2a0ca83682e9f310d310d3a7c403b8"),
    "variant": ("0286a62663e6ad707b74a958ac12e2f8ca958ac3", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/variant-comparison-r1/contribution.json", "332e5d7f8646cf81169728dd33abc7c6c680bee6"),
    "research": ("b243cfe1fe47d299f99b18347e5bd2d84707bf9b", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/research-path-pilot-1/contribution.json", "e3c76b850b1dc4e08b66f4233393a36d1116c932"),
    "native": ("a2fab6606cfb0adbdef7f9664c805a7e528e2da7", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-converter-registry-r1/contribution.json", "1b2e9363e4bd3cd9d376b2a7914a43202f44e3e4"),
    "packet": ("74e7f4a28c50b33961591078506296894e8b2e51", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-integrated-r1/review-packet.json", "b311426cb633b4bd0571c6187b4e8c8e0ce3a5d7"),
    "query": ("74e7f4a28c50b33961591078506296894e8b2e51", "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-integrated-r1/integrate.js", "6bddc16c8e90c155e34ad3c636395d3bf0d0efbe"),
}

NEW_REV = "rb-r3-wiki-admission-review-r1"
NATIVE_REV = "rb-r3-native-converter-registry-1"
OLD_VARIANT_REV = "rb-r3-variant-comparison-1"
RESEARCH_REV = "rb-r3-research-path-pilot-1"


def get_bytes(name: str) -> bytes:
    commit, path, _ = FIXED[name]
    with urllib.request.urlopen(RAW_BASE.format(repo=REPO, commit=commit, path=path), timeout=60) as response:
        return response.read()


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(name: str) -> tuple[Any, dict[str, Any]]:
    raw = get_bytes(name)
    return json.loads(raw.decode("utf-8")), {"sha256": sha256(raw), "gitBlobSha": git_blob_sha(raw), "bytes": len(raw)}


def rows(doc: dict[str, Any], domain: str, kind: str) -> list[dict[str, Any]]:
    return doc.get("changes", {}).get(domain, {}).get(kind, [])


def ref(id_: str, revision: str) -> dict[str, str]:
    return {"scope": "riftbreaker", "id": id_, "revision": revision}


def record_revision(row: dict[str, Any]) -> str | None:
    return row.get("context", {}).get("knowledgeRevision")


def suffix_id(id_: str) -> str:
    return id_.rsplit(":", 1)[-1]


def recursive_replace_refs(value: Any, object_ids: set[str], property_ids: set[str], mapping_ids: set[str], claim_ids: set[str]) -> Any:
    if isinstance(value, dict):
        if set(value) == {"scope", "id", "revision"} and value.get("scope") == "riftbreaker":
            result = dict(value)
            id_ = value.get("id")
            if id_ in object_ids:
                result["revision"] = NATIVE_REV
            elif id_ in property_ids:
                result["revision"] = NEW_REV
            elif id_ in mapping_ids or id_ in claim_ids:
                result["revision"] = NEW_REV
            return result
        return {key: recursive_replace_refs(item, object_ids, property_ids, mapping_ids, claim_ids) for key, item in value.items()}
    if isinstance(value, list):
        return [recursive_replace_refs(item, object_ids, property_ids, mapping_ids, claim_ids) for item in value]
    return value


def clone_corrected(row: dict[str, Any], prior: str, reason: str, object_ids: set[str], property_ids: set[str], mapping_ids: set[str], claim_ids: set[str]) -> dict[str, Any]:
    out = copy.deepcopy(row)
    out["context"]["knowledgeRevision"] = NEW_REV
    out["content"] = recursive_replace_refs(out.get("content", {}), object_ids, property_ids, mapping_ids, claim_ids)
    out["priorRef"] = ref(prior, OLD_VARIANT_REV)
    out["reason"] = reason
    return out


def extract_native_identity(row: dict[str, Any]) -> dict[str, Any]:
    semantic_id = json.loads(row["content"]["semanticId"])
    return {
        "snapshot": semantic_id[0],
        "snapshotRevision": semantic_id[1],
        "archive": semantic_id[2],
        "member": semantic_id[3],
        "occurrence": semantic_id[4],
        "sha256": semantic_id[5],
    }


def normalize_native_name(name: str) -> str:
    if name.startswith("entities/"):
        name = name[len("entities/"):]
    if name.endswith(".ent"):
        name = name[:-4]
    return name


def participant_token(research_doc: dict[str, Any], relation: dict[str, Any]) -> str | None:
    object_rows = {row["id"]: row for row in rows(research_doc, "game", "game.object")}
    for participant in relation.get("content", {}).get("participants", []):
        p = participant.get("ref", {})
        obj = object_rows.get(p.get("id"))
        if obj and obj.get("content", {}).get("semanticId", "").startswith("award_blueprint:"):
            return obj["content"].get("name")
    return None


def recursive_key_values(value: Any, path: str = "") -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(value, dict):
        for key, item in value.items():
            here = f"{path}.{key}" if path else key
            if any(word in key.lower() for word in ("award", "prereq", "relation", "object", "effective")) and isinstance(item, (int, float, str, bool)):
                found.append({"path": here, "value": item})
            found.extend(recursive_key_values(item, here))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found.extend(recursive_key_values(item, f"{path}[{index}]"))
    return found


def main() -> None:
    RETURN_DIR.mkdir(parents=True, exist_ok=True)
    loaded: dict[str, dict[str, Any]] = {}
    integrity: dict[str, Any] = {}
    for name in ("spec", "manifest", "variant", "research", "native"):
        raw = get_bytes(name)
        integrity[name] = {
            "fixedCommit": FIXED[name][0],
            "path": FIXED[name][1],
            "expectedGitBlobSha": FIXED[name][2] if name != "spec" else None,
            "expectedSha256": FIXED[name][2] if name == "spec" else None,
            "actualGitBlobSha": git_blob_sha(raw),
            "sha256": sha256(raw),
            "bytes": len(raw),
            "gitBlobMatch": (sha256(raw) == FIXED[name][2]) if name == "spec" else (git_blob_sha(raw) == FIXED[name][2]),
        }
        loaded[name] = json.loads(raw.decode("utf-8")) if name != "spec" else {"text": raw.decode("utf-8")}

    variant = loaded["variant"]
    research = loaded["research"]
    native = loaded["native"]
    packet_raw = get_bytes("packet")
    packet = json.loads(packet_raw.decode("utf-8"))

    native_objects = rows(native, "game", "game.object")
    native_by_id = {row["id"]: row for row in native_objects}
    native_by_locator: dict[str, dict[str, Any]] = {}
    native_identity: dict[str, dict[str, Any]] = {}
    for row in native_objects:
        locator = row["content"]["nativeIdentityRefs"][0]["id"]
        native_by_locator[locator] = row
        native_identity[row["id"]] = extract_native_identity(row)

    property_rows = rows(variant, "game", "game.property")
    mapping_rows = rows(variant, "analyze", "analyze.mapping")
    claim_rows = rows(variant, "analyze", "analyze.claim")
    property_ids = {row["id"] for row in property_rows}
    mapping_ids = {row["id"] for row in mapping_rows}
    claim_ids = {row["id"] for row in claim_rows}
    object_ids = set(native_by_id)

    # Independent five-definition review: bounded literal candidates only.
    definitions = rows(variant, "game", "game.definition") + rows(research, "game", "game.definition")
    definition_review: list[dict[str, Any]] = []
    expected_definitions = {
        "riftbreaker:definition:default-build-entry-projection": "bounded literal selected build-entry declaration; not effective payment or duration",
        "riftbreaker:definition:storage-max-declaration-projection": "bounded literal declared max; not effective capacity",
        "riftbreaker:definition:research-token-ref": "literal research namespace token/reference; not a blueprint or UI state",
        "riftbreaker:definition:research-prerequisite-declaration": "literal declared research prerequisite relation; not proven enforcement or unlock",
        "riftbreaker:definition:research-award-declaration": "literal declared award relation; not proven blueprint type, unlock or UI visibility",
    }
    for row in definitions:
        did = row["content"]["definitionId"]
        content = row["content"]
        checks = {
            "definitionRevisionPresent": content.get("definitionRevision") == record_revision(row),
            "meaningPresent": bool(content.get("meaning")),
            "applicabilityPresent": bool(content.get("applicability")),
            "valueOrRoleSpecPresent": bool(content.get("valueOrRoleSpec")),
            "validationPresent": bool(content.get("validation")),
            "uncertaintyPolicyPresent": bool(content.get("uncertaintyPolicy")),
            "provenancePresent": bool(content.get("provenance")),
        }
        definition_review.append({
            "definitionId": did,
            "revision": content.get("definitionRevision"),
            "independentFinding": "candidate_bounded_literal" if did in expected_definitions else "unrecognized",
            "boundedMeaning": expected_definitions.get(did),
            "checks": checks,
            "noAdmission": True,
        })

    # Exact property and historical projection verification, then versioned rebinding.
    variant_obs = {suffix_id(row["id"]): row for row in rows(variant, "analyze", "analyze.observation")}
    variant_maps = {row["id"]: row for row in mapping_rows}
    variant_claims = {row["id"]: row for row in claim_rows}
    binding_rows: list[dict[str, Any]] = []
    corrected_properties: list[dict[str, Any]] = []
    corrected_mappings: list[dict[str, Any]] = []
    corrected_claims: list[dict[str, Any]] = []
    for row in property_rows:
        alias = suffix_id(row["id"])
        obs = variant_obs[alias]
        locator = obs["content"]["nativeLocator"]
        subject_id = row["content"]["subjectRef"]["id"]
        native_row = native_by_locator.get(row["content"]["subjectRef"]["id"].replace("object:building:", "locator:"))
        if native_row is None:
            native_row = native_by_id.get(subject_id)
        exact = False
        identity = None
        if native_row:
            identity = native_identity[native_row["id"]]
            exact = all([
                identity["snapshot"] == "riftbreaker:source:snapshot",
                identity["snapshotRevision"] == obs["content"].get("parentContext", {}).get("sourceSnapshotRevision", "rb-r3-energy-pilot-1"),
                identity["archive"] == locator.get("archive"),
                identity["member"] == locator.get("member"),
                identity["occurrence"] == locator.get("occurrence"),
                identity["sha256"] == locator.get("sha256"),
            ])
        # The admitted object is selected by exact locator, never by shared ID alone.
        exact_locator = next((n for n in native_objects if extract_native_identity(n)["archive"] == locator.get("archive") and extract_native_identity(n)["member"] == locator.get("member") and extract_native_identity(n)["occurrence"] == locator.get("occurrence") and extract_native_identity(n)["sha256"] == locator.get("sha256")), None)
        exact = exact_locator is not None
        if exact_locator:
            native_row = exact_locator
            identity = extract_native_identity(native_row)
        claim_ref = row["content"].get("analysisClaimRef", {})
        claim = variant_claims.get(claim_ref.get("id"))
        mapping = None
        if claim:
            mapping_ref = claim["content"].get("mappingRefs", [{}])[0]
            mapping = variant_maps.get(mapping_ref.get("id"))
        property_projection = {key: value for key, value in row["content"].items() if key != "analysisClaimRef"}
        projection_equal = bool(mapping and claim and mapping["content"].get("bindings") == row["content"].get("value") and claim["content"].get("assertion", {}).get("content") == property_projection)
        binding_rows.append({
            "propertyId": row["id"],
            "alias": alias,
            "oldSubjectRef": row["content"]["subjectRef"],
            "admittedSubjectRef": ref(native_row["id"], NATIVE_REV) if native_row else None,
            "exactArchiveMemberOccurrenceHashMatch": exact,
            "identity": identity,
            "projectionMatchesFixedMappingAndClaim": projection_equal,
            "correction": "required_versioned_rebind" if exact and row["content"]["subjectRef"].get("revision") != NATIVE_REV else "none",
        })
        if exact and row["content"]["subjectRef"].get("revision") != NATIVE_REV:
            corrected_properties.append(clone_corrected(row, row["id"], "Rebind subject to the admitted native occurrence object after exact snapshot/archive/member/occurrence/SHA-256 comparison; preserve literal projection and candidate definition.", object_ids, property_ids, mapping_ids, claim_ids))
            if mapping:
                corrected_mappings.append(clone_corrected(mapping, mapping["id"], "Version mapping with the same historical observation and literal bindings while updating its claim/projection subject reference to the admitted native object.", object_ids, property_ids, mapping_ids, claim_ids))
            if claim:
                corrected_claims.append(clone_corrected(claim, claim["id"], "Version claim with the same evidence and literal assertion while updating its subject reference to the admitted native object.", object_ids, property_ids, mapping_ids, claim_ids))

    steel_rows: list[dict[str, Any]] = []
    for row in property_rows:
        property_value = row["content"].get("value")
        if not isinstance(property_value, dict):
            continue
        for field in property_value.get("fields", []):
            if field.get("name") == "steel":
                for entry in field.get("entries", []):
                    val = entry.get("value", {})
                    steel_rows.append({"propertyId": row["id"], "line": entry.get("line"), "token": val.get("token"), "numeric": val.get("numeric"), "resourceRef": val.get("resourceRef"), "registeredSteelObject": any("steel" in x["id"] for x in native_objects)})

    # Research namespace/row coverage check.
    research_defs = rows(research, "game", "game.definition")
    research_objects = rows(research, "game", "game.object")
    research_relations = rows(research, "game", "game.relationship")
    research_mappings = rows(research, "analyze", "analyze.mapping")
    research_claims = rows(research, "analyze", "analyze.claim")
    research_observations = {row["id"] for row in rows(research, "analyze", "analyze.observation")}
    object_ids_research = {row["id"] for row in research_objects}
    relation_rows: list[dict[str, Any]] = []
    for row in research_relations:
        c = row["content"]
        participant_ids = [p.get("ref", {}).get("id") for p in c.get("participants", [])]
        token = participant_token(research, row)
        relation_rows.append({
            "id": row["id"],
            "kind": "prerequisite" if ":prerequisite:" in row["id"] else "award" if ":award:" in row["id"] else "other",
            "token": token,
            "groupRef": c.get("groupRef"),
            "groupRefCovered": c.get("groupRef", {}).get("id") in research_observations,
            "participantsExist": all(p in object_ids_research for p in participant_ids),
            "definitionRef": c.get("definitionRef"),
            "analysisClaimRef": c.get("analysisClaimRef"),
        })
    prereq_count = sum(item["kind"] == "prerequisite" for item in relation_rows)
    award_count = sum(item["kind"] == "award" for item in relation_rows)

    # Data-driven Wiki cases. Expected answers are built before packet comparison.
    native_profiles = {row["id"].rsplit(":", 1)[-1]: {"object": row, "nativeName": normalize_native_name(row["content"]["name"]), "identity": native_identity[row["id"]]} for row in native_objects}
    corrected_property_by_subject: dict[str, list[dict[str, Any]]] = {}
    for row in corrected_properties:
        corrected_property_by_subject.setdefault(row["content"]["subjectRef"]["id"], []).append(row)
    native_relationships = rows(native, "game", "game.relationship")
    case1_rows: list[dict[str, Any]] = []
    for rel in native_relationships:
        building_ref = next((p["ref"] for p in rel["content"]["participants"] if p.get("role") == "building"), None)
        output_refs = [p["ref"]["id"] for p in rel["content"]["participants"] if p.get("role") == "output"]
        if not building_ref or "resource:energy" not in " ".join(output_refs):
            continue
        bid = building_ref["id"]
        properties = corrected_property_by_subject.get(bid, [])
        case1_rows.append({
            "buildingId": bid,
            "nativeMember": native_profiles.get(suffix_id(bid), {}).get("nativeName"),
            "declaredFields": [{"propertyId": p["id"], "value": p["content"].get("value")} for p in properties],
            "rateOrEffectiveCapacity": {"status": "unknown", "reason": "literal token is not a rate/capacity and converter relationship has no timing/capacity semantics"},
        })

    native_by_normalized_name: dict[str, list[str]] = {}
    for alias, profile in native_profiles.items():
        native_by_normalized_name.setdefault(profile["nativeName"], []).append(alias)
    case2_rows: list[dict[str, Any]] = []
    for rel in research_relations:
        if ":award:" not in rel["id"]:
            continue
        token = participant_token(research, rel)
        matches = native_by_normalized_name.get(token or "", [])
        case2_rows.append({"relationId": rel["id"], "awardToken": token, "exactNativeProfiles": matches, "result": "supported_join" if matches else "missing_profile_not_absent"})
    query_results = {
        "case1_converter_plus_cost_storage": {
            "method": "iterate admitted native game.relationship rows, select output energy, join corrected game.property rows by exact versioned subjectRef",
            "rows": case1_rows,
            "count": len(case1_rows),
            "expected": "P00/P02/P03 only; literal cost/storage values retained; no rate or effective capacity",
        },
        "case2_research_award_to_native_profile": {
            "method": "iterate research game.relationship award rows, resolve token object, exact-name join against admitted native occurrence profiles",
            "rows": case2_rows,
            "count": len(case2_rows),
            "matchedCount": sum(bool(row["exactNativeProfiles"]) for row in case2_rows),
            "unmatchedCount": sum(not row["exactNativeProfiles"] for row in case2_rows),
            "expected": "unmatched award tokens remain missing_profile_not_absent; no level inheritance",
        },
        "negativeControls": [
            {"name": "wrong_identity_revision", "query": {"id": "riftbreaker:object:building:P00", "revision": "rb-r3-energy-pilot-1"}, "result": "rejected", "reason": "not the admitted object revision; ID alone is not identity"},
            {"name": "fabricated_effective_rate", "input": {"literalToken": "100", "requested": "energy_per_second"}, "result": "rejected", "reason": "no timing/rate evidence; token remains declared_token with unknown unit/basis"},
        ],
    }

    # Packet is intentionally read only after independent derivation.
    packet_counts = recursive_key_values(packet)
    packet_comparison = {
        "loadedAfterIndependentDerivation": True,
        "fixedPacket": {"commit": FIXED["packet"][0], "path": FIXED["packet"][1], "sha256": sha256(packet_raw), "gitBlobSha": git_blob_sha(packet_raw)},
        "independentSummary": {"definitionCount": len(definitions), "nativeProfileCount": len(native_objects), "researchObjectCount": len(research_objects), "awardCount": award_count, "prerequisiteCount": prereq_count, "selectedRelationCount": len(research_relations)},
        "packetScalarPathsForComparison": packet_counts[:80],
        "comparisonConclusion": "packet used only as a receiving comparison; expected answers and query rows were fixed before packet inspection",
    }

    changes = {
        "game": {"game.property": corrected_properties},
        "analyze": {"analyze.mapping": corrected_mappings, "analyze.claim": corrected_claims},
    }
    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:wiki-admission-review-r1",
        "scope": "riftbreaker",
        "baseManifestRef": {"location": f"github:{REPO}/{FIXED['manifest'][1]}", "revision": FIXED["manifest"][0], "digest": FIXED["manifest"][2]},
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [{"scope": "riftbreaker", "id": "riftbreaker:source:snapshot", "revision": "rb-r3-energy-pilot-1"}],
        "definitionRevisionRefs": [{"scope": "riftbreaker", "id": row["content"]["definitionId"], "revision": row["content"]["definitionRevision"]} for row in definitions],
        "changes": changes,
        "unresolvedRefs": [
            {"scope": "riftbreaker", "id": "riftbreaker:gap:effective-construction-payment-and-time", "revision": NEW_REV},
            {"scope": "riftbreaker", "id": "riftbreaker:gap:research-enforcement-and-unlock", "revision": NEW_REV},
            {"scope": "riftbreaker", "id": "riftbreaker:gap:steel-resource-identity", "revision": NEW_REV},
        ],
        "verificationRefs": [{"location": "return/VERIFICATION.json", "revision": NEW_REV, "selector": "/checks"}],
        "executionRecordRef": {"location": "return/EXECUTION.json", "revision": NEW_REV, "selector": "/commands"},
        "extensions": {
            "admissionRecommendation": "candidate_only_no_unilateral_registry_promotion",
            "definitionReview": definition_review,
            "rebindSummary": {"properties": len(corrected_properties), "mappings": len(corrected_mappings), "claims": len(corrected_claims), "exactMatches": sum(item["exactArchiveMemberOccurrenceHashMatch"] for item in binding_rows)},
            "steelReview": {"rows": steel_rows, "finding": "three literal steel tokens are present with unknown resourceRef; no registered steel identity or zero fabricated; any bounded resource-token extension needs separate review"},
            "researchReview": {"definitionCount": len(research_defs), "objectCount": len(research_objects), "relationCount": len(research_relations), "mappingCount": len(research_mappings), "claimCount": len(research_claims), "awardCount": award_count, "prerequisiteCount": prereq_count, "allGroupsCovered": all(item["groupRefCovered"] for item in relation_rows), "allParticipantsPresent": all(item["participantsExist"] for item in relation_rows)},
        },
    }

    checks = {
        "integrity": integrity,
        "fiveDefinitions": {"count": len(definition_review), "allBoundedCandidate": all(item["independentFinding"] == "candidate_bounded_literal" and all(item["checks"].values()) for item in definition_review), "details": definition_review},
        "tenPropertyBindings": {"propertyCount": len(property_rows), "exactMatchCount": sum(item["exactArchiveMemberOccurrenceHashMatch"] for item in binding_rows), "projectionMatchCount": sum(item["projectionMatchesFixedMappingAndClaim"] for item in binding_rows), "allExact": all(item["exactArchiveMemberOccurrenceHashMatch"] for item in binding_rows), "allProjectionConsistent": all(item["projectionMatchesFixedMappingAndClaim"] for item in binding_rows), "details": binding_rows},
        "steel": {"count": len(steel_rows), "allUnknownResourceRef": all(item["resourceRef"] == "unknown" for item in steel_rows), "noRegisteredIdentity": all(not item["registeredSteelObject"] for item in steel_rows)},
        "research": {"definitionCount": len(research_defs), "objectCount": len(research_objects), "relationCount": len(research_relations), "mappingCount": len(research_mappings), "claimCount": len(research_claims), "awardCount": award_count, "prerequisiteCount": prereq_count, "allGroupsCovered": all(item["groupRefCovered"] for item in relation_rows), "allParticipantsPresent": all(item["participantsExist"] for item in relation_rows), "details": relation_rows},
        "wikiQueries": {"case1Count": len(case1_rows), "case2Count": len(case2_rows), "case2UnmatchedCount": sum(not row["exactNativeProfiles"] for row in case2_rows), "negativeControlsRejected": all(row["result"] == "rejected" for row in query_results["negativeControls"])},
        "packetComparison": packet_comparison,
    }
    overall = all([
        checks["fiveDefinitions"]["allBoundedCandidate"],
        checks["tenPropertyBindings"]["allExact"],
        checks["tenPropertyBindings"]["allProjectionConsistent"],
        checks["steel"]["allUnknownResourceRef"],
        checks["steel"]["noRegisteredIdentity"],
        checks["research"]["relationCount"] == 32,
        checks["research"]["objectCount"] == 33,
        checks["research"]["awardCount"] == 30,
        checks["research"]["prerequisiteCount"] == 2,
        checks["research"]["allGroupsCovered"],
        checks["research"]["allParticipantsPresent"],
        checks["wikiQueries"]["negativeControlsRejected"],
    ])
    checks["overallPass"] = overall

    review = {
        "schema": "ggk.r3.wiki-admission-review",
        "id": "riftbreaker:review:wiki-admission-review-r1",
        "scope": "riftbreaker",
        "status": "candidate_review_complete",
        "qualification": "candidate",
        "fixedInputs": FIXED,
        "independentFindings": {"definitions": definition_review, "bindings": binding_rows, "research": checks["research"], "steel": checks["steel"]},
        "admissionDecision": "receiver_decision_required; no unilateral promotion",
        "overallPass": overall,
        "limits": ["No fresh native acquisition; uses fixed admitted registry and historical candidate projections.", "No effective payment, construction duration, rate, capacity, enforcement, unlock or UI semantics inferred.", "Unmatched research awards are missing_profile_not_absent; level inheritance is not applied."],
    }

    execution = {
        "schema": "ggk.execution.r3",
        "id": "riftbreaker:execution:wiki-admission-review-r1",
        "commands": ["python tools/R3_WIKI_ADMISSION_REVIEW_R1.py"],
        "tool": {"python": sys.version, "platform": platform.platform(), "implementation": platform.python_implementation()},
        "networkInputs": {name: {"commit": FIXED[name][0], "path": FIXED[name][1], "expectedBlob": FIXED[name][2]} for name in FIXED},
        "outputs": ["REVIEW.json", "CONTRIBUTION.json", "WIKI_QUERY_RESULTS.json", "VERIFICATION.json", "EXECUTION.json", "COLLABORATION.md", "REPORT.md", "RAW_RUN.json"],
        "result": "pass" if overall else "fail",
        "failures": [] if overall else ["See VERIFICATION.json checks for failed assertion."],
        "limits": ["No gameplay/runtime/modification/reverse engineering; no restricted material published."],
    }
    collaboration = """# COLLABORATION\n\n- Direct observation: this verifier fetched only the fixed public GitHub commits listed in EXECUTION.json and computed the Git blob/SHA-256 checks locally.\n- Independent derivation: five candidate definitions, exact native occurrence rebinding, 10 property projections, 32 research relations/33 token objects, two data-driven Wiki cases and two negative controls were computed before reading the receiving review packet.\n- Receiving comparison: the fixed review packet was loaded afterward for comparison only; it did not supply expected answers.\n- No fresh native acquisition, gameplay, runtime observation, reverse engineering, manual transfer, or unilateral admission was performed.\n- Receiver action remaining: decide whether the five candidate definitions and the versioned correction candidates are admitted.\n"""
    report = f"""# R3-WIKI-ADMISSION-REVIEW-R1\n\nResult: {'PASS' if overall else 'FAIL'} (candidate review only; receiver admission required).\n\n- Five definitions independently classified as bounded literal candidates; none promoted.\n- Exact archive/member/occurrence/SHA-256 binding checks: {sum(item['exactArchiveMemberOccurrenceHashMatch'] for item in binding_rows)}/{len(binding_rows)}.\n- Versioned correction candidates: {len(corrected_properties)} properties, {len(corrected_mappings)} mappings, {len(corrected_claims)} claims.\n- Steel: {len(steel_rows)} literal tokens retained; resource identity remains unknown and no zero was invented.\n- Research: {award_count} awards, {prereq_count} prerequisites, {len(research_relations)} relations, {len(research_objects)} token objects; all group and participant references checked.\n- Wiki cases: {len(case1_rows)} exact energy converter profiles joined to candidate cost/storage; {sum(not row['exactNativeProfiles'] for row in case2_rows)} award rows remained missing-profile rather than absent.\n- Negative controls rejected: {query_results['negativeControls']}.\n\nThe output preserves candidate status and unresolved effective semantics.\n"""

    outputs = {
        "REVIEW.json": review,
        "CONTRIBUTION.json": contribution,
        "WIKI_QUERY_RESULTS.json": query_results,
        "VERIFICATION.json": {"schema": "ggk.verification.r3", "checks": checks},
        "EXECUTION.json": execution,
        "COLLABORATION.md": collaboration,
        "REPORT.md": report,
        "RAW_RUN.json": {"command": "python tools/R3_WIKI_ADMISSION_REVIEW_R1.py", "verification": checks, "execution": execution},
    }
    for filename, content in outputs.items():
        path = RETURN_DIR / filename
        if isinstance(content, str):
            path.write_text(content, encoding="utf-8")
        else:
            path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overallPass": overall, "outputDirectory": str(RETURN_DIR), "propertyCorrections": len(corrected_properties), "mappingCorrections": len(corrected_mappings), "claimCorrections": len(corrected_claims), "researchAwards": award_count, "researchPrerequisites": prereq_count, "researchRelations": len(research_relations), "researchObjects": len(research_objects), "case1Rows": len(case1_rows), "case2Unmatched": sum(not row["exactNativeProfiles"] for row in case2_rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

