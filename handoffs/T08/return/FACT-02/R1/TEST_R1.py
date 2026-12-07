"""Synthetic ZIP regression; no game assets required."""
import tempfile, unittest, zipfile, hashlib
from pathlib import Path
from unittest.mock import patch
import STATIC_WIKI as svc

def entity(name, carbon, steel=None, time="10", require='"hq"', duplicate=False):
    resources = f'carbonium "{carbon}"\n'
    if steel is not None: resources += f'steel "{steel}"\n'
    if duplicate: resources += 'carbonium "999"\n'
    return f'''EntityBlueprint
{{
name "buildings/test/{name}"
BuildingDesc
{{
name "{name}"
bp "buildings/test/{name}"
category "test"
require {require}
costs
{{
BuildingCostInfo
{{
name "default"
building_time {time}
building_cost
{{
{resources}}}
}}
}}
}}
LuaDesc
{{
script "synthetic.lua"
}}
}}
'''
class TestFact02(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.root = base / "common" / "synthetic"
        (self.root / "packs").mkdir(parents=True)
        manifest = b'"appid" "780310"\n"buildid" "123"\n'
        (base / "appmanifest_780310.acf").write_bytes(manifest)
        self.fixed = dict(expected_appid="780310", expected_buildid="123", expected_manifest_sha256=hashlib.sha256(manifest).hexdigest())
        self.a = {"object_name":"a", "occurrence":1}
        self.b = {"object_name":"b", "occurrence":1}
        self.d = {"object_name":"duplicate", "occurrence":1}
        with zipfile.ZipFile(self.root / "packs" / "00_win_data.zip", "w") as z:
            for name, body in [("a",entity("a",17,3)),("b",entity("b",5)),("duplicate",entity("duplicate",9,duplicate=True)),("text",entity("text",4,require='"01"')),("text2",entity("text2",4,require='"1"'))]:
                z.writestr(f"entities/buildings/test/{name}.ent",body)
    def compare(self,left=None,right=None,fields=svc.FACT_FIELDS):
        return svc.compare_sources(self.root,left=self.a if left is None else left,right=self.b if right is None else right,fields=fields,**self.fixed)
    def verify(self, **extra):
        return svc.verify_claim(self.root,{**self.a,"field":"carbonium","expected_raw_token":'"17"',**extra},**self.fixed)
    def test_query(self):
        q=svc.query_source(self.root,**self.a,**self.fixed)
        self.assertEqual(q["status"],"ok")
        self.assertEqual(q["service_version"],"FACT-02-0.2-R1")
        self.assertEqual(q["configuration"]["field_status"]["carbonium"]["entries"][0]["native_token"],'"17"')
    def test_compare(self):
        fields=self.compare()["fields"]
        self.assertEqual([fields[k]["status"] for k in svc.FACT_FIELDS],["greater","unknown","equal","equal"])
        self.assertEqual(self.compare(self.b,self.a)["fields"]["carbonium"]["status"],"less")
    def test_self_reuse(self):
        with patch.object(svc,"_query_fact",wraps=svc._query_fact) as call:
            self.assertEqual(self.compare(self.a,self.a)["fields"]["carbonium"]["status"],"equal")
            self.assertEqual(call.call_count,1)
    def test_revision_constraints(self):
        self.assertEqual(self.compare({**self.a,"source_revision":{"buildid":"999"}})["status"],"rejected")
        self.assertEqual(self.compare(right={**self.b,"source_revision":{"buildid":"999"}})["status"],"rejected")
        self.assertEqual(self.compare(right={**self.b,"source_revision":{"buildid":"123"}})["status"],"ok")
        result=svc.compare_sources(self.root,left={**self.a,"source_revision":{"buildid":"123"}},right={**self.b,"source_revision":{"buildid":"999"}})
        self.assertEqual(result["status"],"rejected")
    def test_verify(self):
        self.assertEqual(self.verify()["status"],"supported")
        self.assertEqual(self.verify(expected_raw_token='"18"')["status"],"contradicted")
        self.assertEqual(self.verify(**self.b,field="steel")["status"],"unknown")
        self.assertEqual(self.verify(mode="effective")["status"],"unknown")
        self.assertEqual(self.verify(source_revision={"buildid":"999"})["status"],"rejected")
        self.assertEqual(self.verify(source_revision={"manifest_sha256":"wrong"})["status"],"rejected")
    def test_duplicate(self):
        self.assertEqual(self.compare(self.d,self.a)["fields"]["carbonium"]["status"],"ambiguous")
        self.assertEqual(self.verify(**self.d)["status"],"ambiguous")
        self.assertEqual(svc.explain_fact(self.root,**self.d,**self.fixed)["status"],"ambiguous")
    def test_invalid(self):
        for sel in ({"object_name":"a","member":"entities/buildings/test/b.ent"}, {"object_name":"a","occurrence":True}, {"object_name":"a","mode":"other"}, {"object_name":"a","configuration":"other"}, {"object_name":"a","archive":"../x.zip"}, {"member":"other.ent"}, {"object_name":"a","source_revision":{"extra":"x"}}):
            with self.subTest(sel=sel):
                self.assertEqual(self.compare(sel)["status"],"rejected")
        self.assertEqual(self.compare(fields="carbonium")["status"],"rejected")
        self.assertEqual(self.compare(fields=["unsupported"])["status"],"rejected")
        self.assertEqual(self.verify(operator="greater")["status"],"rejected")
        self.assertEqual(self.verify(expected_raw_token=17)["status"],"rejected")
        self.assertEqual(self.verify(native_token='"18"')["status"],"rejected")
    def test_explain(self):
        result=svc.explain_fact(self.root,**self.a,**self.fixed)
        self.assertEqual(result["status"],"ok")
        self.assertEqual(result["fact"]["native_token"],'"17"')
        self.assertEqual(result["trace"]["source"]["member"],"entities/buildings/test/a.ent")
        self.assertTrue(any("effective payment" in x for x in result["unknowns"]))
        self.assertEqual(svc.explain_fact(self.root,**self.b,field="steel",**self.fixed)["status"],"unknown")
    def test_text_role(self):
        result=self.compare({"object_name":"text"},{"object_name":"text2"},("require",))
        self.assertEqual(result["fields"]["require"]["status"],"different")
    def test_effective_compare(self):
        self.assertEqual(self.compare({**self.a,"mode":"effective"})["status"],"unknown")
        self.assertEqual(self.compare({**self.a,"mode":"effective"},{**self.b,"source_revision":{"buildid":"999"}})["status"],"rejected")

if __name__ == "__main__":
    unittest.main(verbosity=2)
