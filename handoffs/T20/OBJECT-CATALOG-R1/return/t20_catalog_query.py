#!/usr/bin/env python3
"""Small consumer for the public T20 catalog projection chunks."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("catalog_dir")
    p.add_argument("--needle", default="")
    p.add_argument("--family", default="")
    args = p.parse_args()
    root = Path(args.catalog_dir)
    meta = json.loads((root / "t20_catalog.json").read_text(encoding="utf-8"))
    rows = []
    for chunk in meta["candidate_chunks"]:
        payload = json.loads((root / chunk["path"]).read_text(encoding="utf-8"))
        rows.extend(payload["candidates"])
    hits = [x for x in rows if (not args.family or x["family"] == args.family) and (not args.needle or args.needle.casefold() in x["member"].casefold())]
    print(json.dumps({"status": "supported", "matches": len(hits), "coverage": meta["coverage"], "candidates": hits[:200], "truncated_results": len(hits) > 200}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

