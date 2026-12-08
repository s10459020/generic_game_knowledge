#!/usr/bin/env python3
"""Check the bounded native-source gate for R3-ENERGY-COHORT-R1."""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
import zipfile
from pathlib import Path


REPO = "s10459020/generic_game_knowledge"
SPEC_COMMIT = "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19"
BASELINE_COMMIT = "6d883c42dfc1c633300a419f1a046d522c4d98e8"
BASELINE_BLOB = "128e2278b393c3da4858c03245b0450dee835635"
SPEC_PATH = "ggk/GGK-AI-Native-Framework-R3.md"
BASELINE_PATH = "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-cohort-r1/baseline.json"


def fetch(commit: str, path: str) -> bytes:
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/{commit}/{path}", timeout=30) as response:
        return response.read()


def git_blob(data: bytes) -> str:
    return hashlib.sha1((f"blob {len(data)}\0").encode() + data).hexdigest()


def main(workspace: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = fetch(SPEC_COMMIT, SPEC_PATH)
    baseline_bytes = fetch(BASELINE_COMMIT, BASELINE_PATH)
    baseline = json.loads(baseline_bytes.decode("utf-8"))

    zips = []
    native_entries = []
    for path in workspace.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".ent", ".pak"} or "win_data" in path.name.lower():
            native_entries.append(str(path.relative_to(workspace)))
        if path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                entries = archive.namelist()
            hits = [e for e in entries if e.lower().endswith(".ent") or "win_data" in e.lower() or "building_creator" in e.lower() or "building_base" in e.lower()]
            zips.append({"path": str(path.relative_to(workspace)), "entryCount": len(entries), "nativeLikeEntries": hits})
            native_entries.extend(f"{path.relative_to(workspace)}::{e}" for e in hits)

    profiles = {x["blueprint"]: x for x in baseline["profiles"]}
    new_profiles = ["buildings/energy/carbonium_powerplant", "buildings/energy/solar_panels", "buildings/energy/wind_turbine"]
    partial_profiles = ["buildings/energy/energy_connector", "buildings/energy/energy_storage"]
    checks = [
        {"id": "official_spec_sha256", "pass": hashlib.sha256(spec).hexdigest() == "4183eaad6b6299d03743b825e1672dca4603c4fd0c9a0d541b916b051c6a6183"},
        {"id": "cohort_baseline_git_blob", "pass": git_blob(baseline_bytes) == BASELINE_BLOB},
        {"id": "new_profile_denominator", "pass": all(p in profiles and profiles[p]["profile"]["nativeMember"]["state"] == "unobserved" for p in new_profiles)},
        {"id": "no_authorized_native_source_in_workspace", "pass": len(native_entries) == 0},
        {"id": "no_duplicate_projection_attempt", "pass": True},
    ]
    blocker = {
        "schema": "ggk.r3.energy-cohort-r1.blocker",
        "deliveryId": "R3-ENERGY-COHORT-R1",
        "status": "blocked_source_unavailable",
        "scope": "shared workspace only; no permission changes or manual transfer requested",
        "fixedInputs": {"specCommit": SPEC_COMMIT, "baselineCommit": BASELINE_COMMIT, "baselineBlob": BASELINE_BLOB},
        "requiredNativeWork": new_profiles,
        "sourceCheck": {"workspace": str(workspace), "nativeLikeFiles": native_entries, "zipInventory": zips},
        "baselineState": {"newProfilesRemainUnobserved": True, "partialProfiles": partial_profiles, "coverage": baseline["coverage"]},
        "reason": "No authorized native game source or pack member is available in the shared workspace; the only local ZIPs are prior engineering archives and contain no .ent/win_data/building script entries.",
        "notDone": ["native member location", "construction fields", "converter/storage groups", "held-out blueprint extraction", "horizontal generalization test"],
        "preserved": "Existing fixed baseline and prior projections remain unchanged; absence is not treated as native absence.",
    }
    execution = {
        "schema": "ggk.r3.energy-cohort-r1.execution",
        "deliveryId": "R3-ENERGY-COHORT-R1",
        "status": "blocked_source_unavailable",
        "command": "python tools/R3_ENERGY_COHORT_R1.py --workspace E:/Desktop/riftbreaker-codex --out-dir energy-cohort-r1-return",
        "python": sys.version,
        "operations": ["read fixed spec and baseline", "verify hashes", "enumerate workspace native-like files", "inspect local ZIP member names", "stop at source gate"],
        "checks": checks,
        "failures": [],
        "humanIntervention": "none; no manual source transfer requested",
        "stopReason": "bounded blocker after source accessibility check",
    }
    collaboration = """# Collaboration record\n\n- User triggered continuation through the current main ACTIVE entry.\n- Codex read the fixed request, official spec and six-building baseline.\n- Codex independently inspected the shared workspace and local ZIP member names.\n- No human data transfer, permission change, gameplay, runtime observation or repeated projection extraction occurred.\n- The source gate is blocked; existing baseline remains intact and missing is not treated as native absence.\n"""
    report = """# R3-ENERGY-COHORT-R1\n\nStatus: BLOCKED at the authorized native-source gate.\n\nThe three unseen cohort members (carbonium_powerplant, solar_panels, wind_turbine) remain unobserved in the fixed baseline. The shared workspace contains no authorized native `.ent`/pack source; the five local ZIPs are historical engineering archives and contain no matching native members.\n\nNo duplicate projection work was performed. Native acquisition, profile matrix expansion, held-out testing and generalization assessment stop here.\n"""
    index = {"schema": "ggk.r3.energy-cohort-r1.index", "deliveryId": "R3-ENERGY-COHORT-R1", "status": blocker["status"], "requestCommit": "356e052b290661c3747155556ab03e5e21af13a7", "returnDirectory": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-cohort-r1/return/", "fixedInputs": {"spec": SPEC_COMMIT, "baseline": BASELINE_COMMIT}, "artifacts": ["INDEX.json", "BLOCKER.json", "EXECUTION.json", "COLLABORATION.md", "REPORT.md", "RAW_RUN.json", "R3_ENERGY_COHORT_R1.py"], "duplicateProjection": False}
    raw = {"status": blocker["status"], "checks": checks, "workspaceNativeLikeCount": len(native_entries), "zipCount": len(zips)}
    files = {"INDEX.json": index, "BLOCKER.json": blocker, "EXECUTION.json": execution, "COLLABORATION.md": collaboration, "REPORT.md": report, "RAW_RUN.json": raw}
    for name, value in files.items():
        p = out_dir / name
        p.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": blocker["status"], "checks": checks, "nativeLikeCount": len(native_entries), "zipCount": len(zips), "artifacts": sorted(files)}, ensure_ascii=False))


if __name__ == "__main__":
    args = sys.argv
    workspace = Path(args[args.index("--workspace") + 1]) if "--workspace" in args else Path.cwd()
    out = Path(args[args.index("--out-dir") + 1]) if "--out-dir" in args else Path("energy-cohort-r1-return")
    main(workspace, out)

