"""Executable T08 STATIC-01-R1 regression and acceptance-prep tests.

Real P/K cases use the authorized local source. Structural negatives are
explicitly marked temporary ZIP fixtures and never represent game truth.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import warnings
import zipfile
from pathlib import Path

from STATIC_WIKI import query_source


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def field(result: dict, name: str) -> dict:
    return result["configuration"]["field_status"][name]


def make_fixture(
    root: Path,
    *,
    duplicate: bool = False,
    incomplete: bool = False,
    duplicate_time: bool = False,
    nested_extra: bool = False,
    extra_path: bool = False,
) -> Path:
    packs = root / "packs"
    packs.mkdir(parents=True, exist_ok=True)
    archive = packs / "fixture.zip"
    native = """EntityBlueprint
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
}
"""
    if duplicate_time:
        native = native.replace("                building_time 7\n", "                building_time 7\n                building_time 8\n")
    if nested_extra:
        native = native.replace(
            '                    carbonium "9"\n',
            '                    carbonium "9"\n                    extra\n                    {\n                        steel "123"\n                    }\n',
        )
    if incomplete:
        native = native[:-2]
    native_bytes = native.encode("utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
            output.writestr("entities/buildings/test/fixture.ent", native_bytes)
            if duplicate:
                output.writestr("entities/buildings/test/fixture.ent", native_bytes)
            if extra_path:
                output.writestr("entities/buildings/other/fixture.ent", native_bytes)
    return archive


def compare_real(result: dict, case: dict) -> None:
    expect(result["status"] == "ok", f"real case did not return ok: {result}")
    for key in ("member", "occurrence", "central_index_0", "bytes", "sha256"):
        expect(result["source"][key] == case[key], f"{key} mismatch for {case['object_name']}")
    for key in ("outer_path_native", "object_name_native", "blueprint_native", "category_native"):
        expect(result["identity"][key]["native_token"] == case[key], f"{key} mismatch")
    expect(result["configuration"]["building_time"]["native_token"] == case["building_time"], "building_time mismatch")
    context = case["native_context"]
    expect(result["identity"]["block"]["line_start"] == context["building_desc_lines"][0], "BuildingDesc start mismatch")
    expect(result["identity"]["block"]["line_end"] == context["building_desc_lines"][1], "BuildingDesc end mismatch")
    expect(result["configuration"]["block"]["line_start"] == context["costs_lines"][0], "costs start mismatch")
    expect(result["configuration"]["block"]["line_end"] == context["costs_lines"][1], "costs end mismatch")
    expect(result["configuration"]["entry_block"]["line_start"] == context["entry_lines"][0], "entry start mismatch")
    expect(result["configuration"]["entry_block"]["line_end"] == context["entry_lines"][1], "entry end mismatch")
    expect(result["qualifications"][0]["line"] == context["require_line"], "require line mismatch")
    expect(result["qualifications"][0]["native_token"] == case["require_native"], "require token mismatch")
    expect(result["references"][0]["line"] == context["script_line"], "script line mismatch")
    expect(result["references"][0]["native_token"] == case["script_native"], "script token mismatch")
    expected_resources = [
        {"line": value["line"], "native_key": key, "native_token": value["native_token"]}
        for key, value in case["resources"].items()
        if value["status"] == "observed"
    ]
    expect(result["configuration"]["resources"] == expected_resources, f"resource sequence mismatch for {case['object_name']}")
    for resource, expected_value in case["resources"].items():
        actual = field(result, resource)
        expect(actual["status"] == expected_value["status"], f"{resource} status mismatch")
        if expected_value["status"] == "observed":
            expect(actual["entries"][0]["native_token"] == expected_value["native_token"], f"{resource} value mismatch")


def run(game_root: str, expected_path: Path) -> dict:
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    manifest_sha = expected["source_revision"]["manifest_sha256"]
    p = query_source(game_root, object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="22623738", expected_manifest_sha256=manifest_sha)
    k = query_source(game_root, object_name="carbonium_factory", expected_appid="780310", expected_buildid="22623738", expected_manifest_sha256=manifest_sha)
    compare_real(p, expected["cases"]["plant_biomass_powerplant"])
    compare_real(k, expected["cases"]["carbonium_factory"])
    expect(field(k, "steel")["status"] == "unobserved", "K steel must remain unobserved")

    effective = query_source(game_root, object_name="plant_biomass_powerplant", mode="effective", expected_appid="780310", expected_buildid="22623738")
    expect(effective["status"] == "unknown", "effective mode must remain unknown")
    expect(effective["source_revision"]["sha256"] == manifest_sha, "effective result lost source revision")
    expect("scope" in effective, "effective result lost scope")
    rejected = query_source(game_root, object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="WRONG")
    expect(rejected["status"] == "rejected", "wrong BuildID must be rejected")
    wrong_source = query_source(game_root, archive="01_win_data.zip", object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="22623738")
    expect(wrong_source["status"] == "error", "wrong source archive must not fall back")
    bad_locator = query_source(game_root, member="entities/buildings/not_present.ent", expected_appid="780310", expected_buildid="22623738")
    expect(bad_locator["status"] == "error", "wrong locator must be an error")
    mismatch = query_source(game_root, object_name="carbonium_factory", member="entities/buildings/energy/plant_biomass_powerplant.ent", expected_appid="780310", expected_buildid="22623738")
    expect(mismatch["status"] == "error", "object/member mismatch must not succeed")
    unsupported = query_source(game_root, object_name="plant_biomass_powerplant", mode="runtime", verify_version=False)
    expect(unsupported["status"] == "unsupported", "unsupported mode must be separated")
    for occurrence in (0, -1, 2):
        invalid = query_source(game_root, member="entities/buildings/energy/plant_biomass_powerplant.ent", occurrence=occurrence, verify_version=False)
        expect(invalid["status"] == "error", f"invalid occurrence {occurrence} must be rejected")

    with tempfile.TemporaryDirectory(prefix="static01-r1-fixture-") as temp:
        base = Path(temp)
        normal_root = base / "normal"
        make_fixture(normal_root)
        fixture_ok = query_source(normal_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(fixture_ok["status"] == "ok", "normal control fixture should parse")
        expect(fixture_ok["configuration"]["building_time"]["native_token"] == "7", "control time mismatch")

        incomplete_root = base / "incomplete"
        make_fixture(incomplete_root, incomplete=True)
        incomplete = query_source(incomplete_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(incomplete["status"] == "error", "incomplete fixture must not return a result")
        expect("incomplete" in incomplete["diagnostic"], "incomplete diagnostic missing")

        duplicate_time_root = base / "duplicate-time"
        make_fixture(duplicate_time_root, duplicate_time=True)
        duplicate_time = query_source(duplicate_time_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(duplicate_time["status"] == "ambiguous", "duplicate time must be ambiguous")

        nested_root = base / "nested"
        make_fixture(nested_root, nested_extra=True)
        nested = query_source(nested_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(nested["status"] == "ok", "nested controlled fixture should remain readable")
        expect([item["native_key"] for item in nested["configuration"]["resources"]] == ["carbonium"], "nested steel was counted as direct cost")
        expect(nested["configuration"]["unparsed_nested_blocks"][0]["name"] == "extra", "nested block was not retained")

        duplicate_root = base / "duplicate"
        make_fixture(duplicate_root, duplicate=True)
        ambiguous = query_source(duplicate_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(ambiguous["status"] == "ambiguous", "duplicate member must be ambiguous")
        selected = query_source(duplicate_root, archive="fixture.zip", object_name="fixture", occurrence=2, verify_version=False)
        expect(selected["status"] == "ok" and selected["source"]["occurrence"] == 2, "explicit duplicate occurrence must be selectable")

        path_root = base / "paths"
        make_fixture(path_root, extra_path=True)
        path_ambiguous = query_source(path_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(path_ambiguous["status"] == "ambiguous", "same filename in different paths must be ambiguous")

    return {
        "status": "pass",
        "real_cases": ["plant_biomass_powerplant", "carbonium_factory"],
        "checks": [
            "full independent identity/context/resource comparison",
            "unobserved steel",
            "effective unknown retains source revision and scope",
            "wrong revision/source/locator and object mismatch",
            "unsupported mode",
            "occurrence zero/negative/out-of-range",
            "incomplete structure",
            "duplicate single-valued field",
            "nested resource block",
            "duplicate member and explicit occurrence",
            "same filename across paths",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--expected", default="INDEPENDENT_EXPECTED.json")
    args = parser.parse_args()
    result = run(args.game_root, Path(args.expected))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

