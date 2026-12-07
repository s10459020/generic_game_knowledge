"""R2 independent comparison and controlled regression; no game data embedded."""
from __future__ import annotations
import argparse
import hashlib
import json
import tempfile
import warnings
import zipfile
from pathlib import Path
from STATIC_WIKI import query_source, CONTRACT_VERSION


def compare(result, case, revision, archive):
    """Compare actual query output to the independent .NET reader's raw shape."""
    checks = {}
    def equal(name, actual, expected):
        checks[name] = {"pass": actual == expected, "actual": actual, "expected": expected}
    equal("status", result.get("status"), "ok")
    if result.get("status") != "ok":
        return checks
    equal("contract_version", result.get("contract_version"), CONTRACT_VERSION)
    equal("scope", result.get("scope"), "selected native member and default configuration only")
    equal("revision", result.get("source_revision"), {
        "appid": revision["appid"], "buildid": revision["buildid"], "sha256": revision["manifest_sha256"]})
    source = result["source"]
    equal("archive", source["archive"], archive)
    for key in ("member", "occurrence", "central_index_0", "bytes", "sha256"):
        equal(key, source[key], case[key])
    for key in ("outer_path_native", "object_name_native", "blueprint_native", "category_native"):
        equal(key, (result["identity"].get(key) or {}).get("native_token"), case[key])
    cfg = result["configuration"]
    equal("configuration", cfg["name"], "default")
    equal("building_time", cfg["building_time"].get("native_token"), case["building_time"])
    context = case["native_context"]
    for key, block in (("building_desc_lines", result["identity"]["block"]),
                       ("costs_lines", cfg["block"]), ("entry_lines", cfg["entry_block"]),
                       ("building_cost_lines", cfg["building_cost_block"])):
        equal(key, [block["line_start"], block["line_end"]], context[key])
    equal("require", result["qualifications"], [{"line": context["require_line"], "native_key": "require", "native_token": case["require_native"]}])
    equal("script", result["references"], [{"line": context["script_line"], "native_key": "script", "native_token": case["script_native"], "container": "LuaDesc"}])
    resources = case["resources"]
    if not isinstance(resources, list):
        raise ValueError("Expected raw independent PowerShell resource array, not legacy hand-shaped object")
    for item in resources:
        if set(item) != {"line", "native_key", "native_token"}:
            raise ValueError("Invalid independent resource item")
    equal("direct_resource_sequence", cfg["resources"], resources)
    # Derive status solely from independent observations, never from tested output.
    for key in sorted({"steel"} | {item["native_key"] for item in resources}):
        entries = [item for item in resources if item["native_key"] == key]
        equal("field:" + key, cfg["field_status"].get(key), {"status": "observed" if entries else "unobserved", "entries": entries})
    equal("effective_semantics", result["evidence_qualification"].get("effective_semantics"), "unknown")
    equal("unit_and_game_type", result["evidence_qualification"].get("unit_and_game_type"), "unknown")
    return checks


def verify(game_root, expected, archive="00_win_data.zip"):
    revision = expected["source_revision"]
    params = {"archive": archive, "expected_appid": revision["appid"], "expected_buildid": revision["buildid"],
              "expected_manifest_sha256": revision["manifest_sha256"]}
    results = {}
    for name, case in expected["cases"].items():
        if not isinstance(case["resources"], list):
            raise ValueError("Use raw independent PowerShell output, not legacy EXPECTED.json")
        actual = query_source(game_root, member=case["member"], object_name=name, occurrence=case["occurrence"], **params)
        by_name = query_source(game_root, object_name=name, **params)
        effective = query_source(game_root, member=case["member"], occurrence=case["occurrence"], mode="effective", **params)
        checks = compare(actual, case, revision, archive)
        # The fixed P/K cases were independently identified as unique in this archive.
        checks["lookup_by_name"] = {"pass": by_name.get("status") == "ok" and by_name.get("source") == actual.get("source")}
        checks["effective_unknown"] = {"pass": effective.get("status") == "unknown" and effective.get("source_revision") == actual.get("source_revision") and "scope" in effective and "configuration" not in effective}
        bad_version = query_source(game_root, member=case["member"], occurrence=case["occurrence"], **{**params, "expected_buildid": "WRONG"})
        bad_occurrence = query_source(game_root, member=case["member"], occurrence=0, **params)
        checks["wrong_revision_rejected"] = {"pass": bad_version.get("status") == "rejected"}
        checks["invalid_occurrence_rejected"] = {"pass": bad_occurrence.get("status") == "error"}
        results[name] = {"checks": checks, "actual": actual, "by_name": by_name, "effective": effective, "wrong_revision": bad_version, "invalid_occurrence": bad_occurrence}
    passed = bool(results) and all(check["pass"] for case in results.values() for check in case["checks"].values())
    return {"status": "pass" if passed else "fail", "expected_method": expected.get("method"), "results": results}


# All following data are synthetic controls; not game facts or substitute truth.
FIXTURE = '''EntityBlueprint
{
    name "buildings/test/fixture"
    BuildingDesc
    {
        name "fixture"
        bp "buildings/test/fixture"
        category "test"
        require "headquarters"
        costs
        {
            BuildingCostInfo
            {
                name "default"
                building_time 7
                building_cost
                {
                    carbonium "9"
                }
            }
        }
    }
    LuaDesc
    {
        script "lua/test.lua"
    }
}
'''


def synthetic():
    checks = {}
    def check(name, actual, expected):
        checks[name] = {"pass": actual == expected, "actual": actual, "expected": expected}
    with tempfile.TemporaryDirectory(prefix="ggk-static01-r2-") as tmp:
        root = Path(tmp) / "steamapps" / "common" / "test"
        (root / "packs").mkdir(parents=True)
        manifest = b'"appid" "780310"\n"buildid" "123"\n'
        (root.parent.parent / "appmanifest_780310.acf").write_bytes(manifest)
        archive = "fixture.zip"
        member = "entities/buildings/test/fixture.ent"
        other = "entities/buildings/other/fixture.ent"
        def put(native=FIXTURE, more=()):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(root / "packs" / archive, "w") as z:
                    z.writestr(member, native)
                    for path, data in more:
                        z.writestr(path, data)
        def q(**kw):
            return query_source(root, archive=archive, verify_version=False, **kw)
        put()
        r = q(object_name="fixture")
        check("control", [r["status"], r["configuration"]["building_time"]["native_token"], r["configuration"]["resources"][0]["native_token"]], ["ok", "7", '"9"'])
        check("cost_range", r["configuration"]["building_cost_block"], {"line_start": 17, "line_end": 19})
        for name, native, status in (
            ("unclosed", FIXTURE.rstrip()[:-1], "error"),
            ("extra_closing", FIXTURE + "}\n", "error"),
            ("duplicate_time", FIXTURE.replace("building_time 7", "building_time 7\n                building_time 8"), "ambiguous"),
            ("duplicate_outer_name", FIXTURE.replace('name "buildings/test/fixture"', 'name "buildings/test/fixture"\n    name "other"'), "ambiguous"),
            ("missing_short_name", FIXTURE.replace('        name "fixture"\n', ''), "error"),
            ("mismatched_name", FIXTURE.replace('name "fixture"', 'name "different"'), "error"),
            ("unsupported_inline", FIXTURE.replace("building_cost\n                {", "building_cost { carbonium 9"), "error"),
        ):
            put(native)
            check(name, q(object_name="fixture")["status"], status)
        put(FIXTURE.replace('carbonium "9"', 'carbonium "9"\n                    extra\n                    {\n                        steel "123"\n                    }'))
        r = q(object_name="fixture")
        check("nested_resource", [r["status"], [x["native_key"] for x in r["configuration"]["resources"]], r["configuration"]["unparsed_nested_blocks"][0]["name"]], ["ok", ["carbonium"], "extra"])
        put(FIXTURE.replace('category "test"', 'category "test { }"'))
        check("quoted_braces", q(object_name="fixture")["status"], "ok")
        put(FIXTURE.replace('carbonium "9"', 'carbonium "9"\n                    carbonium "10"'))
        check("resource_occurrence_order", [x["native_token"] for x in q(object_name="fixture")["configuration"]["resources"]], ['"9"', '"10"'])
        put()
        for occurrence in (0, -1, 2):
            check(f"invalid_occurrence_{occurrence}", q(member=member, occurrence=occurrence)["status"], "error")
        put(more=((member, FIXTURE.replace('carbonium "9"', 'carbonium "12"')),))
        check("duplicate_member_unspecified", q(object_name="fixture")["status"], "ambiguous")
        r = q(member=member, occurrence=2)
        check("explicit_duplicate", [r["status"], r["source"]["occurrence"], r["configuration"]["resources"][0]["native_token"]], ["ok", 2, '"12"'])
        put(more=((other, FIXTURE),))
        for occurrence in (None, 1, 2):
            check(f"cross_path_{occurrence}", q(object_name="fixture", occurrence=occurrence)["status"], "ambiguous")
        r = q(member=other, occurrence=1)
        check("explicit_path", [r["status"], r["source"]["member"], r["source"]["occurrence"]], ["ok", other, 1])
        put()
        check("unknown_effective", q(object_name="fixture", mode="effective")["status"], "unknown")
        check("unsupported", q(object_name="fixture", configuration="hard")["status"], "unsupported")
        check("archive_boundary", query_source(root, archive="../fixture.zip", object_name="fixture", verify_version=False)["status"], "rejected")
        # This raw-shaped independent expectation is manually specified for the
        # synthetic fixture only; it must never be used as a real-game expected file.
        expected = {"method": "synthetic fixture control only", "source_revision": {"appid": "780310", "buildid": "123", "manifest_sha256": hashlib.sha256(manifest).hexdigest()}, "cases": {"fixture": {
            "object_name": "fixture", "member": member, "occurrence": 1, "central_index_0": 0, "bytes": len(FIXTURE.encode()), "sha256": hashlib.sha256(FIXTURE.encode()).hexdigest(),
            "outer_path_native": '"buildings/test/fixture"', "object_name_native": '"fixture"', "blueprint_native": '"buildings/test/fixture"', "category_native": '"test"', "require_native": '"headquarters"', "building_time": "7", "script_native": '"lua/test.lua"',
            "native_context": {"building_desc_lines": [5,22], "costs_lines": [11,21], "entry_lines": [13,20], "building_cost_lines": [17,19], "require_line": 9, "script_line": 25},
            "resources": [{"line": 18, "native_key": "carbonium", "native_token": '"9"'}]}}}
        v = verify(root, expected, archive)
        check("raw_independent_array_exchange", v["status"], "pass")
        expected["cases"]["fixture"]["native_context"]["building_cost_lines"] = [17,20]
        check("cost_context_mismatch_detected", verify(root, expected, archive)["status"], "fail")
        expected["cases"]["fixture"]["resources"] = {"carbonium": {"status": "observed"}}
        try:
            verify(root, expected, archive)
            rejected = False
        except ValueError:
            rejected = True
        check("legacy_shape_rejected", rejected, True)
    return {"status": "pass" if all(v["pass"] for v in checks.values()) else "fail", "scope": "synthetic controls only; no game truth", "checks": checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root")
    parser.add_argument("--expected")
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    if args.synthetic:
        result = synthetic()
    elif args.game_root and args.expected:
        result = verify(args.game_root, json.loads(Path(args.expected).read_text(encoding="utf-8-sig")))
    else:
        parser.error("specify --synthetic or --game-root and --expected")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 1

if __name__ == "__main__":
    raise SystemExit(main())
