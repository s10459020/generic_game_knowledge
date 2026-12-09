import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def end(text, op):
    depth = 0
    quote = False
    escape = False
    for i in range(op, len(text)):
        ch = text[i]
        if quote:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                quote = False
        elif ch == '"':
            quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced")


def blocks(text, token):
    for m in re.finditer(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$", text):
        op = text.find("{", m.end())
        if op >= 0:
            cl = end(text, op)
            yield text[op + 1:cl]


def child(text, token):
    return next(blocks(text, token), "")


def scalar(text, key):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", text)
    return (m.group(1) or m.group(2)) if m else None


def direct(text, key):
    depth = 0
    for line in text.splitlines():
        if depth == 0:
            m = re.match(r"^\s*" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", line)
            if m:
                return m.group(1) or m.group(2)
        depth += line.count("{") - line.count("}")
    return None


def node_map(text):
    out = {}
    for body in blocks(text, "ResearchNode"):
        name = direct(body, "research_name")
        if not name:
            continue
        short = name.rsplit("/", 1)[-1]
        if short not in {"headquarters_lvl3", "headquarters_lvl4", "headquarters_lvl5", "resource_handling_liquid_lvl1", "resource_handling_liquid_lvl2", "resource_handling_liquid_lvl3", "gas_energy_lvl1", "gas_energy_lvl2", "gas_energy_lvl3", "gas_extractor_lvl1", "gas_extractor_lvl2", "gas_extractor_lvl3"}:
            continue
        req = []
        for b in blocks(child(body, "requirements"), "ResearchNodeRequirement"):
            req.append(scalar(b, "research_name").rsplit("/", 1)[-1])
        costs = {scalar(b, "resource"): scalar(b, "count") for b in blocks(child(body, "research_costs"), "ResearchCost")}
        awards = [scalar(b, "blueprint") for b in blocks(child(body, "research_awards"), "ResearchAward")]
        out[short] = {"requirements": req, "costs": costs, "awards": awards}
    return out


def entity(text):
    bd = child(text, "BuildingDesc")
    cost = child(child(bd, "costs"), "BuildingCostInfo")
    bc = child(cost, "building_cost")
    return {"base": scalar(text, "base_blueprint"), "buildable": scalar(bd, "buildable"), "upgrade": scalar(bd, "upgrade"), "building_time": scalar(cost, "building_time"), "carbonium": scalar(bc, "carbonium"), "steel": scalar(bc, "steel")}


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
    raw_archive = archive.read_bytes()
    checks.append({"id": "archive-sha", "pass": sha(raw_archive) == evidence["archive_sha256"]})
    with zipfile.ZipFile(archive) as z:
        tree = z.read("scripts/research/research_tree.rt").decode("utf-8", "replace")
        nodes = node_map(tree)
        expected = {
            "resource_handling_liquid_lvl1": (["headquarters_lvl3"], {"carbonium": "1500.000", "download": "250.000", "steel": "500.000"}, "buildings/resources/liquid_material_storage"),
            "resource_handling_liquid_lvl2": (["resource_handling_liquid_lvl1", "headquarters_lvl4"], {"carbonium": "6000.000", "download": "1000.000", "steel": "2000.000"}, "buildings/resources/liquid_material_storage_lvl_2"),
            "resource_handling_liquid_lvl3": (["resource_handling_liquid_lvl2", "headquarters_lvl5"], {"carbonium": "12000.000", "download": "1500.000", "steel": "6000.000"}, "buildings/resources/liquid_material_storage_lvl_3"),
            "headquarters_lvl4": (["headquarters_lvl3"], {"carbonium": "1500.000", "download": "600.000", "steel": "4000.000"}, "buildings/main/headquarters_lvl_4"),
            "headquarters_lvl5": (["headquarters_lvl4"], {"carbonium": "5000.000", "download": "1500.000", "steel": "12500.000"}, "buildings/main/headquarters_lvl_5"),
            "gas_energy_lvl1": (["resource_handling_liquid_lvl1"], {"carbonium": "5000.000", "download": "600.000", "steel": "2500.000"}, "buildings/energy/gas_powerplant"),
            "gas_energy_lvl2": (["gas_energy_lvl1", "resource_handling_liquid_lvl2"], {"carbonium": "10000.000", "download": "1000.000", "palladium": "1500.000", "steel": "5000.000"}, "buildings/energy/gas_powerplant_lvl_2"),
            "gas_energy_lvl3": (["gas_energy_lvl2", "resource_handling_liquid_lvl3"], {"carbonium": "20000.000", "download": "2000.000", "palladium": "5000.000", "steel": "8000.000"}, "buildings/energy/gas_powerplant_lvl_3"),
            "gas_extractor_lvl1": (["gas_energy_lvl1"], {"carbonium": "3000.000", "download": "400.000", "steel": "1500.000"}, "buildings/resources/gas_extractor"),
            "gas_extractor_lvl2": (["gas_extractor_lvl1", "gas_energy_lvl2"], {"carbonium": "6000.000", "download": "800.000", "palladium": "1500.000"}, "buildings/resources/gas_extractor_lvl_2"),
            "gas_extractor_lvl3": (["gas_extractor_lvl2", "gas_energy_lvl3"], {"carbonium": "10000.000", "download": "1600.000", "palladium": "3000.000"}, "buildings/resources/gas_extractor_lvl_3"),
        }
        for name, (req, cost, award) in expected.items():
            actual = nodes.get(name, {})
            checks.append({"id": "node:" + name, "pass": actual.get("requirements") == req and actual.get("costs") == cost and award in actual.get("awards", [])})
        for member, want in {
            "entities/buildings/main/headquarters_lvl_3.ent": {"base": "buildings/main/headquarters_lvl_2", "buildable": "0", "upgrade": "buildings/main/headquarters_lvl_4", "building_time": "120", "carbonium": "1500", "steel": "1500"},
            "entities/buildings/main/headquarters_lvl_4.ent": {"base": "buildings/main/headquarters_lvl_3", "buildable": "0", "upgrade": "buildings/main/headquarters_lvl_5", "building_time": "120", "carbonium": "3500", "steel": "3500"},
            "entities/buildings/main/headquarters_lvl_5.ent": {"base": "buildings/main/headquarters_lvl_4", "buildable": "0", "upgrade": "buildings/main/headquarters_lvl_6", "building_time": "120", "carbonium": "10000", "steel": "10000"},
        }.items():
            checks.append({"id": "entity:" + member, "pass": entity(z.read(member).decode("utf-8", "replace")) == want})
        script_needles = {
            "lua/research/requirements/building_exists.lua": "BuildingService:HasBuildingWithBp",
            "lua/research/requirements/global_award.lua": "PlayerService:HasGlobalAward",
            "lua/research/add_item.lua": "OnResearchAcquired",
            "lua/buildings/main/communications_hub.lua": "OpenResearchRequest",
            "lua/buildings/building_creator.lua": "SetDurationLimit",
        }
        for member, needle in script_needles.items():
            checks.append({"id": "script:" + member, "pass": needle in z.read(member).decode("utf-8", "replace")})
    checks.append({"id": "projection-assets", "pass": len(evidence.get("assets", [])) == 13 and sum(len(x.get("nodes", [])) for x in evidence.get("projections", []) if x.get("kind") == "research") == 12})
    result = {"schema": "ggk.t20.guide_formalization_r21.independent_check", "method": "separate direct ZIP parser and literal structural oracles; no extractor import", "checks": checks, "pass": all(x.get("pass", False) for x in checks), "limits": ["static structural verification only", "no runtime or gameplay", "effective research/construction/flow semantics remain unverified"]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "checks": len(checks), "failed": [x["id"] for x in checks if not x.get("pass")]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
