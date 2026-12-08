#!/usr/bin/env python3
"""Consumer query for the persisted T21 R2 native projection."""
from __future__ import annotations
import argparse
import json
from pathlib import Path


def field(row: dict, key: str) -> str | None:
    return row.get("fields", {}).get(key, {}).get("native_token")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--observations", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.observations.read_text(encoding="utf-8"))
    resources = []
    for row in data["resources"]:
        resources.append({
            "id": row["id"],
            "type_produced": field(row, "type_produced"),
            "initial_amount": field(row, "initial_amount"),
            "item_bp": field(row, "item_bp"),
            "script": field(row, "script"),
            "definition_locator": row["locator"],
        })
    spawners = []
    for row in data["spawners"]:
        spawners.append({
            "id": row["id"],
            "target": field(row, "blueprint"),
            "amount_on_single_spawn": field(row, "amount_on_single_spawn"),
            "max_spawn": field(row, "max_spawn"),
            "time_to_spawn": field(row, "time_to_spawn"),
            "spawn_type": field(row, "spawn_type"),
            "can_spawn_when_visible": field(row, "can_spawn_when_visible"),
            "base_blueprint": field(row, "base_blueprint"),
            "definition_locator": row["locator"],
        })
    result = {
        "schema": "ggk.t21.mechanism-iteration-r2.consumer-query",
        "status": "consumed_persisted_native_projection",
        "query": {
            "resource_question": "For each selected resource item, are identity, native initial amount, item blueprint and shared acquisition script co-located?",
            "spawner_question": "For each selected spawner, what exact static fields and exact target name are exposed, and does the source or base path expose a runtime trigger?",
        },
        "resource_rows": resources,
        "spawner_rows": spawners,
        "new_condition_checks": {
            "resource_giver_check_fitting_branch": {
                "evidence": "resource_giver.lua:85-89",
                "result": "source exposes check_fitting default 1 and an explicit zero bypass; selected item declarations do not set it",
                "runtime_status": "unknown",
            },
            "spawner_difficulty_replacement": {
                "evidence": "spawner.lua:15-25",
                "result": "hard/alpha and brutal/ultra conditional replacement calls are source-visible",
                "runtime_status": "unknown",
            },
            "egg_hatch_boundary": {
                "evidence": "egg_plutrodon.ent:123-128; egg.lua:41-43",
                "result": "egg target/time declaration and HatchedEvent destroy request are source-visible",
                "runtime_status": "event generation and engine hatch effect unknown",
            },
        },
        "guide_result": {
            "question": "Given an exact source-defined item/spawner declaration and a stated valid input/event condition, what static identity/action path is established?",
            "positive": [
                "Resource item -> ResourceComponent identity/amount -> resource_giver.lua AddResources -> PlayerService:AddResourceAmount call is statically connected.",
                "Spawner -> exact UnitsSpawnerDesc target/count/timing/config fields -> engine UnitsSpawnerComponent boundary is statically connected.",
            ],
            "negative": [
                "A different target name is not accepted as an exact configured target.",
                "A spawner with no selected direct generic script does not prove a generic Lua spawn call.",
            ],
            "unknown": [
                "event scheduling, time units, recipient resolution at runtime, cap semantics, spawn success and cumulative state",
            ],
        },
        "consumer_evidence": "This file was produced by reading SOURCE_OBSERVATIONS.json, not by rereading native archives.",
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "resource_rows": len(resources), "spawner_rows": len(spawners), "guide_positive": len(result["guide_result"]["positive"])}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

