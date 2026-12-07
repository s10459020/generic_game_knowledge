"""MSRC-02 R1 bounded multi-source knowledge engineering.

This is a small, fail-closed four-domain seam.  Source is the only component
that opens ZIPs; Analyze consumes acquired bytes; Game builds a serializable
view; App consumes only that view.  It never executes game/Lua code.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import zipfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

CONTRACT = "GGK-MSRC-02-R1"
SCHEMA = "MSRC02-2"
REVISION = {"appid": "780310", "buildid": "22623738", "sha256": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
EXPECTED = {
    ("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"): {"central_index_0": 63524, "bytes": 9056, "sha256": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b"},
    ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"): {"central_index_0": 1079, "bytes": 9102, "sha256": "2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347"},
    ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent"): {"central_index_0": 58520, "bytes": 8169, "sha256": "a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7"},
}


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _seal(kind: str, game: str, revision: dict[str, str], content: Any, upstream: list[str], **extra: Any) -> dict[str, Any]:
    item = {"kind": kind, "contract": CONTRACT, "schema": SCHEMA, "game": game, "revision": copy.deepcopy(revision), "content": content, "upstream": list(upstream), "coverage": "partial", "status": "ok", **extra}
    item["id"] = digest({k: v for k, v in item.items() if k != "id"})
    return item


def _err(status: str, reason: str, **extra: Any) -> dict[str, Any]:
    return {"status": status, "contract": CONTRACT, "schema": SCHEMA, "reason": reason, **extra}


@dataclass
class Block:
    name: str
    start: int
    end: int
    parent: "Block | None"


def _blocks(lines: list[str]) -> tuple[list[Block], list[Block]]:
    stack: list[Block] = []
    found: list[Block] = []
    pending: str | None = None
    for no, raw in enumerate(lines, 1):
        structural = re.sub(r'"(?:\\.|[^"\\])*"', '""', raw).split("//", 1)[0].strip()
        if not structural:
            continue
        if structural == "}":
            if not stack:
                raise ValueError(f"unmatched close at {no}")
            stack[-1].end = no
            stack.pop()
            pending = None
            continue
        if structural.endswith("{"):
            before = structural[:-1].strip()
            block = Block(before or pending or "<anonymous>", no, 0, stack[-1] if stack else None)
            stack.append(block)
            found.append(block)
            pending = None
            continue
        if "{" in structural or "}" in structural:
            raise ValueError(f"unsupported inline brace at {no}")
        pending = structural
    return found, stack


def _children(items: list[Block], parent: Block, name: str | None = None) -> list[Block]:
    return [b for b in items if b.parent is parent and (name is None or b.name == name)]


def _inside(block: Block, child: Block) -> bool:
    return child.start >= block.start and child.end <= block.end


def _fields(lines: list[str], block: Block, key: str, blocks: list[Block], direct: bool = True) -> list[dict[str, Any]]:
    pat = re.compile(rf"^\s*{re.escape(key)}\s+(.+?)\s*$")
    result = []
    child_blocks = [b for b in blocks if b.parent is block] if direct else []
    for no in range(block.start + 1, block.end):
        if direct and any(c.start <= no <= c.end for c in child_blocks):
            continue
        m = pat.match(lines[no - 1])
        if m:
            result.append({"line": no, "native_key": key, "native_token": m.group(1)})
    return result


def _field(lines: list[str], block: Block, key: str, blocks: list[Block]) -> dict[str, Any] | None:
    values = _fields(lines, block, key, blocks)
    if len(values) > 1:
        raise ValueError(f"ambiguous field {key}")
    return values[0] if values else None


def _token(value: dict[str, Any] | None) -> str | None:
    return value["native_token"].strip() if value else None


def _norm(value: str | None) -> str | None:
    return value.strip().strip('"') if value else None


def _manifest(root: Path) -> tuple[dict[str, str] | None, dict[str, Any] | None]:
    path = root.parent.parent / "appmanifest_780310.acf"
    if not path.is_file():
        return None, _err("error", "manifest_not_found")
    raw = path.read_bytes()
    text = raw.decode("utf-8", "replace")
    appid = re.search(r'"appid"\s+"([0-9]+)"', text)
    buildid = re.search(r'"buildid"\s+"([0-9]+)"', text)
    if not appid or not buildid:
        return None, _err("error", "manifest_missing_identity")
    return {"appid": appid.group(1), "buildid": buildid.group(1), "sha256": _sha(raw)}, None


class Source:
    """SA: exact member acquisition, no extraction and no source search."""

    @staticmethod
    def acquire(game_root: str | Path, archive: str, member: str, occurrence: int = 1, *, expected: dict[str, Any] | None = None, request_context: str = "native_declared:default", requested_buildid: str | None = None) -> dict[str, Any]:
        root = Path(game_root)
        revision, failure = _manifest(root)
        if failure:
            return failure
        if revision != REVISION:
            return _err("rejected", "source_revision_mismatch", observed=revision, expected=REVISION)
        if requested_buildid is not None and requested_buildid != revision["buildid"]:
            return _err("rejected", "requested_buildid_mismatch", requested=requested_buildid, observed=revision["buildid"])
        if archive not in {"00_win_data.zip", "03_win_data.zip", "04_win_data.zip"} or "/" in archive or "\\" in archive:
            return _err("rejected", "archive_locator_not_allowed", archive=archive)
        if not member.startswith("entities/buildings/") or not member.endswith(".ent"):
            return _err("rejected", "member_locator_not_allowed", member=member)
        if type(occurrence) is not int or occurrence < 1:
            return _err("rejected", "invalid_occurrence", occurrence=occurrence)
        path = root / "packs" / archive
        if not path.is_file():
            return _err("rejected", "archive_not_found", archive=archive)
        with zipfile.ZipFile(path) as zf:
            matches = [(i, info) for i, info in enumerate(zf.infolist()) if info.filename == member]
            if occurrence > len(matches):
                return _err("rejected", "occurrence_not_found", archive=archive, member=member, occurrence=occurrence, matches=len(matches))
            central_index, info = matches[occurrence - 1]
            data = zf.read(info)
        locator = {"game": "riftbreaker", "source_revision": copy.deepcopy(revision), "archive": archive, "member": member, "occurrence": occurrence, "central_index_0": central_index, "bytes": len(data), "sha256": _sha(data), "source_qualification": "direct_local_zip_member"}
        if expected is None:
            expected = EXPECTED.get((archive, member))
        if expected and any(locator[k] != expected[k] for k in ("central_index_0", "bytes", "sha256")):
            return _err("rejected", "fixed_locator_fingerprint_mismatch", locator=locator, expected=expected)
        request = {"archive": archive, "member": member, "occurrence": occurrence, "context": request_context}
        acq = _seal("acquisition", "riftbreaker", revision, {"locator": locator, "request": request}, [], source_spec={"id": "rift.steam.zip", "version": "1", "mode": "exact_member"})
        acq["native_bytes"] = data
        return acq


def _parse(acq: dict[str, Any]) -> dict[str, Any]:
    data = acq["native_bytes"]
    meta = acq["content"]["locator"]
    text = data.decode("utf-8")
    lines = text.splitlines()
    parsed, unclosed = _blocks(lines)
    if unclosed:
        raise ValueError("unclosed native blocks")
    roots = [b for b in parsed if b.name == "EntityBlueprint" and b.parent is None]
    definitions: list[dict[str, Any]] = []
    observations: list[dict[str, Any]] = []
    claims: list[dict[str, Any]] = []
    absences: list[dict[str, Any]] = []
    archive, member, occ = meta["archive"], meta["member"], meta["occurrence"]
    acquisition_id = acq["id"]
    context = acq.get("content", {}).get("request", {}).get("context", "native_declared:default")
    for ordinal, root in enumerate(roots, 1):
        root_name = _field(lines, root, "name", parsed)
        native_name = _norm(_token(root_name))
        if not native_name:
            raise ValueError("definition root has no native name")
        def_id = "def:" + digest({"acquisition": acquisition_id, "root_ordinal": ordinal, "path": native_name, "line_start": root.start})[:32]
        role = "shard_candidate" if native_name.endswith("_shard") else ("building_candidate" if _children(parsed, root, "BuildingDesc") else "root_candidate")
        definition = {"id": def_id, "acquisition_id": acquisition_id, "root_ordinal": ordinal, "native_name": native_name, "role": role, "root": {"name": "EntityBlueprint", "line_start": root.start, "line_end": root.end, "native_name": root_name}, "position": {"member": member, "line_start": root.start, "line_end": root.end}, "qualification": "native_root_identity_only"}
        definitions.append(definition)
        descs = _children(parsed, root, "BuildingDesc")
        if len(descs) > 1:
            raise ValueError("multiple BuildingDesc roots")
        if not descs:
            continue
        desc = descs[0]
        costs = _children(parsed, desc, "costs")
        entries = _children(parsed, costs[0], "BuildingCostInfo") if len(costs) == 1 else []
        defaults = []
        for entry in entries:
            if _norm(_token(_field(lines, entry, "name", parsed))) == "default":
                defaults.append(entry)
        if len(defaults) != 1:
            raise ValueError("native default configuration not uniquely identified")
        entry = defaults[0]
        cost_blocks = _children(parsed, entry, "building_cost")
        if len(cost_blocks) != 1:
            raise ValueError("native building_cost not uniquely identified")
        cost = cost_blocks[0]
        identity = {k: _field(lines, desc, k, parsed) for k in ("name", "bp", "category")}
        definition["native_identity"] = {"outer_path_native": root_name, "object_name_native": identity["name"], "blueprint_native": identity["bp"], "category_native": identity["category"], "block": {"line_start": desc.start, "line_end": desc.end}}
        def add(field: str, item: dict[str, Any], rule: str, position: dict[str, Any], presence: str = "present") -> None:
            oi = f"obs:{digest({'definition': def_id, 'field': field, 'line': item.get('line'), 'token': item.get('native_token')})[:32]}"
            obs = {"id": oi, "definition_id": def_id, "field": field, "native": item, "presence": presence, "context": context, "position": position, "locator": meta, "kind": "direct_native_observation" if presence == "present" else "bounded_unlisted"}
            observations.append(obs)
            if presence == "present":
                claims.append({"id": f"claim:{digest({'definition': def_id, 'observation': oi, 'field': field})[:32]}", "definition_id": def_id, "field": field, "role": rule, "token": item["native_token"], "presence": "present", "qualification": "observed", "context": context, "observation_id": oi, "rule_id": rule, "rule_version": "1", "source_observation": "direct_native_read"})
        time = _field(lines, entry, "building_time", parsed)
        if time: add("building_time", time, "duration_token", {"block": "BuildingCostInfo", "line_start": entry.start, "line_end": entry.end})
        else: absences.append({"definition_id": def_id, "field": "building_time", "context": context, "scope": "bounded_default_configuration", "reason": "not_listed"})
        req = _fields(lines, desc, "require", parsed)
        for item in req: add("require", item, "reference_token", {"block": "BuildingDesc", "line_start": desc.start, "line_end": desc.end})
        if not req: absences.append({"definition_id": def_id, "field": "require", "context": context, "scope": "bounded_building_desc", "reason": "not_listed"})
        lua = _children(parsed, root, "LuaDesc")
        scripts = [item for block in lua for item in _fields(lines, block, "script", parsed)]
        for item in scripts: add("script", item, "reference_token", {"block": "LuaDesc", "line_start": lua[0].start, "line_end": lua[0].end})
        if not scripts: absences.append({"definition_id": def_id, "field": "script", "context": context, "scope": "bounded_root", "reason": "not_listed"})
        direct = [
            (lines[n - 1], n) for n in range(cost.start + 1, cost.end)
            if not any(child.start <= n <= child.end for child in parsed if child.parent is cost)
        ]
        seen: set[str] = set()
        for raw, line_no in direct:
            m = re.match(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s+("[^"\\]*(?:\\.[^"\\]*)*"|\S+)\s*$', raw)
            if not m: continue
            field, token = m.group(1), m.group(2)
            seen.add(field)
            add(field, {"line": line_no, "native_key": field, "native_token": token}, "quantity_component", {"block": "building_cost", "line_start": cost.start, "line_end": cost.end})
        for field in ("carbonium", "steel"):
            if field not in seen: absences.append({"definition_id": def_id, "field": field, "context": context, "scope": "bounded_default_configuration", "reason": "not_listed"})
        resistance = [b for b in _children(parsed, root) if b.name == "ResistanceComponent"]
        q = _fields(lines, resistance[0], "quicksand", parsed) if len(resistance) == 1 else []
        for item in q: add("quicksand", item, "resistance_token", {"block": "ResistanceComponent", "line_start": resistance[0].start, "line_end": resistance[0].end})
        if not q: absences.append({"definition_id": def_id, "field": "quicksand", "context": context, "scope": "bounded_root", "reason": "resistance_component_not_listed"})
    content = {"definitions": definitions, "observations": observations, "claims": claims, "absences": absences, "rules": {k: {"version": "1", "source": v, "qualification": "native_token_only"} for k, v in {"resistance_token": "EntityBlueprint/ResistanceComponent/direct field", "quantity_component": "BuildingCostInfo/building_cost/direct field", "duration_token": "BuildingCostInfo/building_time", "reference_token": "BuildingDesc/require or LuaDesc/script"}.items()}, "unknowns": ["effective configuration and payment are not established", "native token units and runtime type are not established"]}
    return _seal("analysis", "riftbreaker", acq["revision"], content, [acquisition_id], locator=meta)


def analyze(acq: dict[str, Any]) -> dict[str, Any]:
    if acq.get("status") != "ok" or acq.get("kind") != "acquisition" or acq.get("contract") != CONTRACT or acq.get("schema") != SCHEMA or acq.get("game") != "riftbreaker":
        return _err("rejected", "invalid_acquisition")
    if acq.get("revision") != REVISION or acq.get("source_spec", {}).get("id") != "rift.steam.zip":
        return _err("rejected", "unqualified_acquisition")
    meta = acq.get("content", {}).get("locator")
    if acq.get("id") != digest({k: v for k, v in acq.items() if k not in {"id", "native_bytes"}}):
        return _err("rejected", "acquisition_envelope_integrity_mismatch")
    if not meta or meta.get("source_revision") != REVISION or meta.get("game") != "riftbreaker" or not isinstance(acq.get("native_bytes"), bytes) or _sha(acq["native_bytes"]) != meta["sha256"] or len(acq["native_bytes"]) != meta["bytes"]:
        return _err("rejected", "acquisition_content_integrity_mismatch")
    try:
        return _parse(acq)
    except (ValueError, UnicodeDecodeError) as exc:
        return _err("error", "native_parse_failed", detail=str(exc))


def public_acquisition(acq: dict[str, Any]) -> dict[str, Any]:
    return {k: copy.deepcopy(v) for k, v in acq.items() if k != "native_bytes"}


def _validate_analysis(a: dict[str, Any]) -> None:
    if a.get("kind") != "analysis" or a.get("contract") != CONTRACT or a.get("schema") != SCHEMA or a.get("status") != "ok": raise ValueError("invalid analysis contract")
    if a.get("revision") != REVISION or len(a.get("upstream", [])) != 1: raise ValueError("analysis revision/upstream invalid")
    if a["id"] != digest({k: v for k, v in a.items() if k != "id"}): raise ValueError("analysis integrity mismatch")
    defs = {d["id"] for d in a["content"]["definitions"]}
    obs = {o["id"] for o in a["content"]["observations"]}
    if len(defs) != len(a["content"]["definitions"]) or len(obs) != len(a["content"]["observations"]): raise ValueError("duplicate analysis occurrence")
    if a.get("game") != "riftbreaker" or a.get("locator",{}).get("source_revision") != REVISION: raise ValueError("analysis scope mismatch")
    if any(d["acquisition_id"] != a["upstream"][0] for d in a["content"]["definitions"]): raise ValueError("definition acquisition mismatch")
    for claim in a["content"]["claims"]:
        if claim["definition_id"] not in defs or claim["observation_id"] not in obs or claim["rule_id"] not in a["content"]["rules"]: raise ValueError("claim reference missing")
        observation = next(o for o in a["content"]["observations"] if o["id"] == claim["observation_id"])
        if observation["native"]["native_token"] != claim["token"] or observation["definition_id"] != claim["definition_id"] or observation["field"] != claim["field"] or observation["context"] != claim["context"] or a["content"]["rules"][claim["rule_id"]]["version"] != claim["rule_version"]: raise ValueError("claim observation mismatch")


def _identity_conflict(definitions):
    """Bounded native identity contradictions; not a runtime identity proof."""
    for field in ("object_name_native", "blueprint_native", "category_native"):
        values = {_norm(_token(d.get("native_identity", {}).get(field))) for d in definitions}
        if len(values - {None}) > 1:
            return True
    return False


def _decision_kind(definitions, claims, missing, source_count):
    """Analyze decision contract; validators check, never replace supplied decisions."""
    roles = {(c["rule_id"], c["rule_version"]) for c in claims}
    tokens = {c["token"] for c in claims}
    if claims and _identity_conflict(definitions):
        return "ambiguous", "contradictory native identity fields"
    if len(roles) > 1:
        return "ambiguous", "incompatible native rule slots"
    if len(tokens) > 1:
        return "observed_difference", "same candidate group has distinct native tokens"
    if claims and missing:
        return "observed_difference", "some candidate definitions list the field and others do not"
    if source_count >= 2 and len({c["definition_id"] for c in claims}) == len(definitions):
        return "observed_agreement", "all supplied candidate definitions and distinct comparable occurrences agree"
    if claims:
        return "observed", "bounded native observations; no multi-source agreement established"
    return "unknown", "field was not listed in bounded native scope"


def adjudicate(analyses: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze owns grouping and evidence adjudication; no Game access."""
    if not analyses: raise ValueError("empty analysis input")
    for a in analyses: _validate_analysis(a)
    revision = analyses[0]["revision"]
    if any(a["revision"] != revision for a in analyses): raise ValueError("cross_revision_input")
    definitions: dict[str, Any] = {}
    acquisitions: dict[str, Any] = {}
    all_claims: dict[str, Any] = {}
    absences: list[dict[str, Any]] = []
    observations, rules, locations = {}, {}, {}
    for a in analyses:
        aid = a["id"]
        acq_id = a["upstream"][0]
        loc = a["locator"]
        key = (loc["game"], loc["archive"], loc["member"], loc["occurrence"])
        fingerprint = (loc["sha256"], loc["bytes"], loc["central_index_0"])
        if key in locations and locations[key] != fingerprint:
            raise ValueError("same_locator_different_fingerprint")
        locations[key] = fingerprint
        if acq_id in acquisitions:
            raise ValueError("duplicate_acquisition")
        acquisitions[acq_id] = {"id": acq_id, "locator": copy.deepcopy(loc), "analysis_id": aid}
        for o in a["content"]["observations"]:
            if o["id"] in observations: raise ValueError("duplicate_observation")
            observations[o["id"]] = copy.deepcopy(o)
        for rid, rule in a["content"]["rules"].items():
            if rid in rules and rules[rid] != rule: raise ValueError("rule_conflict")
            rules[rid] = copy.deepcopy(rule)
        for d in a["content"]["definitions"]:
            if d["id"] in definitions: raise ValueError("duplicate_definition_occurrence")
            d2 = copy.deepcopy(d); d2["analysis_id"] = aid; definitions[d["id"]] = d2
        for c in a["content"]["claims"]:
            if c["id"] in all_claims: raise ValueError("claim_id_collision")
            c2 = copy.deepcopy(c); c2["analysis_id"] = aid; all_claims[c["id"]] = c2
        absences.extend(copy.deepcopy(a["content"]["absences"]))
    groups: dict[str, Any] = {}
    for d in definitions.values():
        key = (d["native_name"], d["role"])
        gid = "group:" + digest({"revision": revision, "namespace": "rift.native.root", "key": key})[:32]
        group = groups.setdefault(gid, {"id": gid, "namespace": "rift.native.root", "native_name": d["native_name"], "candidate_role": d["role"], "candidate_definition_ids": [], "qualification": "native_exact_name_alignment_only", "runtime_identity": "unclaimed", "identity_rule": {"id": "native_exact_name_alignment_only", "version": "1"}})
        group["candidate_definition_ids"].append(d["id"])
    by_def = {d["id"]: d for d in definitions.values()}
    adjudications: dict[str, Any] = {}
    for gid, group in groups.items():
        ids = set(group["candidate_definition_ids"])
        contexts = {c["context"] for c in all_claims.values() if c["definition_id"] in ids} | {x["context"] for x in absences if x["definition_id"] in ids}
        for context in sorted(contexts):
          for field in sorted({c["field"] for c in all_claims.values() if c["definition_id"] in ids and c["context"] == context} | {x["field"] for x in absences if x["definition_id"] in ids and x["context"] == context}):
            claims = [copy.deepcopy(c) for c in all_claims.values() if c["definition_id"] in ids and c["field"] == field and c["context"] == context]
            missing = [copy.deepcopy(x) for x in absences if x["definition_id"] in ids and x["field"] == field and x["context"] == context]
            tokens = {c["token"] for c in claims}
            # Count distinct occurrences, not repeated tokens or acquisition contexts.
            contributing_defs = {c["definition_id"] for c in claims}
            contributing_sources = {(acquisitions[by_def[d]["acquisition_id"]]["locator"]["archive"], acquisitions[by_def[d]["acquisition_id"]]["locator"]["member"], acquisitions[by_def[d]["acquisition_id"]]["locator"]["occurrence"]) for d in contributing_defs}
            kind, reason = _decision_kind([by_def[d] for d in ids], claims, missing, len(contributing_sources))
            adjudications[f"{gid}:{field}:{context}"] = {"id": f"adjudication:{digest({'group': gid, 'field': field, 'context': context})[:32]}", "candidate_group_id": gid, "field": field, "context": context, "kind": kind, "qualification": "partial_native_scope", "reason": reason, "partial": True, "candidate_count": len(ids), "contributing_source_count": len(contributing_sources), "contributing_definition_count": len(contributing_defs), "contributing_claim_ids": [c["id"] for c in claims], "missing_evidence": missing}
    content = {"source_revision": revision, "coverage": {"scope": "supplied qualified native occurrences", "partial": True, "candidate_definitions": len(definitions), "unread": "no other members read by this pipeline"}, "acquisitions": acquisitions, "definitions": definitions, "claims": all_claims, "observations": observations, "rules": rules, "absences": absences, "candidate_groups": groups, "adjudications": adjudications, "unknowns": ["effective configuration/payment and precedence are unknown", "candidate alignment does not assert runtime identity", "units and game type remain unproved"], "schema_rules": {"identity_rule": "native_exact_name_alignment_only/v1", "claim_id": "definition-scoped", "replay": "same acquisition id is rejected"}}
    return _seal("adjudication_bundle", "riftbreaker", revision, content, [a["id"] for a in analyses])


def _validate_bundle(bundle, kind):
    if bundle.get("kind") != kind or bundle.get("contract") != CONTRACT or bundle.get("schema") != SCHEMA or bundle.get("status") != "ok" or bundle.get("revision") != REVISION or bundle.get("game") != "riftbreaker":
        raise ValueError("invalid bundle contract")
    if bundle.get("id") != digest({k:v for k,v in bundle.items() if k != "id"}):
        raise ValueError("bundle integrity mismatch")
    c = bundle["content"]
    acquisitions, defs, claims, obs, rules, groups = (c[k] for k in ("acquisitions","definitions","claims","observations","rules","candidate_groups"))
    upstream = bundle["upstream"]
    if len(upstream) != len(set(upstream)) or set(upstream) != {a["analysis_id"] for a in acquisitions.values()}:
        raise ValueError("analysis lineage mismatch")
    for key,a in acquisitions.items():
        if key != a["id"] or a["locator"]["source_revision"] != REVISION or a["locator"]["game"] != "riftbreaker":
            raise ValueError("acquisition scope mismatch")
    for key,d in defs.items():
        if key != d["id"] or d["acquisition_id"] not in acquisitions or d["analysis_id"] != acquisitions[d["acquisition_id"]]["analysis_id"]:
            raise ValueError("definition lineage mismatch")
    for key,o in obs.items():
        if key != o["id"] or o["definition_id"] not in defs or o["locator"] != acquisitions[defs[o["definition_id"]]["acquisition_id"]]["locator"]:
            raise ValueError("observation lineage mismatch")
    for key,claim in claims.items():
        if key != claim["id"] or claim["definition_id"] not in defs or claim["observation_id"] not in obs or claim["rule_id"] not in rules:
            raise ValueError("claim reference missing")
        o = obs[claim["observation_id"]]
        if o["definition_id"] != claim["definition_id"] or o["field"] != claim["field"] or o["context"] != claim["context"] or o["native"]["native_token"] != claim["token"] or claim["rule_version"] != rules[claim["rule_id"]]["version"] or claim["analysis_id"] != defs[claim["definition_id"]]["analysis_id"]:
            raise ValueError("claim reference mismatch")
    registered = []
    for key,g in groups.items():
        if key != g["id"] or not g["candidate_definition_ids"]:
            raise ValueError("invalid group")
        for d in g["candidate_definition_ids"]:
            if d not in defs or defs[d]["native_name"] != g["native_name"] or defs[d]["role"] != g["candidate_role"]:
                raise ValueError("group definition mismatch")
            registered.append(d)
    if len(registered) != len(set(registered)) or set(registered) != set(defs):
        raise ValueError("group coverage mismatch")
    for a in c["absences"]:
        if a["definition_id"] not in defs:
            raise ValueError("absence reference missing")
    slots = {f"{gid}:{item['field']}:{item['context']}" for gid,g in groups.items()
             for item in list(claims.values()) + c["absences"]
             if item["definition_id"] in g["candidate_definition_ids"]}
    if set(c["adjudications"]) != slots:
        raise ValueError("adjudication slot coverage mismatch")
    for key,a in c["adjudications"].items():
        gid,field,context = a["candidate_group_id"],a["field"],a["context"]
        if gid not in groups or key != f"{gid}:{field}:{context}":
            raise ValueError("adjudication reference missing")
        ids = set(groups[gid]["candidate_definition_ids"])
        expected = {i for i,k in claims.items() if k["definition_id"] in ids and k["field"] == field and k["context"] == context}
        actual = a["contributing_claim_ids"]
        if set(actual) != expected or len(actual) != len(expected) or a["candidate_count"] != len(ids):
            raise ValueError("adjudication claim coverage mismatch")
        contributing = [claims[i] for i in actual]
        missing = [x for x in c["absences"] if x["definition_id"] in ids and x["field"] == field and x["context"] == context]
        contributing_defs = {x["definition_id"] for x in contributing}
        locators = [acquisitions[defs[d]["acquisition_id"]]["locator"] for d in contributing_defs]
        source_count = len({(x["archive"], x["member"], x["occurrence"]) for x in locators})
        expected_kind, expected_reason = _decision_kind([defs[d] for d in ids], contributing, missing, source_count)
        if (a["kind"], a["reason"], a["contributing_source_count"], a["contributing_definition_count"]) != (expected_kind, expected_reason, source_count, len(contributing_defs)):
            raise ValueError("adjudication decision contract mismatch")
        if a["missing_evidence"] != missing or a["id"] != f"adjudication:{digest({'group': gid, 'field': field, 'context': context})[:32]}" or a["qualification"] != "partial_native_scope" or a["partial"] is not True:
            raise ValueError("adjudication evidence mismatch")
    return bundle


def build_view(bundle: dict[str, Any]) -> dict[str, Any]:
    """Game validates and organizes Analyze's supplied decisions; never adjudicates."""
    _validate_bundle(bundle, "adjudication_bundle")
    return _seal("knowledge_view", "riftbreaker", bundle["revision"], copy.deepcopy(bundle["content"]), bundle["upstream"], adjudication_bundle_id=bundle["id"])


class KnowledgeView:
    def __init__(self, view: dict[str, Any]):
        _validate_bundle(view, "knowledge_view")
        self.view = copy.deepcopy(view)

    def resolve(self, subject: str | dict[str, Any]) -> dict[str, Any]:
        groups = self.view["content"]["candidate_groups"]
        defs = self.view["content"]["definitions"]
        if isinstance(subject, str) and subject in groups: return {"status": "ok", "kind": "candidate_group", "id": subject}
        if isinstance(subject, str):
            hits = [g for g in groups.values() if g["native_name"] == subject]
            if not hits and "/" not in subject:
                hits = [g for g in groups.values() if g["native_name"].rsplit("/", 1)[-1] == subject]
            if len(hits) == 1: return {"status": "ok", "kind": "candidate_group", "id": hits[0]["id"]}
            return {"status": "ambiguous" if hits else "unknown", "candidates": [g["id"] for g in hits]}
        if isinstance(subject, dict):
            if subject.get("revision", REVISION) != REVISION:
                return {"status": "rejected", "reason": "selector_revision_mismatch"}
            hits = []
            for d in defs.values():
                loc = next((a["locator"] for a in self.view["content"]["acquisitions"].values() if a["analysis_id"] == d["analysis_id"]), None)
                if loc and all(subject.get(k) == loc.get(k) for k in ("archive", "member", "occurrence")) and (subject.get("root_ordinal") is None or subject.get("root_ordinal") == d.get("root_ordinal")):
                    hits.append(d["id"])
            if len(hits) == 1: return {"status": "ok", "kind": "definition", "id": hits[0]}
            return {"status": "ambiguous" if hits else "unknown", "candidates": hits}
        return {"status": "rejected", "reason": "invalid_selector"}

    def _claims_for(self, ref: dict[str, Any], field: str, context: str = "native_declared:default") -> tuple[list[dict[str, Any]], list[dict[str, Any]], str | None]:
        defs = self.view["content"]["definitions"]
        claims = self.view["content"]["claims"]
        absences = self.view["content"]["absences"]
        if ref["kind"] == "candidate_group":
            group = self.view["content"]["candidate_groups"][ref["id"]]
            ids = set(group["candidate_definition_ids"])
        else: ids = {ref["id"]}
        return [c for c in claims.values() if c["definition_id"] in ids and c["field"] == field and c["context"] == context], [a for a in absences if a["definition_id"] in ids and a["field"] == field and a["context"] == context], next((g for g in self.view["content"]["candidate_groups"].values() if ids & set(g["candidate_definition_ids"])), None)["id"]

    def trace(self, claim: dict[str, Any]) -> dict[str, Any]:
        definition = self.view["content"]["definitions"][claim["definition_id"]]
        observation_id = claim["observation_id"]
        analysis = next(a for a in self.view["upstream"] if a == definition["analysis_id"])
        return {"view_id": self.view["id"], "revision": self.view["revision"], "claim": copy.deepcopy(claim), "definition": copy.deepcopy(definition), "analysis_id": analysis, "observation_id": observation_id, "observation": copy.deepcopy(self.view["content"]["observations"][observation_id]), "rule": copy.deepcopy(self.view["content"]["rules"][claim["rule_id"]]), "acquisition_id": definition["acquisition_id"], "locator": copy.deepcopy(next((a["locator"] for a in self.view["content"]["acquisitions"].values() if a["analysis_id"] == definition["analysis_id"]), None))}


def _dec(token: str) -> Decimal | None:
    raw = token.strip().strip('"')
    try:
        x = Decimal(raw)
        return x if x.is_finite() else None
    except (InvalidOperation, ValueError): return None


class App:
    """GA/App: operates on a frozen view and never calls Source or Analyze."""
    def __init__(self, view: dict[str, Any] | KnowledgeView): self.k = view if isinstance(view, KnowledgeView) else KnowledgeView(view)
    def _out(self, operation: str, status: str, content: dict[str, Any]) -> dict[str, Any]: return _seal("app_result", "riftbreaker", self.k.view["revision"], content, [self.k.view["id"]], operation=operation, result_status=status)
    def query(self, subject: str | dict[str, Any], field: str, *, mode: str = "native", context: str = "native_declared:default") -> dict[str, Any]:
        if mode in {"effective", "effective_configuration", "effective_payment"}:
            native = self.query(subject, field, context=context)
            return self._out("query", "unknown", {"reason": "no_proven_precedence_or_runtime_effective_rule", "requested_mode": mode, "native_evidence": native})
        if mode != "native": return self._out("query", "rejected", {"reason":"unsupported_mode"})
        ref = self.k.resolve(subject)
        if ref["status"] != "ok": return self._out("query", ref["status"], ref)
        claims, missing, gid = self.k._claims_for(ref, field, context)
        if ref["kind"] == "candidate_group":
            adj = self.k.view["content"]["adjudications"].get(f"{gid}:{field}:{context}")
            if not adj: return self._out("query", "unknown", {"reason": "field_not_in_bounded_scope", "candidate_group_id": gid})
            if adj["kind"] == "unknown": return self._out("query", "unknown", {"reason": adj["reason"], "evidence": adj})
            status = adj["kind"]
            content = {"candidate_group_id": gid, "field": field, "qualification": adj["qualification"], "presence": "present" if claims else "unobserved", "claims": claims, "missing_evidence": missing, "candidate_count": adj["candidate_count"], "partial": True, "adjudication": adj}
            if claims: content["traces"] = [self.k.trace(c) for c in claims]
            return self._out("query", status, content)
        if not claims: return self._out("query", "unknown", {"reason": "bounded_field_not_listed", "missing_evidence": missing, "definition_id": ref["id"]})
        if len(claims) != 1: return self._out("query", "ambiguous", {"claims": claims})
        return self._out("query", "observed", {"field": field, "claim": claims[0], "trace": self.k.trace(claims[0]), "qualification": "single_source_native_observation"})
    def compare(self, left: str | dict[str, Any], right: str | dict[str, Any], field: str, *, mode: str = "native", context: str = "native_declared:default") -> dict[str, Any]:
        if mode != "native": return self._out("compare", "unknown", {"reason": "effective_configuration_or_payment_not_proven"})
        l, r = self.query(left, field, context=context), self.query(right, field, context=context)
        if l["result_status"] not in {"observed", "observed_agreement"} or r["result_status"] not in {"observed", "observed_agreement"}:
            return self._out("compare", "unknown", {"left": l, "right": r, "reason": "one_or_both_native_observations_unavailable"})
        lc = l["content"].get("claim") or (l["content"].get("claims") or [None])[0]
        rc = r["content"].get("claim") or (r["content"].get("claims") or [None])[0]
        if not lc or not rc or (lc["role"],lc["rule_id"],lc["rule_version"],lc["context"]) != (rc["role"],rc["rule_id"],rc["rule_version"],rc["context"]): return self._out("compare", "unknown", {"left": l, "right": r, "reason":"incompatible_native_slots"})
        if self.k.view["content"]["definitions"][lc["definition_id"]]["role"] != self.k.view["content"]["definitions"][rc["definition_id"]]["role"]: return self._out("compare", "unknown", {"reason":"incompatible_definition_roles", "left":l,"right":r})
        if _dec(lc["token"]) is None or _dec(rc["token"]) is None: status = "equal" if lc["token"] == rc["token"] else "different"
        elif _dec(lc["token"]) > _dec(rc["token"]): status = "greater"
        elif _dec(lc["token"]) < _dec(rc["token"]): status = "less"
        else: status = "equal"
        return self._out("compare", status, {"field": field, "left": l, "right": r, "qualification": "bounded_native_token_comparison_not_effective_value"})
    def verify(self, subject: str | dict[str, Any], field: str, expected: str, *, mode: str = "native", context: str = "native_declared:default") -> dict[str, Any]:
        q = self.query(subject, field, mode=mode, context=context)
        if q["result_status"] in {"unknown", "ambiguous", "rejected"}: status = q["result_status"]
        elif q["result_status"] == "observed_difference": status = "unknown"
        else:
            claims = q["content"].get("claims") or ([q["content"]["claim"]] if "claim" in q["content"] else [])
            status = "supported" if claims and all(c["token"] == expected for c in claims) else "contradicted"
        return self._out("verify", status, {"expected": expected, "evidence": q})
    def explain(self, subject: str | dict[str, Any], field: str, *, mode: str = "native", context: str = "native_declared:default") -> dict[str, Any]:
        q = self.query(subject, field, mode=mode, context=context)
        return self._out("explain", q["result_status"], {"evidence": q, "reason": q["content"].get("reason", "native evidence retained; effective semantics and units remain unknown")})


def pipeline(game_root: str | Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any], App]:
    requests = [("00_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"), ("03_win_data.zip", "entities/buildings/resources/carbonium_factory.ent"), ("00_win_data.zip", "entities/buildings/energy/plant_biomass_powerplant.ent")]
    acq, analyses = [], []
    for archive, member in requests:
        a = Source.acquire(game_root, archive, member)
        if a.get("status") != "ok": raise AssertionError(a)
        acq.append(a)
        analyses.append(analyze(a))
    for a in acq:
        if not isinstance(a.get("native_bytes"), bytes):
            raise AssertionError("pipeline lost native bytes")
    view = build_view(adjudicate(analyses))
    return acq, analyses, view, App(view)


def _normalize_source_acquisition(acq: dict[str, Any]) -> dict[str, Any]:
    """Internal helper used by tests and callers that construct source artifacts."""
    return acq

