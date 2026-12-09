import json
import subprocess
import sys
from pathlib import Path

NODE = r"D:\Maker_Coding\Nodejs\node.exe"
NPM = r"D:\Maker_Coding\Nodejs\npm.cmd"


def main():
    root = Path(__file__).resolve().parent.parent
    work = Path(__file__).resolve().parent
    commands = [
        [sys.executable, str(work / "r25_extract.py"), "--game-root", r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker", "--out", str(work / "SOURCE_EXTRACT.json")],
        [sys.executable, str(work / "r25_package.py"), "--work", str(work)],
        [sys.executable, str(work / "r25_verify.py"), "--work", str(work)],
        [NODE, str(work / "r3-minimal-shape-gate.js"), str(work / "CONTRIBUTION.json")],
        [sys.executable, str(work / "r25_record_check.py"), "--work", str(work)],
        [sys.executable, str(work / "r25_consume.py"), "--work", str(work)],
    ]
    records = []
    for cmd in commands:
        p = subprocess.run(cmd, cwd=root, text=True, capture_output=True, encoding="utf-8", errors="replace")
        records.append({"command": cmd, "cwd": str(root), "exitCode": p.returncode, "stdout": p.stdout, "stderr": p.stderr})
        if p.returncode != 0:
            result = {"schema": "ggk.t20.resource_group_semantics_r25.raw_run", "status": "FAIL", "toolVersions": {"python": sys.version, "node": subprocess.run([NODE, "--version"], text=True, capture_output=True).stdout.strip()}, "runs": records}
            (work / "RAW_RUN.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            raise SystemExit(p.returncode)
    versions = {"python": sys.version.split()[0], "node": subprocess.run([NODE, "--version"], text=True, capture_output=True).stdout.strip(), "npm": subprocess.run([NPM, "--version"], text=True, capture_output=True).stdout.strip()}
    result = {"schema": "ggk.t20.resource_group_semantics_r25.raw_run", "status": "PASS", "toolVersions": versions, "runs": records, "knownPriorAttempts": [{"attempt": "whole_archive_read", "status": "aborted_and_fixed", "reason": "replaced whole-file archive read with 1MiB streaming hash before final verification"}, {"attempt": "level_script_assumption", "status": "corrected", "reason": "verified base script link and preserved level files as no-local-override"}]}
    (work / "RAW_RUN.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "runs": len(records), "toolVersions": versions}))


if __name__ == "__main__":
    main()
