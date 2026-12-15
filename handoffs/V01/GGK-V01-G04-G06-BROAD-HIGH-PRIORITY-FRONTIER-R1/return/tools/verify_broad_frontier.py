from __future__ import annotations

import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker")
WORK = Path(__file__).resolve().parent
OUT = WORK / "return"
ARCHIVES = ["Riftbreaker_Game_Content_Data.zip"] + [f"packs/{i:02d}_win_data.zip" for i in range(5)]


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def pred(kind: str, n: str) -> bool:
    return {
        "global_state_graph": n.startswith("lua/graph/logic/") and n.endswith(".lua"),
        "biome_definitions": n.startswith("biomes/") and n.endswith(".biome"),
        "content_tables": n in {"buildings.json", "weapons.json", "mech_modules.json", "abilities.json", "usables.json"},
        "combat_event_graphs": n.startswith("logic/event/") and n.endswith(".logic"),
        "mission_definitions": n.startswith("missions/") and n.endswith(".mission"),
    }[kind]


def main() -> int:
    broad = json.loads((OUT / "BROAD_FRONTIER.json").read_text(encoding="utf-8"))
    checks = []
    def add(name, ok, detail):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    add("five-domain-shape", len(broad["representativeSamples"]["domains"]) == 5 and len(broad["representativeSamples"]["selectedIdentities"]) == 10, "five domain projections and ten selected representatives")
    add("no-private-root-or-raw-body", "D:\\Gamer_Platform" not in json.dumps(broad) and "rawBodyPublished\": true" not in json.dumps(broad), "relative locators and projections only")

    observed_den = {}
    infos = {}
    for archive in ARCHIVES:
        with zipfile.ZipFile(ROOT / archive) as zf:
            entries = list(enumerate(zf.infolist()))
            infos[archive] = entries
    for family in broad["frontierCensus"]["families"]:
        kind = family["family"]
        for archive in ARCHIVES:
            entries = [(i, x) for i, x in infos[archive] if pred(kind, x.filename)]
            observed_den[(kind, archive)] = {"occ": len(entries), "unique": len(set(x.filename for _, x in entries))}
            expected = family["denominator"]["perArchive"].get(archive, {"occurrenceCount": 0, "uniqueMemberCount": 0})
            add(f"denominator:{kind}:{archive}", len(entries) == expected["occurrenceCount"] and len(set(x.filename for _, x in entries)) == expected["uniqueMemberCount"], f"observed={len(entries)}/{len(set(x.filename for _, x in entries))} expected={expected['occurrenceCount']}/{expected['uniqueMemberCount']}")

    selected_failures = []
    for sample in broad["representativeSamples"]["selectedIdentities"]:
        archive, member, expected_sha = sample["archive"], sample["member"], sample["sha256"]
        with zipfile.ZipFile(ROOT / archive) as zf:
            hits = [x for x in zf.infolist() if x.filename == member]
            if not hits:
                selected_failures.append((archive, member, "missing"))
                continue
            data = zf.read(hits[0])
            if sha256(data) != expected_sha:
                selected_failures.append((archive, member, "hash"))
    add("selected-identity-hashes", not selected_failures, f"selected={len(broad['representativeSamples']['selectedIdentities'])} failures={selected_failures[:3]}")

    target_failures = []
    target_count = 0
    for target in broad["referenceRelations"]["resolvedDirectTargetBodies"]:
        target_count += 1
        with zipfile.ZipFile(ROOT / target["identity"]["archive"]) as zf:
            hits = [x for x in zf.infolist() if x.filename == target["identity"]["member"]]
            if not hits or sha256(zf.read(hits[0])) != target["identity"]["sha256"]:
                target_failures.append(target["identity"])
    add("resolved-direct-target-hashes", not target_failures, f"targets={target_count} failures={len(target_failures)}")
    resolved_relations = sum(1 for x in broad["referenceRelations"]["crossDomainCandidates"] if x["targetMatches"])
    add("explicit-reference-joins", resolved_relations > 0 and all("source" in x and "targetMatches" in x for x in broad["referenceRelations"]["crossDomainCandidates"]), f"resolved cross-domain candidates={resolved_relations}")
    add("positive-controls", any(x["member"] == "mech_modules.json" for x in broad["representativeSamples"]["selectedIdentities"]) and any(x["member"] == "logic/event/shegret_attack.logic" for x in broad["representativeSamples"]["selectedIdentities"]), "known selected JSON and combat graph members present")
    add("negative-control", not any(x.filename == "__codex_nonexistent_frontier_control__.ent" for _, x in infos["packs/00_win_data.zip"]), "nonexistent member remains absent")
    add("candidate-boundary", broad["candidateOnly"] is True and any("Check closure" in x for x in broad["limits"]) and any("formal Game admission" in x for x in broad["limits"]), "candidate-only and no formal closure")

    passed = sum(x["status"] == "PASS" for x in checks)
    failed = len(checks) - passed
    result = {"schema": "GGK/V01/broad-high-priority-frontier-independent-check/v1", "deliveryId": broad["deliveryId"], "method": "separate verifier re-opened fixed archives and recomputed selected denominators/hashes/reference joins", "checks": checks, "summary": {"passed": passed, "failed": failed, "status": "PASS" if failed == 0 else "FAIL"}, "controls": {"positive": True, "negative": True}, "limitations": ["No runtime or binary inspection", "No full archive content scan", "No independent receiver/AI acceptance"]}
    (OUT / "INDEPENDENT_CHECK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result["summary"]))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
