import argparse
import json
from pathlib import Path


def ref(scope, ident, revision):
    return {"scope": scope, "id": ident, "revision": revision}


def asset(location, revision, digest, selector):
    return {"location": location, "revision": revision, "digest": digest, "selector": selector}


def link_asset(a, purpose="provenance"):
    return {"tag": "asset", "asset": a, "purpose": purpose}


def context():
    return {"snapshot": {"tag": "common", "reason": "RC2 candidate exchange over fixed saved projection; no runtime snapshot"}, "applicability": {"scope": "riftbreaker", "nativeVariant": "fixed saved ITEMS_UPGRADES_01 projection", "semanticLevel": "native_declaration"}}


def envelope(ident, kind, qualification, level, content, inputs, evidence):
    return {
        "schema": "ggk.record.r4", "scope": "riftbreaker", "id": ident, "revision": "r4-rc2-independent-candidate-1", "kind": kind,
        "context": context(), "status": "ok", "qualification": qualification, "semanticLevel": level, "content": content,
        "inputs": inputs, "evidence": evidence, "coverage": {"state": "partial", "demandRefs": [], "limits": ["Fixed projection only; no effective inventory, transfer, activation, quantity or runtime proof."]},
        "support": {"tag": "unknown", "reason": "Candidate exchange has no admitted proof and current context is nonisolated."}
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    snap = json.loads((work / "INPUT_SNAPSHOT.json").read_text(encoding="utf-8-sig"))
    row = snap["source"]["rows"][0]
    source_asset = asset(snap["source"]["path"], snap["source"]["commit"], snap["source"]["blob"], "rows[0..11] stored-order selection")
    source_ref = ref("riftbreaker", "rc2:source:items-upgrades-first-12", "8e022e161cedb566fa3b1a1a910c34afb23093e0")
    def_ref = ref("riftbreaker", "rc2:def:source-item-object", "r4-rc2-independent-candidate-1")
    obj_ref = ref("riftbreaker", "rc2:object:energy_armor_advanced_item", "r4-rc2-independent-candidate-1")
    q_ref = ref("riftbreaker", "rc2:question:obtain-selected-item", "r4-rc2-independent-candidate-1")
    object_record = envelope(
        obj_ref["id"], "game.object", "candidate", "native_declaration",
        {"definitionRef": def_ref, "semanticId": obj_ref["id"], "names": [row["definition"]["name"]], "nativeIdentityRefs": [source_ref], "variantRefs": [source_ref], "identityQualification": "literal source projection candidate; not effective inventory identity", "classification": [{"tag": "literal", "type": "string", "value": row["family"]}], "analysisClaimRefs": []},
        [link_asset(source_asset, "provenance")], [link_asset(source_asset, "provenance")]
    )
    question_record = envelope(
        q_ref["id"], "app.question", "candidate", "application",
        {"userRequest": "Can the first stored upgrade projection row identify a selected upgrade and support a bounded Guide for putting it into a designated holder's usable inventory?", "goalRefs": [], "initialState": {"tag": "unknown", "reason": "Holder identity, current inventory and quantities were not observed."}, "constraints": [], "gameScopeVersions": {"scope": "riftbreaker", "sourceProjection": snap["source"]["path"], "selection": "first 12 rows in stored order"}, "requiredEvidence": {"required": ["literal item identity", "holder/inventory relation", "transfer or acquisition mechanism", "quantity/state proof"]}, "successCriteria": {"bounded": "Separate literal identification from effective inventory acquisition; retain unresolved demands."}},
        [link_asset(source_asset, "provenance")], [link_asset(source_asset, "provenance")]
    )
    result_record = envelope(
        "rc2:result:obtain-selected-item", "app.result", "candidate", "application",
        {"questionRef": q_ref, "knowledgeRevision": "r4-rc2-independent-candidate-1", "usedKnowledgeRefs": [obj_ref], "assumptions": [{"status": "hypothetical", "detail": "A designated holder and usable inventory are named by the application goal but not observed."}], "goalEvaluation": {"literalIdentification": "partial", "effectiveAcquisition": "unknown"}, "answerOrPolicy": {"mode": "bounded_wiki", "literal": {"selectedName": row["definition"]["name"], "family": row["family"], "archive": row["archive"], "member": row["member"], "sourceLine": row["definition"]["source_line"]}, "policy": "Use the selected row as a candidate literal identity only; do not claim that the row proves a holder, transfer mechanism, usable inventory state, quantity or successful acquisition."}, "resultKind": "partial", "unresolvedDemandRefs": [], "verificationRefs": [], "limits": ["No relation, mechanism, state transition or effective inventory proof was found in the fixed first-12-row projection.", "R4 RC2 execution is nonisolated and cannot count as an independent-AI pass."], "resultMode": "wiki"},
        [link_asset(source_asset, "provenance"), {"tag": "record", "ref": q_ref, "purpose": "consumer"}], [link_asset(source_asset, "provenance")]
    )
    contribution = {
        "schema": "ggk.contribution.r4", "id": "riftbreaker:contribution:r4-rc2-independent-01", "scope": "riftbreaker", "baseManifestRef": asset(snap["source"]["path"], snap["source"]["commit"], snap["source"]["blob"], "first 12 rows"), "frameworkRevision": "AI-Native-R4-RC2", "sourceSnapshotRefs": [source_ref], "definitionRevisionRefs": [],
        "changes": [{"tag": "insert", "domain": "game", "kind": "game.object", "record": object_record}, {"tag": "insert", "domain": "app", "kind": "app.question", "record": question_record}, {"tag": "insert", "domain": "app", "kind": "app.result", "record": result_record}],
        "unresolvedRefs": [def_ref, q_ref], "verificationRefs": [], "executionRecordRef": {"tag": "asset", "asset": asset("r4_rc2_independent_work/R4_RAW_RUN.json", "local-run-r4-rc2-1", None, "raw run")}
    }
    (work / "R4_CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (work / "R4_CANDIDATE_RESULT.json").write_text(json.dumps({"schema": "ggk.r4.rc2.candidate-result", "status": "candidate_nonisolated", "question": question_record, "object": object_record, "result": result_record, "limits": contribution["unresolvedRefs"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "records": 3, "selectedRows": 12, "isolation": "nonisolated"}))


if __name__ == "__main__":
    main()
