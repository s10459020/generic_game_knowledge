import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


SNAPSHOT = {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
BASE_MANIFEST = {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}
REV = "rb-r20-stock-flow-1"
TARGETS = ["bio_composter", "bio_condenser", "gas_extractor", "gas_filtering_plant", "gas_powerplant"]
FACILITY_STEMS = {
    "bio_composter": "entities/buildings/resources/bio_composter",
    "bio_condenser": "entities/buildings/resources/bio_condenser",
    "gas_extractor": "entities/buildings/resources/gas_extractor",
    "gas_filtering_plant": "entities/buildings/resources/gas_filtering_plant",
    "gas_powerplant": "entities/buildings/energy/gas_powerplant",
}
EXTRA_ENTITY_STEMS = {
    "plant_biomass_powerplant": "entities/buildings/energy/plant_biomass_powerplant",
    "communications_hub": "entities/buildings/main/communications_hub",
    "energy_storage": "entities/buildings/energy/energy_storage",
    "liquid_material_storage": "entities/buildings/resources/liquid_material_storage",
}
RESOURCE_MEMBERS = [
    "entities/resources/resource_energy.ent",
    "entities/resources/resource_flammable_gas.ent",
    "entities/resources/resource_sludge.ent",
    "entities/resources/volume_resource_flammable_gas.ent",
    "entities/resources/volume_resource_sludge.ent",
    "entities/resources/volume_resource_water.ent",
    "entities/resources/volume_resource_mud.ent",
    "entities/items/loot/resources/biomass_plant.ent",
]
SCRIPT_MEMBERS = [
    "lua/buildings/resources/gas_extractor.lua",
    "lua/buildings/main/communications_hub.lua",
    "lua/items/misc/resource_giver.lua",
]
RESEARCH_NAMES = {"gas_energy_lvl1", "gas_energy_lvl2", "gas_energy_lvl3", "resource_handling_liquid_lvl2", "resource_handling_liquid_lvl3"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def brace_end(text, open_pos):
    depth = 0
    quote = False
    escape = False
    for i in range(open_pos, len(text)):
        ch = text[i]
        if quote:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                quote = False
            continue
        if ch == '"':
            quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced braces")


def line_no(text, pos):
    return text.count("\n", 0, pos) + 1


def named_blocks(text, token):
    rx = re.compile(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$")
    for m in rx.finditer(text):
        op = text.find("{", m.end())
        if op < 0:
            continue
        cl = brace_end(text, op)
        yield {"start": line_no(text, m.start()), "end": line_no(text, cl), "sha256": sha(text[op + 1:cl].encode()), "text": text[op + 1:cl]}


def first_field(text, key):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", text)
    return (m.group(1) or m.group(2)) if m else None


def direct_field(text, key):
    depth = 0
    for line in text.splitlines():
        stripped = line.strip()
        if depth == 0:
            m = re.match(r"^" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", stripped)
            if m:
                return m.group(1) or m.group(2)
        depth += line.count("{") - line.count("}")
    return None


def child_block(text, token):
    rx = re.search(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$", text)
    if not rx:
        return None
    op = text.find("{", rx.end())
    if op < 0:
        return None
    cl = brace_end(text, op)
    return {"start": line_no(text, rx.start()), "end": line_no(text, cl), "sha256": sha(text[op + 1:cl].encode()), "text": text[op + 1:cl]}


def scalar(text, key):
    return first_field(text, key)


def gameplay_rows(group_text):
    out = []
    for b in named_blocks(group_text, "GameplayResource"):
        out.append({"resource": scalar(b["text"], "resource"), "value": scalar(b["text"], "value"), "attachment": scalar(b["text"], "attachment")})
    return out


def converter_data(block):
    out = {"in": [], "out": [], "priority": scalar(block, "priority"), "reset_interval": scalar(block, "reset_interval"), "scope": {}}
    for direction in ("in", "out"):
        g = child_block(block, direction)
        if g:
            out[direction] = gameplay_rows(g["text"])
            out["scope"][direction] = {k: g[k] for k in ("start", "end", "sha256")}
    return out


def storage_data(block):
    out = []
    st = child_block(block, "Storages")
    if not st:
        return out
    for b in named_blocks(st["text"], "Storage"):
        out.append({"group": scalar(b["text"], "group"), "resource": scalar(b["text"], "resource"), "max": scalar(b["text"], "max"), "attachment": scalar(b["text"], "attachment"), "lineScope": {k: b[k] for k in ("start", "end", "sha256")}})
    return out


def entity_projection(member, raw):
    text = raw.decode("utf-8", "replace")
    conv = child_block(text, "ResourceConverterDesc")
    storage = child_block(text, "ResourceStorageDesc")
    sites = re.findall(r'(?m)^\s*resource_requirement\s+"([^"]+)"', text)
    requires = re.findall(r'(?m)^\s*require\s+"([^"]+)"', text)
    scripts = re.findall(r'(?m)^\s*script\s+"([^"]+)"', text)
    converter = converter_data(conv["text"]) if conv else None
    if converter:
        for scope in converter["scope"].values():
            scope["start"] += conv["start"]
            scope["end"] += conv["start"]
    storage_rows = storage_data(storage["text"]) if storage else []
    if storage:
        for row in storage_rows:
            row["lineScope"]["start"] += storage["start"]
            row["lineScope"]["end"] += storage["start"]
    return {"member": member, "kind": "entity", "line_count": len(text.splitlines()), "requires": requires, "resource_requirement": sites, "scripts": scripts, "converter": converter, "converterScope": {k: conv[k] for k in ("start", "end", "sha256")} if conv else None, "storage": storage_rows, "storageScope": {k: storage[k] for k in ("start", "end", "sha256")} if storage else None}


def resource_projection(member, raw):
    text = raw.decode("utf-8", "replace")
    rc = child_block(text, "ResourceComponent")
    rv = child_block(text, "ResourceVolumeDesc")
    return {"member": member, "kind": "resource", "line_count": len(text.splitlines()), "name": scalar(text, "name"), "type": scalar(text, "type"), "resourceComponent": {"type_produced": scalar(rc["text"], "type_produced"), "initial_amount": scalar(rc["text"], "initial_amount"), "lineScope": {k: rc[k] for k in ("start", "end", "sha256")}} if rc else None, "resourceVolume": {"type": scalar(rv["text"], "type"), "amount": scalar(rv["text"], "amount"), "infinity": scalar(rv["text"], "infinity"), "condition": scalar(rv["text"], "condition"), "lineScope": {k: rv[k] for k in ("start", "end", "sha256")}} if rv else None}


def script_projection(member, raw):
    lines = raw.decode("utf-8", "replace").splitlines()
    selected = []
    needles = {"gas_extractor.lua": ["GetResourceVeins", "RemoveComponent", "RecreateComponentFromBlueprintRequest"], "communications_hub.lua": ["OpenResearchRequest", "UnlockLoot"], "resource_giver.lua": ["GetResourceAmount", "AddResourceAmount", "ChangeResourceAmount"]}
    for i, line in enumerate(lines):
        if any(n in line for n in needles.get(member.rsplit("/", 1)[-1], [])):
            selected.append({"line": i + 1, "text": line.strip()})
    return {"member": member, "kind": "script", "line_count": len(lines), "selected": selected, "scriptBoundary": "static call names only; no engine semantics inferred"}


def research_nodes(member, raw):
    text = raw.decode("utf-8", "replace")
    rows = []
    for n in named_blocks(text, "ResearchNode"):
        name = direct_field(n["text"], "research_name")
        if not name or not any(name.endswith(x) for x in RESEARCH_NAMES):
            continue
        req = child_block(n["text"], "requirements")
        req_rows = []
        if req:
            for b in named_blocks(req["text"], "ResearchNodeRequirement"):
                req_rows.append({"research_name": scalar(b["text"], "research_name"), "research_category": scalar(b["text"], "research_category"), "render_line": scalar(b["text"], "render_line")})
        costs = []
        costs_block = child_block(n["text"], "research_costs")
        if costs_block:
            for b in named_blocks(costs_block["text"], "ResearchCost"):
                costs.append({"amount": scalar(b["text"], "amount"), "resource": scalar(b["text"], "resource"), "count": scalar(b["text"], "count")})
        awards = []
        awards_block = child_block(n["text"], "research_awards")
        if awards_block:
            for b in named_blocks(awards_block["text"], "ResearchAward"):
                awards.append({"blueprint": scalar(b["text"], "blueprint"), "is_visible": scalar(b["text"], "is_visible")})
        rows.append({"member": member, "research_name": name, "requirements": req_rows, "research_costs": costs, "awards": awards, "lineScope": {k: n[k] for k in ("start", "end", "sha256")}})
    return rows


def ref(rid):
    return {"scope": "riftbreaker", "id": rid, "revision": REV}


def asset(archive, archive_sha, member, member_sha, selector):
    return {"location": archive + "::" + member, "revision": archive_sha, "digest": member_sha, "selector": selector}


def rec(rid, kind, content, evidence, inputs=None, status="ok", qualification="observed", coverage="partial", demands=None):
    return {"id": rid, "schema": "ggk.record.r3", "kind": kind, "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "knowledgeRevision": REV}, "status": status, "qualification": qualification, "content": content, "inputs": inputs or [SNAPSHOT], "evidence": evidence, "coverage": {"state": coverage, "demandRefs": demands or [], "limits": ["static source", "no engine units/effective semantics"]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root, out = Path(args.game_root), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    source_files = []
    # Entity definitions are in the authorized base pack; research has two selected variants.
    entity_members = []
    for stem in list(FACILITY_STEMS.values()) + list(EXTRA_ENTITY_STEMS.values()):
        for suffix in (".ent", "_lvl_2.ent", "_lvl_3.ent"):
            member = stem + suffix
            if member not in entity_members:
                entity_members.append(member)
    for member in entity_members:
        source_files.append(("packs/00_win_data.zip", member, "entity"))
    for member in RESOURCE_MEMBERS:
        source_files.append(("packs/00_win_data.zip", member, "resource"))
    for member in SCRIPT_MEMBERS:
        source_files.append(("packs/00_win_data.zip", member, "script"))
    source_files.extend([("packs/00_win_data.zip", "scripts/research/research_tree.rt", "research"), ("packs/04_win_data.zip", "scripts/research/research_tree.rt", "research")])

    assets = []
    projections = []
    archive_hashes = {}
    for archive, member, kind in source_files:
        apath = root / archive
        with zipfile.ZipFile(apath) as z:
            if member not in z.namelist():
                continue
            raw = z.read(member)
        if archive not in archive_hashes:
            archive_hashes[archive] = sha(apath.read_bytes())
        archive_sha = archive_hashes[archive]
        member_sha = sha(raw)
        if kind == "entity":
            projection = entity_projection(member, raw)
        elif kind == "resource":
            projection = resource_projection(member, raw)
        elif kind == "script":
            projection = script_projection(member, raw)
        else:
            projection = {"member": member, "kind": "research", "line_count": len(raw.decode("utf-8", "replace").splitlines()), "nodes": research_nodes(member, raw), "scopedReferenceOnly": "resource_handling_liquid_lvl1 is searched as a reference target; no direct node name is admitted unless structurally found"}
        projection["_archive"] = archive
        aid = f"{archive}:{member}"
        assets.append({"archive": archive, "member": member, "kind": kind, "archive_sha256": archive_sha, "member_sha256": member_sha, "bytes": len(raw), "asset_id": aid})
        projections.append(projection)

    observations = []
    asset_obs = {}
    for a, p in zip(assets, projections):
        safe = re.sub(r"[^A-Za-z0-9]+", "-", a["member"]).strip("-")
        oid = "riftbreaker:r20:observation:" + safe
        ev = [asset(a["archive"], a["archive_sha256"], a["member"], a["member_sha256"], "bounded structural projection")]
        if p["kind"] == "entity":
            native_token = {"converter": p["converter"], "storage": p["storage"], "siteRequirement": p["resource_requirement"], "requires": p["requires"], "scripts": p["scripts"]}
            limits = ["value/priority/reset_interval have no proven units or cadence", "site requirement is kept separate from converter input"]
            loc_windows = [x for x in [p.get("converterScope"), p.get("storageScope")] if x]
        elif p["kind"] == "resource":
            native_token = {"name": p["name"], "type": p["type"], "resourceComponent": p["resourceComponent"], "resourceVolume": p["resourceVolume"]}
            limits = ["resource component/volume declarations do not prove inventory or depletion semantics"]
            loc_windows = [x["lineScope"] for x in [p.get("resourceComponent"), p.get("resourceVolume")] if x]
        elif p["kind"] == "script":
            native_token = {"selectedCalls": p["selected"], "scriptBoundary": p["scriptBoundary"]}
            limits = ["static call names only; engine implementation is outside source scope"]
            loc_windows = []
        else:
            native_token = {"researchNodes": p["nodes"], "referenceSearch": "resource_handling_liquid_lvl1"}
            limits = ["research resource/count fields are native tokens; no payment/accumulation semantics"]
            loc_windows = [n["lineScope"] for n in p["nodes"]]
        obs = rec(oid, "analyze.observation", {"acquisitionRef": ref("riftbreaker:r20:acquisition:" + safe), "nativeLocator": {"archive": a["archive"], "member": a["member"], "windows": loc_windows, "member_sha256": a["member_sha256"]}, "nativeKey": a["member"], "nativeToken": native_token, "sequenceOrOccurrence": {"asset": a["asset_id"], "kind": p["kind"]}, "parentContext": {"archive_sha256": a["archive_sha256"], "bytes": a["bytes"]}, "observationLimits": limits}, ev, inputs=[SNAPSHOT, ref("riftbreaker:r20:acquisition:" + safe)])
        observations.append(obs)
        asset_obs[a["asset_id"]] = {"id": oid, "record": obs}

    locators, acquisitions = [], []
    for a in assets:
        safe = re.sub(r"[^A-Za-z0-9]+", "-", a["member"]).strip("-")
        lid = "riftbreaker:r20:locator:" + safe
        aid = "riftbreaker:r20:acquisition:" + safe
        obs_id = asset_obs[a["asset_id"]]["id"]
        p = next(p for p in projections if p["member"] == a["member"] and p.get("_archive") == a["archive"])
        if p["kind"] == "entity":
            windows = [x for x in [p.get("converterScope"), p.get("storageScope")] if x]
        elif p["kind"] == "resource":
            windows = [x["lineScope"] for x in [p.get("resourceComponent"), p.get("resourceVolume")] if x]
        elif p["kind"] == "research":
            windows = [n["lineScope"] for n in p["nodes"]]
        else:
            windows = []
        ev = [asset(a["archive"], a["archive_sha256"], a["member"], a["member_sha256"], "selected windows and structural fields")]
        locators.append(rec(lid, "source.locator", {"snapshotRef": SNAPSHOT, "nativeAddress": {"archive": a["archive"], "member": a["member"], "windows": windows}, "identityEvidence": "selected member and bounded structural windows", "ambiguity": "candidate source projection; no effective engine semantics"}, ev))
        acquisitions.append(rec(aid, "source.acquisition", {"snapshotRef": SNAPSHOT, "locatorRef": ref(lid), "operation": "read-only zip member extraction and balanced block projection", "resultRef": ref(obs_id), "nativeContext": {"archive": a["archive"], "member": a["member"], "member_sha256": a["member_sha256"], "window_count": len(windows)}, "integrityEvidence": {"archive_sha256": a["archive_sha256"], "member_sha256": a["member_sha256"]}, "diagnostics": "bounded allowlist; no original export"}, ev, inputs=[SNAPSHOT, ref(lid)]))

    qid, did, gid, rid = "riftbreaker:r20:question:roles-units", "riftbreaker:r20:demand:roles-units", "riftbreaker:r20:gap:engine-semantics", "riftbreaker:r20:result:roles-units"
    qev = [asset(a["archive"], a["archive_sha256"], a["member"], a["member_sha256"], "R20 selected asset") for a in assets[:3]]
    question = rec(qid, "app.question", {"userRequest": "Which selected energy/download/liquid technology fields are source-visible roles or capacities, and which quantitative/temporal interpretations remain unknown?", "goalRefs": ["T20 STOCK-FLOW-SEMANTICS-R20", "reduce conditional Guide assumptions"], "initialStateRef": SNAPSHOT, "constraints": ["existing authorized static read-only scope", "no runtime/gameplay", "no repeated R19 award extraction"], "gameScope": {"app_id": "780310", "build_id": "22623738", "targets": TARGETS + ["plant_biomass_powerplant", "communications_hub"]}, "requiredEvidence": ["ResourceConverterDesc", "ResourceStorageDesc", "ResourceComponent/ResourceVolumeDesc", "research prerequisites/costs", "bounded script links"], "successCriteria": "each positive statement is tied to a saved observation/native window and each unit/effective semantic boundary is explicit"}, qev, coverage="sufficient_for_named_demand")
    demand = rec(did, "app.demand", {"questionRef": ref(qid), "goalRefs": ["T20 STOCK-FLOW-SEMANTICS-R20"], "requiredKnowledge": ["converter input/output token roles", "storage max and group scope", "site token vs converter input", "resource component/volume role", "liquid prerequisite research nodes and costs", "download chain", "unit/effective boundaries"], "reason": "R26 arithmetic is conditional and must not be read as actual rates, costs or cadence", "knownRefs": [ref(x["id"]) for x in observations[:8]], "missing": ["engine units", "event ordering", "payment/depletion", "effective research completion", "download accumulation semantics"], "sufficiencyCondition": "source-visible claims can be consumed without converting tokens to rates or seconds", "statusDetail": "satisfied for bounded source role/field query; semantic engine boundary unresolved"}, qev, inputs=[SNAPSHOT, ref(qid)], coverage="sufficient_for_named_demand", demands=[ref(qid)])
    gap = rec(gid, "analyze.gap", {"missingKnowledgeOrSource": "engine interpretation of converter value, priority, reset_interval, storage max, resource volume amount/infinity, and research count/payment", "attemptedMethods": ["balanced entity block extraction", "selected resource/volume definition extraction", "bounded script call scan", "research node prerequisite/cost extraction", "search for direct resource_handling_liquid_lvl1 definition and download resource definition"], "reason": "static declarations expose tokens and structure but not engine implementation or runtime state", "nextEvidenceOrStopCondition": "stop at candidate source roles; require separately authorized engine/runtime evidence before rate, seconds, payment, depletion or effective unlock wording", "demandRef": ref(did)}, qev, inputs=[SNAPSHOT, ref(did)], status="unknown", qualification="unknown", demands=[ref(did)])
    result = rec(rid, "app.result", {"questionRef": ref(qid), "knowledgeRevision": REV, "usedKnowledgeRefs": [ref(x["id"]) for x in observations] + [ref(gid)], "assumptions": ["native numeric tokens are reported literally", "site declarations and converter inputs are separate fields", "R19 award records are reused only as prior context, not re-extracted"], "goalEvaluation": "source-visible field roles are grounded for selected facilities, resources, scripts and liquid research nodes; quantitative/temporal/effective semantics remain unknown", "resultKind": "conditional_source_result", "answer": {"qualifiedRoles": ["converter in/out token declarations", "named ResourceStorageDesc max", "group-local storage declaration", "ResourceComponent type_produced/initial_amount", "ResourceVolumeDesc type/amount/infinity/condition", "research prerequisite and ResearchCost token"], "notQualified": ["rate", "seconds/ticks", "payment", "depletion", "effective unlock", "download accumulation"]}, "unresolvedDemandRefs": [ref(gid)], "verificationRefs": [{"location": "handoffs/T20/STOCK-FLOW-SEMANTICS-R20/return/INDEPENDENT_CHECK.json", "revision": "r20-final", "digest": "PENDING", "selector": "distinct static source reparse"}], "limits": ["candidate only", "no engine/runtime semantics", "selected members only", "no broad original export"]}, qev, inputs=[SNAPSHOT, ref(qid), ref(did)] + [ref(x["id"]) for x in observations], coverage="sufficient_for_named_demand", demands=[ref(did)])

    contribution = {"schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r20-stock-flow-semantics", "scope": "riftbreaker", "baseManifestRef": BASE_MANIFEST, "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [SNAPSHOT], "definitionRevisionRefs": [], "changes": {"source": {"source.locator": locators, "source.acquisition": acquisitions}, "analyze": {"analyze.observation": observations, "analyze.gap": [gap]}, "app": {"app.question": [question], "app.demand": [demand], "app.result": [result]}}, "unresolvedRefs": [ref(gid)], "verificationRefs": [{"location": "handoffs/T20/STOCK-FLOW-SEMANTICS-R20/return/INDEPENDENT_CHECK.json", "revision": "r20-final", "digest": "PENDING", "selector": "distinct static source reparse"}], "executionRecordRef": {"location": "handoffs/T20/STOCK-FLOW-SEMANTICS-R20/return/EXECUTION.json", "revision": "r20-final", "digest": "PENDING", "selector": "actual commands and outputs"}}
    search = {"schema": "ggk.t20.stock_flow_r20.search_results", "source_assets": assets, "entity_projections": [p for p in projections if p["kind"] == "entity"], "resource_projections": [p for p in projections if p["kind"] == "resource"], "script_projections": [p for p in projections if p["kind"] == "script"], "research_projections": [p for p in projections if p["kind"] == "research"], "scoped_unknowns": ["no direct resource definition member for download found in selected resources allowlist", "resource_handling_liquid_lvl1 occurred as a requirement reference in selected trees but no direct named node was admitted by this parser", "numeric value/count/max/amount/reset_interval units and effective behavior are unknown"]}
    boundaries = {"schema": "ggk.t20.stock_flow_r20.semantic_boundaries", "qualified": [{"claim": "converter input/output", "basis": "GameplayResource resource/value under ResourceConverterDesc"}, {"claim": "facility storage", "basis": "Storage resource/max or group/max under ResourceStorageDesc"}, {"claim": "site token", "basis": "resource_requirement plus matching ResourceVolumeDesc type"}, {"claim": "resource item/component", "basis": "ResourceComponent type_produced/initial_amount"}, {"claim": "research cost/prerequisite", "basis": "ResearchNodeRequirement and ResearchCost native fields"}], "not_qualified": [{"claim": "value is rate or per-second", "reason": "no unit field/engine rule"}, {"claim": "reset_interval is seconds/ticks", "reason": "literal only"}, {"claim": "storage max is global capacity", "reason": "facility-local declaration only"}, {"claim": "volume amount is depletion", "reason": "ResourceVolumeDesc literal only"}, {"claim": "download accumulates or pays research", "reason": "no selected resource component/consumer semantics"}]}
    before_after = {"schema": "ggk.t20.stock_flow_r20.before_after", "before": {"r26": "conditional arithmetic distinguishes tokens hypothetically but leaves rates/capacity/debit/clock/effective semantics unresolved", "r19": "provider awards and prerequisites available as exact prior records"}, "after": {"new_source_roles": ["converter/storage/site/resource-volume/research-token boundaries"], "new_unknowns": ["engine units and cadence remain open"], "changed_query": "type-ready converter declarations under two initial type sets, with localized observation withdrawal"}}
    result_json = {"schema": "ggk.t20.stock_flow_r20.result", "status": "candidate", "asset_count": len(assets), "observation_count": len(observations), "facility_count": len([p for p in projections if p["kind"] == "entity"]), "research_variant_count": 2, "qualified_role_groups": 5, "effective_semantics": "unknown"}
    (out / "SEARCH_RESULTS.json").write_text(json.dumps(search, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SOURCE_EVIDENCE.json").write_text(json.dumps({"schema": "ggk.t20.stock_flow_r20.source_evidence", "assets": assets, "projections": projections, "method": "allowlisted balanced-block and bounded script-call extraction", "limits": ["compact projection only", "no original export", "no engine semantics"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SEMANTIC_BOUNDARIES.json").write_text(json.dumps(boundaries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "BEFORE_AFTER.json").write_text(json.dumps(before_after, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "RESULT.json").write_text(json.dumps(result_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"assets": len(assets), "observations": len(observations), "locators": len(locators), "acquisitions": len(acquisitions), "facility_entities": len([p for p in projections if p["kind"] == "entity"]), "research_nodes": sum(len(p.get("nodes", [])) for p in projections if p["kind"] == "research")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
