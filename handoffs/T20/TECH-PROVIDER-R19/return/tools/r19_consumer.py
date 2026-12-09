import argparse
import copy
import hashlib
import json
from pathlib import Path


def ref_key(ref):
    return (ref.get("scope"), ref.get("id"), ref.get("revision"))


def records(contribution, kind):
    group = contribution.get("changes", {}).get("analyze", {}).get(kind, [])
    return {r["id"]: r for r in group}


def consume(contribution, input_state):
    observations = records(contribution, "analyze.observation")
    result_records = contribution.get("changes", {}).get("app", {}).get("app.result", [])
    app_result = result_records[0] if result_records else None
    used = {x.get("id") for x in (app_result or {}).get("content", {}).get("usedKnowledgeRefs", [])}
    # The target set, blueprint, node, requirements and costs all come from the
    # contributed observation content. No parallel target list or row position is used.
    facts = {}
    for rid, rec in observations.items():
        if rid not in used:
            continue
        content = rec.get("content", {})
        seq = content.get("sequenceOrOccurrence", {})
        target = seq.get("target")
        if not target:
            continue
        parent = content.get("parentContext", {})
        facts.setdefault(target, {"sourceRecordIds": [], "providerCandidates": [], "researchNodes": []})
        facts[target]["sourceRecordIds"].append(rid)
        facts[target]["providerCandidates"].append({
            "blueprint": content.get("nativeToken"),
            "variant": seq.get("variant"),
            "research_name": parent.get("research_name"),
            "is_visible": parent.get("award", {}).get("is_visible"),
            "requirements": parent.get("requirements", []),
            "research_costs": parent.get("research_costs", []),
            "nativeLocator": content.get("nativeLocator"),
            "observationRef": {"scope": rec.get("scope"), "id": rid, "revision": rec.get("context", {}).get("knowledgeRevision")},
        })
    completed = input_state.get("completedResearch", [])
    selected_variant = input_state.get("selectedVariant", "04")
    output = {
        "schema": "ggk.t20.tech_provider_r19.consumption",
        "question": "Which gas-preparation provider declarations are grounded by the saved candidate records for this changed initial research set?",
        "input": input_state,
        "usedKnowledgeRefs": sorted(used),
        "targets": {},
        "limits": ["source-visible candidate declarations only", "completedResearch is a changed query input, not runtime evidence", "effective unlock/availability remains unknown"],
    }
    for target in sorted(facts):
        target_facts = facts[target]
        output["targets"][target] = {
            "status": "grounded_source_candidate" if target_facts["providerCandidates"] else "unknown_missing_saved_record",
            "providerCandidates": target_facts["providerCandidates"],
            "sourceRecordIds": target_facts["sourceRecordIds"],
            "selectedVariant": selected_variant,
            "baseProviderCandidates": [x for x in target_facts["providerCandidates"] if x.get("variant") == selected_variant and "_lvl_" not in (x.get("blueprint") or "")],
            "baseProviderStatus": "grounded_source_candidate" if any(x.get("variant") == selected_variant and "_lvl_" not in (x.get("blueprint") or "") for x in target_facts["providerCandidates"]) else "unknown_missing_decisive_record",
            "completedResearchInput": completed,
            "stateMatchLabels": sorted({x.get("research_name") for x in target_facts["providerCandidates"] if x.get("research_name") in completed}),
            "effectiveAvailability": "unknown",
        }
    # A withdrawn observation is visible as an invalidated target, not silently
    # replaced by a parallel SEARCH_RESULTS table.
    return output


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    contribution = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    input_state = json.loads(Path(args.input).read_text(encoding="utf-8"))
    out = consume(contribution, input_state)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"targets": sorted(out["targets"]), "grounded": sum(v["status"] == "grounded_source_candidate" for v in out["targets"].values()), "unknown": sum(v["status"] != "grounded_source_candidate" for v in out["targets"].values())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
