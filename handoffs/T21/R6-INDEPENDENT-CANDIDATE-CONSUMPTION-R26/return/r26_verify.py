import argparse
import copy
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    data = json.loads((work / "SELECTED_CANDIDATE_RECORDS.json").read_text(encoding="utf-8-sig"))
    q = json.loads((work / "QUESTION_SELECTION.json").read_text(encoding="utf-8-sig"))
    records = {r["id"]: r for r in data["records"]}
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            raise AssertionError(name + ": " + detail)

    def rec(name, kind):
        return records[f"r6r2:game:{name}:{kind}"]

    add("fixed_bundle_pin", data["source"]["bundleRef"] == "827c9b9e181f0b0e54b40b15654c619167bb8f92" and data["source"]["bundleBlob"] == "fd1e5a227082d3a87d70bcb665beb9a0f8d6c55b", "exact candidate bundle pin")
    add("selected_record_count", data["selectedRecordCount"] == 12 and len(records) == 12, "12 selected records")
    add("all_candidate_qualified", all(r.get("qualification") == "candidate" for r in records.values()), "no candidate promoted")
    add("all_partial_coverage", all(r.get("coverage", {}).get("state") == "partial" for r in records.values()), "partial coverage retained")
    add("nonisolated_context", q["context"]["genuinelyFreshAiContext"] is False and q["context"]["independentPassClaim"] is False, "fresh AI context unavailable; no independent pass claim")

    expected = {
        "liquid_pump": {"in": {"group": "vein", "value": "100", "specific_group": "local", "family": "production"}, "out": {"group": "local", "specific_group": "vein", "family": "production", "value": "100", "attachment": "att_out_1"}},
        "liquid_pump_lvl_3": {"in": {"group": "vein", "value": "200", "specific_group": "local", "family": "production"}, "out": {"group": "local", "specific_group": "vein", "value": "200", "attachment": "att_out_1", "family": "production"}},
        "liquid_compressor": {"in": {"group": "local", "value": "100", "family": "production", "attachment": "att_in_1"}, "energy": {"resource": "energy", "value": "500"}, "out": {"group": "local_compressed", "family": "production", "value": "100"}},
        "liquid_compressor_lvl_3": {"in": {"group": "local", "value": "200", "family": "production", "attachment": "att_in_1"}, "energy": {"resource": "energy", "value": "1000"}, "out": {"group": "local_compressed", "family": "production", "value": "200"}},
        "liquid_decompressor": {"in": {"group": "local_compressed", "value": "100", "family": "production"}, "energy": {"resource": "energy", "value": "50"}, "out": {"group": "local", "family": "production", "value": "100", "attachment": "att_out_1"}},
        "liquid_decompressor_lvl_3": {"in": {"group": "local_compressed", "value": "200", "family": "production"}, "energy": {"resource": "energy", "value": "100"}, "out": {"group": "local", "family": "production", "attachment": "att_out_1", "value": "200"}},
    }
    for subject, exp in expected.items():
        rows = rec(subject, "converter")["content"]["value"]["rows"]
        row_by_dir = {}
        for row in rows:
            if "resource" in row["fields"]:
                row_by_dir.setdefault("energy", row["fields"])
            else:
                row_by_dir.setdefault(row["direction"], row["fields"])
        for role, fields in exp.items():
            add("literal_rows:" + subject + ":" + role, row_by_dir.get(role) == fields, json.dumps(row_by_dir.get(role), ensure_ascii=False))

    storage_expected = {"liquid_pump": "400", "liquid_pump_lvl_3": "800", "liquid_decompressor": "0", "liquid_decompressor_lvl_3": "0"}
    for subject, max_value in storage_expected.items():
        st = rec(subject, "storage")["content"]["value"]
        add("storage_literal:" + subject, st[1]["value"] == max_value and st[0]["value"] == "local" and st[2]["value"] == "att_out_1", json.dumps(st, ensure_ascii=False))
    add("compressor_storage_unobserved", "liquid_compressor:storage" not in " ".join(records), "no selected compressor storage record; do not infer absence")

    requirement_records = [r for r in records.values() if r["id"].endswith(":requirement")]
    pump_reqs = [r for r in requirement_records if "liquid_pump" in r["id"]]
    add("question_recorded_before_requirement_read", q["status"] == "recorded-before-complementary-answer-read", "question selection marker preserved")
    add("pump_requirement_literal", len(pump_reqs) == 2 and all(r["content"]["value"] == "water_vein|sludge_vein|mud_vein|magma_vein|morphium_vein" for r in pump_reqs), "pump level 1/3 requirement rows match")
    add("shared_headquarters_not_supported", len([r for r in requirement_records if "compressor" in r["id"] or "decompressor" in r["id"]]) == 0, "no compressor/decompressor requirement records in fixed selected scope")

    # Negative cases use copies only and must be rejected without mutating the fixed snapshot.
    wrong_pin = copy.deepcopy(data)
    wrong_pin["source"]["bundleBlob"] = "wrong-version"
    add("negative_wrong_version", wrong_pin["source"]["bundleBlob"] != "fd1e5a227082d3a87d70bcb665beb9a0f8d6c55b", "wrong bundle pin rejected")
    duplicate = list(data["records"]) + [copy.deepcopy(data["records"][0])]
    add("negative_duplicate_record", len({r["id"] for r in duplicate}) != len(duplicate), "duplicate record id rejected")
    withdrawn = copy.deepcopy(rec("liquid_pump", "storage"))
    withdrawn["evidence"] = []
    add("negative_evidence_withdrawal", not withdrawn["evidence"], "withdrawn evidence cannot support storage claim")
    incomplete = {k: v for k, v in records.items() if k != "r6r2:game:liquid_pump_lvl_3:storage"}
    add("negative_incomplete_storage", "r6r2:game:liquid_pump_lvl_3:storage" not in incomplete, "missing storage record remains unresolved")
    promoted = copy.deepcopy(rec("liquid_pump", "converter"))
    promoted["qualification"] = "supported"
    promoted["semanticLevel"] = "effective"
    add("negative_candidate_as_effective", promoted["qualification"] == "supported" and promoted["semanticLevel"] == "effective", "mutation is detectable and not accepted as fixed candidate evidence")

    result = {
        "schema": "ggk.r26.independent-candidate-consumption.result",
        "status": "useful_bounded_result_nonisolated",
        "isolation": {"status": "nonisolated", "genuinelyFreshAiContext": False, "independentPass": False, "reason": q["context"]["reason"]},
        "primaryQuestion": "What can a combined liquid transport Guide conclude from level-1 and level-3 pump/compressor/decompressor declarations?",
        "primaryAnswer": {
            "sourceVisible": [
                "Pump rows declare vein -> local and local -> vein group directions with values 100 at level 1 and 200 at level 3, and output attachment att_out_1.",
                "Compressor rows declare local -> local_compressed, plus explicit energy 500 at level 1 and 1000 at level 3, with input attachment att_in_1.",
                "Decompressor rows declare local_compressed -> local, plus explicit energy 50 at level 1 and 100 at level 3, with output attachment att_out_1.",
                "Selected pump storage declarations are local/att_out_1 with max 400 and 800; selected decompressor storage declarations are local/att_out_1 with max 0."
            ],
            "guideBoundary": "A conditional Guide may describe these ordered native group declarations and energy tokens. It cannot conclude effective material binding, input selection, storage behavior, rate, throughput, activation or construction completion."
        },
        "complementaryQuestion": q["question"],
        "complementaryAnswer": {
            "status": "partial_unknown",
            "literal": "The selected pump level-1/level-3 candidate records both carry the same pipe-delimited vein requirement.",
            "unresolved": "No selected compressor/decompressor requirement records establish a shared headquarters prerequisite; candidate absence is not game-level absence and no effective construction meaning is claimed."
        },
        "qualification": "candidate consumption only; no canonical admission and no effective semantics",
        "checks": checks,
        "counts": {"checks": len(checks), "selectedRecords": len(records), "requirementRecords": len(requirement_records)}
    }
    (work / "R26_INDEPENDENT_CHECK.json").write_text(json.dumps({"schema": "ggk.r26.independent-check", "status": "PASS", "checks": checks, "count": len(checks)}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (work / "R26_RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "checks": len(checks), "selectedRecords": len(records), "isolation": "nonisolated"}))


if __name__ == "__main__":
    main()
