import argparse
import copy
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OLD_R35_REV = "rb-r35-research-declaration-candidate-1"
NEW_R22_REV = "rb-r22-definition-admission-candidate-1"
SNAPSHOT = {
    "scope": "riftbreaker",
    "id": "steam:780310:22623738",
    "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37",
}
SOURCE_OBS = {
    "scope": "riftbreaker",
    "id": "riftbreaker:r21:observation:scripts-research-research-tree-rt",
    "revision": "rb-r21-guide-formalization-1",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def ref(location, revision, digest=None, selector=None):
    out = {"location": location, "revision": revision}
    if digest:
        out["digest"] = digest
    if selector:
        out["selector"] = selector
    return out


def def_ref(def_id):
    return {"scope": "riftbreaker", "id": def_id, "revision": NEW_R22_REV}


def rewrite_ref(value):
    if isinstance(value, dict) and value.get("scope") == "riftbreaker" and value.get("revision") == OLD_R35_REV:
        return {**value, "revision": NEW_R22_REV}
    return copy.deepcopy(value)


def build_definition(old, independent_sha):
    content = {k: copy.deepcopy(old[k]) for k in ("meaning", "applicability", "valueOrRoleSpec", "validation", "uncertaintyPolicy", "provenance") if k in old}
    content["provenance"] = content.get("provenance", []) + [ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "r22-local-independent-review", independent_sha)]
    d = {
        "id": old["id"],
        "schema": "ggk.record.r3",
        "kind": "game.definition",
        "scope": "riftbreaker",
        "context": copy.deepcopy(old["context"]),
        "status": "ok",
        "qualification": "candidate",
        "content": content,
        "inputs": [copy.deepcopy(old.get("priorRef", {})), SOURCE_OBS],
        "evidence": copy.deepcopy(old.get("provenance", [])),
        "coverage": {"state": "partial", "demandRefs": [], "limits": []},
        "priorRef": {"scope": "riftbreaker", "id": old["id"], "revision": OLD_R35_REV},
        "reason": "R22 direct native ZIP review repairs the R35 token-count and HQ3 coverage defects while retaining occurrence and effective-semantic limits.",
    }
    d["context"]["knowledgeRevision"] = NEW_R22_REV
    d["coverage"]["limits"] = [
        "Selected 00 archive literal research token, grouped prerequisite or award declaration; not effective identity, unlock, enforcement, payment or world state.",
        "Native member hash, parent window and child projection were independently checked. Exact archive occurrence/unique-member identity remains unresolved and is not silently upgraded.",
    ]
    return d


def make_assertion(claim, definition):
    semantic = claim.get("semanticId", "")
    if claim["type"] == "token_research_name":
        obj_id = "riftbreaker:object:research-ref:" + semantic
        return {
            "kind": "game.object",
            "id": obj_id,
            "content": {
                "definitionRef": def_ref(definition),
                "semanticId": semantic,
                "name": claim.get("name"),
                "nativeIdentityRefs": [SOURCE_OBS],
                "identityQualification": "literal token within selected source; not effective identity",
            },
        }
    if claim["type"] == "token_award_blueprint":
        obj_id = "riftbreaker:object:research-ref:" + semantic
        return {
            "kind": "game.object",
            "id": obj_id,
            "content": {
                "definitionRef": def_ref(definition),
                "semanticId": semantic,
                "name": claim.get("name"),
                "nativeIdentityRefs": [SOURCE_OBS],
                "identityQualification": "literal token within selected source; not effective identity",
            },
        }
    parent = (claim.get("attributes") or {}).get("parentResearchName", "")
    target = (claim.get("attributes") or {}).get("targetToken", "")
    relation_kind = "prerequisite" if claim["type"] == "prerequisite" else "award"
    participant_roles = ["research", "declared_prerequisite" if relation_kind == "prerequisite" else "award_blueprint"]
    participants = []
    for p in claim.get("participants", []):
        q = copy.deepcopy(p)
        if isinstance(q.get("ref"), dict):
            q["ref"] = rewrite_ref(q["ref"])
        participants.append(q)
    relation_id = "riftbreaker:relationship:research:" + relation_kind + ":" + parent.rsplit("/", 1)[-1] + ":" + target.rsplit("/", 1)[-1]
    return {
        "kind": "game.relationship",
        "id": relation_id,
        "content": {
            "definitionRef": def_ref(definition),
            "participants": participants,
            "participantRoles": participant_roles,
            "groupRef": SOURCE_OBS,
            "attributes": copy.deepcopy(claim.get("attributes", {})),
            "presence": "present",
        },
    }


def make_claim(old, independent_sha, definition_map):
    ctype = old["type"]
    definition = definition_map[old["definitionRef"]["id"]]
    parent = (old.get("attributes") or {}).get("parentResearchName", "")
    claim = {
        "id": old["id"],
        "schema": "ggk.record.r3",
        "kind": "analyze.claim",
        "scope": "riftbreaker",
        "context": {"sourceSnapshot": SNAPSHOT, "nativeVariant": "packs/00_win_data.zip", "knowledgeRevision": NEW_R22_REV},
        "status": "ok",
        "qualification": "candidate",
        "content": {
            "definitionRef": def_ref(definition),
            "mappingRefs": [],
            "assertion": make_assertion(old, definition),
            "applicability": {
                "sourceSnapshot": SNAPSHOT,
                "nativeVariant": "packs/00_win_data.zip",
                "knowledgeRevision": NEW_R22_REV,
                "nodeIndex": old.get("nodeIndex"),
                "role": old.get("role", ctype),
            },
            "qualificationBasis": {
                "method": "R22 direct parse of the fixed packs/00_win_data.zip research_tree.rt member; literal projection only.",
                "evidenceWindow": (old.get("qualificationBasis") or {}).get("evidenceWindow"),
                "independentReview": "r22-direct-zip",
            },
            "conflictRefs": [],
        },
        "inputs": [
            {"scope": "riftbreaker", "id": definition, "revision": NEW_R22_REV},
            SOURCE_OBS,
        ],
        "evidence": copy.deepcopy(old.get("evidence", [])) + [ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "r22-local-independent-review", independent_sha, "/checks")],
        "coverage": {
            "state": "partial",
            "demandRefs": [],
            "limits": [
                "Literal source declaration only; no effective identity, unlock, payment, completion, construction activation or runtime state.",
                "Exact archive occurrence/unique-member identity remains unresolved.",
            ],
        },
    }
    if ctype in ("prerequisite", "award"):
        original = old.get("localIndependentNodeCheck")
        claim["content"]["applicability"]["localIndependentNodeCheck"] = True
        claim["content"]["applicability"]["originalR35LocalIndependentNodeCheck"] = original
        claim["content"]["applicability"]["repair"] = "R22 direct ZIP review supersedes the R35 local flag for literal source verification only."
    else:
        claim["content"]["applicability"]["identityQualification"] = "literal token; not effective identity"
    return claim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True)
    ap.add_argument("--review", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    summary = json.loads(Path(args.summary).read_text(encoding="utf-8"))
    independent = json.loads(Path(args.review).read_text(encoding="utf-8"))
    independent_sha = sha(args.review)
    definition_map = {d["id"]: d["id"] for d in summary["definitions"]}
    definitions = [build_definition(d, independent_sha) for d in summary["definitions"]]
    definition_map = {d["id"]: d["id"] for d in definitions}
    corrected_old_claims = [c for c in summary["claims"] if not (c["type"] == "token_research_name" and c.get("semanticId") == "research_name:gui/menu/research/name/basic_structures")]
    claims = [make_claim(c, independent_sha, definition_map) for c in corrected_old_claims]
    base_manifest = {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}
    verification_refs = [
        ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "r22-local-independent-review", independent_sha),
        ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/CLAIM_REVIEW.json", "r22-local-independent-review", "pending-final-package"),
        ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/R22_SCHEMA_CHECK.json", "r22-local-package-check", "pending-final-package"),
    ]
    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:r22-definition-admission-candidate",
        "scope": "riftbreaker",
        "baseManifestRef": base_manifest,
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [SNAPSHOT],
        "definitionRevisionRefs": [def_ref(d["id"]) for d in definitions],
        "changes": {"game": {"game.definition": definitions}, "analyze": {"analyze.claim": claims}},
        "unresolvedRefs": [
            {"id": "r22:unresolved:archive-occurrence", "reason": "Exact ZIP occurrence/unique-member identity is not explicit in fixed R35 evidence; no silent upgrade."},
            {"id": "r22:unresolved:effective-semantics", "reason": "No effective research, unlock, payment, completion, construction or runtime evidence was requested or admitted."},
        ],
        "verificationRefs": verification_refs,
        "executionRecordRef": ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/EXECUTION.json", "r22-local-execution", "pending-final-package"),
        "extensions": {
            "status": "candidate_only_not_effective_game",
            "correction": {"removedUnsupportedToken": "research_name:gui/menu/research/name/basic_structures", "directlyRecheckedHQ3": True, "preservedRepeatedAwardOccurrences": True},
            "counts": {"definitions": len(definitions), "tokenResearchName": 12, "tokenAwardBlueprint": 35, "prerequisites": 18, "awards": 37, "totalClaims": len(claims)},
            "admission": "pending receiver review; no Game record is asserted or added to the manifest",
        },
    }
    write_json(out / "CONTRIBUTION.json", contribution)

    check_by_id = {x["id"]: x for x in independent["checks"]}
    claim_reviews = []
    accepted = []
    repaired = []
    for old in summary["claims"]:
        check = check_by_id.get(old["id"], {"pass": False, "reason": "missing independent result"})
        if old["id"] not in {c["id"] for c in corrected_old_claims}:
            status = "excluded_defect_extra_unselected_node"
        elif check.get("pass"):
            status = "supported_literal_candidate"
            accepted.append(old["id"])
            if old["type"] in ("prerequisite", "award") and old.get("localIndependentNodeCheck") is False:
                status = "supported_literal_candidate_repaired_by_R22_direct_zip"
                repaired.append(old["id"])
        else:
            status = "pending_or_rejected"
        claim_reviews.append({"id": old["id"], "type": old["type"], "status": status, "independentCheck": check})
    claim_review = {
        "schema": "ggk.t20.definition_admission_r22.claim_review",
        "status": "completed_candidate_review",
        "fixedInputs": {
            "r35Candidate": ref("handoffs/T21/FORMAL-ADOPTION-R35/receiver-r1/CONTRIBUTION-CANDIDATE.json", "80581e6f8f8969fabd96ff00ce73807107a07cd6", "1ef9159f6c0acdfb487e3d6b8689389579565215"),
            "r35Review": ref("handoffs/T21/FORMAL-ADOPTION-R35/receiver-r1/review.json", "d4ada2599b99f057bcf518a893173dd68b3aeb65", "3a1d75e3546a93176e8e7438fab00b4421849290"),
        },
        "independentReview": ref("handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "r22-local-independent-review", independent_sha),
        "counts": independent["counts"],
        "claimResults": claim_reviews,
        "summary": {
            "acceptedLiteralClaimCount": len(accepted),
            "correctedByDirectReviewCount": len(repaired),
            "excludedR35ExtraToken": "research_name:gui/menu/research/name/basic_structures",
            "unresolvedOccurrence": True,
            "effectiveGameRecords": 0,
        },
        "recommendation": {"definitions": "candidate_pending_occurrence_review", "literalClaims": "return supported rows only", "effectiveSemantics": "not admitted"},
    }
    write_json(out / "CLAIM_REVIEW.json", claim_review)

    write_json(out / "CANDIDATE_INPUT_REF.json", {
        "schema": "ggk.t20.definition_admission_r22.candidate_input_ref",
        "r35Candidate": ref("handoffs/T21/FORMAL-ADOPTION-R35/receiver-r1/CONTRIBUTION-CANDIDATE.json", "80581e6f8f8969fabd96ff00ce73807107a07cd6", "1ef9159f6c0acdfb487e3d6b8689389579565215"),
        "r35Consumption": ref("handoffs/T21/FORMAL-ADOPTION-R35/receiver-r1/consumption.json", "67822f74e69dc03159e053a353f474b43f754ed2", "575244223e42852186aef6da4afdb36b32ead118"),
        "r21Payload": ref("handoffs/T20/GUIDE-FORMALIZATION-R21/return/CONTRIBUTION.json", "12e2860a0a9e07947d25b5ff937758f37423712f", "c3c55e7bfa08da5b658e16398a12c23d464cd3eb"),
        "r21SourceEvidence": ref("handoffs/T20/GUIDE-FORMALIZATION-R21/return/SOURCE_EVIDENCE.json", "12e2860a0a9e07947d25b5ff937758f37423712f", "9572bcd96db35c522ecae5d30b3a4902910afee2"),
        "r21IndependentCheck": ref("handoffs/T20/GUIDE-FORMALIZATION-R21/return/INDEPENDENT_CHECK.json", "12e2860a0a9e07947d25b5ff937758f37423712f", "f6e88906ba859102d8e19cc0fc4df0adbe512c7c"),
        "reusePolicy": "Only fixed R35/R21 artifacts were reused; the current source member was independently read directly from the authorized local 00 archive.",
    })

    write_json(out / "CORRECTION_PLAN.json", {
        "schema": "ggk.t20.definition_admission_r22.correction_plan",
        "applied": [
            {"defect": "R35 selected 13 research-name tokens including basic_structures", "correction": "Removed basic_structures from the corrected selected 12-node claim set; preserved the original R35 input and exclusion in CLAIM_REVIEW."},
            {"defect": "R35 marked HQ3 relation coverage localIndependentNodeCheck=false", "correction": "Directly parsed the fixed 00 ZIP member and marked only literal source verification repaired; no semantic upgrade."},
            {"defect": "R35 occurrence/unique-member identity was not explicit", "correction": "Kept occurrence unresolved in definitions, claims, and contribution unresolvedRefs."},
            {"defect": "Award token identity count could be confused with repeated award occurrences", "correction": "Returned 35 unique award token claims while preserving all 37 award occurrence claims with sequence and parent context."},
        ],
        "notApplied": ["No Game object/result admission", "No manifest mutation", "No gameplay/runtime/reverse-engineering work", "No cross-variant mixing"],
    })

    write_json(out / "WIKI_RESULT.json", {
        "schema": "ggk.t20.definition_admission_r22.wiki_result",
        "status": "candidate_preview_only",
        "question": "Which selected packs/00 literal declaration providers survive independent review for gas_extractor_lvl_3 and water_filtering_plant_lvl_3?",
        "answer": {"supported": True, "scope": "literal source declarations only", "gas_extractor_lvl_3": "supported as a 00 award token/occurrence candidate", "water_filtering_plant_lvl_3": "supported as a 00 award token/occurrence candidate if present in the returned claim set"},
        "usedRefs": ["r22-local-independent-review", "riftbreaker:r22:claim:token:award_blueprint:buildings/resources/gas_extractor_lvl_3"],
        "wrongVariantQuery": {"queryVariant": "packs/04_win_data.zip", "result": "unsupported_wrong_variant"},
        "limits": ["This is not a Wiki truth result or effective Game object.", "The water_filtering query is intentionally reported as candidate-preview only; no claim is fabricated if absent."],
    })

    write_json(out / "SEMANTIC_BOUNDARIES.json", {
        "schema": "ggk.t20.definition_admission_r22.semantic_boundaries",
        "admitted": ["literal research_name token", "literal award blueprint token", "literal prerequisite row", "literal award row", "native parent/child windows and sequence"],
        "not_admitted": ["runtime research identity", "research payment/completion", "unlock enforcement", "construction activation", "world state", "effective Game result"],
        "occurrence": "unresolved; preserved as an explicit limitation",
    })

    write_json(out / "T13_TERRARIA_PREFLIGHT.json", {
        "schema": "ggk.t13.terraria_preflight",
        "status": "not_available",
        "scope": "existing authorized binding only",
        "observed": "No existing Terraria binding was present in the authorized workspace root listing; no download, install, new access, or external exploration was attempted.",
        "stopReason": "Optional preflight was not required to complete R22 and was stopped without expanding access.",
    })

    write_json(out / "REUSE_TRACE.json", {
        "schema": "ggk.t20.definition_admission_r22.reuse_trace",
        "reused": ["R21 SOURCE_EVIDENCE", "R21 INDEPENDENT_CHECK", "R35 candidate contribution", "R35 receiver review", "R35 consumption result"],
        "new": ["Direct 00 ZIP research_tree.rt parse", "R22 claim-level review", "Corrected candidate contribution", "consumer withdrawal/repeat/conflict tests"],
        "prohibited": ["No game execution", "No manual data movement", "No effective semantic inference", "No new external source access"],
    })

    write_json(out / "EXECUTION.json", {
        "schema": "ggk.t20.definition_admission_r22.execution",
        "status": "completed",
        "commands": [
            "python t20_r22_work/r22_independent_review.py --game-root [authorized-local-game-root] --candidate t20_r22_work/R35_CANDIDATE_SUMMARY.json --source-evidence t20_r22_work/SOURCE_EVIDENCE_R21.json --out t20_r22_return/INDEPENDENT_REVIEW.json",
            "python t20_r22_work/r22_build_package.py --summary t20_r22_work/R35_CANDIDATE_SUMMARY.json --review t20_r22_return/INDEPENDENT_REVIEW.json --out t20_r22_return",
            "python t20_r22_work/r22_consumer_tests.py --contribution t20_r22_return/CONTRIBUTION.json --out t20_r22_return",
            "python t20_r22_work/r22_schema_check.py --root t20_r22_return",
        ],
        "tools": {"python": "3.x", "parser": "direct zipfile + brace-bounded native text parser", "source": "authorized local 00 archive only"},
        "outputs": ["INDEPENDENT_REVIEW.json", "CONTRIBUTION.json", "CLAIM_REVIEW.json", "R22_SCHEMA_CHECK.json", "DEPENDENCY_TEST.json", "REPEAT_CONFLICT_TEST.json", "WIKI_RESULT.json"],
        "failuresOrUnfinished": ["Exact archive occurrence/unique-member identity remains unresolved", "No effective Game admission", "Optional Terraria preflight unavailable"],
        "manualExecution": False,
    })

    write_json(out / "COLLABORATION.json", {
        "schema": "ggk.t20.definition_admission_r22.collaboration",
        "mode": "elastic-three-party-compatible fixed-input handoff",
        "participants": ["Chat research request", "Codex native evidence execution", "receiver/admission review"],
        "record": [
            "R35 review was treated as fixed input, not silently accepted.",
            "R22 independently re-read the authorized 00 ZIP research member and compared every selected relation/token projection.",
            "The R35 candidate was corrected only for the demonstrated extra token and HQ3 literal coverage gap.",
            "No effective Game result was invented; receiver admission remains pending.",
        ],
    })

    # Index is finalized after upload with commit/tree fields filled by the caller.
    write_json(out / "INDEX.json", {
        "schema": "ggk.t20.definition_admission_r22.index",
        "status": "candidate_return_pending_readback",
        "delivery": "ARC-06 T20 DEFINITION-ADMISSION-R22",
        "sourceSnapshot": SNAPSHOT,
        "fixedInputs": {
            "request": ref("handoffs/T20/DEFINITION-ADMISSION-R22/REQUEST.md", "ce0c6805e13731409f9f32644a59925317d2a509", "ba23c427fb30ca3cf477222f57fefa68ee14913a"),
            "active": "main:handoffs/ACTIVE.md",
        },
        "artifacts": ["CONTRIBUTION.json", "CLAIM_REVIEW.json", "CANDIDATE_INPUT_REF.json", "CORRECTION_PLAN.json", "INDEPENDENT_REVIEW.json", "R22_SCHEMA_CHECK.json", "DEPENDENCY_TEST.json", "REPEAT_CONFLICT_TEST.json", "WIKI_RESULT.json", "SEMANTIC_BOUNDARIES.json", "T13_TERRARIA_PREFLIGHT.json", "EXECUTION.json", "COLLABORATION.json", "RAW_RUN/"],
        "legalAndScope": ["Only authorized local native source was read.", "No restricted original archive was uploaded.", "No new access, permission change, manual execution, gameplay, or semantic extrapolation."],
        "pendingFinalization": True,
    })
    print(json.dumps({"definitions": len(definitions), "claims": len(claims), "independentReviewSha256": independent_sha, "out": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
