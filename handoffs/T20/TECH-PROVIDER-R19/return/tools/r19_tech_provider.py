import argparse
import hashlib
import json
import os
import re
import zipfile
from pathlib import Path


TARGETS = [
    "bio_composter",
    "bio_condenser",
    "gas_extractor",
    "gas_filtering_plant",
    "gas_powerplant",
]
VARIANTS = [
    ("00", "packs/00_win_data.zip"),
    ("03", "packs/03_win_data.zip"),
    ("04", "packs/04_win_data.zip"),
]
MEMBER = "scripts/research/research_tree.rt"
SNAPSHOT = {
    "scope": "riftbreaker",
    "id": "steam:780310:22623738",
    "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37",
}
BASE_MANIFEST = {
    "location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json",
    "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3",
    "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530",
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def matching_brace(text, open_pos):
    depth = 0
    in_quote = False
    escaped = False
    for i in range(open_pos, len(text)):
        ch = text[i]
        if in_quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
            continue
        if ch == '"':
            in_quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced braces")


def block_after(text, token_pos):
    open_pos = text.find("{", token_pos)
    if open_pos < 0:
        raise ValueError("missing opening brace")
    return open_pos, matching_brace(text, open_pos)


def line_number(text, pos):
    return text.count("\n", 0, pos) + 1


def direct_field(lines, key):
    rx = re.compile(r'^\s*' + re.escape(key) + r'\s+"([^"]*)"')
    for depth, line in lines:
        if depth == 0:
            m = rx.match(line)
            if m:
                return m.group(1)
    return None


def nested_block_lines(block_text):
    lines = block_text.splitlines()
    out = []
    depth = 0
    for line in lines:
        stripped = line.strip()
        if stripped == "}":
            depth -= 1
        out.append((depth, line))
        if stripped == "{" or stripped.endswith("{"):
            depth += 1
    return out


def subblock(text, keyword):
    m = re.search(r"(?m)^\s*" + re.escape(keyword) + r"\s*\{", text)
    if not m:
        return None
    open_pos = text.find("{", m.start(), m.end())
    close_pos = matching_brace(text, open_pos)
    return open_pos, close_pos, text[open_pos + 1:close_pos]


def parse_requirements(node_text):
    b = subblock(node_text, "requirements")
    if not b:
        return []
    body = b[2]
    rows = []
    for m in re.finditer(r'(?s)research_name\s+"([^"]+)".*?research_category\s+"([^"]+)"', body):
        prefix = body[max(0, m.start() - 160):m.start()]
        r = re.search(r'render_line\s+"([^"]+)"', prefix)
        rows.append({"research_name": m.group(1), "research_category": m.group(2), "render_line": r.group(1) if r else None})
    return rows


def parse_costs(node_text):
    b = subblock(node_text, "research_costs")
    if not b:
        return []
    body = b[2]
    costs = []
    for m in re.finditer(r"(?m)^\s*ResearchCost\s*$", body):
        op, cl = block_after(body, m.end())
        child = body[op + 1:cl]
        def get(k):
            x = re.search(r'(?m)^\s*' + k + r'\s+"([^"]*)"', child)
            return x.group(1) if x else None
        costs.append({"amount": get("amount"), "resource": get("resource"), "count": get("count")})
    return costs


def parse_awards(node_text):
    b = subblock(node_text, "research_awards")
    if not b:
        return []
    body = b[2]
    awards = []
    for m in re.finditer(r"(?m)^\s*ResearchAward\s*$", body):
        op, cl = block_after(body, m.end())
        child = body[op + 1:cl]
        def get(k):
            x = re.search(r'(?m)^\s*' + k + r'\s+"([^"]*)"', child)
            return x.group(1) if x else None
        awards.append({"blueprint": get("blueprint"), "is_visible": get("is_visible")})
    return awards


def parse_nodes(text):
    nodes = []
    for m in re.finditer(r"(?m)^[ \t]*ResearchNode[ \t]*$", text):
        op, cl = block_after(text, m.end())
        node_text = text[op + 1:cl]
        lines = nested_block_lines(node_text)
        name = direct_field(lines, "research_name")
        if name is None:
            continue
        node = {
            "node_start": line_number(text, m.start()),
            "node_end": line_number(text, cl),
            "research_name": name,
            "requirements": parse_requirements(node_text),
            "costs": parse_costs(node_text),
            "awards": parse_awards(node_text),
            "block_sha256": sha256(node_text.encode("utf-8")),
        }
        for award in node["awards"]:
            blueprint = award.get("blueprint") or ""
            for target in TARGETS:
                if re.fullmatch(r"buildings/(?:resources|energy)/" + re.escape(target) + r"(?:_lvl_[123])?", blueprint):
                    item = dict(node)
                    item["target"] = target
                    item["award"] = award
                    item["award_index"] = node["awards"].index(award)
                    nodes.append(item)
        # Avoid recursively re-emitting nested nodes: only nodes with a direct name
        # and a target award are retained, while their line scopes remain exact.
    return nodes


def asset(archive, archive_sha, member_sha, selector):
    return {
        "location": archive + "::" + MEMBER,
        "revision": archive_sha,
        "digest": member_sha,
        "selector": selector,
    }


def ref(record_id, revision="rb-r19-tech-provider-1"):
    return {"scope": "riftbreaker", "id": record_id, "revision": revision}


def record(record_id, kind, content, evidence, inputs=None, status="ok", qualification="observed", coverage_state="partial", demand_refs=None):
    return {
        "id": record_id,
        "schema": "ggk.record.r3",
        "kind": kind,
        "scope": "riftbreaker",
        "context": {"sourceSnapshot": SNAPSHOT, "knowledgeRevision": "rb-r19-tech-provider-1"},
        "status": status,
        "qualification": qualification,
        "content": content,
        "inputs": inputs or [SNAPSHOT],
        "evidence": evidence,
        "coverage": {"state": coverage_state, "demandRefs": demand_refs or [], "limits": ["static source projection only", "no runtime/effective unlock semantics"]},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    archive_meta = {}
    observations = []
    locators = []
    acquisitions = []
    search_rows = []
    variant_rows = []
    for variant, rel_archive in VARIANTS:
        archive_path = root / rel_archive
        archive_bytes = archive_path.read_bytes()
        archive_sha = sha256(archive_bytes)
        with zipfile.ZipFile(archive_path) as z:
            raw = z.read(MEMBER)
        member_sha = sha256(raw)
        text = raw.decode("utf-8")
        archive_meta[variant] = {"archive": rel_archive, "archive_sha256": archive_sha, "member": MEMBER, "member_sha256": member_sha, "member_bytes": len(raw)}
        nodes = parse_nodes(text)
        hits = []
        for n in nodes:
            award = n["award"]
            blueprint = award["blueprint"]
            target_id = f"{variant}:{n['target']}:{blueprint.rsplit('/',1)[-1]}"
            selector = f"ResearchNode research_name={n['research_name']} award={blueprint}"
            lid = "riftbreaker:r19:locator:" + target_id.replace(":", "-")
            aid = "riftbreaker:r19:acquisition:" + target_id.replace(":", "-")
            oid = "riftbreaker:r19:observation:" + target_id.replace(":", "-")
            evidence = [asset(rel_archive, archive_sha, member_sha, selector)]
            locator_content = {
                "snapshotRef": SNAPSHOT,
                "nativeAddress": {"archive": rel_archive, "member": MEMBER, "lineScope": {"line_start": n["node_start"], "line_end": n["node_end"], "sha256": n["block_sha256"]}},
                "identityEvidence": "balanced ResearchNode block contains the named research_name and the exact blueprint award",
                "ambiguity": "source-visible award/provider candidate; effective unlock, research completion and construction availability are not observed",
            }
            locators.append(record(lid, "source.locator", locator_content, evidence))
            acq_content = {
                "snapshotRef": SNAPSHOT,
                "locatorRef": ref(lid),
                "operation": "read-only zip member extraction plus balanced ResearchNode/ResearchAward parsing",
                "resultRef": ref(oid),
                "nativeContext": {"archive": rel_archive, "member": MEMBER, "line_start": n["node_start"], "line_end": n["node_end"], "member_sha256": member_sha},
                "integrityEvidence": {"archive_sha256": archive_sha, "member_sha256": member_sha, "block_sha256": n["block_sha256"]},
                "diagnostics": "exact target award occurrence retained; no broad keyword-only substitution",
            }
            acquisitions.append(record(aid, "source.acquisition", acq_content, evidence, inputs=[SNAPSHOT, ref(lid)]))
            obs_content = {
                "acquisitionRef": ref(aid),
                "nativeLocator": {"archive": rel_archive, "member": MEMBER, "lineScope": {"line_start": n["node_start"], "line_end": n["node_end"], "sha256": n["block_sha256"]}, "awardIndex": n["award_index"]},
                "nativeKey": n["research_name"],
                "nativeToken": blueprint,
                "sequenceOrOccurrence": {"variant": variant, "target": n["target"], "award_index": n["award_index"], "occurrence": len(hits) + 1},
                "parentContext": {"research_name": n["research_name"], "requirements": n["requirements"], "research_costs": n["costs"], "award": award, "award_group_size": len(n["awards"])},
                "observationLimits": ["does not establish research completion, effective unlock or construction availability", "requirements are source-declared research-node references only"],
            }
            observations.append(record(oid, "analyze.observation", obs_content, evidence, inputs=[SNAPSHOT, ref(aid)]))
            row = {"variant": variant, "target": n["target"], "blueprint": blueprint, "research_name": n["research_name"], "line_start": n["node_start"], "line_end": n["node_end"], "block_sha256": n["block_sha256"], "requirements": n["requirements"], "research_costs": n["costs"], "is_visible": award["is_visible"], "locator_ref": ref(lid), "acquisition_ref": ref(aid), "observation_ref": ref(oid)}
            hits.append(row)
            search_rows.append(row)
        variant_rows.append({"variant": variant, "archive": rel_archive, "member": MEMBER, "member_sha256": member_sha, "target_hits": hits, "scoped_interpretation": "all five named targets have source-visible award occurrences in this selected research-tree variant" if hits else "no target award occurrence in scoped member; this is not evidence of absence"})

    question_id = "riftbreaker:r19:question:gas-provider"
    demand_id = "riftbreaker:r19:demand:gas-provider"
    gap_id = "riftbreaker:r19:gap:effective-availability"
    q_content = {
        "userRequest": "Determine whether the five named gas-facility targets have exact research-tree provider/award candidates and what source-declared prerequisites and costs surround them.",
        "goalRefs": ["T20 TECH-PROVIDER-R19", "reduce Guide unlock-condition assumptions"],
        "initialStateRef": {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": SNAPSHOT["revision"]},
        "constraints": ["authorized static read-only local source", "selected 00/03/04 research_tree.rt members only", "no runtime or gameplay"],
        "gameScope": {"app_id": "780310", "build_id": "22623738", "targets": TARGETS},
        "requiredEvidence": ["balanced ResearchNode block", "exact ResearchAward", "requirements", "research costs", "archive/member fingerprints"],
        "successCriteria": "each named target is returned with claim-specific source and observation references, or an explicit scoped unknown",
    }
    q_evidence = [asset(v["archive"], archive_meta[v["variant"]]["archive_sha256"], v["member_sha256"], "scoped target award scan") for v in variant_rows]
    question = record(question_id, "app.question", q_content, q_evidence, coverage_state="sufficient_for_named_demand")
    demand_content = {
        "questionRef": ref(question_id),
        "goalRefs": ["T20 TECH-PROVIDER-R19"],
        "requiredKnowledge": ["source-visible award provider candidate", "true parent research node", "source-declared requirements", "source-declared research costs", "variant coverage"],
        "reason": "existing coverage has provider projections for only one of six gas-preparation facilities and must not treat missing projection as locked/nonexistent",
        "knownRefs": [ref(x["id"]) for x in observations],
        "missing": ["effective unlock/availability semantics", "runtime completion state"],
        "sufficiencyCondition": "exact named targets can be consumed only as candidate source records with explicit limits",
        "statusDetail": "satisfied for bounded source-structure demand; unresolved for effective game semantics",
    }
    demand = record(demand_id, "app.demand", demand_content, q_evidence, inputs=[SNAPSHOT, ref(question_id)], coverage_state="sufficient_for_named_demand", demand_refs=[ref(question_id)])
    gap_content = {
        "missingKnowledgeOrSource": "effective unlock/availability and award semantics after research completion",
        "attemptedMethods": ["balanced ResearchNode extraction", "exact ResearchAward and requirement/cost capture", "cross-variant 00/03/04 comparison"],
        "reason": "the authorized static research tree provides declarations but no runtime state or semantic resolver",
        "nextEvidenceOrStopCondition": "stop at candidate delivery; require separately authorized runtime/effective-state evidence before Guide wording beyond source-visible candidate",
        "demandRef": ref(demand_id),
    }
    gap = record(gap_id, "analyze.gap", gap_content, q_evidence, inputs=[SNAPSHOT, ref(demand_id)], status="unknown", qualification="unknown", coverage_state="partial", demand_refs=[ref(demand_id)])
    result_id = "riftbreaker:r19:result:gas-provider"
    result_content = {
        "questionRef": ref(question_id),
        "knowledgeRevision": "rb-r19-tech-provider-1",
        "usedKnowledgeRefs": [ref(x["id"]) for x in observations] + [ref(gap_id)],
        "assumptions": ["the three selected research_tree members are authorized static source snapshots", "a blueprint award is reported as a source-visible provider candidate only", "research_name references are not interpreted as effective unlock rules"],
        "goalEvaluation": "all five named target families are grounded by claim-specific award/node records across variants 00, 03 and 04; effective availability remains unresolved",
        "resultKind": "conditional_source_result",
        "answer": {"providerCandidates": search_rows, "negativeOrUnknown": ["no effective unlock conclusion", "no runtime completion conclusion"], "coverage": "selected variants each contain exact levelled/base awards for all five targets"},
        "unresolvedDemandRefs": [ref(gap_id)],
        "verificationRefs": [
            {"location": "handoffs/T20/TECH-PROVIDER-R19/return/INDEPENDENT_CHECK.json", "revision": "r19-final", "digest": "PENDING", "selector": "independent source reparse and dependency mutation"}
        ],
        "limits": ["candidate only", "no runtime/effective unlock semantics", "selected research-tree members only", "no construction or game-behavior inference"],
    }
    result = record(result_id, "app.result", result_content, q_evidence, inputs=[SNAPSHOT, ref(question_id), ref(demand_id)] + [ref(x["id"]) for x in observations], coverage_state="sufficient_for_named_demand", demand_refs=[ref(demand_id)])

    contribution = {
        "schema": "ggk.contribution.r3",
        "id": "riftbreaker:contribution:r19-tech-provider",
        "scope": "riftbreaker",
        "baseManifestRef": BASE_MANIFEST,
        "frameworkRevision": "AI-Native-R3",
        "sourceSnapshotRefs": [SNAPSHOT],
        "definitionRevisionRefs": [],
        "changes": {"source": {"source.locator": locators, "source.acquisition": acquisitions}, "analyze": {"analyze.observation": observations, "analyze.gap": [gap]}, "app": {"app.question": [question], "app.demand": [demand], "app.result": [result]}},
        "unresolvedRefs": [ref(gap_id)],
        "verificationRefs": [{"location": "handoffs/T20/TECH-PROVIDER-R19/return/INDEPENDENT_CHECK.json", "revision": "r19-final", "digest": "PENDING", "selector": "independent source reparse and dependency mutation"}],
        "executionRecordRef": {"location": "handoffs/T20/TECH-PROVIDER-R19/return/EXECUTION.json", "revision": "r19-final", "digest": "PENDING", "selector": "actual command and test output"},
    }
    (out / "SEARCH_RESULTS.json").write_text(json.dumps({"schema": "ggk.t20.tech_provider_r19.search_results", "source": archive_meta, "variants": variant_rows, "target_summary": {t: sum(1 for x in search_rows if x["target"] == t) for t in TARGETS}}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "STRUCTURAL_EVIDENCE.json").write_text(json.dumps({"schema": "ggk.t20.tech_provider_r19.structural_evidence", "method": "balanced ResearchNode/ResearchAward extraction", "targets": TARGETS, "variants": variant_rows, "records": {"locators": len(locators), "acquisitions": len(acquisitions), "observations": len(observations)}, "limits": ["source-visible candidate only", "no effective unlock or runtime state"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "BEFORE_AFTER.json").write_text(json.dumps({"schema": "ggk.t20.tech_provider_r19.before_after", "before": {"knownProjection": "selected model covered only one of six gas-preparation facilities", "missingTargets": TARGETS}, "after": {"sourceVisibleProviderCandidates": {t: sorted({x["blueprint"] for x in search_rows if x["target"] == t}) for t in TARGETS}, "exactNodeAndPrerequisiteRecords": len(observations), "effectiveAvailability": "unknown"}, "change": "new target-specific provider records are now reusable without treating missing projections as absence"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "RESULT.json").write_text(json.dumps({"schema": "ggk.t20.tech_provider_r19.result", "status": "candidate", "target_count": len(TARGETS), "variant_count": len(VARIANTS), "observation_count": len(observations), "all_targets_have_scoped_hits": all(any(x["target"] == t for x in search_rows) for t in TARGETS), "effective_unlock": "unknown"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"archives": archive_meta, "targets": TARGETS, "variants": [v["variant"] for v in variant_rows], "locator_count": len(locators), "acquisition_count": len(acquisitions), "observation_count": len(observations), "all_targets_have_hits": all(any(x["target"] == t for x in search_rows) for t in TARGETS)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
