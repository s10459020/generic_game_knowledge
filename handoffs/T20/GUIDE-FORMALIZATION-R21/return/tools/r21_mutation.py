import argparse
import copy
import json
from pathlib import Path

from r21_consumer import consume


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r21", required=True)
    ap.add_argument("--r20", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    r21 = json.loads(Path(args.r21).read_text(encoding="utf-8"))
    r20 = json.loads(Path(args.r20).read_text(encoding="utf-8"))
    state = json.loads(Path(args.base).read_text(encoding="utf-8"))
    before = consume(r21, r20, state)
    withdrawn = "riftbreaker:r21:observation:scripts-research-research-tree-rt"
    changed = copy.deepcopy(r21)
    changed["changes"]["analyze"]["analyze.observation"] = [x for x in changed["changes"]["analyze"]["analyze.observation"] if x["id"] != withdrawn]
    after = consume(changed, r20, state)
    result = {"schema": "ggk.t20.guide_formalization_r21.dependency_test", "pass": before["structural"]["closed"] and not after["structural"]["closed"], "withdrawnRecordId": withdrawn, "beforeClosed": before["structural"]["closed"], "afterClosed": after["structural"]["closed"], "beforeSteps": len(before["structural"]["steps"]), "afterSteps": len(after["structural"]["steps"]), "afterMissing": after["structural"]["missing"], "method": "re-consume saved contribution after withdrawing the decisive liquid prerequisite observation"}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
