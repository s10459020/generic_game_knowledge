import argparse
import copy
import json
from pathlib import Path


def consume(contribution, state):
    observations = contribution["changes"]["analyze"]["analyze.observation"]
    used = {x["id"] for x in contribution["changes"]["app"]["app.result"][0]["content"]["usedKnowledgeRefs"]}
    available = set(state.get("availableResourceTypes", []))
    facilities = {}
    research = []
    for r in observations:
        if r["id"] not in used:
            continue
        token = r["content"].get("nativeToken", {})
        key = r["content"].get("nativeKey", "")
        if isinstance(token, dict) and token.get("converter"):
            conv = token["converter"]
            inputs = [x.get("resource") for x in conv.get("in", []) if x.get("resource")]
            outputs = [x.get("resource") for x in conv.get("out", []) if x.get("resource")]
            facilities[key] = {
                "sourceRecordId": r["id"],
                "requiredInputs": inputs,
                "declaredOutputs": outputs,
                "staticTypeReady": all(x in available for x in inputs),
                "missingDeclaredInputs": [x for x in inputs if x not in available],
                "storage": token.get("storage", []),
                "priority": conv.get("priority"),
                "reset_interval": conv.get("reset_interval"),
                "quantitativeMeaning": "unknown",
            }
        if isinstance(token, dict) and token.get("researchNodes"):
            research.extend(token["researchNodes"])
    download_producers = []
    download_costs = []
    for f, v in facilities.items():
        if "download" in v["declaredOutputs"]:
            download_producers.append(f)
    for r in observations:
        if r["id"] not in used:
            continue
        nodes = r["content"].get("nativeToken", {}).get("researchNodes", []) if isinstance(r["content"].get("nativeToken"), dict) else []
        for n in nodes:
            for c in n.get("research_costs", []):
                if c.get("resource") == "download":
                    download_costs.append({"research_name": n["research_name"], "count": c.get("count"), "sourceRecordId": r["id"]})
    return {
        "schema": "ggk.t20.stock_flow_r20.consumption",
        "question": "Which selected converter declarations are type-ready for this changed initial resource-type set, and where does download appear in the saved source records?",
        "input": state,
        "usedKnowledgeRefs": sorted(used),
        "facilities": facilities,
        "downloadBridge": {"sourceVisibleProducers": sorted(download_producers), "sourceVisibleResearchCosts": download_costs, "semanticLink": "unknown"},
        "limits": ["static type matching only", "no event ordering, rate, seconds/ticks, payment, depletion or effective unlock semantics"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    c = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    s = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = consume(c, s)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"facility_count": len(result["facilities"]), "type_ready": sum(v["staticTypeReady"] for v in result["facilities"].values()), "download_producers": result["downloadBridge"]["sourceVisibleProducers"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
