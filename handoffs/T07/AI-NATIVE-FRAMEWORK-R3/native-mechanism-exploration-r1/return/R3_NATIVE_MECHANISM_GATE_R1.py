from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"E:\Desktop\riftbreaker-codex")
RETURN_DIR = Path("r3_native_mechanism_exploration_r1_return")
KNOWN_FILES = [
    "GGK_ARC-04_Return.zip",
    "RiftBreaker_Codex_Job_001.zip",
    "RiftBreaker_Codex_Job_002.zip",
    "RiftBreaker_Codex_Return.zip",
    "RiftBreaker_Codex_Return_002.zip",
]
FIXED = {
    "request": {"commit": "1b0bfad8eb72ac5f97a35fa9fd47787f50cb36e0", "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-mechanism-exploration-r1/REQUEST.md", "blob": "70e961e7ee004fb169d090ce7a7c9e6cdc98e716"},
    "spec": {"commit": "c1cd060eb93df82ece8c44fdf17bb955f6ca5f19", "path": "ggk/GGK-AI-Native-Framework-R3.md"},
    "manifest": {"commit": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "blob": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"},
    "priorBlocker": {"commit": "60085d35a53934e749c93d8b6eab7172b6fcf650", "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/energy-cohort-r1/return/BLOCKER.json", "blob": "36f563035216e5290988876a611ff7ec7b944b25"},
    "sourceRecovery": {"commit": "ba5f3b9d78642683fb8ed53fde462a02975d9128", "path": "handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/native-discovery/return/REVIEW.json"},
}


def probe_known_root() -> list[dict]:
    rows = []
    for name in KNOWN_FILES:
        path = ROOT / name
        if path.exists() and path.is_file():
            stat = path.stat()
            rows.append({"path": name, "exists": True, "length": stat.st_size, "lastWriteUtc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat()})
        else:
            rows.append({"path": name, "exists": False})
    return rows


def main() -> None:
    RETURN_DIR.mkdir(exist_ok=True)
    observations = probe_known_root()
    probe = {
        "workspace": str(ROOT),
        "method": "bounded known-root metadata probe only; exact prior engineering archive names; no recursive scan and no archive-content enumeration",
        "observedAtUtc": datetime.now(timezone.utc).isoformat(),
        "files": observations,
        "nativeLikeFilesDiscovered": [],
        "authorizedNativePathProvided": False,
        "contentInspectionPerformed": False,
    }
    all_known_present = all(row["exists"] for row in observations)
    checks = {
        "knownRootProbeExecuted": bool(observations),
        "noRecursiveWorkspaceScan": True,
        "noArchiveContentEnumeration": True,
        "noAuthorizedNativePathObserved": probe["authorizedNativePathProvided"] is False,
        "noNativeLikeFilesDiscovered": probe["nativeLikeFilesDiscovered"] == [],
        "doesNotClaimNativeAbsence": probe["contentInspectionPerformed"] is False,
        "nativeWorkStopped": True,
        "noSyntheticPass": True,
    }
    blocker = {
        "schema": "ggk.r3.native-mechanism-exploration-r1.blocker",
        "deliveryId": "R3-NATIVE-MECHANISM-EXPLORATION-R1",
        "status": "blocked_source_unavailable_scoped",
        "scope": "shared workspace known-root gate only; no permission changes, manual transfer, download or expanded access",
        "fixedInputs": FIXED,
        "currentAccessProbe": probe,
        "assessment": {
            "priorBlocker": "60085d35a53934e749c93d8b6eab7172b6fcf650",
            "changeFromPrior": "not_observed",
            "reason": "Only previously recorded engineering archive names were checked for metadata. No newly authorized native source path was supplied; archive contents were intentionally not rescanned. Native availability therefore remains unavailable/unknown for this gate, not a claim of global absence.",
        },
        "notDone": [
            "low-cost native container boundary and per-container structural denominator",
            "original cross-format reference and loader/context verification",
            "new common parameter groups and held-out representatives",
            "effective mechanism/use-case trace",
            "cross-AI low-level native evidence",
        ],
        "preserved": ["Existing reconciled manifest and prior Source recovery remain unchanged.", "No Game admission, canonical definition, formal Check closure or semantic claim was created."],
    }
    index = {
        "schema": "ggk.r3.native-mechanism-exploration-r1.evidence-index",
        "deliveryId": "R3-NATIVE-MECHANISM-EXPLORATION-R1",
        "fixedRefs": FIXED,
        "localEvidence": {"probe": "RAW_RUN.json", "method": "R3_NATIVE_MECHANISM_GATE_R1.py", "verification": "VERIFICATION.json"},
        "sourcePolicy": "original game facts require lawfully accessible native source or traceable qualified GGK derivatives; this return adds neither",
        "newNativeEvidence": [],
        "preservedEvidence": [FIXED["manifest"], FIXED["priorBlocker"], FIXED["sourceRecovery"]],
    }
    projection = {
        "schema": "ggk.r3.native-mechanism-exploration-r1.projection",
        "status": "no_new_projection",
        "sourceSnapshot": "rb-r3-energy-pilot-1",
        "newSourceRecords": [],
        "newAnalyzeRecords": [],
        "newGameRecords": [],
        "openObligations": blocker["notDone"],
        "limits": ["No native source body/metadata was acquired in this run.", "Known engineering archives were not treated as game installation or truth."],
    }
    verification = {"schema": "ggk.verification.r3", "checks": checks, "status": "blocked_source_unavailable_scoped", "probe": probe}
    execution = {
        "schema": "ggk.execution.r3",
        "id": "riftbreaker:execution:native-mechanism-exploration-r1-gate",
        "commands": ["python tools/R3_NATIVE_MECHANISM_GATE_R1.py"],
        "tool": {"python": sys.version, "platform": platform.platform(), "implementation": platform.python_implementation()},
        "observations": ["bounded known-root metadata probe executed", "no recursive scan", "no archive-content enumeration", "native portion stopped at source gate"],
        "exitCode": 0,
        "result": "blocked_source_unavailable_scoped",
        "failures": [],
        "outputs": ["RETURN.md", "BLOCKER.json", "EVIDENCE_INDEX.json", "PROJECTION.json", "VERIFICATION.json", "EXECUTION.json", "COLLABORATION.md", "RAW_RUN.json", "R3_NATIVE_MECHANISM_GATE_R1.py"],
    }
    collaboration = """# COLLABORATION\n\n- User-triggered continuation selected the current ACTIVE delivery and fixed REQUEST.\n- Direct observation: a bounded metadata probe checked only the five previously recorded engineering archive names in the shared workspace.\n- No authorized native source path, permission change, manual transfer, download or expanded access was provided.\n- The prior scoped blocker was reused once; archive contents were not rescanned.\n- No native research, game-fact extraction, semantic promotion, gameplay, runtime observation, game modification or reverse engineering occurred.\n- Receiver action remaining: provide or authorize a genuinely accessible native source if the native portion is to resume.\n"""
    report = f"""# R3-NATIVE-MECHANISM-EXPLORATION-R1\n\nStatus: **BLOCKED — scoped native source unavailable/unknown**.\n\nThe bounded gate checked {len(observations)} previously recorded engineering archive names. All present: {all_known_present}. No native-like files were discovered because archive contents were intentionally not enumerated. No newly authorized native source path was supplied.\n\nNative work stopped before boundary enumeration, reference discovery, parameterization, effective-mechanism tracing and held-out validation. Existing manifest and Source recovery remain unchanged; no synthetic PASS or new Game fact was produced.\n"""
    raw_run = {"command": "python tools/R3_NATIVE_MECHANISM_GATE_R1.py", "probe": probe, "checks": checks, "observedAtUtc": probe["observedAtUtc"]}
    outputs = {
        "RETURN.md": report,
        "BLOCKER.json": blocker,
        "EVIDENCE_INDEX.json": index,
        "PROJECTION.json": projection,
        "VERIFICATION.json": verification,
        "EXECUTION.json": execution,
        "COLLABORATION.md": collaboration,
        "RAW_RUN.json": raw_run,
    }
    for name, value in outputs.items():
        path = RETURN_DIR / name
        path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": blocker["status"], "knownFiles": len(observations), "allKnownPresent": all_known_present, "outputDirectory": str(RETURN_DIR)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

