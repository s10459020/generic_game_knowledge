from __future__ import annotations

import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import ENERGY_COLLAB_ENGINE as E


ROOT = Path(os.environ.get("GGK_GAME_ROOT", r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker"))


class EnergyCollabAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.acq, cls.analysis, cls.game, cls.app = E.pipeline(ROOT)

    def test_source_revision_and_fingerprints(self):
        self.assertEqual(len(self.acq), len(E.TARGETS))
        for acq in self.acq:
            loc = acq["content"]["locator"]
            spec = E.TARGETS[loc["source_id"]]
            self.assertEqual((loc["central_index_0"], loc["bytes"], loc["sha256"]), spec[2:])
            self.assertTrue(acq["native_bytes"])

    def test_native_converter_and_storage_observations(self):
        obs = {x["source_id"]: x for x in self.analysis["content"]["observations"]}
        k_rows = obs["K00"]["converter"]["rows"]
        p_rows = obs["P00"]["converter"]["rows"]
        self.assertIn({"direction": "in", "resource": "energy", "value_token": '"20"', "line": {"resource": 40, "value": 41}, "block_lines": [39, 42]}, k_rows)
        self.assertIn({"direction": "in", "resource": "carbon_vein", "value_token": '"1"', "line": {"resource": 46, "value": 47}, "block_lines": [45, 48]}, k_rows)
        self.assertIn({"direction": "out", "resource": "energy", "value_token": '"100"', "line": {"resource": 49, "value": 50}, "block_lines": [48, 51]}, p_rows)
        self.assertEqual(obs["P00"]["storage"][0]["resource"], "energy")
        self.assertEqual(obs["P00"]["storage"][0]["max_token"], '"100"')
        self.assertEqual(obs["K00"]["converter"]["direct_fields"]["priority"][0]["native_token"], "4")
        self.assertEqual(obs["P00"]["converter"]["direct_fields"]["priority"][0]["native_token"], "9")
        self.assertEqual(obs["P00"]["converter"]["direct_fields"]["reset_interval"][0]["native_token"], "0.5")

    def test_joint_candidate_is_not_runtime_claim(self):
        joint = self.app.operation("joint_supply_candidate")
        self.assertEqual(joint["status"], "candidate")
        self.assertIn("connectivity", joint["content"]["blocked_by"])
        self.assertEqual(self.app.operation("net_rate")["status"], "unknown")
        self.assertIn("units", self.app.operation("net_rate")["content"]["qualification"])

    def test_consumer_scan_and_negative_evidence(self):
        terms = self.app.operation("consumer_evidence")["content"]["evidence"]["selected_terms"]
        self.assertIn("BuildingPoweredEvent", terms)
        self.assertIn("BuildingResourceMissingEvent", terms)
        self.assertNotIn("ResourceConverter", terms)

    def test_game_app_no_source_or_analyze_call(self):
        with patch.object(E.Source, "acquire", side_effect=AssertionError("Source called")), patch.object(E, "analyze", side_effect=AssertionError("Analyze called")):
            self.assertEqual(self.app.operation("describe_K_P")["status"], "observed")
            self.assertEqual(self.app.operation("joint_supply_candidate")["status"], "candidate")

    def test_serializable_view_and_public_no_bytes(self):
        rebuilt = E.GameView([self.analysis]).view
        public = E.public(rebuilt)
        self.assertNotIn("native_bytes", json.dumps(public, ensure_ascii=False))
        self.assertEqual(rebuilt["id"], self.game.view["id"])

    def test_rejects_wrong_fixed_revision(self):
        with patch.object(E, "REVISION", {**E.REVISION, "buildid": "wrong"}):
            with self.assertRaises(ValueError):
                E.Source.acquire(ROOT, "K00")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EnergyCollabAcceptance)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = {"status": "pass" if result.wasSuccessful() else "fail", "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "ids": ["test_consumer_scan_and_negative_evidence", "test_game_app_no_source_or_analyze_call", "test_joint_candidate_is_not_runtime_claim", "test_native_converter_and_storage_observations", "test_rejects_wrong_fixed_revision", "test_serializable_view_and_public_no_bytes", "test_source_revision_and_fingerprints"], "source_revision": E.REVISION}
    Path("ENERGY_COLLAB_TEST_OUTPUT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raise SystemExit(0 if result.wasSuccessful() else 1)
