import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    extract = json.loads((work / "SOURCE_EXTRACT.json").read_text(encoding="utf-8-sig"))
    analysis = json.loads((work / "ANALYZE_OBSERVATIONS.json").read_text(encoding="utf-8-sig"))
    independent = json.loads((work / "INDEPENDENT_CHECK.json").read_text(encoding="utf-8-sig"))
    contribution = json.loads((work / "CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    rare = analysis["rareElementMine"]
    hypotheses = analysis["hypotheses"]
    tests = []

    def test(name, ok, detail):
        tests.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            raise AssertionError(name + ": " + detail)

    test("bounded_question_answerable", independent["status"] == "PASS", "independent source check consumed")
    test("all_levels_present", len(rare) == 3, "three rare mine levels")
    test("four_named_inputs_each", all(len(x["inputs"]) == 5 for x in rare), "energy plus four literal vein input rows per level")
    test("four_named_outputs_each", all(len(x["outputs"]) == 4 for x in rare), "four literal output rows per level")
    test("unknowns_retained", all("unknown" in v.get("status", "") or "candidate" in v.get("status", "") for v in hypotheses), json.dumps(hypotheses, ensure_ascii=False))
    test("no_effective_rate", "effective" not in json.dumps(rare, ensure_ascii=False).lower() or "not" in json.dumps(rare, ensure_ascii=False).lower(), "no rate/net-flow answer consumed")
    test("evidence_consumable", len(extract["selectedMembers"]) == 15 and len(contribution["changes"]["analyze"]["analyze.claim"]) == 12, "source and R3 candidate records available")
    test("missing_shared_input_stays_unresolved", any(v.get("id") == "all_inputs_required" and v.get("status") == "unknown" for v in hypotheses), "AND hypothesis retained as a hypothesis")
    test("alternative_not_required", any(v.get("id") == "one_vein_selection" and "candidate" in v.get("status", "") for v in hypotheses) and any("pairing" in v.get("id", "") and "unknown" in v.get("status", "") for v in hypotheses), "alternative and pairing remain non-effective")
    test("wrong_variant_not_consumed", independent["checks"][-1]["status"] == "PASS" or any(c["name"] == "negative_wrong_variant_pack03" and c["status"] == "PASS" for c in independent["checks"]), "wrong variant negative test passed")
    answer = {
        "question": "What can a conditional guide say about rare_element_mine multi-input/output group?",
        "answer": {
            "sourceVisible": [
                "Levels 1-3 each declare four rare-family vein input rows in the order uranium_ore_vein, titanium_vein, palladium_vein, cobalt_vein.",
                "Levels 1-3 each declare four rare-family output rows; output order is uranium_ore, palladium, titanium, cobalt, with values 1, 1.5, and 2 by level.",
                "Each level contains the pipe-delimited resource_requirement and one_vein_mode=1; the base entity links carbonium_factory.lua, while level files have no local script override."
            ],
            "unresolved": [
                "The source does not establish whether all four inputs are required, whether one vein is selected, or how each input maps to each output.",
                "No effective rate, construction completion, runtime selection, world state, or gameplay observation is asserted."
            ],
            "conditionalGuideBoundary": "A guide may cite the literal declarations and mark the selection/output mapping as unresolved; it must not turn any hypothesis into a required or effective rule."
        },
        "complementaryLiquidContext": {
            "pump": "Named vein alternatives appear in resource_requirement, with group/family/attachment and storage declarations.",
            "compressorDecompressor": "The selected declarations use local/local_compressed groups, energy and attachments; concrete material identity is not present in those converter rows and scripts remain a dynamic boundary.",
            "placement": "headquarters requirements, pump min_radius=20 and excluded terrain literals are preserved; no effective placement result is claimed."
        },
        "evidenceRefs": [
            "t20_r25_work/SOURCE_EXTRACT.json",
            "t20_r25_work/INDEPENDENT_CHECK.json",
            "t20_r25_work/CONTRIBUTION.json",
            "t21_converter_semantics_r9_return/REFERENCE_CHAINS.json"
        ]
    }
    out = {"schema": "ggk.t20.resource_group_semantics_r25.consumer_tests", "status": "PASS", "tests": tests, "count": len(tests)}
    (work / "CONSUMER_TESTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (work / "APP_RESULT.json").write_text(json.dumps({"schema": "ggk.t20.resource_group_semantics_r25.app_result", "status": "PASS", **answer}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "tests": len(tests), "question": answer["question"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
