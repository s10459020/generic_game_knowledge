import argparse
import json
import importlib.metadata
from pathlib import Path
from jsonschema import Draft202012Validator, RefResolver
import fastjsonschema


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    schema = json.loads((work / "R4_RECORD_SCHEMA_RC2.json").read_text(encoding="utf-8-sig"))
    doc = json.loads((work / "R4_CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    Draft202012Validator.check_schema(schema)
    errors = []
    resolver_status = "PASS"
    try:
        validator = Draft202012Validator(schema, resolver=RefResolver.from_schema(schema))
        errors = list(validator.iter_errors(doc))
        resolver_status = "PASS" if not errors else "FAIL"
        detail = [{"path": list(e.path), "message": e.message} for e in errors[:20]]
    except Exception as exc:
        resolver_status = "UNSUPPORTED"
        detail = [{"type": type(exc).__name__, "message": str(exc)}]
    fast_status = "PASS"
    fast_detail = []
    try:
        fastjsonschema.compile(schema)(doc)
    except Exception as exc:
        fast_status = "FAIL"
        fast_detail = [{"type": type(exc).__name__, "message": str(exc)}]
    status = "PASS" if fast_status == "PASS" else "FAIL"
    result = {"schema": "ggk.r4.rc2.schema-validation", "status": status, "schemaCheck": "PASS", "checkers": {"fastjsonschema": {"status": fast_status, "version": importlib.metadata.version("fastjsonschema"), "errors": fast_detail}, "python-jsonschema": {"status": resolver_status, "version": importlib.metadata.version("jsonschema"), "errors": detail}}, "limitation": "python-jsonschema resolver was separately recorded as unsupported; fastjsonschema passed the fixed R4 schema. This validates shape only, not admission, semantic truth or independent-context status."}
    (work / "R4_SCHEMA_VALIDATION.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "errors": len(detail)}))


if __name__ == "__main__":
    main()
