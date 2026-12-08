from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "t21_return_r1"


def main() -> int:
    research = json.loads((ROOT / "RESEARCH_CORRECTED_01.json").read_text(encoding="utf-8"))["rows"]
    guide = json.loads((ROOT / "GUIDE_COMPARISON.json").read_text(encoding="utf-8"))
    queries = {
        "research_identity": [
            {"archive": row["archive"], "mode": row["mode"], "source_line": row["source_line"], "research_name": row["research_name"], "requirements": row["requirements"], "awards": row["awards"]}
            for row in research
            if row["research_name"] in {
                "gui/menu/research/name/basic_energy_production",
                "gui/menu/research/name/basic_structures",
                "gui/menu/research/name/buildings_handling",
            }
        ],
        "energy_options": [
            {"option": row["option"], "declared_total_with_one_connector_candidate": row["declared_total_with_one_connector_candidate"], "declared_output_vs_factory_input": row["declared_output_vs_factory_input"], "budget_check_with_one_connector_candidate": row["budget_check_with_one_connector_candidate"]}
            for row in guide["alternatives"]
        ],
    }
    rendered = json.dumps(queries, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "QUERY.json").write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

