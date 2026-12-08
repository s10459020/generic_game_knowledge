#!/usr/bin/env python3
"""Small consumer for the T20 WIKI-COHORT-R1 public projection."""
from __future__ import annotations
import argparse, json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("return_dir")
    ap.add_argument("--needle", default=None)
    ap.add_argument("--field", default=None, help="native field or table key, e.g. FIRE_RATE")
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    root = Path(args.return_dir)
    index = json.loads((root / "INDEX.json").read_text(encoding="utf-8"))
    occ = json.loads((root / index["artifacts"]["occurrences"]).read_text(encoding="utf-8"))["occurrences"]
    tables = json.loads((root / index["artifacts"]["tables"]).read_text(encoding="utf-8"))
    rows = []
    for row in occ:
        if not args.debug and row["path_identifier"].split("/")[-1].startswith("debug_"):
            continue
        hay = json.dumps(row, ensure_ascii=False).casefold()
        if args.needle and args.needle.casefold() not in hay:
            continue
        rows.append({"archive": row["archive"], "member": row["member"], "occurrence": row["occurrence"], "path_identifier": row["path_identifier"], "definition_count": row["definition_count"], "definitions": row["definitions"]})
    field_hits = []
    if args.field:
        wanted = args.field.casefold()
        for source in tables["table_observations"].get("weapon_stats", []):
            for row in source["rows"]:
                for stat in row.get("stats", []):
                    if stat.get("stat_type", "").casefold() == wanted:
                        field_hits.append({"archive": source["archive"], "table": source["member"], "key": row["key"], "stat": stat})
    result = {"status": "supported", "matches": len(rows), "rows": rows[:100], "truncated": len(rows) > 100, "field": args.field, "field_matches": field_hits[:100], "field_truncated": len(field_hits) > 100, "coverage": index["coverage"]}
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

