import hashlib
import json
import re
import zipfile
from pathlib import Path

SNAPSHOT = {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
BASE_MANIFEST = {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}
REV = "rb-r21-guide-formalization-1"
NODE_NAMES = {"headquarters_lvl3", "headquarters_lvl4", "headquarters_lvl5", "resource_handling_liquid_lvl1", "resource_handling_liquid_lvl2", "resource_handling_liquid_lvl3", "gas_energy_lvl1", "gas_energy_lvl2", "gas_energy_lvl3", "gas_extractor_lvl1", "gas_extractor_lvl2", "gas_extractor_lvl3"}
ENTITY_MEMBERS = [
    "entities/buildings/main/headquarters_lvl_3.ent",
    "entities/buildings/main/headquarters_lvl_4.ent",
    "entities/buildings/main/headquarters_lvl_5.ent",
]
SCRIPT_MEMBERS = [
    "lua/research/requirements/building_exists.lua",
    "lua/research/requirements/global_award.lua",
    "lua/research/requirements/item_collected.lua",
    "lua/research/add_item.lua",
    "lua/research/limit_increase.lua",
    "lua/buildings/main/communications_hub.lua",
    "lua/buildings/main/headquarters.lua",
    "lua/buildings/resources/gas_extractor.lua",
    "lua/buildings/building_creator.lua",
]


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


def blocks(text, token):
    rx = re.compile(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$")
    for m in rx.finditer(text):
        op = text.find("{", m.end())
        if op < 0:
            continue
        cl = brace_end(text, op)
        yield {"start": line_no(text, m.start()), "end": line_no(text, cl), "sha256": sha(text[op + 1:cl].encode()), "text": text[op + 1:cl]}


def child(text, token):
    return next(blocks(text, token), None)


def scalar(text, key):
    m = re.search(r"(?m)^\s*" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", text)
    return (m.group(1) or m.group(2)) if m else None


def direct(text, key):
    depth = 0
    for line in text.splitlines():
        stripped = line.strip()
        if depth == 0:
            m = re.match(r"^" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", stripped)
            if m:
                return m.group(1) or m.group(2)
        depth += line.count("{") - line.count("}")
    return None


def basename(name):
    return name.rsplit("/", 1)[-1]


def ref(rid):
    return {"scope": "riftbreaker", "id": rid, "revision": REV}


def evidence(archive, archive_sha, member, member_sha, selector):
    return {"location": archive + "::" + member, "revision": archive_sha, "digest": member_sha, "selector": selector}


def record(rid, kind, content, ev, inputs=None, qualification="observed", coverage="partial", status="ok", demands=None):
    return {"id": rid, "schema": "ggk.record.r3", "kind": kind, "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "knowledgeRevision": REV}, "status": status, "qualification": qualification, "content": content, "inputs": inputs or [SNAPSHOT], "evidence": ev, "coverage": {"state": coverage, "demandRefs": demands or [], "limits": ["bounded static source", "no runtime/effective semantics"]}}


def entity_projection(member, raw):
    text = raw.decode("utf-8", "replace")
    bd = child(text, "BuildingDesc")
    costs = child(bd["text"], "costs") if bd else None
    cost_rows = []
    if costs:
        for b in blocks(costs["text"], "BuildingCostInfo"):
            bc = child(b["text"], "building_cost")
            cost_rows.append({"name": scalar(b["text"], "name"), "building_time": scalar(b["text"], "building_time"), "cost": {k: scalar(bc["text"], k) for k in ["carbonium", "steel", "palladium", "uranium"]} if bc else {}, "lineScope": {"start": costs["start"] + b["start"], "end": costs["start"] + b["end"], "sha256": b["sha256"]}})
    converter = child(text, "ResourceConverterDesc")
    converter_data = None
    if converter:
        rows = {"in": [], "out": []}
        for direction in ["in", "out"]:
            group = child(converter["text"], direction)
            if group:
                for b in blocks(group["text"], "GameplayResource"):
                    rows[direction].append({"resource": scalar(b["text"], "resource"), "value": scalar(b["text"], "value"), "attachment": scalar(b["text"], "attachment")})
        converter_data = {"in": rows["in"], "out": rows["out"], "priority": scalar(converter["text"], "priority"), "reset_interval": scalar(converter["text"], "reset_interval"), "lineScope": {"start": converter["start"], "end": converter["end"], "sha256": converter["sha256"]}}
    return {"member": member, "kind": "entity", "line_count": len(text.splitlines()), "blueprint": scalar(text, "name"), "base_blueprint": scalar(text, "base_blueprint"), "building": {"name": scalar(bd["text"], "name") if bd else None, "bp": scalar(bd["text"], "bp") if bd else None, "buildable": scalar(bd["text"], "buildable") if bd else None, "upgrade": scalar(bd["text"], "upgrade") if bd else None, "limit": scalar(bd["text"], "limit") if bd else None, "costs": cost_rows, "lineScope": {"start": bd["start"], "end": bd["end"], "sha256": bd["sha256"]} if bd else None}, "converter": converter_data, "scripts": re.findall(r'(?m)^\s*script\s+"([^"]+)"', text)}


def research_projection(member, raw):
    text = raw.decode("utf-8", "replace")
    rows = []
    for node in blocks(text, "ResearchNode"):
        name = direct(node["text"], "research_name")
        short = basename(name) if name else None
        if short not in NODE_NAMES:
            continue
        reqs, costs, awards, scripts = [], [], [], []
        group = child(node["text"], "requirements")
        if group:
            for b in blocks(group["text"], "ResearchNodeRequirement"):
                reqs.append({"research_name": scalar(b["text"], "research_name"), "research_category": scalar(b["text"], "research_category"), "lineScope": {"start": group["start"] + b["start"], "end": group["start"] + b["end"], "sha256": b["sha256"]}})
        group = child(node["text"], "research_costs")
        if group:
            for b in blocks(group["text"], "ResearchCost"):
                costs.append({"resource": scalar(b["text"], "resource"), "count": scalar(b["text"], "count"), "amount": scalar(b["text"], "amount"), "lineScope": {"start": group["start"] + b["start"], "end": group["start"] + b["end"], "sha256": b["sha256"]}})
        group = child(node["text"], "research_awards")
        if group:
            for b in blocks(group["text"], "ResearchAward"):
                awards.append({"blueprint": scalar(b["text"], "blueprint"), "is_visible": scalar(b["text"], "is_visible"), "lineScope": {"start": group["start"] + b["start"], "end": group["start"] + b["end"], "sha256": b["sha256"]}})
        for i, line in enumerate(node["text"].splitlines(), start=node["start"] + 1):
            if "script" in line.lower() or "condition" in line.lower():
                scripts.append({"line": i, "text": line.strip()})
        rows.append({"research_name": name, "short_name": short, "lineScope": {"start": node["start"], "end": node["end"], "sha256": node["sha256"]}, "requirements": reqs, "costs": costs, "awards": awards, "script_or_condition_lines": scripts})
    return {"member": member, "kind": "research", "line_count": len(text.splitlines()), "nodes": rows}


def script_projection(member, raw):
    lines = raw.decode("utf-8", "replace").splitlines()
    names = ["OpenResearchRequest", "HasBuildingWithBp", "HasGlobalAward", "HasItem", "OnResearchAcquired", "SetDurationLimit", "GetDurationLimit", "BuildingService:", "GetResourceVeins", "AddResourceAmount", "GetResourceAmount", "ChangeResourceAmount", "RemoveComponent", "RecreateComponentFromBlueprintRequest", "buildingFinished"]
    hits = [i for i, line in enumerate(lines) if any(n in line for n in names)]
    windows = []
    seen = set()
    for i in hits:
        for j in range(max(0, i - 2), min(len(lines), i + 3)):
            if j not in seen:
                seen.add(j)
                windows.append({"line": j + 1, "text": lines[j].strip()})
    return {"member": member, "kind": "script", "line_count": len(lines), "selected": windows, "boundary": "selected call/context windows only; engine implementation outside static source"}


def main():
    ap = __import__("argparse").ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    archive = root / "packs/00_win_data.zip"
    archive_sha = sha(archive.read_bytes())
    assets, projections = [], []
    members = [(m, "entity") for m in ENTITY_MEMBERS] + [("scripts/research/research_tree.rt", "research")] + [(m, "script") for m in SCRIPT_MEMBERS]
    with zipfile.ZipFile(archive) as z:
        for member, kind in members:
            raw = z.read(member)
            member_sha = sha(raw)
            if kind == "entity": proj = entity_projection(member, raw)
            elif kind == "research": proj = research_projection(member, raw)
            else: proj = script_projection(member, raw)
            assets.append({"archive": "packs/00_win_data.zip", "member": member, "kind": kind, "archive_sha256": archive_sha, "member_sha256": member_sha, "bytes": len(raw), "asset_id": "packs/00_win_data.zip::" + member})
            projections.append(proj)

    locators, acquisitions, observations = [], [], []
    for asset, proj in zip(assets, projections):
        safe = re.sub(r"[^A-Za-z0-9]+", "-", asset["member"]).strip("-")
        oid, lid, aid = "riftbreaker:r21:observation:" + safe, "riftbreaker:r21:locator:" + safe, "riftbreaker:r21:acquisition:" + safe
        if proj["kind"] == "entity":
            windows = [proj["building"]["lineScope"], proj["converter"]["lineScope"] if proj["converter"] else None]
            windows = [x for x in windows if x]
            token = {"blueprint": proj["blueprint"], "base_blueprint": proj["base_blueprint"], "building": proj["building"], "converter": proj["converter"], "scripts": proj["scripts"]}
            limit = ["BuildingDesc and ResourceConverterDesc are declarations; buildable/cost/building_time do not prove completed construction or payment"]
        elif proj["kind"] == "research":
            windows = [n["lineScope"] for n in proj["nodes"]]
            token = {"nodes": proj["nodes"], "scope": "selected natural-gas and HQ/liquid prerequisite chain"}
            limit = ["ResearchNode requirements/costs/awards are literal declarations; no engine payment, completion, visibility or activation semantics"]
        else:
            windows = [{"start": x["line"], "end": x["line"]} for x in proj["selected"]]
            token = {"selected": proj["selected"], "boundary": proj["boundary"]}
            limit = ["static script call/context only; engine behavior is not available"]
        ev = [evidence(asset["archive"], archive_sha, asset["member"], asset["member_sha256"], "R21 bounded structural extraction")]
        locators.append(record(lid, "source.locator", {"snapshotRef": SNAPSHOT, "nativeAddress": {"archive": asset["archive"], "member": asset["member"], "windows": windows}, "identityEvidence": "exact allowlisted member and balanced windows", "ambiguity": "candidate source projection; no effective semantics"}, ev))
        acquisitions.append(record(aid, "source.acquisition", {"snapshotRef": SNAPSHOT, "locatorRef": ref(lid), "operation": "read-only ZIP member extraction and balanced projection", "resultRef": ref(oid), "nativeContext": {"archive": asset["archive"], "member": asset["member"], "member_sha256": asset["member_sha256"]}, "integrityEvidence": {"archive_sha256": archive_sha, "member_sha256": asset["member_sha256"]}, "diagnostics": "bounded R21 allowlist; no original export"}, ev, inputs=[SNAPSHOT, ref(lid)]))
        observations.append(record(oid, "analyze.observation", {"acquisitionRef": ref(aid), "nativeLocator": {"archive": asset["archive"], "member": asset["member"], "windows": windows, "member_sha256": asset["member_sha256"]}, "nativeKey": asset["member"], "nativeToken": token, "sequenceOrOccurrence": {"asset": asset["asset_id"], "kind": proj["kind"]}, "parentContext": {"archive_sha256": archive_sha, "bytes": asset["bytes"]}, "observationLimits": limit}, ev, inputs=[SNAPSHOT, ref(aid)]))

    qid = "riftbreaker:r21:question:guide-frontier"
    did = "riftbreaker:r21:demand:guide-frontier"
    gid = "riftbreaker:r21:gap:effective-completion"
    rid = "riftbreaker:r21:result:guide-frontier"
    qev = [evidence("packs/00_win_data.zip", archive_sha, "scripts/research/research_tree.rt", next(a["member_sha256"] for a in assets if a["member"] == "scripts/research/research_tree.rt"), "R21 selected graph")]
    question = record(qid, "app.question", {"userRequest": "From a researcher-selected initial state containing basic_structures and headquarters_lvl3, what source-visible prerequisite/award chain reaches gas_extractor_lvl3, and what remains unknown about effective completion, payment, activation and flow?", "goalRefs": ["T20 GUIDE-FORMALIZATION-R21", "CK077-078"], "initialStateRef": {"scenario": "researcher-selected", "state": ["basic_energy_production", "basic_structures", "headquarters_lvl3"]}, "constraints": ["reuse R20; no gameplay/runtime; no new roots/permissions; no assumed positive outcome"], "gameScope": {"app_id": "780310", "build_id": "22623738", "archive": "packs/00_win_data.zip"}, "requiredEvidence": ["liquid1/HQ4/HQ5 ResearchNode blocks", "HQ4/HQ5 BuildingDesc cost/base/upgrade", "research and construction script boundaries", "R20 natural-gas facility declarations"], "successCriteria": "structural route and exact claim refs are reproducible; effective route remains unknown unless conditions/effects are statically supported"}, qev, coverage="sufficient_for_named_demand")
    demand = record(did, "app.demand", {"questionRef": ref(qid), "goalRefs": ["T20 GUIDE-FORMALIZATION-R21"], "requiredKnowledge": ["liquid1 prerequisite/cost/award", "HQ4/HQ5 prerequisite/cost/award and entity declarations", "natural-gas chain", "effective boundary"], "reason": "R33 leaves three structural nodes missing and effective semantics unresolved", "knownRefs": [ref(x["id"]) for x in observations[:3]], "missing": ["engine research payment/completion", "actual construction eligibility/payment/completion/activation", "converter units/cadence/network flow"], "sufficiencyCondition": "source-visible graph can be consumed as conditional Guide/Wiki material without asserting effective completion", "statusDetail": "bounded source demand satisfied structurally; effective demand remains unknown"}, qev, inputs=[SNAPSHOT, ref(qid)], coverage="sufficient_for_named_demand", demands=[ref(qid)])
    gap = record(gid, "analyze.gap", {"missingKnowledgeOrSource": "effective research completion/payment/award activation, effective construction eligibility/payment/completion/activation, converter timing/units/flow", "attemptedMethods": ["balanced target ResearchNode extraction", "HQ3/HQ4/HQ5 EntityBlueprint extraction", "targeted research/building script context extraction", "R20 saved-record reuse and graph consumption"], "reason": "selected source exposes declaration fields and requirement helper predicates but not the engine state transition or converter implementation", "nextEvidenceOrStopCondition": "stop at candidate Guide proof; require separately authorized runtime or engine-level evidence before effective claims", "demandRef": ref(did)}, qev, inputs=[SNAPSHOT, ref(did)], status="unknown", qualification="unknown", demands=[ref(did)])
    result = record(rid, "app.result", {"questionRef": ref(qid), "knowledgeRevision": REV, "usedKnowledgeRefs": [ref(x["id"]) for x in observations] + [ref(gid), {"scope": "riftbreaker", "id": "riftbreaker:contribution:r20-stock-flow-semantics", "revision": "rb-r20-stock-flow-1"}], "assumptions": ["initial state is researcher-selected, not player-observed", "ResearchNode requirement edges are modeled conjunctively for the structural test only", "native counts/costs/time are literal tokens, not proven payment or duration"], "goalEvaluation": "structural prerequisite/award chain is source-grounded for the selected natural-gas route; effective Guide completion remains unknown", "resultKind": "conditional_source_result", "answer": {"structuralTerminal": "gas_extractor_lvl3", "effectiveTerminal": "unknown", "route": "headquarters_lvl3 -> resource_handling_liquid_lvl1 -> headquarters_lvl4 -> resource_handling_liquid_lvl2 -> gas_energy_lvl1 -> headquarters_lvl5 -> resource_handling_liquid_lvl3 -> gas_energy_lvl2 -> gas_extractor_lvl2 -> gas_energy_lvl3 -> gas_extractor_lvl3"}, "unresolvedDemandRefs": [ref(gid)], "verificationRefs": [{"location": "handoffs/T20/GUIDE-FORMALIZATION-R21/return/INDEPENDENT_CHECK.json", "revision": "r21-final", "digest": "PENDING", "selector": "distinct static ZIP reparse"}], "limits": ["candidate only", "no effective completion/payment/activation", "no runtime or gameplay", "selected route only"]}, qev, inputs=[SNAPSHOT, ref(qid), ref(did)] + [ref(x["id"]) for x in observations], coverage="sufficient_for_named_demand", demands=[ref(did)])

    contribution = {"schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r21-guide-formalization", "scope": "riftbreaker", "baseManifestRef": BASE_MANIFEST, "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [SNAPSHOT], "definitionRevisionRefs": [], "changes": {"source": {"source.locator": locators, "source.acquisition": acquisitions}, "analyze": {"analyze.observation": observations, "analyze.gap": [gap]}, "app": {"app.question": [question], "app.demand": [demand], "app.result": [result]}}, "unresolvedRefs": [ref(gid)], "verificationRefs": [{"location": "handoffs/T20/GUIDE-FORMALIZATION-R21/return/INDEPENDENT_CHECK.json", "revision": "r21-final", "digest": "PENDING", "selector": "distinct static ZIP reparse"}], "executionRecordRef": {"location": "handoffs/T20/GUIDE-FORMALIZATION-R21/return/EXECUTION.json", "revision": "r21-final", "digest": "PENDING", "selector": "actual commands and outputs"}}
    search = {"schema": "ggk.t20.guide_formalization_r21.search_results", "source_assets": assets, "projections": projections, "scope": "00_win_data.zip; selected HQ/liquid/natural-gas route and targeted scripts", "unknowns": ["effective research payment/completion/award activation", "effective construction payment/completion/activation", "converter units/cadence/network/depletion"]}
    boundaries = {"schema": "ggk.t20.guide_formalization_r21.semantic_boundaries", "qualified": ["ResearchNode requirement edges, literal costs and awards", "HQ3/HQ4/HQ5 base_blueprint, buildable, upgrade, BuildingCostInfo and building_time declarations", "targeted helper predicate and construction/converter call-context windows", "conditional structural chain to gas_extractor_lvl3"], "not_qualified": ["actual research completion/payment", "actual construction eligibility/payment/completion/activation", "rate/seconds/ticks/network flow/depletion", "actual initial player state or terminal facility operation"]}
    source = {"schema": "ggk.t20.guide_formalization_r21.source_evidence", "archive": "packs/00_win_data.zip", "archive_sha256": archive_sha, "assets": assets, "projections": projections, "chain": "liquid1 and HQ4/HQ5 definitions close R33's three structural gaps for the selected declaration graph", "qualification": "candidate static evidence; effective semantics not proven"}
    before_after = {"schema": "ggk.t20.guide_formalization_r21.before_after", "before": {"r20": "54-record candidate; converter/storage/download roles bounded; no effective semantics", "r33": "structural graph missing liquid1/HQ4/HQ5; effectiveGuide insufficient_evidence"}, "after": {"new": ["direct liquid1, HQ4/HQ5 ResearchNode blocks", "HQ3/HQ4/HQ5 entity cost/base/upgrade declarations", "targeted research/construction/helper script windows", "saved-record structural Guide proof attempt"], "remaining": ["effective completion/payment/activation/flow unknown"]}}
    result_json = {"schema": "ggk.t20.guide_formalization_r21.result", "status": "candidate", "new_asset_count": len(assets), "new_observation_count": len(observations), "research_node_count": sum(len(p.get("nodes", [])) for p in projections if p["kind"] == "research"), "structural_graph": "closed_for_selected_route", "effective_guide": "insufficient_evidence"}
    (out / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SEARCH_RESULTS.json").write_text(json.dumps(search, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SOURCE_EVIDENCE.json").write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "SEMANTIC_BOUNDARIES.json").write_text(json.dumps(boundaries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "BEFORE_AFTER.json").write_text(json.dumps(before_after, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "RESULT.json").write_text(json.dumps(result_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"assets": len(assets), "observations": len(observations), "research_nodes": sum(len(p.get("nodes", [])) for p in projections if p["kind"] == "research"), "scripts": len([p for p in projections if p["kind"] == "script"])}))


if __name__ == "__main__":
    main()
