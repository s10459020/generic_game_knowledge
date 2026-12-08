#!/usr/bin/env python3
"""T20 CROSS-FAMILY-WIKI-R1 bounded native cohort reader.

This extends the accepted T20 weapon work with compact projections for actual
building, unit, item/upgrade and research records. Full native members remain
local; only source-backed fields, locators and hashes are returned.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re, zipfile
from pathlib import Path
from typing import Any

from t20_wiki_cohort import DATA_RE, block_after_label, brace_end, first_scalars, lines, package_paths, sha256

FAMILY_PREFIXES = {
    "buildings_energy": "entities/buildings/energy/",
    "buildings_resources": "entities/buildings/resources/",
    "buildings_defense": "entities/buildings/defense/",
    "buildings_main": "entities/buildings/main/",
    "units_ground": "entities/units/ground/",
    "units_air": "entities/units/air/",
    "items_upgrades": "entities/items/upgrades/",
    "items_skills": "entities/items/skills/",
    "items_consumables": "entities/items/consumables/",
    "items_resources": "entities/items/loot/resources/",
    "items_weapon_mods": "entities/items/loot/weapon_mods/",
}
RESEARCH_RE = re.compile(r"^scripts/research/.*\.rt$")


def scalar_lines(ls: list[str], skip: set[str] | None = None) -> dict[str, str]:
    skip = skip or set()
    out: dict[str, str] = {}
    for line in ls:
        m = re.match(r"^\s*([A-Za-z_][\w]*)\s+(?:\"([^\"]*)\"|([^\s{}]+))", line)
        if m and m.group(1) not in skip and m.group(1) not in out:
            out[m.group(1)] = m.group(2) if m.group(2) is not None else m.group(3)
    return out


def block_scalars(block: list[str], label: str, names: set[str] | None = None) -> dict[str, str]:
    bs = block_after_label(block, label)
    if not bs:
        return {}
    return first_scalars(bs[0]["lines"], names or set()) if names else scalar_lines(bs[0]["lines"])


def resource_rows(block: list[str], label: str) -> list[dict[str, str]]:
    out = []
    for b in block_after_label(block, label):
        vals = first_scalars(b["lines"], {"resource", "value", "max", "type_produced", "initial_amount"})
        if vals:
            out.append(vals)
    return out


def costs(block: list[str]) -> list[dict[str, str]]:
    out = []
    for b in block_after_label(block, "BuildingCostInfo"):
        vals = first_scalars(b["lines"], {"name", "building_time"})
        cb = block_after_label(b["lines"], "building_cost")
        if cb:
            for line in cb[0]["lines"]:
                m = re.match(r"^\s*([a-z][\w]*)\s+\"?([-0-9.]+)\"?", line)
                if m and m.group(1) not in {"building_cost"}:
                    vals[m.group(1)] = m.group(2)
        if vals:
            out.append(vals)
    return out


def selected_entity(raw: bytes, family: str) -> tuple[list[dict[str, Any]], list[str]]:
    ls = lines(raw)
    rows = []
    for eb in block_after_label(ls, "EntityBlueprint"):
        b = eb["lines"]
        top = first_scalars(b, {"name", "base_blueprint"})
        if not top.get("name"):
            continue
        row: dict[str, Any] = {"name": top["name"], "base_blueprint": top.get("base_blueprint"), "source_line": eb["start"]}
        bd = block_after_label(b, "BuildingDesc")
        if bd:
            row["building"] = first_scalars(bd[0]["lines"], {"name", "bp", "category", "localization_id", "description", "menu_icon", "order", "upgrade", "require", "exclude_terrain_types", "resource_requirement", "going_green_state"})
            row["building_costs"] = costs(bd[0]["lines"])
        conv = block_after_label(b, "ResourceConverterDesc")
        if conv:
            row["converter"] = {"inputs": resource_rows(conv[0]["lines"], "GameplayResource"), "outputs": resource_rows(conv[0]["lines"], "GameplayResource"), "priority": first_scalars(conv[0]["lines"], {"priority", "reset_interval"})}
            # Preserve in/out context separately where the native block has it.
            ctext = conv[0]["lines"]
            ins = block_after_label(ctext, "in")
            outs = block_after_label(ctext, "out")
            row["converter"]["inputs"] = resource_rows(ins[0]["lines"], "GameplayResource") if ins else []
            row["converter"]["outputs"] = resource_rows(outs[0]["lines"], "GameplayResource") if outs else []
        stor = block_after_label(b, "ResourceStorageDesc")
        if stor:
            row["storage"] = resource_rows(stor[0]["lines"], "Storage")
        health = block_after_label(b, "HealthDesc")
        if health:
            row["health"] = first_scalars(health[0]["lines"], {"max_health", "health", "regeneration", "regeneration_cooldown"})
        resist = block_after_label(b, "ResistanceComponent")
        if resist:
            row["resistance"] = scalar_lines(resist[0]["lines"])
        typ = block_after_label(b, "TypeDesc")
        if typ:
            row["type"] = first_scalars(typ[0]["lines"], {"type"})
        spawner = block_after_label(b, "UnitsSpawnerDesc")
        if spawner:
            row["spawner"] = first_scalars(spawner[0]["lines"], {"blueprint", "amount_on_single_spawn", "max_spawn", "time_to_spawn", "spawn_type", "defend_radius"})
        selectable = block_after_label(b, "SelectableDesc")
        if selectable:
            row["selectable"] = first_scalars(selectable[0]["lines"], {"content", "can_activate"})
        inv = block_after_label(b, "InventoryItemDesc")
        if inv:
            row["inventory"] = first_scalars(inv[0]["lines"], {"type", "subtype", "name", "description", "item_bp", "icon", "bigger_icon"})
        rc = block_after_label(b, "ResourceComponent")
        if rc:
            row["resource_component"] = first_scalars(rc[0]["lines"], {"type_produced", "initial_amount"})
        mod = block_after_label(b, "EntityModDesc")
        if mod:
            row["entity_mod"] = {"values": scalar_lines(mod[0]["lines"]), "entity_mods": scalar_lines(block_after_label(mod[0]["lines"], "entity_mods")[0]["lines"]) if block_after_label(mod[0]["lines"], "entity_mods") else {}, "boost_values": scalar_lines(block_after_label(mod[0]["lines"], "boost_values")[0]["lines"]) if block_after_label(mod[0]["lines"], "boost_values") else {}}
        refs = []
        for i, line in enumerate(b, 1):
            m = re.match(r"^\s*(base_blueprint|bp|upgrade|require|resource_requirement|script|item_bp|blueprint)\s+\"([^\"]+)\"", line)
            if m:
                refs.append({"key": m.group(1), "value": m.group(2), "line": i})
        if refs:
            row["references"] = refs
        if any(k in row for k in ("building", "health", "inventory", "resource_component", "entity_mod", "spawner", "selectable")):
            rows.append(row)
    return rows, ls


def parse_research(raw: bytes, archive: str, member: str, catalog_members: set[str], selected_names: set[str]) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for node in block_after_label(ls, "ResearchNode"):
        b = node["lines"]
        name = first_scalars(b, {"research_name"}).get("research_name")
        awards = []
        for ab in block_after_label(b, "ResearchAward"):
            vals = first_scalars(ab["lines"], {"blueprint", "is_visible"})
            if vals:
                token = vals.get("blueprint", "")
                candidates = [f"entities/{token}.ent", f"entities/{token}_item.ent"]
                vals["catalog_candidates"] = [x for x in candidates if x in catalog_members]
                awards.append(vals)
        if not awards:
            continue
        # Keep the named research cohorts bounded; award joins remain inside
        # those nodes and are resolved against the actual catalog.
        relevant = name in selected_names
        if not relevant:
            continue
        reqs = []
        for rb in block_after_label(b, "ResearchNodeRequirement"):
            vals = first_scalars(rb["lines"], {"research_name", "research_category", "render_line"})
            if vals: reqs.append(vals)
        rcosts = []
        for cb in block_after_label(b, "ResearchCost"):
            vals = first_scalars(cb["lines"], {"amount", "resource", "count"})
            if vals: rcosts.append(vals)
        out.append({"archive": archive, "member": member, "source_line": node["start"], "research_name": name, "requirements": reqs, "costs": rcosts, "awards": awards, "qualification": "native ResearchNode context; no unlock/effective mode semantics inferred"})
    return out


def parse_named_table(raw: bytes, prefixes: tuple[str, ...], mode: str) -> list[dict[str, Any]]:
    ls = lines(raw)
    out = []
    for i, line in enumerate(ls):
        key = line.strip()
        if not any(key.startswith(x) for x in prefixes):
            continue
        j = i + 1
        while j < len(ls) and not ls[j].strip(): j += 1
        if j >= len(ls) or ls[j].strip() != "{": continue
        end = brace_end(ls, j)
        block = ls[i:end+1]
        if mode == "mods":
            d = block_after_label(block, "EntityModDesc")
            out.append({"key": key, "source_line": i+1, "values": scalar_lines(d[0]["lines"]) if d else {}})
            if d:
                for sub in ("boost_values", "entity_mods", "mod_flags", "random_max_values"):
                    sb = block_after_label(d[0]["lines"], sub)
                    if sb: out[-1][sub] = scalar_lines(sb[0]["lines"])
        elif mode == "crafting":
            costs_row = []
            for cb in block_after_label(block, "ResearchCost"):
                vals = first_scalars(cb["lines"], {"count", "resource", "amount"})
                if vals: costs_row.append(vals)
            out.append({"key": key, "source_line": i+1, "costs": costs_row, "is_unique": first_scalars(block, {"is_unique"}).get("is_unique")})
    return out


def write_chunks(out: Path, prefix: str, key: str, rows: list[dict[str, Any]], max_bytes: int = 650_000) -> list[str]:
    chunks: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    size = 0
    for row in rows:
        row_size = len(json.dumps(row, ensure_ascii=False))
        if current and size + row_size > max_bytes:
            chunks.append(current)
            current = []
            size = 0
        current.append(row)
        size += row_size
    if current or not chunks:
        chunks.append(current)
    result = []
    for i, chunk in enumerate(chunks, 1):
        name = f"{prefix}_{i:02d}.json"
        (out / name).write_text(json.dumps({"schema": "ggk.t20.cross-family.chunk.r1", "chunk": i, "total_chunks": len(chunks), key: chunk}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        result.append(name)
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("game_root")
    ap.add_argument("output_dir")
    args = ap.parse_args()
    root = Path(args.game_root).resolve(); out = Path(args.output_dir).resolve(); out.mkdir(parents=True, exist_ok=True)
    packages = package_paths(root); opened=[]; catalog_members=set(); occurrence_map=collections.defaultdict(list)
    try:
        for rel in packages: opened.append((rel, zipfile.ZipFile(root/rel)))
        for archive,zf in opened:
            for info in zf.infolist():
                n=info.filename.replace("\\","/")
                if n.startswith("entities/") and n.endswith(".ent"):
                    catalog_members.add(n); occurrence_map[n].append({"archive":archive,"member":n,"occurrence":len(occurrence_map[n])+1,"central_index":zf.infolist().index(info) if False else None,"bytes":info.file_size,"crc32":f"{info.CRC:08x}"})
        cohorts={k:[] for k in FAMILY_PREFIXES}; all_rows=[]; source_files=[]
        for archive,zf in opened:
            counts=collections.Counter()
            for index,info in enumerate(zf.infolist()):
                member=info.filename.replace("\\","/")
                family=next((k for k,p in FAMILY_PREFIXES.items() if member.startswith(p)),None)
                if not family or not member.endswith(".ent") or info.is_dir(): continue
                counts[member]+=1; raw=zf.read(info); parsed,_=selected_entity(raw,family)
                for r in parsed:
                    row={"archive":archive,"member":member,"occurrence":counts[member],"central_index":index,"bytes":info.file_size,"crc32":f"{info.CRC:08x}","sha256":sha256(raw),"family":family,"path_identifier":member[:-4],"definition":r}
                    cohorts[family].append(row); all_rows.append(row)
        # Common property tables and recipe/mod relationships.
        table_obs={"entity_mods":[],"crafting":[]}
        for archive,zf in opened:
            for member,mode,prefixes in [("scripts/blueprint_tables/entity_mods.dat","mods",("items/upgrades/","items/skills/")),("scripts/blueprint_tables/crafting_table.dat","crafting",("items/upgrades/","items/skills/","items/consumables/","items/loot/resources/"))]:
                if member not in zf.namelist(): continue
                raw=zf.read(member); rows=parse_named_table(raw,prefixes,mode); table_obs["entity_mods" if mode=="mods" else "crafting"].append({"archive":archive,"member":member,"bytes":len(raw),"sha256":sha256(raw),"rows":rows})
        selected_names={"gui/menu/research/name/basic_energy_production","gui/menu/research/name/basic_structures","gui/menu/research/name/buildings_handling"}
        research=[]
        for archive,zf in opened:
            for member in zf.namelist():
                if RESEARCH_RE.match(member): research.extend(parse_research(zf.read(member),archive,member,catalog_members,selected_names))
        # Source-backed downstream relationships: converter resource references
        # and research award tokens resolved to exact catalog members when found.
        relationships=[]
        for row in all_rows:
            d=row["definition"]
            for ref in d.get("references",[]):
                value=ref["value"]; candidates=[f"entities/{value}.ent",f"entities/{value}_item.ent"]
                resolved=[x for x in candidates if x in catalog_members]
                if ref["key"] in {"upgrade","require","resource_requirement","item_bp","blueprint"}:
                    relationships.append({"kind":ref["key"],"from":row["path_identifier"],"value":value,"resolved_members":resolved,"source":{"archive":row["archive"],"member":row["member"],"line":ref["line"]}})
            for typ in ("converter","resource_component"):
                if typ in d: relationships.append({"kind":typ,"from":row["path_identifier"],"value":d[typ],"source":{"archive":row["archive"],"member":row["member"]}})
        for node in research:
            for award in node["awards"]:
                relationships.append({"kind":"research_award","from":node["research_name"],"value":award.get("blueprint"),"resolved_members":award.get("catalog_candidates",[]),"source":{"archive":node["archive"],"member":node["member"],"line":node["source_line"]}})
        variants=[]; by=collections.defaultdict(list)
        for row in all_rows: by[row["path_identifier"]].append(row)
        for path,rows in sorted(by.items()):
            if len(rows)>1:
                variants.append({"path_identifier":path,"sources":[{"archive":r["archive"],"member":r["member"],"sha256":r["sha256"],"bytes":r["bytes"],"definition_name":r["definition"].get("name")} for r in rows],"different_sha256":len({r["sha256"] for r in rows})>1})
        index={"schema":"ggk.t20.cross-family-wiki.r1","delivery":"T20 CROSS-FAMILY-WIKI-R1","status":"actual_native_cross_family_projection","authority":{"main_head":"b2580a46c3c9c601070d669013dd7ab5e9533b10","agents_blob":"ad7fb2a1dad6af1c4d1e90f4088d3e1fbdaff0a2","active_blob":"1aa12e6779e48d71be91cd916a19ac2d7d25c18b","request_commit":"05bebbf50abad1ab3d29039b995935d23dd67c45","request_blob":"bd3389a31bad7511d1520f75ddb812d166ebb8ca","frontier_commit":"78c337ffcb8aad4828bd868ccac4c3a3912e3e48","frontier_blob":"2506de758c8f2dd093e03114b83c5c80ac44ca3b","branch":"handoff/arc-06","return":"handoffs/T20/CROSS-FAMILY-WIKI-R1/return/"},"source":{"appid":"780310","buildid":"22623738","scope":"riftbreaker","operation":"read-only ZIP member reads and bounded native parser","game_root":"redacted-local-authorized-root"},"coverage":{"packages":len(packages),"cohorts":{k:len(v) for k,v in cohorts.items()},"definition_rows":len(all_rows),"research_nodes":len(research),"relationships":len(relationships),"entity_mod_sources":sum(len(x["rows"]) for x in table_obs["entity_mods"]),"crafting_sources":sum(len(x["rows"]) for x in table_obs["crafting"]),"variant_groups":len(variants),"catalog_exact_member_count":len(catalog_members)},"limits":["Source paths and declarations are not automatic runtime identity or effective precedence.","No game launch, modification, behavioral observation or loader semantics were inferred.","Full native members and private local paths are withheld.","Research nodes are bounded to selected cohort awards and the three named research families.","Absent/empty fields are not zero or proof of absence."],"artifacts":{"buildings":"BUILDINGS.json","units":"UNITS.json","items":"ITEMS_UPGRADES.json","research":"RESEARCH.json","relationships":"RELATIONSHIPS.json","comparisons":"COMPARISONS.json","tables":"TABLES.json","summary":"SUMMARY.json","query":"t20_cross_family_query.py","verification":"t20_cross_family_verify.py"}}
        building_rows=sum((cohorts[k] for k in cohorts if k.startswith("buildings_")),[])
        unit_rows=sum((cohorts[k] for k in cohorts if k.startswith("units_")),[])
        item_rows=sum((cohorts[k] for k in cohorts if k.startswith("items_")),[])
        index["artifacts"]["buildings"] = write_chunks(out, "BUILDINGS", "rows", building_rows)
        index["artifacts"]["units"] = write_chunks(out, "UNITS", "rows", unit_rows)
        index["artifacts"]["items"] = write_chunks(out, "ITEMS_UPGRADES", "rows", item_rows)
        index["artifacts"]["research"] = write_chunks(out, "RESEARCH", "nodes", research)
        index["artifacts"]["relationships"] = write_chunks(out, "RELATIONSHIPS", "relationships", relationships)
        (out/"INDEX.json").write_text(json.dumps(index,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        (out/"COMPARISONS.json").write_text(json.dumps({"schema":"ggk.t20.cross-family.comparisons.r1","variants":variants,"qualification":"archives remain separate; no effective pack selected"},ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        (out/"TABLES.json").write_text(json.dumps({"schema":"ggk.t20.cross-family.tables.r1","tables":table_obs},ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        summary={"packages":len(packages),"cohorts":{k:len(v) for k,v in cohorts.items()},"definition_rows":len(all_rows),"research_nodes":len(research),"relationships":len(relationships),"entity_mod_rows":sum(len(x["rows"]) for x in table_obs["entity_mods"]),"crafting_rows":sum(len(x["rows"]) for x in table_obs["crafting"]),"variant_groups":len(variants)}
        (out/"SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8"); print(json.dumps(summary,ensure_ascii=False,sort_keys=True))
    finally:
        for _,zf in opened: zf.close()
    return 0

if __name__ == "__main__": raise SystemExit(main())

