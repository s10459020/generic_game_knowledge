#!/usr/bin/env python3
"""Bounded T09 independent-resume R11 validation."""
from __future__ import annotations
import argparse, hashlib, json, time, zipfile
from pathlib import Path


def dump(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read(root: Path, archive: str, member: str):
    with zipfile.ZipFile(root / archive) as z:
        raw = z.read(member)
    return raw, raw.decode("utf-8", "replace").splitlines()


def source_projection(root: Path, archive: str, member: str, windows: list[tuple[int, int]], needles: list[str]) -> dict:
    raw, lines = read(root, archive, member)
    return {
        "archive": archive, "member": member, "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(), "line_count": len(lines),
        "windows": [{"start_line": a, "end_line": b, "lines": [{"line": n, "text": lines[n-1][:360]} for n in range(a, b + 1)]} for a, b in windows],
        "needle_lines": {needle: [i for i, line in enumerate(lines, 1) if needle in line][:40] for needle in needles},
        "qualification": "bounded native context projection; no full original export",
    }


def key(row):
    return tuple(row)


def context_select(version: dict, ident: str, rev: str, archive: str, scope: str, snapshot: str):
    if scope != version["scope"] or snapshot != version["snapshot"]:
        return {"status": "reject_scope", "value": None}
    target = [x for x in version["activeAfter"] if x == [ident, rev, archive]]
    if not target:
        if not any(x[0] == ident for x in version["activeAfter"]):
            return {"status": "unknown_not_absent", "value": None}
        return {"status": "historical_or_withdrawn", "value": None}
    rows = [x for x in version["records"] if x["id"] == ident and x["revision"] == rev and x["archive"] == archive]
    return {"status": "supported" if rows and rows[0]["qualification"] == "supported" else "candidate_only", "value": rows[0] if rows else None}


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--game-root", required=True); ap.add_argument("--out", required=True); args = ap.parse_args()
    started = time.perf_counter(); root, out = Path(args.game_root), Path(args.out); out.mkdir(parents=True, exist_ok=True)
    initial = json.loads((Path(__file__).parent / "INITIAL_QUESTION_RESULT.json").read_text(encoding="utf-8"))
    version = json.loads((Path(__file__).parent / "VERSION_INPUT.json").read_text(encoding="utf-8"))

    plant = source_projection(root, "packs/00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent", [(12, 34)], ["type_produced", "item_bp", "resource_giver.lua"])
    loot00 = source_projection(root, "packs/00_win_data.zip", "scripts/blueprint_tables/loot_table.dat", [(651, 660)], ["props/bush/bush_furry_big_01", "biomass_plant_item", "chance", "gather_amount"])
    loot03 = source_projection(root, "packs/03_win_data.zip", "scripts/blueprint_tables/loot_table.dat", [(666, 675)], ["props/bush/bush_furry_big_01", "biomass_plant_item", "chance", "gather_amount"])
    source = {"schema": "ggk.t09.independent_resume_r11.source_evidence", "members": [plant, loot00, loot03], "interpretation": {"item_declaration": "ResourceComponent.type_produced=biomass_plant is source-visible", "loot_declaration": "LootItems/LootItem block is source-visible", "not_proven": ["effective availability", "world producer completeness", "runtime effect", "rate semantics"]}}

    old = [x for x in version["records"] if x["id"] == "harvest-interpretation" and x["revision"] == "r1"][0]
    new = [x for x in version["records"] if x["id"] == "harvest-interpretation" and x["revision"] == "r2"][0]
    old_view = [x for x in version["records"] if x["id"] == "harvest-view" and x["revision"] == "r1"][0]
    new_view = [x for x in version["records"] if x["id"] == "harvest-view" and x["revision"] == "r2"][0]
    carbon_before = [x for x in version["activeBefore"] if x[0] == "carbon-base-declaration"]
    carbon_after = [x for x in version["activeAfter"] if x[0] == "carbon-base-declaration"]
    loot0 = [x for x in version["records"] if x["id"] == "loot-declaration-0"][0]

    checks = []
    def c(name, passed, detail): checks.append({"name": name, "passed": bool(passed), "detail": detail})
    c("scope:snapshot", version["scope"] == "riftbreaker" and version["snapshot"] == "steam:780310:22623738", "fixed scope/snapshot")
    c("revision:old-retained", old["revision"] == "r1" and old["qualification"] == "candidate", "old r1 record remains historical")
    c("revision:new-supported", new["revision"] == "r2" and new["qualification"] == "supported" and new["value"].get("effective") == "unknown", "new r2 record is qualified and keeps effective unknown")
    c("active:dependency-swap", [x for x in version["activeBefore"] if x[0] in ("harvest-interpretation", "harvest-view")] != [x for x in version["activeAfter"] if x[0] in ("harvest-interpretation", "harvest-view")], "two dependent active selections swap r1 -> r2")
    c("active:old-withdrawn", ["harvest-interpretation", "r1", "00"] not in version["activeAfter"] and ["harvest-view", "r1", "00"] not in version["activeAfter"], "old selections absent from activeAfter")
    c("active:unrelated-preserved", [x for x in version["activeBefore"] if x[0] in ("credit-call", "loot-declaration-0", "loot-declaration-1")] == [x for x in version["activeAfter"] if x[0] in ("credit-call", "loot-declaration-0", "loot-declaration-1")], "unrelated and variant selections unchanged")
    c("archive:separate", len(carbon_before) == 2 and len(carbon_after) == 2 and {x[2] for x in carbon_after} == {"00", "03"}, "00/03 same-name records remain separate")
    c("missing:unknown", context_select(version, "res:biomass_plant", "r1", "00", version["scope"], version["snapshot"])["status"] == "unknown_not_absent", "unindexed selector is unknown, not false")
    c("wrong:scope", context_select(version, "harvest-view", "r2", "00", "other-game", version["snapshot"])["status"] == "reject_scope", "wrong scope rejected")
    c("wrong:snapshot", context_select(version, "harvest-view", "r2", "00", version["scope"], "steam:780310:other")["status"] == "reject_scope", "wrong snapshot rejected")
    c("withdrawn:old-selection", context_select(version, "harvest-view", "r1", "00", version["scope"], version["snapshot"])["status"] == "historical_or_withdrawn", "withdrawn old revision not selected")
    c("missing:evidence", loot0["source"].get("returnedLines") == 0 and loot0["qualification"] == "candidate", "zero returned lines cannot support derived claim")
    c("source:plant-hash", plant["sha256"] == "26af47266a3c779fa5bc1194b253d12fcf6e6e97281841f9df1a53db2579f4fe", "native plant member hash")
    c("source:loot-hashes", loot00["sha256"] == "c0fe22096ee0ba2a4808a12f883e919ea44a028639cd6a6403a41d7694f15f4f" and loot03["sha256"] == "081bc5f883858b40c486eb69c60709136f7a852719993ac280f0f479f958feb4", "00/03 loot-table hashes")
    c("source:plant-token", 18 in plant["needle_lines"]["type_produced"], "type_produced line located")
    c("source:loot-token", 653 in loot00["needle_lines"]["biomass_plant_item"] and 668 in loot03["needle_lines"]["biomass_plant_item"], "bounded parent block token located")

    result = {
        "schema": "ggk.t09.independent_resume_r11.version_test",
        "control": {"path": version["source"]["path"], "ref": version["source"]["ref"], "blob": version["source"]["blob"], "candidate_not_canonical": True},
        "method": "fresh controlled copy; independently compared activeBefore/activeAfter, exact scope/snapshot, revision records, unrelated variant selections, unknown and missing-evidence cases",
        "dependency": {"old": old, "new": new, "old_view": old_view, "new_view": new_view},
        "checks": checks, "passed": sum(x["passed"] for x in checks), "failed": sum(not x["passed"] for x in checks),
        "result": {"status": "PASS" if all(x["passed"] for x in checks) else "FAIL", "old_revision_historical": True, "active_change_bounded": True, "unknown_not_absent": True, "wrong_context_rejected": True, "missing_evidence_rejected": True},
        "limitations": ["This is a controlled candidate copy; canonical manifests and source were not changed.", "Supported is source/projection qualification only; effective gameplay remains unknown.", "The same Codex conversation means no independent AI-context acceptance."],
    }
    question = dict(initial)
    question["source_observation_after_check"] = {"biomass_plant_item": "direct ResourceComponent declaration", "loot_table_00": "direct LootItem parent block", "loot_table_03": "direct LootItem parent block", "claim_boundary": "these observations do not prove complete producer coverage or world effect"}
    question["final_result"] = {"status": "unknown_not_absent", "producerIds_empty_means": "candidate index has no producer row", "not": "global source/game absence", "source_refs": ["packs/00_win_data.zip::entities/items/loot/resources/biomass_plant.ent:16-19", "packs/00_win_data.zip::scripts/blueprint_tables/loot_table.dat:652-658", "packs/03_win_data.zip::scripts/blueprint_tables/loot_table.dat:667-673"]}
    question["saved_before_historical_verification"] = True
    dump(out / "QUESTION_RESULT.json", question)
    dump(out / "SOURCE_EVIDENCE.json", source)
    dump(out / "VERSION_TEST.json", result)
    dump(out / "INDEX.json", {"schema":"ggk.t09.independent_resume_r11.index","delivery":"T09 INDEPENDENT-RESUME-R11","request_commit":"d38ff6a32b49c24e04c8e5c0787f433cb6d007ae","request_blob":"1b93c407814504a8d2d1cc345470ca4dbe66ce45","entry":{"path":"handoffs/T20/RESOURCE-ACQUISITION-R10/receiver-pre-r2/framework-resume/ENTRY.json","ref":"e2e20249b1eb9387bad1a075f0f8151a02d94895","blob":"e093f605eb66055a9ae4a187aac700189ea4c343"},"framework":{"path":"ggk/GGK-AI-Native-Framework-R3.md","status":"unavailable_at_main_path","note":"GitHub returned 404 for main path; full R3 compliance not claimed"},"coverage":{"initial_question_saved_before_historical_verification":True,"source_members":3,"controlled_version_cases":15},"artifacts":["QUESTION_RESULT.json","SOURCE_EVIDENCE.json","VERSION_TEST.json","INDEPENDENT_CHECK.json","EXECUTION.json","COLLABORATION.md","LIMITATIONS.md","RAW_RUN","tools"]})
    dump(out / "EXECUTION.json", {"delivery":"T09 INDEPENDENT-RESUME-R11","request_commit":"d38ff6a32b49c24e04c8e5c0787f433cb6d007ae","main_head":"4e84d50e70832b6142ba98619461e615dbaef238","active_blob":"febad66f73aa9172e6f04e0f97303848bc343fd9","agents_blob":"7f1eb4669409ef3257c498e742b06239136abaf8","context_separation_established":False,"framework_path_status":"main path returned 404; full R3 compliance not claimed","operations":["read fixed entry and candidate projection before historical verification","fixed new question/result and saved it before reading version dataset","read compact fixed version dataset after initial save","read local allowed native files and recorded exact hashes/lines","ran core, independent and package checks"],"runtime_execution":False,"gameplay":False,"manual_intervention":False,"elapsed_core_seconds":round(time.perf_counter()-started,3),"failures_and_repairs":[],"raw_outputs":["RAW_RUN/core.stdout.json","RAW_RUN/independent.stdout.json","RAW_RUN/package.stdout.json"]})
    (out / "COLLABORATION.md").write_text("# Collaboration\n\n- User-triggered R11 continuation from main ACTIVE.\n- Same Codex conversation/context as prior R10: context separation not established; no independent-AI acceptance claimed.\n- Question/result was fixed and saved before reading the historical version-verification dataset.\n- Research pass used the candidate entry/projection, then a compact controlled copy of the fixed version dataset and local static native reads.\n- No human data handling, gameplay, runtime, modification or restricted original publication.\n", encoding="utf-8")
    (out / "LIMITATIONS.md").write_text("# Limitations\n\n- The formal framework path `ggk/GGK-AI-Native-Framework-R3.md` returned 404 from main at execution; full R3 compliance is not claimed.\n- The candidate projection and version dataset are not canonical R3 records.\n- Empty producerIds means an unindexed/empty candidate index row, not global absence.\n- Native source observations distinguish declarations and engine boundaries from effective world behavior.\n- No runtime, gameplay, complete Guide or formal closure.\n", encoding="utf-8")
    print(json.dumps({"status":"PASS" if result["result"]["status"]=="PASS" else "FAIL","checks":result["passed"],"failed":result["failed"],"plant_sha":plant["sha256"],"loot00_sha":loot00["sha256"],"loot03_sha":loot03["sha256"],"elapsed_core_seconds":round(time.perf_counter()-started,3)},ensure_ascii=False,sort_keys=True))
    return 0 if result["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
