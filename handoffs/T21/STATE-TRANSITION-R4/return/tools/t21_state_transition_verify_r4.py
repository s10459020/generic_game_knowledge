#!/usr/bin/env python3
"""Independent static verifier for the bounded T21 R4 projection.

This reads the native entries again and derives checks independently of the
extractor output.  It never executes the game or Lua and prints only compact
verification evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


EXPECTED = {
    "entities/research/shielding.ent": "24bc5c67f6cec0452ca1c17552208181c09534ca0b6daa4300f98f41d1441c45",
    "entities/research/building_limit_cap_increase.ent": "ca3f9a95cfa3c8cb204de7fea3064a6567e0fef46af6c9ef8f21f661ac42bc2a",
    "entities/research/alien_research.ent": "d4d6c36a36c814e89f803248e6a851ce1ce55e295fc0f962fd18c3cfde69809a",
    "lua/research/shielding.lua": "220d02e25e95293780c38d4b697241d70c694eacb74c5928fa6ddb2aba5f985b",
    "lua/items/misc/shielding.lua": "bef43813cf68818506054044a4f761cb3faf9c2eb2a2be628d1be3c1e2d1fb43",
    "lua/research/add_item.lua": "3a1f5a58e2539b2ff088ec2282c6e605fe5bc9bdf75d8b0e4efbc7cfe8ed841f",
    "lua/research/requirements/building_exists.lua": "7377e74c2bb5bbd48a78a9c5b0a77e805ee335acdfbcae9f9a26b9b2dd05f4df",
    "scripts/research/research_tree.rt": "d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4",
}


def blocks(lines: list[str], header: str) -> list[tuple[int, int, str]]:
    result = []
    for start, row in enumerate(lines):
        if row.strip() != header:
            continue
        depth = 0
        for pos in range(start, len(lines)):
            depth += lines[pos].count("{") - lines[pos].count("}")
            if pos > start and depth == 0:
                result.append((start + 1, pos + 1, "\n".join(lines[start : pos + 1])))
                break
    return result


def read(root: Path, archive: str, entry: str) -> tuple[bytes, str]:
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        data = zf.read(entry)
    return data, hashlib.sha256(data).hexdigest()


def check(ok: bool, label: str, detail: object) -> dict:
    return {"check": label, "ok": ok, "detail": detail}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True, type=Path)
    args = p.parse_args()
    root = args.game_root
    checks = []
    loaded = {}
    for entry in EXPECTED:
        archive = "04_win_data.zip" if entry.startswith("scripts/") else "00_win_data.zip"
        data, digest = read(root, archive, entry)
        loaded[entry] = data.decode("utf-8")
        checks.append(check(digest == EXPECTED[entry], f"sha256:{entry}", {"actual": digest, "expected": EXPECTED[entry]}))

    entity_expectations = {
        "entities/research/shielding.ent": [
            "research/environment_shielding_acid", "research/environment_shielding_heat",
            "research/environment_shielding_radiation", "research/environment_shielding_sun",
        ],
        "entities/research/building_limit_cap_increase.ent": [
            "research/building_limit_cap_increase_armory", "research/building_limit_cap_increase_comms_hub",
            "research/building_limit_cap_increase_research_lab", "research/building_limit_cap_increase_ammo_storage",
            "research/building_limit_cap_increase_traps",
        ],
        "entities/research/alien_research.ent": ["research/alien_research"],
    }
    for entry, expected_names in entity_expectations.items():
        got = [x for x in re.findall(r'^\s*name\s+"([^"]+)"', loaded[entry], re.M) if x.startswith("research/")]
        checks.append(check(got == expected_names, f"entity-names:{entry}", {"actual": got, "expected": expected_names}))
    shielding = loaded["entities/research/shielding.ent"]
    checks.append(check(shielding.count('script  "lua/items/misc/shielding.lua"') == 4, "shielding-entity-script-links", shielding.count('script  "lua/items/misc/shielding.lua"')))
    checks.append(check('damage_type     string:"acid_rain"' in shielding and 'damage_type     string:"heat"' in shielding and 'damage_type     string:"radiation"' in shielding and 'damage_type     string:"sunburn"' in shielding, "shielding-damage-type-data", True))

    tree_lines = loaded["scripts/research/research_tree.rt"].splitlines()
    tree_nodes = blocks(tree_lines, "ResearchNode")
    selected = []
    for start, end, body in tree_nodes:
        names = [(m.group(1), len(m.group(0)) - len(m.group(0).lstrip())) for m in re.finditer(r'^\s*research_name\s+"([^"]+)"', body, re.M)]
        awards = re.findall(r'^\s*blueprint\s+"([^"]+)"', body, re.M)
        primary = min(names, key=lambda x: x[1])[0] if names else None
        if primary and (primary.startswith("gui/menu/research/name/environmental_shielding_") or primary == "gui/menu/research/name/alien_research" or any(a.startswith("research/building_limit_cap_increase_") for a in awards)):
            selected.append((start, end, primary, awards, body))
    shielding_nodes = [x for x in selected if x[2].startswith("gui/menu/research/name/environmental_shielding_")]
    mapping = {"heat": "heat", "sun": "sunburn", "acid": "acid_rain", "radiation": "radiation"}
    for suffix, damage_type in mapping.items():
        node = next((x for x in shielding_nodes if x[2].endswith("_" + suffix)), None)
        ok = node is not None and f'blueprint "research/environment_shielding_{suffix}"' in node[4] and 'script_name "lua/research/shielding.lua"' in node[4] and f'value "{damage_type}"' in node[4]
        checks.append(check(ok, f"research-shielding-node:{suffix}", {"line": node[0] if node else None, "damage_type": damage_type}))
    alien = next((x for x in selected if x[2] == "gui/menu/research/name/alien_research"), None)
    alien_ok = alien is not None and all(token in alien[4] for token in [
        'script_name "lua/research/requirements/building_exists.lua"',
        'script_name "lua/research/add_item.lua"',
        'value "buildings/main/headquarters_lvl_3"',
        'value "items/interactive/scanner_item"',
        'blueprint "buildings/main/laboratory"',
        'blueprint "items/interactive/scanner_item"',
    ])
    checks.append(check(alien_ok, "research-alien-node-context", {"line": alien[0] if alien else None}))
    counts = {}
    for _, _, _, awards, _ in selected:
        for award in awards:
            if award.startswith("research/building_limit_cap_increase_"):
                counts[award] = counts.get(award, 0) + 1
    expected_counts = {
        "research/building_limit_cap_increase_comms_hub": 4,
        "research/building_limit_cap_increase_ammo_storage": 2,
        "research/building_limit_cap_increase_traps": 2,
        "research/building_limit_cap_increase_research_lab": 4,
    }
    checks.append(check(counts == expected_counts, "building-limit-award-occurrences", {"actual": counts, "expected": expected_counts}))

    research_script = loaded["lua/research/shielding.lua"]
    item_script = loaded["lua/items/misc/shielding.lua"]
    for label, text in (("research", research_script), ("item", item_script)):
        required = ["EnvironmentService:SetResistance", "FindService:FindEntitiesByType", "StartBuildingEvent", "PlayerControlledEntityChangeEvent", "ShieldEntityCreatedEvent", "RegisterHandler"]
        checks.append(check(all(token in text for token in required), f"{label}-shielding-state-operations", required))
        function_name = "function research_shielding:SetResistance" if label == "research" else "function shielding:SetResistance"
        target_name = "function research_shielding:OnResearchAcquired" if label == "research" else "function shielding:OnShieldingAcquired"
        checks.append(check(text.index(function_name) < text.index(target_name), f"{label}-delegation-order", True))
    checks.append(check('self.data:GetIntOrDefault("is_acquired", 0 ) == 1' in research_script, "research-acquisition-gate", True))
    checks.append(check('self.resistance_factors[self.damage_type] or 0.0' in research_script, "research-fallback-factor", True))
    checks.append(check('self.resistance_factor = self.data:GetFloatOrDefault("resistance_factor", 0)' in item_script, "item-default-factor", True))

    failures = [x for x in checks if not x["ok"]]
    result = {
        "delivery": "T21 STATE-TRANSITION-R4",
        "method": "independent second read of original ZIP entries; regex/block checks; no game or Lua runtime",
        "check_count": len(checks),
        "passed": len(checks) - len(failures),
        "failed": len(failures),
        "checks": checks,
        "status": "PASS" if not failures else "FAIL",
        "world_state_boundary": "EnvironmentService application and event reachability remain external/unknown",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()

