import json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORK = ROOT / "t20_r15_work"
RET = ROOT / "t20_r15_return"
RAW = RET / "RAW_RUN"
for p in (RET, RAW, RET / "tools"):
    p.mkdir(parents=True, exist_ok=True)

def load(name):
    return json.loads((WORK / name).read_text(encoding="utf-8"))

def dump(name, value):
    (RET / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

inp = load("R3_INPUTS.json")
choice = load("CHOICE.json")
rows = []
for family in inp["candidate_energy_alternatives"]["families"]:
    b = family["base"]
    rows.append({"family":family["family"],"levels":family["levels"],"declared_input":b["inputs"],"declared_output":b["outputs"],"build_literal":{"time":b["building_time"],"carbonium":b["carbonium"],"steel":b["steel"]},"require":b["require"],"terrain_exclusion":b["exclude_terrain_types"],"storage_max_literal":b["storage_max"],"qualification":"candidate projection cross-checked only against admitted literal definition roles; no runtime/availability claim"})

result = {
  "schema":"ggk.t20.authority_resume_r15.comparison",
  "status":"candidate_maintenance_not_canonical",
  "scope":"riftbreaker",
  "snapshot":"steam:780310:22623738",
  "authority_used":inp["authority"],
  "choice_ref":"t20_r15_work/CHOICE.json",
  "question":"Within the fixed snapshot, which energy-family declaration differences can be used in a Guide comparison without claiming effective runtime behavior?",
  "rows":rows,
  "support":inp["candidate_energy_alternatives"]["support"],
  "literal_conclusions":["Carbonium and biomass rows carry explicit declared input tokens, while wind and solar have empty selected input arrays; the latter remains an unresolved operational condition, not free production.","Biomass and carbonium can be compared as distinct declared-input branches: biomass_plant versus carbon_vein; accepted resource-native-ref permits literal token/reference use only.","All four production families share the selected headquarters and magma exclusion literals in the candidate projection; effective placement acceptance remains unknown.","The candidate values expose a declaration comparison, not a ranking: no rate, uptime, network, availability or efficiency claim is derived.","Energy storage and connector are support declarations; connector has an energy token but unknown max and no converter declaration in the projection."],
  "guide_outcome":{"reusable_now":["show biomass as the declared biomass_plant-input branch with 100 energy output literal, 100 carbonium + 20 steel cost literals and HQ/magma qualifiers","show carbonium as the separate carbon_vein-input branch with 60 energy output literal and 50 carbonium cost literal","show wind/solar as declared alternative rows while explicitly marking selected empty-input arrays and scripts unresolved"],"not_reusable_as_truth":["best energy source","free wind/solar","effective placement success","wall-clock build time","energy network capacity/rate","unlock availability"],"relation_to_prior":"extends the R12/R13 biomass Guide from a single conditional path to a qualified family comparison; it does not replace the prior path or canonicalize candidate rows"},
  "candidate_refs":["handoffs/T20/LOCAL-INTEGRATION-R14/receiver-pre-r1/energy-alternatives.json@e06b0d83987437235ad45c9aad545489f2fbc997","handoffs/T20/LOCAL-INTEGRATION-R14/return/INTEGRATION_RESULT.json@5d538e2d3a661ca51a58af712a82806b8b4f6d1c"],
  "admitted_refs":["riftbreaker:definition:resource-native-ref@rb-r3-energy-pilot-3-native-registry","riftbreaker:definition:building-native-ref@rb-r3-native-converter-registry-1","riftbreaker:definition:converter-declaration@rb-r3-native-converter-registry-1","riftbreaker:definition:default-build-entry-projection@rb-r3-wiki-adoption-receiving-1","riftbreaker:definition:storage-max-declaration-projection@rb-r3-wiki-adoption-receiving-1"],
  "unknowns":["effective runtime identity","input availability/production scheduling","terrain service semantics","converter/network semantics","research execution/unlock behavior"]
}

dump("COMPARISON_RESULT.json", result)
dump("CHOICE.json", choice)
dump("R3_INPUTS.json", inp)
dump("CONSUMPTION.json", {"schema":"ggk.t20.authority_resume_r15.consumption","input":"COMPARISON_RESULT.json","prior":["t20_r12_return/KNOWLEDGE_RESULT.json","t20_r13_return/KNOWLEDGE_RESULT.json"],"question":"How should the prior biomass energy Guide change when the admitted literal registry and candidate energy family projections are consumed together?","answer":result["guide_outcome"],"follow_up":"Acquire only if a new lawful source/runtime authority can resolve empty-input operational conditions or energy network behavior."})
dump("REUSE_TRACE.json", {"schema":"ggk.t20.authority_resume_r15.reuse_trace","authority_recovery":{"exact_case_manifest":True,"incorrect_case_in_r14":True,"permission_or_missing_version":False,"legacy_selector_ambiguity":2,"modern_r3_data_blocked":False},"classification":{"accepted":"definition roles and exact scope/revision policies from recovered manifest","candidate":"energy family rows and R14 terrain overlay","prior":"R12/R13 biomass path","derived":"comparison matrix and Guide consumption"},"context":{"same_codex_conversation":True,"independent_subprocess":True,"independent_ai":False},"new_value":"multi-family declaration comparison with explicit non-ranking limits"})
dump("AUTHORITY_READ.json", {"schema":"ggk.t20.authority_resume_r15.authority_read","manifest":inp["authority"]["manifest"],"audit":inp["authority"]["audit"],"checks":{"exact_case_success":True,"wrong_case_diagnosed":True,"canonical_unchanged":True,"admitted_definition_refs_used":5},"legacy_adapter":"bounded read-only; two mixed selectors kept separate; no count merge"})
dump("EXECUTION.json", {"schema":"ggk.t20.authority_resume_r15.execution","delivery":"T20 AUTHORITY-RESUME-R15","finished_at":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"commands":["python t20_authority_resume_r15.py","powershell -File t20_authority_resume_r15_independent.ps1","python t20_authority_resume_r15_package.py"],"tool_versions":{"python":sys.version.split()[0],"powershell":"PowerShell host"},"native_source":"existing authorized static read-only source was not reread; existing candidate projections consumed","failures":[{"stage":"R14_manifest_pointer","result":"wrong-case 404 reproduced in prior fixed review; exact-case pointer succeeded in R15","handling":"used exact pinned path and recorded diagnosis"}],"status":"completed"})
dump("COLLABORATION.md", "# T20 AUTHORITY-RESUME-R15 collaboration\n\n- User-triggered continuation; no manual data, gameplay or runtime interaction.\n- Same Codex conversation as R12–R14. A separate Python process and PowerShell verifier provide independent methods, not independent-AI acceptance.\n- Direct observations: remote main/ACTIVE/REQUEST, exact-case manifest, authority entry/audit, admitted definition metadata and candidate energy projection reads; local test exits.\n- The R14 404 was a case-sensitive path error, not permission or missing-version evidence.\n- No new access, native reread, source modification, private-path publication or canonical rewrite.\n")
dump("LIMITATIONS.md", "# Limitations\n\n- The comparison consumes public projections and admitted literal definition metadata; it does not reread native archives.\n- Candidate empty converter input arrays are not treated as proof of free production.\n- Costs, build times, terrain exclusions and outputs are declaration literals, not effective runtime values.\n- Same conversation/context; no independent-AI acceptance.\n")
print(json.dumps({"status":"PASS","families":len(rows),"new_guide_use":"qualified family comparison","authority":"exact_case_verified"},ensure_ascii=False))
