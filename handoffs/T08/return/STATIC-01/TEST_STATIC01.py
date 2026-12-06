"""Executable T08 STATIC-01 self-tests.

The two positive cases read the real local source. Negative structural cases
use explicitly marked temporary ZIP fixtures and never represent game truth.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
import zipfile
from pathlib import Path

from STATIC_WIKI import query_source


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def field(result: dict, name: str) -> dict:
    return result["configuration"]["field_status"][name]


def make_fixture(root: Path, duplicate: bool = False) -> Path:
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
""".encode("utf-8")
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
        output.writestr("entities/buildings/test/fixture.ent", native)
        if duplicate:
            output.writestr("entities/buildings/test/fixture.ent", native)
    return archive


def run(game_root: str, expected_path: Path) -> dict:
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    p = query_source(game_root, object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="22623738", expected_manifest_sha256=expected["source_revision"]["manifest_sha256"])
    k = query_source(game_root, object_name="carbonium_factory", expected_appid="780310", expected_buildid="22623738", expected_manifest_sha256=expected["source_revision"]["manifest_sha256"])
    for result, case in [(p, expected["cases"]["plant_biomass_powerplant"]), (k, expected["cases"]["carbonium_factory"] )]:
        expect(result["status"] == "ok", f"real case did not return ok: {result}")
        for key in ("member", "occurrence", "central_index_0", "bytes", "sha256"):
            expect(result["source"][key] == case[key], f"{key} mismatch for {case['object_name']}")
        expect(result["configuration"]["building_time"]["native_token"] == case["building_time"], "building_time mismatch")
        for resource, expected_value in case["resources"].items():
            actual = field(result, resource)
            expect(actual["status"] == expected_value["status"], f"{resource} status mismatch")
            if expected_value["status"] == "observed":
                expect(actual["entries"][0]["native_token"] == expected_value["native_token"], f"{resource} value mismatch")
    expect(field(k, "steel")["status"] == "unobserved", "K steel must remain unobserved")
    effective = query_source(game_root, object_name="plant_biomass_powerplant", mode="effective", expected_appid="780310", expected_buildid="22623738")
    expect(effective["status"] == "unknown", "effective mode must remain unknown")
    rejected = query_source(game_root, object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="WRONG")
    expect(rejected["status"] == "rejected", "wrong BuildID must be rejected")
    wrong_source = query_source(game_root, archive="01_win_data.zip", object_name="plant_biomass_powerplant", expected_appid="780310", expected_buildid="22623738")
    expect(wrong_source["status"] == "error", "wrong source archive must not fall back")
    bad_locator = query_source(game_root, member="entities/buildings/not_present.ent", expected_appid="780310", expected_buildid="22623738")
    expect(bad_locator["status"] == "error", "wrong locator must be an error")
    unsupported = query_source(game_root, object_name="plant_biomass_powerplant", mode="runtime", verify_version=False)
    expect(unsupported["status"] == "unsupported", "unsupported mode must be separated")
    with tempfile.TemporaryDirectory(prefix="static01-fixture-") as temp:
        fixture_root = Path(temp)
        make_fixture(fixture_root, duplicate=False)
        fixture_ok = query_source(fixture_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(fixture_ok["status"] == "ok", "controlled fixture should parse")
        duplicate_root = fixture_root / "duplicate"
        make_fixture(duplicate_root, duplicate=True)
        ambiguous = query_source(duplicate_root, archive="fixture.zip", object_name="fixture", verify_version=False)
        expect(ambiguous["status"] == "ambiguous", "duplicate fixture must be ambiguous")
    return {
        "status": "pass",
        "real_cases": ["plant_biomass_powerplant", "carbonium_factory"],
        "checks": ["variable native query", "independent expected comparison", "unobserved steel", "effective unknown", "wrong revision rejection", "wrong source no fallback", "wrong locator", "unsupported mode", "controlled ambiguity"],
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

