import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]
ret = root / "t20_r14_return"
def load(p): return json.loads((ret / p).read_text(encoding="utf-8"))
checks = []
def ck(name, value, detail=""):
    checks.append({"name": name, "pass": bool(value), "detail": detail})
result = load("INTEGRATION_RESULT.json")
trace = load("SOURCE_TRACE.json")
cons = load("CONSUMPTION.json")
ck("candidate status retained", result["status"] == "candidate_not_canonical")
ck("manifest limitation retained", result["authority"]["manifest"]["read_result"] == "404_not_found")
ck("R13 new identity count", result["counts"]["new_identities"] == 3, result["counts"])
ck("repeated line count", result["counts"]["repeated_lines"] == 174, result["counts"])
ck("added line count", result["counts"]["added_lines"] == 138, result["counts"])
ck("repeat application no-op", result["repeat_application"]["second"]["added_lines"] == 0)
ck("conflict rejection", next(x for x in result["checks"] if x["label"] == "conflicting_same_revision_rejected")["ok"])
ck("variant separation", next(x for x in result["checks"] if x["label"] == "archive_variant_separation")["ok"])
ck("missing range incomplete", next(x for x in result["checks"] if x["label"] == "missing_range_preserved")["ok"])
ck("repair for malformed fallback claim", any(x["id"] == "R14-FIX-01" and x["status"] == "applied" for x in result["repairs"]))
ck("follow-up consumes R12 and R13", set(cons["consumes"]) == {"t20_r12_return/KNOWLEDGE_RESULT.json", "t20_r13_return/KNOWLEDGE_RESULT.json", "t20_r13_return/SOURCE_EVIDENCE.json"})
ck("trace classification present", all(k in trace["classification"] for k in ("repeated","new","derived","unknown")))
out = {"schema":"ggk.t20.local_integration_r14.verify", "method":"independent assertions, not replay of core integration", "checks":checks, "pass_count":sum(x["pass"] for x in checks), "total":len(checks), "result":"PASS" if all(x["pass"] for x in checks) else "FAIL"}
(ret / "INDEPENDENT_CHECK.json").write_text(json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=2))
sys.exit(0 if out["result"] == "PASS" else 1)
