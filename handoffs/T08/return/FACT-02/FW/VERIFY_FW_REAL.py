"""Real-source FW acceptance against the independent fixed P/K projection."""
import argparse,json
from pathlib import Path
from unittest.mock import patch
from PIPELINE import construct
from COMMON import VERSION

def run(root,expected):
    rev=expected["source_revision"]; cases=expected["cases"]
    requests=[dict(game_root=root,archive="00_win_data.zip",object_name=n,member=c["member"],occurrence=c["occurrence"],expected_appid=rev["appid"],expected_buildid=rev["buildid"],expected_manifest_sha256=rev["manifest_sha256"]) for n,c in cases.items()]
    acq,ana,view,app=construct(requests)
    checks={}; outputs={}
    for i,(n,c) in enumerate(cases.items()):
        a=acq[i]; b=ana[i]
        for k in ("member","occurrence","central_index_0","bytes","sha256"):
            checks[n+":source:"+k]=a["locator"][k]==c[k]
        checks[n+":revision"]=a["revision"]=={"appid":rev["appid"],"buildid":rev["buildid"],"sha256":rev["manifest_sha256"]}
        checks[n+":SA"]=b["upstream"]==[a["id"]]
        checks[n+":AG"]=b["id"] in view["upstream"]
        identity=b["content"]["object"]["native_identity"]
        for field in ("outer_path_native","object_name_native","blueprint_native","category_native"):
            checks[n+":"+field]=identity[field]["native_token"]==c[field]
        checks[n+":identity_block"]=[identity["block"]["line_start"],identity["block"]["line_end"]]==c["native_context"]["building_desc_lines"]
        for cl in b["content"]["claims"]:
            ob=next(o for o in b["content"]["observations"] if o["id"]==cl["observation"])
            if cl["definition"]=="quantity_component":
                checks[n+":cost_parent:"+cl["id"]]=[ob["parent"]["line_start"],ob["parent"]["line_end"]]==c["native_context"]["building_cost_lines"]
            if cl["definition"]=="duration_token":
                checks[n+":time_parent"]=[ob["parent"]["line_start"],ob["parent"]["line_end"]]==c["native_context"]["entry_lines"]
        checks[n+":resources"]=[o["native"] for o in b["content"]["observations"] if o["id"] in {cl["observation"] for cl in b["content"]["claims"] if cl["definition"]=="quantity_component"}]==c["resources"]
        with patch("zipfile.ZipFile",side_effect=AssertionError("App accessed source")),patch("ANALYZE.analyze",side_effect=AssertionError("App invoked analysis")):
            for entry in c["resources"]:
                role=entry["native_key"]; key=n+":"+role
                q=app.query(n,"quantity_component",role)
                outputs[key]=q
                checks[key+":query"]=q["status"]=="ok" and q["content"]["claims"][0]["token"]==entry["native_token"]
                checks[key+":trace"]=q["content"]["trace"]["observation"]["native"]==entry and q["content"]["trace"]["acquisition"]==a["id"] and q["content"]["trace"]["analysis"]==b["id"]
                checks[key+":verify"]=app.verify(n,"quantity_component",role,entry["native_token"])["status"]=="supported"
                checks[key+":contradiction"]=app.verify(n,"quantity_component",role,"INVALID_TOKEN")["status"]=="contradicted"
                checks[key+":explain"]=app.explain(n,"quantity_component",role)["status"]=="ok"
            for definition,role,token,line in [("duration_token","duration",c["building_time"],None),("reference_token","requirement_reference",c["require_native"],c["native_context"]["require_line"]),("reference_token","script_reference",c["script_native"],c["native_context"]["script_line"])]:
                q=app.query(n,definition,role);outputs[n+":"+role]=q
                checks[n+":"+role]=q["status"]=="ok" and q["content"]["claims"][0]["token"]==token and (line is None or q["content"]["trace"]["observation"]["native"]["line"]==line)
    p="plant_biomass_powerplant"; k="carbonium_factory"
    with patch("zipfile.ZipFile",side_effect=AssertionError),patch("ANALYZE.analyze",side_effect=AssertionError):
        for label,l,r,d,role,status in [("carbon",p,k,"quantity_component","carbonium","greater"),("reverse",k,p,"quantity_component","carbonium","less"),("steel",p,k,"quantity_component","steel","unknown"),("time",p,k,"duration_token","duration","equal"),("require",p,k,"reference_token","requirement_reference","equal")]:
            out=app.compare(l,r,d,role);outputs[label]=out;checks[label]=out["status"]==status
        checks["effective"]=app.query(p,"quantity_component","carbonium",mode="effective")["status"]=="unknown"
        checks["missing"]=app.verify(k,"quantity_component","steel",'"0"')["status"]=="unknown"
    # No acquired bytes in exported evidence.
    return {"status":"pass" if all(checks.values()) else "fail","contract":VERSION,"checks":checks,"acquisitions":[{k:v for k,v in a.items() if k!="content"} for a in acq],"analyses":ana,"knowledge":view,"applications":outputs}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--game-root",required=True);p.add_argument("--expected",default=str(Path(__file__).parent.parent/"INDEPENDENT_RAW.json"));a=p.parse_args()
    r=run(a.game_root,json.loads(Path(a.expected).read_text(encoding="utf-8-sig")))
    print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(0 if r["status"]=="pass" else 1)
