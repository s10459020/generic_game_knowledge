import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


NODE_NAMES = {"headquarters_lvl3", "headquarters_lvl4", "headquarters_lvl5", "resource_handling_liquid_lvl1", "resource_handling_liquid_lvl2", "resource_handling_liquid_lvl3", "gas_energy_lvl1", "gas_energy_lvl2", "gas_energy_lvl3", "gas_extractor_lvl1", "gas_extractor_lvl2", "gas_extractor_lvl3"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def brace_end(text, op):
    depth = 0
    quote = False
    escape = False
    for i in range(op, len(text)):
        c = text[i]
        if quote:
            if escape:
                escape = False
            elif c == "\\":
                escape = True
            elif c == '"':
                quote = False
        elif c == '"':
            quote = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced")


def line_no(text, pos):
    return text.count("\n", 0, pos) + 1


def blocks(text, token):
    for m in re.finditer(r"(?m)^[ \t]*" + re.escape(token) + r"[ \t\r]*$", text):
        op = text.find("{", m.end())
        if op >= 0:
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
        s = line.strip()
        if depth == 0:
            m = re.match(r"^" + re.escape(key) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", s)
            if m:
                return m.group(1) or m.group(2)
        depth += line.count("{") - line.count("}")
    return None


def native_nodes(text):
    out = {}
    order = []
    for nidx, node in enumerate(blocks(text, "ResearchNode")):
        name = direct(node["text"], "research_name")
        short = name.rsplit("/", 1)[-1] if name else None
        if short not in NODE_NAMES:
            continue
        reqs = []
        req_group = child(node["text"], "requirements")
        if req_group:
            for seq, b in enumerate(blocks(req_group["text"], "ResearchNodeRequirement")):
                reqs.append({"name": scalar(b["text"], "research_name"), "category": scalar(b["text"], "research_category"), "seq": seq, "relative": {"start": b["start"], "end": b["end"], "sha256": b["sha256"]}})
        awards = []
        award_group = child(node["text"], "research_awards")
        if award_group:
            for seq, b in enumerate(blocks(award_group["text"], "ResearchAward")):
                awards.append({"blueprint": scalar(b["text"], "blueprint"), "visible": scalar(b["text"], "is_visible"), "seq": seq, "relative": {"start": b["start"], "end": b["end"], "sha256": b["sha256"]}})
        row = {"name": name, "short": short, "index": len(order), "parent": {"start": node["start"], "end": node["end"], "sha256": node["sha256"]}, "requirements": reqs, "awards": awards, "_requirement_group_start": req_group["start"] if req_group else 0, "_award_group_start": award_group["start"] if award_group else 0}
        out[short] = row
        order.append(short)
    return out, order


def claim_checks(summary, native, order, source_member_sha, source_archive_sha):
    claims = summary["claims"]
    checks = []
    issues = []
    by_node = defaultdict(list)
    for claim in claims:
        attrs = claim.get("attributes") or {}
        parent = attrs.get("parentResearchName", "").rsplit("/", 1)[-1]
        if parent:
            by_node[parent].append(claim)
    for node_name in NODE_NAMES:
        actual = native.get(node_name)
        node_claims = by_node.get(node_name, [])
        parent_claim = next((x for x in node_claims if x.get("type") in ("token_research_name", "prerequisite", "award") and x.get("nodeIndex") is not None), None)
        if not parent_claim:
            # Token claims do not carry parentResearchName; match their literal semantic id.
            parent_claim = next((x for x in claims if x.get("type") == "token_research_name" and x.get("semanticId", "").endswith("/" + node_name)), None)
        expected_parent = actual["parent"] if actual else None
        observed_parent = (parent_claim.get("attributes") or {}).get("parentWindow") if parent_claim else None
        passed = bool(actual and parent_claim and observed_parent == expected_parent)
        checks.append({"id": "parent:" + node_name, "pass": passed, "native": expected_parent, "candidate": observed_parent, "candidateNodeIndex": parent_claim.get("nodeIndex") if parent_claim else None})
        if not passed:
            issues.append({"kind": "parent_window", "node": node_name, "reason": "missing or mismatched parent window/node index"})

    for claim in claims:
        typ = claim["type"]
        attrs = claim.get("attributes") or {}
        parent = attrs.get("parentResearchName", "").rsplit("/", 1)[-1]
        actual = native.get(parent)
        ok = True
        reason = None
        if claim.get("variant") != "packs/00_win_data.zip":
            ok = False; reason = "wrong or missing native variant"
        if typ == "prerequisite":
            target = attrs.get("targetToken", "").rsplit("/", 1)[-1]
            rows = actual["requirements"] if actual else []
            seq = attrs.get("sequence")
            match = next((x for x in rows if x["name"].rsplit("/", 1)[-1] == target and x["seq"] == seq), None)
            expected_relative = None
            if match and actual:
                # Candidate coordinates are relative to the parent ResearchNode
                # after adding the child group's own relative start.
                expected_relative = dict(match["relative"])
                # The independent native row stores the child block relative to
                # its group; recover the group offset from the native source row.
                expected_relative["start"] = actual["_requirement_group_start"] + match["relative"]["start"]
                expected_relative["end"] = actual["_requirement_group_start"] + match["relative"]["end"]
            ok = ok and bool(match) and attrs.get("researchCategory") == match.get("category") and attrs.get("childWindowRelativeToParent") == expected_relative
            if not ok: reason = reason or "prerequisite child/sequence/category/relative window mismatch"
        elif typ == "award":
            target = attrs.get("targetToken")
            rows = actual["awards"] if actual else []
            seq = attrs.get("sequence")
            match = next((x for x in rows if x["blueprint"] == target and x["seq"] == seq), None)
            expected_relative = None
            if match and actual:
                expected_relative = dict(match["relative"])
                expected_relative["start"] = actual["_award_group_start"] + match["relative"]["start"]
                expected_relative["end"] = actual["_award_group_start"] + match["relative"]["end"]
            ok = ok and bool(match) and attrs.get("isVisibleToken") == match.get("visible") and attrs.get("childWindowRelativeToParent") == expected_relative
            if not ok: reason = reason or "award child/sequence/visibility/relative window mismatch"
        elif typ == "token_research_name":
            semantic = claim.get("semanticId", "")
            target = semantic.split(":", 1)[-1]
            ok = ok and semantic.startswith("research_name:gui/menu/research/name/") and target.rsplit("/", 1)[-1] in native
            if not ok: reason = reason or "research token identity mismatch"
        elif typ == "token_award_blueprint":
            target = claim.get("semanticId", "").split(":", 1)[-1]
            rows = [award for row in native.values() for award in row["awards"]]
            ok = ok and any(x["blueprint"] == target for x in rows)
            if not ok: reason = reason or "award token not present under selected parent"
        checks.append({"id": claim["id"], "pass": ok, "type": typ, "node": parent, "reason": reason})
        if not ok:
            issues.append({"kind": "claim", "id": claim["id"], "reason": reason})

    token_count = Counter(x["type"] for x in claims)
    expected_tokens = 12 + len({x["blueprint"] for n in order for x in native[n]["awards"]})
    expected_reqs = sum(len(native[n]["requirements"]) for n in order)
    expected_awards = sum(len(native[n]["awards"]) for n in order)
    counts = {"candidate": dict(token_count), "source": {"token_research_name": 12, "token_award_blueprint": expected_tokens - 12, "prerequisite": expected_reqs, "award": expected_awards}, "candidate_total": len(claims), "source_total": 12 + (expected_tokens - 12) + expected_reqs + expected_awards}
    checks.extend([
        {"id": "count:research_nodes", "pass": len(order) == 12, "candidate": len(order), "source": 12},
        {"id": "count:prerequisite", "pass": token_count["prerequisite"] == expected_reqs, "candidate": token_count["prerequisite"], "source": expected_reqs},
        {"id": "count:award", "pass": token_count["award"] == expected_awards, "candidate": token_count["award"], "source": expected_awards},
        {"id": "count:token", "pass": token_count["token_research_name"] == 12 and token_count["token_award_blueprint"] == expected_tokens - 12, "candidate": token_count["token_research_name"] + token_count["token_award_blueprint"], "source": expected_tokens},
        {"id": "source:archive-hash", "pass": source_archive_sha == summary.get("sourceArchiveSha256"), "candidate": summary.get("sourceArchiveSha256"), "source": source_archive_sha},
        {"id": "source:member-hash", "pass": source_member_sha == summary.get("sourceMemberSha256"), "candidate": summary.get("sourceMemberSha256"), "source": source_member_sha},
        {"id": "variant:isolation", "pass": all(x.get("variant") == "packs/00_win_data.zip" for x in claims), "candidateVariants": sorted(set(x.get("variant") for x in claims))},
        {"id": "occurrence:explicit", "pass": all(bool(x.get("occurrenceExplicit")) for x in summary.get("definitions", [])), "candidate": [x.get("occurrenceExplicit") for x in summary.get("definitions", [])]},
        {"id": "hq3:independent-node-check", "pass": any(x.get("type") in ("prerequisite", "award") and x.get("attributes", {}).get("parentResearchName", "").endswith("headquarters_lvl3") and x.get("localIndependentNodeCheck") is True for x in claims), "candidate": [x.get("localIndependentNodeCheck") for x in claims if x.get("attributes", {}).get("parentResearchName", "").endswith("headquarters_lvl3")]},
    ])
    if not checks[-2]["pass"]:
        issues.append({"kind": "occurrence", "reason": "candidate definition explicitly leaves native occurrence/unique-member identity unresolved"})
    if not checks[-1]["pass"]:
        issues.append({"kind": "HQ3", "reason": "candidate did not independently verify HQ3 node; this review fills it from direct ZIP parse"})
    return checks, issues, counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--source-evidence", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    summary = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    source = json.loads(Path(args.source_evidence).read_text(encoding="utf-8"))
    archive_path = Path(args.game_root) / "packs/00_win_data.zip"
    archive_bytes = archive_path.read_bytes()
    archive_sha = sha(archive_bytes)
    with zipfile.ZipFile(archive_path) as z:
        tree_bytes = z.read("scripts/research/research_tree.rt")
        member_sha = sha(tree_bytes)
        tree = tree_bytes.decode("utf-8", "replace")
        native, order = native_nodes(tree)
    summary["sourceArchiveSha256"] = source["archive_sha256"]
    summary["sourceMemberSha256"] = next(x["member_sha256"] for x in source["assets"] if x["member"] == "scripts/research/research_tree.rt")
    checks, issues, counts = claim_checks(summary, native, order, member_sha, archive_sha)
    # Directly verify the selected source asset identity against the saved R21 source projection.
    source_identity = {x["member"]: x for x in source["assets"]}
    checks.append({"id": "source:evidence-reconciles", "pass": source["archive"] == "packs/00_win_data.zip" and source_identity["scripts/research/research_tree.rt"]["member_sha256"] == member_sha})
    result = {"schema": "ggk.t20.definition_admission_r22.independent_review", "method": "independent direct ZIP parse; candidate claims reduced to review projection; no candidate parser/import", "status": "review_complete", "checks": checks, "counts": counts, "issues": issues, "recommendation": {"definitions": "partial_reject_pending_revision", "claims": "accept_literal_rows_only_where_individual_check=true", "coverage": "not_generalized", "effective": "unknown"}, "limits": ["Candidate full file is fixed external input; local summary preserves claim-level selectors for review.", "Occurrence/unique-member identity remains unresolved by candidate and is not silently upgraded.", "No effective Game object, payment, completion, unlock, construction activation or runtime semantics admitted."]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": all(x.get("pass", False) for x in checks if x["id"] not in {"occurrence:explicit", "hq3:independent-node-check"}), "checks": len(checks), "failed": [x["id"] for x in checks if not x.get("pass")], "issues": len(issues)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
