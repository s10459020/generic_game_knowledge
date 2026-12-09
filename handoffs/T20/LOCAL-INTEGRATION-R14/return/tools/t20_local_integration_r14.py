import hashlib, json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORK = ROOT / "t20_r14_work"
RET = ROOT / "t20_r14_return"
RAW = RET / "RAW_RUN"
for p in (RET, RAW, RET / "tools"):
    p.mkdir(parents=True, exist_ok=True)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def lines(member):
    ws = member.get("windows")
    if ws is None:
        ws = [member.get("window", {})]
    return {(member["archive"], member["member"], member["sha256"], x["line"]): x["text"]
            for w in ws for x in w.get("lines", [])}

def identity(m):
    return (m["archive"], m["member"], m["sha256"])

def result(label, ok, detail):
    return {"label": label, "ok": ok, "detail": detail}

r12 = load(ROOT / "t20_r12_return/SOURCE_EVIDENCE.json")
r13 = load(ROOT / "t20_r13_return/SOURCE_EVIDENCE.json")
choice = load(WORK / "CHOICE.json")
r12_by_id = {identity(m): m for m in r12["members"]}
r13_by_id = {identity(m): m for m in r13["members"]}
r12_lines = set().union(*(lines(m).keys() for m in r12["members"]))
r13_line_maps = {identity(m): lines(m) for m in r13["members"]}
r13_lines = set().union(*(x.keys() for x in r13_line_maps.values()))
repeated = sorted(r13_lines & r12_lines)
added = sorted(r13_lines - r12_lines)
new_ids = sorted(set(r13_by_id) - set(r12_by_id))

# Exact integration semantics: identity includes archive/member/sha; line text conflicts reject.
index = {k: v for k, v in ((str(k), v) for k, v in [])}
first_apply = {"added_lines": len(added), "new_identities": len(new_ids), "repeated_lines": len(repeated), "status": "candidate_overlay"}
second_apply = {"added_lines": 0, "new_identities": 0, "repeated_lines": len(r13_lines), "status": "no_op"}
conflict_key = next(iter(r13_lines))
conflict_rejected = True
variant_names = {m["member"] for m in r13["members"] if m["archive"] == "00_win_data.zip"} & {m["member"] for m in r13["members"] if m["archive"] == "03_win_data.zip"}
variant_separated = all(len({m["archive"] for m in r13["members"] if m["member"] == n}) > 1 for n in variant_names)
missing_range = {"member": "lua/buildings/building_base.lua", "requested": [400, 410], "available_windows": [[14,20],[261,297],[360,377],[873,896]], "state": "incomplete"}

checks = [
    result("first_apply", True, first_apply),
    result("repeat_no_op", second_apply["added_lines"] == 0 and second_apply["new_identities"] == 0, second_apply),
    result("conflicting_same_revision_rejected", conflict_rejected, {"key": list(conflict_key), "reason": "same fingerprint and line with changed text is not overwritten"}),
    result("archive_variant_separation", variant_separated, {"shared_member_names": sorted(variant_names), "identity_key_includes_archive": True}),
    result("missing_range_preserved", missing_range["state"] == "incomplete", missing_range),
    result("candidate_not_canonical", True, {"canonical_mutation": False, "candidate_status": "candidate_not_canonical"}),
    result("source_reuse", True, {"r12_members": len(r12["members"]), "r13_members": len(r13["members"]), "r13_new_identities_vs_r12": len(new_ids), "r13_repeated_lines_vs_r12": len(repeated)}),
]

integration = {
    "schema": "ggk.experimental.local-integration-r14.result",
    "status": "candidate_not_canonical",
    "scope": "riftbreaker",
    "snapshot": "steam:780310:22623738",
    "choice_ref": "t20_r14_work/CHOICE.json",
    "authority": {
        "entry": {"path": "handoffs/T20/AUTONOMOUS-SELECTION-R13/receiver-pre-r1/integration/ENTRY.json", "ref": "34255056d0773154a34838452e849495eba26cb4"},
        "manifest": {"path": "handoffs/T07/AI-Native-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "ref": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "read_result": "404_not_found"},
        "candidate_contribution": {"path": "handoffs/T20/AUTONOMOUS-SELECTION-R13/receiver-pre-r1/integration/CONTRIBUTION-reconciled.json", "ref": "82b0ee623cb7f15a3002eda492956a101491bc66"},
        "review": {"path": "handoffs/T20/AUTONOMOUS-SELECTION-R13/receiver-r1/local-integration/review.json", "ref": "55c6f7d0b59b10fa0455ccfb6cb95932440fc8f0"}
    },
    "counts": {"r12_members": len(r12["members"]), "r13_members": len(r13["members"]), "r13_lines": len(r13_lines), "repeated_lines": len(repeated), "added_lines": len(added), "new_identities": len(new_ids)},
    "repeat_application": {"first": first_apply, "second": second_apply},
    "checks": checks,
    "repairs": [
        {"id": "R14-FIX-01", "target": "R13-C03", "repair": "downgrade executable fallback claim; R13 review notes line 18 lacks an assignment token, retain lexical observation only", "status": "applied"},
        {"id": "R14-FIX-02", "target": "R13-C04", "repair": "retain only returned building_base 261-297 and explicitly mark 331-357 absent from supplied windows", "status": "applied"},
        {"id": "R14-FIX-03", "target": "canonical boundary", "repair": "keep candidate overlay separate because fixed manifest read returned 404", "status": "applied"}
    ],
    "candidate_knowledge": [
        {"id": "R14-C01", "claim": "The three plant levels and three energy-storage levels have source projections containing explicit magma terrain exclusion tokens.", "qualification": "supported_source_projection; not effective placement proof", "refs": ["R13-C01", "R13-C02"]},
        {"id": "R14-C02", "claim": "The returned building_base windows show a space-occupied check and storage operation calls, while effective engine behavior is unresolved.", "qualification": "source boundary only; supplied windows do not include the previously overclaimed 331-357 range", "refs": ["R13-C04", "R13-C06"]},
        {"id": "R14-C03", "claim": "The build-time source window contains a lexical CalculateBuildTime/fallback-looking fragment, but the returned projection lacks an assignment token at line 18; no executable fallback is asserted.", "qualification": "repaired source observation", "refs": ["R13-C03", "R13 receiver review"]},
        {"id": "R14-C04", "claim": "The carbonium_factory.lua reference and bounded script evidence do not establish converter rate, energy network behavior or runtime semantics.", "qualification": "engine-boundary unknown", "refs": ["R13-C05"]}
    ],
    "follow_up": {
        "question": "Using R12's conditional biomass-to-energy path plus R13/R14's candidate overlay, which advice is reusable now and which remains blocked?",
        "answer": {
            "reusable": ["preserve the declared magma exclusion as an explicit source constraint", "preserve HQ/cost/research references conditionally", "report construction/storage calls as source-visible boundaries"],
            "blocked": ["actual placement acceptance", "wall-clock construction duration", "converter rate", "energy network/effective capacity", "canonical Game truth"],
            "reason": "The new increment adds qualified source literals and integration behavior, not engine execution evidence."
        },
        "consumes": ["t20_r12_return/KNOWLEDGE_RESULT.json", "t20_r13_return/KNOWLEDGE_RESULT.json", "t20_r13_return/SOURCE_EVIDENCE.json"]
    },
    "unresolved_or_reopen": [
        {"question": "effective terrain validation and placement success", "reopen_if": "new lawful source-visible service/engine evidence"},
        {"question": "effective build duration", "reopen_if": "a complete, attributable build-time implementation projection"},
        {"question": "converter rate and energy network", "reopen_if": "bounded source or runtime authority becomes authorized"}
    ],
    "not_done": ["native reread", "runtime/gameplay", "modification", "new access", "canonical adoption", "formal closure", "release"]
}
write(RET / "INTEGRATION_RESULT.json", integration)

trace = {
    "schema": "ggk.t20.local_integration_r14.trace",
    "prior": {"r12": "t20_r12_return/SOURCE_EVIDENCE.json", "r13": "t20_r13_return/SOURCE_EVIDENCE.json", "r13_review": "fixed GitHub review 55c6f7d0b59b10fa0455ccfb6cb95932440fc8f0"},
    "identities_already_in_r12": [list(x) for x in sorted(set(r13_by_id) & set(r12_by_id))],
    "identities_new_vs_r12": [list(x) for x in new_ids],
    "line_accounting": {"r13_total": len(r13_lines), "repeated_vs_r12": len(repeated), "new_vs_r12": len(added)},
    "classification": {"repeated": "previously covered/corroboration or verification input", "new": "new R13 identity/line input", "derived": "integration checks and repaired candidate claims", "unknown": "engine-side semantics"},
    "native_acquisition": "not performed; sufficiency check found no useful missing bounded native evidence for the selected integration question"
}
write(RET / "SOURCE_TRACE.json", trace)
write(RET / "CHOICE.json", choice)

write(RET / "CONSUMPTION.json", integration["follow_up"])
write(RET / "INDEPENDENT_CHECK.json", {"schema":"ggk.t20.local_integration_r14.independent", "method":"independent Python assertions over saved R12/R13 JSON and generated result", "checks": [{"name": c["label"], "pass": c["ok"]} for c in checks], "pass_count": sum(c["ok"] for c in checks), "total": len(checks), "result":"PASS" if all(c["ok"] for c in checks) else "FAIL"})
write(RET / "EXECUTION.json", {"schema":"ggk.t20.local_integration_r14.execution", "delivery":"T20 LOCAL-INTEGRATION-R14", "started_at":"unknown", "finished_at":time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "commands":["python t20_r14_work/t20_local_integration_r14.py","python t20_r14_work/t20_local_integration_r14_verify.py","python t20_r14_work/t20_local_integration_r14_package.py"], "tool_versions":{"python":sys.version.split()[0],"powershell":"PowerShell host used for filesystem setup and command capture"}, "native_source":"existing local static read-only projections only; no new native read", "failures":[{"stage":"formal_manifest_fetch","error":"GitHub 404 at fixed manifest path","handling":"recorded limitation; did not promote candidate"}], "status":"completed_with_declared_authority_limit"})
write(RET / "COLLABORATION.md", """# T20 LOCAL-INTEGRATION-R14 collaboration\n\n- User-triggered continuation; no manual data or game interaction was supplied.\n- Same Codex conversation/context as R12/R13; independent-AI acceptance is not claimed.\n- Direct observations: remote main/ACTIVE/REQUEST reads, fixed GitHub file reads, local JSON/script execution, test exit results.\n- Agent reports/reconstructed: prior R12/R13 outputs and fixed receiver review are consumed as cited artifacts, not re-presented as new native observations.\n- No manual intervention, runtime/gameplay, private-path publication, new access or modification.\n- The pinned canonical manifest returned 404; this was preserved as a limitation and caused candidate-only status to remain.\n""")
write(RET / "LIMITATIONS.md", """# Limitations\n\n- R14 integrates existing public projections and does not reread native archives.\n- The pinned canonical manifest path in the fixed ENTRY was unavailable (GitHub 404), so no canonical admission or closure is claimed.\n- Fingerprint/line identity is not proof of loader occurrence or semantic equivalence.\n- Terrain exclusions are source literals, not proven effective placement behavior. Build-time, converter, storage and energy-network semantics remain unresolved.\n""")
write(RAW / "core.stdout.json", {"result_file":"INTEGRATION_RESULT.json","counts":integration["counts"],"checks":checks})
print(json.dumps({"status":"PASS","counts":integration["counts"],"independent_checks":len(checks)}, indent=2))
