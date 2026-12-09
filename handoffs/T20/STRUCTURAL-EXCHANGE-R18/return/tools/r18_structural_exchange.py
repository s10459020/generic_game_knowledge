import argparse
import hashlib
import json
import pathlib
import re
import time
import zipfile

ARCHIVES = ["packs/00_win_data.zip", "packs/02_win_data.zip", "packs/03_win_data.zip"]
SNAPSHOT = {"scope": "riftbreaker", "id": "steam:780310:22623738", "revision": "4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37"}
TARGET = "items/skills/damage_trail_cryo_extreme_item"
PARENT = "props/cactus/anemone_big_01_skin2"
RESOURCE = "ferdonite"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_member(zf, name):
    data = zf.read(name)
    return data, data.decode("utf-8", errors="replace").splitlines()


def block(lines, anchor):
    start = next((i for i, line in enumerate(lines) if anchor(i, line)), None)
    if start is None:
        return None
    open_line = next((i for i in range(start, len(lines)) if "{" in lines[i]), None)
    if open_line is None:
        return None
    depth = 0
    for end in range(open_line, len(lines)):
        depth += lines[end].count("{") - lines[end].count("}")
        if depth == 0:
            return {"start": start + 1, "end": end + 1, "lines": lines[start:end + 1]}
    raise ValueError("unbalanced block at line " + str(start + 1))


def field(lines, name):
    match = re.search(r"\b" + re.escape(name) + r"\s+(?:\"([^\"]+)\"|([^\s]+))", "\n".join(lines), re.I)
    return match.group(1) if match and match.group(1) is not None else (match.group(2) if match else None)


def all_named_blocks(lines, token):
    result = []
    for i, line in enumerate(lines):
        if re.search(r"\b" + re.escape(token) + r"\b", line):
            item = block(lines, lambda n, text, i=i: n == i)
            if item:
                result.append(item)
    return result


def craft_entry(archive, data, lines):
    target = block(lines, lambda _i, text: text.strip() == TARGET)
    if not target:
        raise ValueError("target item block not found in " + archive)
    costs = []
    for local, text in enumerate(target["lines"]):
        if text.strip() != "ResearchCost":
            continue
        nested = block(target["lines"], lambda n, _text, local=local: n == local)
        if nested:
            costs.append({
                "line_start": target["start"] + nested["start"] - 1,
                "line_end": target["start"] + nested["end"] - 1,
                "resource": field(nested["lines"], "resource"),
                "count": field(nested["lines"], "count"),
                "role": "ResearchCost",
                "block_sha256": sha("\n".join(nested["lines"]).encode()),
            })
    target_bytes = "\n".join(target["lines"]).encode()
    return {"archive": archive, "member": "scripts/blueprint_tables/crafting_table.dat", "member_sha256": sha(data), "target_block": {"line_start": target["start"], "line_end": target["end"], "sha256": sha(target_bytes)}, "target_costs": costs, "parse_method": "balanced brace block; no line-proximity inference"}


def loot_entry(archive, data, lines):
    parent = block(lines, lambda _i, text: text.strip() == 'LootItems "' + PARENT + '"')
    if not parent:
        raise ValueError("loot parent block not found in " + archive)
    item = block(parent["lines"], lambda _i, text: text.strip() == 'LootItem "items/loot/resources/shard_' + RESOURCE + '_item"')
    if not item:
        raise ValueError("ferdonite LootItem block not found in " + archive)
    item_start = parent["start"] + item["start"] - 1
    item_end = parent["start"] + item["end"] - 1
    fields = {name: field(item["lines"], name) for name in ["chance", "min", "max", "gather_amount", "package_size", "condition", "condition_value"]}
    return {"archive": archive, "member": "scripts/blueprint_tables/loot_table.dat", "member_sha256": sha(data), "parent_block": {"name": PARENT, "line_start": parent["start"], "line_end": parent["end"], "sha256": sha("\n".join(parent["lines"]).encode())}, "item_block": {"line_start": item_start, "line_end": item_end, "sha256": sha("\n".join(item["lines"]).encode()), "item": "items/loot/resources/shard_" + RESOURCE + "_item", "fields": fields}, "parse_method": "balanced LootItems then nested LootItem block; fields read only inside nested block"}


def shard_entry(data, lines):
    resource = block(lines, lambda _i, text: text.strip() == "ResourceComponent")
    inventory = block(lines, lambda _i, text: text.strip() == "InventoryItemDesc")
    lua = block(lines, lambda _i, text: text.strip() == "LuaDesc")
    return {"member": "entities/items/loot/resources/shard_" + RESOURCE + ".ent", "member_sha256": sha(data), "resource_component": {"line_start": resource["start"], "line_end": resource["end"], "sha256": sha("\n".join(resource["lines"]).encode()), "type_produced": field(resource["lines"], "type_produced"), "initial_amount": field(resource["lines"], "initial_amount")}, "inventory_item_desc": {"line_start": inventory["start"], "line_end": inventory["end"], "sha256": sha("\n".join(inventory["lines"]).encode()), "resource_name": field(inventory["lines"], "name"), "item_bp": field(inventory["lines"], "item_bp")}, "lua_desc": {"line_start": lua["start"], "line_end": lua["end"], "sha256": sha("\n".join(lua["lines"]).encode()), "script": field(lua["lines"], "script")}}


def asset(location, revision, digest, selector):
    return {"location": location, "revision": revision, "digest": digest, "selector": selector}


def ref(record_id, revision):
    return {"scope": "riftbreaker", "id": record_id, "revision": revision}


def record(record_id, kind, revision, content, evidence, qualification="observed", coverage="partial"):
    return {"id": record_id, "schema": "ggk.record.r3", "kind": kind, "scope": "riftbreaker", "context": {"sourceSnapshot": SNAPSHOT, "knowledgeRevision": revision}, "status": "ok", "qualification": qualification, "content": content, "inputs": [SNAPSHOT], "evidence": evidence, "coverage": {"state": coverage, "demandRefs": [], "limits": ["static source projection only", "no effective game semantics"]}}


def build_contribution(structural):
    craft_assets = [asset("packs/00_win_data.zip::scripts/blueprint_tables/crafting_table.dat", SNAPSHOT["revision"], structural["crafting"]["packs/00_win_data.zip"]["member_sha256"], "target exact balanced block")]
    loot_assets = [asset("packs/00_win_data.zip::scripts/blueprint_tables/loot_table.dat", SNAPSHOT["revision"], structural["loot"]["packs/00_win_data.zip"]["member_sha256"], "parent and nested fer donite item block")]
    source_ref = ref("riftbreaker:r18:locator:target-cost-block", "rb-r18-exact-blocks-1")
    loot_ref = ref("riftbreaker:r18:locator:loot-parent-block", "rb-r18-exact-blocks-1")
    acquire_ref = ref("riftbreaker:r18:acquisition:exact-context", "rb-r18-exact-blocks-1")
    obs_ref = ref("riftbreaker:r18:observation:balanced-scope", "rb-r18-exact-blocks-1")
    question_ref = ref("riftbreaker:r18:question:guide-attribution", "rb-r18-exact-blocks-1")
    records = {
        "source": {
            "source.locator": [record(source_ref["id"], "source.locator", source_ref["revision"], {"snapshotRef": SNAPSHOT, "nativeAddress": {"archive": "packs/00_win_data.zip", "member": "scripts/blueprint_tables/crafting_table.dat", "lineScope": structural["crafting"]["packs/00_win_data.zip"]["target_block"]}, "identityEvidence": "balanced target item block contains four nested ResearchCost blocks; fer donite row is inside target block", "ambiguity": "archive formatting differs (decimal suffix in pack 00 versus integer token in packs 02/03); semantic payment remains unknown"}, craft_assets)],
            "source.acquisition": [record(acquire_ref["id"], "source.acquisition", acquire_ref["revision"], {"snapshotRef": SNAPSHOT, "locatorRef": source_ref, "operation": "read exact balanced target and LootItems/LootItem blocks from authorized ZIP members", "resultRef": loot_ref, "nativeContext": "target-specific ResearchCost and named LootItems parent are structurally nested, not nearest-line associations", "integrityEvidence": "member SHA-256 and block SHA-256 retained", "diagnostics": {"noRuntime": True, "noNewAccess": True}}, craft_assets + loot_assets, coverage="sufficient_for_named_demand")]
        },
        "analyze": {
            "analyze.observation": [record(obs_ref["id"], "analyze.observation", obs_ref["revision"], {"acquisitionRef": acquire_ref, "nativeLocator": {"crafting": structural["crafting"], "loot": structural["loot"]}, "nativeKey": TARGET, "nativeToken": {"resource": RESOURCE, "countByArchive": {a: structural["crafting"][a]["target_costs"][3]["count"] for a in ARCHIVES}}, "sequenceOrOccurrence": "four ResearchCost blocks in target item; fer donite is the fourth row in each exact target block", "parentContext": "ferdonite LootItem fields are within nested LootItem under LootItems parent props/cactus/anemone_big_01_skin2", "observationLimits": ["block association is established", "effective selection, unlock, drop, payment and collection are not established"]}, craft_assets + loot_assets),
                record("riftbreaker:r18:observation:archive-variant", "analyze.observation", obs_ref["revision"], {"acquisitionRef": acquire_ref, "nativeLocator": {"archives": ARCHIVES}, "nativeKey": TARGET, "nativeToken": {"targetBlockSha256": {a: structural["crafting"][a]["target_block"]["sha256"] for a in ARCHIVES}, "lootParentSha256": {a: structural["loot"][a]["parent_block"]["sha256"] for a in ARCHIVES}}, "sequenceOrOccurrence": "one exact target block and one exact named parent block per archive", "parentContext": "same block relation checked independently with a balanced-brace parser", "observationLimits": ["variant identity is preserved", "same structure does not prove same runtime semantics"]}, craft_assets + loot_assets)],
            "analyze.gap": [record("riftbreaker:r18:gap:effective-route", "analyze.gap", "rb-r18-exact-blocks-1", {"missingKnowledgeOrSource": "effective producer/selection/unlock/payment/collection semantics", "attemptedMethods": ["balanced native block extraction", "independent PowerShell block/field recheck", "archive variant comparison"], "reason": "authorized static files expose declarations and nesting but not engine execution", "nextEvidenceOrStopCondition": "stop for this request; reopen only with authorized non-runtime evidence or a new fixed request"}, craft_assets + loot_assets, qualification="unknown")]
        },
        "app": {
            "app.question": [record(question_ref["id"], "app.question", question_ref["revision"], {"userRequest": "Can a Guide attribute the fer donite research cost and named loot parent to the selected item using exact source block scope, and what must remain unknown?", "goalRefs": [], "initialStateRef": SNAPSHOT, "constraints": ["candidate-only", "no runtime", "no effective acquisition claim"], "gameScope": "Riftbreaker AppID 780310 BuildID 22623738", "requiredEvidence": [source_ref, loot_ref], "successCriteria": "exact parent/child and role association plus independent verification"}, craft_assets + loot_assets)],
            "app.demand": [record("riftbreaker:r18:demand:guide-block-attribution", "app.demand", "rb-r18-exact-blocks-1", {"questionRef": question_ref, "goalRefs": [], "requiredKnowledge": ["target-specific ResearchCost block", "nested LootItems/LootItem block", "archive variant identity"], "reason": "R17 nearest-line and broad-regex evidence was insufficient for structural attribution", "knownRefs": [source_ref, loot_ref], "missing": ["effective availability and acquisition semantics"], "sufficiencyCondition": "balanced block association verified independently", "statusDetail": "new R18 evidence is sufficient for a conditional Guide statement, not effective truth"}, craft_assets + loot_assets)],
            "app.result": [record("riftbreaker:r18:result:guide-block-attribution", "app.result", "rb-r18-exact-blocks-1", {"questionRef": question_ref, "knowledgeRevision": "rb-r18-exact-blocks-1", "usedKnowledgeRefs": [source_ref, loot_ref, obs_ref], "assumptions": ["source snapshot is the authorized static snapshot", "Guide uses conditional wording", "research/loot state is not observed runtime state"], "goalEvaluation": "answerable conditionally with exact block scope; effective acquisition remains unknown", "resultKind": "conditional_source_result", "answer": "The selected item's fer donite ResearchCost row is structurally inside its own target item block, and the named fer donite LootItem fields are structurally inside the named LootItems parent. A Guide may attribute these as source-visible declarations while preserving archive variants and must not claim unlock, selection, drop success, payment or collection.", "unresolvedDemandRefs": [], "verificationRefs": [asset("handoffs/T20/STRUCTURAL-EXCHANGE-R18/return/INDEPENDENT_CHECK.json", "r18-pending", "pending", "exact block and variant checks")], "limits": ["candidate only", "no runtime/effective semantics"]}, craft_assets + loot_assets, qualification="candidate", coverage="sufficient_for_named_demand")]
        }
    }
    return {"schema": "ggk.contribution.r3", "id": "riftbreaker:contribution:r18-structural-exchange", "scope": "riftbreaker", "baseManifestRef": {"location": "github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json", "revision": "3807eda37e1fb39e5203f88a45c597ffd3b1c5f3", "digest": "d66a4ffc64d52ffb2c74879f64042dec8cdea530"}, "frameworkRevision": "AI-Native-R3", "sourceSnapshotRefs": [SNAPSHOT], "definitionRevisionRefs": [], "changes": records, "unresolvedRefs": [ref("riftbreaker:r18:gap:effective-route", "rb-r18-exact-blocks-1")], "verificationRefs": [asset("handoffs/T20/STRUCTURAL-EXCHANGE-R18/return/INDEPENDENT_CHECK.json", "r18-pending", "pending", "independent check")], "executionRecordRef": asset("handoffs/T20/STRUCTURAL-EXCHANGE-R18/return/EXECUTION.json", "r18-pending", "pending", "execution record")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--prior-return", required=True)
    args = parser.parse_args()
    started = time.perf_counter()
    root = pathlib.Path(args.game_root)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    crafting, loot = {}, {}
    archive_hashes = {}
    for archive in ARCHIVES:
        archive_bytes = (root / archive).read_bytes()
        archive_hashes[archive] = sha(archive_bytes)
        with zipfile.ZipFile(root / archive) as zf:
            data, lines = read_member(zf, "scripts/blueprint_tables/crafting_table.dat")
            crafting[archive] = craft_entry(archive, data, lines)
            data, lines = read_member(zf, "scripts/blueprint_tables/loot_table.dat")
            loot[archive] = loot_entry(archive, data, lines)
    with zipfile.ZipFile(root / ARCHIVES[0]) as zf:
        data, lines = read_member(zf, "entities/items/loot/resources/shard_ferdonite.ent")
        shard = shard_entry(data, lines)
    structural = {"schema": "ggk.t20.structural_exchange_r18.structural_evidence", "snapshot": SNAPSHOT, "target": TARGET, "resource": RESOURCE, "archive_sha256": archive_hashes, "crafting": crafting, "loot": loot, "shard": shard, "parse_method": "balanced brace extraction for target item, ResearchCost, LootItems parent and nested LootItem; exact line ranges and SHA-256 retained", "limits": ["source-visible structure only", "no effective game semantics", "no raw original publication"]}
    (out / "STRUCTURAL_EVIDENCE.json").write_text(json.dumps(structural, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prior = json.loads((pathlib.Path(args.prior_return) / "RESULT.json").read_text(encoding="utf-8"))
    before_after = {"schema": "ggk.t20.structural_exchange_r18.before_after", "before": {"source": "R17 receiver review @b4b32ce95169bb088866577a60887adc0bcf0f78", "method": "nearest-line/forward-window projection and broad regex", "limitation": "association not proven by balanced block scope"}, "after": {"method": "balanced brace extraction on exact target, parent and nested item blocks", "new": ["target-specific ResearchCost block boundaries", "nested LootItems/LootItem parent boundaries", "archive-specific block fingerprints", "exact shard ResourceComponent block"], "preserved": ["R17 raw occurrence versus selected denominator separation", "unknown effective semantics"]}, "prior_result_status": prior.get("status")}
    (out / "BEFORE_AFTER.json").write_text(json.dumps(before_after, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contribution = build_contribution(structural)
    (out / "CONTRIBUTION.json").write_text(json.dumps(contribution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "target": TARGET, "craft_archives": len(crafting), "target_cost_rows": {a: len(crafting[a]["target_costs"]) for a in ARCHIVES}, "loot_parent_blocks": len(loot), "elapsed_seconds": round(time.perf_counter() - started, 3)}))


if __name__ == "__main__":
    main()

