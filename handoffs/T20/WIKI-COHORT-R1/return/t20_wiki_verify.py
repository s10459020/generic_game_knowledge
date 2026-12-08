#!/usr/bin/env python3
"""Independent verification for the T20 WIKI-COHORT-R1 projection."""
from __future__ import annotations
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("game_root")
    ap.add_argument("return_dir")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    root = Path(args.game_root).resolve()
    ret = Path(args.return_dir).resolve()
    idx = json.loads((ret / "INDEX.json").read_text(encoding="utf-8"))
    occ = json.loads((ret / "WEAPON_OCCURRENCES.json").read_text(encoding="utf-8"))["occurrences"]
    tables = json.loads((ret / "TABLE_OBSERVATIONS.json").read_text(encoding="utf-8"))
    research = json.loads((ret / "RESEARCH_REFERENCES.json").read_text(encoding="utf-8"))["references"]
    assert len(occ) == 54
    assert len({x["path_identifier"] for x in occ}) == 49
    assert sum(x["definition_count"] for x in occ) == idx["coverage"]["definition_blocks"]
    assert len(research) == idx["coverage"]["research_hits"]
    assert len(tables["table_observations"]["weapon_stats"]) == 3
    assert len(tables["table_observations"]["crafting_table"]) == 3
    assert len(tables["table_observations"]["weapon_charge_factors"]) == 2
    assert len(tables["table_observations"]["weapon_mods"]) == 1
    archives = {x["archive"] for x in occ}
    # Independent source reads: do not compare a result to itself; read native
    # ZIP bytes and locate independently selected representative declarations.
    checks = []
    for archive, member, needle in [
        ("packs/00_win_data.zip", "entities/items/weapons/blaster.ent", 'name "items/weapons/blaster"'),
        ("packs/03_win_data.zip", "entities/items/weapons/sniper_rifle.ent", 'burst_rate_factor\t\t\t\t"0.3"'),
        ("packs/00_win_data.zip", "scripts/blueprint_tables/weapon_mods.dat", 'stat_type "AMMO_COST"'),
    ]:
        with zipfile.ZipFile(root / archive) as zf:
            raw = zf.read(member)
        text = raw.decode("utf-8", "replace")
        assert needle in text, (archive, member, needle)
        checks.append({"archive": archive, "member": member, "bytes": len(raw), "sha256": sha(raw), "needle": needle})
    assert any(x["path_identifier"].endswith("debug") or x["path_identifier"].split("/")[-1].startswith("debug_") for x in occ)
    assert any(x["archive"] == "packs/02_win_data.zip" for x in occ)
    rendered = json.dumps({"status": "verified", "weapon_occurrences": len(occ), "weapon_identifiers": len({x["path_identifier"] for x in occ}), "definition_blocks": idx["coverage"]["definition_blocks"], "research_hits": len(research), "independent_native_checks": checks}, ensure_ascii=False, sort_keys=True) + "\n"
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

