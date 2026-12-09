import argparse
import hashlib
import json
from pathlib import Path


SNAPSHOT = {"id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37", "scope": "riftbreaker"}
VARIANT = "packs/00_win_data.zip"
DEF_ID = "riftbreaker:definition:ktc-native-context-selector"
DEF_REV = "rb-r24-native-context-selector-1"


def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(v):
    return hashlib.sha256(canonical(v).encode("utf-8")).hexdigest()


def member(source, name):
    return next(x for x in source["selectedMembers"] if x["member"] == name)


def sha(source, name):
    return member(source, name)["occurrences"][0]["sha256"]


def occurrence(source, name):
    return member(source, name)["occurrences"][0]


def entity_lines(source, name, needles):
    rows = occurrence(source, name)["projection"].get("selectors", [])
    return [{"member": name, "line": x["line"], "text": x["text"]} for x in rows if any(n.lower() in x["text"].lower() for n in needles)]


def lua_lines(source, name, needles):
    rows = occurrence(source, name)["projection"].get("keyLines", [])
    return [{"member": name, "line": x["line"], "text": x["text"]} for x in rows if any(n.lower() in x["text"].lower() for n in needles)]


def function_ref(source, name, fn):
    row = next(x for x in occurrence(source, name)["projection"]["functions"] if x["function"] == fn)
    return {"member": name, "selector": f"function {fn}", "startLine": row["context"]["startLine"], "endLine": row["context"]["endLine"]}


def evidence(source, rows, revision="r24-source-extract-1"):
    out = []
    for row in rows:
        if "member" in row:
            out.append({"digest": sha(source, row["member"]), "location": f"local:{VARIANT}/{row['member']}", "revision": revision, "selector": row.get("selector") or f"line:{row.get('line')}"})
    return out


def definition(source):
    return {
        "schema": "ggk.record.r3",
        "scope": "riftbreaker",
        "kind": "game.definition",
        "id": DEF_ID,
        "qualification": "candidate",
        "status": "ok",
        "content": {
            "definitionId": DEF_ID,
            "definitionRevision": DEF_REV,
            "knowledgeKind": "selector",
            "meaning": "Exact source-visible selector/value or bounded reference under a unique native member and function/block window; it does not assert runtime inheritance or effective behavior.",
            "valueOrRoleSpec": {"identity": "snapshot + native variant + member + selector + role", "valueType": "string/object/relationship"},
            "validation": ["Require exact source member occurrence and digest.", "Preserve literal token, direction, role, and selector window.", "Reject existing-but-wrong endpoints, wrong variants, and withdrawn evidence."],
            "uncertaintyPolicy": "Candidate source projection only; opaque engine APIs, runtime inheritance, and effective game behavior remain unresolved.",
            "applicability": {"semanticPredicate": "Exact source-visible selector or bounded function control-flow observation.", "variant": VARIANT, "sourceSnapshot": SNAPSHOT},
            "provenance": evidence(source, [{"member": "lua/buildings/drone_spawner_building.lua", "selector": "functions=FillInitialParams|SpawnLandingSpots|SpawnDrones"}, {"member": "lua/units/air/resource_harvester_drone.lua", "selector": "functions=FindResourceVeinEntity|FindActionTarget"}])
        },
        "definitionRef": {"id": DEF_ID, "revision": DEF_REV, "scope": "riftbreaker"},
        "context": {"knowledgeRevision": DEF_REV, "nativeVariant": VARIANT, "sourceSnapshot": SNAPSHOT},
        "inputs": [SNAPSHOT],
        "evidence": evidence(source, [{"member": "lua/buildings/drone_spawner_building.lua", "selector": "functions=FillInitialParams|SpawnLandingSpots|SpawnDrones"}, {"member": "lua/units/air/resource_harvester_drone.lua", "selector": "functions=FindResourceVeinEntity|FindActionTarget"}]),
        "coverage": {"demandRefs": ["r24-q-native-context-and-ground-health"], "state": "sufficient_for_bounded_candidate", "limits": ["No runtime inheritance, spawn success, valid spot count, resource credit, or effective semantic admission."]}
    }


def claim(source, cid, assertion, refs, demand="r24-q-native-context-and-ground-health"):
    return {
        "schema": "ggk.record.r3",
        "scope": "riftbreaker",
        "kind": "analyze.claim",
        "id": cid,
        "qualification": "candidate",
        "status": "ok",
        "definitionRef": {"id": DEF_ID, "revision": DEF_REV, "scope": "riftbreaker"},
        "context": {"knowledgeRevision": DEF_REV, "nativeVariant": VARIANT, "sourceSnapshot": SNAPSHOT},
        "content": {"assertion": assertion, "applicability": {"nativeVariant": VARIANT, "role": assertion.get("sourceRole", "selector"), "selector": assertion.get("selector", "bounded source selector")}, "definitionRef": {"id": DEF_ID, "revision": DEF_REV, "scope": "riftbreaker"}, "identityQualification": "literal source candidate; not effective identity"},
        "evidence": evidence(source, refs),
        "coverage": {"demandRefs": [demand], "state": "sufficient_for_bounded_candidate", "limits": ["Source-visible only; no engine semantics, runtime inheritance, spawn success, effective eligibility, or player credit."]},
        "inputs": [{"id": DEF_ID, "revision": DEF_REV, "scope": "riftbreaker"}],
        "conflictRefs": [], "mappingRefs": [], "qualificationBasis": {"method": "Exact member/selector extraction with independent direct ZIP and .NET verification", "evidenceWindow": [x.get("selector", x.get("line")) for x in refs]}
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    root = Path(args.work)
    source = json.loads((root / "SOURCE_EXTRACT.json").read_text(encoding="utf-8"))
    independent = json.loads((root / "INDEPENDENT_CHECK.json").read_text(encoding="utf-8-sig"))
    dotnet = json.loads((root / "DOTNET_SOURCE_CHECK.json").read_text(encoding="utf-8-sig"))
    facts = {
        "schema": "ggk.t20.native_context_autonomy_r24.source_evidence",
        "sourceSnapshot": SNAPSHOT,
        "archive": {"path": VARIANT, "sha256": source["archiveSha256"], "authorizedLocalRead": True},
        "selectedMembers": [{"member": x["member"], "occurrenceCount": x["occurrenceCount"], "bytes": x["occurrences"][0]["bytes"], "sha256": x["occurrences"][0]["sha256"]} for x in source["selectedMembers"]],
        "chains": {
            "buildingToLanding": {
                "fields": entity_lines(source, "entities/buildings/resources/crystal_collector.ent", ["drone_search_radius", "drone_blueprint", "drone_attachments", "drone_per_spot"]),
                "consumer": function_ref(source, "lua/buildings/drone_spawner_building.lua", "SpawnLandingSpots"),
                "consumerLines": lua_lines(source, "lua/buildings/drone_spawner_building.lua", ["Split", "SpawnAndAttachEntity", "Insert"]),
                "boundary": "Source-visible attachment entity creation only; no valid spot count or spawn success."
            },
            "buildingToDrone": {
                "consumer": function_ref(source, "lua/buildings/drone_spawner_building.lua", "SpawnDrones"),
                "consumerLines": lua_lines(source, "lua/buildings/drone_spawner_building.lua", ["SpawnEntity", "SetCurrentTarget", "drone_blueprint"]),
                "boundary": "SpawnEntity and SetCurrentTarget are source calls; engine behavior unresolved."
            },
            "radiusAndTarget": {
                "buildingParams": function_ref(source, "lua/buildings/drone_spawner_building.lua", "FillInitialParams"),
                "droneParams": function_ref(source, "lua/units/air/resource_harvester_drone.lua", "FillInitialParams"),
                "targetFork": function_ref(source, "lua/units/air/resource_harvester_drone.lua", "FindActionTarget"),
                "resourceCandidate": function_ref(source, "lua/units/air/resource_harvester_drone.lua", "FindResourceVeinEntity"),
                "lines": lua_lines(source, "lua/units/air/resource_harvester_drone.lua", ["drone_search_radius", "search_type", "harvest_vegetation", "ResourceComponent,GridMarkerComponent", "IsResourceUnlocked", "FindEntitiesByPredicateInRadius"]),
                "boundary": "The source-visible branch depends on data; API matching, type semantics and effective branch remain unknown."
            },
            "groundBaseHealth": {
                "source": entity_lines(source, "entities/units/ground/stregaros_crystal.ent", ["name", "base_blueprint"]),
                "directTarget": source["baseReferenceResolution"]["directMatches"],
                "health": entity_lines(source, "entities/units/ground/stregaros_alpha.ent", ["name", "base_blueprint", "max_health", "health"]),
                "nextTarget": source["baseReferenceResolution"]["nextMatches"],
                "boundary": "Exact named blocks and selectors are resolved; runtime inheritance/effective health is not inferred."
            }
        },
        "resourceEligibility": source["resourceEligibilitySearch"],
        "verificationSummary": {"pythonIndependent": independent["status"], "dotnetAllUnique": dotnet["allUnique"], "dotnetExpectedHashes": dotnet["memberHashExpected"], "dotnetSourceChecks": dotnet["sourceChecks"], "wrongVariant": dotnet["wrongVariant"]},
        "limits": source["limits"]
    }
    (root / "SOURCE_EVIDENCE.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    defs = [definition(source)]
    claims = []
    claims.append(claim(source, "riftbreaker:r24:object:crystal-collector-spawner", {"kind": "game.object", "sourceRole": "building-consumer-script", "selector": "lua/buildings/drone_spawner_building.lua:functions=FillInitialParams|SpawnLandingSpots|SpawnDrones", "content": {"id": "r24:native:lua/buildings/drone_spawner_building.lua", "member": "lua/buildings/drone_spawner_building.lua", "role": "consumer_script", "memberSha256": sha(source, "lua/buildings/drone_spawner_building.lua")}}, [{"member": "lua/buildings/drone_spawner_building.lua", "selector": "function FillInitialParams"}, {"member": "lua/buildings/drone_spawner_building.lua", "selector": "function SpawnLandingSpots"}, {"member": "lua/buildings/drone_spawner_building.lua", "selector": "function SpawnDrones"}]))
    claims.append(claim(source, "riftbreaker:r24:object:harvester-script", {"kind": "game.object", "sourceRole": "drone-consumer-script", "selector": "lua/units/air/resource_harvester_drone.lua:functions=FindActionTarget|FindResourceVeinEntity", "content": {"id": "r24:native:lua/units/air/resource_harvester_drone.lua", "member": "lua/units/air/resource_harvester_drone.lua", "role": "consumer_script", "memberSha256": sha(source, "lua/units/air/resource_harvester_drone.lua")}}, [{"member": "lua/units/air/resource_harvester_drone.lua", "selector": "function FindActionTarget"}, {"member": "lua/units/air/resource_harvester_drone.lua", "selector": "function FindResourceVeinEntity"}]))
    claims.append(claim(source, "riftbreaker:r24:object:stregaros-crystal", {"kind": "game.object", "sourceRole": "ground-unit-variant", "selector": "member=entities/units/ground/stregaros_crystal.ent/header", "content": {"id": "r24:native:entities/units/ground/stregaros_crystal.ent", "member": "entities/units/ground/stregaros_crystal.ent", "name": "units/ground/stregaros_crystal", "memberSha256": sha(source, "entities/units/ground/stregaros_crystal.ent")}}, [{"member": "entities/units/ground/stregaros_crystal.ent", "selector": "header+base_blueprint"}]))
    claims.append(claim(source, "riftbreaker:r24:object:stregaros-alpha", {"kind": "game.object", "sourceRole": "ground-unit-base-target", "selector": "member=entities/units/ground/stregaros_alpha.ent/header+HealthDesc", "content": {"id": "r24:native:entities/units/ground/stregaros_alpha.ent", "member": "entities/units/ground/stregaros_alpha.ent", "name": "units/ground/stregaros_alpha", "healthSelectors": {"max_health": "800", "health": "800"}, "memberSha256": sha(source, "entities/units/ground/stregaros_alpha.ent")}}, [{"member": "entities/units/ground/stregaros_alpha.ent", "selector": "header+HealthDesc"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:collector-landing-attachment", {"kind": "game.relationship", "sourceRole": "source-control-flow", "selector": "SpawnLandingSpots:Split->SpawnAndAttachEntity->Insert", "content": {"participants": [{"role": "sourceField", "id": "r24:native:building:drone_attachments", "token": "att_landing,att_landing_1,att_landing_2"}, {"role": "consumerCall", "id": "r24:native:lua:SpawnAndAttachEntity", "token": "SpawnAndAttachEntity(self.entity, spot)"}, {"role": "storedCollection", "id": "r24:native:self.drone_landing_spots", "token": "self.drone_landing_spots"}], "relation": "source-visible attachment-token to landing-entity path"}}, [{"member": "entities/buildings/resources/crystal_collector.ent", "selector": "line:93"}, {"member": "lua/buildings/drone_spawner_building.lua", "selector": "function SpawnLandingSpots"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:collector-radius-transfer", {"kind": "game.relationship", "sourceRole": "source-control-flow", "selector": "building drone_search_radius -> harvester search_radius", "content": {"participants": [{"role": "buildingField", "id": "r24:native:building:drone_search_radius", "token": "drone_search_radius"}, {"role": "spawnerRead", "id": "r24:native:spawner:GetFloatOrDefault", "token": "GetFloatOrDefault(\"drone_search_radius\")"}, {"role": "droneRead", "id": "r24:native:harvester:GetFloat", "token": "GetFloat(\"drone_search_radius\")"}], "relation": "source-visible radius parameter handoff"}}, [{"member": "lua/buildings/drone_spawner_building.lua", "selector": "function FillInitialParams"}, {"member": "lua/units/air/resource_harvester_drone.lua", "selector": "function FillInitialParams"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:crystal-search-predicate", {"kind": "game.relationship", "sourceRole": "source-control-flow", "selector": "FindResourceVeinEntity predicate", "content": {"participants": [{"role": "droneField", "id": "r24:native:drone:search_type", "token": "crystal"}, {"role": "predicateType", "id": "r24:native:predicate:type", "token": "type=self.search_type"}, {"role": "predicateSignature", "id": "r24:native:predicate:signature", "token": "ResourceComponent,GridMarkerComponent"}, {"role": "playerCondition", "id": "r24:native:predicate:unlock", "token": "PlayerService:IsResourceUnlocked(self.player, result.first)"}], "relation": "conditional source-visible resource-candidate predicate"}}, [{"member": "entities/units/drones/drone_crystal_collector.ent", "selector": "line:26"}, {"member": "lua/units/air/resource_harvester_drone.lua", "selector": "function FindResourceVeinEntity"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:stregaros-direct-base", {"kind": "game.relationship", "sourceRole": "native-reference", "selector": "stregaros_crystal base_blueprint", "content": {"participants": [{"role": "source", "id": "r24:native:entities/units/ground/stregaros_crystal.ent", "token": "units/ground/stregaros_crystal"}, {"role": "target", "id": "r24:native:entities/units/ground/stregaros_alpha.ent", "token": "units/ground/stregaros_alpha"}], "relation": "literal base_blueprint reference; runtime inheritance unknown"}}, [{"member": "entities/units/ground/stregaros_crystal.ent", "selector": "line:5"}, {"member": "entities/units/ground/stregaros_alpha.ent", "selector": "line:3"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:stregaros-health-selector", {"kind": "game.relationship", "sourceRole": "native-selector", "selector": "stregaros_alpha HealthDesc", "content": {"participants": [{"role": "member", "id": "r24:native:entities/units/ground/stregaros_alpha.ent", "token": "units/ground/stregaros_alpha"}, {"role": "selector", "id": "r24:native:selector:HealthDesc.max_health", "token": "max_health"}, {"role": "literal", "id": "r24:native:value:800", "token": "800"}], "relation": "named health selector/value in exact target member; not effective inherited health"}}, [{"member": "entities/units/ground/stregaros_alpha.ent", "selector": "lines:22-25"}]))
    claims.append(claim(source, "riftbreaker:r24:relation:stregaros-next-base", {"kind": "game.relationship", "sourceRole": "native-reference", "selector": "stregaros_alpha base_blueprint", "content": {"participants": [{"role": "source", "id": "r24:native:entities/units/ground/stregaros_alpha.ent", "token": "units/ground/stregaros_alpha"}, {"role": "target", "id": "r24:native:entities/units/ground/stregaros.ent#stregaros_base", "token": "units/ground/stregaros_base"}], "relation": "literal next base reference resolved to named block; runtime inheritance unknown"}}, [{"member": "entities/units/ground/stregaros_alpha.ent", "selector": "line:5"}, {"member": "entities/units/ground/stregaros.ent", "selector": "line:310"}]))
    claims.append(claim(source, "riftbreaker:r24:claim:resource-type-negative", {"kind": "game.relationship", "sourceRole": "bounded-negative-search", "selector": "ResourceComponent type_produced scan", "content": {"participants": [{"role": "searchToken", "id": "r24:native:drone:search_type", "token": "crystal"}, {"role": "searchResult", "id": "r24:native:resource-scan:no-exact-type-produced-crystal", "token": "no exact type_produced=crystal match in bounded EntityBlueprint scan"}], "relation": "bounded absence result; engine-side classification unresolved"}}, [{"member": "entities/items/loot/resources/sample_crystal.ent", "selector": "ResourceComponent type_produced=sample_crystal"}]))

    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:r24-native-context-autonomy-candidate",
        "scope": "riftbreaker",
        "frameworkRevision": "AI-Native-R3",
        "baseManifestRef": {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"},
        "sourceSnapshotRefs": [SNAPSHOT],
        "definitionRevisionRefs": [{"id": DEF_ID, "revision": DEF_REV, "scope": "riftbreaker"}],
        "executionRecordRef": {"location": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/EXECUTION.json", "revision": "r24-final"},
        "extensions": {"status": "candidate_only_not_effective_game", "newClaimCounts": {"definitions": len(defs), "claims": len(claims), "relationships": sum(c["content"]["assertion"]["kind"] == "game.relationship" for c in claims), "objects": sum(c["content"]["assertion"]["kind"] == "game.object" for c in claims)}, "r23Reuse": {"payload": "5cf8ca0dbbb0db398c8ad98d9b39743746f366f2", "receiverAdjudication": "7922a2d5e705ee8203576ed01d7479f7b90bd5ae", "reusedAsPriorEvidence": True, "notReextracted": True}},
        "unresolvedRefs": [{"id": "r24:unresolved:engine-api-and-effective-collector", "reason": "Source calls do not establish engine predicate semantics, data inheritance, valid landing spot count, spawn success, effective crystal eligibility, harvesting completion or player credit."}, {"id": "r24:unresolved:independent-ai-context", "reason": "Same continuation context; no independent-AI acceptance claimed."}],
        "verificationRefs": [{"location": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/SOURCE_EVIDENCE.json", "revision": "r24-final"}, {"location": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/DOTNET_SOURCE_CHECK.json", "revision": "r24-final"}, {"location": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/INDEPENDENT_CHECK.json", "revision": "r24-final"}, {"location": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/CONSUMER_TESTS.json", "revision": "r24-final"}],
        "changes": {"game": {"game.definition": defs}, "analyze": {"analyze.claim": claims}}
    }
    (root / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"definitions": len(defs), "claims": len(claims), "relationships": sum(c["content"]["assertion"]["kind"] == "game.relationship" for c in claims), "objects": sum(c["content"]["assertion"]["kind"] == "game.object" for c in claims)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
