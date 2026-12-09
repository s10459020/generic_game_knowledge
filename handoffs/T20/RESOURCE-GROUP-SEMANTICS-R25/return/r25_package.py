import argparse
import hashlib
import json
from pathlib import Path


SNAPSHOT = {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
VARIANT = "packs/00_win_data.zip"
DEF_OBJECT = {"scope": "riftbreaker", "id": "riftbreaker:definition:resource-group-native-object", "revision": "rb-r25-resource-group-native-object-1"}
DEF_PROPERTY = {"scope": "riftbreaker", "id": "riftbreaker:definition:resource-group-native-property", "revision": "rb-r25-resource-group-native-property-1"}
DEF_REL = {"scope": "riftbreaker", "id": "riftbreaker:definition:resource-group-declaration-relationship", "revision": "rb-r25-resource-group-declaration-relationship-1"}


def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(v):
    return hashlib.sha256(canonical(v).encode("utf-8")).hexdigest()


def member(source, name):
    return next(x for x in source["selectedMembers"] if x["member"] == name)


def occ(source, name):
    return member(source, name)["occurrences"][0]


def member_sha(source, name):
    return occ(source, name)["sha256"]


def selectors(source, name, needles):
    rows = occ(source, name)["projection"].get("baseAndSelectors", [])
    return [{"member": name, "line": r["line"], "text": r["context"]["lines"][0]["text"] if r["context"]["lines"] else ""} for r in rows if any(n.lower() in str(r).lower() for n in needles)]


def all_hits(source, name, token):
    rows = occ(source, name)["projection"].get("baseAndSelectors", []) + occ(source, name)["projection"].get("functions", [])
    return [r for r in rows if token.lower() in json.dumps(r, ensure_ascii=False).lower()]


def converter_rows(source, name):
    return occ(source, name)["projection"]["gameplayResources"]


def find_line(source, name, token):
    rows = occ(source, name)["projection"].get("baseAndSelectors", []) + occ(source, name)["projection"].get("functions", [])
    return [r["line"] for r in rows if token.lower() in json.dumps(r, ensure_ascii=False).lower()]


def source_ref(source, member_name, selector, line=None):
    return {"scope": "riftbreaker", "id": f"r25:source:{member_name}:{selector}", "revision": "r25-source-extract-1", "member": member_name, "memberSha256": member_sha(source, member_name), "selector": selector, **({"line": line} if line is not None else {})}


def evidence_refs(source, refs):
    return [{"scope": "riftbreaker", "id": f"r25:evidence:{r['member']}:{r['selector']}", "revision": "r25-source-extract-1", "member": r["member"], "memberSha256": member_sha(source, r["member"]), "selector": r["selector"]} for r in refs]


def definition(def_ref, meaning, knowledge_kind, source, demand):
    return {
        "schema": "ggk.record.r3", "id": def_ref["id"], "scope": "riftbreaker", "kind": "game.definition", "qualification": "candidate", "status": "ok",
        "content": {
            "definitionId": def_ref["id"], "definitionRevision": def_ref["revision"], "knowledgeKind": knowledge_kind, "meaning": meaning,
            "applicability": {"semanticPredicate": "Exact source-visible native member/block projection; no effective engine or runtime claim.", "variant": VARIANT, "sourceSnapshot": SNAPSHOT},
            "valueOrRoleSpec": {"identity": "snapshot + native variant + member + selector + role", "valueType": "string/object/relationship"},
            "validation": ["Require exact member occurrence, digest, selector and role.", "Preserve literal order and named group fields.", "Reject wrong variant, missing shared/local evidence, and alternative-vs-required promotion."],
            "uncertaintyPolicy": "Candidate source projection only; ResourceConverterDesc grammar, engine selection, effective flow and rates remain unknown.",
            "provenance": [{"scope": "riftbreaker", "id": "r25:source-extract", "revision": "r25-source-extract-1"}]
        },
        "context": {"knowledgeRevision": def_ref["revision"], "nativeVariant": VARIANT, "sourceSnapshot": SNAPSHOT}, "inputs": [SNAPSHOT], "evidence": [{"scope": "riftbreaker", "id": "r25:source-extract", "revision": "r25-source-extract-1"}], "coverage": {"demandRefs": [demand], "state": "sufficient_for_named_demand", "limits": ["No effective production, stock, construction completion, site selection, output mapping, or runtime semantics."]}
    }


def claim_base(cid, def_ref, assertion, refs, demand):
    return {
        "schema": "ggk.record.r3", "id": cid, "scope": "riftbreaker", "kind": "analyze.claim", "qualification": "candidate", "status": "ok",
        "definitionRef": def_ref, "context": {"knowledgeRevision": def_ref["revision"], "nativeVariant": VARIANT, "sourceSnapshot": SNAPSHOT},
        "content": {"definitionRef": def_ref, "assertion": assertion, "applicability": {"nativeVariant": VARIANT, "selector": assertion.get("content", {}).get("selector", "exact native block")}, "qualificationBasis": {"method": "direct ZIP source extraction plus independent literal and shape checks", "evidenceWindow": [r["selector"] for r in refs]}, "conflictRefs": []},
        "inputs": [def_ref], "evidence": evidence_refs(SOURCE, refs), "coverage": {"demandRefs": [demand], "state": "sufficient_for_named_demand", "limits": ["Source-visible candidate only; no runtime/effective semantics."]}
    }


def object_assert(def_ref, semantic_id, name, member_name, selector, role):
    return {"kind": "game.object", "content": {"definitionRef": def_ref, "semanticId": semantic_id, "name": name, "aliases": [], "nativeIdentityRefs": [{"scope": "riftbreaker", "id": f"r25:native:{semantic_id}", "revision": "r25-source-extract-1"}], "variantRefs": [{"scope": "riftbreaker", "id": f"r25:variant:{member_name}", "revision": "r25-source-extract-1", "member": member_name, "memberSha256": member_sha(SOURCE, member_name), "variant": VARIANT}], "identityQualification": "literal source object candidate; not effective identity", "selector": selector, "sourceRole": role}}


def property_assert(def_ref, subject_ref, value, selector):
    return {"kind": "game.property", "content": {"definitionRef": def_ref, "subjectRef": subject_ref, "value": value, "presence": "present", "selector": selector, "sourceRole": "literal native property"}}


def relationship_assert(def_ref, participants, attributes, selector):
    return {"kind": "game.relationship", "content": {"definitionRef": def_ref, "participants": participants, "attributes": attributes, "presence": "present", "selector": selector, "sourceRole": "literal declaration relationship"}}


def main():
    global SOURCE
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    root = Path(args.work)
    SOURCE = json.loads((root / "SOURCE_EXTRACT.json").read_text(encoding="utf-8"))
    r9 = json.loads(Path("t21_converter_semantics_r9_return/CONVERTER_TABLE.json").read_text(encoding="utf-8"))

    rare_names = ["entities/buildings/resources/rare_element_mine.ent", "entities/buildings/resources/rare_element_mine_lvl_2.ent", "entities/buildings/resources/rare_element_mine_lvl_3.ent"]
    pump_names = ["entities/buildings/resources/liquid_pump.ent", "entities/buildings/resources/liquid_pump_lvl_2.ent", "entities/buildings/resources/liquid_pump_lvl_3.ent"]
    compressor_names = ["entities/buildings/resources/liquid_compressor.ent", "entities/buildings/resources/liquid_compressor_lvl_2.ent", "entities/buildings/resources/liquid_compressor_lvl_3.ent"]
    decompressor_names = ["entities/buildings/resources/liquid_decompressor.ent", "entities/buildings/resources/liquid_decompressor_lvl_2.ent", "entities/buildings/resources/liquid_decompressor_lvl_3.ent"]

    rare = []
    for n in rare_names:
        rows = converter_rows(SOURCE, n)
        # ResourceConverterDesc order is preserved as in the native block.
        rare.append({"member": n, "sha256": member_sha(SOURCE, n), "inputs": rows[:5], "outputs": rows[5:], "resourceRequirement": selectors(SOURCE, n, ["resource_requirement"]), "oneVeinMode": selectors(SOURCE, n, ["one_vein_mode"]), "priority": selectors(SOURCE, n, ["priority"]), "baseAndBuild": selectors(SOURCE, n, ["base_blueprint", "require", "exclude_terrain_types"]), "converterLines": [occ(SOURCE, n)["projection"]["converterDesc"]["startLine"], occ(SOURCE, n)["projection"]["converterDesc"]["endLine"]]})
    groups = []
    for n in pump_names + compressor_names + decompressor_names:
        rows = converter_rows(SOURCE, n)
        groups.append({"member": n, "sha256": member_sha(SOURCE, n), "rows": rows, "selectors": selectors(SOURCE, n, ["resource_requirement", "one_vein_mode", "continous_local_production", "require", "min_radius", "exclude_terrain_types", "script"]), "converterLines": [occ(SOURCE, n)["projection"]["converterDesc"]["startLine"], occ(SOURCE, n)["projection"]["converterDesc"]["endLine"]], "storage": occ(SOURCE, n)["projection"].get("storageDesc")})

    observations = {
        "schema": "ggk.t20.resource_group_semantics_r25.analyze_observations",
        "authority": "source-visible Analyze observations; no effective mechanism admission",
        "source": {"archive": VARIANT, "archiveSha256": SOURCE["archiveSha256"], "snapshot": SNAPSHOT},
        "rareElementMine": rare,
        "hypotheses": [
            {"id": "all_inputs_required", "status": "unknown", "evidence": ["four named input rows in ResourceConverterDesc", "pipe-delimited resource_requirement", "one_vein_mode=1"], "reason": "The declarations do not establish AND semantics; one_vein_mode and pipe-delimited requirement prevent treating all-four as the sole safe reading."},
            {"id": "one_vein_selection", "status": "source_visible_candidate_not_effective", "evidence": ["one_vein_mode=1 at all three levels", "same four rare-family input rows"], "reason": "The engine interpretation of the flag and selection timing is opaque."},
            {"id": "same_stem_input_output_pairing", "status": "unknown_unproven", "evidence": ["four inputs and four outputs are ordered but no pair key/attachment/selector is present", "input order differs from output order after the first item"], "reason": "Lexical stems and row order are not a mapping proof."},
            {"id": "any_one_site_all_outputs", "status": "unknown_unproven", "evidence": ["multiple output rows and one_vein_mode"], "reason": "No consumer/source mapping establishes that any single site enables every output."}
        ],
        "outputMapping": {"inputOrder": ["uranium_ore_vein", "titanium_vein", "palladium_vein", "cobalt_vein"], "outputOrder": ["uranium_ore", "palladium", "titanium", "cobalt"], "pairKeyFound": False, "samePositionPairingSupported": False, "status": "unknown"},
        "complementaryLiquidGroups": groups,
        "scripts": [
            {"member": "lua/buildings/resources/carbonium_factory.lua", "role": "rare_element_mine LuaDesc target", "sha256": member_sha(SOURCE, "lua/buildings/resources/carbonium_factory.lua"), "observation": "selected script contains generic building lifecycle and no visible rare input/output mapping"},
            {"member": "lua/buildings/resources/compressor.lua", "role": "liquid_compressor consumer", "sha256": member_sha(SOURCE, "lua/buildings/resources/compressor.lua"), "observation": "reads ResourceConverterComponent.last_ore_produced in FixMaterial"},
            {"member": "lua/buildings/resources/liquid_decompressor.lua", "role": "liquid_decompressor consumer", "sha256": member_sha(SOURCE, "lua/buildings/resources/liquid_decompressor.lua"), "observation": "uses item/lastResource and calls BuildingService:ReplaceProductionByCompressedItem; resource identity is dynamic at an engine/service boundary"}
        ],
        "limits": ["No runtime engine implementation, input selection, output mapping, resource stock, rate, placement execution, or effective production was observed.", "Empty/unnamed resource fields are not treated as wildcard or free construction."]
    }
    (root / "ANALYZE_OBSERVATIONS.json").write_text(json.dumps(observations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    source_evidence = {
        "schema": "ggk.t20.resource_group_semantics_r25.source_evidence",
        "sourceSnapshot": SNAPSHOT,
        "archive": {"path": VARIANT, "sha256": SOURCE["archiveSha256"], "authorizedLocalRead": True},
        "selectedMembers": [{"member": x["member"], "occurrenceCount": x["occurrenceCount"], "bytes": x["occurrences"][0]["bytes"], "sha256": x["occurrences"][0]["sha256"]} for x in SOURCE["selectedMembers"]],
        "rareGroup": rare,
        "liquidGroup": groups,
        "reusedFixedEvidence": {
            "r24Receiver": {"commit": "edc1918f1ad65020c6b2166c7515d3f9a09da81f", "blob": "1290a71fed2d81ff05b0ad217c96834189bcf260"},
            "r8ResourceFlow": {"commit": "3ae34b5629b197ada834b0955c32e1a76d364469", "blob": "e910f8a6bda1aa890c16d26f9c3400996cb3f208"},
            "r8DeclarationClosure": {"commit": "c958f6bb2eb27ed036af37e8ab372fc54256af36", "blob": "4431cf8293b775dc81a8f911bb8c99ddd980addf"},
            "r8Interpretation": {"commit": "070dbc8489477619bfd779a0779c87404a6ee1bd", "blob": "affcb95c6fc44c62629edb69a08befe2f7e88974"},
            "r9LocalReuse": "t21_converter_semantics_r9_return/CONVERTER_TABLE.json"
        },
        "legal": {"publicProjectionOnly": True, "restrictedOriginalsPublished": False, "privatePathsPublished": False},
        "limits": observations["limits"]
    }
    (root / "SOURCE_EVIDENCE.json").write_text(json.dumps(source_evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    defs = [
        definition(DEF_OBJECT, "Exact source-visible native object/member/block projection.", "object", SOURCE, "r25-native-resource-group"),
        definition(DEF_PROPERTY, "Exact source-visible property/value selector on a native object.", "property", SOURCE, "r25-native-resource-group"),
        definition(DEF_REL, "Exact source-visible declaration relationship between native objects; no effective flow semantics.", "relationship", SOURCE, "r25-native-resource-group")
    ]
    claims = []
    object_refs = {}
    for row in rare:
        name = row["member"].split("/")[-1].replace(".ent", "")
        obj_id = f"riftbreaker:r25:object:{name}"
        obj_ref = {"scope": "riftbreaker", "id": obj_id, "revision": "r25-source-extract-1"}
        object_refs[name] = obj_ref
        ass = object_assert(DEF_OBJECT, obj_id, f"buildings/resources/{name}", row["member"], "EntityBlueprint header + ResourceConverterDesc", "rare-resource-building")
        claims.append(claim_base(obj_id, DEF_OBJECT, ass, [{"member": row["member"], "selector": "EntityBlueprint header + ResourceConverterDesc"}], "r25-native-resource-group"))
        prop_id = f"riftbreaker:r25:property:{name}:one_vein_mode"
        passert = property_assert(DEF_PROPERTY, obj_ref, {"literal": "1", "field": "one_vein_mode", "selector": "ResourceConverterDesc.one_vein_mode", "sourceMember": row["member"]}, "ResourceConverterDesc.one_vein_mode")
        claims.append(claim_base(prop_id, DEF_PROPERTY, passert, [{"member": row["member"], "selector": "ResourceConverterDesc.one_vein_mode"}], "r25-native-resource-group"))
        group_id = f"riftbreaker:r25:object:{name}:resource-converter-group"
        group_ref = {"scope": "riftbreaker", "id": group_id, "revision": "r25-source-extract-1"}
        group_ass = object_assert(DEF_OBJECT, group_id, f"ResourceConverterDesc@{name}", row["member"], "ResourceConverterDesc", "resource-converter-group")
        claims.append(claim_base(group_id, DEF_OBJECT, group_ass, [{"member": row["member"], "selector": "ResourceConverterDesc"}], "r25-native-resource-group"))
        rel_id = f"riftbreaker:r25:relationship:{name}:declares-converter-group"
        rel_ass = relationship_assert(DEF_REL, [{"role": "building", "ref": obj_ref}, {"role": "converterGroup", "ref": group_ref}], {"inputsOrdered": row["inputs"], "outputsOrdered": row["outputs"], "resourceRequirement": row["resourceRequirement"], "oneVeinMode": row["oneVeinMode"], "priority": row["priority"], "mappingStatus": "unknown", "effectiveStatus": "unknown"}, "ResourceConverterDesc")
        claims.append(claim_base(rel_id, DEF_REL, rel_ass, [{"member": row["member"], "selector": "ResourceConverterDesc in/out + resource_requirement + one_vein_mode"}], "r25-native-resource-group"))

    contribution = {
        "schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r25-resource-group-semantics-candidate", "scope": "riftbreaker", "frameworkRevision": "AI-Native-R3",
        "baseManifestRef": {"scope": "riftbreaker", "id": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"},
        "sourceSnapshotRefs": [SNAPSHOT], "definitionRevisionRefs": [DEF_OBJECT, DEF_PROPERTY, DEF_REL], "executionRecordRef": {"scope": "riftbreaker", "id": "handoffs/T20/RESOURCE-GROUP-SEMANTICS-R25/return/EXECUTION.json", "revision": "r25-final"},
        "extensions": {"status": "candidate_only_not_effective_game", "newClaimCounts": {"definitions": len(defs), "claims": len(claims), "objects": sum(c["content"]["assertion"]["kind"] == "game.object" for c in claims), "properties": sum(c["content"]["assertion"]["kind"] == "game.property" for c in claims), "relationships": sum(c["content"]["assertion"]["kind"] == "game.relationship" for c in claims)}, "r8Reuse": True},
        "unresolvedRefs": [{"scope": "riftbreaker", "id": "r25:unresolved:converter-group-engine-semantics", "revision": "r25-analysis-1", "reason": "No static proof of AND/OR input selection, one_vein_mode semantics, site association, output mapping, rates, stock or effective production."}, {"scope": "riftbreaker", "id": "r25:unresolved:independent-ai-context", "revision": "r25-analysis-1", "reason": "Same continuation context; no independent-AI acceptance claimed."}],
        "verificationRefs": [{"scope": "riftbreaker", "id": "r25:source-evidence", "revision": "r25-final"}, {"scope": "riftbreaker", "id": "r25:independent-check", "revision": "r25-final"}, {"scope": "riftbreaker", "id": "r25:shape-gate", "revision": "r25-final"}],
        "changes": {"game": {"game.definition": defs}, "analyze": {"analyze.claim": claims}}
    }
    (root / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"definitions": len(defs), "claims": len(claims), "objects": contribution["extensions"]["newClaimCounts"]["objects"], "properties": contribution["extensions"]["newClaimCounts"]["properties"], "relationships": contribution["extensions"]["newClaimCounts"]["relationships"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
