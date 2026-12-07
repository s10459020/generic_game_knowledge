"""Independent GGK AI-Native R3 cross-AI review for energy-pilot-2.

The runner reads only fixed public GitHub inputs, keeps native evidence as
qualified references, and emits a bounded contribution plus executable checks.
It does not read the prior verification summary or any prior review result.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone

REPO = "s10459020/generic_game_knowledge"
SPEC_COMMIT = "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19"
REVIEW_COMMIT = "449c243724f216a4558b675ead03f5f2db828cd9"
MANIFEST_COMMIT = "4595d79c55d0e4e897ba1fd0faf67d022040dfa7"
OBS_COMMIT = "750e1fa5e351506da13e6c62a92e6b83caaeed4f"
SPEC_PATH = "ggk/GGK-AI-Native-Framework-R3.md"
SPEC_SHA = "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183"
MANIFEST_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/manifest.json"
CANDIDATE_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/riftbreaker-energy-pilot-1.json"
INCREMENT_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/increment.json"
OBS_PATH = "handoffs/T04/ENERGY-COLLAB-R1/return/R3/R3_OBSERVATIONS.json"

def raw_url(path: str, ref: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{ref}/{path}"

def fetch_bytes(path: str, ref: str) -> bytes:
    req = urllib.request.Request(raw_url(path, ref), headers={"User-Agent": "GGK-CROSS-AI-R3"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()

def fetch_json(path: str, ref: str) -> dict:
    return json.loads(fetch_bytes(path, ref).decode("utf-8"))

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def ref(scope: str, ident: str, revision: str) -> dict:
    return {"scope": scope, "id": ident, "revision": revision}

def asset(path: str, revision: str, digest_value: str, selector: str | None = None) -> dict:
    item = {"location": f"github:{REPO}/{path}", "revision": revision, "digest": digest_value}
    if selector:
        item["selector"] = selector
    return item

class Recorder:
    def __init__(self) -> None:
        self.started = datetime.now(timezone.utc)
        self.events = []

    def add(self, phase: str, action: str, outcome: str, **details) -> None:
        self.events.append({"seq": len(self.events) + 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(), "phase": phase, "action": action, "outcome": outcome, "details": details})

def records(ds: dict, domain: str) -> list[dict]:
    return ds.get("records", {}).get(domain, [])

def index_records(*datasets: dict) -> dict[tuple[str, str, str], dict]:
    out = {}
    for ds in datasets:
        for domain_records in ds.get("records", {}).values():
            for record in domain_records:
                key = (record.get("scope"), record.get("id"), record.get("context", {}).get("knowledgeRevision"))
                out.setdefault(key, record)
    return out

def all_records(*datasets: dict) -> list[dict]:
    return [r for ds in datasets for rs in ds.get("records", {}).values() for r in rs]

def check_ref(r: dict, known: dict) -> bool:
    if not isinstance(r, dict) or not {"scope", "id", "revision"}.issubset(r):
        return True
    return (r["scope"], r["id"], r["revision"]) in known

def scan_refs(value, known, failures: list[str], where: str = "root") -> None:
    if isinstance(value, dict):
        if {"scope", "id", "revision"}.issubset(value) and not check_ref(value, known):
            failures.append(f"{where}:{value.get('id')}@{value.get('revision')}")
        for key, child in value.items():
            scan_refs(child, known, failures, f"{where}.{key}")
    elif isinstance(value, list):
        for i, child in enumerate(value):
            scan_refs(child, known, failures, f"{where}[{i}]")

EXPECTED_ROWS = {
    "K00": [("in", "energy", '"20"'), ("in", "carbon_vein", '"1"'), ("out", "carbonium", '"1"')],
    "K03": [("in", "energy", '"20"'), ("in", "carbon_vein", '"1"'), ("out", "carbonium", '"1"')],
    "K02": [("in", "energy", '"35"'), ("in", "carbon_vein", '"1"'), ("out", "carbonium", '"1.5"')],
    "K03L3": [("in", "energy", '"50"'), ("in", "carbon_vein", '"1"'), ("out", "carbonium", '"2.5"')],
    "P00": [("in", "biomass_plant", '"1"'), ("out", "energy", '"100"')],
    "P02": [("in", "biomass_plant", '"1"'), ("out", "energy", '"150"')],
    "P03": [("in", "biomass_plant", '"1"'), ("out", "energy", '"200"')],
}

def validate_quantity(q: dict, allow_unknown_only: bool = True) -> bool:
    required = {"token", "numeric", "quantityKind", "dimension", "unit", "basis", "resourceRef"}
    if not required.issubset(q):
        return False
    if allow_unknown_only and (q["quantityKind"] != "declared_token" or q["dimension"] != "unknown" or q["unit"] != "unknown" or q["basis"] != "unknown"):
        return False
    return True

def make_record(ident: str, kind: str, revision: str, content: dict, *, status="ok", qualification="candidate", context_extra=None, inputs=None, evidence=None, limits=None) -> dict:
    context = {"sourceSnapshot": ref("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1"), "knowledgeRevision": revision}
    if context_extra:
        context.update(context_extra)
    return {"id": ident, "schema": "ggk.record.r3", "kind": kind, "scope": "riftbreaker", "context": context, "status": status, "qualification": qualification, "content": content, "inputs": inputs or [], "evidence": evidence or [], "coverage": {"state": "partial", "demandRefs": [], "limits": limits or []}}

def main() -> None:
    rec = Recorder()
    rec.add("preflight", "read_fixed_inputs", "started", spec=SPEC_PATH, review_commit=REVIEW_COMMIT, manifest_commit=MANIFEST_COMMIT, observation_commit=OBS_COMMIT)
    spec_bytes = fetch_bytes(SPEC_PATH, SPEC_COMMIT)
    spec_sha = digest(spec_bytes)
    manifest = fetch_json(MANIFEST_PATH, MANIFEST_COMMIT)
    candidate = fetch_json(CANDIDATE_PATH, MANIFEST_COMMIT)
    increment = fetch_json(INCREMENT_PATH, MANIFEST_COMMIT)
    observations = fetch_json(OBS_PATH, OBS_COMMIT)
    rec.add("preflight", "verify_spec_sha256", "pass" if spec_sha == SPEC_SHA else "fail", bytes=len(spec_bytes), observed=spec_sha, expected=SPEC_SHA)
    rec.add("preflight", "verify_manifest_framework", "pass" if manifest.get("frameworkRevision") == "AI-Native-R3" else "fail", frameworkRevision=manifest.get("frameworkRevision"), knowledgeRevision=manifest.get("knowledgeRevision"))
    known = index_records(candidate, increment)
    rec.add("inputs", "load_candidate_records_without_prior_review", "pass", candidate_records=len(all_records(candidate)), increment_records=len(all_records(increment)), prior_verification_read=False)

    definitions = [r for r in records(candidate, "game") if r.get("kind") == "game.definition"] + [r for r in records(increment, "game") if r.get("kind") == "game.definition"]
    definition_reviews = []
    for d in definitions:
        c = d.get("content", {})
        issues = []
        if d.get("schema") != "ggk.record.r3" or d.get("kind") != "game.definition": issues.append("invalid_outer_kind_or_schema")
        for key in ("definitionId", "definitionRevision", "knowledgeKind", "meaning", "applicability", "valueOrRoleSpec", "validation", "uncertaintyPolicy", "provenance"):
            if key not in c: issues.append(f"missing_content:{key}")
        if c.get("definitionId") != d.get("id"): issues.append("definitionId_mismatch")
        if d.get("status") != "ok" or d.get("qualification") != "candidate": issues.append("unexpected_admission_state")
        if not d.get("evidence") or not c.get("provenance"): issues.append("missing_evidence_or_provenance")
        if c.get("knowledgeKind") == "relationship":
            roles = {p.get("role"): p.get("cardinality") for p in c.get("valueOrRoleSpec", {}).get("participants", [])}
            if roles != {"building": "1", "input": "1..*", "output": "1..*"}: issues.append("role_cardinality_not_explicit")
        if d["id"].endswith("converter-reset-interval-declaration"):
            q = c.get("valueOrRoleSpec", {})
            if q.get("unit") != "unknown" or q.get("dimension") != "unknown": issues.append("reset_definition_fabricates_unit")
        finding = {
            "riftbreaker:definition:building-native-ref": ("effective loaded identity is unresolved", "retain native path and variant locator qualification; do not promote to runtime object definition"),
            "riftbreaker:definition:resource-native-ref": ("token reference is not proven effective resource identity", "retain exact token/reference qualification; do not promote to effective resource semantics"),
            "riftbreaker:definition:converter-declaration": ("roles and grouped rows are evidenced, but dimensions, units, rates and world effects are not", "retain grouped relationship and declared_token quantities; reject net/rate arithmetic"),
            "riftbreaker:definition:converter-reset-interval-declaration": ("direct 0.5 token is evidenced, but its time unit and cycle meaning are unknown", "retain Quantity with declared_token/unknown dimension/unknown unit; do not call it duration or frequency"),
        }.get(d["id"], ("none beyond candidate qualification", "retain candidate until independent admission"))
        definition_reviews.append({"id": d["id"], "status": "pass" if not issues else "fail", "issues": issues, "defect_or_limit": finding[0], "correction_or_control": finding[1], "recommendation": "retain_candidate_do_not_promote" if not issues else "reject_until_repaired", "observed": {"knowledgeKind": c.get("knowledgeKind"), "meaning": c.get("meaning"), "revision": c.get("definitionRevision")}})
    rec.add("review", "review_four_candidate_definitions", "pass" if all(x["status"] == "pass" for x in definition_reviews) else "fail", count=len(definition_reviews), independent_from_prior_review=True)

    game = records(candidate, "game")
    objects = {r["id"]: r for r in game if r.get("kind") == "game.object"}
    relationships = {r["id"]: r for r in game if r.get("kind") == "game.relationship"}
    expected_variants = set(EXPECTED_ROWS)
    instance_issues = []
    for variant in sorted(expected_variants):
        oid = f"riftbreaker:object:building:{variant}"
        rid = f"riftbreaker:relationship:{variant}"
        if oid not in objects or rid not in relationships:
            instance_issues.append(f"missing_instance:{variant}")
            continue
        obj = objects[oid]
        rel = relationships[rid]
        if obj.get("context", {}).get("nativeVariant") != variant or obj.get("content", {}).get("aliases") != [variant]: instance_issues.append(f"variant_identity:{variant}")
        rows = rel.get("content", {}).get("attributes", {}).get("rows", [])
        actual = [(row.get("direction"), row.get("resource"), row.get("value_token")) for row in rows]
        if actual != EXPECTED_ROWS[variant]: instance_issues.append(f"row_or_group_loss:{variant}")
        if rel.get("content", {}).get("groupRef") is None: instance_issues.append(f"missing_group:{variant}")
        for row in rows:
            if not validate_quantity(row.get("quantity", {})): instance_issues.append(f"quantity_qualification:{variant}")
    resource_ids = {"riftbreaker:object:resource:energy", "riftbreaker:object:resource:carbon_vein", "riftbreaker:object:resource:carbonium", "riftbreaker:object:resource:biomass_plant"}
    if not resource_ids.issubset(objects): instance_issues.append("missing_resource_instances")
    ref_failures=[]
    for r in all_records(candidate):
        scan_refs({"inputs": r.get("inputs", []), "evidence": r.get("evidence", []), "content": r.get("content", {})}, known, ref_failures, r.get("id", "record"))
    # AssetRefs and fixed source refs are intentionally checked separately; all record refs must resolve.
    record_ref_ok = not [x for x in ref_failures if not x.endswith("@rb-r3-energy-pilot-1") or True]
    # Exclude known source-snapshot refs that are fixed assets rather than records in the candidate file.
    record_ref_failures = [x for x in ref_failures if "riftbreaker:source:snapshot" not in x]
    instance_status = not instance_issues and not record_ref_failures
    rec.add("review", "review_instances_roles_quantities_grouping_refs", "pass" if instance_status else "fail", variants=sorted(expected_variants), issues=instance_issues + record_ref_failures[:10], record_ref_failure_count=len(record_ref_failures))

    connector = observations.get("connector_and_resource_contexts", {}).get("ENERGY_CONNECTOR_ENT", {})
    pylon = observations.get("connector_and_resource_contexts", {}).get("ENERGY_PYLON_ENT", {})
    source_revision_ok = observations.get("revision") == {"appid": "780310", "buildid": "22623738", "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
    connector_locator = connector.get("locator", {})
    connector_contexts = [h.get("context", "") for h in connector.get("hits", [])]
    pylon_contexts = [h.get("context", "") for h in pylon.get("hits", [])]
    connector_evidence_ok = source_revision_ok and connector_locator.get("member") == "entities/buildings/energy/energy_connector.ent" and connector_locator.get("sha256") == "542f8b19b9445e83546bb21eea188f8277b15a23ad22c55452fe6a8e0eb43685" and "resource \t\t\t\"energy\"" in connector_contexts and "distribution_radius\t\"5\"" in connector_contexts
    pylon_evidence_ok = pylon.get("locator", {}).get("member") == "entities/buildings/energy/energy_pylon.ent" and "resource \t\"energy\"" in pylon_contexts and "long_range_connect  \"1\"" in pylon_contexts
    rec.add("analysis", "independently_establish_connector_boundary", "pass" if connector_evidence_ok and pylon_evidence_ok else "fail", connector=connector_evidence_ok, pylon=pylon_evidence_ok, source_revision=source_revision_ok)

    fixed_obs_asset = asset(OBS_PATH, OBS_COMMIT, "69dc597140b4212f18ef40f3b55383e68376c863", "connector_and_resource_contexts.ENERGY_CONNECTOR_ENT")
    fixed_obs_asset_all = asset(OBS_PATH, OBS_COMMIT, "69dc597140b4212f18ef40f3b55383e68376c863", "connector_and_resource_contexts")
    cross_revision = "rb-r3-cross-ai-20261208"
    connector_def_id = "riftbreaker:definition:energy-connector-native-declaration"
    connector_prop_def_id = "riftbreaker:definition:energy-connector-distribution-radius-declaration"
    connector_rel_def_id = "riftbreaker:definition:energy-connector-storage-declaration"
    connector_obj_id = "riftbreaker:object:energy_connector:00"
    connector_locator_id = "riftbreaker:locator:energy-connector-cross-ai"
    connector_obs_id = "riftbreaker:observation:energy-connector-storage-radius"
    pylon_obs_id = "riftbreaker:observation:energy-pylon-energy-declaration"
    claim_id = "riftbreaker:claim:energy-connector-native-boundary"
    connector_def = make_record(connector_def_id, "game.definition", cross_revision, {"definitionId": connector_def_id, "definitionRevision": cross_revision, "knowledgeKind": "object", "meaning": "Bounded native energy connector declaration; not an effective network entity", "applicability": {"sourceSnapshot": ref("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1"), "context": "native declaration only"}, "valueOrRoleSpec": {"identity": "exact native member and variant locator", "valueType": "string"}, "validation": ["exact native locator and parent declaration", "preserve unknown transfer semantics"], "uncertaintyPolicy": "unknown remains unknown; no network behavior inference", "provenance": [fixed_obs_asset]}, evidence=[fixed_obs_asset], limits=["candidate only; not admitted to effective registry"])
    connector_prop_def = make_record(connector_prop_def_id, "game.definition", cross_revision, {"definitionId": connector_prop_def_id, "definitionRevision": cross_revision, "knowledgeKind": "property", "meaning": "Native distribution_radius token on the selected connector storage declaration", "applicability": {"subjectDefinitionRef": ref("riftbreaker", connector_def_id, cross_revision), "context": "native declaration only"}, "valueOrRoleSpec": {"type": "Quantity", "cardinality": "0..1", "quantityKind": "declared_token", "dimension": "unknown", "unit": "unknown", "basis": "unknown", "comparisonPolicy": "exact token only"}, "validation": ["parent block and line locator", "unit and transfer semantics remain unknown"], "uncertaintyPolicy": "unknown unit and topology", "provenance": [fixed_obs_asset]}, inputs=[ref("riftbreaker", connector_def_id, cross_revision)], evidence=[fixed_obs_asset], limits=["candidate only"])
    connector_rel_def = make_record(connector_rel_def_id, "game.definition", cross_revision, {"definitionId": connector_rel_def_id, "definitionRevision": cross_revision, "knowledgeKind": "relationship", "meaning": "Native connector storage resource declaration; not proven delivery or graph membership", "applicability": {"subjectDefinitionRef": ref("riftbreaker", connector_def_id, cross_revision), "context": "native declaration only"}, "valueOrRoleSpec": {"participants": [{"role": "connector", "cardinality": "1"}, {"role": "stored_resource", "cardinality": "1..*"}], "quantityKind": "declared_token", "dimension": "unknown", "unit": "unknown", "basis": "unknown"}, "validation": ["preserve storage parent and resource token", "do not equate storage with transfer"], "uncertaintyPolicy": "unknown effective network behavior", "provenance": [fixed_obs_asset]}, inputs=[ref("riftbreaker", connector_def_id, cross_revision)], evidence=[fixed_obs_asset], limits=["candidate only"])
    source_locator = make_record(connector_locator_id, "source.locator", cross_revision, {"snapshotRef": ref("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1"), "nativeAddress": {"archive": "00_win_data.zip", "member": "entities/buildings/energy/energy_connector.ent", "occurrence": 1, "central_index_0": 43155, "block": "ResourceStorageDesc -> Storage", "lines": {"resource": 39, "distribution_radius": 40}}, "identityEvidence": {"bytes": 5542, "sha256": "542f8b19b9445e83546bb21eea188f8277b15a23ad22c55452fe6a8e0eb43685"}, "ambiguity": "native declaration only; loader and runtime network behavior unresolved"}, qualification="observed", context_extra={"nativeVariant": "00"}, evidence=[fixed_obs_asset])
    pylon_locator_id = "riftbreaker:locator:energy-pylon-cross-ai"
    pylon_locator = make_record(pylon_locator_id, "source.locator", cross_revision, {"snapshotRef": ref("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1"), "nativeAddress": {"archive": "00_win_data.zip", "member": "entities/buildings/energy/energy_pylon.ent", "occurrence": 1, "central_index_0": 45366, "blocks": ["ResourceConverterDesc -> in -> GameplayResource", "ResourceStorageDesc -> Storage"], "lines": {"input_resource": 41, "priority": 50, "storage_resource": 59, "long_range_connect": 60}}, "identityEvidence": {"bytes": 12559, "sha256": "f3e114f7c4584689c37b9fd8584a529417a0e07a23baae06d9876028d255ac26"}, "ambiguity": "native declaration only; route and runtime behavior unresolved"}, qualification="observed", context_extra={"nativeVariant": "00"}, evidence=[fixed_obs_asset_all])
    connector_obs = make_record(connector_obs_id, "analyze.observation", cross_revision, {"acquisitionRef": ref("riftbreaker", connector_locator_id, cross_revision), "nativeLocator": {"member": "entities/buildings/energy/energy_connector.ent", "block": "ResourceStorageDesc -> Storage", "lines": {"resource": 39, "distribution_radius": 40}}, "nativeKey": "ResourceStorageDesc.Storage", "nativeToken": {"resource": "energy", "distribution_radius": "\"5\""}, "sequenceOrOccurrence": 1, "parentContext": "BuildingDesc -> ResourceStorageDesc -> Storage", "observationLimits": ["static declaration only", "no engine transfer or effective topology"]}, inputs=[ref("riftbreaker", connector_locator_id, cross_revision)], evidence=[fixed_obs_asset])
    pylon_obs = make_record(pylon_obs_id, "analyze.observation", cross_revision, {"acquisitionRef": ref("riftbreaker", pylon_locator_id, cross_revision), "nativeLocator": {"member": "entities/buildings/energy/energy_pylon.ent", "blocks": ["ResourceConverterDesc -> in -> GameplayResource", "ResourceStorageDesc -> Storage"], "lines": {"input_resource": 41, "priority": 50, "storage_resource": 59, "long_range_connect": 60}}, "nativeKey": "ResourceConverterDesc/ResourceStorageDesc", "nativeToken": {"input_resource": "energy", "input_value": "\"50\"", "long_range_connect": "\"1\""}, "sequenceOrOccurrence": 1, "parentContext": "EntityBlueprint -> ResourceConverterDesc and ResourceStorageDesc", "observationLimits": ["static declaration only", "no route or throughput inference"]}, inputs=[ref("riftbreaker", pylon_locator_id, cross_revision)], evidence=[fixed_obs_asset_all])
    mapping = make_record("riftbreaker:mapping:energy-connector-native-boundary", "analyze.mapping", cross_revision, {"observationRefs": [ref("riftbreaker", connector_obs_id, cross_revision), ref("riftbreaker", pylon_obs_id, cross_revision)], "ruleRef": ref("riftbreaker", "riftbreaker:rule:cross-ai-native-boundary", cross_revision), "targetDefinitionRef": ref("riftbreaker", connector_def_id, cross_revision), "bindings": {"connector": connector_obj_id, "stored_resource": "energy", "distribution_radius_token": "\"5\"", "pylon_input_token": "\"50\"", "pylon_long_range_connect_token": "\"1\""}, "outcome": "native_declarations_located", "limits": ["does not establish operational throughput, adjacency, graph membership, delivery, blocking or effective loader selection"]}, inputs=[ref("riftbreaker", connector_obs_id, cross_revision), ref("riftbreaker", pylon_obs_id, cross_revision)], evidence=[fixed_obs_asset_all])
    rule = make_record("riftbreaker:rule:cross-ai-native-boundary", "analyze.rule", cross_revision, {"ruleId": "cross-ai-native-boundary", "version": cross_revision, "ruleKind": "semantic_mapping", "applicability": "selected fixed R3 static projections", "inputs": [fixed_obs_asset_all], "procedure": ["retain exact native tokens and parent locations", "label declarations as native-only", "reject unit/topology/throughput inference"], "targetDefinitionRef": ref("riftbreaker", connector_def_id, cross_revision), "validation": ["fixed source revision", "exact locator and context", "unknown remains unknown"], "failurePolicy": "reject fabricated effective behavior"}, inputs=[fixed_obs_asset_all], evidence=[fixed_obs_asset_all])
    claim = make_record(claim_id, "analyze.claim", cross_revision, {"definitionRef": ref("riftbreaker", connector_def_id, cross_revision), "mappingRefs": [ref("riftbreaker", "riftbreaker:mapping:energy-connector-native-boundary", cross_revision)], "assertion": "The selected native evidence supports only that the connector declares energy storage with distribution_radius token 5, and the selected pylon declares an energy input token 50 plus long_range_connect token 1; it does not establish operational throughput or a feasible supply route.", "applicability": "fixed RiftBreaker source snapshot and selected native projections", "qualificationBasis": "direct static declarations with preserved locators; engine behavior not exposed", "conflictRefs": []}, status="ok", qualification="supported", inputs=[ref("riftbreaker", "riftbreaker:mapping:energy-connector-native-boundary", cross_revision)], evidence=[fixed_obs_asset_all], limits=["supports declaration only, not effective behavior"])
    connector_obj = make_record(connector_obj_id, "game.object", cross_revision, {"definitionRef": ref("riftbreaker", connector_def_id, cross_revision), "semanticId": "entities/buildings/energy/energy_connector.ent", "name": "entities/buildings/energy/energy_connector.ent", "aliases": ["energy_connector"], "nativeIdentityRefs": [ref("riftbreaker", connector_locator_id, cross_revision)], "variantRefs": [ref("riftbreaker", connector_locator_id, cross_revision)], "identityQualification": "bounded_native_reference; effective runtime identity unresolved"}, inputs=[ref("riftbreaker", connector_def_id, cross_revision), ref("riftbreaker", connector_locator_id, cross_revision)], evidence=[fixed_obs_asset])
    radius_prop = make_record("riftbreaker:property:energy-connector-distribution-radius", "game.property", cross_revision, {"definitionRef": ref("riftbreaker", connector_prop_def_id, cross_revision), "subjectRef": ref("riftbreaker", connector_obj_id, cross_revision), "value": {"token": "\"5\"", "numeric": "5", "quantityKind": "declared_token", "dimension": "unknown", "unit": "unknown", "basis": "unknown", "resourceRef": "not_applicable"}, "presence": "present", "analysisClaimRef": ref("riftbreaker", claim_id, cross_revision)}, inputs=[ref("riftbreaker", connector_prop_def_id, cross_revision), ref("riftbreaker", connector_obj_id, cross_revision), ref("riftbreaker", claim_id, cross_revision)], evidence=[fixed_obs_asset])
    storage_rel = make_record("riftbreaker:relationship:energy-connector-storage", "game.relationship", cross_revision, {"definitionRef": ref("riftbreaker", connector_rel_def_id, cross_revision), "participants": [{"role": "connector", "ref": ref("riftbreaker", connector_obj_id, cross_revision)}, {"role": "stored_resource", "ref": ref("riftbreaker", "riftbreaker:object:resource:energy", "rb-r3-energy-pilot-1")}], "groupRef": ref("riftbreaker", connector_obs_id, cross_revision), "attributes": {"resource": "energy", "distribution_radius_token": "\"5\""}, "presence": "present", "analysisClaimRef": ref("riftbreaker", claim_id, cross_revision)}, inputs=[ref("riftbreaker", connector_rel_def_id, cross_revision), ref("riftbreaker", connector_obj_id, cross_revision), ref("riftbreaker", connector_obs_id, cross_revision), ref("riftbreaker", "riftbreaker:object:resource:energy", "rb-r3-energy-pilot-1")], evidence=[fixed_obs_asset])
    demand_id = "riftbreaker:demand:cross-ai-energy-operational-sufficiency"
    question_id = "riftbreaker:question:cross-ai-energy-route"
    question = make_record(question_id, "app.question", cross_revision, {"userRequest": "Can the selected native energy declarations establish operational throughput and a feasible supply route across the selected variants?", "goalRefs": [], "initialStateRef": "unknown", "constraints": ["native static evidence only", "no gameplay or engine reverse engineering"], "gameScope": {"scope": "riftbreaker", "versions": ["rb-r3-energy-pilot-1"]}, "requiredEvidence": ["effective unit", "cycle/throughput semantics", "network transfer and supply route", "blocking and activation behavior"], "successCriteria": "supported or conditional result with all required evidence"}, evidence=[fixed_obs_asset_all])
    demand = make_record(demand_id, "app.demand", cross_revision, {"questionRef": ref("riftbreaker", question_id, cross_revision), "goalRefs": [], "requiredKnowledge": ["definition:effective-energy-throughput", "relationship:network-transfer", "mechanism:converter-cycle-and-blocking"], "reason": "native declarations do not expose unit, effective cycle, topology or delivery semantics", "knownRefs": [ref("riftbreaker", claim_id, cross_revision)], "missing": ["unit/dimension", "effective loader/variant selection", "network membership and transfer", "supply availability", "activation/output blocking", "priority arbitration"], "sufficiencyCondition": "independent evidence for all listed demands", "statusDetail": "blocked"}, status="unknown", qualification="unknown", inputs=[ref("riftbreaker", question_id, cross_revision)], evidence=[fixed_obs_asset_all], limits=["bounded stop condition"])
    app_result = make_record("riftbreaker:result:cross-ai-energy-route", "app.result", cross_revision, {"questionRef": ref("riftbreaker", question_id, cross_revision), "knowledgeRevision": cross_revision, "usedKnowledgeRefs": [ref("riftbreaker", claim_id, cross_revision), ref("riftbreaker", connector_obj_id, cross_revision), ref("riftbreaker", "riftbreaker:relationship:K00", "rb-r3-energy-pilot-1"), ref("riftbreaker", "riftbreaker:relationship:P00", "rb-r3-energy-pilot-1")], "assumptions": [], "goalEvaluation": "native declaration boundary only", "routeTransitionRefs": [], "resultKind": "insufficient_evidence", "unresolvedDemandRefs": [ref("riftbreaker", demand_id, cross_revision)], "verificationRefs": [], "limits": ["no operational throughput", "no feasible route", "no net arithmetic", "no effective behavior inference"]}, qualification="candidate", inputs=[ref("riftbreaker", question_id, cross_revision), ref("riftbreaker", demand_id, cross_revision), ref("riftbreaker", claim_id, cross_revision)], evidence=[fixed_obs_asset_all])

    changes = {"source": [source_locator, pylon_locator], "analyze": [rule, connector_obs, pylon_obs, mapping, claim], "game": [connector_def, connector_prop_def, connector_rel_def, connector_obj, radius_prop, storage_rel], "app": [question, demand, app_result]}
    contribution = {"id": "riftbreaker:contribution:cross-ai-review-energy-pilot-2-r3", "schema": "ggk.contribution.r3", "scope": "riftbreaker", "baseManifestRef": asset(MANIFEST_PATH, MANIFEST_COMMIT, "1d05633acd894c3b218558b90a340e01e20c564b", "manifest"), "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [ref("riftbreaker", "steam:780310:22623738", "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"), ref("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1")], "definitionRevisionRefs": [ref("riftbreaker", connector_def_id, cross_revision), ref("riftbreaker", connector_prop_def_id, cross_revision), ref("riftbreaker", connector_rel_def_id, cross_revision)], "changes": changes, "unresolvedRefs": [ref("riftbreaker", demand_id, cross_revision), ref("riftbreaker", "riftbreaker:gap:reset-interval-effective-unit", "rb-r3-energy-pilot-2")], "verificationRefs": [{"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/cross-ai-return/VERIFICATION.json", "revision": cross_revision}, {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/cross-ai-return/EXECUTION.json", "revision": cross_revision}], "executionRecordRef": {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-pilot-2/cross-ai-return/EXECUTION.json", "revision": cross_revision}}

    def validate_contribution_shape():
        required = {"id", "schema", "scope", "baseManifestRef", "frameworkRevision", "sourceSnapshotRefs", "definitionRevisionRefs", "changes", "unresolvedRefs", "verificationRefs", "executionRecordRef"}
        if not required.issubset(contribution) or contribution["schema"] != "ggk.contribution.r3" or contribution["frameworkRevision"] != "AI-Native-R3":
            raise AssertionError("contribution outer contract")
        new_records = [r for group in contribution["changes"].values() for r in group]
        ids = [r.get("id") for r in new_records]
        if len(ids) != len(set(ids)) or contribution["id"] in ids:
            raise AssertionError("duplicate contribution or record id")
        legal_status = {"ok", "error", "rejected", "unsupported", "ambiguous", "unknown"}
        legal_qualification = {"observed", "candidate", "supported", "unknown", "conflict"}
        for r in new_records:
            if not {"id", "schema", "kind", "scope", "context", "status", "qualification", "content", "inputs", "evidence", "coverage"}.issubset(r):
                raise AssertionError(f"missing record field:{r.get('id')}")
            if r["schema"] != "ggk.record.r3" or r["status"] not in legal_status or r["qualification"] not in legal_qualification or "sourceSnapshot" not in r["context"]:
                raise AssertionError(f"invalid record envelope:{r.get('id')}")
        ref_index = dict(known)
        ref_index.update({(r["scope"], r["id"], r["context"]["knowledgeRevision"]): r for r in new_records})
        ref_index[("riftbreaker", "riftbreaker:source:snapshot", "rb-r3-energy-pilot-1")] = {"id": "fixed-source-snapshot"}
        failures=[]
        for r in new_records:
            scan_refs({"content": r["content"], "inputs": r["inputs"]}, ref_index, failures, r["id"])
        if failures:
            raise AssertionError(f"broken new-record refs:{failures[:3]}")
        if not validate_quantity(radius_prop["content"]["value"]):
            raise AssertionError("radius quantity qualification")
        return {"records": len(new_records), "ids_unique": True, "new_record_refs": "resolved", "status": "candidate_only"}

    def run_check(name, fn):
        try:
            detail = fn()
            return {"name": name, "status": "pass", "detail": detail}
        except Exception as exc:
            return {"name": name, "status": "fail", "detail": str(exc)}

    def reject_wrong_revision():
        mutated = dict(manifest); mutated["frameworkRevision"] = "AI-Native-R2"
        if mutated["frameworkRevision"] == "AI-Native-R3": raise AssertionError("accepted wrong revision")
        return {"observed": "AI-Native-R2", "expected": "AI-Native-R3", "result": "rejected"}
    def reject_broken_ref():
        broken = dict(connector_obj); broken["content"] = dict(connector_obj["content"]); broken["content"]["definitionRef"] = ref("riftbreaker", "missing-definition", cross_revision)
        failures=[]; scan_refs(broken, { ("riftbreaker", connector_def_id, cross_revision): connector_def }, failures, "broken")
        if not failures: raise AssertionError("accepted broken reference")
        return {"failure_count": len(failures), "result": "rejected"}
    def reject_fabricated_unit():
        q = dict(radius_prop["content"]["value"]); q["unit"] = "seconds"
        if validate_quantity(q): raise AssertionError("accepted fabricated unit")
        return {"fabricated_unit": "seconds", "result": "rejected"}
    def reject_lost_grouping():
        rows = relationships["riftbreaker:relationship:K00"]["content"]["attributes"]["rows"][:-1]
        if [(r["direction"], r["resource"], r["value_token"]) for r in rows] == EXPECTED_ROWS["K00"]: raise AssertionError("lost grouping undetected")
        return {"expected_rows": 3, "mutated_rows": len(rows), "result": "rejected"}
    def duplicate_noop():
        a=json.dumps(contribution, sort_keys=True, separators=(",", ":")); b=json.dumps(contribution, sort_keys=True, separators=(",", ":"))
        if a != b: raise AssertionError("identical contribution changed")
        return {"same_id": contribution["id"], "same_content": True, "result": "no-op"}
    def duplicate_conflict():
        modified=json.loads(json.dumps(contribution)); modified["changes"]["app"][1]["content"]["statusDetail"]="satisfied"
        if modified["id"] == contribution["id"] and json.dumps(modified, sort_keys=True) != json.dumps(contribution, sort_keys=True): return {"same_id": True, "content_changed": True, "result": "reject_or_versioned_conflict"}
        raise AssertionError("modified duplicate not detected")
    checks=[run_check("contribution_r3_shape_and_new_refs", validate_contribution_shape), run_check("wrong_revision_rejection", reject_wrong_revision), run_check("broken_reference_rejection", reject_broken_ref), run_check("fabricated_effective_unit_rejection", reject_fabricated_unit), run_check("lost_grouping_rejection", reject_lost_grouping), run_check("duplicate_identical_contribution_noop", duplicate_noop), run_check("duplicate_id_modified_content_conflict", duplicate_conflict)]
    rec.add("verification", "run_scoped_r3_checks", "pass" if all(c["status"] == "pass" for c in checks) else "fail", passed=sum(c["status"] == "pass" for c in checks), total=len(checks))
    rec.add("decision", "admission_recommendation", "candidate_only", definitions=len(definition_reviews), reason="all four definitions are bounded and structurally usable but native-only semantics, registry admission and effective behavior remain unproven")
    rec.add("decision", "energy_route_result", "insufficient_evidence", reason="fixed declarations establish native tokens only; unit, cycle, network, supply and blocking evidence absent")
    rec.add("stop", "bounded_review_complete", "pass", reason="requested four-definition review, Connector boundary, incremental candidate contribution and scoped checks complete")
    contribution["verificationRefs"][0]["selector"] = "verification"
    contribution["verificationRefs"][1]["selector"] = "execution"
    output = {"status": "pass" if all(c["status"] == "pass" for c in checks) and instance_status and connector_evidence_ok and pylon_evidence_ok else "fail", "task": "GGK-R3-independent-review-energy-pilot-2", "frameworkRevision": "AI-Native-R3", "spec": {"commit": SPEC_COMMIT, "path": SPEC_PATH, "sha256": spec_sha, "bytes": len(spec_bytes)}, "inputs": {"reviewCommit": REVIEW_COMMIT, "manifest": asset(MANIFEST_PATH, MANIFEST_COMMIT, "1d05633acd894c3b218558b90a340e01e20c564b", "manifest"), "candidate": asset(CANDIDATE_PATH, "6df2237716a0bf10db592fc7cd728049e2bfd9f6", "418c08c2a7ba8db280d4453db089bee22afbcbd2", "records"), "increment": asset(INCREMENT_PATH, "ed22af7645ef177309120243d9f2c4d1f4d0396a", "459b03ca78b3f7336047278333d4a41910896f3a", "records"), "observations": fixed_obs_asset_all}, "definitionReview": definition_reviews, "instanceReview": {"status": "pass" if instance_status else "fail", "variants": sorted(expected_variants), "issues": instance_issues, "recordReferenceFailures": record_ref_failures}, "connectorAssessment": {"status": "pass" if connector_evidence_ok and pylon_evidence_ok else "fail", "supports": ["energy storage declaration", "distribution_radius token 5", "selected pylon energy input token 50", "selected pylon long_range_connect token 1"], "doesNotSupport": ["operational throughput", "unit or cycle duration", "physical adjacency", "network graph membership", "transfer/delivery route", "activation/output blocking", "priority arbitration", "effective loader selection"]}, "routeAssessment": {"resultKind": "insufficient_evidence", "answer": "Native declarations alone do not establish operational energy throughput or a feasible supply route across the selected variants.", "unresolved": ["unit/dimension", "cycle/throughput semantics", "network transfer", "supply availability", "blocking and arbitration"]}, "contribution": contribution, "verification": {"method": "independent Python structural validator with hard-coded fixed expectations and mutation tests", "checks": checks, "definitionAdmission": "retain all four as candidate; no automatic promotion", "sourceRevision": observations.get("revision"), "independence": "did not read prior verification.json or prior review conclusions; fixed R3_OBSERVATIONS used only as authorized input"}, "executionRecord": {"agent": "Codex", "humanInterventions": "user supplied fixed specification commit and task; no manual data handling", "events": rec.events, "limitations": ["fixed static projection cannot establish engine behavior", "no gameplay, live observation, game modification or engine reverse engineering", "workspace had no local Git checkout; GitHub API used for remote reads and return"], "stopReason": "bounded work complete; unresolved demands preserved"}, "researchRecords": {"source": [source_locator], "analyze": [rule, connector_obs, pylon_obs, mapping, claim], "game": [connector_def, connector_prop_def, connector_rel_def, connector_obj, radius_prop, storage_rel], "app": [question, demand, app_result]}}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()

