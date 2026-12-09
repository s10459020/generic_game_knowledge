#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path

REQUIRED = ["INDEX.json", "SOURCE_SHARDS.json", "SEARCH_RESULTS.json", "RELATIONSHIPS.json", "WIKI_QUERY.json", "GUIDE_RESULT.json", "INDEPENDENT_VERIFY.json", "EXECUTION.json", "COLLABORATION.md", "LIMITATIONS.md"]

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--dir", required=True); args=ap.parse_args(); root=Path(args.dir)
    checks=[]
    for name in REQUIRED:
        checks.append({"name":"required:"+name,"passed":(root/name).is_file(),"detail":"exists" if (root/name).is_file() else "missing"})
    for name in ["INDEX.json","SOURCE_SHARDS.json","SEARCH_RESULTS.json","RELATIONSHIPS.json","WIKI_QUERY.json","GUIDE_RESULT.json","INDEPENDENT_VERIFY.json","EXECUTION.json"]:
        try:
            val=json.loads((root/name).read_text(encoding="utf-8-sig")); checks.append({"name":"json:"+name,"passed":isinstance(val,dict),"detail":"object"})
        except Exception as e: checks.append({"name":"json:"+name,"passed":False,"detail":type(e).__name__})
    text="\n".join(p.read_text(encoding="utf-8-sig",errors="replace") for p in root.rglob("*") if p.is_file())
    checks.append({"name":"public:no-private-root","passed":not bool(re.search(r"[A-Za-z]:\\(?:Users|Gamer_Platform)\\",text,re.I)),"detail":"private roots absent"})
    checks.append({"name":"public:no-full-local-path","passed":not bool(re.search(r"[A-Za-z]:\\(?:Users|Gamer_Platform|Desktop|Windows)",text,re.I)),"detail":"no drive-qualified local path"})
    v=json.loads((root/"INDEPENDENT_VERIFY.json").read_text(encoding="utf-8-sig"))
    checks.append({"name":"independent:pass","passed":v.get("status")=="PASS" and v.get("failed")==0,"detail":f"status={v.get('status')} failed={v.get('failed')}"})
    idx=json.loads((root/"INDEX.json").read_text(encoding="utf-8-sig"))
    checks.append({"name":"index:delivery","passed":idx.get("delivery")=="T20/T21 SOURCE-STRUCTURE-R7","detail":idx.get("delivery")})
    passed=sum(1 for x in checks if x["passed"]); failed=len(checks)-passed
    result={"schema":"ggk.t20_t21.source_structure_r7.package_check","status":"PASS" if failed==0 else "FAIL","checks":checks,"passed":passed,"failed":failed}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if failed==0 else 1

if __name__=="__main__": raise SystemExit(main())

