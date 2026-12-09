import argparse
import hashlib
import json
import shutil
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    raw = root / "RAW_RUN"
    tools = root / "tools"
    tools.mkdir(exist_ok=True)
    for name in ("r22_independent_review.py", "r22_build_package.py", "r22_consumer_tests.py", "r22_schema_check.py", "r22_finalize_package.py"):
        shutil.copy2(Path(__file__).parent / name, tools / name)

    independent = root / "INDEPENDENT_REVIEW.json"
    review = root / "CLAIM_REVIEW.json"
    schema = root / "R22_SCHEMA_CHECK.json"
    execution = root / "EXECUTION.json"
    ind_sha = sha(independent)
    review_sha = sha(review)
    schema_sha = sha(schema)

    contribution = json.loads((root / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    contribution["verificationRefs"] = [
        {"location": "handoffs/T20/DEFINITION-ADMISSION-R22/return/INDEPENDENT_REVIEW.json", "revision": "r22-final", "digest": ind_sha},
        {"location": "handoffs/T20/DEFINITION-ADMISSION-R22/return/CLAIM_REVIEW.json", "revision": "r22-final", "digest": review_sha},
        {"location": "handoffs/T20/DEFINITION-ADMISSION-R22/return/R22_SCHEMA_CHECK.json", "revision": "r22-final", "digest": schema_sha},
    ]
    contribution["executionRecordRef"] = {"location": "handoffs/T20/DEFINITION-ADMISSION-R22/return/EXECUTION.json", "revision": "r22-final"}
    write(root / "CONTRIBUTION.json", contribution)

    cdoc = contribution["changes"]["analyze"]["analyze.claim"]
    def matching(token):
        ids = []
        for c in cdoc:
            a = c.get("content", {}).get("assertion", {}).get("content", {})
            if a.get("attributes", {}).get("targetToken") == token or a.get("semanticId", "").endswith(":" + token):
                ids.append(c["id"])
        return sorted(ids)
    gas = matching("buildings/resources/gas_extractor_lvl_3")
    water = matching("buildings/resources/water_filtering_plant_lvl_3")
    wiki = json.loads((root / "WIKI_RESULT.json").read_text(encoding="utf-8"))
    wiki["answer"] = {
        "supported": bool(gas and water),
        "scope": "literal source declarations only",
        "gas_extractor_lvl_3": {"claimIds": gas, "supported": bool(gas)},
        "water_filtering_plant_lvl_3": {"claimIds": water, "supported": bool(water)},
    }
    wiki["usedRefs"] = gas + water + ["r22-local-independent-review"]
    write(root / "WIKI_RESULT.json", wiki)

    terraria = json.loads((root / "T13_TERRARIA_PREFLIGHT.json").read_text(encoding="utf-8"))
    terraria["command"] = "Get-ChildItem -Force | Where-Object { $_.Name -match 'terraria' } | Select-Object Name,FullName | ConvertTo-Json -Compress"
    terraria["rawOutput"] = {"path": "RAW_RUN/05_terraria_preflight.stdout.json", "sha256": sha(raw / "05_terraria_preflight.stdout.json")}
    write(root / "T13_TERRARIA_PREFLIGHT.json", terraria)

    tool_versions = {}
    for name, key in (("00_python_version.stdout.txt", "python"), ("00_pwsh_version.stdout.txt", "powershell")):
        p = raw / name
        if p.exists():
            tool_versions[key] = p.read_text(encoding="utf-8").strip()
    execution_doc = {
        "schema": "ggk.t20.definition_admission_r22.execution",
        "status": "completed",
        "commands": [
            "Get-ChildItem -Force | Where-Object { $_.Name -match 'terraria' } | ConvertTo-Json -Compress",
            "python t20_r22_work/r22_independent_review.py --game-root [authorized-local-game-root] --candidate t20_r22_work/R35_CANDIDATE_SUMMARY.json --source-evidence t20_r22_work/SOURCE_EVIDENCE_R21.json --out t20_r22_return/INDEPENDENT_REVIEW.json",
            "python t20_r22_work/r22_build_package.py --summary t20_r22_work/R35_CANDIDATE_SUMMARY.json --review t20_r22_return/INDEPENDENT_REVIEW.json --out t20_r22_return",
            "python t20_r22_work/r22_consumer_tests.py --contribution t20_r22_return/CONTRIBUTION.json --out t20_r22_return",
            "python t20_r22_work/r22_schema_check.py --root t20_r22_return",
            "python t20_r22_work/r22_finalize_package.py --root t20_r22_return",
        ],
        "tools": {"python": tool_versions.get("python", "unknown"), "powershell": tool_versions.get("powershell", "unknown"), "parser": "direct zipfile + brace-bounded native text parser", "source": "authorized local 00 archive only"},
        "rawOutputs": {p.name: sha(p) for p in sorted(raw.glob("*")) if p.is_file()},
        "outputFingerprints": {p.name: sha(p) for p in sorted(root.glob("*.json")) if p.name not in {"EXECUTION.json", "INDEX.json"}},
        "failuresOrUnfinished": ["Exact archive occurrence/unique-member identity remains unresolved", "No effective Game admission", "Optional Terraria preflight unavailable"],
        "manualExecution": False,
    }
    write(execution, execution_doc)

    all_files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != "INDEX.json")
    fingerprints = {rel: sha(root / rel) for rel in all_files}
    index = json.loads((root / "INDEX.json").read_text(encoding="utf-8"))
    index.update({"status": "ready_for_remote_commit", "pendingFinalization": False, "files": all_files, "artifactFingerprints": fingerprints, "remote": {"branch": "handoff/arc-06", "commit": "pending-upload-readback"}})
    index["artifacts"] = all_files
    write(root / "INDEX.json", index)
    print(json.dumps({"status": "finalized-local", "files": len(all_files), "independentReviewSha256": ind_sha, "claimReviewSha256": review_sha, "schemaSha256": schema_sha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
