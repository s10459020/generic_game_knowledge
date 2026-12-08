#!/usr/bin/env python3
"""Consume the persisted R3 native projection and produce Wiki/Guide results."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def tok(row: dict, key: str):
    return row.get("fields",{}).get(key,{}).get("native_token")

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--observations",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); args=ap.parse_args()
    data=json.loads(args.observations.read_text(encoding="utf-8"))
    spawn=[]
    for row in data["spawner_rows"]:
        s=row["spawner"]; t=row["target"]
        spawn.append({"spawner":s["id"],"configured_target":tok(s,"blueprint"),"spawn_type":tok(s,"spawn_type"),"amount":tok(s,"amount_on_single_spawn"),"max_spawn":tok(s,"max_spawn"),"time_to_spawn":tok(s,"time_to_spawn"),"target_health":tok(t,"health"),"target_max_health":tok(t,"max_health"),"target_base":tok(t,"base_blueprint"),"egg_blueprint":tok(t,"blueprint"),"egg_time_to_hatch":tok(t,"time_to_hatch"),"variants":row["exact_variant_presence"],"locators":{"spawner":s["locator"],"target":t["locator"]}})
    death=[]
    for row in data["death_drop_rows"]:
        death.append({"id":row["id"],"loot_award":tok(row,"loot_award"),"locator":row.get("locator"),"qualification":"direct LootDesc declaration; engine award resolution unknown"})
    held=data["held_out_resource"]
    result={
        "schema":"ggk.t21.cross-mechanism-r3.consumer-query",
        "status":"consumed_persisted_native_projection",
        "query":{
            "new_question":"Does an enemy LootDesc award token identify the concrete resource item and credit path?",
            "spawn_question":"For a configured spawner, which exact target/variant/egg declarations and difficulty branch predicates are source-visible?",
            "drop_pickup_question":"Which source-visible calls connect death/drop, loot pickup and resource credit, and where does engine behavior begin?"
        },
        "wiki_rows":spawn,
        "death_drop_rows":death,
        "held_out_resource":{"id":held["id"],"type_produced":tok(held,"type_produced"),"initial_amount":tok(held,"initial_amount"),"item_bp":tok(held,"item_bp"),"script":tok(held,"script"),"locator":held["locator"]},
        "relations":[
            {"id":"spawner-exact-target","from":"UnitsSpawnerDesc.blueprint","to":"selected target EntityBlueprint","status":"direct_static","evidence":"each of 12 spawner rows has an exact selected target definition"},
            {"id":"difficulty-alpha-ultra","from":"spawner.lua difficulty branch","to":"exact alpha/ultra definitions","status":"conditional_static","evidence":"spawner.lua:15-25 plus exact nested/member definitions","unknown":"engine IsBlueprintExist result/effective selection"},
            {"id":"egg-hatch-event","from":"egg EntityBlueprint EggDesc","to":"egg.lua HatchedEvent -> RequestDestroyPattern","status":"direct_static_then_engine_event","evidence":"five egg rows have exact EggDesc contexts and shared egg script","unknown":"event production, hatch transition and resulting unit state"},
            {"id":"unit-loot-award","from":"selected unit base LootDesc","to":"loot award token enemy_generic","status":"direct_static","evidence":"five direct base definitions","unknown":"award table, concrete item, amount and spawn timing"},
            {"id":"gnerot-resource-drop","from":"gnerot.lua drill marker","to":"resource entity -> ChangeToDynamic loot","status":"conditional_static","evidence":"gnerot.lua:63-82","unknown":"returned resource identity and subsequent item lifecycle"},
            {"id":"loot-collector-pickup","from":"loot_collector_drone.lua trigger/validation","to":"ItemService:FlyItemToInventory","status":"conditional_static","evidence":"loot_collector_drone.lua:64-80","unknown":"engine inventory event delivery"},
            {"id":"resource-credit","from":"resource_giver.lua positive amount","to":"PlayerService:AddResourceAmount","status":"direct_static","evidence":"resource_giver.lua:63-83; held-out steel item shares the script","unknown":"engine success and final world value"},
            {"id":"loot-token-to-resource-item","from":"LootDesc.loot_award","to":"resource item type/amount","status":"unresolved","evidence":"no selected source declaration resolves enemy_generic to shard_steel/biomass/etc.","negative_result":"do not infer this link"},
            {"id":"fly-to-picked-up-request","from":"ItemService:FlyItemToInventory","to":"resource_giver.OnPickedUpItemRequest","status":"engine_unknown","evidence":"both endpoints are source-visible but no direct source call joins them"}
        ],
        "guide_result":{
            "question":"Given an exact spawner/unit/item declaration and stated source-visible predicates, what bounded outcome can be established without runtime play?",
            "initial_predicates":["exact spawner row and target definition are present","difficulty branch input is stated","for egg path, exact EggDesc and shared egg.lua are present","for pickup path, resource amount is positive, resource_giver latch is false and pickup validation succeeds"],
            "positive":["hard/brutal replacement call is source-visible when the exact alpha/ultra existence predicate is true","egg target/time declaration and HatchedEvent destroy-pattern handler are source-visible","validated loot-collector pickup requests FlyItemToInventory","positive resource amount requests PlayerService:AddResourceAmount once"],
            "negative":["enemy_generic does not by itself identify a concrete resource item","missing variant in the bounded source projection is not treated as engine absence","no direct source link proves FlyItemToInventory delivers PickedUpItemRequest"],
            "unknown":["actual spawn/hatch transition","time units and cap semantics","loot award table and concrete resource production","engine inventory event routing","final resource/world state","effective loader precedence"],
            "result":"qualified static cross-mechanism Guide candidate; not a complete effective-world Guide"
        },
        "consumer_note":"All rows were derived by reading NATIVE_OBSERVATIONS.json; this process did not reread native archives.",
        "limits":data["limits"]
    }
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"wiki_rows":len(spawn),"death_drop_rows":len(death),"relations":len(result["relations"])},ensure_ascii=False,indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())

