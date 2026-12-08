#!/usr/bin/env python3
"""Bounded native extraction for T21 CROSS-MECHANISM-R3.

The run reads only source-backed mechanism cohorts and publishes projections,
locators, hashes and small contexts. Complete native members are never copied.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
from zipfile import ZipFile

APPID = "780310"
BUILDID = "22623738"
MANIFEST_SHA = "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"

SPAWNERS = [
    "mudroner_spawner", "spawner_wingmite", "spawner_swamp_canceroth", "baxmoth_spawner",
    "spawner_morirot", "stregaros_spawner", "spawner_canoptrix", "krocoon_spawner",
    "spawner_elite_support_unit", "spawner_granan", "spawner_mushbit", "kermon_spawner_for_nurglax",
]
SPAWNER_ARCHIVE = {"spawner_swamp_canceroth": "00_win_data.zip"}
SCRIPT_SPECS = [
    ("00_win_data.zip", "lua/units/ground/spawner.lua", "generic_spawner", [(9,35),(38,48),(50,65)]),
    ("00_win_data.zip", "lua/units/ground/egg.lua", "egg", [(9,29),(41,43)]),
    ("00_win_data.zip", "lua/units/base_unit.lua", "base_unit_death", [(12,32),(45,73)]),
    ("00_win_data.zip", "lua/units/wreck_ground_unit.lua", "wreck_transition", [(8,54),(83,103),(123,129)]),
    ("00_win_data.zip", "lua/items/misc/resource_giver.lua", "resource_giver", [(58,92)]),
    ("00_win_data.zip", "lua/units/air/loot_collector_drone.lua", "loot_collector", [(39,80)]),
    ("00_win_data.zip", "lua/units/ground/gnerot.lua", "gnerot_resource_drop", [(58,88)]),
]
DEATH_ENTITIES = [
    ("wingmite", "wingmite_base"), ("baxmoth", "baxmoth_base"), ("stregaros", "stregaros_base"),
    ("stickrid", "stickrid_base"), ("gnerot", "gnerot_base"),
]

def h(raw: bytes) -> str: return hashlib.sha256(raw).hexdigest()

class Reader:
    def __init__(self, root: Path): self.root=root; self.z={}
    def __enter__(self):
        for a in ("00_win_data.zip", "03_win_data.zip"): self.z[a]=ZipFile(self.root/"packs"/a)
        return self
    def __exit__(self,*_):
        for z in self.z.values(): z.close()
    def get(self,a,m):
        z=self.z[a]; raw=z.read(m); info=z.getinfo(m)
        return raw,{"archive":a,"member":m,"occurrence":sum(n==m for n in z.namelist()),"bytes":len(raw),"sha256":h(raw),"zip_header_offset":info.header_offset,"qualification":"direct_local_zip_member"}

def block(text: str, name: str) -> tuple[list[str], int, int]:
    lines=text.splitlines()
    rx=re.compile(r'^\s*name\s+["\']'+re.escape(name)+r'["\']')
    ni=next(i for i,l in enumerate(lines) if rx.search(l))
    start=ni
    while start>=0 and not re.match(r'^\s*EntityBlueprint\s*$',lines[start]): start-=1
    depth=0; seen=False
    for end in range(start,len(lines)):
        clean=lines[end].split("//",1)[0]
        depth += clean.count("{")-clean.count("}"); seen = seen or "{" in clean
        if seen and depth==0: return lines[start:end+1],start+1,end+1
    raise ValueError(name)

def field(lines: list[str], key: str, occurrence: int=0) -> dict|None:
    rx=re.compile(r'^\s*'+re.escape(key)+r'\s+("[^"]+"|[^\s]+)')
    found=[]
    for i,l in enumerate(lines,1):
        m=rx.match(l)
        if m: found.append({"line_offset":i,"native_key":key,"native_token":m.group(1)})
    return found[occurrence] if len(found)>occurrence else None

def fields(lines: list[str], keys: list[str]) -> dict:
    out={}
    for k in keys:
        x=field(lines,k)
        if x: out[k]=x
    return out

def context(lines: list[str], terms: list[str], radius=1, base_line=0) -> list[dict]:
    nums=[i for i,l in enumerate(lines,1) if any(t in l for t in terms)]
    chosen=set()
    for n in nums:
        chosen.update(range(max(1,n-radius),min(len(lines),n+radius)+1))
    return [{"block_line":i,"source_line":base_line+i,"text":lines[i-1]} for i in sorted(chosen)]

def entity(reader: Reader, archive: str, member: str, name: str, keys: list[str], terms: list[str], role: str) -> dict:
    raw,loc=reader.get(archive,member); text=raw.decode("utf-8","replace")
    lines,start,end=block(text,name); return {"id":name,"locator":loc,"definition":{"start_line":start,"end_line":end},"fields":fields(lines,keys),"context":context(lines,terms,base_line=start-1),"role":role}

def spawner(reader: Reader, name: str) -> dict:
    archive=SPAWNER_ARCHIVE.get(name,"00_win_data.zip")
    member=f"entities/units/ground/{name}.ent"
    keys=["base_blueprint","script","blueprint","amount_on_single_spawn","max_spawn","time_to_spawn","unit_state_spawn","max_spawn_distance","spawn_type","can_spawn_when_visible","defend_radius"]
    return entity(reader,archive,member,f"units/ground/{name}",keys,["base_blueprint","LuaDesc","script","UnitsSpawnerDesc","blueprint","amount_on_single_spawn","max_spawn","time_to_spawn","spawn_type","can_spawn_when_visible","defend_radius"],"spawner declaration")

def target_member(target: str) -> str:
    return "entities/units/ground/"+target.rsplit("/",1)[-1]+".ent"

def target(reader: Reader, target_name: str) -> dict:
    member=target_member(target_name); raw,loc=reader.get("00_win_data.zip",member); text=raw.decode("utf-8","replace")
    lines,start,end=block(text,target_name)
    keys=["base_blueprint","script","health","max_health","type","blueprint","time_to_hatch","unit_state_spawn"]
    return {"id":target_name,"locator":loc,"definition":{"start_line":start,"end_line":end},"fields":fields(lines,keys),"context":context(lines,["base_blueprint","LuaDesc","script","HealthDesc","health","max_health","TypeDesc","type","EggDesc","blueprint","time_to_hatch"]),"role":"exact target or egg declaration"}

def variant(reader: Reader, target_name: str, suffix: str) -> dict:
    name=target_name+suffix; member=target_member(name)
    try:
        return target(reader,name)
    except (KeyError, StopIteration):
        # Egg variants are often nested in the base egg member rather than
        # stored as a same-named ZIP member. Preserve that exact context.
        try:
            base_member=target_member(target_name)
            return target(reader,name) if member == base_member else entity(reader,"00_win_data.zip",base_member,name,["base_blueprint","script","health","max_health","type","blueprint","time_to_hatch","unit_state_spawn"],["name ","base_blueprint","LuaDesc","script","HealthDesc","health","max_health","TypeDesc","type","EggDesc","blueprint","time_to_hatch"],"exact nested variant declaration")
        except (KeyError, StopIteration):
            return {"id":name,"present":False,"reason":"exact selected member/definition not found"}

def script(reader: Reader, archive: str, member: str, label: str, windows: list[tuple[int,int]]) -> dict:
    raw,loc=reader.get(archive,member); lines=raw.decode("utf-8","replace").splitlines(); selected=[]
    for a,b in windows: selected += [{"line":i,"text":lines[i-1]} for i in range(a,min(b,len(lines))+1)]
    return {"id":label,"locator":loc,"line_count":len(lines),"selected_context":selected,"role":"small legal source context; full member excluded"}

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--game-root",type=Path,required=True); ap.add_argument("--output-dir",type=Path,required=True); args=ap.parse_args()
    out=args.output_dir.resolve(); out.mkdir(parents=True,exist_ok=True); root=args.game_root.resolve()
    with Reader(root) as r:
        spawners=[spawner(r,n) for n in SPAWNERS]
        rows=[]; targets=[]
        for s in spawners:
            base=s["fields"].get("blueprint",{}).get("native_token","").strip('"'); base_obj=target(r,base); targets.append(base_obj)
            variants=[variant(r,base,suf) for suf in ("_alpha","_ultra")]
            rows.append({"spawner":s,"target":base_obj,"variants":variants,"exact_variant_presence":{v["id"]:v.get("present",True) for v in variants}})
        deaths=[]
        for stem,base_name in DEATH_ENTITIES:
            member=f"entities/units/ground/{stem}.ent"; name=f"units/ground/{base_name}"
            try:
                deaths.append(entity(r,"00_win_data.zip",member,name,["base_blueprint","script","loot_award"],["name ","base_blueprint","LuaDesc","script","LootDesc","loot_award"],"death/drop declaration"))
            except KeyError:
                deaths.append({"id":name,"member":member,"present":False})
        scripts=[script(r,*spec) for spec in SCRIPT_SPECS]
        steel=entity(r,"00_win_data.zip","entities/items/loot/resources/shard_steel.ent","items/loot/resources/shard_steel_item",["type_produced","initial_amount","item_bp","script"],["ResourceComponent","type_produced","initial_amount","InventoryItemDesc","item_bp","LuaDesc","script"],"held-out resource item")
        source_index={}
        for a in ("00_win_data.zip","03_win_data.zip"):
            st=(root/"packs"/a).stat(); source_index[a]={"bytes":st.st_size,"qualification":"container metadata only; member locators carry evidence"}
        manifest=root.parent.parent/"appmanifest_780310.acf"; mraw=manifest.read_bytes(); mtxt=mraw.decode("utf-8","replace"); bm=re.search(r'"buildid"\s+"([0-9]+)"',mtxt)
    result={"schema":"ggk.t21.cross-mechanism-r3.native-observations","status":"bounded_cross_mechanism_native_projection_ready","revision":{"appid":APPID,"buildid":bm.group(1) if bm else None,"manifest_sha256":h(mraw),"matches_expected":bool(bm and bm.group(1)==BUILDID and h(mraw)==MANIFEST_SHA)},"archive_fingerprints":source_index,"reused_inputs":{"prior_r2_return":"local persisted SOURCE_OBSERVATIONS.json; no broad rerun","prior_receiver_review":"09024d024a9d5bdb34aef6c1a902751f51c74377"},"spawner_rows":rows,"death_drop_rows":deaths,"held_out_resource":steel,"scripts":scripts,"counts":{"spawner_rows":len(rows),"egg_rows":sum(1 for x in rows if x["spawner"]["fields"].get("spawn_type",{}).get("native_token")=="\"egg\""),"target_rows":len(targets),"death_drop_rows":len(deaths),"support_scripts":len(scripts)},"limits":["Exact variant definitions and fields are source-visible; effective IsBlueprintExist, loader precedence and runtime replacement remain unknown.","LootDesc is an engine-facing award declaration; no explicit item blueprint target was inferred from its award token.","gnerot resource production ends at source-visible DrillResourceFromVein/ChangeToDynamic calls; the returned resource identity and engine item lifecycle remain unknown.","FlyItemToInventory and PickedUpItemRequest are separate source-visible boundaries; their engine connection is not claimed.","No game execution, Lua execution, gameplay observation or restricted original publication."]}
    (out/"NATIVE_OBSERVATIONS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],**result["counts"]},ensure_ascii=False,indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())

