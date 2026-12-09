import argparse
import json
from pathlib import Path

ALLOWED_KINDS = {"object", "property", "relationship", "mechanism", "state"}
ALLOWED_ASSERTIONS = {"game.object", "game.property", "game.relationship"}
ALLOWED_COVERAGE = {"partial", "sufficient_for_named_demand", "unknown"}


def walk(value):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def ref_ok(value):
    return isinstance(value, dict) and all(k in value for k in ("scope", "id", "revision")) and all(isinstance(value[k], str) for k in ("scope", "id", "revision"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    doc = json.loads((work / "CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    defs = doc["changes"]["game"]["game.definition"]
    claims = doc["changes"]["analyze"]["analyze.claim"]
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        if not ok:
            raise AssertionError(name + ": " + detail)

    add("schema", doc.get("schema") == "ggk.contribution.r3", doc.get("schema", ""))
    add("definition_count", len(defs) == 3, str(len(defs)))
    add("claim_count", len(claims) == 12, str(len(claims)))
    add("unique_ids", len({x["id"] for x in defs + claims}) == len(defs) + len(claims), "unique record ids")
    add("knowledge_kinds", all(d["content"].get("knowledgeKind") in ALLOWED_KINDS for d in defs), "no selector knowledgeKind")
    add("definitions_candidate", all(d.get("qualification") == "candidate" and d.get("status") == "ok" for d in defs), "candidate definitions")
    add("claims_candidate", all(c.get("qualification") == "candidate" and c.get("status") == "ok" for c in claims), "candidate claims")
    add("assertion_kinds", all(c.get("content", {}).get("assertion", {}).get("kind") in ALLOWED_ASSERTIONS for c in claims), "object/property/relationship only")
    add("coverage_states", all(x.get("coverage", {}).get("state") in ALLOWED_COVERAGE for x in defs + claims), "allowed coverage enum")
    add("definition_refs", all(ref_ok(c.get("definitionRef")) for c in claims), "claim definitionRefs have scope/id/revision")
    add("content_definition_refs", all(ref_ok(c.get("content", {}).get("definitionRef")) for c in claims), "content definitionRefs have scope/id/revision")
    add("assertion_definition_refs", all(ref_ok(c.get("content", {}).get("assertion", {}).get("content", {}).get("definitionRef")) for c in claims), "assertion definitionRefs have scope/id/revision")
    all_json = list(walk(doc))
    bad_knowledge = [x for x in all_json if isinstance(x, dict) and x.get("knowledgeKind") == "selector"]
    add("no_selector_kind", not bad_knowledge, "selector kind absent")
    effective_words = json.dumps(doc, ensure_ascii=False).lower()
    add("no_effective_promotion", "effective" not in effective_words or "no effective" in effective_words, "effective semantics not promoted")
    result = {"schema": "ggk.t20.resource_group_semantics_r25.record_check", "status": "PASS", "checks": checks, "counts": {"definitions": len(defs), "claims": len(claims), "checks": len(checks)}}
    (work / "RECORD_CHECK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "definitions": len(defs), "claims": len(claims), "checks": len(checks)}))


if __name__ == "__main__":
    main()
