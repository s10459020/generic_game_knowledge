import argparse
import copy
import json
from pathlib import Path

from r21_consumer import consume


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r21", required=True)
    ap.add_argument("--r20", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    r21 = json.loads(Path(args.r21).read_text(encoding="utf-8"))
    r20 = json.loads(Path(args.r20).read_text(encoding="utf-8"))
    state = json.loads(Path(args.input).read_text(encoding="utf-8"))
    a = consume(r21, r20, state)
    b = consume(copy.deepcopy(r21), copy.deepcopy(r20), copy.deepcopy(state))
    conflict = copy.deepcopy(r21)
    for obs in conflict["changes"]["analyze"]["analyze.observation"]:
        token = obs.get("content", {}).get("nativeToken", {})
        if token.get("nodes"):
            for node in token["nodes"]:
                if node.get("short_name") == "gas_energy_lvl3":
                    node["requirements"] = [{"research_name": "gui/menu/research/name/UNAUTHORIZED_CONFLICT"}]
                    break
    rejected = False
    try:
        consume(conflict, r20, state)
    except ValueError:
        rejected = True
    result = {"schema": "ggk.t20.guide_formalization_r21.idempotence_test", "pass": a == b and rejected, "sameInputNoop": a == b, "conflictingSameRevisionRejected": rejected, "method": "two isolated re-consumptions plus conflicting same-revision mutation"}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
