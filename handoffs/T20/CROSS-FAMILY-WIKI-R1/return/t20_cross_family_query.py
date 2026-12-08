#!/usr/bin/env python3
"""Consumer for the bounded T20 cross-family Wiki projection."""
from __future__ import annotations
import argparse, json
from pathlib import Path


def load_chunks(root: Path, paths: list[str], key: str) -> list[dict]:
    rows=[]
    for name in paths:
        rows.extend(json.loads((root/name).read_text(encoding="utf-8"))[key])
    return rows


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("return_dir")
    ap.add_argument("--family", choices=["building","unit","item","research","relationship"], required=True)
    ap.add_argument("--needle", default=None)
    ap.add_argument("--id", default=None)
    ap.add_argument("--field", default=None)
    ap.add_argument("--output", default=None)
    args=ap.parse_args(); root=Path(args.return_dir); idx=json.loads((root/"INDEX.json").read_text(encoding="utf-8")); artifacts=idx["artifacts"]
    if args.family=="building": rows=load_chunks(root,artifacts["buildings"],"rows")
    elif args.family=="unit": rows=load_chunks(root,artifacts["units"],"rows")
    elif args.family=="item": rows=load_chunks(root,artifacts["items"],"rows")
    elif args.family=="research": rows=load_chunks(root,artifacts["research"],"nodes")
    else: rows=load_chunks(root,artifacts["relationships"],"relationships")
    matches=[]
    for row in rows:
        hay=json.dumps(row,ensure_ascii=False).casefold()
        if args.needle and args.needle.casefold() not in hay: continue
        if args.id and args.id.casefold() not in hay: continue
        if args.field and args.field.casefold() not in hay: continue
        matches.append(row)
    rendered=json.dumps({"status":"supported","family":args.family,"matches":len(matches),"rows":matches[:25],"truncated":len(matches)>25,"coverage":idx["coverage"]},ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if args.output: Path(args.output).write_text(rendered,encoding="utf-8")
    print(rendered,end="")
    return 0

if __name__=="__main__": raise SystemExit(main())

