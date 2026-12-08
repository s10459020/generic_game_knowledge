#!/usr/bin/env python3
"""Bounded R3 construction evidence extraction from fixed public projections."""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path


REPO = "s10459020/generic_game_knowledge"
SPEC_COMMIT = "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19"
MANIFEST_COMMIT = "497263c230270aebc40ef6f1d061b926230affd4"
MANIFEST_BLOB = "640283c4cb01176a5444cbb2eb51e9cfa6f56778"
R5_COMMIT = "d4986086c6d3df52ecdf8a6da7389c37d50dfba6"
R5_BLOB = "f5cac6a269c5d4df9dc31dc64fcebf47e64216f3"
OBS_REVISION = "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"
KNOWLEDGE_REVISION = "rb-r3-construction-evidence-r1"
R5_PATH = "handoffs/T15/WORKING-ENV-R5/workspace-state.json"
MANIFEST_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/manifest.json"
SPEC_PATH = "ggk/GGK-AI-Native-Framework-R3.md"


def fetch(commit: str, path: str) -> bytes:
    url = f"https://raw.githubusercontent.com/{REPO}/{commit}/{path}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def ref(ident: str, revision: str) -> dict:
    return {"scope": "riftbreaker", "id": ident, "revision": revision}


def asset(selector: str) -> dict:
    return {
        "location": f"github:{REPO}/{R5_PATH}",
        "revision": R5_COMMIT,
        "digest": R5_BLOB,
        "selector": selector,
    }


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = fetch(SPEC_COMMIT, SPEC_PATH)
    manifest = json.loads(fetch(MANIFEST_COMMIT, MANIFEST_PATH).decode("utf-8"))
    r5_bytes = fetch(R5_COMMIT, R5_PATH)
    r5 = json.loads(r5_bytes.decode("utf-8"))
    view = r5["snapshot"]["view"]
    claims = view["claims"]
    searches = r5["catalog"]["searches"]

    require(hashlib.sha256(spec).hexdigest() == "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183", "spec hash mismatch")
    raw_sha256 = hashlib.sha256(r5_bytes).hexdigest()
    git_blob = hashlib.sha1((f"blob {len(r5_bytes)}\0").encode() + r5_bytes).hexdigest()
    require(git_blob == R5_BLOB, "R5 Git blob digest mismatch")
    require(manifest["status"] == "partially_accepted", "manifest status changed")
    require(manifest["verificationRef"]["revision"] == "12ff5c0a97f6ab7ad15b7220115fdb492fa7a15d", "manifest verification ref changed")

    by_id = {c["id"]: c for c in claims}
    for required in ("M.action", "M.time", "M.complete"):
        require(required in by_id, f"missing fixed mechanism claim: {required}")
    action, timing, complete = (by_id[x] for x in ("M.action", "M.time", "M.complete"))

    construction_claims = [
        c for c in claims
        if c.get("subject") in {
            "buildings/resources/carbonium_factory",
            "buildings/energy/plant_biomass_powerplant",
        }
        and c.get("role") in {
            "construction.duration_token",
            "construction.declared_quantity.carbonium",
            "construction.declared_quantity.steel",
            "construction.require_reference",
            "implementation.script_reference",
        }
    ]
    require(len(construction_claims) >= 9, "expected fixed building construction claims not found")

    def claim_value(subject: str, role: str):
        matches = [c for c in construction_claims if c["subject"] == subject and c["role"] == role]
        require(matches, f"missing claim {subject}/{role}")
        return matches[0]

    carbonium = "buildings/resources/carbonium_factory"
    biomass = "buildings/energy/plant_biomass_powerplant"
    literal = {
        "carbonium_factory": {
            "duration": claim_value(carbonium, "construction.duration_token")["value"],
            "carbonium": claim_value(carbonium, "construction.declared_quantity.carbonium")["value"],
            "require": claim_value(carbonium, "construction.require_reference")["value"],
            "script": claim_value(carbonium, "implementation.script_reference")["value"],
        },
        "plant_biomass_powerplant": {
            "duration": claim_value(biomass, "construction.duration_token")["value"],
            "carbonium": claim_value(biomass, "construction.declared_quantity.carbonium")["value"],
            "steel": claim_value(biomass, "construction.declared_quantity.steel")["value"],
            "require": claim_value(biomass, "construction.require_reference")["value"],
            "script": claim_value(biomass, "implementation.script_reference")["value"],
        },
    }
    require(literal["carbonium_factory"]["duration"] == literal["plant_biomass_powerplant"]["duration"] == ["10"], "duration literal mismatch")
    require(literal["carbonium_factory"]["carbonium"] == ["\"50\""], "carbonium factory cost literal mismatch")
    require(literal["plant_biomass_powerplant"]["carbonium"] == ["\"100\""], "biomass cost literal mismatch")
    require(literal["plant_biomass_powerplant"]["steel"] == ["\"20\""], "biomass steel literal mismatch")
    require(literal["carbonium_factory"]["require"] == literal["plant_biomass_powerplant"]["require"] == ["\"headquarters\""], "require literal mismatch")

    def observation_record(ident: str, claim: dict, limits: list[str]) -> dict:
        return {
            "schema": "ggk.record.r3",
            "id": ident,
            "kind": "analyze.observation",
            "scope": "riftbreaker",
            "context": {
                "sourceSnapshot": ref("steam:780310:22623738", OBS_REVISION),
                "knowledgeRevision": KNOWLEDGE_REVISION,
                "mode": "fixed_legacy_static_projection",
            },
            "status": "ok",
            "qualification": "observed",
            "content": {
                "mechanismRef": ref("mechanism:construction_candidate", R5_COMMIT),
                "role": claim["role"],
                "nativeContext": claim["context"],
                "observations": claim["value"],
                "applicability": claim.get("applicability", "unknown"),
                "limits": limits,
            },
            "inputs": [],
            "evidence": [asset(f"snapshot.view.claims.{claim['id']}")],
            "coverage": {"state": "partial", "demandRefs": [], "limits": limits},
        }

    limits = [
        "static consumer observation only",
        "building-specific variant applicability unresolved",
        "no proof of accepted placement, resource debit, elapsed real time or operational state",
    ]
    records = [
        observation_record("riftbreaker:observation:construction:M.action", action, limits),
        observation_record("riftbreaker:observation:construction:M.time", timing, limits + ["compatible numeric units and positive duration limit remain unverified"]),
        observation_record("riftbreaker:observation:construction:M.complete", complete, limits + ["event handler and conditional component recreation do not prove event occurrence"]),
    ]

    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:construction-evidence-r1",
        "scope": "riftbreaker",
        "baseManifestRef": {
            "location": f"github:{REPO}/{MANIFEST_PATH}",
            "revision": MANIFEST_COMMIT,
            "digest": MANIFEST_BLOB,
            "selector": "manifest",
        },
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [ref("steam:780310:22623738", OBS_REVISION)],
        "definitionRevisionRefs": [ref("riftbreaker:definition:building-native-ref", "rb-r3-energy-pilot-1")],
        "changes": {"source": [], "analyze": records, "game": [], "app": []},
        "unresolvedRefs": [],
        "verificationRefs": [manifest["verificationRef"]],
        "executionRecordRef": manifest["executionRef"],
        "extensions": {
            "evidenceOnly": True,
            "semanticAdjudication": "receiver ChatGPT; not performed here",
            "nativeEvidenceScope": "fixed R5 projection of ghost/creator/base script contexts and selected building declarations",
            "supportedPremises": [
                "M.action contains a build request and ghost checks in the fixed ghost.lua projection",
                "M.time contains CalculateBuildTime, building_time default lookup and currentDuration/durationLimit expression",
                "M.complete registers BuildingBuildEndEvent and conditionally requests InteractiveComponent recreation",
                "selected building literals and source locators are preserved for carbonium_factory and plant_biomass_powerplant",
            ],
            "unsupportedPremises": [
                "which creator/base variant is effective for each building",
                "binding and unit of building_time or duration limit",
                "actual resource payment/debit and accepted placement",
                "actual event occurrence, completion state or operational effect",
                "causal connection from a building declaration to the consumer script",
            ],
            "freshAcquisition": "not performed; no local game source was available in the shared workspace and fixed legal evidence was sufficient for this bounded return",
        },
    }

    sources = {
        "schema": "ggk.r3.construction-evidence.sources",
        "status": "fixed_projection_only",
        "fixedSource": {
            "location": f"github:{REPO}/{R5_PATH}",
            "revision": R5_COMMIT,
            "blob": R5_BLOB,
            "rawSha256": raw_sha256,
            "appid": "780310",
            "buildid": "22623738",
        },
        "selectedLocators": [
            {"archive": "00_win_data.zip", "member": "lua/misc/ghost.lua", "lines": [88, 96, 98, 112, 147], "sha256": "1ebdbb35a33b280951f0ade3dc541870df8d5c8795f7db3a14ce3663e88b137e"},
            {"archive": "00_win_data.zip", "member": "lua/buildings/building_creator.lua", "lines": [21, 24, 333], "sha256": "8ce1135cbb68970d4c48b8bd73b60284f3126bb9becf3701633b1ac6521346c2"},
            {"archive": "04_win_data.zip", "member": "lua/buildings/building_base.lua", "lines": [36, 1062, 1067], "sha256": "041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b"},
        ],
        "buildingClaimEvidence": [
            {"subject": c["subject"], "role": c["role"], "value": c["value"], "qualification": c["qualification"], "coverage": c["coverage"], "evidence": c["evidence"]}
            for c in construction_claims
        ],
    }
    searches_out = {
        "schema": "ggk.r3.construction-evidence.search-results",
        "status": "fixed_bounded_search_reuse",
        "source": f"github:{REPO}/{R5_PATH}",
        "results": [
            {"id": s["id"], "method": s.get("method"), "methodRef": s.get("methodRef"), "terms": s.get("terms"), "lines": s.get("lines"), "hitTerms": s.get("hitTerms"), "hitCount": s.get("hitCount"), "qualification": s.get("qualification")}
            for s in searches
            if s["id"] in {"r3scan:CREATOR00", "r3scan:CREATOR04", "r3scan:GHOST_LINE", "r3scan:BUILDING_UTILS"}
        ],
        "unsearched": ["effective runtime loader selection", "gameplay/runtime state", "restricted originals"],
    }
    derived = {
        "schema": "ggk.r3.construction-evidence.literal-comparison",
        "status": "derived_literal_only",
        "comparisons": [
            {"left": carbonium, "right": biomass, "field": "construction.duration_token", "leftValue": literal["carbonium_factory"]["duration"], "rightValue": literal["plant_biomass_powerplant"]["duration"], "result": "same literal [10]"},
            {"left": carbonium, "right": biomass, "field": "construction.require_reference", "leftValue": literal["carbonium_factory"]["require"], "rightValue": literal["plant_biomass_powerplant"]["require"], "result": "same literal [headquarters]"},
            {"left": carbonium, "right": biomass, "field": "construction.declared_quantity.carbonium", "leftValue": literal["carbonium_factory"]["carbonium"], "rightValue": literal["plant_biomass_powerplant"]["carbonium"], "result": "different literals [50] vs [100]"},
            {"left": carbonium, "right": biomass, "field": "implementation.script_reference", "leftValue": literal["carbonium_factory"]["script"], "rightValue": literal["plant_biomass_powerplant"]["script"], "result": "same declared reference literal"},
        ],
        "contrast": {"subject": biomass, "additionalDeclaredField": "steel", "value": literal["plant_biomass_powerplant"]["steel"], "note": "literal presence only; payment semantics unknown"},
        "notInferred": ["seconds", "rate", "completion threshold", "resource payment", "operational transition"],
    }

    checks = [
        {"id": "official_spec_sha256", "pass": hashlib.sha256(spec).hexdigest() == "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183"},
        {"id": "fixed_r5_blob_and_raw_hash", "pass": git_blob == R5_BLOB and raw_sha256 == "e14bc69ba3de7ddc774d4732f017ce4e7d3d285e6a04d8ff89e4325da456238a"},
        {"id": "mechanism_triplet_present", "pass": all(x in by_id for x in ("M.action", "M.time", "M.complete"))},
        {"id": "building_literal_crosscheck", "pass": literal["carbonium_factory"]["duration"] == literal["plant_biomass_powerplant"]["duration"] and literal["carbonium_factory"]["carbonium"] != literal["plant_biomass_powerplant"]["carbonium"]},
        {"id": "negative_runtime_boundary", "pass": all("unknown" in json.dumps(x).lower() or "unresolved" in json.dumps(x).lower() for x in records)},
    ]
    require(all(x["pass"] for x in checks), "construction evidence verification failed")

    verification = {
        "schema": "ggk.r3.construction-evidence.verification",
        "deliveryId": "R3-CONSTRUCTION-EVIDENCE-R1",
        "status": "pass",
        "checks": checks,
        "evidenceType": "fixed historical static projection plus independent literal extraction",
        "independentMethod": "Python JSON parsing, exact role/value selection, source locator/hash checks and literal comparison",
        "notRun": ["fresh local native acquisition", "gameplay/runtime observation", "engine reverse engineering", "semantic completion or Guide derivation"],
    }
    execution = {
        "schema": "ggk.r3.construction-evidence.execution",
        "deliveryId": "R3-CONSTRUCTION-EVIDENCE-R1",
        "status": "pass",
        "command": "python tools/R3_CONSTRUCTION_EVIDENCE_R1.py --out-dir construction-evidence-r1-return",
        "python": sys.version,
        "operations": ["read fixed R3 spec", "read fixed energy-pilot-3 manifest", "read fixed R5 workspace-state", "select exact construction claims", "cross-check literals and hashes", "write bounded return artifacts"],
        "inputs": {"specCommit": SPEC_COMMIT, "manifestCommit": MANIFEST_COMMIT, "r5Commit": R5_COMMIT},
        "failures": [],
        "humanIntervention": "none during execution; user initiated continuation",
        "limitations": ["no local game source available", "fixed R5 build identity is historical and not revalidated as current build", "no runtime behavior evidence"],
    }
    report = """# R3-CONSTRUCTION-EVIDENCE-R1\n\nStatus: PASS for bounded native/static evidence.\n\nThe fixed R5 projection supplies three construction-script contexts: ghost request/checks, creator time processing, and base completion-event handling. It also supplies literal declarations for carbonium_factory and plant_biomass_powerplant, including duration, declared costs, headquarters reference, and script reference.\n\nThe package preserves the distinction between literal/static evidence and effective runtime behavior. It does not claim that `10` is seconds, that a cost is actually debited, that a placement is accepted, that an event occurs, or that a building becomes operational.\n\nNo fresh local acquisition was possible or necessary for this bounded return; no restricted original, gameplay, runtime observation, or engine reverse engineering was used.\n"""
    collaboration = """# Collaboration record\n\n- User initiated continuation under the current main ACTIVE entry.\n- Codex read main AGENTS/ACTIVE, the fixed REQUEST, the fixed manifest, receiver preanalysis, and fixed R5 evidence.\n- No manual data transfer or game operation occurred.\n- Codex performed the bounded JSON extraction and independent literal/hash checks, leaving semantic adjudication and Guide work to the receiving research side.\n- Remaining gap: current/effective loader, value units, actual payment, event occurrence, and operational transition are unknown.\n"""
    index = {
        "schema": "ggk.r3.construction-evidence.index",
        "deliveryId": "R3-CONSTRUCTION-EVIDENCE-R1",
        "status": "pass",
        "requestCommit": "5191855a66c0a3e18166be0d1ff3fb8dc315ff9b",
        "returnDirectory": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-3/construction-evidence/return/",
        "fixedInputs": {"spec": SPEC_COMMIT, "manifest": MANIFEST_COMMIT, "r5": R5_COMMIT},
        "artifacts": ["INDEX.json", "CONTRIBUTION.json", "SOURCES.json", "SEARCH_RESULTS.json", "DERIVED.json", "VERIFICATION.json", "EXECUTION.json", "REPORT.md", "COLLABORATION.md", "RAW_RUN.json", "R3_CONSTRUCTION_EVIDENCE_R1.py"],
        "publicationBoundary": "no restricted originals; fixed projections and necessary factual locators only",
    }
    raw_run = {"status": "pass", "checks": checks, "recordCount": len(records), "freshAcquisition": False, "runtimeObservation": False}
    files = {
        "INDEX.json": index, "CONTRIBUTION.json": contribution, "SOURCES.json": sources,
        "SEARCH_RESULTS.json": searches_out, "DERIVED.json": derived, "VERIFICATION.json": verification,
        "EXECUTION.json": execution, "REPORT.md": report, "COLLABORATION.md": collaboration,
        "RAW_RUN.json": raw_run,
    }
    for name, value in files.items():
        p = out_dir / name
        p.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "pass", "checks": checks, "records": len(records), "artifacts": sorted(files), "revision": KNOWLEDGE_REVISION}, ensure_ascii=False))


if __name__ == "__main__":
    if "--out-dir" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out-dir") + 1])
    else:
        out = Path("construction-evidence-r1-return")
    main(out)

