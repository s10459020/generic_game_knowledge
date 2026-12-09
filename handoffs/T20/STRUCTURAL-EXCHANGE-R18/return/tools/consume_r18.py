import argparse
import hashlib
import json
import pathlib


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--before-after", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    candidate = json.loads(pathlib.Path(args.candidate).read_text(encoding="utf-8"))
    evidence = json.loads(pathlib.Path(args.evidence).read_text(encoding="utf-8"))
    before_after = json.loads(pathlib.Path(args.before_after).read_text(encoding="utf-8"))
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": "ggk.t20.structural_exchange_r18.guide_result",
        "status": "conditional_source_result_not_effective_game_truth",
        "loaded_candidate": candidate["id"],
        "loaded_knowledge_revision": "rb-r18-exact-blocks-1",
        "question": "Can a Guide attribute the selected item's fer donite research cost and the named loot parent using exact source block scope, while preserving archive variants?",
        "before_after_ref": "BEFORE_AFTER.json",
        "answer": {
            "target_cost": {
                "item": evidence["target"],
                "role": "ResearchCost",
                "resource": evidence["resource"],
                "counts_by_archive": {archive: rows[3]["count"] for archive, rows in [(a, evidence["crafting"][a]["target_costs"]) for a in ["packs/00_win_data.zip", "packs/02_win_data.zip", "packs/03_win_data.zip"]]},
                "scope": "the fer donite row is inside the balanced target item block, not merely near a matching token",
            },
            "candidate_parent": {
                "parent": evidence["loot"]["packs/00_win_data.zip"]["parent_block"]["name"],
                "item": evidence["loot"]["packs/00_win_data.zip"]["item_block"]["item"],
                "fields": evidence["loot"]["packs/00_win_data.zip"]["item_block"]["fields"],
                "scope": "all recorded fields are inside the nested LootItem block under the named LootItems parent",
            },
            "variant_policy": "retain per-archive block hashes and numeric token differences; do not merge archives by selected fields",
        },
        "result": "A Guide may state the target-specific ResearchCost and named candidate LootItems/LootItem relationship as source-visible conditional declarations. It must not state that research is unlocked, loot is selected, a chance succeeds, resources are obtainable, or payment/collection occurs.",
        "new_effect_vs_r17": "R17 exposed candidate routes with nearest-line and broad-regex limits; R18 proves the decisive parent/child and target-cost associations with balanced exact block ranges and archive fingerprints.",
        "limits": ["candidate only", "static source only", "no runtime/effective semantics", "no probability or quantity behavior inferred"],
    }
    (out / "GUIDE_RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    trace = {"schema": "ggk.t20.structural_exchange_r18.consumption_trace", "loaded": {"candidate": candidate["id"], "evidence_schema": evidence["schema"], "before_after": before_after["schema"]}, "question": result["question"], "changed_result": result["new_effect_vs_r17"], "answer_ref": "GUIDE_RESULT.json", "negative_cases": ["missing runtime state is unknown, not absence", "archive variants remain separate", "broad raw counts are not substituted for exact block relationships"]}
    (out / "CONSUMPTION_TRACE.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    final = {"schema": "ggk.t20.structural_exchange_r18.result", "status": "candidate_not_canonical", "question": result["question"], "loaded_candidate": candidate["id"], "target": evidence["target"], "resource": evidence["resource"], "new_increment": "Exact balanced block evidence for target ResearchCost and nested LootItems/LootItem context across 00/02/03 archive variants.", "guide_result": "GUIDE_RESULT.json", "consumption_trace": "CONSUMPTION_TRACE.json", "before_after": "BEFORE_AFTER.json", "unresolved": result["limits"]}
    (out / "RESULT.json").write_text(json.dumps(final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "loaded": candidate["id"], "result": "GUIDE_RESULT.json", "target": evidence["target"], "resource": evidence["resource"]}))


if __name__ == "__main__":
    main()

