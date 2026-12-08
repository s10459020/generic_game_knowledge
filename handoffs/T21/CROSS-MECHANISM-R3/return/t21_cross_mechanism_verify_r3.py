#!/usr/bin/env python3
"""Independent verification for the R3 projection.

This verifier intentionally does not import the extractor. It reopens selected
members and applies direct regex/identity checks, then reloads the consumer.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from zipfile import ZipFile

SPAWNER_EXPECTED={
"mudroner_spawner":("units/ground/mudroner","1","10","20","normal"),
"spawner_wingmite":("units/ground/wingmite","3","75","8","normal"),
"spawner_swamp_canceroth":("units/ground/canceroth","1","3","53","normal"),
"baxmoth_spawner":("units/ground/baxmoth","1","4","40","normal"),
"spawner_morirot":("units/ground/egg_morirot","5","100","8","egg"),
"stregaros_spawner":("units/ground/stregaros","1","5","2","normal"),
"spawner_canoptrix":("units/ground/egg_canoptrix","5","100","8","egg"),
"krocoon_spawner":("units/ground/egg_krocoon","1","5","50","egg"),
"spawner_elite_support_unit":("units/ground/stickrid","5","50","20","normal"),
"spawner_granan":("units/ground/egg_granan","5","100","8","egg"),
"spawner_mushbit":("units/ground/egg_mushbit","5","100","8","egg"),
"kermon_spawner_for_nurglax":("units/ground/kermon_ultra","2","10","1","normal"),
}
VARIANT_EXPECTED={
"egg_morirot":(True,True),"egg_canoptrix":(True,True),"egg_krocoon":(True,True),"egg_granan":(True,True),"egg_mushbit":(True,True),
"mudroner":(False,False),"wingmite":(True,True),"canceroth":(True,True),"baxmoth":(True,True),"stregaros":(True,True),"stickrid":(True,True),"kermon_ultra":(False,False)
}

def token(text,key):
    m=re.search(r'^\s*'+re.escape(key)+r'\s+("[^"]+"|[^\s]+)',text,re.M)
    return m.group(1).strip('"') if m else None

def marker(text,needle): return needle in text

def exact_name(text,name): return bool(re.search(r'^\s*name\s+["\']'+re.escape(name)+r'["\']',text,re.M))

def main()->int:
    ap=argparse.ArgumentParser(); ap.add_argument("--game-root",type=Path,required=True); ap.add_argument("--observations",type=Path,required=True); ap.add_argument("--query",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); args=ap.parse_args()
    root=args.game_root.resolve()/"packs"; obs=json.loads(args.observations.read_text(encoding="utf-8")); query=json.loads(args.query.read_text(encoding="utf-8")); checks=[]
    with ZipFile(root/"00_win_data.zip") as z:
        names=set(z.namelist())
        for stem,expected in SPAWNER_EXPECTED.items():
            raw=z.read(f"entities/units/ground/{stem}.ent").decode("utf-8","replace")
            actual=(token(raw,"blueprint"),token(raw,"amount_on_single_spawn"),token(raw,"max_spawn"),token(raw,"time_to_spawn"),token(raw,"spawn_type"))
            checks.append({"check":"direct_spawner_fields","id":stem,"expected":expected,"actual":actual,"pass":actual==expected})
        for base,(a,u) in VARIANT_EXPECTED.items():
            member=f"entities/units/ground/{base}.ent"; base_raw=z.read(member).decode("utf-8","replace") if member in names else ""
            alpha=f"units/ground/{base}_alpha"; ultra=f"units/ground/{base}_ultra"
            alpha_member=f"entities/units/ground/{base}_alpha.ent" in names or exact_name(base_raw,alpha)
            ultra_member=f"entities/units/ground/{base}_ultra.ent" in names or exact_name(base_raw,ultra)
            checks.append({"check":"exact_variant_presence","base":base,"expected":[a,u],"actual":[alpha_member,ultra_member],"pass":[a,u]==[alpha_member,ultra_member]})
        for base in ["wingmite_base","baxmoth_base","stregaros_base","stickrid_base","gnerot_base"]:
            stem=base.replace("_base",""); raw=z.read(f"entities/units/ground/{stem}.ent").decode("utf-8","replace")
            found=bool(re.search(r'LootDesc[\s\S]{0,500}?loot_award\s+"enemy_generic"',raw))
            checks.append({"check":"direct_loot_award","id":base,"expected":"enemy_generic","pass":found})
        steel=z.read("entities/items/loot/resources/shard_steel.ent").decode("utf-8","replace")
        checks.append({"check":"held_out_resource","type_produced":token(steel,"type_produced"),"initial_amount":token(steel,"initial_amount"),"item_bp":token(steel,"item_bp"),"script":token(steel,"script"),"pass":(token(steel,"type_produced"),token(steel,"initial_amount"),token(steel,"item_bp"),token(steel,"script"))==("steel","1","items/loot/resources/shard_steel","lua/items/misc/resource_giver.lua")})
        # Negative identity/context test: the award token is not a concrete
        # resource item and no selected death source names shard_steel.
        death_text="\n".join(z.read(f"entities/units/ground/{x}.ent").decode("utf-8","replace") for x in ["wingmite","baxmoth","stregaros","stickrid","gnerot"])
        checks.append({"check":"loot_token_not_resource_identity","award_token":"enemy_generic","resource_token":"steel","selected_death_source_contains_shard_steel":"shard_steel" in death_text,"pass":"enemy_generic" != "steel" and "shard_steel" not in death_text})
    script_checks=[]
    script_specs=[
        ("lua/units/ground/spawner.lua",["DifficultyService:GetCurrentDifficultyName","EntityService:IsBlueprintExist","ReplaceSpawnBlueprint"]),
        ("lua/units/ground/egg.lua",["HatchedEvent","RequestDestroyPattern"]),
        ("lua/units/base_unit.lua",["DestroyRequest","ChangeToWreck"]),
        ("lua/units/wreck_ground_unit.lua",["WreckTeamComponent","RequestDestroyPattern","DissolveEntity"]),
        ("lua/items/misc/resource_giver.lua",["self.added","PlayerService:AddResourceAmount","OnPickedUpItemRequest"]),
        ("lua/units/air/loot_collector_drone.lua",["EnteredTriggerEvent","ValidateTarget","ItemService:FlyItemToInventory"]),
        ("lua/units/ground/gnerot.lua",["DrillResourceFromVein","drop_resource","ChangeToDynamic"]),
    ]
    with ZipFile(root/"00_win_data.zip") as z:
        for member,needles in script_specs:
            text=z.read(member).decode("utf-8","replace"); found={n:n in text for n in needles}; script_checks.append({"member":member,"found":found,"sha256":hashlib.sha256(text.encode()).hexdigest(),"pass":all(found.values())})
    all_pass=all(x["pass"] for x in checks+script_checks)
    result={"schema":"ggk.t21.cross-mechanism-r3.independent-verification","status":"verified" if all_pass else "failed","method":"independent direct ZIP reads + regex identity checks + source marker checks + persisted consumer reload","checks":checks,"script_checks":script_checks,"persisted_input_checks":{"observations_schema":obs.get("schema"),"query_schema":query.get("schema"),"observations_loaded":bool(obs.get("spawner_rows") and obs.get("death_drop_rows")),"query_loaded":bool(query.get("wiki_rows") and query.get("relations"))},"limits":["Static verification only; no Lua/game execution or runtime event observation."]}
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"checks":len(checks),"script_checks":len(script_checks),"all_pass":all_pass},ensure_ascii=False,indent=2)); return 0 if all_pass else 1

if __name__=="__main__": raise SystemExit(main())

