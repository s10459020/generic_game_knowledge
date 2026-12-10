import json
import subprocess
import sys
from pathlib import Path


def main():
    work = Path(__file__).resolve().parent
    commands = [
        [sys.executable, str(work / "r4_build_candidate.py"), "--work", str(work)],
        [sys.executable, str(work / "r4_validate.py"), "--work", str(work)],
        [sys.executable, str(work / "r4_negative_tests.py"), "--work", str(work)],
    ]
    runs = []
    for cmd in commands:
        p = subprocess.run(cmd, cwd=work.parent, text=True, capture_output=True, encoding="utf-8", errors="replace")
        runs.append({"command": cmd, "cwd": str(work.parent), "exitCode": p.returncode, "stdout": p.stdout, "stderr": p.stderr})
        if p.returncode != 0:
            raw = {"schema": "ggk.r4.rc2.raw-run", "status": "FAIL", "toolVersions": {"python": sys.version.split()[0]}, "runs": runs}
            (work / "R4_RAW_RUN.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            raise SystemExit(p.returncode)
    validation = json.loads((work / "R4_SCHEMA_VALIDATION.json").read_text(encoding="utf-8-sig"))
    negatives = json.loads((work / "R4_NEGATIVE_TESTS.json").read_text(encoding="utf-8-sig"))
    raw = {"schema": "ggk.r4.rc2.raw-run", "status": "PASS", "toolVersions": {"python": sys.version.split()[0], "jsonschema": validation["checkers"]["python-jsonschema"]["version"], "fastjsonschema": validation["checkers"]["fastjsonschema"]["version"]}, "runs": runs, "validation": validation, "negativeTests": negatives["count"], "limitations": ["The current chat is not a genuinely fresh AI context; RC2 is useful bounded candidate output, not an independent-AI pass.", "python-jsonschema resolver was unsupported for the fixed schema; fastjsonschema independently passed the same schema.", "No reference implementation, previous pilot result, native re-extraction or gameplay was used."]}
    (work / "R4_RAW_RUN.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    paths = ["INPUT_SNAPSHOT.json", "R4_CONTRIBUTION.json", "R4_CANDIDATE_RESULT.json", "R4_SCHEMA_VALIDATION.json", "R4_NEGATIVE_TESTS.json", "R4_RECORD_SCHEMA_RC2.json", "R4_RAW_RUN.json"]
    reloaded = []
    for name in paths:
        json.loads((work / name).read_text(encoding="utf-8-sig"))
        reloaded.append(name)
    reload_doc = {"schema": "ggk.r4.rc2.reload-check", "status": "PASS", "files": reloaded, "shapeGate": "PASS via fastjsonschema", "negativeTests": "PASS", "isolation": "nonisolated", "independentPass": False}
    (work / "R4_RELOAD_CHECK.json").write_text(json.dumps(reload_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "commands": len(runs), "reload": "PASS", "independentPass": False}))


if __name__ == "__main__":
    main()
