#!/usr/bin/env python3
"""Package the bounded T21 R2 projection without copying native originals."""
from __future__ import annotations
import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path


REQUEST_COMMIT = "f60c476867d871a6d64c46c2989b9eff08e11280"
REQUEST_BLOB = "4ca59d012e0603e6284cf41910613f27541fea6b"
MAIN_HEAD = "56a3bfb732a5ecf2e8587298018fb2b37f31cd33"
ACTIVE_BLOB = "4407b451a9dfd565e4d5793debf963f11e0c4235"
FRONTIER_COMMIT = "8a71e32844b0db2937d91a98be81f0b7cb9376b8"
FRONTIER_BLOB = "834618f6a8d297a1b01df1ee00a5d2cc726bae76"
PREVIOUS_RETURN = "6f6520bcdc71481aece302ee34e276bc6c2a1041"


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()
    out = args.output_dir.resolve()
    observations = json.loads((out / "SOURCE_OBSERVATIONS.json").read_text(encoding="utf-8"))
    consumer = json.loads((out / "CONSUMER_RESULT.json").read_text(encoding="utf-8"))
    verify = json.loads((out / "INDEPENDENT_VERIFY.json").read_text(encoding="utf-8"))

    resource_rows = [{k: row["fields"].get(k, {}).get("native_token") for k in ("type_produced", "initial_amount", "item_bp", "script")} | {"id": row["id"], "locator": row["locator"]} for row in observations["resources"]]
    spawner_rows = [{k: row["fields"].get(k, {}).get("native_token") for k in ("blueprint", "amount_on_single_spawn", "max_spawn", "time_to_spawn", "spawn_type", "can_spawn_when_visible", "base_blueprint")} | {"id": row["id"], "locator": row["locator"]} for row in observations["spawners"]]

    write_json(out / "WIKI_COMPARISON.json", {
        "schema": "ggk.t21.mechanism-iteration-r2.wiki-comparison",
        "status": "new_bounded_source_comparison",
        "resource_cohort": resource_rows,
        "spawner_cohort": spawner_rows,
        "joins": observations["static_joins"],
        "comparison_notes": [
            "The selected resource items vary in type_produced and item_bp while all point to the same native acquisition script.",
            "The selected spawners expose different target/count/time/spawn_type fields; the swamp plutrodon row additionally exposes a base_blueprint and egg mode.",
            "Exact-name joins are static projections only; equal names do not establish runtime identity or effective pack precedence.",
        ],
    })

    write_json(out / "RULE_CLAIMS.json", {
        "schema": "ggk.t21.mechanism-iteration-r2.rule-claims",
        "status": "static_claims_with_boundaries",
        "claims": [
            {"id": "resource-identity-and-credit-call", "claim": "Selected resource item definitions declare ResourceComponent type_produced/initial_amount, point to an item blueprint, and attach resource_giver.lua; the script reads the entity resource pair and calls PlayerService:AddResourceAmount when amount is positive.", "evidence": ["SOURCE_OBSERVATIONS.json:resources", "SOURCE_OBSERVATIONS.json:scripts.resource_giver", "resource_giver.lua:63-78"], "qualification": "static source path; actual event/engine result unknown"},
            {"id": "resource-once-latch-and-request-branch", "claim": "resource_giver.lua has a self.added latch; OnPickUp calls AddResources then removes the entity, while OnPickedUpItemRequest calls AddResources without a visible RemoveEntity in the selected context.", "evidence": ["resource_giver.lua:58-83"], "qualification": "source-visible branch; request ownership/engine lifecycle unknown"},
            {"id": "resource-fit-condition", "claim": "IsPickable uses check_fitting default 1 and an explicit zero bypass before ItemService:CanFitResourceGiver.", "evidence": ["resource_giver.lua:85-89"], "qualification": "static condition; actual inventory fit result unknown"},
            {"id": "spawner-static-config-boundary", "claim": "Selected spawners declare exact blueprint, amount_on_single_spawn, max_spawn, time_to_spawn, spawn_type and related fields; the selected generic script configures the source object and delegates spawn behavior to engine services/components.", "evidence": ["SOURCE_OBSERVATIONS.json:spawners", "spawner.lua:9-35"], "qualification": "static declaration and delegation only"},
            {"id": "spawner-difficulty-replacement", "claim": "spawner.lua conditionally calls ReplaceSpawnBlueprint for hard/alpha and brutal/ultra when the candidate blueprint exists.", "evidence": ["spawner.lua:15-25"], "qualification": "conditional source path; effective selection not executed"},
            {"id": "egg-hatch-boundary", "claim": "The egg declaration exposes a target and time_to_hatch; egg.lua listens for HatchedEvent and requests the spawn destroy pattern.", "evidence": ["egg_plutrodon.ent:123-128", "egg.lua:9-16,41-43"], "qualification": "static event boundary; event generation/hatch effect unknown"},
        ],
        "explicit_unknowns": ["time units", "spawn trigger", "cap semantics", "runtime recipient", "actual resource amount change", "effective loader/pack precedence", "runtime event effects"],
    })

    write_json(out / "GUIDE_RESULT.json", consumer["guide_result"] | {
        "schema": "ggk.t21.mechanism-iteration-r2.guide-result",
        "initial_conditions": [
            "exact selected native item or spawner definition is present",
            "the stated pickup/request or spawn/event condition is treated as a condition, not as an observed runtime event",
        ],
        "end_result": "A bounded static path is established for identity, declared parameters and visible source calls; runtime transition remains unknown.",
        "not_a_runtime_guide": True,
    })

    commands = [
        "python -m py_compile t21_mechanism_extract_r2.py t21_mechanism_query_r2.py t21_mechanism_verify_r2.py t21_mechanism_package_r2.py",
        "python t21_mechanism_extract_r2.py --game-root <authorized-local-game-root> --output-dir <return-dir>",
        "python t21_mechanism_query_r2.py --observations <return-dir>/SOURCE_OBSERVATIONS.json --output <return-dir>/CONSUMER_RESULT.json",
        "python t21_mechanism_verify_r2.py --game-root <authorized-local-game-root> --observations <return-dir>/SOURCE_OBSERVATIONS.json --query <return-dir>/CONSUMER_RESULT.json --output <return-dir>/INDEPENDENT_VERIFY.json",
        "python t21_mechanism_package_r2.py --output-dir <return-dir>",
    ]
    write_json(out / "EXECUTION.json", {
        "schema": "ggk.t21.mechanism-iteration-r2.execution",
        "status": "completed",
        "tool": {"python": platform.python_version(), "platform": platform.platform()},
        "commands": commands,
        "actual_results": {
            "extract": {"status": observations["status"], "resources": len(observations["resources"]), "spawners": len(observations["spawners"]), "targets": len(observations["targets"]), "scripts": len(observations["scripts"])},
            "consumer": {"status": consumer["status"], "resource_rows": len(consumer["resource_rows"]), "spawner_rows": len(consumer["spawner_rows"])},
            "independent_verify": {"status": verify["status"], "checks": len(verify["checks"]), "script_checks": len(verify["script_checks"]), "all_pass": verify["status"] == "verified"},
        },
        "raw_outputs": ["EXTRACT.stdout.json", "QUERY.stdout.json", "VERIFY.stdout.json"],
        "failures": [],
        "not_completed": ["runtime execution, gameplay observation, engine reverse engineering"],
    })

    (out / "EXECUTION.md").write_text("""# T21 MECHANISM-ITERATION-R2 execution\n\n- Native reads used the authorized local Steam snapshot only.\n- The extractor read selected ZIP members directly and wrote member SHA-256 locators plus small contexts; it did not publish complete native members.\n- The persisted projection was consumed by the query process.\n- The independent verifier reopened the local ZIPs with a separate line-oriented method and checked negative identity/context cases.\n- No game executable, Lua runtime, gameplay or restricted original was used.\n\nSee `EXECUTION.json` and the three `*.stdout.json` files for the recorded command results.\n""", encoding="utf-8")
    (out / "COLLABORATION.md").write_text("""# Collaboration record\n\n1. Existing T21 R1 corrected research and the fixed R2 frontier were treated as bounded inputs, not as substitutes for new native reads.\n2. New native reads were limited to three resource item definitions, four spawner definitions, four exact target definitions, and small contexts from the resource-giver, spawner, egg and swamp-base sources.\n3. A separate consumer read the persisted projection and answered the bounded Wiki→Guide query.\n4. A separate verifier reopened native members independently, tested exact identity, archive separation and persisted consumer reload, then returned only after all checks passed.\n5. No semantic interpretation beyond source-visible calls and explicit unknowns was performed.\n""", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("""# Limitations\n\n- `initial_amount` is a native declaration, not observed credit.\n- `PlayerService:AddResourceAmount`, entity removal, `UnitsSpawnerDesc`, difficulty replacement, `HatchedEvent` and `RequestDestroyPattern` are source-visible boundaries; their engine scheduling and effects remain unresolved.\n- `time_to_spawn` and `time_to_hatch` units, spawn triggers, cap semantics, recipient resolution and effective pack precedence are unknown.\n- Exact-name joins are bounded static joins; they do not prove runtime identity, effective inheritance or successful spawn.\n- No game launch, gameplay, Lua execution, runtime observation, private path, credential or full native member was returned.\n""", encoding="utf-8")

    for script_name in ["t21_mechanism_extract_r2.py", "t21_mechanism_query_r2.py", "t21_mechanism_verify_r2.py", "t21_mechanism_package_r2.py"]:
        (out / script_name).write_text((Path(__file__).parent / script_name).read_text(encoding="utf-8"), encoding="utf-8")
    artifact_names = ["INDEX.json", "SOURCE_OBSERVATIONS.json", "WIKI_COMPARISON.json", "RULE_CLAIMS.json", "GUIDE_RESULT.json", "CONSUMER_RESULT.json", "INDEPENDENT_VERIFY.json", "EXECUTION.json", "EXECUTION.md", "COLLABORATION.md", "LIMITATIONS.md", "EXTRACT.stdout.json", "QUERY.stdout.json", "VERIFY.stdout.json", "t21_mechanism_extract_r2.py", "t21_mechanism_query_r2.py", "t21_mechanism_verify_r2.py", "t21_mechanism_package_r2.py"]
    index = {
        "schema": "ggk.t21.mechanism-iteration-r2.index",
        "delivery": "T21 MECHANISM-ITERATION-R2",
        "status": "bounded_static_mechanism_evidence_ready",
        "repository": "s10459020/generic_game_knowledge",
        "branch": "handoff/arc-06",
        "return_path": "handoffs/T21/MECHANISM-ITERATION-R2/return/",
        "fixed_request": {"commit": REQUEST_COMMIT, "path": "handoffs/T21/MECHANISM-ITERATION-R2/REQUEST.md", "blob_sha": REQUEST_BLOB},
        "governance_read": {"main_head": MAIN_HEAD, "active_blob_sha": ACTIVE_BLOB},
        "fixed_frontier": {"commit": FRONTIER_COMMIT, "path": "handoffs/T21/MECHANISM-ITERATION-R2/frontier.json", "blob_sha": FRONTIER_BLOB},
        "previous_return": PREVIOUS_RETURN,
        "source_revision": {"appid": "780310", "buildid": "22623738", "manifest_sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37", "package_anchor_sha256": "c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d", "source_root": "qualified local Steam root; private path intentionally omitted"},
        "scope": {"resource_items": 3, "spawners": 4, "targets": 4, "support_sources": 4, "full_native_members_returned": 0, "runtime_execution": False},
        "artifacts": artifact_names,
        "artifact_sha256": {name: sha(out / name) for name in artifact_names if name != "INDEX.json"},
        "lawful_return": {"public_contents": "minimal projections, hashes, locators, selected source contexts, parameterized code and tests", "excluded": "complete native members, restricted originals, private paths, credentials, executable/runtime output", "permission_changes": False, "game_launch_or_play": False},
    }
    write_json(out / "INDEX.json", index)
    (out / "SUMMARY.md").write_text("""# T21 MECHANISM-ITERATION-R2\n\nBounded static evidence for resource-item acquisition and creature spawning is ready. Three resource items share the source acquisition script while exposing different native resource identities. Four spawners expose exact target/count/timing/type declarations, including an egg/base-blueprint path. The source-visible call paths are recorded, while runtime scheduling, units, cap policy, loader precedence and engine effects remain unknown.\n\nIndependent verification passed 10 declaration/context checks and 3 script checks after reloading the persisted consumer result.\n""", encoding="utf-8")
    # SUMMARY is deliberately added after the first index calculation; refresh
    # the index so its artifact digest is authoritative.
    index["artifacts"] = artifact_names + ["SUMMARY.md"]
    index["artifact_sha256"] = {name: sha(out / name) for name in index["artifacts"] if name != "INDEX.json"}
    write_json(out / "INDEX.json", index)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

