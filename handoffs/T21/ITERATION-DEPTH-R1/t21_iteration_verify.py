from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile


GAME = Path(r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker")
ROOT = Path(__file__).resolve().parent
RETURN = ROOT / "t21_return_r1"


def read_native(archive: str, member: str) -> tuple[bytes, list[str]]:
    with ZipFile(GAME / "packs" / archive) as z:
        raw = z.read(member)
    return raw, raw.decode("utf-8", "replace").splitlines()


def must(pattern: str, text: str, label: str):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise AssertionError(label)
    return match.group(0)


def scoped_block(text: str, key: str) -> str:
    start = text.find(key)
    if start < 0:
        raise AssertionError(key)
    opening = text.find("{", start)
    depth = 0
    for i in range(opening, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    raise AssertionError(f"unclosed {key}")


def direct_research_check():
    raw, lines = read_native("00_win_data.zip", "scripts/research/research_tree.rt")
    text = raw.decode("utf-8", "replace")
    target_line = next(i for i, line in enumerate(lines) if 'research_name "gui/menu/research/name/basic_energy_production"' in line)
    node_line = max(i for i in range(target_line + 1) if lines[i].strip() == "ResearchNode")
    depth = 0
    opened = False
    end_line = None
    for i in range(node_line, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        opened = opened or "{" in lines[i]
        if opened and depth == 0:
            end_line = i
            break
    assert end_line is not None
    basic_energy = "\n".join(lines[node_line : end_line + 1])
    # Direct identity and its requirement are separately checked in the same native node context.
    must(r'research_name\s+"gui/menu/research/name/basic_energy_production"', basic_energy, "basic energy direct identity")
    must(r'requirements\s*\{[\s\S]*?research_name\s+"gui/menu/research/name/buildings_handling"', basic_energy, "basic energy requirement")
    must(r'blueprint\s+"buildings/energy/solar_panels"', basic_energy, "solar award")
    return {
        "archive": "00_win_data.zip",
        "member": "scripts/research/research_tree.rt",
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "checks": ["direct node identity", "nested requirement", "solar award"],
    }


def main() -> int:
    summary = json.loads((RETURN / "SUMMARY.json").read_text(encoding="utf-8"))
    research = json.loads((RETURN / "RESEARCH_CORRECTED_01.json").read_text(encoding="utf-8"))["rows"]
    relationships = json.loads((RETURN / "RELATIONSHIPS_CORRECTED.json").read_text(encoding="utf-8"))["rows"]
    source = json.loads((RETURN / "SOURCE_EVIDENCE.json").read_text(encoding="utf-8"))
    guide = json.loads((RETURN / "GUIDE_COMPARISON.json").read_text(encoding="utf-8"))

    assert summary["research_rows"] == len(research) == 45
    assert summary["before_after_scopes"] == 9
    assert len(relationships) > 0
    assert len(source["native_buildings"]) == 6
    assert len(guide["alternatives"]) == 4
    assert all(not any(req["research_name"] == row["research_name"] for req in row["requirements"]) for row in research)

    checks = []
    specimens = [
        ("00_win_data.zip", "entities/buildings/energy/solar_panels.ent", [r'carbonium\s+"30"', r'building_time\s+2\.5', r'resource\s+"energy"', r'value\s+"20"', r'require\s+"headquarters"']),
        ("00_win_data.zip", "entities/buildings/energy/wind_turbine.ent", [r'carbonium\s+"40"', r'building_time\s+10', r'value\s+"12"']),
        ("00_win_data.zip", "entities/buildings/energy/carbonium_powerplant.ent", [r'carbonium\s+"50"', r'resource_requirement\s+"carbon_vein"', r'resource\s+"carbon_vein"\s+\n\s+value\s+"1"', r'resource\s+"energy"\s+\n\s+value\s+"60"']),
        ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent", [r'carbonium\s+"100"', r'steel\s+"20"', r'resource\s+"biomass_plant"\s+\n\s+value\s+"1"', r'resource\s+"energy"\s+\n\s+value\s+"100"']),
        ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", [r'carbonium\s+"50"', r'resource_requirement\s+"carbon_vein"', r'resource\s+"energy"\s+\n\s+value\s+"20"', r'resource\s+"carbonium"\s+\n\s+value\s+"1"']),
        ("00_win_data.zip", "entities/buildings/energy/energy_connector.ent", [r'carbonium\s+"5"', r'distribution_radius\s+"5"']),
    ]
    for archive, member, patterns in specimens:
        raw, _ = read_native(archive, member)
        text = raw.decode("utf-8", "replace")
        for pattern in patterns:
            must(pattern, text, f"{archive}:{member}:{pattern}")
        checks.append({"archive": archive, "member": member, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "patterns": len(patterns)})

    # Required prior-family raw checks: weapon_stats and crafting_table are read directly,
    # independently of T20 return projections.
    raw, _ = read_native("00_win_data.zip", "scripts/blueprint_tables/weapon_stats.dat")
    text = raw.decode("utf-8", "replace")
    sniper = scoped_block(text, "items/weapons/sniper_rifle_item")
    must(r'stat_type\s+"DAMAGE_VALUE"', sniper, "sniper damage stat")
    must(r'stat_type\s+"FIRE_RATE"', sniper, "sniper fire stat")
    must(r'default_value\s+"0\.8"', sniper, "sniper fire default")
    checks.append({"archive": "00_win_data.zip", "member": "scripts/blueprint_tables/weapon_stats.dat", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "patterns": 3})

    raw, _ = read_native("00_win_data.zip", "scripts/blueprint_tables/crafting_table.dat")
    text = raw.decode("utf-8", "replace")
    blaster = scoped_block(text, "items/weapons/blaster_item")
    must(r'count\s+"200\.000"\s*\n\s*resource\s+"carbonium"', blaster, "blaster carbonium crafting cost")
    must(r'count\s+"50\.000"\s*\n\s*resource\s+"steel"', blaster, "blaster steel crafting cost")
    checks.append({"archive": "00_win_data.zip", "member": "scripts/blueprint_tables/crafting_table.dat", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "patterns": 2})

    checks.append(direct_research_check())
    output = {
        "status": "verified",
        "method": "independent direct native ZIP reads plus output invariant checks",
        "research_rows": len(research),
        "relationship_rows": len(relationships),
        "source_buildings": len(source["native_buildings"]),
        "guide_options": len(guide["alternatives"]),
        "independent_native_checks": checks,
        "self_prerequisite_rows_after": 0,
    }
    rendered = json.dumps(output, ensure_ascii=False, sort_keys=True) + "\n"
    (RETURN / "VERIFY.stdout.json").write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

