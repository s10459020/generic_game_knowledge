import argparse
import copy
import json
from pathlib import Path

from r20_consumer import consume


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contribution", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    c = json.loads(Path(args.contribution).read_text(encoding="utf-8"))
    s = json.loads(Path(args.input).read_text(encoding="utf-8"))
    before = consume(c, s)
    decisive = next(r["id"] for r in c["changes"]["analyze"]["analyze.observation"] if r["content"].get("nativeKey", "").endswith("bio_composter.ent"))
    m = copy.deepcopy(c)
    m["changes"]["analyze"]["analyze.observation"] = [r for r in m["changes"]["analyze"]["analyze.observation"] if r["id"] != decisive]
    after = consume(m, s)
    names = sorted(set(before["facilities"]) | set(after["facilities"]))
    changed = [n for n in names if before["facilities"].get(n) != after["facilities"].get(n)]
    result = {"schema": "ggk.t20.stock_flow_r20.dependency_test", "pass": changed == [next(n for n in names if n.endswith("bio_composter.ent"))], "withdrawnRecordId": decisive, "changedFacilities": changed, "beforeKnown": decisive in before["usedKnowledgeRefs"], "afterKnown": decisive in after["usedKnowledgeRefs"], "invariantOtherFacilities": all(before["facilities"].get(n) == after["facilities"].get(n) for n in names if n not in changed), "method": "re-consume saved contribution after one decisive observation withdrawal"}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "withdrawn": decisive, "changed": changed}, ensure_ascii=False))


if __name__ == "__main__":
    main()
