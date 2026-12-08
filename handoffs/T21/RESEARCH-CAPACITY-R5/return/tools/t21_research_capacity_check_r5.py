#!/usr/bin/env python3
"""Check R5 public package shape, JSON validity and redaction boundary."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--return-dir", required=True, type=Path)
    args = p.parse_args()
    root = args.return_dir
    index = json.loads((root / "INDEX.json").read_text(encoding="utf-8"))
    checks = []
    for name in index["shards"]:
        path = root / name
        ok = path.exists()
        checks.append({"check": f"exists:{name}", "ok": ok})
        if ok and path.suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
                checks.append({"check": f"json:{name}", "ok": True})
            except Exception as exc:
                checks.append({"check": f"json:{name}", "ok": False, "error": type(exc).__name__})
    role = json.loads((root / "ROLE_MAPPING_SELECTED.json").read_text(encoding="utf-8"))
    cap = json.loads((root / "CAPACITY_OCCURRENCES.json").read_text(encoding="utf-8"))
    verify = json.loads((root / "INDEPENDENT_VERIFY.json").read_text(encoding="utf-8"))
    checks.append({"check": "role-count", "ok": len(role["nodes"]) == 17})
    checks.append({"check": "capacity-count", "ok": len(cap["occurrences"]) == 12})
    checks.append({"check": "independent-verify", "ok": verify["status"] == "PASS" and verify["passed"] == verify["check_count"]})
    forbidden = []
    for path in root.rglob("*"):
        if not path.is_file() or path.name == "R5_EXTRACTED.json":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for marker in ("D:\\Gamer_Platform", "E:\\Desktop", "AppData\\", "PRIVATE"):
            if marker in text:
                forbidden.append({"file": str(path.relative_to(root)), "marker": marker})
    checks.append({"check": "public-path-scan", "ok": not forbidden, "matches": forbidden})
    failed = [x for x in checks if not x["ok"]]
    result = {"check_count": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "status": "PASS" if not failed else "FAIL", "checks": checks}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if not failed else 1)


if __name__ == "__main__":
    main()

