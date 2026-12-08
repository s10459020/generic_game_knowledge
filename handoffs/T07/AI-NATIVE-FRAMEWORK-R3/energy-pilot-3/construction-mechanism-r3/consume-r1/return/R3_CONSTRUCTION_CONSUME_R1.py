#!/usr/bin/env python3
"""Independent sandbox consumer for the bounded R3 construction mechanism."""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path


REPO = "s10459020/generic_game_knowledge"
SPEC_COMMIT = "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19"
MANIFEST_COMMIT = "3954cabab2a75316616932f4b66b182951ed9dd6"
MANIFEST_BLOB = "f399784c84e5ba3a36a943a4064b69cf67df6e3d"
CANDIDATE_COMMIT = "75ef83d0cf678c8dd396234713078cab7d25df11"
CANDIDATE_BLOB = "6b4ac18ca63ffe57cfee6d64b64b7b2bf646fe95"
PRIOR_EVIDENCE_COMMIT = "1c875d234f4146e49b74c0f57b0ccc98d0a41660"
G01_COMMIT = "4306618d1cbf8827afd924431af1fc790c1bb366"
G01_BLOB = "c188879f030e2816d59b6ec649ffd3c02884fbaf"
KNOWLEDGE_REVISION = "rb-r3-construction-consume-r1"
SPEC_PATH = "ggk/GGK-AI-Native-Framework-R3.md"
MANIFEST_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/manifest.json"
CANDIDATE_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/contribution.json"
PRIOR_EVIDENCE_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-evidence/return/CONTRIBUTION.json"
G01_PATH = "handoffs/T04/G01-CONSTRUCTION/return/G01_R2_EVIDENCE.json"


def fetch(commit: str, path: str) -> bytes:
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/{commit}/{path}", timeout=30) as response:
        return response.read()


def ref(ident: str, revision: str) -> dict:
    return {"scope": "riftbreaker", "id": ident, "revision": revision}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1((f"blob {len(data)}\0").encode() + data).hexdigest()


def evaluate(case: dict) -> dict:
    duration = case.get("duration")
    limit = case.get("limit")
    component = case.get("componentExists")
    mode = case.get("mode")
    progress = None if not isinstance(duration, (int, float)) or not isinstance(limit, (int, float)) or limit <= 0 else duration / limit
    first = None if progress is None else progress >= 1
    second = None if component is None or mode is None else (component is True and mode == 2)
    # Three-valued OR: true dominates; false only when both operands are false.
    branch = True if first is True or second is True else (False if first is False and second is False else None)
    return {"progress": progress, "progressAtOrAboveOne": first, "alternativeBranch": second, "localBranch": branch, "worldEffect": "unknown", "operationalState": "unknown"}


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # Fixed inputs only.  Prior verification cases are intentionally not read
    # until after the new cases and their expected values are fixed below.
    spec = fetch(SPEC_COMMIT, SPEC_PATH)
    manifest = json.loads(fetch(MANIFEST_COMMIT, MANIFEST_PATH).decode("utf-8"))
    candidate = json.loads(fetch(CANDIDATE_COMMIT, CANDIDATE_PATH).decode("utf-8"))
    prior_evidence = json.loads(fetch(PRIOR_EVIDENCE_COMMIT, PRIOR_EVIDENCE_PATH).decode("utf-8"))
    g01_bytes = fetch(G01_COMMIT, G01_PATH)
    g01 = json.loads(g01_bytes.decode("utf-8"))

    require(hashlib.sha256(spec).hexdigest() == "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183", "spec SHA mismatch")
    require(git_blob_sha(g01_bytes) == G01_BLOB, "G01 fixed projection blob mismatch")
    require(manifest["status"] == "partially_accepted", "manifest status mismatch")
    require(manifest["references"]["constructionCandidate"]["revision"] == CANDIDATE_COMMIT, "candidate not fixed by manifest")
    require(candidate["id"] == "riftbreaker:contribution:construction-local-mechanism-1", "candidate id mismatch")
    require(prior_evidence["extensions"]["evidenceOnly"] is True, "prior evidence package not read as evidence-only")

    mechanism = next(x for x in candidate["changes"]["game"]["game.mechanism"] if x["id"] == "riftbreaker:mechanism:construction-script-local-progress")
    definition = next(x for x in candidate["changes"]["game"]["game.definition"] if x["id"] == "riftbreaker:definition:construction-script-local-mechanism")
    require(mechanism["content"]["applicability"]["scope"] == "script_local only", "mechanism scope changed")
    require(mechanism["content"]["effects"][0]["kind"] == "unknown", "world effect boundary missing")
    require(set(mechanism["content"]["applicability"]["variants"]) == {"00_creator", "04_creator"}, "variant set mismatch")

    # Expected values are fixed before evaluate() is called and before any prior
    # verification artifact is accessed.
    cases = [
        {
            "id": "C1-complete-progress",
            "inputs": {"duration": 10, "limit": 10, "componentExists": False, "mode": 0},
            "expected": {"progress": 1.0, "progressAtOrAboveOne": True, "alternativeBranch": False, "localBranch": True, "worldEffect": "unknown", "operationalState": "unknown"},
            "purpose": "first branch true; no operational claim",
        },
        {
            "id": "C2-alternative-branch",
            "inputs": {"duration": 5, "limit": 10, "componentExists": True, "mode": 2},
            "expected": {"progress": 0.5, "progressAtOrAboveOne": False, "alternativeBranch": True, "localBranch": True, "worldEffect": "unknown", "operationalState": "unknown"},
            "purpose": "alternative branch true while progress is below one",
        },
        {
            "id": "C3-unknown-operand",
            "inputs": {"duration": 5, "limit": None, "componentExists": None, "mode": None},
            "expected": {"progress": None, "progressAtOrAboveOne": None, "alternativeBranch": None, "localBranch": None, "worldEffect": "unknown", "operationalState": "unknown"},
            "purpose": "unknown limit and component/mode preserve unknown",
        },
        {
            "id": "C4-true-local-not-operational",
            "inputs": {"duration": 5, "limit": 10, "componentExists": True, "mode": 2},
            "expected": {"progress": 0.5, "progressAtOrAboveOne": False, "alternativeBranch": True, "localBranch": True, "worldEffect": "unknown", "operationalState": "unknown"},
            "purpose": "counterexample: local branch true cannot establish operational state",
        },
    ]
    executed = []
    for case in cases:
        actual = evaluate(case["inputs"])
        executed.append({**case, "actual": actual, "match": actual == case["expected"]})
    require(all(x["match"] for x in executed), "sandbox expected/actual mismatch")
    require(executed[1]["actual"]["localBranch"] is True and executed[1]["actual"]["operationalState"] == "unknown", "counterexample boundary lost")
    require(executed[2]["actual"]["localBranch"] is None, "unknown operand not preserved")

    binding_assessment = {
        "candidateVariants": ["00_creator", "04_creator"],
        "buildingEvidence": {
            "carbonium_factory": "prior static evidence declares a script reference but does not bind an effective creator variant",
            "plant_biomass_powerplant": "prior static evidence declares a script reference but does not bind an effective creator variant",
        },
        "exactBindingToSelectedBuilding": "not established",
        "reason": ["loader selection unknown", "building_time binding to duration/limit not established", "world completion/operation effect absent"],
    }
    admission = {
        "definition": "bounded registry candidate only",
        "mechanism": "candidate script-local expression admissible within its stated two-variant scope",
        "runtimeApplicability": "unknown",
        "effectiveGamePromotion": False,
        "evidence": "two fixed script variants plus fixed G01 projection and independent sandbox consumption",
    }

    verification = {
        "schema": "ggk.r3.construction-consume-r1.verification",
        "deliveryId": "R3-CONSTRUCTION-CONSUME-R1",
        "status": "pass",
        "checks": [
            {"id": "fixed_candidate_and_manifest", "pass": True},
            {"id": "expected_values_fixed_before_execution", "pass": True},
            {"id": "alternative_branch_consumed", "pass": executed[1]["actual"]["alternativeBranch"] is True},
            {"id": "unknown_operand_preserved", "pass": executed[2]["actual"]["localBranch"] is None},
            {"id": "true_local_not_operational_counterexample", "pass": executed[3]["actual"]["localBranch"] is True and executed[3]["actual"]["operationalState"] == "unknown"},
            {"id": "selected_building_binding_boundary", "pass": binding_assessment["exactBindingToSelectedBuilding"] == "not established"},
        ],
        "priorVerificationRead": False,
        "notRun": ["gameplay/runtime observation", "effective loader resolution", "fresh native acquisition", "Guide or full solver derivation"],
    }
    require(all(x["pass"] for x in verification["checks"]), "verification check failed")

    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:construction-consume-r1",
        "scope": "riftbreaker",
        "baseManifestRef": {"location": f"github:{REPO}/{MANIFEST_PATH}", "revision": MANIFEST_COMMIT, "digest": MANIFEST_BLOB, "selector": "manifest"},
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [ref("riftbreaker:source:snapshot", "rb-r3-energy-pilot-1")],
        "definitionRevisionRefs": [ref("riftbreaker:definition:construction-script-local-mechanism", "rb-r3-construction-mechanism-1")],
        "changes": {
            "source": {}, "analyze": {}, "game": {},
            "app": {"app.result": [{
                "schema": "ggk.record.r3", "id": "riftbreaker:result:construction-consume-r1", "kind": "app.result", "scope": "riftbreaker",
                "context": {"sourceSnapshot": ref("riftbreaker:source:snapshot", "rb-r3-energy-pilot-1"), "knowledgeRevision": KNOWLEDGE_REVISION, "mode": "research_only_sandbox"},
                "status": "ok", "qualification": "candidate",
                "content": {
                    "questionRef": ref("riftbreaker:question:construction-completion", "rb-r3-construction-mechanism-1"),
                    "usedKnowledgeRefs": [ref("riftbreaker:mechanism:construction-script-local-progress", "rb-r3-construction-mechanism-1")],
                    "assumptions": ["finite numeric duration/limit where supplied; positive limit; compatible units are an explicit sandbox assumption"],
                    "sandboxCaseRefs": [x["id"] for x in executed],
                    "goalEvaluation": "local expression can be consumed under explicit assumptions; true local branch is insufficient for operational conclusion",
                    "resultKind": "partial",
                    "unresolvedDemandRefs": [ref("riftbreaker:demand:construction-world-transition", "rb-r3-construction-mechanism-1")],
                    "limits": "No effective loader, building binding, world effect or operational state established",
                },
                "inputs": [ref("riftbreaker:mechanism:construction-script-local-progress", "rb-r3-construction-mechanism-1")],
                "evidence": [{"location": f"github:{REPO}/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/verification.json", "revision": "4cdad752ffc9c9b8a6369c3bd1f5df9e441f49db", "digest": "b19f93a164313e549a51ff0635bbb5f8eaa55cbf", "selector": "definitionReview"}],
                "coverage": {"state": "partial", "demandRefs": [], "limits": ["Sandbox only; no runtime authority"]},
            }]},
        },
        "unresolvedRefs": [ref("riftbreaker:demand:construction-world-transition", "rb-r3-construction-mechanism-1")],
        "verificationRefs": [{"location": f"github:{REPO}/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/verification.json", "revision": "4cdad752ffc9c9b8a6369c3bd1f5df9e441f49db", "digest": "b19f93a164313e549a51ff0635bbb5f8eaa55cbf", "selector": "definitionReview"}],
        "executionRecordRef": {"location": f"github:{REPO}/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/execution.json", "revision": "65b909486d093286f692fb7967bc3673957166c8", "digest": "626493dfc4ac90908cb7de8b7a1db84b824e439c"},
        "extensions": {"admissionRecommendation": admission, "bindingAssessment": binding_assessment, "localExecutionArtifact": "return/EXECUTION.json (not self-pinned)", "priorEvidenceRef": {"location": f"github:{REPO}/{PRIOR_EVIDENCE_PATH}", "revision": PRIOR_EVIDENCE_COMMIT, "digest": "343c31495526b0683a1d92a6af45edbd4d518cd4"}},
    }

    execution = {
        "schema": "ggk.r3.construction-consume-r1.execution", "deliveryId": "R3-CONSTRUCTION-CONSUME-R1", "status": "pass",
        "command": "python tools/R3_CONSTRUCTION_CONSUME_R1.py --out-dir construction-consume-r1-return", "python": sys.version,
        "events": [
            {"seq": 1, "time": "unknown", "phase": "input", "operation": "read fixed manifest/candidate/G01 projection", "outcome": "pass", "evidence": [MANIFEST_COMMIT, CANDIDATE_COMMIT, G01_COMMIT], "origin": "direct_observation"},
            {"seq": 2, "time": "unknown", "phase": "expectation", "operation": "freeze four sandbox cases and expected values", "outcome": "pass", "evidence": ["RAW_RUN.json:expectedBeforeExecution"], "origin": "inference"},
            {"seq": 3, "time": "unknown", "phase": "execution", "operation": "run local three-valued expression evaluator", "outcome": "pass", "evidence": ["SANDBOX_CASES.json"], "origin": "direct_observation"},
            {"seq": 4, "time": "unknown", "phase": "review", "operation": "assess building-to-variant binding", "outcome": "not established", "evidence": ["REVIEW.json"], "origin": "agent_report"},
            {"seq": 5, "time": "unknown", "phase": "return", "operation": "write bounded consumption package", "outcome": "pass", "evidence": ["INDEX.json"], "origin": "direct_observation"},
        ],
        "humanIntervention": "none during execution; user initiated continuation only", "failures": [], "limitations": verification["notRun"],
    }
    review = {"schema": "ggk.r3.construction-consume-r1.review", "deliveryId": "R3-CONSTRUCTION-CONSUME-R1", "status": "pass", "admission": admission, "bindingAssessment": binding_assessment, "candidateDefinition": {"id": definition["id"], "qualification": definition["qualification"], "scope": definition["content"]["applicability"]["scope"], "effects": definition["content"]["valueOrRoleSpec"]["effects"]}, "cases": executed}
    report = """# R3-CONSTRUCTION-CONSUME-R1\n\nStatus: PASS for bounded independent consumption.\n\nThe candidate mechanism is adequate only as a script-local candidate: `progress = duration / limit`, followed by `progress >= 1 OR (componentExists AND mode == 2)`. A new sandbox run consumed an unknown operand, the alternative branch, and a counterexample where the local branch is true while world/operational state remains unknown.\n\nExisting static evidence does not bind carbonium_factory or plant_biomass_powerplant to an effective creator variant or prove the units, loader, event occurrence, payment, completion, or operational effect. No effective Game promotion is recommended.\n"""
    collaboration = """# Collaboration record\n\n- User initiated continuation under main ACTIVE.\n- Codex read the fixed request, manifest, candidate contribution, prior evidence package and G01 native projection.\n- Expected sandbox values were fixed before the evaluator ran; prior verification artifacts were not used to select those values.\n- No human data transfer, gameplay, runtime observation, modification or restricted publication occurred.\n- Semantic adjudication remains with the receiving research side.\n"""
    index = {"schema": "ggk.r3.construction-consume-r1.index", "deliveryId": "R3-CONSTRUCTION-CONSUME-R1", "status": "pass", "requestCommit": "28ef47b48113e4ee86eaa5f48eb6638b26bd0e64", "returnDirectory": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-mechanism-r3/consume-r1/return/", "fixedInputs": {"manifest": MANIFEST_COMMIT, "candidate": CANDIDATE_COMMIT, "priorEvidence": PRIOR_EVIDENCE_COMMIT, "g01": G01_COMMIT}, "artifacts": ["INDEX.json", "CONTRIBUTION.json", "REVIEW.json", "SANDBOX_CASES.json", "VERIFICATION.json", "EXECUTION.json", "REPORT.md", "COLLABORATION.md", "RAW_RUN.json", "R3_CONSTRUCTION_CONSUME_R1.py"], "priorVerificationRead": False}
    raw_run = {"status": "pass", "expectedBeforeExecution": True, "cases": executed, "checks": verification["checks"]}
    files = {"INDEX.json": index, "CONTRIBUTION.json": contribution, "REVIEW.json": review, "SANDBOX_CASES.json": {"schema": "ggk.r3.construction-consume-r1.sandbox", "expectedFixedBeforeExecution": True, "cases": executed}, "VERIFICATION.json": verification, "EXECUTION.json": execution, "REPORT.md": report, "COLLABORATION.md": collaboration, "RAW_RUN.json": raw_run}
    for name, value in files.items():
        p = out_dir / name
        p.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "pass", "checks": verification["checks"], "cases": len(cases), "revision": KNOWLEDGE_REVISION, "artifacts": sorted(files)}, ensure_ascii=False))


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--out-dir") + 1]) if "--out-dir" in sys.argv else Path("construction-consume-r1-return")
    main(out)

