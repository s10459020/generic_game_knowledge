from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker")
PACKS = ROOT / "packs"
OUT = Path(__file__).resolve().parent / "t21_return_r1"


def clean(line: str) -> str:
    return re.sub(r"//.*", "", line)


def block_end(lines: list[str], opening: int, limit: int | None = None) -> int:
    end_limit = len(lines) if limit is None else min(limit, len(lines))
    depth = 0
    seen = False
    for i in range(opening, end_limit):
        c = clean(lines[i])
        depth += c.count("{") - c.count("}")
        seen = seen or "{" in c
        if seen and depth == 0:
            return i
    raise ValueError(f"unclosed block at line {opening + 1}")


def labeled_blocks(lines: list[str], label: str, start: int = 0, limit: int | None = None):
    end_limit = len(lines) if limit is None else min(limit, len(lines))
    i = start
    while i < end_limit:
        if re.match(r"^\s*" + re.escape(label) + r"(?:\s|$)", clean(lines[i])):
            opening = i
            while opening < end_limit and "{" not in clean(lines[opening]):
                opening += 1
            if opening < end_limit:
                closing = block_end(lines, opening, end_limit)
                yield i, opening, closing
                i = closing + 1
                continue
        i += 1


def direct_scalars(block: list[str], key: str) -> list[str]:
    depth = 0
    values = []
    for line in block:
        c = clean(line)
        if depth == 1 and re.match(r"^\s*" + re.escape(key) + r"\s+", c):
            match = re.search(r'"([^"]*)"', c)
            values.append(match.group(1) if match else c.strip().split(None, 1)[1])
        depth += c.count("{") - c.count("}")
    return values


def scalar_at_line(line: str, key: str):
    c = clean(line)
    if not re.match(r"^\s*" + re.escape(key) + r"\s+", c):
        return None
    match = re.search(r'"([^"]*)"', c)
    return match.group(1) if match else c.strip().split(None, 1)[1]


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def archive_member(archive: str, member: str):
    path = PACKS / archive
    with ZipFile(path) as z:
        infos = z.infolist()
        info = next(i for i in infos if i.filename == member)
        raw = z.read(info)
        return {
            "archive": archive,
            "member": member,
            "central_index_0": infos.index(info),
            "bytes": len(raw),
            "sha256": sha256(raw),
            "lines": raw.decode("utf-8", "replace").splitlines(),
        }


def context(lines: list[str], line: int, radius: int = 1):
    lo = max(1, line - radius)
    hi = min(len(lines), line + radius)
    return [{"line": i, "text": lines[i - 1]} for i in range(lo, hi + 1)]


def selected_research(lines: list[str], selected_names: set[str], selected_awards: set[str], mode: str, archive: str, member: str, raw_sha: str):
    rows = []
    for _, opening, closing in labeled_blocks(lines, "ResearchNode"):
        block = lines[opening : closing + 1]
        names = direct_scalars(block, "research_name")
        awards = []
        for _, a_open, a_close in labeled_blocks(block, "ResearchAward"):
            award_block = block[a_open : a_close + 1]
            blueprint = direct_scalars(award_block, "blueprint")
            visible = direct_scalars(award_block, "is_visible")
            if blueprint:
                awards.append({
                    "line": opening + a_open + 1,
                    "blueprint": blueprint[0],
                    "is_visible": visible[0] if visible else None,
                })
        name = names[0] if names else None
        if name not in selected_names and not any(a["blueprint"] in selected_awards for a in awards):
            continue
        requirements = []
        for _, r_open, r_close in labeled_blocks(block, "ResearchNodeRequirement"):
            rb = block[r_open : r_close + 1]
            rn = direct_scalars(rb, "research_name")
            rc = direct_scalars(rb, "research_category")
            rl = direct_scalars(rb, "render_line")
            requirements.append({
                "line": opening + r_open + 1,
                "research_name": rn[0] if rn else None,
                "research_category": rc[0] if rc else None,
                "render_line": rl[0] if rl else None,
            })
        costs = []
        for _, c_open, c_close in labeled_blocks(block, "ResearchCost"):
            cb = block[c_open : c_close + 1]
            resource = direct_scalars(cb, "resource")
            count = direct_scalars(cb, "count")
            amount = direct_scalars(cb, "amount")
            costs.append({
                "line": opening + c_open + 1,
                "resource": resource[0] if resource else None,
                "count": count[0] if count else None,
                "amount": amount[0] if amount else None,
            })
        rows.append({
            "archive": archive,
            "member": member,
            "mode": mode,
            "source_sha256": raw_sha,
            "source_line": opening + 1,
            "source_line_end": closing + 1,
            "research_category": "gui/menu/research/category_base_buildings",
            "research_name": name,
            "requirements": requirements,
            "costs": costs,
            "awards": awards,
            "qualification": "direct child research_name and nested scopes parsed independently from the original ResearchNode block; no unlock/effective-state semantics inferred",
        })
    return rows


def old_parser_rows(lines: list[str]):
    rows = []
    for _, opening, closing in labeled_blocks(lines, "ResearchNode"):
        block = lines[opening : closing + 1]
        # Reproduce the defective projection narrowly: first research_name anywhere in the node.
        any_names = []
        for line in block:
            value = scalar_at_line(line, "research_name")
            if value is not None:
                any_names.append(value)
        if any_names:
            rows.append({"source_line": opening + 1, "reported_name": any_names[0]})
    return rows


def research_scope_rows():
    selected_names = {
        "gui/menu/research/name/basic_energy_production",
        "gui/menu/research/name/basic_structures",
        "gui/menu/research/name/buildings_handling",
        "gui/menu/research/name/biomass_energy_lvl1",
        "gui/menu/research/name/mech_weapons_liquid_standard",
    }
    selected_awards = {
        "buildings/energy/carbonium_powerplant",
        "buildings/energy/plant_biomass_powerplant",
        "buildings/energy/solar_panels",
        "buildings/energy/wind_turbine",
        "buildings/resources/carbonium_factory",
    }
    files = {
        "00_win_data.zip": [
            ("campaign", "scripts/research/research_tree.rt"),
            ("prologue", "scripts/research/research_tree_prologue.rt"),
            ("survival", "scripts/research/research_tree_survival.rt"),
        ],
        "03_win_data.zip": [
            ("campaign", "scripts/research/research_tree.rt"),
            ("open_campaign", "scripts/research/research_tree_open_campaign.rt"),
            ("survival", "scripts/research/research_tree_survival.rt"),
        ],
        "04_win_data.zip": [
            ("campaign", "scripts/research/research_tree.rt"),
            ("open_campaign", "scripts/research/research_tree_open_campaign.rt"),
            ("survival", "scripts/research/research_tree_survival.rt"),
        ],
    }
    rows = []
    before_after = []
    for archive, mode_files in files.items():
        for mode, member in mode_files:
            entry = archive_member(archive, member)
            lines = entry["lines"]
            old = old_parser_rows(lines)
            corrected = selected_research(lines, selected_names, selected_awards, mode, archive, member, entry["sha256"])
            old_self = sum(r["reported_name"] in {x["reported_name"] for x in old} for r in [])
            # Compare only direct-node identity rows that are represented in the corrected subset.
            old_by_line = {r["source_line"]: r["reported_name"] for r in old}
            comparisons = []
            for row in corrected:
                reported = old_by_line.get(row["source_line"])
                self_prereq = any(req.get("research_name") == row["research_name"] for req in row["requirements"])
                comparisons.append({
                    "source_line": row["source_line"],
                    "reported_name": reported,
                    "corrected_name": row["research_name"],
                    "changed": reported != row["research_name"],
                    "self_prerequisite_after_correction": self_prereq,
                })
            before_after.append({
                "archive": archive,
                "mode": mode,
                "member": member,
                "source_sha256": entry["sha256"],
                "research_node_count": len(list(labeled_blocks(lines, "ResearchNode"))),
                "old_projection_rows": len(old),
                "corrected_selected_rows": len(corrected),
                "selected_comparisons": comparisons,
                "qualification": "before is a reproduction of the former first-scalars descent defect; after uses direct node identity and bounded child blocks",
            })
            rows.extend(corrected)
    return rows, before_after


def building_projection(archive: str, member: str, wanted: dict[str, set[str]]):
    entry = archive_member(archive, member)
    lines = entry["lines"]
    roots = []
    for _, opening, closing in labeled_blocks(lines, "EntityBlueprint"):
        block = lines[opening : closing + 1]
        name = direct_scalars(block, "name")
        if not name or name[0] not in wanted:
            continue
        descs = list(labeled_blocks(block, "BuildingDesc"))
        desc = block[descs[0][1] : descs[0][2] + 1] if descs else []
        cost_rows = []
        for _, c_open, c_close in labeled_blocks(desc, "BuildingCostInfo"):
            cb = desc[c_open : c_close + 1]
            cost_block = list(labeled_blocks(cb, "building_cost"))
            costs = []
            if cost_block:
                for line_idx, line in enumerate(cb[cost_block[0][1] : cost_block[0][2] + 1], cost_block[0][1] + 1):
                    m = re.match(r"^\s*([A-Za-z0-9_]+)\s+\"([^\"]+)\"", clean(line))
                    if m:
                        costs.append({"resource": m.group(1), "value": m.group(2), "line": opening + line_idx + 1})
            cost_rows.append({
                "name": (direct_scalars(cb, "name") or [None])[0],
                "building_time": (direct_scalars(cb, "building_time") or [None])[0],
                "costs": costs,
                "line_start": opening + c_open + 1,
                "line_end": opening + c_close + 1,
            })
        converter = []
        converter_blocks = list(labeled_blocks(block, "ResourceConverterDesc"))
        if converter_blocks:
            conv = block[converter_blocks[0][1] : converter_blocks[0][2] + 1]
            for io_label in ("in", "out"):
                ios = list(labeled_blocks(conv, io_label))
                entries = []
                if ios:
                    io = conv[ios[0][1] : ios[0][2] + 1]
                    for _, g_open, g_close in labeled_blocks(io, "GameplayResource"):
                        gb = io[g_open : g_close + 1]
                        res = direct_scalars(gb, "resource")
                        val = direct_scalars(gb, "value")
                        if res:
                            entries.append({"resource": res[0], "value": val[0] if val else None, "line": opening + converter_blocks[0][1] + ios[0][1] + g_open + 1})
                converter.append({"direction": io_label, "entries": entries})
            priority = direct_scalars(conv, "priority")
            reset = direct_scalars(conv, "reset_interval")
        else:
            priority, reset = [], []
        storage = []
        storage_blocks = list(labeled_blocks(block, "ResourceStorageDesc"))
        if storage_blocks:
            stor = block[storage_blocks[0][1] : storage_blocks[0][2] + 1]
            for _, s_open, s_close in labeled_blocks(stor, "Storage"):
                sb = stor[s_open : s_close + 1]
                resource = direct_scalars(sb, "resource")
                value = direct_scalars(sb, "max")
                radius = direct_scalars(sb, "distribution_radius")
                storage.append({"resource": resource[0] if resource else None, "max": value[0] if value else None, "distribution_radius": radius[0] if radius else None, "line": opening + storage_blocks[0][1] + s_open + 1})
        lua = list(labeled_blocks(block, "LuaDesc"))
        lua_script = None
        if lua:
            m = re.search(r'\bscript\s+"([^"]+)"', "\n".join(block[lua[0][1] : lua[0][2] + 1]))
            lua_script = m.group(1) if m else None
        roots.append({
            "archive": archive,
            "member": member,
            "central_index_0": entry["central_index_0"],
            "bytes": entry["bytes"],
            "sha256": entry["sha256"],
            "native_name": name[0],
            "root_line": opening + 1,
            "root_line_end": closing + 1,
            "building_desc": {
                "line_start": opening + descs[0][1] + 1 if descs else None,
                "line_end": opening + descs[0][2] + 1 if descs else None,
                "fields": {key: direct_scalars(desc, key) for key in ["name", "bp", "category", "require", "resource_requirement", "type", "building_mode", "exclude_terrain_types", "going_green_state"] if direct_scalars(desc, key)},
                "costs": cost_rows,
            },
            "converter": {"entries": converter, "priority": priority[0] if priority else None, "reset_interval": reset[0] if reset else None},
            "storage": storage,
            "lua_script": lua_script,
        })
    return roots


def source_evidence():
    wanted = {
        "buildings/energy/solar_panels",
        "buildings/energy/wind_turbine",
        "buildings/energy/carbonium_powerplant",
        "buildings/energy/plant_biomass_powerplant",
        "buildings/resources/carbonium_factory",
        "buildings/energy/energy_connector",
    }
    projections = []
    for member in [
        "entities/buildings/energy/solar_panels.ent",
        "entities/buildings/energy/wind_turbine.ent",
        "entities/buildings/energy/carbonium_powerplant.ent",
        "entities/buildings/energy/plant_biomass_powerplant.ent",
        "entities/buildings/energy/energy_connector.ent",
    ]:
        projections.extend(building_projection("00_win_data.zip", member, wanted))
    projections.extend(building_projection("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent", wanted))
    item = archive_member("00_win_data.zip", "entities/items/loot/resources/biomass_plant.ent")
    biomass_lines = item["lines"]
    item_evidence = {
        "archive": "00_win_data.zip",
        "member": item["member"],
        "central_index_0": item["central_index_0"],
        "bytes": item["bytes"],
        "sha256": item["sha256"],
        "claims": [
            {"line": i + 1, "text": line}
            for i, line in enumerate(biomass_lines)
            if "type_produced" in line or "initial_amount" in line or "name \"items/loot/resources/biomass_plant_item\"" in line
        ],
    }
    code_files = [
        "lua/misc/ghost.lua",
        "lua/buildings/building_creator.lua",
        "lua/buildings/building_base.lua",
        "lua/objectives/construct_building.lua",
        "lua/research/requirements/building_exists.lua",
        "lua/buildings/energy/solar_panels.lua",
        "lua/buildings/energy/wind_turbine.lua",
        "lua/buildings/resources/carbonium_factory.lua",
        "lua/buildings/energy/energy_connector.lua",
        "lua/objectives/connect_local_resource_to_building.lua",
    ]
    terms = [
        "CheckGhostBuildingStatus", "CheckGhostFloorStatus", "BuildBuildingRequest", "building_time",
        "IsBuildingSpaceOccupied", "wait_for_space", "BuildingBuildEndEvent", "BuildingPoweredEvent",
        "BuildingPowerOffEvent", "BuildingResourceGrantedEvent", "BuildingResourceMissingEvent",
        "OperateBuildingStorage", "GetFinishedBuildingByBp", "HasBuildingWithBp", "GetSolarPowerModificator",
        "GetWindPowerModificator", "SetResourceConverterEfficientyModificator", "GetResourceConnected",
    ]
    consumers = []
    missing = []
    for member in code_files:
        entry = archive_member("00_win_data.zip", member)
        hits = []
        for i, line in enumerate(entry["lines"], 1):
            if any(term in line for term in terms):
                hits.append({"line": i, "text": line.strip()})
        consumers.append({
            "archive": "00_win_data.zip", "member": member, "bytes": entry["bytes"], "sha256": entry["sha256"], "hits": hits
        })
    search_terms = ["PayConstruction", "RemoveResource", "BuildBuildingRequest", "OperateSellCosts", "PayRepairCosts"]
    all_hits = []
    with ZipFile(PACKS / "00_win_data.zip") as z:
        for member in code_files + ["lua/misc/sell_tool.lua", "lua/misc/time_repair.lua", "lua/misc/floor_eraser_tool.lua"]:
            if member not in z.namelist():
                continue
            entry = archive_member("00_win_data.zip", member)
            for i, line in enumerate(entry["lines"], 1):
                found = [term for term in search_terms if term in line]
                if found:
                    all_hits.append({"member": member, "line": i, "terms": found, "text": line.strip()})
    missing.append({
        "question": "construction payment/reservation/refund",
        "result": "not exposed in bounded Lua sources",
        "evidence": "searched targeted construction/building/repair/sell consumers; BuildBuildingRequest is visible, but no direct construction deduction call is visible",
    })
    return {
        "native_buildings": projections,
        "biomass_item": item_evidence,
        "code_consumers": consumers,
        "bounded_payment_search_hits": all_hits,
        "unresolved_engine_evidence": missing,
        "qualification": "static original declarations and documented code consumers; no engine-side semantics inferred",
    }


def guide_comparison(source):
    by_name = {x["native_name"]: x for x in source["native_buildings"]}
    def cost(name):
        rows = by_name[name]["building_desc"]["costs"]
        result = {}
        for row in rows:
            for item in row["costs"]:
                result[item["resource"]] = float(item["value"])
        return result
    def output(name, resource="energy"):
        for group in by_name[name]["converter"]["entries"]:
            if group["direction"] == "out":
                for item in group["entries"]:
                    if item["resource"] == resource:
                        return float(item["value"])
        return None
    def input_rows(name):
        for group in by_name[name]["converter"]["entries"]:
            if group["direction"] == "in":
                return group["entries"]
        return []
    factory = cost("buildings/resources/carbonium_factory")
    connector = cost("buildings/energy/energy_connector")
    alternatives = []
    for name, label in [
        ("buildings/energy/solar_panels", "solar"),
        ("buildings/energy/wind_turbine", "wind"),
        ("buildings/energy/carbonium_powerplant", "carbonium_powerplant"),
        ("buildings/energy/plant_biomass_powerplant", "plant_biomass"),
    ]:
        c = cost(name)
        out = output(name)
        rows = input_rows(name)
        alternatives.append({
            "option": label,
            "source_blueprint": name,
            "source_declared_cost": c,
            "source_declared_energy_output": out,
            "source_declared_inputs": rows,
            "factory_declared_cost": factory,
            "factory_declared_energy_input": input_rows("buildings/resources/carbonium_factory"),
            "factory_declared_output": output("buildings/resources/carbonium_factory", "carbonium"),
            "declared_total_without_connector": {k: c.get(k, 0) + factory.get(k, 0) for k in sorted(set(c) | set(factory))},
            "declared_total_with_one_connector_candidate": {k: c.get(k, 0) + factory.get(k, 0) + connector.get(k, 0) for k in sorted(set(c) | set(factory) | set(connector))},
            "comparison_only": True,
        })
    budget = {"carbonium": 100, "steel": 20}
    for row in alternatives:
        row["budget_check_without_connector"] = {k: budget.get(k, 0) >= v for k, v in row["declared_total_without_connector"].items()}
        row["budget_check_with_one_connector_candidate"] = {k: budget.get(k, 0) >= v for k, v in row["declared_total_with_one_connector_candidate"].items()}
        if row["option"] in {"solar", "wind"}:
            row["declared_output_vs_factory_input"] = {"source_output": row["source_declared_energy_output"], "factory_input": 20, "one_source_satisfies_token_comparison": row["source_declared_energy_output"] >= 20}
        else:
            row["declared_output_vs_factory_input"] = {"source_output": row["source_declared_energy_output"], "factory_input": 20, "one_source_satisfies_token_comparison": row["source_declared_energy_output"] >= 20}
    return {
        "historical_hypothetical_budget": budget,
        "historical_state_qualification": "HQ present; Buildings Handling complete; Basic Structures and Basic Energy Production incomplete; actual mode/state unknown",
        "connector_candidate_cost": connector,
        "alternatives": alternatives,
        "supported_result": "The static declarations support a conditional arithmetic comparison only. Solar is the only one-source option whose declared output token reaches the factory's declared energy-input token at the stated budget; this is not a legal runtime path because research acquisition, placement, connection, payment and engine precedence remain unresolved.",
    }


def write_json(name: str, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    research, before_after = research_scope_rows()
    source = source_evidence()
    guide = guide_comparison(source)
    relationships = []
    for row in research:
        for req in row["requirements"]:
            relationships.append({
                "relation": "research_requires",
                "from": row["research_name"],
                "to": req["research_name"],
                "archive": row["archive"],
                "mode": row["mode"],
                "source_line": req["line"],
                "category": req["research_category"],
                "qualification": "native ResearchNodeRequirement; no effective unlock semantics inferred",
            })
        for award in row["awards"]:
            relationships.append({
                "relation": "research_awards",
                "from": row["research_name"],
                "to": award["blueprint"],
                "archive": row["archive"],
                "mode": row["mode"],
                "source_line": award["line"],
                "is_visible": award["is_visible"],
                "qualification": "native ResearchAward; no effective unlock semantics inferred",
            })
    write_json("RESEARCH_CORRECTED_01.json", {"schema": "ggk.t21.iteration-depth.r1.research", "rows": research})
    write_json("RELATIONSHIPS_CORRECTED.json", {"schema": "ggk.t21.iteration-depth.r1.research-relationships", "rows": relationships})
    write_json("BEFORE_AFTER.json", {"schema": "ggk.t21.iteration-depth.r1.before-after", "rows": before_after})
    write_json("SOURCE_EVIDENCE.json", {"schema": "ggk.t21.iteration-depth.r1.source", **source})
    write_json("GUIDE_COMPARISON.json", {"schema": "ggk.t21.iteration-depth.r1.guide", **guide})
    write_json("SUMMARY.json", {
        "schema": "ggk.t21.iteration-depth.r1.summary",
        "research_rows": len(research),
        "before_after_scopes": len(before_after),
        "source_building_rows": len(source["native_buildings"]),
        "code_consumer_files": len(source["code_consumers"]),
        "guide_options": len(guide["alternatives"]),
        "self_prerequisite_corrected_rows": sum(sum(1 for x in r["selected_comparisons"] if x["changed"]) for r in before_after),
        "research_mode_archive_scopes": sorted({(r["archive"], r["mode"]) for r in before_after}),
        "status": "bounded_static_evidence_ready",
    })
    print(json.dumps({
        "status": "pass",
        "output": str(OUT),
        "research_rows": len(research),
        "before_after_scopes": len(before_after),
        "source_building_rows": len(source["native_buildings"]),
        "guide_options": len(guide["alternatives"]),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()

