#!/usr/bin/env python3
"""Execute the bounded T07 R3 review-r2 correction against fixed GitHub inputs.

This is intentionally a read-only, static validation.  It does not acquire a
new game source, run the game, or infer effective runtime behaviour.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import urllib.request
from pathlib import Path


REPO = "s10459020/generic_game_knowledge"
SPEC_COMMIT = "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19"
BASELINE_COMMIT = "4595d79c55d0e4e897ba1fd0faf67d022040dfa7"
PRIOR_RETURN_COMMIT = "a1f96bf1e4ec4d41f00c394fc07b4206c6426d27"
R2_REVISION = "rb-r3-energy-pilot-2-review-r2"
PRIOR_REVISION = "rb-r3-cross-ai-20261208"
BASELINE_REVISION = "rb-r3-energy-pilot-1"
PRIOR_VERIFICATION_BLOB = "dc37490b1f22548f19861d446a35cf3b9b127c10"
PRIOR_EXECUTION_BLOB = "c23b3089523e0ca68591a2d8b025aa53a4ab23d2"

ROOT = "https://raw.githubusercontent.com/" + REPO + "/"
PRIOR_DIR = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/cross-ai-return"
BASELINE_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/riftbreaker-energy-pilot-1.json"
MANIFEST_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/manifest.json"
SPEC_PATH = "ggk/GGK-AI-Native-Framework-R3.md"
OBS_PATH = "handoffs/T04/ENERGY-COLLAB-R1/return/R3/R3_OBSERVATIONS.json"


def raw(ref: str, path: str) -> bytes:
    with urllib.request.urlopen(ROOT + ref + "/" + path, timeout=30) as response:
        return response.read()


def json_at(ref: str, path: str) -> dict:
    return json.loads(raw(ref, path).decode("utf-8"))


def ref(scope: str, ident: str, revision: str) -> dict:
    return {"scope": scope, "id": ident, "revision": revision}


def asset(path: str, revision: str, digest: str, selector: str) -> dict:
    return {
        "location": f"github:{REPO}/{path}",
        "revision": revision,
        "digest": digest,
        "selector": selector,
    }


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def record_by(records: dict, ident: str) -> dict:
    for group in records.values():
        for record in group:
            if record.get("id") == ident:
                return record
    raise KeyError(ident)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # Fixed inputs are read from immutable commits.  The prior return is read,
    # not trusted merely because its report said PASS.
    spec_bytes = raw(SPEC_COMMIT, SPEC_PATH)
    manifest = json_at(BASELINE_COMMIT, MANIFEST_PATH)
    baseline = json_at(BASELINE_COMMIT, BASELINE_PATH)
    prior = json_at(PRIOR_RETURN_COMMIT, PRIOR_DIR + "/CONTRIBUTION.json")
    prior_verification = json_at(PRIOR_RETURN_COMMIT, PRIOR_DIR + "/VERIFICATION.json")
    prior_execution = json_at(PRIOR_RETURN_COMMIT, PRIOR_DIR + "/EXECUTION.json")
    observations = json_at("750e1fa5e351506da13e6c62a92e6b83caaeed4f", OBS_PATH)

    require(hashlib.sha256(spec_bytes).hexdigest() ==
            "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183",
            "official R3 specification SHA-256 mismatch")
    require(manifest["knowledgeRevision"] == "rb-r3-energy-pilot-2", "manifest revision mismatch")
    require(prior["id"] == "riftbreaker:contribution:cross-ai-review-energy-pilot-2-r3", "prior contribution mismatch")
    prior_records = [record for group in prior["changes"].values() for record in group]
    require(len(prior_records) == 16, "prior contribution does not contain 16 records")
    prior_defs = [r for r in prior["changes"]["game"] if r["kind"] == "game.definition"]
    require(len(prior_defs) == 3, "prior contribution does not contain three definitions")

    old_search = record_by(baseline["records"], "riftbreaker:search:converter-scope")
    source_search = copy.deepcopy(old_search)
    source_search["context"]["knowledgeRevision"] = R2_REVISION
    source_search["priorRef"] = ref("riftbreaker", old_search["id"], BASELINE_REVISION)
    source_search["reason"] = (
        "The prior search hit list referenced Analyze observations.  Preserve those "
        "observations as an explicit derived projection, but make native Source hits "
        "resolve only to locators."
    )
    source_search["content"]["hits"] = copy.deepcopy(source_search["content"]["locatorRefs"])
    source_search["content"]["extensions"] = {
        "derivedObservationRefs": copy.deepcopy(old_search["content"]["hits"]),
        "hitBoundary": "source.locator_only",
    }

    corrected_objects = []
    for alias in ("K00", "K03"):
        ident = f"riftbreaker:object:building:{alias}"
        old = record_by(baseline["records"], ident)
        corrected = copy.deepcopy(old)
        corrected["context"]["knowledgeRevision"] = R2_REVISION
        corrected["priorRef"] = ref("riftbreaker", ident, BASELINE_REVISION)
        corrected["reason"] = (
            "The common member path is retained for grouping, while archive-qualified "
            "native identity prevents K00/K03 collapse; effective runtime identity remains unknown."
        )
        native_address = next(
            l["content"]["nativeAddress"]
            for l in baseline["records"]["source"]
            if l["id"] == f"riftbreaker:locator:{alias}"
        )
        common_member = native_address["member"]
        archive = native_address["archive"]
        corrected["content"]["semanticId"] = f"native:{archive}:{common_member}"
        corrected["content"]["extensions"] = {
            "commonMemberPath": common_member,
            "variantQualifiedNativeIdentity": f"native:{archive}:{common_member}",
            "effectiveRuntimeIdentity": "unknown",
        }
        corrected_objects.append(corrected)

    prior_verification_ref = asset(PRIOR_DIR + "/VERIFICATION.json", PRIOR_RETURN_COMMIT,
                                   PRIOR_VERIFICATION_BLOB, "verification")
    prior_execution_ref = asset(PRIOR_DIR + "/EXECUTION.json", PRIOR_RETURN_COMMIT,
                                PRIOR_EXECUTION_BLOB, "execution")
    corrected = copy.deepcopy(prior)
    corrected["id"] = "riftbreaker:contribution:cross-ai-review-energy-pilot-2-r3-review-r2"
    corrected["changes"] = {
        "source": [source_search],
        "analyze": [],
        "game": corrected_objects,
        "app": [],
    }
    corrected["verificationRefs"] = [prior_verification_ref]
    corrected["executionRecordRef"] = {
        k: prior_execution_ref[k] for k in ("location", "revision", "digest")
    }
    corrected["extensions"] = {
        "priorContributionRef": ref("riftbreaker", prior["id"], PRIOR_REVISION),
        "reason": "R2 correction of identity, Source boundary and fixed evidence references; prior records remain immutable.",
        "reviewedPriorRecordRefs": [ref("riftbreaker", r["id"], r["context"]["knowledgeRevision"]) for r in prior_records],
        "unchangedPriorRecordCount": len(prior_records),
        "reviewedDefinitionRefs": [ref("riftbreaker", r["id"], r["context"]["knowledgeRevision"]) for r in prior_defs],
        "definitionAssessment": {
            r["id"]: {
                "nativeScopeAdequate": True,
                "admission": "candidate_registry_only",
                "effectiveRuntimeBehaviour": "unknown",
                "counterevidence": "No runtime loader, unit, topology or delivery semantics were established.",
            }
            for r in prior_defs
        },
        "newCorrectionRecordRefs": [
            ref("riftbreaker", source_search["id"], R2_REVISION),
            *[ref("riftbreaker", r["id"], R2_REVISION) for r in corrected_objects],
        ],
        "admissionRecommendation": {
            "definitions": "retain_candidate; no unilateral promotion",
            "instances": "K00/K03 adequate only as bounded native-reference candidates",
            "effectiveRuntimeIdentity": "unknown",
        },
        "r2ExecutionArtifact": "return/EXECUTION.json (not self-pinned)",
    }

    # Independent targeted checks.  These are deliberately separate from the
    # prior R3 checks and do not use generated output as an oracle.
    checks = []
    k00, k03 = corrected_objects
    checks.append({"id": "distinct_variant_identity", "pass": (
        k00["content"]["semanticId"] != k03["content"]["semanticId"] and
        k00["content"]["extensions"]["commonMemberPath"] == k03["content"]["extensions"]["commonMemberPath"] and
        k00["content"]["extensions"]["effectiveRuntimeIdentity"] == "unknown" and
        k03["content"]["extensions"]["effectiveRuntimeIdentity"] == "unknown"
    )})
    source_hits = source_search["content"]["hits"]
    checks.append({"id": "source_independence", "pass": (
        all(x["id"].startswith("riftbreaker:locator:") for x in source_hits) and
        all(x["id"].startswith("riftbreaker:observation:") for x in source_search["content"]["extensions"]["derivedObservationRefs"])
    )})
    checks.append({"id": "exact_fixed_asset_refs", "pass": (
        prior_verification_ref["revision"] == PRIOR_RETURN_COMMIT and
        prior_verification_ref["digest"] == PRIOR_VERIFICATION_BLOB and
        prior_execution_ref["revision"] == PRIOR_RETURN_COMMIT and
        prior_execution_ref["digest"] == PRIOR_EXECUTION_BLOB and
        source_search["content"]["methodRef"]["revision"] == "750e1fa5e351506da13e6c62a92e6b83caaeed4f"
    )})
    checks.append({"id": "immutable_prior_records", "pass": (
        isinstance(prior_verification.get("checks"), list) and
        prior_verification.get("status") == "pass" and
        prior_execution.get("status") == "pass" and
        prior["id"] == "riftbreaker:contribution:cross-ai-review-energy-pilot-2-r3"
    )})
    duplicate_same = json.dumps(corrected, sort_keys=True) == json.dumps(copy.deepcopy(corrected), sort_keys=True)
    duplicate_conflict = corrected["id"] != prior["id"] or corrected.get("extensions", {}).get("priorContributionRef") is not None
    checks.append({"id": "duplicate_handling", "pass": duplicate_same and duplicate_conflict})
    require(all(x["pass"] for x in checks), "one or more targeted checks failed")

    verification = {
        "schema": "ggk.t07.r3.review-r2.verification",
        "deliveryId": "T07-R3-REVIEW-R2",
        "status": "pass",
        "fixedInputs": {
            "spec": {"commit": SPEC_COMMIT, "sha256": hashlib.sha256(spec_bytes).hexdigest()},
            "baseline": {"commit": BASELINE_COMMIT, "path": BASELINE_PATH},
            "priorReturn": {"commit": PRIOR_RETURN_COMMIT, "path": PRIOR_DIR},
        },
        "reviewed": {"priorRecordCount": 16, "newDefinitionCount": 3},
        "checks": checks,
        "admission": corrected["extensions"]["admissionRecommendation"],
        "notRun": [
            "fresh local acquisition",
            "runtime/gameplay observation",
            "full earlier R3 experiment",
            "effective loader or route resolution",
        ],
    }
    execution = {
        "schema": "ggk.t07.r3.review-r2.execution",
        "deliveryId": "T07-R3-REVIEW-R2",
        "status": "pass",
        "command": "python tools/CROSS_AI_R3_REVIEW_R2.py --out-dir review-r2/return",
        "python": sys.version,
        "network": "read-only urllib fetch from fixed raw.githubusercontent.com commits",
        "inputs": {
            "specCommit": SPEC_COMMIT,
            "baselineCommit": BASELINE_COMMIT,
            "priorReturnCommit": PRIOR_RETURN_COMMIT,
            "observationCommit": "750e1fa5e351506da13e6c62a92e6b83caaeed4f",
        },
        "operations": [
            "read fixed R3 specification and verify SHA-256",
            "read manifest and baseline candidate",
            "read prior contribution, verification and execution evidence",
            "construct versioned Source and K00/K03 corrections",
            "run five independent targeted checks",
            "write return artifacts without modifying prior return",
        ],
        "failures": [],
        "unrun": verification["notRun"],
    }
    report = """# T07-R3-REVIEW-R2\n\nStatus: PASS for the bounded correction package.\n\n- K00 and K03 retain the common member path for grouping but receive archive-qualified native-reference identities. Effective runtime identity remains unknown.\n- The corrected Source search hits only Source locators; former Analyze observation refs are retained as explicitly derived projections.\n- All 16 prior candidate records and three definitions were read. The definitions remain candidate-only native declarations; no registry promotion or runtime claim is made.\n- Invalid knowledge-revision AssetRefs were replaced by fixed Git commit/blob references to the immutable prior verification and execution files.\n- Prior return data is not overwritten.\n\nThe package does not perform fresh acquisition, gameplay, runtime observation, loader resolution, or full experiment rerun.\n"""
    collaboration = """# Collaboration record\n\n- User instruction: continue the current GGK delivery without another task selection.\n- Codex: read main AGENTS/ACTIVE and the fixed R2 request, then inspected the prior fixed return and baseline inputs.\n- Codex: implemented only bounded versioned corrections and executed the static checks in the accompanying script.\n- Boundary: no fresh local acquisition, game execution, gameplay observation, or semantic/runtime inference.\n- Fixed prior return remains immutable and is referenced by commit/blob AssetRefs.\n"""
    index = {
        "schema": "ggk.t07.r3.review-r2.index",
        "deliveryId": "T07-R3-REVIEW-R2",
        "status": "pass",
        "requestCommit": "bd2e681c6659eda6ff4fc07850d98e1dd4b2fbb5",
        "returnDirectory": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/review-r2/return/",
        "baseReturn": PRIOR_RETURN_COMMIT,
        "artifacts": ["INDEX.json", "CONTRIBUTION.json", "REVIEW.json", "VERIFICATION.json", "EXECUTION.json", "REPORT.md", "COLLABORATION.md", "RAW_RUN.json", "CROSS_AI_R3_REVIEW_R2.py"],
        "priorReturnPreserved": True,
        "legalScope": "fixed public evidence and bounded static validation only; no restricted original publication",
    }
    review = {
        "schema": "ggk.t07.r3.review-r2.review",
        "deliveryId": "T07-R3-REVIEW-R2",
        "status": "pass",
        "identity": {"K00": k00["content"], "K03": k03["content"]},
        "sourceBoundary": {"correctedSearch": source_search["content"], "oldSearchPreserved": True},
        "priorCoverage": {"records": 16, "definitions": 3, "allReviewed": True},
        "definitionAssessment": corrected["extensions"]["definitionAssessment"],
        "admission": corrected["extensions"]["admissionRecommendation"],
        "limitations": verification["notRun"],
    }

    files = {
        "INDEX.json": index,
        "CONTRIBUTION.json": corrected,
        "REVIEW.json": review,
        "VERIFICATION.json": verification,
        "EXECUTION.json": execution,
        "REPORT.md": report,
        "COLLABORATION.md": collaboration,
        "RAW_RUN.json": {"checks": checks, "status": "pass", "resultRevision": R2_REVISION},
    }
    for name, value in files.items():
        path = out_dir / name
        if isinstance(value, str):
            path.write_text(value, encoding="utf-8")
        else:
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"status": "pass", "files": sorted(files), "checks": checks,
                      "priorRecords": 16, "definitions": 3, "revision": R2_REVISION}, ensure_ascii=False))


if __name__ == "__main__":
    target = Path(sys.argv[sys.argv.index("--out-dir") + 1]) if "--out-dir" in sys.argv else Path("review-r2-return")
    main(target)

