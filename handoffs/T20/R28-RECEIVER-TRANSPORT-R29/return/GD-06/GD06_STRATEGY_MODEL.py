#!/usr/bin/env python3
"""GD-06: unified candidate strategy model for the R29 evidence receiver.

This is deliberately a projection-only receiver.  It validates the two R29
lanes independently (transport and targeted windows), then joins them through
explicit archive/member identities and obligation groups.  It does not read
native originals, infer runtime semantics, or promote candidate evidence.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


MEMBER_REF = re.compile(r"^members\[(\d+)\]$")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def identity(value: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(value.get(k) for k in ("archive", "member", "occurrenceIndex", "bytes", "sha256"))


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=False) + "\n").encode("utf-8")


def parse_json(raw: dict[str, bytes], path: str) -> Any:
    return json.loads(raw[path].decode("utf-8"))


def load_bundle(base: Path) -> dict[str, bytes]:
    raw: dict[str, bytes] = {}
    required = [
        "INDEX.json",
        "R29_TRANSPORT_MANIFEST.json",
        "R29_TARGETED_MANIFEST.json",
        "R29_SOURCE_MAP.json",
    ]
    for name in required:
        raw[name] = (base / name).read_bytes()
    transport = json.loads(raw["R29_TRANSPORT_MANIFEST.json"].decode("utf-8"))
    targeted = json.loads(raw["R29_TARGETED_MANIFEST.json"].decode("utf-8"))
    for entry in transport["chunks"] + targeted["chunks"]:
        path = entry["path"]
        raw[path] = (base / path).read_bytes()
    return raw


class Validator:
    def __init__(self, raw: dict[str, bytes]):
        self.raw = raw
        self.checks: list[dict[str, Any]] = []
        self.errors: list[str] = []
        self.parsed: dict[str, Any] = {}

    def check(self, name: str, passed: bool, detail: Any = None) -> bool:
        row = {"name": name, "status": "PASS" if passed else "FAIL"}
        if detail is not None:
            row["detail"] = detail
        self.checks.append(row)
        if not passed:
            self.errors.append(name)
        return passed

    def load(self, path: str) -> Any | None:
        if path not in self.raw:
            self.check(f"file_present:{path}", False, "missing receiver input")
            return None
        try:
            value = parse_json(self.raw, path)
        except Exception as exc:  # pragma: no cover - exercised by mutation
            self.check(f"json_parse:{path}", False, str(exc))
            return None
        self.parsed[path] = value
        return value

    def manifest_files(self, manifest: dict[str, Any], label: str) -> list[dict[str, Any]]:
        entries = manifest.get("chunks", [])
        self.check(f"{label}:manifest_nonempty", bool(entries), {"count": len(entries)})
        for entry in entries:
            path = entry.get("path")
            if not path:
                self.check(f"{label}:manifest_path", False, entry)
                continue
            actual = self.raw.get(path)
            if actual is None:
                self.check(f"{label}:present:{path}", False, "missing")
                continue
            self.check(
                f"{label}:digest:{path}",
                len(actual) == entry.get("bytes") and sha256_bytes(actual) == entry.get("sha256"),
                {"expectedBytes": entry.get("bytes"), "actualBytes": len(actual)},
            )
            value = self.load(path)
            if value is not None:
                self.parsed[path] = value
        return entries

    def run(self) -> dict[str, Any]:
        index = self.load("INDEX.json") or {}
        transport = self.load("R29_TRANSPORT_MANIFEST.json") or {}
        targeted = self.load("R29_TARGETED_MANIFEST.json") or {}
        source_map = self.load("R29_SOURCE_MAP.json") or {}

        self.check("index_candidate_only", index.get("status") == "candidate", index.get("status"))
        self.check("transport_candidate_only", transport.get("status") == "candidate", transport.get("status"))
        self.check("targeted_candidate_only", targeted.get("status") == "candidate", targeted.get("status"))
        self.check("source_map_candidate_only", source_map.get("status") == "candidate", source_map.get("status"))

        transport_entries = self.manifest_files(transport, "transport")
        targeted_entries = self.manifest_files(targeted, "targeted")

        member_records: list[dict[str, Any]] = []
        obligation_records: list[dict[str, Any]] = []
        for entry in transport_entries:
            value = self.parsed.get(entry.get("path"), {})
            records = value.get("records", []) if isinstance(value, dict) else []
            if value.get("kind") == "members":
                member_records.extend(records)
            elif value.get("kind") == "obligations":
                obligation_records.extend(records)
            else:
                self.check(f"transport_kind:{entry.get('path')}", False, value.get("kind"))

        member_indices = sorted(r.get("originalMemberIndex") for r in member_records)
        obligation_indices = sorted(r.get("originalObligationIndex") for r in obligation_records)
        member_coverage = transport.get("coverage", {}).get("memberIndicesCovered", [])
        obligation_coverage = transport.get("coverage", {}).get("obligationIndicesCovered", [])
        self.check("transport_member_index_closure", member_indices == sorted(member_coverage), {"records": len(member_records)})
        self.check("transport_obligation_index_closure", obligation_indices == sorted(obligation_coverage), {"records": len(obligation_records)})
        self.check("transport_member_indices_unique", len(member_indices) == len(set(member_indices)))
        self.check("transport_obligation_indices_unique", len(obligation_indices) == len(set(obligation_indices)))

        member_by_index = {r.get("originalMemberIndex"): r for r in member_records}
        member_by_identity = defaultdict(list)
        for row in member_records:
            member_by_identity[identity(row)].append(row)
            ref = row.get("originalProjectionRef")
            self.check(f"member_ref:{row.get('originalMemberIndex')}", bool(MEMBER_REF.match(str(ref or ""))))

        obligation_by_id = {r.get("obligationId"): r for r in obligation_records}
        self.check(
            "obligation_ids_match_coverage",
            sorted(obligation_by_id) == sorted(transport.get("coverage", {}).get("obligationIdsCovered", [])),
            {"ids": len(obligation_by_id)},
        )

        cross_ref_count = 0
        broken_refs: list[dict[str, Any]] = []
        for obligation in obligation_records:
            oid = obligation.get("obligationId")
            for observed in obligation.get("observedMembers", []):
                source_ref = observed.get("sourceProjectionRef")
                # R29 calls the receiver-side member index `projectionRef`;
                # `sourceProjectionRef` points back to the larger R28 source
                # projection.  Keeping both names distinct is the receipt fix.
                transport_ref = observed.get("projectionRef")
                sm = MEMBER_REF.match(str(source_ref or ""))
                tm = MEMBER_REF.match(str(transport_ref or ""))
                ok = bool(sm and tm)
                details: dict[str, Any] = {"obligation": oid, "source": source_ref, "transport": transport_ref}
                if ok:
                    src = member_by_index.get(int(sm.group(1)))
                    dst = member_by_index.get(int(tm.group(1)))
                    # `sourceProjectionRef` addresses the larger R28
                    # projection and is intentionally not required to be in
                    # the 330-member transport lane.  The receiver-side
                    # `projectionRef` is the exact lane join we can verify.
                    ok = bool(dst and identity(dst) == identity(observed))
                    details["sourceRefSyntax"] = bool(sm)
                    details["transportMatch"] = bool(dst and identity(dst) == identity(observed))
                if ok:
                    cross_ref_count += 1
                else:
                    broken_refs.append(details)
        self.check("obligation_member_reference_closure", not broken_refs, {"resolved": cross_ref_count, "broken": broken_refs[:5]})

        target_chunks: list[dict[str, Any]] = []
        for entry in targeted_entries:
            value = self.parsed.get(entry.get("path"), {})
            if isinstance(value, dict) and value.get("targetId"):
                target_chunks.append(value)
        by_target: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for chunk in target_chunks:
            by_target[chunk.get("targetId")].append(chunk)
        target_ids = sorted(by_target)
        expected_target_ids = sorted(targeted.get("coverage", {}).get("targetIds", []))
        self.check("target_id_closure", target_ids == expected_target_ids, {"actual": len(target_ids), "expected": len(expected_target_ids)})

        target_rows: list[dict[str, Any]] = []
        targeted_join_counts = Counter()
        targeted_errors: list[str] = []
        for target_id in target_ids:
            chunks = by_target[target_id]
            identities = [c for c in chunks if c.get("kind") == "identity"]
            selectors = [c for c in chunks if c.get("kind") == "selector-lines"]
            parents = [c for c in chunks if c.get("kind") == "parent-markers"]
            target_ok = len(identities) == 1 and bool(selectors) and len(parents) == 1
            if len(identities) != 1:
                targeted_errors.append(f"{target_id}:identity_count")
            if not selectors:
                targeted_errors.append(f"{target_id}:selector_missing")
            if len(parents) != 1:
                targeted_errors.append(f"{target_id}:parent_count")
            ident = identities[0].get("record", {}) if identities else {}
            key = identity(ident)
            transport_join = key in member_by_identity
            targeted_join_counts["transport_join" if transport_join else "targeted_only"] += 1
            target_group = ident.get("targetGroup")
            target_group_known = target_group in source_map.get("targetedEvidence", {})
            if not target_group_known:
                target_ok = False
                targeted_errors.append(f"{target_id}:unknown_target_group")
            for chunk in selectors + parents:
                rec = chunk.get("record", {})
                if rec.get("archive") != ident.get("archive") or rec.get("member") != ident.get("member") or rec.get("occurrenceIndex") != ident.get("occurrenceIndex"):
                    target_ok = False
                    targeted_errors.append(f"{target_id}:identity_context_mismatch")
            line_count = sum(len(c.get("record", {}).get("lines", [])) for c in selectors + parents)
            value_dimensions = {
                "exactIdentity": int(bool(ident.get("archive") and ident.get("member") and ident.get("sha256") and ident.get("bytes"))),
                "independentlyRetrievable": int(target_ok),
                "structuralContext": int(bool(selectors and parents)),
                "obligationLink": int(target_group_known),
                "transportCrossJoin": int(transport_join),
            }
            target_rows.append({
                "targetId": target_id,
                "targetGroup": target_group,
                "receiptMode": "transport_exact_and_targeted" if transport_join else "targeted_exact_only",
                "status": "received" if target_ok else "repair-needed",
                "chunkCount": len(chunks),
                "selectorChunkCount": len(selectors),
                "parentChunkCount": len(parents),
                "selectorLineCount": line_count,
                "observationValueCandidate": {"dimensions": value_dimensions, "score": sum(value_dimensions.values()), "scale": "0-5 static receipt heuristic; not semantic truth"},
                "remainingProof": ["native original text", "semantic interpretation", "runtime/gameplay"],
            })
            self.check(f"target_receipt:{target_id}", target_ok, {"receiptMode": target_rows[-1]["receiptMode"], "score": sum(value_dimensions.values())})
        self.check("target_lane_closure", not targeted_errors, {"errors": targeted_errors[:10]})

        # The key receiver repair is explicit lane separation.  Ten research-tree
        # target windows are exact targeted receipts but are not members of the
        # 330-record transport lane; treating that as a dangling reference would
        # reject valid R29 evidence.
        receiver_repair = {
            "status": "repaired_candidate_receiver",
            "defectClass": "lane conflation risk",
            "repair": "validate transport and targeted lanes independently; join only by explicit identity or targetGroup",
            "transportExactMemberCount": targeted_join_counts.get("transport_join", 0),
            "targetedOnlyCount": targeted_join_counts.get("targeted_only", 0),
            "targetedOnlyIsNotTransportFailure": True,
            "unresolvedTransportRefs": transport.get("coverage", {}).get("unresolvedTransportRefs", []),
        }

        strategies: list[dict[str, Any]] = []
        for obligation in sorted(obligation_records, key=lambda x: x.get("originalObligationIndex", 0)):
            oid = obligation.get("obligationId")
            target_info = [r for r in target_rows if r.get("targetGroup") == oid]
            observed_count = len(obligation.get("observedMembers", []))
            no_target = obligation.get("status") == "no-targeted-member-read" or observed_count == 0
            if no_target:
                action = "bounded_parent_reference_search"
                reason = "no bounded member read; use an allowed parent/reference, not a broad rerun"
                value = "high_marginal_static_coverage"
            elif target_info:
                action = "join_static_evidence_then_consume"
                reason = "exact transport/targeted receipt and explicit targetGroup relation are available"
                value = "high_reuse_low_reacquisition"
            else:
                action = "consume_received_projection_preserving_unknowns"
                reason = "transport receipt is closed but no targeted window is attached"
                value = "reuse_before_new_acquisition"
            strategies.append({"obligationId": oid, "observedMemberCount": observed_count, "targetedEvidenceCount": len(target_info), "nextAction": action, "selectionReason": reason, "observationValue": value, "stopBoundary": "do not infer semantic/runtime result"})

        solver_rows = []
        for row in target_rows:
            solver_rows.append({
                "targetId": row["targetId"],
                "targetGroup": row["targetGroup"],
                "solved": row["status"] == "received" and row["targetGroup"] in obligation_by_id,
                "joinType": row["receiptMode"],
                "unresolved": ["semantic interpretation", "runtime/gameplay"],
            })
        solver = {
            "status": "qualified_static_cross_mechanism_join" if all(r["solved"] for r in solver_rows) else "partial_static_cross_mechanism_join",
            "rows": solver_rows,
            "counts": {"targets": len(solver_rows), "solved": sum(1 for r in solver_rows if r["solved"]), "transportExact": targeted_join_counts.get("transport_join", 0), "targetedOnly": targeted_join_counts.get("targeted_only", 0)},
            "notEstablished": ["effective mechanism semantics", "runtime route", "gameplay outcome", "formal GGK admission"],
        }

        all_pass = not self.errors
        return {
            "schema": "ggk.gd06.unified-strategy-model.v1",
            "status": "PASS" if all_pass else "FAIL",
            "candidateState": "candidate-only",
            "checks": self.checks,
            "summary": {
                "transportMembers": len(member_records),
                "transportObligations": len(obligation_records),
                "targetedChunks": len(target_chunks),
                "targetIds": len(target_rows),
                "crossReferenceCount": cross_ref_count,
                "errorCount": len(self.errors),
            },
            "receiverRepair": receiver_repair,
            "observationValue": {
                "definition": "static receipt quality dimensions only",
                "dimensions": ["exactIdentity", "independentlyRetrievable", "structuralContext", "obligationLink", "transportCrossJoin"],
                "targetRows": target_rows,
            },
            "adaptiveStrategy": {
                "policy": "reuse exact receipt first; choose the smallest bounded next proof from the remaining gap; preserve unknowns",
                "obligationStrategies": strategies,
            },
            "crossMechanismSolver": solver,
            "limits": ["No raw originals or private paths.", "No gameplay/runtime observation.", "No semantic finalization, independent-AI acceptance, or canonical admission.", "Scores are receiver heuristics, not game-mechanism truth."],
        }


def run_self_tests(raw: dict[str, bytes]) -> dict[str, Any]:
    cases: list[dict[str, Any]] = []

    def execute(name: str, mutate) -> None:
        changed = copy.deepcopy(raw)
        mutate(changed)
        report = Validator(changed).run()
        cases.append({"name": name, "expected": "reject", "observed": report["status"], "pass": report["status"] == "FAIL", "errorCount": report["summary"]["errorCount"]})

    def drop_member_record(data):
        path = "chunks/members/members-0001.json"
        value = json.loads(data[path].decode("utf-8"))
        value["records"] = value["records"][1:]
        data[path] = json_bytes(value)

    def mutate_digest(data):
        path = "chunks/members/members-0001.json"
        data[path] = data[path] + b"\n"

    def drop_parent(data):
        path = "targeted-chunks/target-0005-parents.json"
        data.pop(path, None)

    def mutate_group(data):
        path = "targeted-chunks/target-0001-identity.json"
        value = json.loads(data[path].decode("utf-8"))
        value["record"]["targetGroup"] = "UNAUTHORIZED-GROUP"
        data[path] = json_bytes(value)

    execute("missing_transport_record", drop_member_record)
    execute("transport_digest_mutation", mutate_digest)
    execute("missing_targeted_parent_chunk", drop_parent)
    execute("unknown_target_group", mutate_group)
    return {"schema": "ggk.gd06.self-test.v1", "status": "PASS" if all(c["pass"] for c in cases) else "FAIL", "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--r29-return", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    raw = load_bundle(args.r29_return)
    report = Validator(raw).run()
    self_tests = run_self_tests(raw)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "GD06_MODEL.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "GD06_SELF_TEST.json").write_text(json.dumps(self_tests, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS" if report["status"] == "PASS" and self_tests["status"] == "PASS" else "FAIL", "model": report["summary"], "selfTests": len(self_tests["cases"]), "output": str(args.output_dir)}, ensure_ascii=False))
    return 0 if report["status"] == "PASS" and self_tests["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

