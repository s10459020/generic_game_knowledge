from __future__ import annotations

import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import ENERGY_COLLAB_R2_ENGINE as E

ROOT = Path(os.environ.get("GGK_GAME_ROOT", r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker"))


class R2Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = E.run(ROOT)

    def test_revision_and_all_extra_locators(self):
        self.assertEqual(self.result["revision"]["buildid"], "22623738")
        self.assertEqual(len(self.result["source_index"]["r2_extra"]), len(E.EXTRA_TARGETS))
        self.assertTrue(all(x["locator"]["bytes"] > 0 for x in self.result["source_index"]["r2_extra"]))

    def test_parent_variant_projection(self):
        variants = self.result["observations"]["biomass_variants"]
        p02 = variants["P02"]["definitions"][0]
        p03 = variants["P03"]["definitions"][0]
        self.assertEqual(p02["root_fields"]["base_blueprint"][0]["native_token"], "buildings/energy/plant_biomass_powerplant")
        self.assertEqual(p03["root_fields"]["base_blueprint"][0]["native_token"], "buildings/energy/plant_biomass_powerplant_lvl_2")
        self.assertEqual(p02["resource_converter"]["rows"][-1]["value_token"], '"150"')
        self.assertEqual(p03["resource_converter"]["rows"][-1]["value_token"], '"200"')
        self.assertEqual(p02["building_desc"]["default_cost"]["fields"]["building_time"][0]["native_token"], "10")
        self.assertEqual(p03["building_desc"]["default_cost"]["fields"]["building_time"][0]["native_token"], "10")

    def test_reference_categories_present(self):
        consumers = self.result["observations"]["consumer_references"]
        self.assertTrue(any("ResourceConverterComponent" in row["terms"] for row in consumers["COMPRESSOR"]["hits"]))
        self.assertTrue(any("IsResourceSupplied" in row["terms"] for row in consumers["RIFT_STATION"]["hits"]))
        self.assertTrue(any("TryDecreaseResourceByEntity" in row["terms"] for row in consumers["HEADQUARTERS"]["hits"]))
        self.assertTrue(any("energy_connector" in row["terms"] for row in consumers["MECH"]["hits"]))

    def test_failure_cases_are_fail_closed(self):
        with self.assertRaises(ValueError):
            E.read_exact(ROOT, "DOES_NOT_EXIST")
        with patch.object(E, "REVISION", {**E.REVISION, "buildid": "wrong"}):
            with self.assertRaises(ValueError):
                E.read_exact(ROOT, "P02")

    def test_public_projection_has_no_bytes_and_qualified_unknowns(self):
        public = E.public(self.result)
        self.assertNotIn("native_bytes", json.dumps(public, ensure_ascii=False))
        self.assertIn("network adjacency remain unresolved", json.dumps(public, ensure_ascii=False))
        self.assertIn("TryDecreaseResourceByEntity", json.dumps(public, ensure_ascii=False))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(R2Acceptance)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = {"status": "pass" if result.wasSuccessful() else "fail", "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "source_revision": E.REVISION, "ids": ["test_revision_and_all_extra_locators", "test_parent_variant_projection", "test_reference_categories_present", "test_failure_cases_are_fail_closed", "test_public_projection_has_no_bytes_and_qualified_unknowns"]}
    Path("ENERGY_COLLAB_R2_TEST_OUTPUT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raise SystemExit(0 if result.wasSuccessful() else 1)
