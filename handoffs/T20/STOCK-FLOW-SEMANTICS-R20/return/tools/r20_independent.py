import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


EXPECTED = {
    "entities/buildings/resources/bio_composter.ent": ({"energy", "biomass_plant", "water"}, {"flammable_gas"}, "4", "100"),
    "entities/buildings/resources/bio_condenser.ent": ({"mud_vein"}, {"sludge"}, "4", "200"),
    "entities/buildings/resources/gas_extractor.ent": ({"energy", "flammable_gas_vent"}, {"flammable_gas"}, "4", "300"),
    "entities/buildings/resources/gas_filtering_plant.ent": ({"sludge", "energy"}, {"flammable_gas"}, "4", "100"),
    "entities/buildings/energy/gas_powerplant.ent": ({"flammable_gas"}, {"energy"}, "9", "500"),
    "entities/buildings/energy/plant_biomass_powerplant.ent": ({"biomass_plant"}, {"energy"}, "9", "100"),
    "entities/buildings/main/communications_hub.ent": ({"energy"}, {"download"}, "2", None),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def end_brace(text, op):
    d = 0
    for i in range(op, len(text)):
        if text[i] == "{":
            d += 1
        elif text[i] == "}":
            d -= 1
            if d == 0:
                return i
    raise RuntimeError("unbalanced")


def block(text, token):
    m = re.search(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$", text)
    if not m:
        return None
    op = text.find("{", m.end())
    cl = end_brace(text, op)
    return text[op + 1:cl]


def field(text, key):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", text)
    return m.group(1) or m.group(2) if m else None


def child_names(text, group):
    g = block(text, group)
    if not g:
        return []
    rows = []
    for m in re.finditer(r"(?m)^[ \t]*GameplayResource[ \t\r]*$", g):
        op = g.find("{", m.end())
        cl = end_brace(g, op)
        rows.append(field(g[op + 1:cl], "resource"))
    return rows


def direct(text, key):
    depth = 0
    for line in text.splitlines():
        stripped = line.strip()
        if depth == 0:
            m = re.match(r"^" + re.escape(key) + r"\s+\"([^\"]+)\"", stripped)
            if m:
                return m.group(1)
        depth += line.count("{") - line.count("}")
    return None


def research_node_blocks(text):
    rows = []
    for m in re.finditer(r"(?m)^[ \t]*ResearchNode[ \t\r]*$", text):
        op = text.find("{", m.end())
        if op < 0:
            continue
        cl = end_brace(text, op)
        rows.append(text[op + 1:cl])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    evidence = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
    checks = []
    archive = root / "packs/00_win_data.zip"
    with zipfile.ZipFile(archive) as z:
        for member, (expected_in, expected_out, expected_priority, expected_max) in EXPECTED.items():
            text = z.read(member).decode("utf-8", "replace")
            conv = block(text, "ResourceConverterDesc")
            storage = block(text, "ResourceStorageDesc")
            actual_in, actual_out = set(child_names(conv, "in")), set(child_names(conv, "out"))
            priority = field(conv, "priority")
            storage_text = storage or ""
            max_value = field(storage_text, "max") if expected_max else None
            checks.append({"id": member + ":converter-storage", "pass": actual_in == expected_in and actual_out == expected_out and priority == expected_priority and (expected_max is None or max_value == expected_max), "actual": {"in": sorted(actual_in), "out": sorted(actual_out), "priority": priority, "first_max": max_value}, "expected": {"in": sorted(expected_in), "out": sorted(expected_out), "priority": expected_priority, "first_max": expected_max}})
        resource_energy = z.read("entities/resources/resource_energy.ent").decode("utf-8", "replace")
        biomass = z.read("entities/items/loot/resources/biomass_plant.ent").decode("utf-8", "replace")
        gas_volume = z.read("entities/resources/volume_resource_flammable_gas.ent").decode("utf-8", "replace")
        sludge_volume = z.read("entities/resources/volume_resource_sludge.ent").decode("utf-8", "replace")
        checks.extend([
            {"id": "resource-energy-component", "pass": field(block(resource_energy, "ResourceComponent"), "type_produced") == "energy" and field(block(resource_energy, "ResourceComponent"), "initial_amount") == "1"},
            {"id": "resource-biomass-item-component", "pass": field(block(biomass, "ResourceComponent"), "type_produced") == "biomass_plant" and field(block(biomass, "ResourceComponent"), "initial_amount") == "1"},
            {"id": "volume-gas-vent", "pass": field(block(gas_volume, "ResourceVolumeDesc"), "type") == "flammable_gas_vent" and field(block(gas_volume, "ResourceVolumeDesc"), "amount") == "99999" and field(block(gas_volume, "ResourceVolumeDesc"), "infinity") == "1"},
            {"id": "volume-sludge", "pass": field(block(sludge_volume, "ResourceVolumeDesc"), "type") == "sludge_vein" and field(block(sludge_volume, "ResourceVolumeDesc"), "amount") == "500" and field(block(sludge_volume, "ResourceVolumeDesc"), "infinity") == "1"},
        ])
        tree = z.read("scripts/research/research_tree.rt").decode("utf-8", "replace")
        for name, req in [("gui/menu/research/name/gas_energy_lvl2", "gui/menu/research/name/resource_handling_liquid_lvl2"), ("gui/menu/research/name/resource_handling_liquid_lvl3", "gui/menu/research/name/resource_handling_liquid_lvl2")]:
            hits = [n for n in research_node_blocks(tree) if direct(n, "research_name") == name]
            checks.append({"id": "research-node:" + name, "pass": bool(hits) and req in hits[0] and 'resource "download"' in hits[0]})
    checks.append({"id": "projection-assets", "pass": len(evidence.get("assets", [])) == 40 and len(evidence.get("projections", [])) == 40})
    result = {"schema": "ggk.t20.stock_flow_r20.independent_check", "method": "separate direct ZIP parser with literal structural oracles; no extractor import", "checks": checks, "pass": all(x.get("pass", False) for x in checks), "limits": ["static structural verification only", "no engine/runtime semantics", "literal oracle checks only selected scope"]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "checks": len(checks), "failed": [x["id"] for x in checks if not x.get("pass")]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
