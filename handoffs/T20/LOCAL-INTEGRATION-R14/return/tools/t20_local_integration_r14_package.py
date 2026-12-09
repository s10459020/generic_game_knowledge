import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]
ret = root / "t20_r14_return"
required = ["INDEX.json","CHOICE.json","INTEGRATION_RESULT.json","SOURCE_TRACE.json","CONSUMPTION.json","INDEPENDENT_CHECK.json","EXECUTION.json","COLLABORATION.md","LIMITATIONS.md","RAW_RUN/core.stdout.json"]
checks=[]
for p in required:
    q=ret/p
    checks.append({"path":p,"exists":q.exists(),"bytes":q.stat().st_size if q.exists() else 0})
data=json.loads((ret/"INDEPENDENT_CHECK.json").read_text(encoding="utf-8"))
checks.append({"path":"INDEPENDENT_CHECK.json::result","exists":data.get("result")=="PASS","bytes":data.get("pass_count")})
out={"schema":"ggk.t20.local_integration_r14.package","checks":checks,"pass_count":sum(x["exists"] for x in checks),"total":len(checks),"result":"PASS" if all(x["exists"] for x in checks) else "FAIL"}
(ret/"PACKAGE_CHECK.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
sys.exit(0 if out["result"]=="PASS" else 1)
