import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def selected_lines(lines, groups):
    out = {}
    for label, terms in groups.items():
        hits = []
        for n, line in enumerate(lines, 1):
            low = line.lower()
            matched = [t for t in terms if t.lower() in low]
            if matched:
                hits.append({"line": n, "tokens": matched})
        out[label] = hits[:200]
    return out


def parent_markers(lines):
    terms = ["mission", "campaign", "research", "tech", "entity", "building", "function", "action", "event", "guard", "condition", "award", "unlock", "grant", "transfer", "equip"]
    rows = []
    for n, line in enumerate(lines, 1):
        low = line.lower()
        matched = [t for t in terms if t in low]
        if matched:
            rows.append({"line": n, "markers": matched})
    return rows[:160]


def read_member(root, archive, member, selector, literal=None, target_group=None):
    apath = root / archive
    with zipfile.ZipFile(apath) as z:
        infos = [x for x in z.infolist() if x.filename.replace("\\", "/") == member]
        occurrences = []
        for idx, info in enumerate(infos, 1):
            raw = z.read(info)
            lines = raw.decode("utf-8", "replace").splitlines()
            literal_lines = []
            if literal:
                literal_lines = [n for n, line in enumerate(lines, 1) if literal in line]
            groups = {
                "guards": ["require", "guard", "condition", "check", "permission", "payment", "cost", "available", "can_"],
                "award_unlock": ["award", "unlock", "grant", "research", "recipe", "upgrade"],
                "transfer_equip": ["transfer", "give", "add", "remove", "equip", "inventory", "holder", "quantity", "debit", "credit"],
                "mission_actions_arguments": ["action", "event", "function", "command", "create", "return", "enter", "exit", "argument", "args", "parameter", "state", "mission"],
            }
            occurrences.append({
                "occurrenceIndex": idx,
                "occurrenceCount": len(infos),
                "bytes": len(raw),
                "sha256": sha(raw),
                "selector": selector,
                "targetGroup": target_group,
                "lineCount": len(lines),
                "literal": literal,
                "literalLineNumbers": literal_lines,
                "selectorLineHits": selected_lines(lines, groups),
                "parentMarkers": parent_markers(lines),
                "braceCounts": {"open": sum(x.count("{") for x in lines), "close": sum(x.count("}") for x in lines)},
                "rawTextPublished": False,
            })
    return {
        "archive": archive,
        "member": member,
        "occurrenceCount": len(occurrences),
        "occurrences": occurrences,
    }


def unique_pairs(rows):
    out = []
    seen = set()
    for x in rows:
        key = (x["archive"], x["member"])
        if key not in seen:
            seen.add(key)
            out.append(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--native", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    native = json.loads(Path(args.native).read_text(encoding="utf-8"))
    item = next(x for x in native["obligations"] if x["id"] == "SR-ITEM-ACQUIRE-R27")
    mission = next(x for x in native["obligations"] if x["id"] == "SR-MISSION-ROOT-RUN03")

    item_pairs = unique_pairs([
        {"archive": x["archive"], "member": x["member"]}
        for x in item.get("literalReferenceSearch", {}).get("matches", [])
    ])
    item_windows = [
        read_member(
            root,
            x["archive"],
            x["member"],
            "literal energy_armor_advanced_item plus guard/award/unlock/transfer structural window",
            literal="energy_armor_advanced_item",
            target_group="SR-ITEM-ACQUIRE-R27",
        )
        for x in item_pairs
    ]

    mission_pairs = unique_pairs([
        {"archive": x["archive"], "member": x["member"]}
        for x in mission.get("observedMembers", [])
        if any(t in x["member"].lower() for t in ["acid_scout.mission", "metallic.campaign", "event_manager"])
    ])
    mission_windows = [
        read_member(
            root,
            x["archive"],
            x["member"],
            "named mission/campaign/event_manager structural window",
            target_group="SR-MISSION-ROOT-RUN03",
        )
        for x in mission_pairs
    ]

    leads = []
    for m in native["memberProjections"]:
        name = m["member"].lower()
        if "lua/research/requirements/" in name:
            leads.append({
                "obligation": "SR09",
                "leadType": "alternate-selector",
                "archive": m["archive"],
                "member": m["member"],
                "sha256": m["sha256"],
                "selector": "R28 current member projection path under lua/research/requirements",
                "coverage": "requirement helper lead only; bootstrap stock/mode/permission/payment/completion/input/operation not established",
                "unresolved": True,
            })
        if "scripts/research/research_tree" in name:
            leads.append({
                "obligation": "SR16",
                "leadType": "alternate-selector",
                "archive": m["archive"],
                "member": m["member"],
                "sha256": m["sha256"],
                "selector": "research-tree variant member path from existing R28 projection",
                "coverage": "variant path lead only; mode/content/loader precedence not established",
                "unresolved": True,
            })
        if "carbonium_factory" in name or "carbonium_synthesizer" in name:
            keys = [x for x in m.get("projection", {}).get("structuralKeyHits", []) if any(k in x.get("keys", []) for k in ["ResourceConverterDesc", "resource_requirement", "base_blueprint", "BuildingDesc"])]
            leads.append({
                "obligation": "SR14",
                "leadType": "alternate-selector",
                "archive": m["archive"],
                "member": m["member"],
                "sha256": m["sha256"],
                "selector": "R28 current entity projection structural keys",
                "structuralKeyLocations": keys,
                "coverage": "entity converter lead only; manufacturing consumer/replenish/use rules not established",
                "unresolved": True,
            })

    item_match_by_key = {
        (x["archive"], x["member"]): x
        for x in item.get("literalReferenceSearch", {}).get("matches", [])
    }
    for x in item_pairs:
        if "scripts/research/research_tree" in x["member"].lower():
            ref = item_match_by_key[(x["archive"], x["member"])]
            leads.append({
                "obligation": "SR16",
                "leadType": "alternate-selector",
                "archive": x["archive"],
                "member": x["member"],
                "sha256": ref["sha256"],
                "selector": "research-tree variant member path from fixed R28 item-reference projection",
                "coverage": "variant path lead only; mode/content/loader precedence not established",
                "unresolved": True,
            })

    out = {
        "schema": "ggk.r29.targeted-native-windows",
        "status": "candidate",
        "source": {
            "appId": native["source"]["appId"],
            "buildId": native["source"]["buildId"],
            "archiveHashes": [{"archive": x["archive"], "sha256": x["sha256"]} for x in native["source"]["archives"]],
            "method": "exact current members from R28 projection; no broad archive reread",
        },
        "itemAcquisition": {
            "obligation": "SR-ITEM-ACQUIRE-R27",
            "expectedMember": "entities/items/upgrades/energy_armor.ent",
            "memberWindowCount": len(item_windows),
            "windows": item_windows,
            "referenceCount": sum(len(x["occurrences"]) for x in item_windows),
            "boundaries": [
                "Named parents and guard/award/unlock/transfer key locations are source-visible only.",
                "No acquisition, holder, quantity, debit/credit or equip applicability is asserted.",
            ],
        },
        "missionRoot": {
            "obligation": "SR-MISSION-ROOT-RUN03",
            "namedTargets": ["acid_scout.mission", "metallic.campaign", "event_manager", "event_manager/v2"],
            "memberWindowCount": len(mission_windows),
            "windows": mission_windows,
            "boundaries": [
                "Guard/action/argument key locations are recorded without mission completion inference.",
                "No runtime event order or gameplay result is asserted.",
            ],
        },
        "alternateLeads": {
            "leads": leads,
            "leadCounts": {
                "SR09": sum(x["obligation"] == "SR09" for x in leads),
                "SR16": sum(x["obligation"] == "SR16" for x in leads),
                "SR14": sum(x["obligation"] == "SR14" for x in leads),
            },
            "searchPolicy": "No repeat of the failed equivalent name search; leads are reused from fixed R28 projection selectors.",
        },
        "limits": [
            "No raw native lines or private local paths are published.",
            "No runtime, binary, gameplay, external guide or semantic finalization.",
        ],
    }
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "itemWindows": len(item_windows),
        "itemReferenceOccurrences": out["itemAcquisition"]["referenceCount"],
        "missionWindows": len(mission_windows),
        "leadCounts": out["alternateLeads"]["leadCounts"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
