from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import ENGINE as E

GAME_ROOT = Path(os.environ.get("GGK_GAME_ROOT", "."))


def fixture_entity(native_name: str, short_name: str, carbon: str | None = '"1"', steel: str | None = None, *, shard: bool = False) -> str:
    cost = "" if carbon is None else f"carbonium {carbon}\n"
    if steel is not None:
        cost += f"steel {steel}\n"
    return ("EntityBlueprint\n{\n"
            f"name \"{native_name}\"\nBuildingDesc\n{{\n"
            f"name \"{short_name}\"\nbp \"{native_name}\"\ncategory \"resources\"\nrequire \"headquarters\"\ncosts\n{{\n"
            f"BuildingCostInfo\n{{\nname \"default\"\nbuilding_time 10\nbuilding_cost\n{{\n{cost}}}\n}}\n}}\n}}\n"
            "LuaDesc\n{\nscript \"lua/test.lua\"\n}\n}\n")


class MSRC02Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.acq, cls.analyses, cls.view, cls.app = E.pipeline(GAME_ROOT)
        cls.loc = {a["content"]["locator"]["archive"]: a["content"]["locator"] for a in cls.acq}
        cls.k00 = next(a["content"]["locator"] for a in cls.acq if a["content"]["locator"]["archive"] == "00_win_data.zip" and "resources/carbonium" in a["content"]["locator"]["member"])
        cls.k03 = next(a["content"]["locator"] for a in cls.acq if a["content"]["locator"]["archive"] == "03_win_data.zip")
        cls.p00 = next(a["content"]["locator"] for a in cls.acq if "plant_biomass" in a["content"]["locator"]["member"])
        cls.kname = "buildings/resources/carbonium_factory"
        cls.pname = "buildings/energy/plant_biomass_powerplant"

    def test_M01_real_source(self):
        self.assertEqual(len(self.acq), 3)
        for a in self.acq:
            loc = a["content"]["locator"]
            expected = E.EXPECTED[(loc["archive"], loc["member"])]
            self.assertEqual({k: loc[k] for k in expected}, expected)
            self.assertTrue(a["native_bytes"])
        self.assertEqual(len({a["id"] for a in self.acq}), 3)

    def test_M02_definition_occurrences(self):
        defs = self.view["content"]["definitions"]
        self.assertEqual(len(defs), 5)
        roots = {}
        for d in defs.values(): roots.setdefault(d["acquisition_id"], []).append(d)
        self.assertEqual(sorted(len(v) for v in roots.values()), [1, 2, 2])
        self.assertEqual(sum(d["role"] == "shard_candidate" for d in defs.values()), 2)
        self.assertEqual(sum(d["role"] == "building_candidate" for d in defs.values()), 3)
        self.assertTrue(all(d["root"]["line_end"] >= d["root"]["line_start"] for d in defs.values()))

    def test_M03_candidate_identity(self):
        groups = self.view["content"]["candidate_groups"]
        by_name = {g["native_name"]: g for g in groups.values()}
        self.assertEqual(len(groups), 3)
        self.assertEqual(len(by_name[self.kname]["candidate_definition_ids"]), 2)
        self.assertEqual(len(by_name[self.kname + "_shard"]["candidate_definition_ids"]), 2)
        self.assertEqual(len(by_name[self.pname]["candidate_definition_ids"]), 1)
        self.assertNotEqual(by_name[self.kname]["id"], by_name[self.pname]["id"])
        self.assertEqual(by_name[self.kname]["runtime_identity"], "unclaimed")

    def test_M04_native_claims(self):
        claims = list(self.view["content"]["claims"].values())
        def vals(field, name):
            ids = set(next(g for g in self.view["content"]["candidate_groups"].values() if g["native_name"] == name)["candidate_definition_ids"])
            return [c["token"] for c in claims if c["field"] == field and c["definition_id"] in ids]
        self.assertEqual(vals("carbonium", self.kname), ['"50"', '"50"'])
        self.assertEqual(vals("building_time", self.kname), ["10", "10"])
        self.assertEqual(vals("carbonium", self.pname), ['"100"'])
        self.assertEqual(vals("steel", self.pname), ['"20"'])
        self.assertEqual(vals("require", self.kname), ['"headquarters"', '"headquarters"'])
        self.assertEqual(vals("script", self.kname), ['"lua/buildings/resources/carbonium_factory.lua"', '"lua/buildings/resources/carbonium_factory.lua"'])
        self.assertEqual(vals("quicksand", self.kname), ['"0"'])

    def test_M05_adjudication(self):
        k = self.app.query(self.kname, "carbonium")
        p = self.app.query(self.pname, "carbonium")
        self.assertEqual(k["result_status"], "observed_agreement")
        self.assertEqual(k["content"]["candidate_count"], 2)
        self.assertEqual(len(k["content"]["claims"]), 2)
        self.assertEqual(p["result_status"], "observed")
        self.assertEqual(self.app.query(self.kname, "carbonium", mode="effective")["result_status"], "unknown")
        self.assertEqual(self.app.query(self.kname, "quicksand")["result_status"], "observed_difference")

    def test_M06_game_app_without_upstream(self):
        with patch.object(E.Source, "acquire", side_effect=AssertionError("Source called")), patch.object(E, "analyze", side_effect=AssertionError("Analyze called")), patch.object(E.zipfile, "ZipFile", side_effect=AssertionError("Zip called")):
            self.assertEqual(self.app.query(self.kname, "carbonium")["result_status"], "observed_agreement")
            self.assertEqual(self.app.query({"archive": "03_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1}, "quicksand")["content"]["claim"]["token"], '"0"')
            self.assertEqual(self.app.query({"archive": "00_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1}, "quicksand")["result_status"], "unknown")
            self.assertEqual(self.app.compare({"archive": "00_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1}, {"archive": "03_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1}, "carbonium")["result_status"], "equal")
            self.assertEqual(self.app.compare(self.pname, self.kname, "carbonium")["result_status"], "greater")
            self.assertEqual(self.app.verify(self.kname, "carbonium", '"50"')["result_status"], "supported")
            self.assertEqual(self.app.verify(self.kname, "carbonium", '"80"')["result_status"], "contradicted")
            self.assertIn(self.app.explain(self.kname, "quicksand")["result_status"], {"observed_difference", "observed"})

    def test_M07_rejection_and_unknown(self):
        wrong_version = E.Source.acquire(GAME_ROOT, "00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", requested_buildid="wrong")
        wrong_member = E.Source.acquire(GAME_ROOT, "00_win_data.zip", "entities/buildings/resources/does_not_exist.ent", expected={})
        self.assertEqual(wrong_version["status"], "rejected")
        self.assertEqual(wrong_member["status"], "rejected")
        self.assertEqual(self.app.query(self.kname, "carbonium", mode="effective_payment")["result_status"], "unknown")

    def _fixture_root(self):
        td = tempfile.TemporaryDirectory()
        root = Path(td.name) / "steamapps" / "common" / "Riftbreaker"
        (root / "packs").mkdir(parents=True)
        manifest = (GAME_ROOT.parent.parent / "appmanifest_780310.acf").read_bytes()
        (root.parent.parent / "appmanifest_780310.acf").write_bytes(manifest)
        return td, root

    def test_M08_synthetic_seams(self):
        td, root = self._fixture_root()
        self.addCleanup(td.cleanup)
        pack = root / "packs" / "00_win_data.zip"
        body1 = fixture_entity("buildings/same/object", "object", '"1"')
        body2 = fixture_entity("buildings/same/object", "object", '"2"')
        body_short_a = fixture_entity("buildings/a/object", "object", '"3"')
        body_short_b = fixture_entity("buildings/b/object", "object", '"3"')
        body_missing = fixture_entity("buildings/missing/object", "object", None)
        with zipfile.ZipFile(pack, "w") as z:
            z.writestr("entities/buildings/same/object.ent", body1)
            z.writestr("entities/buildings/same/object.ent", body2)
            z.writestr("entities/buildings/same/bytes-a.ent", fixture_entity("buildings/same/bytes", "bytes", '"4"'))
            z.writestr("entities/buildings/same/bytes-b.ent", fixture_entity("buildings/same/bytes", "bytes", '"4"'))
            z.writestr("entities/buildings/a/object.ent", body_short_a)
            z.writestr("entities/buildings/b/object.ent", body_short_b)
            z.writestr("entities/buildings/missing/object.ent", fixture_entity("buildings/missing/object", "object", '"5"'))
            z.writestr("entities/buildings/missing/object.ent", body_missing)
        def get(member, occurrence=1, context="native_declared:default"):
            return E.Source.acquire(root, "00_win_data.zip", member, occurrence, expected={}, request_context=context)
        same1 = get("entities/buildings/same/object.ent")
        same2 = get("entities/buildings/same/object.ent", 2)
        bytes1 = get("entities/buildings/same/bytes-a.ent")
        bytes2 = get("entities/buildings/same/bytes-b.ent")
        self.assertEqual(bytes1["content"]["locator"]["sha256"], bytes2["content"]["locator"]["sha256"])
        self.assertNotEqual(bytes1["content"]["locator"]["member"], bytes2["content"]["locator"]["member"])
        tampered = copy.deepcopy(same1); tampered["native_bytes"] = tampered["native_bytes"].replace(b'carbonium "1"', b'carbonium "9"')
        self.assertEqual(E.analyze(tampered)["status"], "rejected")
        analyses = [E.analyze(x) for x in [same1, same2, bytes1, bytes2, get("entities/buildings/a/object.ent"), get("entities/buildings/b/object.ent"), get("entities/buildings/missing/object.ent"), get("entities/buildings/missing/object.ent", 2)]]
        self.assertTrue(all(a["status"] == "ok" for a in analyses))
        v = E.build_view(E.adjudicate(analyses))
        app = E.App(v)
        self.assertEqual(app.query("buildings/same/object", "carbonium")["result_status"], "observed_difference")
        self.assertNotIn('"0"', json.dumps(app.query("buildings/missing/object", "carbonium")))
        self.assertEqual(app.query("buildings/a/object", "carbonium")["result_status"], "observed")
        self.assertEqual(app.query("buildings/b/object", "carbonium")["result_status"], "observed")
        alt = get("entities/buildings/same/object.ent", 1, "synthetic:alternate")
        av = E.App(E.build_view(E.adjudicate([E.analyze(same1), E.analyze(alt)])))
        self.assertEqual(av.query("buildings/same/object", "carbonium", context="native_declared:default")["result_status"], "observed")
        self.assertEqual(av.query("buildings/same/object", "carbonium", context="synthetic:alternate")["result_status"], "observed")

    def test_M09_integrity_trace_and_replay(self):
        a = copy.deepcopy(self.analyses[0])
        a["content"]["claims"][0]["observation_id"] = "missing"
        a["id"] = E.digest({k: v for k, v in a.items() if k != "id"})
        with self.assertRaises(ValueError): E.build_view(E.adjudicate([a]))
        cross = copy.deepcopy(self.analyses[0]); cross["revision"] = {**E.REVISION, "buildid": "other"}; cross["id"] = E.digest({k: v for k, v in cross.items() if k != "id"})
        with self.assertRaises(ValueError): E.build_view(E.adjudicate([cross]))
        with self.assertRaises(ValueError): E.build_view(E.adjudicate([self.analyses[0], self.analyses[0]]))
        trace = self.app.query(self.kname, "carbonium")["content"]["traces"][0]
        self.assertEqual(trace["claim"]["observation_id"], trace["observation_id"])
        self.assertIn("archive", trace["locator"])
        self.assertEqual(set(g["native_name"] for g in self.view["content"]["candidate_groups"].values()), {self.kname, self.kname + "_shard", self.pname})

    def test_M10_fact02_regression(self):
        local_root = Path(__file__).parent
        candidates = [(local_root / "fact02_fw_work", "TEST_FW.py"), (local_root / "fact02_r1_work", "TEST_R1.py")]
        if not candidates[0][0].is_dir():
            repo_root = Path(__file__).resolve().parents[4]
            candidates = [(repo_root / "handoffs" / "T08" / "return" / "FACT-02" / "FW", "TEST_FW.py"), (repo_root / "handoffs" / "T08" / "return" / "FACT-02" / "R1", "TEST_R1.py")]
        for cwd, script in candidates:
            proc = subprocess.run(["python", script], cwd=cwd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_M11_serializable_delivery(self):
        raw = json.dumps(self.view, ensure_ascii=False, sort_keys=True)
        rebuilt = E.KnowledgeView(json.loads(raw))
        self.assertEqual(rebuilt.view["id"], self.view["id"])
        self.assertEqual(E.public_acquisition(self.acq[0]).get("native_bytes"), None)
        self.assertEqual(self.app.query(self.kname, "carbonium")["result_status"], "observed_agreement")


def main() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(MSRC02Acceptance)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = {"status": "pass" if result.wasSuccessful() else "fail", "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "ids": [f"M{i:02d}" for i in range(1, 12)]}
    (Path(__file__).parent / "MSRC02_TEST_OUTPUT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__": raise SystemExit(main())
