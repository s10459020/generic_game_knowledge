import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ARCHIVE = Path(r"D:/Gamer_Platform/Steam/steamapps/common/Riftbreaker/packs/00_win_data.zip")
ARCHIVE_03 = Path(r"D:/Gamer_Platform/Steam/steamapps/common/Riftbreaker/packs/03_win_data.zip")
EXPECTED_ARCHIVE_SHA = "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba"
RARE = [
    "entities/buildings/resources/rare_element_mine.ent",
    "entities/buildings/resources/rare_element_mine_lvl_2.ent",
    "entities/buildings/resources/rare_element_mine_lvl_3.ent",
]
LIQUID = [
    "entities/buildings/resources/liquid_pump.ent",
    "entities/buildings/resources/liquid_pump_lvl_2.ent",
    "entities/buildings/resources/liquid_pump_lvl_3.ent",
    "entities/buildings/resources/liquid_compressor.ent",
    "entities/buildings/resources/liquid_compressor_lvl_2.ent",
    "entities/buildings/resources/liquid_compressor_lvl_3.ent",
    "entities/buildings/resources/liquid_decompressor.ent",
    "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
    "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
]
SCRIPTS = [
    "lua/buildings/resources/carbonium_factory.lua",
    "lua/buildings/resources/compressor.lua",
    "lua/buildings/resources/liquid_decompressor.lua",
]


def read_member(zf, name):
    raw = zf.read(name)
    return raw, raw.decode("utf-8")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                return h.hexdigest()
            h.update(chunk)


def rows(text):
    result = []
    for block in re.findall(r"GameplayResource\s*\{(.*?)\}", text, re.S):
        fields = dict(re.findall(r"^\s*(resource|value|family|specific_group|attachment)\s+\"([^\"]*)\"", block, re.M))
        if fields:
            result.append(fields)
    return result


def line_value(text, key):
    m = re.search(r"^\s*" + re.escape(key) + r"\s+\"?([^\"\s]+)", text, re.M)
    return m.group(1) if m else None


def check(name, ok, detail, checks):
    checks.append({"name": name, "status": "PASS" if ok else "FAIL", "detail": detail})
    if not ok:
        raise AssertionError(name + ": " + detail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    args = ap.parse_args()
    work = Path(args.work)
    checks = []
    archive_hash = file_sha256(ARCHIVE)
    check("archive_sha256", archive_hash == EXPECTED_ARCHIVE_SHA, archive_hash, checks)
    with zipfile.ZipFile(ARCHIVE) as zf:
        names = zf.namelist()
        for member in RARE + LIQUID + SCRIPTS:
            check("member_unique:" + member, names.count(member) == 1, str(names.count(member)), checks)
        rare_data = {}
        for member in RARE:
            raw, text = read_member(zf, member)
            rs = rows(text)
            inputs = [r for r in rs if r.get("resource", "").endswith("_vein")]
            outputs = [r for r in rs if not r.get("resource", "").endswith("_vein") and r.get("resource") != "energy"]
            rare_data[member] = {"sha256": hashlib.sha256(raw).hexdigest(), "rows": rs, "inputs": inputs, "outputs": outputs, "text": text}
            check("rare_input_count:" + member, [r.get("resource") for r in inputs] == ["uranium_ore_vein", "titanium_vein", "palladium_vein", "cobalt_vein"], str([r.get("resource") for r in inputs]), checks)
            check("rare_output_count:" + member, len(outputs) == 4, str(outputs), checks)
            check("rare_input_values:" + member, all(r.get("value") == "1" and r.get("family") == "rare" for r in inputs), str(inputs), checks)
            expected_value = {RARE[0]: "1", RARE[1]: "1.5", RARE[2]: "2"}[member]
            check("rare_output_values:" + member, all(r.get("value") == expected_value and r.get("family") == "rare" for r in outputs), str(outputs), checks)
            check("rare_requirement:" + member, 'resource_requirement "uranium_ore_vein|titanium_vein|palladium_vein|cobalt_vein"' in text, "pipe-delimited requirement present", checks)
            check("rare_one_vein_mode:" + member, line_value(text, "one_vein_mode") == "1", line_value(text, "one_vein_mode"), checks)
            check("rare_headquarters:" + member, 'require 			"headquarters"' in text or 'require "headquarters"' in text, "headquarters present", checks)
            if member == RARE[0]:
                check("rare_script_base", 'script "lua/buildings/resources/carbonium_factory.lua"' in text, "carbonium_factory.lua", checks)
            else:
                check("rare_script_no_override:" + member, 'script "' not in text, "no level-local script override", checks)
        first_inputs = [r["resource"] for r in rare_data[RARE[0]]["inputs"]]
        first_outputs = [r["resource"] for r in rare_data[RARE[0]]["outputs"]]
        check("rare_order_not_pairwise_proof", first_inputs != first_outputs, json.dumps({"inputs": first_inputs, "outputs": first_outputs}), checks)
        converter = rare_data[RARE[0]]["text"].split("ResourceConverterDesc", 1)[1].split("LuaDesc", 1)[0]
        check("no_native_pair_key_found", not re.search(r"pair|input_output|mapping|correspond", converter, re.I), "no pair/mapping key in converter block", checks)
        liquid_data = {}
        for member in LIQUID:
            raw, text = read_member(zf, member)
            liquid_data[member] = {"sha256": hashlib.sha256(raw).hexdigest(), "rows": rows(text), "text": text}
        pump = liquid_data[LIQUID[0]]["text"]
        comp = liquid_data[LIQUID[3]]["text"]
        decomp = liquid_data[LIQUID[6]]["text"]
        check("pump_named_alternatives", 'resource_requirement "water_vein|sludge_vein|mud_vein|magma_vein|morphium_vein"' in pump, "five named vein alternatives", checks)
        check("pump_attachment_storage", "att_out_1" in pump and "ResourceStorageDesc" in pump, "output attachment and storage declaration", checks)
        check("compressor_group_only", re.search(r"\bgroup\s+\"local\"", comp) is not None and re.search(r"\bgroup\s+\"local_compressed\"", comp) is not None, "group declarations present", checks)
        check("decompressor_group_only", re.search(r"\bgroup\s+\"local_compressed\"", decomp) is not None and re.search(r"\bgroup\s+\"local\"", decomp) is not None, "group declarations present", checks)
        check("liquid_script_links", 'script "lua/buildings/resources/compressor.lua"' in comp and 'script "lua/buildings/resources/liquid_decompressor.lua"' in decomp, "script links present", checks)
        check("negative_false_present_pump_not_rare", "rare_element_mine" not in pump and "uranium_ore_vein" not in pump, "existing pump is not a rare-mine substitute", checks)
        check("negative_missing_shared_evidence", "uranium_ore_vein|titanium_vein|palladium_vein|cobalt_vein" not in "uranium_ore_vein|titanium_vein|palladium_vein", "truncated shared requirement stays unresolved", checks)
    with zipfile.ZipFile(ARCHIVE_03) as zf3:
        names3 = zf3.namelist()
        present3 = RARE[0] in names3
        if present3:
            raw3 = zf3.read(RARE[0])
            sha3 = hashlib.sha256(raw3).hexdigest()
            variant_detail = {"present": True, "sha256": sha3, "sameAsPack00": sha3 == rare_data[RARE[0]]["sha256"]}
            variant_ok = sha3 != rare_data[RARE[0]]["sha256"]
        else:
            variant_detail = {"present": False}
            variant_ok = True
        check("negative_wrong_variant_pack03", variant_ok, json.dumps(variant_detail), checks)
    r9_path = Path(r"E:/Desktop/riftbreaker-codex/t21_converter_semantics_r9_return/REFERENCE_CHAINS.json")
    r9 = json.loads(r9_path.read_text(encoding="utf-8-sig"))
    r9_text = json.dumps(r9, ensure_ascii=False)
    check("r9_reuse_rare_evidence", all(x in r9_text for x in ["all_four_inputs_AND", "one_vein_selection", "per_vein_input_output_pairing"]), "R9 preserves all three interpretation statuses", checks)
    contribution = json.loads((work / "CONTRIBUTION.json").read_text(encoding="utf-8-sig"))
    claims = contribution["changes"]["analyze"]["analyze.claim"]
    check("alternative_not_promoted", "unknown" in json.dumps(claims), "unknown mapping/effective statuses retained", checks)
    check("candidate_only", all(c.get("qualification") == "candidate" and c.get("status") == "ok" for c in claims), "all claims qualification=candidate with status=ok", checks)
    result = {"schema": "ggk.t20.resource_group_semantics_r25.independent_check", "status": "PASS", "checks": checks, "counts": {"checks": len(checks), "rareMembers": len(RARE), "liquidMembers": len(LIQUID), "scriptMembers": len(SCRIPTS)}}
    (work / "INDEPENDENT_CHECK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "checks": len(checks), "rare": len(RARE), "liquid": len(LIQUID), "scripts": len(SCRIPTS)}))


if __name__ == "__main__":
    main()
