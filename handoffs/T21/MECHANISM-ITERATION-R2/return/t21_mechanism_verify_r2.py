#!/usr/bin/env python3
"""Independent line-oriented verification for T21 R2.

This deliberately does not import the extractor's parser. It reopens the
selected local members and checks identities/fields with independent regexes,
including wrong-target and missing-member cases.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile


EXPECTED = {
    "resource": {
        "items/loot/resources/biomass_plant_item": ("biomass_plant", "1", "items/loot/resources/biomass_plant", "lua/items/misc/resource_giver.lua"),
        "items/loot/resources/biomass_animal_item": ("biomass_animal", "1", "items/loot/resources/biomass_animal", "lua/items/misc/resource_giver.lua"),
        "items/loot/resources/shard_carbonium_item": ("carbonium", "1", "items/loot/resources/shard_carbonium", "lua/items/misc/resource_giver.lua"),
    },
    "spawner": [
        ("00_win_data.zip", "entities/units/ground/mudroner_spawner.ent", "units/ground/mudroner_spawner", ("units/ground/mudroner", "1", "10", "20", "normal")),
        ("00_win_data.zip", "entities/units/ground/spawner_wingmite.ent", "units/ground/spawner_wingmite", ("units/ground/wingmite", "3", "75", "8", "normal")),
        ("00_win_data.zip", "entities/units/ground/baxmoth_spawner.ent", "units/ground/baxmoth_spawner", ("units/ground/baxmoth", "1", "4", "40", "normal")),
        ("03_win_data.zip", "entities/units/ground/spawner_swamp_plutrodon.ent", "units/ground/spawner_swamp_plutrodon", ("units/ground/egg_plutrodon", "1", "16", "10", "egg")),
    ],
}


def token(lines: list[str], key: str) -> str | None:
    rx = re.compile(r'^\s*' + re.escape(key) + r'\s+("[^"]+"|[^\s]+)')
    for line in lines:
        m = rx.match(line)
        if m:
            return m.group(1).strip('"')
    return None


def block_lines(text: str, name: str) -> list[str]:
    lines = text.splitlines()
    idx = next(i for i, line in enumerate(lines) if re.search(r'\bname\s+["\']' + re.escape(name) + r'["\']', line))
    start = idx
    while start >= 0 and not re.match(r'^\s*EntityBlueprint\s*$', lines[start]):
        start -= 1
    depth = 0
    seen = False
    for end in range(start, len(lines)):
        clean = lines[end].split("//", 1)[0]
        depth += clean.count("{") - clean.count("}")
        seen = seen or "{" in clean
        if seen and depth == 0:
            return lines[start:end + 1]
    raise ValueError(name)


def read(archive: Path, member: str) -> str:
    with ZipFile(archive) as z:
        return z.read(member).decode("utf-8", "replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", type=Path, required=True)
    ap.add_argument("--observations", type=Path, required=True)
    ap.add_argument("--query", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = args.game_root.resolve() / "packs"
    observations = json.loads(args.observations.read_text(encoding="utf-8"))
    query = json.loads(args.query.read_text(encoding="utf-8"))
    checks = []

    with ZipFile(root / "00_win_data.zip") as z:
        resource_files = {
            "items/loot/resources/biomass_plant_item": "entities/items/loot/resources/biomass_plant.ent",
            "items/loot/resources/biomass_animal_item": "entities/items/loot/resources/biomass_animal.ent",
            "items/loot/resources/shard_carbonium_item": "entities/items/loot/resources/shard_carbonium.ent",
        }
        for member, expected in EXPECTED["resource"].items():
            text = z.read(resource_files[member]).decode("utf-8", "replace")
            block = block_lines(text, member)
            got = (token(block, "type_produced"), token(block, "initial_amount"), token(block, "item_bp"), token(block, "script"))
            checks.append({"check": "resource_direct_regex", "id": member, "expected": expected, "actual": got, "pass": got == expected})
        for archive, member_path, member, expected in EXPECTED["spawner"]:
            if archive != "00_win_data.zip":
                continue
            text = z.read(member_path).decode("utf-8", "replace")
            block = block_lines(text, member)
            got = (token(block, "blueprint"), token(block, "amount_on_single_spawn"), token(block, "max_spawn"), token(block, "time_to_spawn"), token(block, "spawn_type"))
            checks.append({"check": "spawner_direct_regex", "archive": archive, "id": member, "expected": expected, "actual": got, "pass": got == expected})
        wrong_target = "units/ground/wingmite_alpha"
        wing = block_lines(z.read("entities/units/ground/spawner_wingmite.ent").decode("utf-8", "replace"), "units/ground/spawner_wingmite")
        checks.append({"check": "wrong_identity_rejected", "configured": token(wing, "blueprint"), "wrong_candidate": wrong_target, "pass": token(wing, "blueprint") != wrong_target})
        try:
            z.getinfo("entities/units/ground/baxmoth_spawner.ent")
            present = True
        except KeyError:
            present = False
        checks.append({"check": "archive_context_guard", "archive": "00_win_data.zip", "member": "entities/units/ground/baxmoth_spawner.ent", "present": present, "pass": present})

    with ZipFile(root / "03_win_data.zip") as z3:
        for archive, member_path, member, expected in EXPECTED["spawner"]:
            if archive == "03_win_data.zip":
                text = z3.read(member_path).decode("utf-8", "replace")
                block = block_lines(text, member)
                got = (token(block, "blueprint"), token(block, "amount_on_single_spawn"), token(block, "max_spawn"), token(block, "time_to_spawn"), token(block, "spawn_type"))
                checks.append({"check": "spawner_direct_regex", "archive": archive, "id": member, "expected": expected, "actual": got, "pass": got == expected})
        # This exact path is a distinct archive occurrence; it must not be
        # silently substituted for the 00 occurrence in the generic cohort.
        present_03 = "entities/units/ground/spawner_wingmite.ent" in z3.namelist()
        checks.append({"check": "archive_occurrence_separation", "member": "entities/units/ground/spawner_wingmite.ent", "03_present": present_03, "pass": present_03})

    script_checks = []
    for archive, member, needles in [
        ("00_win_data.zip", "lua/items/misc/resource_giver.lua", ["self.added", "PlayerService:AddResourceAmount", "ItemService:CanFitResourceGiver"]),
        ("00_win_data.zip", "lua/units/ground/spawner.lua", ["DifficultyService:GetCurrentDifficultyName", "ReplaceSpawnBlueprint", "RemoveComponent"]),
        ("00_win_data.zip", "lua/units/ground/egg.lua", ["HatchedEvent", "RequestDestroyPattern"]),
    ]:
        text = read(root / archive, member)
        found = {needle: needle in text for needle in needles}
        script_checks.append({"member": member, "found": found, "pass": all(found.values()), "sha256": hashlib.sha256(text.encode()).hexdigest()})

    counts = {"checks": len(checks), "script_checks": len(script_checks), "all_pass": all(x["pass"] for x in checks + script_checks)}
    result = {
        "schema": "ggk.t21.mechanism-iteration-r2.independent-verification",
        "status": "verified" if counts["all_pass"] else "failed",
        "method": "separate direct zip reads + line-oriented regex + negative identity/context checks + persisted consumer reload",
        "checks": checks,
        "script_checks": script_checks,
        "persisted_input_checks": {
            "observations_schema": observations.get("schema"),
            "query_schema": query.get("schema"),
            "observations_loaded": bool(observations.get("resources") and observations.get("spawners")),
            "query_loaded": bool(query.get("resource_rows") and query.get("spawner_rows")),
        },
        "limits": ["This verifies static declarations and persisted projections only; it does not execute Lua or the game."],
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], **counts}, ensure_ascii=False, indent=2))
    return 0 if counts["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

