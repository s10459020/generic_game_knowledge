#!/usr/bin/env python3
"""Consumer-facing return/package integrity check."""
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
        exists = path.exists()
        checks.append({"check": f"exists:{name}", "ok": exists})
        if exists and path.suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
                checks.append({"check": f"json:{name}", "ok": True})
            except Exception as exc:
                checks.append({"check": f"json:{name}", "ok": False, "error": type(exc).__name__})
    verify = json.loads((root / "INDEPENDENT_VERIFY.json").read_text(encoding="utf-8"))
    checks.append({"check": "independent-verify", "ok": verify["status"] == "PASS" and verify["passed"] == verify["check_count"]})
    public_files = [p for p in root.iterdir() if p.is_file() and p.name != "EXTRACTED_SOURCE_PROJECTION.json"]
    forbidden = []
    for path in public_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for marker in ("D:\\Gamer_Platform", "E:\\Desktop", "\\\AppData\\", "PRIVATE"):
            if marker in text:
                forbidden.append({"file": path.name, "marker": marker})
    checks.append({"check": "public-path-scan", "ok": not forbidden, "matches": forbidden})
    failed = [x for x in checks if not x["ok"]]
    result = {"check_count": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "status": "PASS" if not failed else "FAIL", "checks": checks}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if not failed else 1)


if __name__ == "__main__":
    main()

