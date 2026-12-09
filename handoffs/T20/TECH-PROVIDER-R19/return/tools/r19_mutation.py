import argparse
import copy
import json
from pathlib import Path

from r19_consumer import consume


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    c = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    state = json.loads(Path(args.input).read_text(encoding="utf-8"))
    base = consume(c, state)
    target = "gas_extractor"
    decisive = None
    observations = c["changes"]["analyze"]["analyze.observation"]
    for r in observations:
        seq = r.get("content", {}).get("sequenceOrOccurrence", {})
        token = r.get("content", {}).get("nativeToken", "")
        if seq.get("target") == target and seq.get("variant") == state.get("selectedVariant") and "_lvl_" not in token:
            decisive = r["id"]
            break
    if not decisive:
        raise SystemExit("decisive observation not found")
    mutated = copy.deepcopy(c)
    mutated["changes"]["analyze"]["analyze.observation"] = [r for r in observations if r["id"] != decisive]
    after = consume(mutated, state)
    changed_targets = []
    for name in sorted(set(base["targets"]) | set(after["targets"])):
        if base["targets"].get(name) != after["targets"].get(name):
            changed_targets.append(name)
    result = {
        "schema": "ggk.t20.tech_provider_r19.dependency_test",
        "pass": changed_targets == [target] and base["targets"][target]["baseProviderStatus"] == "grounded_source_candidate" and after["targets"][target]["baseProviderStatus"] == "unknown_missing_decisive_record",
        "withdrawnRecordId": decisive,
        "withdrawnRecordTarget": target,
        "changedTargets": changed_targets,
        "before": {"baseProviderStatus": base["targets"][target]["baseProviderStatus"], "sourceRecordIds": base["targets"][target]["sourceRecordIds"]},
        "after": {"baseProviderStatus": after["targets"][target]["baseProviderStatus"], "sourceRecordIds": after["targets"][target]["sourceRecordIds"]},
        "invariantOtherTargets": all(base["targets"].get(name) == after["targets"].get(name) for name in base["targets"] if name != target),
        "method": "re-consume saved contribution after withdrawing one decisive target-specific observation; no parallel answer table",
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "withdrawn": decisive, "changed_targets": changed_targets}, ensure_ascii=False))


if __name__ == "__main__":
    main()
