import json
import subprocess
import sys
from pathlib import Path


def main():
    work = Path(__file__).resolve().parent
    cmd = [sys.executable, str(work / "r26_verify.py"), "--work", str(work)]
    p = subprocess.run(cmd, cwd=work.parent, text=True, capture_output=True, encoding="utf-8", errors="replace")
    raw = {
        "schema": "ggk.r26.raw-run",
        "status": "PASS" if p.returncode == 0 else "FAIL",
        "toolVersions": {"python": sys.version.split()[0]},
        "runs": [{"command": cmd, "cwd": str(work.parent), "exitCode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}],
        "remoteInputReads": [
            {"path": "handoffs/T21/R6-KNOWLEDGE-CONSTRUCTION-R2/receiver-r1/candidate-index.json", "commit": "3d1d27ae75879c968f6353b928a722bed29b7cb5", "blob": "04c8af0f888023846cb06d7ea7a822ab8b036936", "observedBytes": "connector response available; compact index retained by pin"},
            {"path": "handoffs/T21/R6-KNOWLEDGE-CONSTRUCTION-R2/receiver-r1/candidate-records.json", "commit": "827c9b9e181f0b0e54b40b15654c619167bb8f92", "blob": "fd1e5a227082d3a87d70bcb665beb9a0f8d6c55b", "observedBytes": 694315, "selectedRecords": 12}
        ],
        "limitations": ["Current chat is not a genuinely fresh AI context; result is not an independent-AI pass.", "No native re-extraction, gameplay/runtime, or previous receiver answer was used as test input."]
    }
    (work / "R26_RAW_RUN.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if p.returncode != 0:
        raise SystemExit(p.returncode)
    result = json.loads((work / "R26_RESULT.json").read_text(encoding="utf-8-sig"))
    check = {"schema": "ggk.r26.reload-check", "status": "PASS", "resultStatus": result["status"], "isolation": result["isolation"], "checkCount": result["counts"]["checks"]}
    (work / "R26_RELOAD_CHECK.json").write_text(json.dumps(check, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "reload": "PASS", "checks": result["counts"]["checks"]}))


if __name__ == "__main__":
    main()
