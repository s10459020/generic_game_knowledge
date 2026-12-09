import argparse
import hashlib
import json
import shutil
from pathlib import Path

ARCHIVE = "packs/00_win_data.zip"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    root, work = Path(args.root), Path(args.work)
    (root / "RAW_RUN").mkdir(exist_ok=True)
    (root / "tools").mkdir(exist_ok=True)
    shutil.copy2(work / "QUESTION_SELECTION.json", root / "QUESTION_SELECTION.json")
    tools = ["r23_extract_compact.py", "r23_occurrence.ps1", "r23_dotnet_verify.ps1", "r23_build_package.py", "r23_verify.py", "r23_consume.py", "r23_finalize.py"]
    for name in tools:
        shutil.copy2(work / name, root / "tools" / name)
    raw = root / "RAW_RUN"
    independent = root / "INDEPENDENT_CHECK.json"
    consumer = root / "CONSUMER_TESTS.json"
    app = root / "APP_CONSUMPTION.json"
    source = root / "SOURCE_EXTRACT.json"
    dotnet = root / "DOTNET_SOURCE_CHECK.json"
    occurrence = root / "OCCURRENCE_CHECK.json"
    c = json.loads((root / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    c["verificationRefs"] = [
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/SOURCE_EXTRACT.json", "revision": "r23-final", "digest": sha(source)},
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/DOTNET_SOURCE_CHECK.json", "revision": "r23-final", "digest": sha(dotnet)},
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/OCCURRENCE_CHECK.json", "revision": "r23-final", "digest": sha(occurrence)},
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/INDEPENDENT_CHECK.json", "revision": "r23-final", "digest": sha(independent)},
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/CONSUMER_TESTS.json", "revision": "r23-final", "digest": sha(consumer)},
        {"location": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/return/APP_CONSUMPTION.json", "revision": "r23-final", "digest": sha(app)},
    ]
    write(root / "CONTRIBUTION.json", c)
    write(root / "TERRARIA_REUSE.json", {"schema": "ggk.t20.ktc_native_autonomy_r23.terraria_reuse", "status": "not_rerun", "basis": "R22 documented no existing Terraria binding and no actual environment change was observed in this continuation.", "action": "No new Terraria access, preflight or scan was attempted."})
    versions = {}
    for name, key in [("00_python_version.stdout.txt", "python"), ("00_pwsh_version.stdout.txt", "powershell")]:
        p = raw / name
        if p.exists(): versions[key] = p.read_text(encoding="utf-8").strip()
    write(root / "EXECUTION.json", {"schema": "ggk.t20.ktc_native_autonomy_r23.execution", "status": "completed", "delivery": "T20/T21 KTC-NATIVE-AUTONOMY-R23", "mainHead": "3a91e4903bed604976563625c3934d7fd7ad4f2b", "activeBlob": "8cd1d631bee8fdeaeff5d1b688cc69d09dd9e526", "requestCommit": "3da37b681a1ec376e432473dd112e0db9ea81d3c", "requestBlob": "fe9aa3e8fa75f874101b494b4653511e4657bcb5", "commands": ["python t20_r23_work/r23_extract_compact.py --game-root [authorized-local-game-root] --out t20_r23_work/SOURCE_EXTRACT_COMPACT.json", "pwsh -NoProfile -File t20_r23_work/r23_occurrence.ps1 -- exact research_tree member", "pwsh -NoProfile -File t20_r23_work/r23_dotnet_verify.ps1 -- selected 8 members", "python t20_r23_work/r23_build_package.py --compact ... --dotnet ... --occurrence ... --r22 ...", "python t20_r23_work/r23_verify.py --root t20_r23_return", "python t20_r23_work/r23_consume.py --contribution t20_r23_return/CONTRIBUTION.json", "python t20_r23_work/r23_finalize.py --root t20_r23_return --work t20_r23_work"], "tools": {"python": versions.get("python", "unknown"), "powershell": versions.get("powershell", "unknown"), "zipMethods": ["Python zipfile projection", "PowerShell .NET System.IO.Compression.ZipArchive"]}, "rawOutputs": {p.name: sha(p) for p in sorted(raw.glob("*")) if p.is_file()}, "outputFingerprints": {p.name: sha(p) for p in sorted(root.glob("*.json")) if p.name not in {"EXECUTION.json", "INDEX.json"}}, "manualExecution": False, "userIntervention": "No manual source handling or gameplay intervention; user only triggered continuation.", "failuresOrUnfinished": ["Same Codex continuation context; independent-AI acceptance not claimed.", "Effective collector mechanism remains unknown; no runtime test.", "No formal admission, canonical mutation, closure or release."]})
    write(root / "COLLABORATION.json", {"schema": "ggk.t20.ktc_native_autonomy_r23.collaboration", "contextIsolation": "not_established_same_continuation", "participants": ["user continuation trigger", "Codex native-source execution", "future receiver/admission review"], "events": [{"phase": "selection", "operation": "fixed new KTC question before new source read", "outcome": "crystal collector to drone to shared harvester script chain selected", "origin": "direct_observation"}, {"phase": "source", "operation": "Python projection plus independent PowerShell/.NET ZIP verification", "outcome": "8 selected members unique and hashes match", "origin": "direct_observation"}, {"phase": "repair", "operation": "R22 exact occurrence and participant reference closure", "outcome": "reference-only basic_structures object added without repeating 55 rows or changing R22 revision", "origin": "agent_report"}, {"phase": "consume", "operation": "saved candidate App result, wrong variant, missing evidence and dependency withdrawal", "outcome": "all bounded tests pass; effective semantics unknown", "origin": "direct_observation"}], "manualIntervention": False, "independentAI": "not_claimed", "remaining": ["Receiver admission", "effective runtime semantics", "fresh independent context"]})
    files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != "INDEX.json")
    index = {"schema": "ggk.t20.ktc_native_autonomy_r23.index", "status": "ready_for_remote_commit", "delivery": "T20/T21 KTC-NATIVE-AUTONOMY-R23", "fixed": {"request": {"path": "handoffs/T20/KTC-NATIVE-AUTONOMY-R23/REQUEST.md", "commit": "3da37b681a1ec376e432473dd112e0db9ea81d3c", "blob": "fe9aa3e8fa75f874101b494b4653511e4657bcb5"}, "mainHead": "3a91e4903bed604976563625c3934d7fd7ad4f2b", "agentsBlob": "7f1eb4669409ef3257c498e742b06239136abaf8", "activeBlob": "8cd1d631bee8fdeaeff5d1b688cc69d09dd9e526"}, "source": {"snapshot": {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}, "archive": ARCHIVE, "archiveSha256": "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba", "variant": ARCHIVE}, "artifacts": files, "artifactFingerprints": {rel: sha(root / rel) for rel in files}, "counts": {"newDefinitions": 3, "newCandidateClaims": 22, "newRelationships": 14, "newObjects": 8, "reusedR22RelationRows": 55, "selectedUniqueMembers": 8}, "qualification": "candidate_source_projection_only", "limits": ["No effective Game result", "No gameplay/runtime/reverse engineering", "No new access", "No canonical mutation/formal closure/release", "R22 old definitions and claims remain immutable fixed inputs"], "remote": {"branch": "handoff/arc-06", "payloadCommit": "pending-upload", "finalCommit": "pending-upload"}}
    write(root / "INDEX.json", index)
    print(json.dumps({"files": len(files), "independentSha256": sha(independent), "consumerSha256": sha(consumer), "sourceSha256": sha(source)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
