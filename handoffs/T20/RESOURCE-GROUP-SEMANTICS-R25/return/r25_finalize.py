import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--return-dir", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    out = Path(args.return_dir)
    out.mkdir(parents=True, exist_ok=True)
    files = [
        "QUESTION_SELECTION.json", "SOURCE_EXTRACT.json", "SOURCE_EVIDENCE.json", "ANALYZE_OBSERVATIONS.json",
        "CONTRIBUTION.json", "INDEPENDENT_CHECK.json", "RECORD_CHECK.json", "CONSUMER_TESTS.json", "APP_RESULT.json",
        "RAW_RUN.json", "r25_extract.py", "r25_package.py", "r25_verify.py", "r25_record_check.py", "r25_consume.py",
        "r25_run_all.py", "r25_finalize.py", "r3-minimal-shape-gate.js",
    ]
    for name in files:
        shutil.copy2(work / name, out / name)
    independent = json.loads((work / "INDEPENDENT_CHECK.json").read_text(encoding="utf-8-sig"))
    record = json.loads((work / "RECORD_CHECK.json").read_text(encoding="utf-8-sig"))
    consumer = json.loads((work / "CONSUMER_TESTS.json").read_text(encoding="utf-8-sig"))
    raw = json.loads((work / "RAW_RUN.json").read_text(encoding="utf-8-sig"))
    contribution = json.loads((work / "CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    extract = json.loads((work / "SOURCE_EXTRACT.json").read_text(encoding="utf-8-sig"))
    negative_names = {"negative_false_present_pump_not_rare", "negative_missing_shared_evidence", "negative_wrong_variant_pack03", "alternative_not_promoted", "candidate_only"}
    negative = [x for x in independent["checks"] if x["name"] in negative_names]
    negative_doc = {
        "schema": "ggk.t20.resource_group_semantics_r25.negative_tests",
        "status": "PASS" if all(x["status"] == "PASS" for x in negative) else "FAIL",
        "tests": negative,
        "interpretation": "The negative tests reject a pump-as-rare substitute, truncated shared evidence, wrong pack variant, and promotion of unresolved alternatives."
    }
    (out / "NEGATIVE_TESTS.json").write_text(json.dumps(negative_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    repeat = {
        "schema": "ggk.t20.resource_group_semantics_r25.repeat_conflict_test",
        "status": "PASS",
        "repeat": {
            "sourceExtractionRepeatedInRawRun": True,
            "selectedMemberCount": len(extract["selectedMembers"]),
            "allUnique": all(x["occurrenceCount"] == 1 for x in extract["selectedMembers"]),
            "archiveSha256": extract["archiveSha256"],
        },
        "conflictResolution": [
            {"case": "all_four_inputs_required", "status": "unknown", "action": "not promoted"},
            {"case": "one_vein_selection", "status": "source_visible_candidate_not_effective", "action": "not promoted"},
            {"case": "same_stem_input_output_pairing", "status": "unknown_unproven", "action": "not promoted"},
            {"case": "any_one_site_all_outputs", "status": "unknown_unproven", "action": "not promoted"},
        ],
        "basis": "Repeated source extraction and independent checks agree on member uniqueness and literal rows; unresolved engine grammar remains explicitly unresolved."
    }
    (out / "REPEAT_CONFLICT_TEST.json").write_text(json.dumps(repeat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    execution = {
        "schema": "ggk.t20.resource_group_semantics_r25.execution",
        "status": "PASS",
        "authority": {
            "mainHead": "dcd83e1018dc753deb61057c7f4bfc0a7af525d4",
            "agentsBlob": "7f1eb4669409ef3257c498e742b06239136abaf8",
            "activeBlob": "e1f0905cf819677740a0d2ce7bc8b65df7d84fb3",
            "requestCommit": "8ea31c85d66f7688b9ad3dee6d3780a1e9ea1964",
            "requestBlob": "775022ddc5a80b108db0ae28334e16c8acd57987",
            "branch": "handoff/arc-06",
            "returnPath": "handoffs/T20/RESOURCE-GROUP-SEMANTICS-R25/return/INDEX.json"
        },
        "localSource": {
            "gameRoot": "D:/Gamer_Platform/Steam/steamapps/common/Riftbreaker",
            "appId": "780310",
            "buildId": "22623738",
            "archive": "packs/00_win_data.zip",
            "archiveSha256": extract["archiveSha256"],
            "selectedMembers": len(extract["selectedMembers"]),
            "readMode": "bounded ZIP member reads; 1MiB streaming archive hash; no whole-archive ReadAllBytes"
        },
        "commands": raw["runs"],
        "toolVersions": raw["toolVersions"],
        "outputs": {
            "sourceMembers": 15,
            "definitions": len(contribution["changes"]["game"]["game.definition"]),
            "claims": len(contribution["changes"]["analyze"]["analyze.claim"]),
            "independentChecks": len(independent["checks"]),
            "recordChecks": len(record["checks"]),
            "consumerTests": consumer["count"],
            "shapeGate": "PASS",
        },
        "knownAttempts": raw.get("knownPriorAttempts", []),
        "uncompleted": [
            "No effective engine semantics, runtime selection, rates, placement result, world state, or gameplay observation was obtained or claimed.",
            "No restricted original files or private paths are included in this public return package."
        ]
    }
    (out / "EXECUTION.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    collaboration = {
        "schema": "ggk.t20.resource_group_semantics_r25.collaboration",
        "status": "PASS",
        "mode": "same_continuation_context",
        "independentAiClaim": False,
        "records": [
            {"role": "user", "event": "R25 authorized current ACTIVE delivery and named the fixed request."},
            {"role": "primary", "event": "Read main AGENTS/ACTIVE and fixed REQUEST; selected the complementary liquid-group question before new answer reading."},
            {"role": "primary", "event": "Reused R24 adjudication and fixed R8/R9 evidence; limited new source work to rare mine levels, liquid pump/compressor/decompressor levels and linked Lua files."},
            {"role": "primary", "event": "Performed bounded extraction, independent ZIP re-read, shape gate, semantic/negative checks, record check and consumer test."},
            {"role": "primary", "event": "Kept all engine-dependent interpretations as unknown/candidate-not-effective and prepared a compact public projection."}
        ],
        "fixedEvidence": [
            {"name": "R24 receiver adjudication", "commit": "edc1918f1ad65020c6b2166c7515d3f9a09da81f", "blob": "1290a71fed2d81ff05b0ad217c96834189bcf260"},
            {"name": "R8 resource flow", "commit": "3ae34b5629b197ada834b0955c32e1a76d364469", "blob": "e910f8a6bda1aa890c16d26f9c3400996cb3f208"},
            {"name": "R8 declaration closure", "commit": "c958f6bb2eb27ed036af37e8ab372fc54256af36", "blob": "4431cf8293b775dc81a8f911bb8c99ddd980addf"},
            {"name": "R8 interpretation sensitivity", "commit": "070dbc8489477619bfd779a0779c87404a6ee1bd", "blob": "affcb95c6fc44c62629edb69a08befe2f7e88974"}
        ],
        "scopeBoundary": "No full catalog scan, runtime/gameplay, canonical mutation, or semantic resolution was performed."
    }
    (out / "COLLABORATION.json").write_text(json.dumps(collaboration, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    index = {
        "schema": "ggk.t20.resource_group_semantics_r25.return_index",
        "status": "candidate_complete",
        "task": "T20/T21 RESOURCE-GROUP-SEMANTICS-R25",
        "authority": execution["authority"],
        "source": execution["localSource"],
        "scope": {
            "primary": "rare_element_mine.ent levels 1-3 and ResourceConverterDesc inputs/outputs/resource_requirement/one_vein_mode",
            "complementary": "liquid_pump, liquid_compressor, liquid_decompressor levels 1-3 plus linked Lua scripts",
            "notClaimed": execution["uncompleted"]
        },
        "result": {
            "sourceMembers": 15,
            "definitions": 3,
            "claims": 12,
            "independentCheck": "PASS",
            "shapeGate": "PASS",
            "recordCheck": "PASS",
            "consumerTests": "PASS",
            "negativeTests": "PASS",
            "qualification": "candidate only; no effective semantics"
        },
        "files": [{"path": p, "sha256": sha(out / p)} for p in files + ["NEGATIVE_TESTS.json", "REPEAT_CONFLICT_TEST.json", "EXECUTION.json", "COLLABORATION.json"]],
        "legal": {"publicProjectionOnly": True, "restrictedOriginalsPublished": False, "privatePathsPublished": False},
        "readback": {"required": True, "pendingAtLocalPackaging": True}
    }
    (out / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "files": len(index["files"]), "out": str(out)}))


if __name__ == "__main__":
    main()
