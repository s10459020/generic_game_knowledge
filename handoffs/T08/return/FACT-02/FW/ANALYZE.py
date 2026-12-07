"""RiftBreaker-specific semantic mappings; consumes acquired bytes only."""
from RIFT_ADAPTER import _parse_native, _sha256
from COMMON import VERSION, seal, DEFINITIONS, fingerprint
RULES = {
 "rift.cost": {"version":"1","source":"BuildingDesc/costs/BuildingCostInfo/default/building_cost","definition":"quantity_component","failure":"retain unknown"},
 "rift.time": {"version":"1","source":"BuildingCostInfo/building_time","definition":"duration_token","failure":"retain unknown"},
 "rift.require": {"version":"1","source":"BuildingDesc/require","definition":"reference_token","failure":"retain unknown"},
 "rift.script": {"version":"1","source":"LuaDesc/script","definition":"reference_token","failure":"retain unknown"},
}
def analyze(acq):
    if acq.get("status")!="ok": return acq
    if acq.get("contract")!=VERSION or acq.get("kind")!="acquisition" or acq.get("game")!="riftbreaker":
        raise ValueError("wrong acquisition contract")
    if acq.get("id")!=fingerprint({k:v for k,v in acq.items() if k not in ("content","id")}):
        raise ValueError("acquisition metadata integrity mismatch")
    if not acq.get("revision") or acq["source_spec"].get("id")!="rift.steam.zip":
        raise ValueError("unqualified source")
    loc=acq["locator"]
    if _sha256(acq["content"])!=loc["sha256"] or len(acq["content"])!=loc["bytes"]:
        raise ValueError("native integrity mismatch")
    r=_parse_native(acq["content"],loc["archive"],loc["member"],loc["occurrence"],loc["central_index_0"])
    if r["status"]!="ok": return r
    name=r["identity"]["object_name_native"]["native_token"].strip('"')
    if acq["request"].get("object_name") and acq["request"]["object_name"]!=name:
        return {"status":"error","diagnostic":"object identity mismatch"}
    obs=[]; claims=[]
    def add(rule, role, entry, parent):
        oid="obs:"+str(len(obs))
        definition=RULES[rule]["definition"]
        obs.append({"id":oid,"native":entry,"parent":parent,"locator":loc})
        claims.append({"id":"claim:"+str(len(claims)),"definition":definition,"role":role,
                       "token":entry["native_token"],"presence":"present","qualification":"observed",
                       "context":"default","observation":oid,"rule":rule,"rule_version":RULES[rule]["version"]})
    cfg=r["configuration"]
    for entry in cfg["resources"]: add("rift.cost",entry["native_key"],entry,cfg["building_cost_block"])
    if "native_token" in cfg["building_time"]: add("rift.time","duration",cfg["building_time"],cfg["entry_block"])
    for entry in r["qualifications"]: add("rift.require","requirement_reference",entry,r["identity"]["block"])
    for entry in r["references"]: add("rift.script","script_reference",entry,{"container":"LuaDesc"})
    return seal("analysis",acq["game"],acq["revision"],{"object":{"name":name,"local_id":loc["archive"]+":"+loc["member"]+":"+str(loc["occurrence"]),"type":"building","native_identity":r["identity"]},"context":"default","claims":claims,"observations":obs,"rules":RULES,"unknowns":r["unknowns"],"locator":loc},[acq["id"]])
