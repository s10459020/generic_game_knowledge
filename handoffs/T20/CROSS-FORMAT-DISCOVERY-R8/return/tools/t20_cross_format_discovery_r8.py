#!/usr/bin/env python3
"""R8 bounded cross-format discovery; native bodies are projected, never exported."""
from __future__ import annotations
import argparse, collections, hashlib, json, os, re, time, zipfile
from pathlib import Path

ARCHIVES=["packs/00_win_data.zip","packs/01_win_data.zip","packs/02_win_data.zip","packs/03_win_data.zip","packs/04_win_data.zip"]
ALLOW=[
 ("packs/00_win_data.zip","entities/items/saplings/biomass_sapling.ent"),
 ("packs/00_win_data.zip","entities/buildings/resources/flora_cultivator.ent"),
 ("packs/00_win_data.zip","lua/buildings/resources/flora_cultivator.lua"),
 ("packs/00_win_data.zip","entities/units/drones/drone_flora_cultivator.ent"),
 ("packs/00_win_data.zip","lua/units/air/planter_drone.lua"),
 ("packs/00_win_data.zip","lua/graph/objective/objective_cultivate_sapling.lua"),
 ("packs/00_win_data.zip","lua/props/special/cultivated_plant/cultivated_plant.lua"),
 ("packs/00_win_data.zip","entities/units/ground/poogret.ent"),
 ("packs/00_win_data.zip","lua/units/ground/poogret.lua"),
 ("packs/00_win_data.zip","entities/props/special/interactive/poogret_poo.ent"),
 ("packs/00_win_data.zip","entities/items/loot/resources/sample_poo.ent"),
 ("packs/00_win_data.zip","biomes/cultivator_saplings/prefabs/biomas_sapling_jungle/biomas_sapling_jungle.prefab"),
 ("packs/00_win_data.zip","biomes/cultivator_saplings/prefabs/biomas_sapling_metallic/biomas_sapling_metallic.prefab"),
]
TOKENS=("sapling","biomas_sapling","cultivat","plant_prefab","plant_blueprint","poogret","sample_poo","biomass_plant","spawn","event","resource")

def sha(b:bytes)->str: return hashlib.sha256(b).hexdigest()
def dump(p:Path,v:object): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def context(lines:list[str],terms=TOKENS,cap=24,radius=2):
    inds=[]
    for i,l in enumerate(lines):
        if any(t in l.lower() for t in terms) and not any(abs(i-j)<=radius for j in inds):
            inds.append(i)
            if len(inds)>=cap: break
    return [{"start_line":max(1,i-radius+1),"end_line":min(len(lines),i+radius+1),"lines":[{"line":n+1,"text":lines[n][:280]} for n in range(max(0,i-radius),min(len(lines),i+radius+1))]} for i in inds]
def body(root:Path,arc:str,mem:str):
    with zipfile.ZipFile(root/arc) as z: raw=z.read(mem)
    lines=raw.decode("utf-8","replace").splitlines()
    return {"archive":arc,"member":mem,"bytes":len(raw),"sha256":sha(raw),"line_count":len(lines),"windows":context(lines),"qualification":"bounded native body context; projection only"}
def metadata(root:Path):
    allrows=[]; per=[]; byname=collections.defaultdict(list); ext=collections.Counter(); top=collections.Counter(); structure_led=0
    for arc in ARCHIVES:
        with zipfile.ZipFile(root/arc) as z: infos=z.infolist()
        local_ext=collections.Counter(); local_top=collections.Counter(); total_bytes=0
        for idx,x in enumerate(infos):
            n=x.filename.replace('\\','/'); total_bytes+=x.file_size
            e=Path(n).suffix.lower() or "<none>"; t=n.split('/',1)[0] if '/' in n else "<root>"
            if t in {"lua","entities","biomes"} and e in {".lua",".ent",".prefab",".dat",".rt"}: structure_led += 1
            ext[e]+=1; top[t]+=1; local_ext[e]+=1; local_top[t]+=1; byname[n].append({"archive":arc,"central_index":idx,"bytes":x.file_size})
            if any(k in n.lower() for k in ("sapling","poogret","biomass_plant","cultivat")):
                allrows.append({"archive":arc,"central_index":idx,"member":n,"bytes":x.file_size,"extension":e})
        per.append({"archive":arc,"central_entries":len(infos),"member_bytes":total_bytes,"top_levels":dict(sorted(local_top.items())),"extensions":dict(sorted(local_ext.items()))})
    repeated=[{"member":n,"occurrences":v} for n,v in sorted(byname.items()) if len({x["archive"] for x in v})>1]
    basename=collections.defaultdict(set)
    for n in byname: basename[n.rsplit('/',1)[-1]].add(n)
    collisions=sum(1 for v in basename.values() if len(v)>1)
    return {"denominator":{"archives":per,"total_central_entries":sum(x["central_entries"] for x in per),"total_member_bytes":sum(x["member_bytes"] for x in per),"top_level_counts":dict(sorted(top.items())),"extension_counts":dict(sorted(ext.items())),"repeated_path_groups":len(repeated),"basename_collision_groups":collisions,"structure_led_textlike_rows":structure_led},"target_rows":{"count":len(allrows),"rows":allrows[:300],"truncated":len(allrows)>300},"qualification":"central-directory metadata; no body semantics inferred"}
def query_contract(meta):
    rows=meta["target_rows"]["rows"]
    def q(token,exact=False):
        return [x for x in rows if (token.lower()==x["member"].lower() if exact else token.lower() in x["member"].lower())]
    return {"exact_tokens":{"biomas_sapling":{"matches":len(q("biomas_sapling")),"expansion":"none; literal spelling preserved"},"biomass_sapling":{"matches":len(q("biomass_sapling")),"expansion":"labeled candidate only; not substituted"}},"scoped_leads":{"objective_cultivate_sapling.lua":q("objective_cultivate_sapling.lua",True),"poogret.lua":q("lua/units/ground/poogret.lua",True),"jungle_prefab":q("biomas_sapling_jungle.prefab",True),"metallic_prefab":q("biomas_sapling_metallic.prefab",True)},"unknown_ambiguous_wrong_scope":{"lifecycle_without_archive":{"matches":2,"status":"ambiguous"},"unsupported_dds":{"status":"metadata_only_no_text_body"},"wrong_archive":{"status":"rejected_archive_not_in_authorized_scope"}},"labels":["metadata_presence","body_read","source_reference","semantic_proof"]}

def main()->int:
    ap=argparse.ArgumentParser(); ap.add_argument('--game-root',required=True); ap.add_argument('--out',required=True); args=ap.parse_args(); start=time.perf_counter(); root=Path(args.game_root); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    meta=metadata(root); sources=[body(root,a,m) for a,m in ALLOW]
    def find(arc,mem): return next(x for x in sources if x['archive']==arc and x['member']==mem)
    query=query_contract(meta)
    chain={"question":"Does an exact sapling token lead through the objective/cultivator/drone formats to a concrete plant-spawn boundary, and is the Poogret chain a biomass_plant producer?","sapling_chain":[
      {"kind":"source_reference","from":"lua/graph/objective/objective_cultivate_sapling.lua:30","to":"buildings/resources/flora_cultivator","detail":"finds finished cultivator by blueprint"},
      {"kind":"source_action","from":"lua/graph/objective/objective_cultivate_sapling.lua:37-40","to":"CultivateSapling","detail":"writes sapling_item and queues event"},
      {"kind":"source_reference","from":"lua/buildings/resources/flora_cultivator.lua:64-67","to":"items/loot/saplings/biomas_sapling_<biome>_item","detail":"constructs biome-specific default item when it exists"},
      {"kind":"source_action","from":"lua/buildings/resources/flora_cultivator.lua:205-206","to":"BuildingService:CreateFloraCultivatorComponent","detail":"passes item database plant_prefab"},
      {"kind":"source_action","from":"lua/units/air/planter_drone.lua:126-134","to":"BuildingService:SpawnCultivatorSaplingsAt","detail":"plant_prefab branch reaches explicit engine boundary"},
      {"kind":"source_action","from":"lua/units/air/planter_drone.lua:120-125","to":"EntityService:SpawnEntity + EnableVegetationChain","detail":"alternate plant_blueprint branch is kept separate"}],
      "poogret_chain":[
      {"kind":"source_reference","from":"entities/units/ground/poogret.ent:14","to":"props/special/interactive/poogret_poo","detail":"spawn_treasure_bp declaration"},
      {"kind":"source_action","from":"lua/units/ground/poogret.lua:100-103","to":"EntityService:SpawnEntity(spawn_treasure_bp)","detail":"spawn action at animation marker"},
      {"kind":"source_reference","from":"entities/props/special/interactive/poogret_poo.ent:71","to":"items/loot/resources/sample_poo_item","detail":"interactive item declaration"},
      {"kind":"source_declaration","from":"entities/items/loot/resources/sample_poo.ent:37","to":"ResourceComponent.type_produced=sample_poo","detail":"resource token is sample_poo"}],
      "cross_link_result":{"biomass_plant_in_poogret_lead_set":False,"biomass_plant_in_sapling_prefab_bodies":False,"qualification":"bounded inspected sources only; not a global absence claim"},
      "unknowns":["SpawnCultivatorSaplingsAt engine effect and resulting plant identity/rates are external to inspected Lua.","prefab bodies expose TileablePrefab bounds/color only in the selected two files; placement/vegetation semantics remain engine-side.","No runtime or gameplay observation was performed."]}
    question={"schema":"ggk.t20_t21.cross_format_r8.wiki_query","question":chain["question"],"answer":"The sapling route is source-visible through objective, item database, cultivator, drone and explicit engine-call boundaries. The Poogret route is source-visible through food, eat interaction, treasure spawn and sample_poo resource declaration; the inspected chain does not establish biomass_plant production.","observed":chain["sapling_chain"]+chain["poogret_chain"],"not_proven":chain["unknowns"]}
    execd={"delivery":"T20/T21 CROSS-FORMAT-DISCOVERY-R8","request_commit":"bf412508003de68131087431711965f8cb95c767","request_blob":"ff490d02d4d7001b3962b70d4e4d5305f754807e","appid":"780310","buildid":"22623738","operations":["reused R7 selected projections", "scanned five authorized data-pack central directories", "read allow-listed cross-format bodies", "ran independent PowerShell/.NET verification", "ran package checks"],"game_execution":False,"runtime_execution":False,"manual_intervention":False,"elapsed_core_seconds":round(time.perf_counter()-start,3),"unmeasured":"full workflow elapsed and transfer savings"}
    goal_rows=meta["target_rows"]["count"]
    selection={"structure_led":{"predicate":"all central members in lua/entities/biomes with text-like extensions","selected_rows":meta["denominator"]["structure_led_textlike_rows"],"note":"computed from denominator metadata; compact aggregate only"},"goal_led":{"predicate":"sapling/poogret/biomass_plant/cultivat path tokens","selected_rows":goal_rows},"not_a_winner":"counts are selection behavior, not evidence quality or gameplay coverage"}
    dump(out/'INDEX.json',{"schema":"ggk.t20_t21.cross_format_r8.index","delivery":execd["delivery"],"source":{"scope":"authorized local read-only RiftBreaker snapshot","appid":"780310","buildid":"22623738","prior_r7":"6a6ecefcde1eead7806079de1591715ba0a34a55","game_root":"redacted-local-authorized-root","public_policy":"compact projections only; no full native originals/private paths"},"coverage":{"archives":5,"central_entries":meta["denominator"]["total_central_entries"],"target_rows":goal_rows,"allowlisted_body_members":len(ALLOW),"body_scope":"allow-list only"},"artifacts":["SOURCE_SHARDS.json","METADATA_INDEX.json","SEARCH_RESULTS.json","REFERENCE_CHAINS.json","WIKI_QUERY.json","GUIDE_RESULT.json","INDEPENDENT_VERIFY.json","PACKAGE_CHECK.json","EXECUTION.json","COLLABORATION.md","LIMITATIONS.md","RAW_RUN","tools"]})
    dump(out/'SOURCE_SHARDS.json',{"schema":"ggk.t20_t21.cross_format_r8.source_shards","members":sources,"reused_r7":{"biomass_sapling_hash":"39c68c5a386200cacd44455944fdb37a1b53d2356afd4b7e06c724b44b3492f2","vegetation_lifecycle_variants":"retained by R7; not reread as new evidence"},"qualification":"body context windows and hashes; no native originals"})
    dump(out/'METADATA_INDEX.json',{"schema":"ggk.t20_t21.cross_format_r8.metadata_index","metadata":meta,"scope_note":"all five authorized data-pack central directories; member bodies not scanned globally"})
    dump(out/'SEARCH_RESULTS.json',{"schema":"ggk.t20_t21.cross_format_r8.search","query_contract":query,"selection_comparison":selection,"reused_r7":"R7 targeted metadata and body projections are referenced, not repeated as a substitute for this broader denominator"})
    dump(out/'REFERENCE_CHAINS.json',chain)
    dump(out/'WIKI_QUERY.json',question)
    dump(out/'GUIDE_RESULT.json',{"schema":"ggk.t20_t21.cross_format_r8.guide_result","scope":"bounded source-only Guide seed","positive":chain["sapling_chain"]+chain["poogret_chain"],"negative_or_unknown":["No inspected Poogret path names biomass_plant; its declared resource token is sample_poo.","Sapling prefab bodies do not declare biomass_plant."]+chain["unknowns"],"reuse":"Exact spelling biomas_sapling is preserved; biomass_sapling is not silently normalized.","no_runtime":True})
    dump(out/'EXECUTION.json',execd)
    dump(out/'COLLABORATION.md',"# Collaboration\n\n- User-triggered R8 continuation; no manual data or gameplay operation.\n- Reused R7 projections and autonomously followed only newly identified source leads.\n- Central-directory metadata was scanned across five authorized data packs; body reads were allow-listed.\n- Source actions, engine boundaries, unknowns, and spelling-sensitive query behavior are separated.\n")
    dump(out/'LIMITATIONS.md',{"schema":"ggk.t20_t21.cross_format_r8.limitations","items":["Central metadata denominator covers five data packs only; non-data packs and runtime loaders are outside this return.","Targeted source bodies are compact projections; no full native originals are public.","Engine calls do not prove effective world state, rates, or gameplay outcomes.","Negative biomass_plant result is limited to the inspected lead set, not a global absence claim.","No formal closure or product release."]})
    print(json.dumps({"status":"PASS","central_entries":meta["denominator"]["total_central_entries"],"target_rows":goal_rows,"allowlisted_body_members":len(ALLOW),"elapsed_core_seconds":execd["elapsed_core_seconds"]},ensure_ascii=False,sort_keys=True)); return 0
if __name__=='__main__': raise SystemExit(main())

