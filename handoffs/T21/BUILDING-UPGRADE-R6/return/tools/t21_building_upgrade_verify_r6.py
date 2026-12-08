#!/usr/bin/env python3
"""Independent static checks for T21 BUILDING-UPGRADE-R6."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


HQ = ["headquarters"] + [f"headquarters_lvl_{i}" for i in range(2, 8)]


def read(root: Path, archive: str, entry: str) -> str:
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        return zf.read(entry).decode("utf-8")


def value(text: str, key: str) -> str | None:
    m = re.search(r'^\s*' + re.escape(key) + r'\s+"?([^"\s}]+)"?', text, re.M)
    return m.group(1) if m else None


def blocks(lines: list[str], header: str) -> list[str]:
    out = []
    for start, row in enumerate(lines):
        if row.strip() != header:
            continue
        depth = 0
        for end in range(start, len(lines)):
            depth += lines[end].count("{") - lines[end].count("}")
            if end > start and depth == 0:
                out.append("\n".join(lines[start : end + 1]))
                break
    return out


def primary(node: str) -> str | None:
    lines = node.splitlines()
    depth = 0
    rows = []
    for line in lines:
        before = depth
        depth += line.count("{") - line.count("}")
        if m := re.search(r'^\s*research_name\s+"([^"]+)"', line):
            rows.append((before, m.group(1)))
    return min(rows)[1] if rows else None


def check(ok: bool, name: str, detail: object) -> dict:
    return {"check": name, "ok": ok, "detail": detail}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True, type=Path)
    args = p.parse_args()
    root = args.game_root
    checks = []
    entities = {}
    for archive in ("00_win_data.zip", "02_win_data.zip"):
        for level, name in enumerate(HQ, 1):
            entry = f"entities/buildings/main/{name}.ent"
            text = read(root, archive, entry)
            entities[(archive, level)] = text
            checks.append(check(value(text, "name") == f"buildings/main/{name}", f"identity:{archive}:{level}", value(text, "name")))
    for archive in ("00_win_data.zip", "02_win_data.zip"):
        upgrades = [value(entities[(archive, level)], "upgrade") for level in range(1, 7)]
        expected = [f"buildings/main/headquarters_lvl_{level}" for level in range(2, 8)]
        checks.append(check(upgrades == expected, f"upgrade-chain:{archive}", {"actual": upgrades, "expected": expected}))
        checks.append(check(value(entities[(archive, 7)], "upgrade") is None, f"upgrade-terminal:{archive}", value(entities[(archive, 7)], "upgrade")))
    for level in range(1, 8):
        a, b = entities[("00_win_data.zip", level)], entities[("02_win_data.zip", level)]
        fields = ["name", "base_blueprint", "upgrade", "building_time", "carbonium", "steel", "max_health"]
        comparisons = {}
        for field in fields:
            # cost/health fields can occur in nested blocks; compare the first
            # source occurrence, with upgrade/base/name being unique.
            comparisons[field] = (value(a, field), value(b, field))
        checks.append(check(all(x == y for x, y in comparisons.values()), f"archive-fields-agree:{level}", comparisons))

    hq = read(root, "00_win_data.zip", "lua/buildings/main/headquarters.lua")
    base = read(root, "00_win_data.zip", "lua/buildings/building_base.lua")
    creator = read(root, "00_win_data.zip", "lua/buildings/building_creator.lua")
    checks.append(check(all(token in hq for token in ["function headquarters:OnBuildingEnd()", "BuildingService:GetBuildingLevel", "PlayerService:SetEnergyLvl", "BuildingService:CreateRadarComponent"]), "hq-completion-consumer", True))
    checks.append(check("GetUpgrading" not in hq and "IncreaseBuildingLimits" not in hq, "hq-no-local-upgrade-trigger", True))
    checks.append(check(all(token in creator for token in ["evt:GetUpgrading()", "self.upgrading =", "effects/buildings_and_machines/building_upgrade", "upgrade_timer", "self.upgrading = false"]), "creator-upgrade-branch", True))
    checks.append(check("RecreateComponentFromBlueprintRequest" in creator, "creator-component-recreate-request", True))
    checks.append(check(all(token in base for token in ["BuildingBuildEndEvent", "function building_base:_OnBuildingEnd()", "self:OnBuildingEnd()", "BuildingModifiedEvent"]), "base-event-boundary", True))
    checks.append(check("BuildingService:IncreaseBuildingLimits" not in creator and "BuildingService:IncreaseBuildingLimits" not in base, "no-capacity-call-in-upgrade-consumers", True))

    tree = read(root, "04_win_data.zip", "scripts/research/research_tree.rt")
    nodes = [n for n in blocks(tree.splitlines(), "ResearchNode") if primary(n) in {
        "gui/menu/research/name/alien_research", "gui/menu/research/name/alien_research_lvl1", "gui/menu/research/name/alien_research_lvl2", "gui/menu/research/name/alien_research_lvl3", "gui/menu/research/name/alien_research_lvl4", "gui/menu/research/name/alien_research_lvl5", "gui/menu/research/name/headquarters_lvl3", "gui/menu/research/name/headquarters_lvl4", "gui/menu/research/name/headquarters_lvl5", "gui/menu/research/name/headquarters_lvl6", "gui/menu/research/name/headquarters_lvl7"}]
    by_name = {primary(n): n for n in nodes}
    checks.append(check(len(nodes) == 11, "research-context-node-count", len(nodes)))
    gate_expected = {
        "gui/menu/research/name/alien_research": "buildings/main/headquarters_lvl_3",
        "gui/menu/research/name/headquarters_lvl4": "buildings/main/headquarters_lvl_3",
        "gui/menu/research/name/headquarters_lvl5": "buildings/main/headquarters_lvl_4",
        "gui/menu/research/name/headquarters_lvl6": "buildings/main/headquarters_lvl_5",
        "gui/menu/research/name/headquarters_lvl7": "buildings/main/headquarters_lvl_6",
    }
    gate_actual = {}
    for name, node in by_name.items():
        if "building_exists.lua" in node:
            gate_actual[name] = value(node.split("building_exists.lua", 1)[1], "value")
    checks.append(check(gate_actual == gate_expected, "building-exists-gates", {"actual": gate_actual, "expected": gate_expected}))
    alien5 = by_name.get("gui/menu/research/name/alien_research_lvl5", "")
    checks.append(check('research_name "gui/menu/research/name/headquarters_lvl7"' in alien5 and "building_exists.lua" not in alien5, "alien5-hq7-research-vs-physical-gate", True))
    checks.append(check(all(value(node, "research_name") is not None for node in nodes), "research-primary-present", True))
    checks.append(check(all(primary(n) not in re.findall(r'ResearchNodeRequirement[\s\S]*?research_name\s+"([^"]+)"', n) for n in nodes), "research-primary-not-requirement", True))

    failures = [x for x in checks if not x["ok"]]
    result = {
        "delivery": "T21 BUILDING-UPGRADE-R6",
        "method": "independent second read of original 00/02 entity entries, 04 research tree and 00 scripts; no runtime",
        "check_count": len(checks),
        "passed": len(checks) - len(failures),
        "failed": len(failures),
        "checks": checks,
        "status": "PASS" if not failures else "FAIL",
        "boundary": "upgrade trigger/payment/blueprint replacement and BuildingService effects remain external",
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()

