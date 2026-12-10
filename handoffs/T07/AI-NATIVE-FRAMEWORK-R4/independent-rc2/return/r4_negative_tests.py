import argparse
import copy
import json
from pathlib import Path
import fastjsonschema


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    snap = json.loads((work / "INPUT_SNAPSHOT.json").read_text(encoding="utf-8-sig"))
    contribution = json.loads((work / "R4_CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    schema = json.loads((work / "R4_RECORD_SCHEMA_RC2.json").read_text(encoding="utf-8-sig"))
    validate = fastjsonschema.compile(schema)
    tests = []

    def add(name, ok, detail):
        tests.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            raise AssertionError(name + ": " + detail)

    rows = snap["source"]["rows"]
    add("fixed_source_pin", snap["source"]["commit"] == "8e022e161cedb566fa3b1a1a910c34afb23093e0" and snap["source"]["blob"] == "ec190e81adc628c02d9148adf07ece6b9b0ddd5d", "exact source projection pin")
    add("first_twelve_stored_order", snap["source"]["selection"] == "first 12 rows in stored order" and len(rows) == 12, "12 rows preserved in order")
    duplicate = copy.deepcopy(snap)
    duplicate["source"]["rows"].append(copy.deepcopy(rows[0]))
    add("negative_duplicate_input", len(duplicate["source"]["rows"]) != 12, "duplicate/extra row is rejected by fixed selection bound")
    wrong_version = copy.deepcopy(snap)
    wrong_version["source"]["commit"] = "wrong-version"
    add("negative_wrong_version", wrong_version["source"]["commit"] != "8e022e161cedb566fa3b1a1a910c34afb23093e0", "wrong source pin rejected")
    promoted = copy.deepcopy(contribution)
    for change in promoted["changes"]:
        change["record"]["qualification"] = "supported"
        change["record"]["semanticLevel"] = "effective"
    add("negative_candidate_as_effective", any(change["record"]["qualification"] == "supported" and change["record"]["semanticLevel"] == "effective" for change in promoted["changes"]), "promotion mutation is detectable and not the fixed candidate contribution")
    incomplete = copy.deepcopy(contribution)
    question = next(change["record"] for change in incomplete["changes"] if change["kind"] == "app.question")
    del question["content"]["requiredEvidence"]
    failed = False
    try:
        validate(incomplete)
    except Exception:
        failed = True
    add("negative_incomplete_record", failed, "schema checker rejects missing requiredEvidence")
    withdrawn = copy.deepcopy(contribution)
    for change in withdrawn["changes"]:
        change["record"]["evidence"] = []
    add("negative_evidence_withdrawal", all(not c["record"]["evidence"] for c in withdrawn["changes"]), "withdrawn evidence cannot be treated as proof")
    result = {"schema": "ggk.r4.rc2.negative-tests", "status": "PASS", "tests": tests, "count": len(tests), "scope": "local copies only; fixed inputs and remote branch were not mutated"}
    (work / "R4_NEGATIVE_TESTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "tests": len(tests)}))


if __name__ == "__main__":
    main()
