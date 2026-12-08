import json
import os
import tempfile
import unittest
from pathlib import Path

from mvp.function_first_mvp import (
    HISTORICAL_QUESTION,
    REVISION,
    BoundedSource,
    Workspace,
    WorkspaceError,
    historical_seed,
)


class FunctionFirstMvpTests(unittest.TestCase):
    def test_historical_question_and_changed_question_are_reusable(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(Path(tmp) / "ws", "riftbreaker", "top-level research")
            historical_seed(ws)
            first = ws.app_run(HISTORICAL_QUESTION)
            self.assertEqual(first["status"], "conditional")
            self.assertIsNone(first["answer"])
            changed = ws.app_run("Can one biomass powerplant supply one carbonium factory?")
            self.assertEqual(changed["status"], "conditional")
            self.assertTrue(changed["matches"])
            self.assertTrue(all(x["evidence"] for x in changed["matches"]))
            ws.save()
            restored = Workspace.load(Path(tmp) / "ws", expected_scope="riftbreaker")
            self.assertEqual(restored.status()["results"], 2)

    def test_scope_revision_and_conflict_are_rejected_without_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            ws = Workspace.create(root, "fixture", "bounded source")
            before = ws.snapshot_digest()
            with self.assertRaises(WorkspaceError):
                Workspace.load(root, expected_scope="other")
            with self.assertRaises(WorkspaceError):
                Workspace.load(root, expected_revision="wrong")
            record = {"id": "same", "kind": "claim", "scope": "fixture", "revision": REVISION, "content": {"v": 1}, "qualification": "candidate", "evidence": []}
            ws.add_record(record)
            with self.assertRaises(WorkspaceError):
                ws.add_record({**record, "content": {"v": 2}})
            self.assertNotEqual(before, ws.snapshot_digest())
            ws.save()
            reloaded = Workspace.load(root)
            self.assertEqual(len(reloaded.state["records"]["candidate"]), 1)

    def test_bounded_source_fixture_enumerate_locator_block_and_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "fixture"
            root.mkdir()
            (root / "a.ent").write_bytes(b"alpha\ncarbonium\nomega\n")
            (root / "nested").mkdir()
            (root / "nested" / "b.rt").write_bytes(b"basic_structures\n")
            source = BoundedSource(root, max_files=10, max_bytes=64)
            listing = source.enumerate()
            self.assertEqual(listing["count"], 2)
            located = source.locate("carbonium")
            self.assertEqual(located["status"], "unknown")  # locator is path-based, not content search
            self.assertEqual(source.locate("a.ent")["hits"][0]["occurrence"], 1)
            block = source.read_block("a.ent", 0, 8)
            self.assertEqual(block["text"], "alpha\nca")
            with self.assertRaises(WorkspaceError):
                source.read_block("../outside", 0, 1)
            with self.assertRaises(WorkspaceError):
                source.read_block("a.ent", 0, 65)
            if hasattr(os, "symlink"):
                link = root / "escape"
                try:
                    link.symlink_to(Path(tmp), target_is_directory=True)
                except (OSError, NotImplementedError):
                    pass
                else:
                    with self.assertRaises(WorkspaceError):
                        source.enumerate("escape")

    def test_unsearched_does_not_become_absence_and_failed_app_write_is_visible(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(Path(tmp) / "ws", "fixture", "question")
            result = ws.app_run("unknown object not in the seed")
            self.assertEqual(result["status"], "insufficient_evidence")
            self.assertIsNone(result["answer"])
            query = ws.query("unknown object")
            self.assertTrue(query["unsearched_is_not_absence"])
            self.assertEqual(len(ws.state["app"]["demands"]), 1)


if __name__ == "__main__":
    unittest.main()

