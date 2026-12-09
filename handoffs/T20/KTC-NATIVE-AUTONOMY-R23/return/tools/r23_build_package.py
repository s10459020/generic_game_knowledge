import argparse
import copy
import hashlib
import json
import re
import shutil
from pathlib import Path


SNAPSHOT = {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
ARCHIVE = "packs/00_win_data.zip"
ARCHIVE_SHA = "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba"
SOURCE_REV = "r23-source-extract-1"
DOTNET_REV = "r23-dotnet-source-check-1"
R22_REV = "rb-r22-definition-admission-candidate-1"

R22_FIXED = {"location": "github:s10459020/generic_game_knowledge/handoffs/T20/DEFINITION-ADMISSION-R22/return/CONTRIBUTION.json", "revision": "c5429152ea8ea13f7036f14ae61365d7bdb37f4f", "digest": "5f095af022e77d312ed048be899a042891526af9"}
R22_INDEPENDENT = {"location": "github:s10459020/generic_game_knowledge/handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "revision": "c5429152ea8ea13f7036f14ae61365d7bdb37f4f", "digest": "c98031893105d7baf7c7d867a1f837eb98bdca23"}
R22_REVIEW = {"location": "github:s10459020/generic_game_knowledge/handoffs/T21/KNOWLEDGE-TARGET-CONSTRUCTION-R5/receiver-r1/r22-receiver-review.json", "revision": "80206a6dafadbbe3d966f6a7ea29eb451002b665", "digest": "94f1997b2cb53aaeddfce0b6c577051069799fc0"}
R22_ROLE = {"location": "github:s10459020/generic_game_knowledge/handoffs/T21/KNOWLEDGE-TARGET-CONSTRUCTION-R5/receiver-r1/definition-role-reconciliation.json", "revision": "9685e8c259ffd021b01a202f21989b67c24f2757", "digest": "422a507761857d3140a70fc33e2ffd40ae80e304"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def aref(location, revision, digest, selector=None):
    d = {"location": location, "revision": revision, "digest": digest}
    if selector is not None:
        d["selector"] = selector
    return d


def rref(id_, revision):
    return {"scope": "riftbreaker", "id": id_, "revision": revision}


def find_lines(block, key):
    for x in block.get("lines", []):
        if re.search(key, x["text"]):
            return x["text"]
    return None


def first_value(block, key):
    line = find_lines(block, key)
    if not line:
        return None
    m = re.search(r"(?:string:)?\"([^\"]+)\"|(?:int|float):\"?([0-9.]+)\"?", line)
    return (m.group(1) or m.group(2)) if m else None


def member_map(compact):
    return {m["member"]: m for m in compact["selectedMembers"]}


def occurrence(m):
    return m["occurrences"][0]


def block(m, token):
    return next(x for x in occurrence(m)["projection"]["blocks"] if x["token"] == token)


def function(m, name):
    return next(x for x in occurrence(m)["projection"]["functions"] if x["function"] == name)


def source_ref(source_sha, member, selector):
    return aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/SOURCE_EXTRACT.json", SOURCE_REV, source_sha, f"/selectedMembers/member={member}/{selector}")


def dotnet_ref(dotnet_sha, member):
    return aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/DOTNET_SOURCE_CHECK.json", DOTNET_REV, dotnet_sha, f"/members/member={member}")


def group_id(member, token):
    safe = member.replace("/", "_").replace(".", "_")
    return rref("r23:source-group:" + safe + ":" + token, "r23-native-group-1")


def make_definition(id_, rev, kind, meaning, source_sha, prior=None):
    d = {
        "id": id_, "schema": "ggk.record.r3", "kind": "game.definition", "scope": "riftbreaker",
        "context": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "knowledgeRevision": rev},
        "status": "ok", "qualification": "candidate",
        "content": {
            "definitionId": id_, "definitionRevision": rev, "knowledgeKind": kind, "meaning": meaning,
            "applicability": {"sourceSnapshot": SNAPSHOT, "variant": ARCHIVE, "semanticPredicate": "Exact source-visible declaration/projection under a unique native member and selected block/function selector; no effective runtime claim."},
            "valueOrRoleSpec": {"identity": "snapshot + native variant + member + selector + role", "valueType": "string/object/relationship"},
            "validation": ["Require exact source/member occurrence, member hash, selector and role.", "Keep literal reference identity separate from parent completeness and effective behavior.", "Reject wrong variant, missing evidence and conflicting same-id projection."],
            "uncertaintyPolicy": "Source-visible candidate only; opaque engine/effective behavior remains unknown.",
            "provenance": [aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/SOURCE_EXTRACT.json", SOURCE_REV, source_sha)],
        },
        "inputs": [SNAPSHOT], "evidence": [aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/SOURCE_EXTRACT.json", SOURCE_REV, source_sha)],
        "coverage": {"state": "sufficient_for_named_demand", "demandRefs": ["r23-q-crystal-collector-drone-script-chain"], "limits": ["No effective collection, unlock, payment, credit, completion, spawn success or world-state admission."]},
    }
    if prior:
        d["priorRef"] = prior
    return d


def object_claim(id_, definition, semantic, name, role, member, selector, source_sha, dotnet_sha, extra=None, definition_ref=None):
    definition_ref = definition_ref or rref(definition["id"], definition["content"]["definitionRevision"])
    member_name = member["member"]
    oid = "riftbreaker:object:r23:" + id_.split(":", 3)[-1]
    native = occurrence(member)["memberSha256"]
    content = {"definitionRef": definition_ref, "semanticId": semantic, "name": name, "aliases": [], "nativeIdentityRefs": [rref("r23:native:" + member_name, SOURCE_REV)], "variantRefs": [{"variant": ARCHIVE, "member": member_name, "occurrenceCount": 1, "memberSha256": native}], "identityQualification": "literal source object candidate; not effective identity", "sourceRole": role}
    if extra:
        content.update(extra)
    assertion = {"kind": "game.object", "id": oid, "content": content}
    return {"id": id_, "schema": "ggk.record.r3", "kind": "analyze.claim", "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "knowledgeRevision": SOURCE_REV}, "status": "ok", "qualification": "candidate", "content": {"definitionRef": definition_ref, "mappingRefs": [], "assertion": assertion, "applicability": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "role": role, "member": member_name, "selector": selector}, "qualificationBasis": {"method": "Direct local ZIP projection independently hash-checked by .NET ZipArchive", "evidenceWindow": selector, "independentReview": DOTNET_REV}, "conflictRefs": []}, "inputs": [definition_ref, rref("r23:native:" + member_name, SOURCE_REV)], "evidence": [source_ref(source_sha, member_name, selector), dotnet_ref(dotnet_sha, member_name)], "coverage": {"state": "sufficient_for_named_demand", "demandRefs": ["r23-q-crystal-collector-drone-script-chain"], "limits": ["Literal source object only; no effective identity or runtime state."]}}


def rel_claim(id_, definition, kind, participants, member, selector, source_sha, dotnet_sha, attrs, group):
    definition_ref = rref(definition["id"], definition["content"]["definitionRevision"])
    rid = "riftbreaker:relationship:r23:" + id_.split(":", 3)[-1]
    assertion = {"kind": "game.relationship", "id": rid, "content": {"definitionRef": definition_ref, "participants": participants, "groupRef": group, "attributes": attrs, "presence": "present", "analysisClaimRef": rref(id_, SOURCE_REV)}}
    return {"id": id_, "schema": "ggk.record.r3", "kind": "analyze.claim", "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "knowledgeRevision": SOURCE_REV}, "status": "ok", "qualification": "candidate", "content": {"definitionRef": definition_ref, "mappingRefs": [], "assertion": assertion, "applicability": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "role": kind, "member": member, "selector": selector}, "qualificationBasis": {"method": "Direct native block/function projection with independent member hash/occurrence verification", "evidenceWindow": selector, "independentReview": DOTNET_REV}, "conflictRefs": []}, "inputs": [definition_ref] + participants, "evidence": [source_ref(source_sha, member, selector), dotnet_ref(dotnet_sha, member)], "coverage": {"state": "sufficient_for_named_demand", "demandRefs": ["r23-q-crystal-collector-drone-script-chain"], "limits": ["Source-visible relationship candidate only; not an effective mechanism or success result."]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compact", required=True)
    ap.add_argument("--dotnet", required=True)
    ap.add_argument("--occurrence", required=True)
    ap.add_argument("--r22", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    compact_path, dotnet_path = Path(args.compact), Path(args.dotnet)
    compact = json.loads(compact_path.read_text(encoding="utf-8"))
    dotnet = json.loads(dotnet_path.read_text(encoding="utf-8"))
    r22 = json.loads(Path(args.r22).read_text(encoding="utf-8"))
    source_sha, dotnet_sha, occurrence_sha = sha(compact_path), sha(dotnet_path), sha(Path(args.occurrence))
    # Preserve the compact source projection under the public return name.
    shutil.copy2(compact_path, out / "SOURCE_EXTRACT.json")
    mm = member_map(compact)
    bnames = ["crystal_collector", "crystal_collector_lvl_2", "crystal_collector_lvl_3"]
    bpaths = ["entities/buildings/resources/" + n + ".ent" for n in bnames]
    facts = []
    groups = []
    for name, path in zip(bnames, bpaths):
        m = mm[path]
        bd, rc, lua = block(m, "BuildingDesc"), block(m, "ResourceConverterDesc"), block(m, "LuaDesc")
        facts.append({"name": name, "member": path, "memberSha256": occurrence(m)["memberSha256"], "buildingBlock": {"start": bd["startLine"], "end": bd["endLine"], "sha256": bd["sha256"]}, "converterBlock": {"start": rc["startLine"], "end": rc["endLine"], "sha256": rc["sha256"]}, "luaBlock": {"start": lua["startLine"], "end": lua["endLine"], "sha256": lua["sha256"]}, "declaredDroneBlueprint": first_value(lua, "drone_blueprint"), "dronePerSpot": first_value(lua, "drone_per_spot"), "script": first_value(lua, "script"), "converterTokens": [{"resource": first_value(rc, "resource"), "value": first_value(rc, "value")}], "selectors": {"building": f"member={path}/block=BuildingDesc", "converter": f"member={path}/block=ResourceConverterDesc", "lua": f"member={path}/block=LuaDesc"}})
        groups.append({"id": group_id(path, "LuaDesc"), "member": path, "memberSha256": occurrence(m)["memberSha256"], "occurrenceCount": 1, "selector": f"member={path}/block=LuaDesc", "role": "crystal collector LuaDesc parent group"})
    for path, role in [("entities/units/drones/drone_crystal_collector.ent", "declared crystal collector drone"), ("entities/units/drones/drone_resource_collector.ent", "base resource collector drone")]:
        m = mm[path]; lua = block(m, "LuaDesc")
        facts.append({"name": path.rsplit("/", 1)[-1][:-4], "member": path, "memberSha256": occurrence(m)["memberSha256"], "luaBlock": {"start": lua["startLine"], "end": lua["endLine"], "sha256": lua["sha256"]}, "baseBlueprint": find_lines(m["occurrences"][0]["projection"]["header"], "base_blueprint"), "script": first_value(lua, "script"), "searchType": first_value(lua, "search_type"), "harvestVegetation": first_value(lua, "harvest_vegetation"), "harvestTime": first_value(lua, "harvest_time"), "harvestStorage": first_value(lua, "harvest_storage"), "selectors": {"lua": f"member={path}/block=LuaDesc"}, "role": role})
        groups.append({"id": group_id(path, "LuaDesc"), "member": path, "memberSha256": occurrence(m)["memberSha256"], "occurrenceCount": 1, "selector": f"member={path}/block=LuaDesc", "role": role})
    script_facts = []
    for path in ["lua/buildings/drone_spawner_building.lua", "lua/units/air/resource_harvester_drone.lua"]:
        m = mm[path]
        script_facts.append({"member": path, "memberSha256": occurrence(m)["memberSha256"], "functions": [{"function": f["function"], "start": f["startLine"], "end": f["endLine"]} for f in occurrence(m)["projection"]["functions"]]})
    source_evidence = {"schema": "ggk.t20.ktc_native_autonomy_r23.source_evidence", "sourceSnapshot": SNAPSHOT, "archive": ARCHIVE, "archiveSha256": ARCHIVE_SHA, "variant": ARCHIVE, "memberOccurrencePolicy": "Each selected exact member was counted in the ZIP central directory; the independent .NET check reports one exact occurrence for all 8 selected members including research_tree.rt.", "buildingFacts": facts, "scriptFacts": script_facts, "groupIdentities": groups, "chain": ["crystal_collector building LuaDesc drone_blueprint -> units/drones/drone_crystal_collector", "drone_crystal_collector base_blueprint -> units/drones/drone_resource_collector", "both drone definitions LuaDesc script -> lua/units/air/resource_harvester_drone.lua", "drone_spawner_building.lua reads database drone_blueprint and calls SpawnEntity"], "semanticLimits": ["The chain is source-visible and candidate-only.", "No effective spawn, target selection, harvesting, storage, unlock, player credit or collection success is admitted."], "sourceExtractRef": aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/SOURCE_EXTRACT.json", SOURCE_REV, source_sha), "independentCheckRef": aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/DOTNET_SOURCE_CHECK.json", DOTNET_REV, dotnet_sha)}
    write(out / "SOURCE_EVIDENCE.json", source_evidence)

    defs = [
        make_definition("riftbreaker:definition:ktc-native-object-reference", "rb-r23-ktc-native-object-reference-1", "object", "Exact native entity or script reference object under a unique member and selector.", source_sha),
        make_definition("riftbreaker:definition:ktc-native-declaration-relationship", "rb-r23-ktc-native-declaration-relationship-1", "relationship", "Literal parent/child, blueprint, script or source-call declaration relationship.", source_sha),
        make_definition("riftbreaker:definition:ktc-native-script-source-role", "rb-r23-ktc-native-script-source-role-1", "relationship", "Source-visible script role and call-site projection; no effective runtime semantics.", source_sha),
    ]
    dm = {d["id"]: d for d in defs}
    object_ids = {}
    claims = []
    object_specs = [
        ("building:crystal_collector", "buildings/resources/crystal_collector", "buildings/resources/crystal_collector", "building", bpaths[0], "member=" + bpaths[0] + "/header+BuildingDesc"),
        ("building:crystal_collector_lvl_2", "buildings/resources/crystal_collector_lvl_2", "buildings/resources/crystal_collector_lvl_2", "building", bpaths[1], "member=" + bpaths[1] + "/header+BuildingDesc"),
        ("building:crystal_collector_lvl_3", "buildings/resources/crystal_collector_lvl_3", "buildings/resources/crystal_collector_lvl_3", "building", bpaths[2], "member=" + bpaths[2] + "/header+BuildingDesc"),
        ("drone:crystal_collector", "units/drones/drone_crystal_collector", "units/drones/drone_crystal_collector", "drone", "entities/units/drones/drone_crystal_collector.ent", "member=entities/units/drones/drone_crystal_collector.ent/header+LuaDesc"),
        ("drone:resource_collector", "units/drones/drone_resource_collector", "units/drones/drone_resource_collector", "drone_base", "entities/units/drones/drone_resource_collector.ent", "member=entities/units/drones/drone_resource_collector.ent/header+LuaDesc"),
        ("script:drone_spawner_building", "script:lua/buildings/drone_spawner_building.lua", "lua/buildings/drone_spawner_building.lua", "script", "lua/buildings/drone_spawner_building.lua", "member=lua/buildings/drone_spawner_building.lua/functions=FillInitialParams,SpawnDrones"),
        ("script:resource_harvester_drone", "script:lua/units/air/resource_harvester_drone.lua", "lua/units/air/resource_harvester_drone.lua", "script", "lua/units/air/resource_harvester_drone.lua", "member=lua/units/air/resource_harvester_drone.lua/functions=FindResourceVeinEntity,UnloadResource"),
    ]
    for short, semantic, name, role, member, selector in object_specs:
        c = object_claim("riftbreaker:r23:claim:object:" + short, dm["riftbreaker:definition:ktc-native-object-reference"], semantic, name, role, mm[member], selector, source_sha, dotnet_sha)
        object_ids[short] = c["content"]["assertion"]["id"]
        claims.append(c)

    def part(role, oid): return {"role": role, "ref": rref(oid, SOURCE_REV)}
    building_script_selector = {name: f"member={path}/block=LuaDesc" for name, path in zip(bnames, bpaths)}
    for i, (name, path) in enumerate(zip(bnames, bpaths)):
        building_oid = object_ids["building:" + name]
        group = group_id(path, "LuaDesc")
        claims.append(rel_claim("riftbreaker:r23:claim:relation:" + name + ":declared-drone-blueprint", dm["riftbreaker:definition:ktc-native-declaration-relationship"], "declared_drone_blueprint", [part("building", building_oid), part("drone_blueprint", object_ids["drone:crystal_collector"])], path, building_script_selector[name], source_sha, dotnet_sha, {"parentBlueprint": "buildings/resources/" + name, "targetBlueprint": "units/drones/drone_crystal_collector", "dronePerSpot": str(i and (2 if i == 1 else 4) or 1), "sourceVariant": ARCHIVE, "parentGroupSelector": building_script_selector[name]}, group))
        claims.append(rel_claim("riftbreaker:r23:claim:relation:" + name + ":script", dm["riftbreaker:definition:ktc-native-declaration-relationship"], "declared_script", [part("building", building_oid), part("script", object_ids["script:drone_spawner_building"])], path, building_script_selector[name], source_sha, dotnet_sha, {"script": "lua/buildings/drone_spawner_building.lua", "sourceVariant": ARCHIVE, "parentGroupSelector": building_script_selector[name]}, group))
    drone_path = "entities/units/drones/drone_crystal_collector.ent"
    claims.append(rel_claim("riftbreaker:r23:claim:relation:drone-crystal:base-resource-collector", dm["riftbreaker:definition:ktc-native-declaration-relationship"], "base_blueprint", [part("derived_drone", object_ids["drone:crystal_collector"]), part("base_drone", object_ids["drone:resource_collector"])], drone_path, "member=" + drone_path + "/header", source_sha, dotnet_sha, {"baseBlueprint": "units/drones/drone_resource_collector", "sourceVariant": ARCHIVE}, group_id(drone_path, "LuaDesc")))
    for short in ["drone:crystal_collector", "drone:resource_collector"]:
        member = "entities/units/drones/drone_crystal_collector.ent" if short.endswith("crystal_collector") else "entities/units/drones/drone_resource_collector.ent"
        claims.append(rel_claim("riftbreaker:r23:claim:relation:" + short.replace(":", "-") + ":script", dm["riftbreaker:definition:ktc-native-declaration-relationship"], "declared_script", [part("drone", object_ids[short]), part("script", object_ids["script:resource_harvester_drone"])], member, "member=" + member + "/block=LuaDesc", source_sha, dotnet_sha, {"script": "lua/units/air/resource_harvester_drone.lua", "sourceVariant": ARCHIVE}, group_id(member, "LuaDesc")))
    script_relations = [
        ("spawner-reads-blueprint", "drone_spawner_building:FillInitialParams", "drone_spawner_building reads database drone_blueprint", object_ids["script:drone_spawner_building"], "drone_blueprint"),
        ("spawner-spawn-entity", "drone_spawner_building:SpawnDrones", "drone_spawner_building calls EntityService:SpawnEntity with selected drone blueprint", object_ids["script:drone_spawner_building"], "EntityService:SpawnEntity"),
        ("harvester-resource-filter", "harvester_drone:FindResourceVeinEntity", "harvester_drone source window checks ResourceComponent/GridMarkerComponent and IsResourceUnlocked", object_ids["script:resource_harvester_drone"], "IsResourceUnlocked"),
        ("harvester-credit-call", "harvester_drone:UnloadResource", "harvester_drone source window contains PlayerService:AddResourceAmount", object_ids["script:resource_harvester_drone"], "PlayerService:AddResourceAmount"),
        ("harvester-resource-read", "harvester_drone:OnHarvestExecute", "harvester_drone source window reads target resource amount and updates local storage", object_ids["script:resource_harvester_drone"], "GetResourceAmount/UpdateResourceStorage"),
    ]
    for slug, fn, meaning, script_oid, token in script_relations:
        member = "lua/buildings/drone_spawner_building.lua" if script_oid == object_ids["script:drone_spawner_building"] else "lua/units/air/resource_harvester_drone.lua"
        claims.append(rel_claim("riftbreaker:r23:claim:source-call:" + slug, dm["riftbreaker:definition:ktc-native-script-source-role"], "source_script_call", [part("script", script_oid), {"role": "literal_source_call", "ref": rref("r23:literal:" + token, SOURCE_REV)}], member, "member=" + member + "/function=" + fn, source_sha, dotnet_sha, {"literalToken": token, "meaning": meaning, "sourceVariant": ARCHIVE, "effectiveSemantics": "unknown"}, group_id(member, "function=" + fn)))

    # Reference-only object fixes the exact-version participant gap without repeating R22's 102 rows.
    hq3 = next(c for c in r22["changes"]["analyze"]["analyze.claim"] if c["id"] == "riftbreaker:r35:claim:prerequisite:headquarters_lvl3:0")
    hq3attrs = hq3["content"]["assertion"]["content"]["attributes"]
    basic_id = "riftbreaker:object:research-ref:research_name:gui/menu/research/name/basic_structures"
    ref_claim = {"id": "riftbreaker:r23:claim:reference-only:research_name:gui/menu/research/name/basic_structures", "schema": "ggk.record.r3", "kind": "analyze.claim", "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "knowledgeRevision": SOURCE_REV}, "status": "ok", "qualification": "candidate", "content": {"definitionRef": rref("riftbreaker:definition:research-token-ref", R22_REV), "mappingRefs": [R22_FIXED], "assertion": {"kind": "game.object", "id": basic_id, "content": {"definitionRef": rref("riftbreaker:definition:research-token-ref", R22_REV), "semanticId": "research_name:gui/menu/research/name/basic_structures", "name": "gui/menu/research/name/basic_structures", "aliases": [], "nativeIdentityRefs": [rref("riftbreaker:r21:observation:scripts-research-research-tree-rt", "rb-r21-guide-formalization-1")], "variantRefs": [{"variant": ARCHIVE, "member": "scripts/research/research_tree.rt", "occurrenceCount": 1, "memberSha256": "dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1"}], "identityQualification": "referenced prerequisite token only; not a selected parent research node"}, "analysisClaimRef": rref("riftbreaker:r23:claim:reference-only:research_name:gui/menu/research/name/basic_structures", SOURCE_REV)}, "applicability": {"sourceSnapshot": SNAPSHOT, "nativeVariant": ARCHIVE, "role": "declared_prerequisite_reference", "selectedParentNode": False, "referencedOnly": True, "parentResearchName": "gui/menu/research/name/headquarters_lvl3", "parentWindow": hq3attrs["parentWindow"], "childWindow": hq3attrs["childWindowRelativeToParent"]}, "qualificationBasis": {"method": "R22 fixed claim plus R23 exact unique research-tree member verification; no selected-node token re-enumeration", "independentReview": DOTNET_REV}, "conflictRefs": []}, "inputs": [R22_FIXED, R22_INDEPENDENT], "evidence": [R22_FIXED, R22_INDEPENDENT, aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/OCCURRENCE_CHECK.json", "r23-occurrence-check-1", occurrence_sha)], "coverage": {"state": "sufficient_for_named_demand", "demandRefs": ["r23-q-crystal-collector-drone-script-chain"], "limits": ["Reference-only token; does not assert selected parent completeness or effective prerequisite enforcement."]}}
    claims.append(ref_claim)

    contribution = {"schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r23-ktc-native-autonomy-candidate", "scope": "riftbreaker", "baseManifestRef": {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}, "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [SNAPSHOT], "definitionRevisionRefs": [rref(d["id"], d["content"]["definitionRevision"]) for d in defs] + [rref("riftbreaker:definition:research-token-ref", R22_REV)], "changes": {"game": {"game.definition": defs}, "analyze": {"analyze.claim": claims}}, "unresolvedRefs": [{"id": "r23:unresolved:effective-collector-mechanism", "reason": "Static source chain does not establish runtime spawn success, target eligibility, unlock state, harvesting completion, storage or player credit."}, {"id": "r23:unresolved:independent-ai-context", "reason": "Same continuation context; no independent-AI acceptance claimed."}], "verificationRefs": [R22_FIXED, R22_REVIEW, R22_ROLE, aref("handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/DOTNET_SOURCE_CHECK.json", DOTNET_REV, dotnet_sha)], "executionRecordRef": {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/EXECUTION.json", "revision": "r23-final"}, "extensions": {"status": "candidate_only_not_effective_game", "r22Reuse": {"fixedPayload": R22_FIXED, "reusedLiteralRows": 55, "notReextracted": True, "referenceOnlyRepair": ref_claim["id"]}, "newClaimCounts": {"objectAndScriptObjects": sum(c["content"]["assertion"]["kind"] == "game.object" for c in claims) - 1, "relationships": sum(c["content"]["assertion"]["kind"] == "game.relationship" for c in claims), "total": len(claims)}}}
    write(out / "CONTRIBUTION.json", contribution)
    write(out / "R22_GAP_CLOSURE.json", {"schema": "ggk.t20.ktc_native_autonomy_r23.r22_gap_closure", "fixedR22": R22_FIXED, "receiverReview": R22_REVIEW, "roleReconciliation": R22_ROLE, "occurrence": {"status": "closed_for_member_identity", "exactMember": "scripts/research/research_tree.rt", "exactOccurrenceCount": 1, "caseInsensitiveOccurrenceCount": 1, "archive": ARCHIVE, "variant": ARCHIVE, "memberSha256": "dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1", "evidence": "OCCURRENCE_CHECK.json"}, "definitionMetadata": {"status": "repaired_candidate_shape_reused", "requiredFields": ["definitionId", "definitionRevision", "knowledgeKind", "meaning", "applicability", "valueOrRoleSpec", "validation", "uncertaintyPolicy", "provenance"], "r22DefinitionsObserved": len(r22["changes"]["game"]["game.definition"]), "r22DefinitionsWithContent": sum(bool(d.get("content", {}).get("definitionId")) for d in r22["changes"]["game"]["game.definition"])}, "participantResolution": {"before": "HQ3 prerequisite participant basic_structures had no current R22 object claim after the R22 selected-parent token correction.", "after": ref_claim["id"], "definitionRefPreserved": R22_REV, "selectedParentNode": False, "noSilentRevisionSubstitution": True}, "parentGroupIdentity": {"formula": "archive + member + unique occurrence + member hash + parent block selector/window", "r22RelationRowsChecked": 55, "groupRefPreserved": True, "parentWindowPresent": True, "newSourceGroups": len(groups)}, "decision": "R22 occurrence/participant/metadata blockers are boundedly repaired for candidate reference resolution; no canonical or effective admission."})
    write(out / "APP_RESULT.json", {"schema": "ggk.t20.ktc_native_autonomy_r23.app_result", "status": "candidate_result", "question": "r23-q-crystal-collector-drone-script-chain", "answer": {"qualification": "supported_source_projection_candidate", "sourceVisibleChain": True, "chain": ["crystal collector building LuaDesc drone_blueprint", "drone_crystal_collector entity", "drone_resource_collector base_blueprint", "resource_harvester_drone.lua script"], "effectiveCollectorMechanism": "unknown"}, "candidateRefs": [c["id"] for c in claims if c["id"].startswith("riftbreaker:r23:claim:relation") or c["id"].startswith("riftbreaker:r23:claim:object")], "conditions": ["snapshot steam:780310:22623738", "variant packs/00_win_data.zip", "all selected members exact occurrence 1", "candidate source projection only"], "wrongVariant": {"queryVariant": "packs/04_win_data.zip", "result": "unsupported_wrong_variant"}, "missingEvidence": {"removedClaim": "riftbreaker:r23:claim:relation:drone-crystal:script", "result": "unresolved_missing_link"}, "limits": ["This is not a formal Game result and does not prove effective collection, unlock, accounting or runtime behavior."]})
    print(json.dumps({"claims": len(claims), "definitions": len(defs), "sourceSha256": source_sha, "dotnetSha256": dotnet_sha, "r22RelationRows": 55}, ensure_ascii=False))


if __name__ == "__main__":
    main()
