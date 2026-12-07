from __future__ import annotations

import json
import os
from pathlib import Path

import ENGINE as E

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
    result = {"status": "artifacts_generated", "contract": E.CONTRACT, "schema": E.SCHEMA, "revision": E.REVISION, "acceptance": "separate test results required"}
    for path, data in [(OUT / "DOMAIN" / "SOURCE.json", source), (OUT / "DOMAIN" / "ANALYZE.json", {"domain": "AG", "contract": E.CONTRACT, "status": "ok", "analyses": analysis_public}), (OUT / "DOMAIN" / "GAME.json", no_bytes(view)), (OUT / "DOMAIN" / "APP.json", operations), (OUT / "EXCHANGE.json", exchange), (OUT / "RESULT.json", result)]:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__": raise SystemExit(main())
