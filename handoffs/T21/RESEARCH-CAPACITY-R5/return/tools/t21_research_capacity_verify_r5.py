#!/usr/bin/env python3
"""Independent second-read verifier for T21 RESEARCH-CAPACITY-R5."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


EXPECTED = {
    "scripts/research/research_tree.rt": "d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4",
    "lua/research/limit_increase.lua": "f8ab01888b8350d8786b9e1d0a3a3787d511fcb7173dc18358a1ae1771a0bf7c",
    "entities/research/building_limit_cap_increase.ent": "ca3f9a95cfa3c8cb204de7fea3064a6567e0fef46af6c9ef8f21f661ac42bc2a",
    "entities/research/alien_research.ent": "d4d6c36a36c814e89f803248e6a851ce1ce55e295fc0f962fd18c3cfde69809a",
}


def read(root: Path, entry: str) -> str:
    archive = "04_win_data.zip" if entry.startswith("scripts/") else "00_win_data.zip"
    with zipfile.ZipFile(root / "packs" / archive) as zf:
        data = zf.read(entry)
    actual = hashlib.sha256(data).hexdigest()
    if actual != EXPECTED[entry]:
        raise AssertionError(f"hash mismatch {entry}: {actual}")
    return data.decode("utf-8")


def blocks(lines: list[str], header: str) -> list[tuple[int, int, list[str]]]:
    result = []
    for start, line in enumerate(lines):
        if line.strip() != header:
            continue
        depth = 0
        for end in range(start, len(lines)):
            depth += lines[end].count("{") - lines[end].count("}")
            if end > start and depth == 0:
                result.append((start + 1, end + 1, lines[start : end + 1]))
                break
    return result


def primary_and_rows(node: list[str]) -> tuple[str | None, list[dict]]:
    depth = 0
    rows = []
    for i, line in enumerate(node):
        before = depth
        depth += line.count("{") - line.count("}")
        if m := re.search(r'^\s*research_name\s+"([^"]+)"', line):
            rows.append({"relative": i + 1, "name": m.group(1), "depth": before})
    if not rows:
        return None, []
    min_depth = min(x["depth"] for x in rows)
    return next(x["name"] for x in rows if x["depth"] == min_depth), rows


def nested(node: list[str], header: str, base: int) -> list[tuple[int, int, list[str]]]:
    return [(base + s - 1, base + e - 1, part) for s, e, part in blocks(node, header)]


def projection(start: int, end: int, node: list[str]) -> dict:
    primary, names = primary_and_rows(node)
    req = []
    for s, e, part in nested(node, "ResearchNodeRequirement", start):
        nm = re.search(r'research_name\s+"([^"]+)"', "\n".join(part))
        cat = re.search(r'research_category\s+"([^"]+)"', "\n".join(part))
        req.append({"line": s, "name": nm.group(1) if nm else None, "category": cat.group(1) if cat else None})
    scripts = []
    for s, e, part in nested(node, "ResearchScript", start):
        sn = re.search(r'script_name\s+"([^"]+)"', "\n".join(part))
        pairs = {}
        pending = {}
        for i, row in enumerate(part, s):
            if m := re.search(r'value\s+"([^"]+)"', row):
                pending["value"] = m.group(1)
            if m := re.search(r'key\s+"([^"]+)"', row):
                pending["key"] = m.group(1)
            if "key" in pending and "value" in pending:
                pairs[pending["key"]] = pending["value"]
                pending = {}
        scripts.append({"name": sn.group(1) if sn else None, "database": pairs})
    awards = [m.group(1) for s, e, part in nested(node, "ResearchAward", start) if (m := re.search(r'blueprint\s+"([^"]+)"', "\n".join(part)))]
    costs = []
    for s, e, part in nested(node, "ResearchCost", start):
        values = {}
        for key in ("amount", "resource", "count"):
            m = re.search(r'^\s*' + key + r'\s+"([^"]+)"', "\n".join(part), re.M)
            if m:
                values[key] = m.group(1)
        costs.append(values)
    return {"line": start, "end": end, "primary": primary, "names": names, "requirements": req, "scripts": scripts, "awards": awards, "costs": costs}


def result_check(ok: bool, name: str, detail: object) -> dict:
    return {"check": name, "ok": ok, "detail": detail}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--game-root", required=True, type=Path)
    args = p.parse_args()
    root = args.game_root
    tree = read(root, "scripts/research/research_tree.rt")
    cap = read(root, "lua/research/limit_increase.lua")
    read(root, "entities/research/building_limit_cap_increase.ent")
    read(root, "entities/research/alien_research.ent")
    nodes = [projection(s, e, part) for s, e, part in blocks(tree.splitlines(), "ResearchNode")]
    selected = [n for n in nodes if any(a.startswith("research/building_limit_cap_increase_") for a in n["awards"]) or (n["primary"] or "").startswith("gui/menu/research/name/environmental_shielding_") or n["primary"] == "gui/menu/research/name/alien_research"]
    capacity = [n for n in selected if any(a.startswith("research/building_limit_cap_increase_") for a in n["awards"])]
    checks = []
    checks.append(result_check(len(selected) == 17, "selected-node-count", len(selected)))
    checks.append(result_check(len(capacity) == 12, "capacity-node-count", len(capacity)))
    self_rows = [{"line": n["line"], "primary": n["primary"], "requirements": [r["name"] for r in n["requirements"]]} for n in selected if n["primary"] in [r["name"] for r in n["requirements"]]]
    checks.append(result_check(not self_rows, "primary-excluded-from-requirements", self_rows))
    cap_rows = []
    for n in capacity:
        refs = [s for s in n["scripts"] if s["name"] == "lua/research/limit_increase.lua"]
        cap_awards = [a for a in n["awards"] if a.startswith("research/building_limit_cap_increase_")]
        cap_rows.append({"node": n["primary"], "award": cap_awards, "refs": refs})
    checks.append(result_check(all(len(row["refs"]) == 1 for row in cap_rows), "one-limit-script-per-capacity-node", cap_rows))
    expected = {
        "research/building_limit_cap_increase_comms_hub": ("communications_hub", "1", 4),
        "research/building_limit_cap_increase_ammo_storage": ("ammo_storage", "2", 2),
        "research/building_limit_cap_increase_traps": ("traps", "25", 2),
        "research/building_limit_cap_increase_research_lab": ("laboratory", "1", 4),
    }
    observed = {}
    for row in cap_rows:
        award = row["award"][0]
        db = row["refs"][0]["database"]
        observed.setdefault(award, {"limit_names": set(), "increase_amounts": set(), "occurrences": 0})
        observed[award]["limit_names"].add(db.get("limit_name"))
        observed[award]["increase_amounts"].add(db.get("increase_amount"))
        observed[award]["occurrences"] += 1
    normalized = {k: {"limit_names": sorted(v["limit_names"]), "increase_amounts": sorted(v["increase_amounts"]), "occurrences": v["occurrences"]} for k, v in observed.items()}
    expected_norm = {k: {"limit_names": [v[0]], "increase_amounts": [v[1]], "occurrences": v[2]} for k, v in expected.items()}
    checks.append(result_check(normalized == expected_norm, "capacity-database-values", {"actual": normalized, "expected": expected_norm}))
    requested = {}
    for name in ("gui/menu/research/name/alien_research_lvl1", "gui/menu/research/name/basic_structures", "gui/menu/research/name/headquarters_lvl7"):
        matches = [n for n in nodes if n["primary"] == name]
        requested[name] = {"count": len(matches), "lines": [n["line"] for n in matches], "requirements": [n["requirements"] for n in matches]}
    checks.append(result_check(all(v["count"] == 1 for v in requested.values()), "requested-parent-contexts", requested))
    labs = [n for n in capacity if "research/building_limit_cap_increase_research_lab" in n["awards"]]
    lab_req = {n["primary"]: [r["name"] for r in n["requirements"]] for n in labs}
    checks.append(result_check(lab_req == {
        "gui/menu/research/name/alien_research_lvl3": ["gui/menu/research/name/alien_research_lvl2", "gui/menu/research/name/headquarters_lvl5"],
        "gui/menu/research/name/alien_research_lvl2": ["gui/menu/research/name/alien_research_lvl1", "gui/menu/research/name/headquarters_lvl4"],
        "gui/menu/research/name/alien_research_lvl5": ["gui/menu/research/name/alien_research_lvl4", "gui/menu/research/name/headquarters_lvl7"],
        "gui/menu/research/name/alien_research_lvl4": ["gui/menu/research/name/alien_research_lvl3", "gui/menu/research/name/headquarters_lvl6"],
    }, "lab-path-requirements", lab_req))
    checks.append(result_check('Assert( self.data:HasString("limit_name")' in cap, "limit-name-assertion", True))
    checks.append(result_check('self.limitIncrease = self.data:GetIntOrDefault( "increase_amount", 1 )' in cap, "limit-default-increase", True))
    checks.append(result_check('function limit_increase:IsReadyForResearch()' in cap and 'return true' in cap, "always-ready-source-branch", True))
    checks.append(result_check('BuildingService:IncreaseBuildingLimits( self.limitName, self.limitIncrease)' in cap, "building-service-delegation", True))
    checks.append(result_check(cap.index("OnResearchAcquired") < cap.index("BuildingService:IncreaseBuildingLimits"), "acquisition-before-delegation", True))
    checks.append(result_check("else" not in cap, "no-local-negative-branch-in-script", "negative/blocked readiness is external or absent from this script"))

    failures = [x for x in checks if not x["ok"]]
    out = {
        "delivery": "T21 RESEARCH-CAPACITY-R5",
        "method": "independent second read of original ZIP entries with independent block-depth parser; no runtime",
        "check_count": len(checks),
        "passed": len(checks) - len(failures),
        "failed": len(failures),
        "checks": checks,
        "status": "PASS" if not failures else "FAIL",
        "boundaries": ["BuildingService implementation and research scheduler are external", "no effective capacity gain or payment semantics claimed"],
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()

