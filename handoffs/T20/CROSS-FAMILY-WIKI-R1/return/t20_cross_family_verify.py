#!/usr/bin/env python3
"""Independent native verification for T20 CROSS-FAMILY-WIKI-R1."""
from __future__ import annotations
import argparse, hashlib, json, re, zipfile
from pathlib import Path


def load(root: Path, paths: list[str], key: str) -> list[dict]:
    rows=[]
    for p in paths: rows.extend(json.loads((root/p).read_text(encoding="utf-8"))[key])
    return rows


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("game_root"); ap.add_argument("return_dir"); ap.add_argument("--output"); args=ap.parse_args()
    game=Path(args.game_root).resolve(); root=Path(args.return_dir).resolve(); idx=json.loads((root/"INDEX.json").read_text(encoding="utf-8")); a=idx["artifacts"]
    buildings=load(root,a["buildings"],"rows"); units=load(root,a["units"],"rows"); items=load(root,a["items"],"rows"); research=load(root,a["research"],"nodes"); rel=load(root,a["relationships"],"relationships")
    tables=json.loads((root/"TABLES.json").read_text(encoding="utf-8"))["tables"]
    assert len(buildings)==sum(idx["coverage"]["cohorts"][k] for k in idx["coverage"]["cohorts"] if k.startswith("buildings_"))
    assert len(units)==idx["coverage"]["cohorts"]["units_ground"]+idx["coverage"]["cohorts"]["units_air"]
    assert len(research)==idx["coverage"]["research_nodes"]
    assert len(rel)==idx["coverage"]["relationships"]
    checks=[]
    specimens=[
      ("packs/00_win_data.zip","entities/buildings/energy/plant_biomass_powerplant.ent",["carbonium\\s+\\\"100\\\"","steel\\s+\\\"20\\\"","resource\\s+\\\"biomass_plant\\\"","resource\\s+\\\"energy\\\"","value\\s+\\\"100\\\""]),
      ("packs/03_win_data.zip","entities/buildings/resources/carbonium_factory.ent",["resource_requirement\\s+\\\"carbon_vein\\\"","resource\\s+\\\"carbonium\\\"","value\\s+\\\"1\\\""]),
      ("packs/00_win_data.zip","entities/units/ground/phirian_boss_cryo.ent",["max_health\\s+\\\"5000\\\"","cryo\\s+\\\"0.1\\\""]),
      ("packs/00_win_data.zip","entities/items/loot/resources/biomass_plant.ent",["type_produced\\s+biomass_plant","initial_amount\\s+1"]),
      ("packs/00_win_data.zip","scripts/research/research_tree.rt",["research_name\\s+\\\"gui/menu/research/name/basic_energy_production\\\"","blueprint\\s+\\\"buildings/energy/plant_biomass_powerplant\\\""]),
      ("packs/00_win_data.zip","scripts/blueprint_tables/entity_mods.dat",["resistance_acid\\s+\\\"25.000%\\\""]),
    ]
    for archive,member,patterns in specimens:
        with zipfile.ZipFile(game/archive) as zf: raw=zf.read(member)
        text=raw.decode("utf-8","replace")
        for pat in patterns: assert re.search(pat,text), (archive,member,pat)
        checks.append({"archive":archive,"member":member,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"patterns":len(patterns)})
    assert any(x.get("definition",{}).get("converter",{}).get("inputs") for x in buildings)
    assert any(x.get("definition",{}).get("spawner") for x in units)
    assert any(x.get("definition",{}).get("resource_component") for x in items)
    rendered=json.dumps({"status":"verified","building_rows":len(buildings),"unit_rows":len(units),"item_rows":len(items),"research_nodes":len(research),"relationships":len(rel),"entity_mod_rows":sum(len(x["rows"]) for x in tables["entity_mods"]),"crafting_rows":sum(len(x["rows"]) for x in tables["crafting"]),"independent_native_checks":checks},ensure_ascii=False,sort_keys=True)+"\n"
    if args.output: (root/args.output).write_text(rendered,encoding="utf-8")
    print(rendered,end=""); return 0

if __name__=="__main__": raise SystemExit(main())

