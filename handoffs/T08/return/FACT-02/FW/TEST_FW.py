"""Synthetic seam tests, not real game evidence."""
import unittest, tempfile, zipfile, hashlib
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
from PIPELINE import construct
from GAME import build, Knowledge
from APP import App
from COMMON import seal
from RIFT_ADAPTER import acquire
from ANALYZE import analyze

def entity(name,c,steel=None):
    resources='carbonium "'+str(c)+'"\n'
    if steel is not None: resources+='steel "'+str(steel)+'"\n'
    return '''EntityBlueprint
{
name "buildings/test/'''+name+'''"
BuildingDesc
{
name "'''+name+'''"
bp "buildings/test/'''+name+'''"
category "test"
require "headquarters"
costs
{
BuildingCostInfo
{
name "default"
building_time 10
building_cost
{
'''+resources+'''}
}
}
}
LuaDesc
{
script "fixture.lua"
}
}
'''

class TestFramework(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"steamapps"/"common"/"fixture"
        (self.root/"packs").mkdir(parents=True)
        raw=b'"appid" "780310"\n"buildid" "123"\n'
        (self.root.parent.parent/"appmanifest_780310.acf").write_bytes(raw)
        with zipfile.ZipFile(self.root/"packs"/"fixture.zip","w") as z:
            z.writestr("entities/buildings/test/a.ent",entity("a",91,17))
            z.writestr("entities/buildings/test/b.ent",entity("b",43))
        self.requests=[dict(game_root=self.root,archive="fixture.zip",object_name=n,expected_appid="780310",expected_buildid="123",expected_manifest_sha256=hashlib.sha256(raw).hexdigest()) for n in ("a","b")]
        self.acq,self.ana,self.view,self.app=construct(self.requests)
    def test_sa(self):
        self.assertEqual(self.acq[0]["kind"],"acquisition")
        self.assertEqual(self.ana[0]["upstream"],[self.acq[0]["id"]])
        bad=deepcopy(self.acq[0]);bad["content"]+=b"x"
        with self.assertRaises(ValueError): analyze(bad)
        bad=deepcopy(self.acq[0]);bad["revision"]["buildid"]="999"
        with self.assertRaises(ValueError): analyze(bad)
    def test_ag(self):
        self.assertEqual(self.view["upstream"],[a["id"] for a in self.ana])
        bad=deepcopy(self.ana[0]);bad["content"]["claims"][0]["token"]='"1"'
        with self.assertRaises(ValueError): build([bad])
        c=bad["content"]; bad=seal("analysis",bad["game"],bad["revision"],c,bad["upstream"])
        with self.assertRaises(ValueError): build([bad])
    def test_ga(self):
        with patch("RIFT_ADAPTER.acquire",side_effect=AssertionError),patch("ANALYZE.analyze",side_effect=AssertionError),patch("zipfile.ZipFile",side_effect=AssertionError):
            self.assertEqual(self.app.query("a","quantity_component","carbonium")["content"]["claims"][0]["token"],'"91"')
            self.assertEqual(self.app.compare("a","b","quantity_component","carbonium")["status"],"greater")
            self.assertEqual(self.app.verify("b","quantity_component","carbonium",'"43"')["status"],"supported")
            self.assertEqual(self.app.explain("a","reference_token","requirement_reference")["status"],"ok")
    def test_replace(self):
        acq,ana,view,app=construct(self.requests,provider=lambda **kw: next(x for x in self.acq if x["request"]["object_name"]==kw["object_name"]))
        self.assertEqual(view,self.view)
    def test_failure(self):
        self.assertEqual(acquire(**{**self.requests[0],"expected_buildid":"wrong"})["status"],"rejected")
        self.assertEqual(self.app.compare("a","b","quantity_component","steel")["status"],"unknown")
        self.assertEqual(self.app.query("a","quantity_component","carbonium",mode="effective")["status"],"unknown")
        bad=deepcopy(self.ana[0]);bad["contract"]="wrong"
        with self.assertRaises(ValueError): build([bad])
        bad=deepcopy(self.ana[0]);bad["revision"]["buildid"]="999";bad=seal("analysis",bad["game"],bad["revision"],bad["content"],bad["upstream"])
        with self.assertRaises(ValueError): build([bad,self.ana[1]])
    def test_trace(self):
        r=self.app.query("a","quantity_component","carbonium")["content"]["trace"]
        self.assertEqual(r["analysis"],self.ana[0]["id"])
        self.assertEqual(r["observation"]["locator"],self.acq[0]["locator"])
        self.assertEqual(r["claim"]["token"],r["observation"]["native"]["native_token"])
    def test_reverse_and_roles(self):
        self.assertEqual(self.app.compare("b","a","quantity_component","carbonium")["status"],"less")
        self.assertEqual(self.app.compare("a","b","duration_token","duration")["status"],"equal")
        self.assertEqual(self.app.compare("a","b","reference_token","requirement_reference")["status"],"equal")
        self.assertEqual(self.app.verify("a","quantity_component","carbonium",'"43"')["status"],"contradicted")

    def test_application_contract(self):
        from COMMON import fingerprint
        for mode,status in (("invalid","unsupported"),("effective","unknown"),("native","ok")):
            out=self.app.query("a","quantity_component","carbonium",mode=mode)
            self.assertEqual(out["status"],status)
            self.assertEqual(out["id"],fingerprint({k:v for k,v in out.items() if k!="id"}))
            self.assertEqual(out["upstream"],[self.view["id"]])
        self.assertEqual(self.app.query("a","bad","carbonium")["status"],"unsupported")
        self.assertEqual(self.app.query("a","quantity_component","carbonium",context="other")["status"],"unsupported")
        self.assertEqual(self.app.query(None,"quantity_component","carbonium")["status"],"rejected")
        self.assertEqual(self.app.verify("a","quantity_component","carbonium",91)["status"],"rejected")
        with patch.object(self.app.k,"retrieve",wraps=self.app.k.retrieve) as spy:
            self.assertEqual(self.app.compare("a","a","quantity_component","carbonium")["status"],"equal")
            self.assertEqual(spy.call_count,1)
    def test_complete_trace(self):
        trace=self.app.query("a","quantity_component","carbonium")["content"]["trace"]
        self.assertEqual(trace["acquisition"],self.acq[0]["id"])
        self.assertEqual(trace["rule"],self.ana[0]["content"]["rules"][trace["claim"]["rule"]])
        self.assertEqual(trace["analysis"],self.ana[0]["id"])
        for key,value in (("context","wrong"),("qualification","supported"),("observation","missing")):
            bad=deepcopy(self.ana[0]);bad["content"]["claims"][0][key]=value
            bad=seal("analysis",bad["game"],bad["revision"],bad["content"],bad["upstream"])
            with self.assertRaises(ValueError): build([bad])
    def test_new_framework_regression(self):
        # Independent synthetic expectations, not old service output as truth.
        for l,r,d,role,status in [("a","b","quantity_component","carbonium","greater"),("b","a","quantity_component","carbonium","less"),("a","b","quantity_component","steel","unknown"),("a","b","duration_token","duration","equal"),("a","b","reference_token","requirement_reference","equal")]:
            self.assertEqual(self.app.compare(l,r,d,role)["status"],status)
        self.assertEqual(self.app.verify("b","quantity_component","steel",'"0"')["status"],"unknown")
        self.assertEqual(self.app.verify("a","quantity_component","carbonium",'"91"')["status"],"supported")
        self.assertEqual(self.app.verify("a","quantity_component","carbonium",'"43"')["status"],"contradicted")
        self.assertEqual(self.app.explain("b","quantity_component","steel")["status"],"unknown")
        self.assertEqual(self.app.explain("a","reference_token","script_reference")["status"],"ok")
        self.assertEqual(self.app.query("missing","quantity_component","carbonium")["status"],"unknown")
        self.assertEqual(self.app.compare("a","b","quantity_component","carbonium",mode="effective")["status"],"unknown")
        # Actual duplicate field injection, not a guessed expected answer.
        with zipfile.ZipFile(self.root/"packs"/"duplicate.zip","w") as z:
            z.writestr("entities/buildings/test/a.ent",entity("a",91).replace('carbonium "91"','carbonium "91"\ncarbonium "92"'))
        _,_,_,app=construct([{**self.requests[0],"archive":"duplicate.zip"}])
        self.assertEqual(app.query("a","quantity_component","carbonium")["status"],"ambiguous")
        self.assertEqual(app.verify("a","quantity_component","carbonium",'"91"')["status"],"ambiguous")

if __name__=="__main__": unittest.main()

