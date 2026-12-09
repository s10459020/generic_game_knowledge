import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


ARCHIVE = "packs/00_win_data.zip"
RESEARCH_MEMBER = "scripts/research/research_tree.rt"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    c = json.loads((root / "CONTRIBUTION.json").read_text(encoding="utf-8"))
    source = json.loads((root / "SOURCE_EXTRACT.json").read_text(encoding="utf-8"))
    dotnet = json.loads((root / "DOTNET_SOURCE_CHECK.json").read_text(encoding="utf-8"))
    occurrence = json.loads((root / "OCCURRENCE_CHECK.json").read_text(encoding="utf-8"))
    app = json.loads((root / "APP_RESULT.json").read_text(encoding="utf-8"))
    r22 = json.loads((root / "R22_GAP_CLOSURE.json").read_text(encoding="utf-8"))
    claims = c["changes"]["analyze"]["analyze.claim"]
    defs = c["changes"]["game"]["game.definition"]
    checks = []
    issues = []
    compact = {x["member"]: x for x in source["selectedMembers"]}
    independent = {x["member"]: x for x in dotnet["members"]}
    checks.append({"id": "source:archive-hash", "pass": source["archiveSha256"] == dotnet["archiveSha256"] and source["archive"] == ARCHIVE})
    checks.append({"id": "source:variant", "pass": source["variant"] == ARCHIVE and dotnet["variant"] == ARCHIVE})
    checks.append({"id": "source:all-selected-unique", "pass": all(x["occurrenceCount"] == 1 for x in source["selectedMembers"])})
    checks.append({"id": "source:dotnet-all-unique", "pass": dotnet["allUnique"] and all(x["occurrenceCount"] == 1 for x in dotnet["members"])})
    member_checks = []
    for name, m in compact.items():
        d = independent.get(name)
        expected = m["occurrences"][0]["memberSha256"] if m["occurrences"] else None
        actual = d["occurrences"][0]["sha256"] if d and d["occurrences"] else None
        member_checks.append({"member": name, "pass": bool(d and m["occurrenceCount"] == 1 and d["occurrenceCount"] == 1 and expected == actual), "pythonSha256": expected, "dotnetSha256": actual})
    checks.append({"id": "source:member-hash-parity", "pass": all(x["pass"] for x in member_checks), "members": member_checks})
    research_dotnet = independent[RESEARCH_MEMBER]
    checks.append({"id": "research:exact-occurrence", "pass": occurrence["exactOccurrenceCount"] == 1 and occurrence["caseInsensitiveOccurrenceCount"] == 1 and research_dotnet["occurrenceCount"] == 1 and occurrence["exactOccurrences"][0]["sha256"] == research_dotnet["occurrences"][0]["sha256"]})
    checks.append({"id": "research:member-hash", "pass": occurrence["exactOccurrences"][0]["sha256"] == "dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1"})
    checks.append({"id": "record:definition-shape", "pass": len(defs) == 3 and all(d.get("kind") == "game.definition" and d.get("content", {}).get("definitionId") and d.get("content", {}).get("definitionRevision") and d.get("content", {}).get("knowledgeKind") and d.get("content", {}).get("meaning") and d.get("content", {}).get("applicability") and d.get("content", {}).get("valueOrRoleSpec") and d.get("content", {}).get("validation") and d.get("content", {}).get("uncertaintyPolicy") and d.get("content", {}).get("provenance") for d in defs)})
    checks.append({"id": "record:claim-shape", "pass": len(claims) == len({x["id"] for x in claims}) and all(x.get("kind") == "analyze.claim" and x.get("content", {}).get("definitionRef") and x.get("content", {}).get("assertion") and x.get("evidence") and x.get("coverage", {}).get("limits") for x in claims)})
    checks.append({"id": "claim:variant-isolation", "pass": all(x.get("context", {}).get("nativeVariant") == ARCHIVE for x in claims)})
    object_ids = {x["content"]["assertion"]["id"] for x in claims if x["content"]["assertion"]["kind"] == "game.object"}
    relation_ref_checks = []
    for x in claims:
        a = x["content"]["assertion"]
        if a["kind"] == "game.relationship":
            refs = [p.get("ref", {}) for p in a["content"].get("participants", [])]
            relation_ref_checks.append({"id": x["id"], "pass": all((r.get("id") in object_ids or r.get("id", "").startswith("r23:literal:")) for r in refs)})
    checks.append({"id": "claim:participant-refs", "pass": all(x["pass"] for x in relation_ref_checks), "checked": len(relation_ref_checks)})
    checks.append({"id": "app:source-chain", "pass": app["answer"]["sourceVisibleChain"] and app["answer"]["effectiveCollectorMechanism"] == "unknown" and app["status"] == "candidate_result"})
    checks.append({"id": "app:negative-variant", "pass": app["wrongVariant"]["result"] == "unsupported_wrong_variant"})
    checks.append({"id": "app:negative-missing-evidence", "pass": app["missingEvidence"]["result"] == "unresolved_missing_link"})
    checks.append({"id": "r22:fixed-row-reuse", "pass": r22["parentGroupIdentity"]["r22RelationRowsChecked"] == 55 and r22["occurrence"]["exactOccurrenceCount"] == 1 and r22["participantResolution"]["noSilentRevisionSubstitution"]})
    # A candidate contribution may carry a source-visible proposal but never an effective Game result.
    checks.append({"id": "admission:no-effective-game", "pass": c.get("extensions", {}).get("status") == "candidate_only_not_effective_game" and all(x.get("qualification") != "accepted" for x in defs + claims)})
    for check in checks:
        if not check["pass"]:
            issues.append(check["id"])
    result = {"schema": "ggk.t20.ktc_native_autonomy_r23.independent_check", "status": "pass" if not issues else "fail", "method": "independent comparison of Python compact projection against PowerShell .NET ZIP enumeration, plus R3 content/reference checks", "checks": checks, "issues": issues, "counts": {"definitions": len(defs), "claims": len(claims), "relationships": sum(x["content"]["assertion"]["kind"] == "game.relationship" for x in claims), "objects": len(object_ids)}, "limits": ["Static source projection only; no runtime or gameplay observation.", "Same continuation context; independent-AI acceptance not claimed."]}
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["status"] == "pass", "failed": issues, "counts": result["counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
