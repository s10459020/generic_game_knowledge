#!/usr/bin/env python3
"""Small, function-first, evidence-preserving exploration workspace.

The module deliberately does not contain game semantics.  It stores qualified
records, performs bounded source reads, and returns conditional results for an
AI to interpret.  The historical seed is a projection of already admitted
GGK records; it is not a native-file copy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable


SCHEMA = "ggk.function-first.workspace.r1"
REVISION = "rb-r3-function-first-mvp-r1"
HISTORICAL_SCOPE = "riftbreaker"
HISTORICAL_QUESTION = "Can one Biomass Powerplant support one Carbonium Factory?"
MAX_READ = 2 * 1024 * 1024
MAX_FILES = 4096


class WorkspaceError(ValueError):
    pass


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def _now() -> str:
    # A stable marker is preferable to pretending this is an externally
    # observed event time; the execution log records that it is agent-local.
    return "agent-observed"


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def _empty_state(scope: str, top_request: str, source: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "revision": REVISION,
        "scope": scope,
        "created": _now(),
        "source": {
            "kind": source.get("kind", "unavailable"),
            "availability": "unavailable" if not source.get("path") else "declared_not_read",
            "path_declared": bool(source.get("path")),
            "version": source.get("version", "unknown"),
            "manifest": source.get("manifest", "unknown"),
            "boundary": source.get("boundary", "explicit source root only"),
        },
        "top_request": top_request,
        "records": {k: [] for k in ("observation", "rule", "mapping", "claim", "gap", "definition", "candidate")},
        "app": {"questions": [], "goals": [], "demands": [], "results": []},
        "source_records": [],
        "events": [],
        "continuation": {"last_operation": None, "next": "provide a lawful source root or a new research question"},
    }


class Workspace:
    def __init__(self, root: Path, state: dict[str, Any]):
        self.root = root
        self.path = root / "workspace.json"
        self.state = state

    @classmethod
    def create(cls, root: str | Path, scope: str, top_request: str, source: dict[str, Any] | None = None) -> "Workspace":
        root_path = Path(root).resolve()
        root_path.mkdir(parents=True, exist_ok=True)
        source = source or {}
        ws = cls(root_path, _empty_state(scope, top_request, source))
        ws._event("init", "created isolated workspace", "supported")
        ws.save()
        return ws

    @classmethod
    def load(cls, root: str | Path, expected_scope: str | None = None, expected_revision: str = REVISION) -> "Workspace":
        root_path = Path(root).resolve()
        path = root_path / "workspace.json"
        if not path.is_file():
            raise WorkspaceError("workspace missing")
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("schema") != SCHEMA or state.get("revision") != expected_revision:
            raise WorkspaceError("workspace revision mismatch")
        if expected_scope is not None and state.get("scope") != expected_scope:
            raise WorkspaceError("workspace scope mismatch")
        return cls(root_path, state)

    def _event(self, operation: str, purpose: str, outcome: str, **extra: Any) -> None:
        self.state["events"].append({
            "seq": len(self.state["events"]) + 1,
            "time": _now(),
            "phase": operation,
            "operation": purpose,
            "outcome": outcome,
            "origin": "direct_observation",
            **extra,
        })
        self.state["continuation"]["last_operation"] = operation

    def save(self) -> None:
        _atomic_json(self.path, self.state)

    def snapshot_digest(self) -> str:
        return digest(self.state)

    def add_record(self, record: dict[str, Any], *, accepted: bool = False) -> dict[str, Any]:
        required = ("id", "kind", "scope", "revision", "content", "qualification", "evidence")
        if any(key not in record for key in required):
            raise WorkspaceError("record missing R3 envelope field")
        if record["scope"] != self.state["scope"] or record["revision"] != self.state["revision"]:
            raise WorkspaceError("record scope or revision mismatch")
        if not isinstance(record["evidence"], list):
            raise WorkspaceError("record evidence must be a list")
        item = dict(record)
        item["status"] = "accepted" if accepted else item.get("status", "candidate")
        item["content_digest"] = digest(item["content"])
        bucket = "candidate" if not accepted else item["kind"]
        if bucket not in self.state["records"]:
            bucket = "candidate"
        prior = next((x for x in self.state["records"][bucket] if x["id"] == item["id"]), None)
        if prior:
            if canonical(prior) != canonical(item):
                raise WorkspaceError("same id with different content")
            return {"status": "duplicate_noop", "id": item["id"]}
        self.state["records"][bucket].append(item)
        self._event("record", "store qualified record", "supported", record_id=item["id"], bucket=bucket)
        return {"status": "inserted", "id": item["id"], "bucket": bucket}

    def add_source_record(self, record: dict[str, Any]) -> None:
        if record.get("scope") != self.state["scope"]:
            raise WorkspaceError("source scope mismatch")
        record = dict(record)
        record.setdefault("id", "source:" + digest(record)[:16])
        prior = next((x for x in self.state["source_records"] if x["id"] == record["id"]), None)
        if prior and canonical(prior) != canonical(record):
            raise WorkspaceError("source id conflict")
        if not prior:
            self.state["source_records"].append(record)
            self._event("source", "store bounded source record", "supported", record_id=record["id"])

    def add_question(self, text: str, goal: str = "answer with evidence") -> str:
        if not text.strip():
            raise WorkspaceError("empty question")
        qid = "question:" + digest({"scope": self.state["scope"], "text": text})[:16]
        if not any(x["id"] == qid for x in self.state["app"]["questions"]):
            self.state["app"]["questions"].append({"id": qid, "text": text, "scope": self.state["scope"], "revision": self.state["revision"], "goal": goal})
        return qid

    def query(self, text: str, *, kind: str | None = None) -> dict[str, Any]:
        terms = [x.lower() for x in re.findall(r"[A-Za-z0-9_/-]+", text) if len(x) > 2]
        matches: list[dict[str, Any]] = []
        for bucket, records in self.state["records"].items():
            if kind and bucket != kind:
                continue
            for record in records:
                hay = canonical(record).lower()
                score = sum(1 for term in terms if term in hay)
                if score:
                    matches.append({"id": record["id"], "kind": record["kind"], "status": record["status"], "qualification": record["qualification"], "evidence": record["evidence"], "score": score, "content": record["content"]})
        matches.sort(key=lambda x: (-x["score"], x["id"]))
        return {"status": "supported" if matches else "unknown", "terms": terms, "matches": matches, "unsearched_is_not_absence": True}

    def app_run(self, question: str) -> dict[str, Any]:
        qid = self.add_question(question)
        found = self.query(question)
        # Reuse a previously stored question-to-record join.  This is a
        # retrieval operation, not an authored answer: the linked records and
        # their evidence remain the only returned support.
        q_terms = set(re.findall(r"[A-Za-z0-9_/-]+", question.lower()))
        for prior_question in self.state["app"]["questions"]:
            p_terms = set(re.findall(r"[A-Za-z0-9_/-]+", prior_question["text"].lower()))
            if prior_question["text"] == question or len(q_terms & p_terms) >= 3:
                for record in self.state["records"]["definition"]:
                    if not any(x["id"] == record["id"] for x in found["matches"]):
                        found["matches"].append({"id": record["id"], "kind": record["kind"], "status": record["status"], "qualification": record["qualification"], "evidence": record["evidence"], "score": 0, "content": record["content"], "reused_question": prior_question["id"]})
                break
        accepted = [x for x in found["matches"] if x["status"] == "accepted"]
        demands: list[dict[str, Any]] = []
        if not accepted:
            demands.append({"kind": "knowledge", "subject": question, "role": "evidence", "reason": "no accepted matching record"})
        else:
            demands.append({"kind": "knowledge", "subject": question, "role": "semantic_answer", "reason": "records are literal/partial and do not establish effective behavior"})
        result = {
            "id": "result:" + digest({"question": qid, "n": len(self.state["app"]["results"])})[:16],
            "question": qid,
            "status": "conditional" if accepted else "insufficient_evidence",
            "answer": None,
            "matches": found["matches"],
            "demands": demands,
            "qualification": "AI must interpret evidence; this tool does not infer game semantics",
        }
        self.state["app"]["demands"].extend(demands)
        self.state["app"]["results"].append(result)
        self._event("app", "query historical or changed Wiki question", result["status"], question_id=qid)
        return result

    def status(self) -> dict[str, Any]:
        return {
            "scope": self.state["scope"],
            "revision": self.state["revision"],
            "records": {k: len(v) for k, v in self.state["records"].items()},
            "questions": len(self.state["app"]["questions"]),
            "results": len(self.state["app"]["results"]),
            "source_records": len(self.state["source_records"]),
            "continuation": self.state["continuation"],
        }


class BoundedSource:
    """Read-only adapter; all paths are relative to one explicit root."""

    def __init__(self, root: str | Path, *, max_files: int = MAX_FILES, max_bytes: int = MAX_READ):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise WorkspaceError("source root is not a directory")
        self.max_files, self.max_bytes = max_files, max_bytes

    def _safe(self, relative: str) -> Path:
        raw = self.root / relative
        # Check the unresolved path first: resolve() would otherwise erase the
        # evidence that a symlink was traversed.
        try:
            parts = raw.relative_to(self.root).parts
        except ValueError as exc:
            raise WorkspaceError("source path escapes declared root") from exc
        cursor = self.root
        for part in parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise WorkspaceError("symlink source is not accepted")
        candidate = raw.resolve()
        try:
            inside = os.path.commonpath([str(self.root), str(candidate)]) == str(self.root)
        except ValueError:
            inside = False
        if not inside or Path(relative).is_absolute():
            raise WorkspaceError("source path escapes declared root")
        return candidate

    @staticmethod
    def _format(path: Path) -> str:
        if path.suffix.lower() in {".json", ".rt", ".ent", ".lua", ".txt", ".cfg"}:
            return "text-like"
        if path.suffix.lower() in {".zip", ".pak", ".7z"}:
            return "archive-candidate"
        return "unknown"

    def enumerate(self, prefix: str = "") -> dict[str, Any]:
        base = self._safe(prefix or ".")
        entries: list[dict[str, Any]] = []
        for path in sorted(base.rglob("*")):
            if len(entries) >= self.max_files:
                break
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(self.root).as_posix()
            size = path.stat().st_size
            entries.append({"path": rel, "size": size, "format": self._format(path), "read": False})
        return {"status": "supported", "root": "explicit-local-root", "count": len(entries), "limit": self.max_files, "entries": entries, "coverage": "bounded enumeration; omitted entries are unsearched, not absent"}

    def locate(self, needle: str, prefix: str = "") -> dict[str, Any]:
        data = self.enumerate(prefix)
        hits = [e for e in data["entries"] if needle.lower() in e["path"].lower()]
        for i, hit in enumerate(hits, 1):
            hit["occurrence"] = i
        return {"status": "supported" if hits else "unknown", "needle": needle, "hits": hits, "denominator": data["count"], "coverage": data["coverage"]}

    def read_block(self, relative: str, start: int = 0, length: int = 4096) -> dict[str, Any]:
        if start < 0 or length < 0 or length > self.max_bytes:
            raise WorkspaceError("bounded byte selector rejected")
        path = self._safe(relative)
        if not path.is_file():
            raise WorkspaceError("source entry missing")
        size = path.stat().st_size
        if start > size:
            raise WorkspaceError("byte selector outside source entry")
        with path.open("rb") as handle:
            handle.seek(start)
            raw = handle.read(length)
        return {"status": "supported", "path": relative.replace("\\", "/"), "size": size, "start": start, "length": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "text": raw.decode("utf-8", errors="replace"), "context": "bounded byte/block; no full original transfer"}


def historical_seed(ws: Workspace) -> None:
    """Load only public, already admitted projections and references."""
    evidence = [
        {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/wiki-adoption-receiving-r1/contribution.json", "revision": "b9ad83ad607fd7bdf8c6a98529d3afe851fa45b2", "digest": "b8b268481bea58693d5046c20eb586ccae563608"},
        {"location": "github:s10459020/generic_game_knowledge/handoffs/T15/WORKING-ENV-R5/workspace-state.json", "revision": "d4986086c6d3df52ecdf8a6da7389c37d50dfba6", "digest": "f5cac6a269c5d4df9dc31dc64fcebf47e64216f3"},
    ]
    ws.add_record({"id": "riftbreaker:definition:default-build-entry-projection", "kind": "definition", "scope": HISTORICAL_SCOPE, "revision": REVISION, "qualification": "accepted literal projection; effective behavior unknown", "evidence": evidence, "content": {"meaning": "selected native default-build fields only", "scope": "historical projection", "missing_policy": "unobserved is not absence"}}, accepted=True)
    ws.add_record({"id": "riftbreaker:gap:effective-support", "kind": "gap", "scope": HISTORICAL_SCOPE, "revision": REVISION, "qualification": "candidate unresolved demand", "evidence": evidence, "content": {"subject": "Biomass Powerplant -> Carbonium Factory", "missing": ["effective loader", "payment", "rate", "capacity", "runtime connectivity"]}}, accepted=False)
    ws.add_question(HISTORICAL_QUESTION, "historical Wiki question")
    ws._event("seed", "reuse admitted historical projection without native original", "supported", source_kind="historical_projection")
    ws.save()


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GGK function-first exploration MVP")
    sub = parser.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init"); init.add_argument("workspace"); init.add_argument("--scope", required=True); init.add_argument("--request", required=True); init.add_argument("--source", default="")
    sub.add_parser("status").add_argument("workspace")
    query = sub.add_parser("query"); query.add_argument("workspace"); query.add_argument("question")
    enum = sub.add_parser("enumerate"); enum.add_argument("root"); enum.add_argument("--prefix", default="")
    read = sub.add_parser("read-block"); read.add_argument("root"); read.add_argument("relative"); read.add_argument("--start", type=int, default=0); read.add_argument("--length", type=int, default=4096)
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd == "init":
        ws = Workspace.create(args.workspace, args.scope, args.request, {"kind": "directory" if args.source else "unavailable", "path": args.source or None, "version": "unknown"})
        if args.scope == HISTORICAL_SCOPE:
            historical_seed(ws)
        print(json.dumps(ws.status(), ensure_ascii=False, indent=2)); return 0
    if args.cmd == "status": print(json.dumps(Workspace.load(args.workspace).status(), ensure_ascii=False, indent=2)); return 0
    if args.cmd == "query":
        ws = Workspace.load(args.workspace); print(json.dumps(ws.app_run(args.question), ensure_ascii=False, indent=2)); ws.save(); return 0
    if args.cmd == "enumerate": print(json.dumps(BoundedSource(args.root).enumerate(args.prefix), ensure_ascii=False, indent=2)); return 0
    if args.cmd == "read-block": print(json.dumps(BoundedSource(args.root).read_block(args.relative, args.start, args.length), ensure_ascii=False, indent=2)); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

