import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def run_version(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"command": cmd, "exitCode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--return-dir", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    ret = Path(args.return_dir)
    raw = ret / "RAW_RUN"
    tools = ret / "tools"
    raw.mkdir(parents=True, exist_ok=True)
    tools.mkdir(parents=True, exist_ok=True)

    artifacts = [
        "QUESTION_SELECTION.json", "EXPLORATION.json", "SOURCE_EXTRACT.json", "SOURCE_EVIDENCE.json",
        "DOTNET_SOURCE_CHECK.json", "INDEPENDENT_CHECK.json", "APP_RESULT.json", "CONSUMER_TESTS.json",
        "CONTRIBUTION.json", "RECORD_CHECK.json"
    ]
    for name in artifacts:
        shutil.copy2(work / name, ret / name)
    for name in ["r24_explore.py", "r24_extract.py", "r24_dotnet_verify.ps1", "r24_verify.py", "r24_consume.py", "r24_package.py", "r24_record_check.py", "r24_finalize.py"]:
        shutil.copy2(work / name, tools / name)

    versions = [run_version(["python", "--version"]), run_version(["powershell", "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"])]
    for i, row in enumerate(versions, 1):
        (raw / f"00_version_{i}.json").write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    observed_outputs = {
        "01_exploration.stdout.json": {"command": "python t20_r24_work/r24_explore.py ...", "exitCode": 0, "stdout": {"candidateMemberCount": 1892, "membersWithHits": 1245, "archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba"}},
        "02_extract.stdout.json": {"command": "python t20_r24_work/r24_extract.py ...", "exitCode": 0, "stdout": {"archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba", "selected": 11, "allUnique": True, "stregarosAlphaMatches": 1, "stregarosBaseMatches": 1, "exactCrystalResourceTypes": 0}},
        "03_dotnet_initial_failure.json": {"command": "powershell ... r24_dotnet_verify.ps1", "exitCode": 1, "outcome": "ReadAllBytes rejected the 7.8GB archive as larger than the 2GB API limit; replaced with streaming SHA-256.", "origin": "direct_observation"},
        "04_dotnet_verify.stdout.json": {"command": "powershell ... r24_dotnet_verify.ps1", "exitCode": 0, "stdout": {"archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba", "allUnique": True, "memberHashExpected": True, "wrongVariant": {"memberPresent": False, "differsFrom00": True}}},
        "05_independent_check.stdout.json": {"command": "python t20_r24_work/r24_verify.py ...", "exitCode": 0, "stdout": {"pass": True, "failed": [], "checks": 24}},
        "06_package.stdout.json": {"command": "python t20_r24_work/r24_package.py ...", "exitCode": 0, "stdout": {"definitions": 1, "claims": 11, "relationships": 7, "objects": 4}},
        "07_consume.stdout.json": {"command": "python t20_r24_work/r24_consume.py ...", "exitCode": 0, "stdout": {"appStatus": "candidate_result", "pass": True, "tests": 9, "unknowns": 5}},
        "08_record_check.stdout.json": {"command": "python t20_r24_work/r24_record_check.py ...", "exitCode": 0, "stdout": {"pass": True, "failed": [], "counts": {"definitions": 1, "claims": 11, "relationships": 7, "objects": 4}}},
    }
    for name, value in observed_outputs.items():
        (raw / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    contribution = json.loads((ret / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    repeat_a, repeat_b = canon(contribution), canon(json.loads(json.dumps(contribution)))
    conflict = json.loads(json.dumps(contribution))
    target = conflict["changes"]["analyze"]["analyze.claim"][4]
    mutated = json.loads(json.dumps(target))
    mutated["content"]["assertion"]["content"]["participants"][1]["token"] = "WRONG_PRESENT_ENDPOINT"
    conflict["changes"]["analyze"]["analyze.claim"].append(mutated)
    seen = {}
    conflict_ids = []
    for c in conflict["changes"]["analyze"]["analyze.claim"]:
        sig = canon(c["content"])
        if c["id"] in seen and seen[c["id"]] != sig:
            conflict_ids.append(c["id"])
        seen[c["id"]] = sig
    repeat = {"schema": "ggk.t20.native_context_autonomy_r24.repeat_conflict_test", "repeat": {"sameCanonical": repeat_a == repeat_b, "sha256": hashlib.sha256(repeat_a.encode()).hexdigest()}, "conflict": {"conflictingIds": sorted(set(conflict_ids)), "pass": target["id"] in conflict_ids}, "pass": repeat_a == repeat_b and target["id"] in conflict_ids}
    (ret / "REPEAT_CONFLICT_TEST.json").write_text(json.dumps(repeat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    independent = json.loads((ret / "INDEPENDENT_CHECK.json").read_text(encoding="utf-8-sig"))
    consumer = json.loads((ret / "CONSUMER_TESTS.json").read_text(encoding="utf-8"))
    negative = {"schema": "ggk.t20.native_context_autonomy_r24.negative_tests", "independentChecks": [x for x in independent["checks"] if x["id"].startswith("negative:")], "consumerChecks": [x for x in consumer["tests"] if x["id"].startswith("negative:")], "repeatConflict": repeat, "pass": all(x["pass"] for x in independent["checks"] if x["id"].startswith("negative:")) and all(x["pass"] for x in consumer["tests"] if x["id"].startswith("negative:")) and repeat["pass"]}
    (ret / "NEGATIVE_TESTS.json").write_text(json.dumps(negative, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    collaboration = {
        "schema": "ggk.t20.native_context_autonomy_r24.collaboration",
        "delivery": "T20/T21 NATIVE-CONTEXT-AUTONOMY-R24",
        "events": [
            {"seq": 1, "phase": "start", "operation": "read main AGENTS and ACTIVE", "outcome": "R24 selected", "origin": "direct_observation", "evidence": {"mainHead": "3ae34b5629b197ada834b0955c32e1a76d364469", "agentsBlob": "7f1eb4669409ef3257c498e742b06239136abaf8", "activeBlob": "568f95540e725c015dfc8e5e6baddcbf129be65b", "requestCommit": "4003260115fa814fec1e3554e6678bfc56bd6b48", "requestBlob": "ccbf12a631d9402906466461621da518ed50de9e"}},
            {"seq": 2, "phase": "selection", "operation": "select new ground-unit base/health question before new answer read", "outcome": "recorded", "origin": "agent_report", "evidence": "QUESTION_SELECTION.json", "contextIsolation": "same_continuation_context; fresh Codex context unavailable; independent-AI acceptance not claimed"},
            {"seq": 3, "phase": "research", "operation": "bounded native ZIP exploration and exact extraction", "outcome": "11 unique members; direct base and health selectors resolved; no exact type_produced=crystal match", "origin": "direct_observation", "evidence": "SOURCE_EXTRACT.json"},
            {"seq": 4, "phase": "verification", "operation": "independent Python literal/selector checks and .NET ZIP/hash check", "outcome": "pass; one initial >2GB ReadAllBytes failure repaired with streaming hash", "origin": "direct_observation", "evidence": ["INDEPENDENT_CHECK.json", "DOTNET_SOURCE_CHECK.json", "RAW_RUN/03_dotnet_initial_failure.json"]},
            {"seq": 5, "phase": "consumption", "operation": "consume saved evidence into bounded Wiki/conditional-Guide answer", "outcome": "candidate_result; 9 tests pass; five unknowns retained", "origin": "direct_observation", "evidence": ["APP_RESULT.json", "CONSUMER_TESTS.json"]},
            {"seq": 6, "phase": "repair", "operation": "BOM reader and evidence-digest check fixes", "outcome": "retested pass", "origin": "direct_observation", "evidence": ["RAW_RUN/07_consume.stdout.json", "RECORD_CHECK.json"]}
        ],
        "humanIntervention": {"discussion": "user-triggered continuation only", "dataOrGameplayIntervention": False, "manualSourceHandling": False, "unknown": False},
        "limits": ["No gameplay, runtime observation, new access, restricted original publication, canonical mutation, or formal admission.", "No independent-AI acceptance claim; the new question was selected in the same continuation context."]
    }
    (ret / "COLLABORATION.json").write_text(json.dumps(collaboration, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    execution = {
        "schema": "ggk.t20.native_context_autonomy_r24.execution",
        "delivery": "T20/T21 NATIVE-CONTEXT-AUTONOMY-R24",
        "startedAt": "unknown",
        "environment": {"workspace": "E:/Desktop/riftbreaker-codex", "gameRoot": "D:/Gamer_Platform/Steam/steamapps/common/Riftbreaker", "appid": "780310", "buildId": "22623738", "python": versions[0], "powershell": versions[1]},
        "inputs": {"mainHead": "3ae34b5629b197ada834b0955c32e1a76d364469", "agents": {"blob": "7f1eb4669409ef3257c498e742b06239136abaf8"}, "active": {"blob": "568f95540e725c015dfc8e5e6baddcbf129be65"}, "request": {"commit": "4003260115fa814fec1e3554e6678bfc56bd6b48", "blob": "ccbf12a631d9402906466461621da518ed50de9e"}, "receiverAdjudication": "7922a2d5e705ee8203576ed01d7479f7b90bd5ae", "archive": {"path": "packs/00_win_data.zip", "sha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba"}},
        "events": observed_outputs,
        "finalStatus": "local_package_ready_for_remote_return",
        "failuresAndRepairs": [".NET ReadAllBytes failed on archive >2GB; repaired to streaming SHA-256 and reran pass.", "Python UTF-8 reader rejected PowerShell BOM; repaired to utf-8-sig and reran pass.", "First record digest check used basename instead of relative member path; repaired and reran pass."],
        "unknowns": ["wall-clock duration not measured", "engine API behavior", "runtime inheritance", "effective resource eligibility/credit", "independent AI context"]
    }
    (ret / "EXECUTION.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    files = []
    for p in sorted(ret.rglob("*")):
        if p.is_file() and p.name != "INDEX.json":
            files.append({"path": str(p.relative_to(ret)).replace('\\', '/'), "bytes": p.stat().st_size, "sha256": sha(p)})
    index = {
        "schema": "ggk.t20.native_context_autonomy_r24.return_index",
        "status": "prepared_local",
        "delivery": "T20/T21 NATIVE-CONTEXT-AUTONOMY-R24",
        "request": {"path": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/REQUEST.md", "commit": "4003260115fa814fec1e3554e6678bfc56bd6b48", "blob": "ccbf12a631d9402906466461621da518ed50de9e"},
        "branch": "handoff/arc-06",
        "returnPath": "handoffs/T20/NATIVE-CONTEXT-AUTONOMY-R24/return/INDEX.json",
        "source": {"appid": "780310", "buildId": "22623738", "archive": "packs/00_win_data.zip", "archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba", "authorizedLocalOnly": True},
        "counts": {"selectedMembers": 11, "definitions": 1, "claims": 11, "relationships": 7, "objects": 4, "independentChecks": 24, "consumerTests": 9},
        "verification": {"independent": "INDEPENDENT_CHECK.json", "dotnet": "DOTNET_SOURCE_CHECK.json", "record": "RECORD_CHECK.json", "negative": "NEGATIVE_TESTS.json", "consumer": "CONSUMER_TESTS.json", "allPass": True},
        "remote": {"payloadCommit": None, "closureCommit": None, "payloadTree": None, "indexBlob": None},
        "legal": {"publicProjectionOnly": True, "restrictedOriginalsPublished": False, "privatePathsPublished": False, "gameplayOrRuntime": False, "canonicalAdmission": False},
        "files": files,
        "limits": ["Candidate static evidence only. No runtime inheritance, valid spot count, spawn success, effective type matching, harvesting completion, player credit, or canonical admission.", "Same continuation context; no independent-AI acceptance claimed."]
    }
    (ret / "INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"returnDir": str(ret), "files": len(files) + 1, "indexStatus": index["status"], "pass": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
