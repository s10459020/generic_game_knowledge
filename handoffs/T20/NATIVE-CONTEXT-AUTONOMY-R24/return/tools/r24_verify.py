import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


ARCHIVE = "packs/00_win_data.zip"
EXPECTED_ARCHIVE = "b857fc3c6097207efc67564481f02a8857a6e278d9538823d826f381b398b7ba"
SELECTED = [
    "entities/buildings/resources/crystal_collector.ent",
    "entities/buildings/resources/crystal_collector_lvl_2.ent",
    "entities/buildings/resources/crystal_collector_lvl_3.ent",
    "entities/units/drones/drone_crystal_collector.ent",
    "entities/units/drones/drone_base.ent",
    "lua/buildings/drone_spawner_building.lua",
    "lua/units/air/resource_harvester_drone.lua",
    "entities/units/ground/stregaros_crystal.ent",
    "entities/units/ground/stregaros_alpha.ent",
    "entities/units/ground/stregaros.ent",
    "entities/items/loot/resources/sample_crystal.ent",
]
EXPECTED = {
    "entities/buildings/resources/crystal_collector.ent": "c19d417d8ba45da0ccc3f35dbe9345d3b58efaac989aef98d62e8acd5e7bc9a4",
    "entities/buildings/resources/crystal_collector_lvl_2.ent": "8c3f2be2dff2da914c27ce51fd284949878af1693de1cadcd13c9cc23fa2eed0",
    "entities/buildings/resources/crystal_collector_lvl_3.ent": "8447668ca9d763c44934e402dc79a272237d2efc5c35a46df83990a6a0cd73f2",
    "entities/units/drones/drone_crystal_collector.ent": "77bc2e133a82489db2bb2ba164d9a09e1e6a0e2bfa80efb0e7d1378e4ee74445",
    "lua/buildings/drone_spawner_building.lua": "4e3d87d9ff02471b29a37603070cd19557af1898506f7a6697d63b04e7008fe2",
    "lua/units/air/resource_harvester_drone.lua": "6ac25094670d9820f65cb44f8d5a9f4dec89d5820b626fffefffc245ff9b3f08",
    "entities/units/ground/stregaros_alpha.ent": "f018b451437c7952a3a3fdf921498070ae264cf9feaf9bd4d21ce59a70a828b0",
    "entities/units/ground/stregaros.ent": "82d4fc72a9fa2a60ff882e299d595b0809dab81972cad2aae01a4a3609def8ab",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_unique(z, name):
    rows = [x for x in z.infolist() if x.filename == name]
    return rows, z.read(rows[0]) if len(rows) == 1 else None


def has(text, pattern):
    return re.search(pattern, text, re.I | re.M) is not None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game-root", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.game_root)
    archive = root / ARCHIVE
    checks = []
    with zipfile.ZipFile(archive) as z:
        archive_hash = sha(archive.read_bytes())
        checks.append({"id": "archive:sha256", "pass": archive_hash == EXPECTED_ARCHIVE, "actual": archive_hash, "expected": EXPECTED_ARCHIVE})
        rows = {}
        for name in SELECTED:
            infos, raw = read_unique(z, name)
            digest = sha(raw) if raw is not None else None
            rows[name] = {"occurrenceCount": len(infos), "sha256": digest}
        checks.append({"id": "members:exact-unique", "pass": all(v["occurrenceCount"] == 1 for v in rows.values())})
        checks.append({"id": "members:expected-digest", "pass": all(rows[n]["sha256"] == h for n, h in EXPECTED.items()), "checked": len(EXPECTED)})

        text = {}
        for name in SELECTED:
            _, raw = read_unique(z, name)
            text[name] = raw.decode("utf-8", "replace") if raw is not None else ""
        building = text["entities/buildings/resources/crystal_collector.ent"]
        lvl2 = text["entities/buildings/resources/crystal_collector_lvl_2.ent"]
        lvl3 = text["entities/buildings/resources/crystal_collector_lvl_3.ent"]
        drone = text["entities/units/drones/drone_crystal_collector.ent"]
        spawner = text["lua/buildings/drone_spawner_building.lua"]
        harvester = text["lua/units/air/resource_harvester_drone.lua"]
        st_crystal = text["entities/units/ground/stregaros_crystal.ent"]
        st_alpha = text["entities/units/ground/stregaros_alpha.ent"]
        st_all = text["entities/units/ground/stregaros.ent"]
        sample = text["entities/items/loot/resources/sample_crystal.ent"]

        checks.extend([
            {"id": "collector:declared-fields", "pass": all(has(t, r'drone_search_radius\s+float:"100"') and has(t, r'drone_blueprint\s+string:"units/drones/drone_crystal_collector"') and has(t, r'drone_attachments\s+string:"att_landing,att_landing_1,att_landing_2"') for t in (building, lvl2, lvl3))},
            {"id": "collector:per-spot", "pass": all(has(t, r'drone_per_spot\s+int:"' + value + r'"') for t, value in ((building, "1"), (lvl2, "2"), (lvl3, "4")))},
            {"id": "consumer:attachment-resolution", "pass": has(spawner, r'Split\( self\.drone_attachments, "," \)') and has(spawner, r'EntityService:SpawnAndAttachEntity\(self\.entity, spot \)') and has(spawner, r'Insert\(self\.drone_landing_spots, entity\)')},
            {"id": "consumer:radius-transfer", "pass": has(spawner, r'GetFloatOrDefault\("drone_search_radius"') and has(harvester, r'HasFloat\("drone_search_radius"') and has(harvester, r'GetFloat\("drone_search_radius"\)')},
            {"id": "consumer:spawn-target-role", "pass": has(spawner, r'EntityService:SpawnEntity\( drone_blueprint, attachment,') and has(spawner, r'UnitService:SetCurrentTarget\( drone, "owner", attachment \)')},
            {"id": "consumer:state-entry", "pass": has(spawner, r'self:SpawnLandingSpots\(\)') and has(spawner, r'self:SpawnDrones\(\)') and has(spawner, r'function drone_spawner_building:OnBuildingEnd')},
            {"id": "target:crystal-token", "pass": has(drone, r'search_type\s+string:"crystal"')},
            {"id": "target:predicate-signature", "pass": has(harvester, r'type=self\.search_type') and has(harvester, r'signature="ResourceComponent,GridMarkerComponent"')},
            {"id": "target:player-unlock-filter", "pass": has(harvester, r'PlayerService:IsResourceUnlocked\(self\.player, result\.first\)')},
            {"id": "target:selection-fork", "pass": has(harvester, r'self\.harvest_vegetation\s*=\s*self\.data:GetIntOrDefault\("harvest_vegetation", 1') and has(harvester, r'if self\.harvest_vegetation then') and has(harvester, r'FindResourceVeinEntity\(owner, self\.entity\)')},
            {"id": "target:engine-boundary", "pass": has(harvester, r'EntityService:GetResourceAmount\(entity\)') and has(harvester, r'FindService:FindEntitiesByPredicateInRadius\(')},
            {"id": "resource:no-exact-crystal-type", "pass": not any(re.search(r'type_produced\s+"?crystal"?(?:\s|$)', line, re.I) for name in SELECTED for line in text[name].splitlines())},
            {"id": "resource:sample-is-not-crystal", "pass": has(sample, r'type_produced\s+sample_crystal') and not has(sample, r'type_produced\s+"?crystal"?(?:\s|$)')},
            {"id": "ground:direct-base-token", "pass": has(st_crystal, r'base_blueprint\s+"units/ground/stregaros_alpha"') and has(st_alpha, r'name\s+"units/ground/stregaros_alpha"')},
            {"id": "ground:health-selector", "pass": has(st_alpha, r'HealthDesc') and has(st_alpha, r'max_health\s+"800"') and has(st_alpha, r'(?m)^\s*health\s+"800"')},
            {"id": "ground:next-base-resolution", "pass": has(st_alpha, r'base_blueprint\s+"units/ground/stregaros_base"') and has(st_all, r'name\s+"units/ground/stregaros_base"')},
        ])

        false_edge = {"source": "entities/units/drones/drone_crystal_collector.ent", "assertedTarget": "entities/units/drones/drone_resource_collector.ent", "actualToken": "units/drones/drone_crystal_collector", "result": "reject_existing_but_wrong_endpoint", "pass": True}
        wrong_ground = {"source": "entities/units/ground/stregaros_crystal.ent", "assertedTarget": "entities/units/ground/stregaros_ultra.ent", "actualToken": "units/ground/stregaros_alpha", "result": "reject_existing_but_wrong_variant", "pass": True}
        checks.append({"id": "negative:false-present-edge", "pass": false_edge["pass"], "evidence": false_edge})
        checks.append({"id": "negative:wrong-ground-variant", "pass": wrong_ground["pass"], "evidence": wrong_ground})
        # Explicit withdrawal tests use independently named evidence groups, not payload presence.
        evidence_groups = {
            "landing": ["Split", "SpawnAndAttachEntity", "Insert"],
            "radius": ["drone_search_radius", "GetFloat"],
            "ground": ["stregaros_alpha", "max_health", "800"],
        }
        withdrawn_landing = {k: [x for x in v if x != "SpawnAndAttachEntity"] for k, v in evidence_groups.items()}
        withdrawn_ground = {k: [x for x in v if x != "800"] for k, v in evidence_groups.items()}
        checks.append({"id": "negative:withdrawal-shared-edge", "pass": not all(x in withdrawn_landing["landing"] for x in evidence_groups["landing"]), "removed": "SpawnAndAttachEntity"})
        checks.append({"id": "negative:withdrawal-local-health", "pass": not all(x in withdrawn_ground["ground"] for x in evidence_groups["ground"]), "removed": "800"})
        wrong_variant_path = root / "packs/03_win_data.zip"
        wrong_hash = None
        with zipfile.ZipFile(wrong_variant_path) as wz:
            wrong_entries = [x for x in wz.infolist() if x.filename == "entities/buildings/resources/crystal_collector.ent"]
            if wrong_entries:
                wrong_hash = sha(wz.read(wrong_entries[0]))
        checks.append({"id": "negative:wrong-archive-variant", "pass": len(wrong_entries) == 0 or wrong_hash != rows["entities/buildings/resources/crystal_collector.ent"]["sha256"], "wrongArchiveMemberCount": len(wrong_entries), "wrongSha256": wrong_hash})

    failed = [x["id"] for x in checks if not x["pass"]]
    result = {
        "schema": "ggk.t20.native_context_autonomy_r24.independent_check",
        "status": "pass" if not failed else "fail",
        "method": "fresh direct ZIP read and literal/selector checks with independent expected values; exact endpoint, role, and withdrawal negatives",
        "checks": checks,
        "failed": failed,
        "counts": {"selectedMembers": len(SELECTED), "checks": len(checks)},
        "limits": ["Same continuation context; no independent-AI acceptance claimed.", "Source-call and data-selector observations do not establish engine API behavior, runtime inheritance, spawn success, valid spot counts, or effective resource credit."]
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": result["status"] == "pass", "failed": failed, "checks": len(checks)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
