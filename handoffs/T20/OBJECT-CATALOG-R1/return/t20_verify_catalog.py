#!/usr/bin/env python3
"""Independent static verification for the T20 catalog projection."""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path


def main() -> int:
    root = Path(sys.argv[1]).resolve()
    catalog = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    counts = {x["archive"]: x["central_entries"] for x in catalog["coverage"]["packages"]}
    actual = {}
    for archive in counts:
        with zipfile.ZipFile(root / archive) as zf:
            names = zf.namelist()
            actual[archive] = len(names)
    assert actual == counts, (actual, counts)
    assert catalog["source"]["appid"] == "780310"
    assert catalog["source"]["buildid"] == "22623738"
    assert catalog["source"]["package_anchor"]["sha256"] == "c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d"
    assert catalog["coverage"]["candidate_entries"] == len(catalog["candidates"])
    assert len(catalog["representative_observations"]) >= 3
    assert any(x["family"] != "entities/buildings" for x in catalog["candidates"])
    assert all("\\" not in x["member"] and not x["member"].startswith("/") for x in catalog["candidates"])
    print(json.dumps({"status": "verified", "archives": len(actual), "central_members": sum(actual.values()), "candidate_entries": len(catalog["candidates"]), "representatives": len(catalog["representative_observations"])}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

