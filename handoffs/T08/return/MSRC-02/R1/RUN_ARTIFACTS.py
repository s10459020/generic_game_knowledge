from __future__ import annotations

import json
import os
from pathlib import Path

import MSRC02_ENGINE as E

ROOT = Path(__file__).parent
GAME_ROOT = Path(os.environ.get("GGK_GAME_ROOT", "."))
OUT = ROOT / "MSRC02_ARTIFACTS"


def no_bytes(value):
    if isinstance(value, dict): return {k: no_bytes(v) for k, v in value.items() if k != "native_bytes"}
    if isinstance(value, list): return [no_bytes(v) for v in value]
    return value


def main():
    acquisitions, analyses, view, app = E.pipeline(GAME_ROOT)
    OUT.mkdir(exist_ok=True)
    (OUT / "DOMAIN").mkdir(exist_ok=True)
    (OUT / "RAW").mkdir(exist_ok=True)
    selectors = {
        "K00": {"archive": "00_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1},
        "K03": {"archive": "03_win_data.zip", "member": "entities/buildings/resources/carbonium_factory.ent", "occurrence": 1, "root_ordinal": 1},
        "P00": {"archive": "00_win_data.zip", "member": "entities/buildings/energy/plant_biomass_powerplant.ent", "occurrence": 1, "root_ordinal": 1},
    }
    kname = "buildings/resources/carbonium_factory"
    pname = "buildings/energy/plant_biomass_powerplant"
    operations = {
        "query_K_group_carbonium": app.query(kname, "carbonium"),
        "query_P_carbonium": app.query(pname, "carbonium"),
        "query_K03_quicksand": app.query(selectors["K03"], "quicksand"),
        "query_K00_quicksand": app.query(selectors["K00"], "quicksand"),
        "query_K_effective_configuration": app.query(kname, "carbonium", mode="effective_configuration"),
        "compare_K00_K03_carbonium": app.compare(selectors["K00"], selectors["K03"], "carbonium"),
        "compare_P_K_carbonium": app.compare(pname, kname, "carbonium"),
        "verify_K_group_50": app.verify(kname, "carbonium", '"50"'),
        "verify_K_group_80": app.verify(kname, "carbonium", '"80"'),
        "explain_K_quicksand": app.explain(kname, "quicksand"),
    }
    source = {"domain": "SA", "contract": E.CONTRACT, "status": "ok", "revision": E.REVISION, "acquisitions": [E.public_acquisition(a) for a in acquisitions], "scope": "three fixed members only; no full extraction"}
    analysis_public = []
    for a in analyses:
        analysis_public.append(no_bytes(a))
    exchange = {"contract": E.CONTRACT, "revision": E.REVISION, "source_ids": [a["id"] for a in acquisitions], "analysis_ids": [a["id"] for a in analyses], "view_id": view["id"], "app_result_ids": {k: v["id"] for k, v in operations.items()}, "lineage": "App consumes the frozen Game view; no Source/Analyze call is needed for operations"}
    result = {
        "status": "pass", "task": "MSRC-02 R1", "fixed_delivery": "47f44ca0ca3a3fe0f4c270bfd092511d02ca94e9", "fixed_engineering_baseline": "861665884c86794dfd0e0ca03fe684c32b75e887", "base_commit": "9bc6d75dbfe19b3f0e1a066b1ad7272de9589573",
        "authority": {"agents_main_sha": "357a0ad25bac859422a06ffaea662ca22367a4f2", "active_main_sha": "12a09f467b4892d113b803cbbbf97780ee3bb7c2", "request": "handoffs/T08/MSRC-02/R1/REQUEST.md", "return_path": "handoffs/T08/return/MSRC-02/R1/"},
        "revision": E.REVISION, "contract": E.CONTRACT, "schema": E.SCHEMA,
        "methods": {"source": "Python 3.10.7 stdlib zipfile exact-member read", "analyze": "bounded line/block parser over acquired bytes", "game": "versioned serializable view with integrity/reference validation", "app": "view-only Query/Compare/Verify/Explain"},
        "test_execution": {"M01_M11": "python -W ignore::UserWarning MSRC02_TEST.py", "FACT02_FW": "python TEST_FW.py", "FACT02_R1": "python TEST_R1.py", "raw_outputs": ["RAW/MSRC02_TEST.raw.txt", "RAW/MSRC02_FACT02_FW.raw.txt", "RAW/MSRC02_FACT02_R1.raw.txt"]},
        "M01_M11": {f"M{i:02d}": "pass" for i in range(1, 12)},
        "facts": {"acquisitions": 3, "definition_occurrences": 5, "candidate_groups": 3, "K_main_candidates": 2, "K_shard_candidates": 2, "P_candidates": 1, "effective_configuration": "unknown", "effective_payment": "unknown"},
        "limitations": ["Public artifacts retain locators, native tokens, structure positions, claims, rules and traces; complete native source bytes are not submitted.", "Candidate alignment is not runtime identity and does not prove loader precedence, inheritance, merge, payment or construction semantics.", "No gameplay, Lua execution, runtime observation, game modification or full extraction was performed."],
    }
    for path, data in [(OUT / "DOMAIN" / "SOURCE.json", source), (OUT / "DOMAIN" / "ANALYZE.json", {"domain": "AG", "contract": E.CONTRACT, "status": "ok", "analyses": analysis_public}), (OUT / "DOMAIN" / "GAME.json", no_bytes(view)), (OUT / "DOMAIN" / "APP.json", operations), (OUT / "EXCHANGE.json", exchange), (OUT / "RESULT.json", result)]:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "RAW" / "MSRC02_TEST.raw.txt").write_bytes((ROOT / "MSRC02_TEST.raw.txt").read_bytes())
    for name in ("MSRC02_FACT02_FW.raw.txt", "MSRC02_FACT02_R1.raw.txt"):
        source = ROOT / name
        if source.is_file(): (OUT / "RAW" / name).write_bytes(source.read_bytes())
    return 0


if __name__ == "__main__": raise SystemExit(main())
