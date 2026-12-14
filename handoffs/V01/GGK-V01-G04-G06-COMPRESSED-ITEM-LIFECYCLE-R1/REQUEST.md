# GGK-V01-G04-G06-COMPRESSED-ITEM-LIFECYCLE-R1

- **Delivery ID:** `GGK-V01-G04-G06-COMPRESSED-ITEM-LIFECYCLE-R1`
- **Status at publication:** `READY_NOT_STARTED`
- **Authorization:** User instruction on 2026-12-14: continue G04/G06 and identify the actual `compressed_resource` Item Blueprint and its acquisition path.
- **Game scope:** Riftbreaker AppID `780310`, BuildID `22623738`.
- **Return location:** `handoffs/V01/GGK-V01-G04-G06-COMPRESSED-ITEM-LIFECYCLE-R1/return/`
- **Execution mode:** Read-only, static inspection of already authorized local game assets. No runtime/gameplay, binary inspection, game modification, internet game-source substitution, or broad disk search.

## Objective

Identify, with source-denominated evidence:

1. Whether an actual Item Blueprint exists for the Decompressor's accepted `compressed_resource` item type.
2. Its exact archive/member/occurrence identity, hash, Blueprint name, `InventoryItemDesc` contract, resource component fields, inheritance and item references.
3. The static creation/acquisition/grant/transfer/equip path that makes that item available to `liquid_decompressor` MOD_1.
4. The relation between Compressor's `local` → `local_compressed` resource conversion, the item entity, and Decompressor's item-equip event.
5. Whether `BuildingService:ReplaceProductionByCompressedItem` is implemented in available script/native assets or remains an opaque engine API.

This is a bounded source-acquisition delivery for the current G04/G06 research. It does not create or alter formal Goal, Task, Check, Target, Version, Review, R10 PRIMARY, or V01 ACTIVE state.

## Existing evidence to reuse (do not repeat)

### R9 — Converter semantics

- Fixed source: `handoffs/T21/CONVERTER-SEMANTICS-R9/return/SOURCE_SHARDS.json`, commit `3d75016e9f69444d3cfe2d86b67af3b3c1b6126b`, blob `9a7e7f6788c9133d802e9fc21d1e88492920016e`.
- The 18-member set includes the three Decompressor native definitions, Compressor definitions, `compressor.lua`, `liquid_decompressor.lua`, `logic_if_resource_is_compressed.lua`, and `compress_resource.lua`.
- Three Decompressor levels explicitly declare `MOD_1.allow_types="compressed_resource"`.
- Pack00 `liquid_decompressor.lua` has windows for `ItemEquippedEvent`, `UnequipItemRequest`, `Refresh()`, `GetResourceAmount(self.item)`, and `_compressed` suffix removal.
- R9's 18-member scope contains no compressed-resource Item Blueprint.

### R25 — Resource group semantics

- Fixed source: `handoffs/T20/RESOURCE-GROUP-SEMANTICS-R25/return/SOURCE_EXTRACT.json`, commit `3d75016e9f69444d3cfe2d86b67af3b3c1b6126b`, blob `a6f1178561f1f1e32e066ab3104b83308ed726b2`.
- Reuse the exact Compressor and Decompressor source windows and hashes. Do not repeat the five already acquired liquid Resource/Volume native definitions.
- Pack00 `liquid_decompressor.lua` SHA-256: `30c4862f3091481684b66915b51cbe653b14f8e92285056dd72b19f86c4ae1fd`.
- Pack00 `compressor.lua` SHA-256: `2bbb88c9f9055c7c562051e14db9b4211f73ab54f42655d62061ea2e03f4b0d5`.

### R28/R29 — Existing item and graph locators

- R28 fixed source: `handoffs/T20/NATIVE-ACCESS-RECOVERY-R28/return/R28_NATIVE_RECOVERY.json`, commit `118b60e2533f459449b645ab20fd0315ac56d7b3`, blob `c0bffeb8448385ff1c4272cd8e6b0651f0b2dc55`.
- R29 source map blob: `0ce9b16c0b0e9456a19eda2a665bc7213020e9ec`; R29 transport explicitly records `raw_originals_absent`. Its structural projections are not source bodies.
- Reuse the existing exact identities for:
  - `entities/items/loot/resources/specimen_base.ent` (pack00, 1,610 bytes, SHA-256 `956cfa0efc636e8799996d1545246681b5fb6fab3555b0df4426acb44a78eeae`);
  - `entities/items/loot/resources/specimens.ent`;
  - `lua/graph/entity/entity_add_and_equip_item.lua` (pack00, 985 bytes, SHA-256 `88cc0a6bad741a8b1149b2cab89634ed933c18e8e33ad54b8c97a554b76c2fb8`);
  - `lua/graph/logic/logic_wait_on_item_equiped.lua`;
  - pack00/01/03 `liquid_decompressor.lua` variants.
- The existing `SR-ITEM-ACQUIRE-R27` windows concern `energy_armor`, not compressed resources. Do not reuse them as evidence for this item.
- Existing R29 `SR19` includes `entity_add_and_equip_item.lua`, `logic_wait_on_item_equiped.lua`, and defensive/offensive equipment item definitions, but no proven caller relation or compressed-resource Item Blueprint.

### Historical item projection boundary

- Existing `ITEMS_UPGRADES_01/02` projections: 796 rows, 107 unique member paths, five families (consumables 133, resources 353, skills 166, upgrades 76, weapon mods 68), archive rows pack00 547 / pack01 1 / pack02 53 / pack03 195.
- No `compressed_resource` or `compress` literal appears in those 796 selected normalized rows.
- This is a historical selected projection, not a complete archive-wide `entities/items/**/*.ent` denominator. It also does not preserve the original `InventoryItemDesc` component token. Do not claim global absence from it.

## Required work

### 1. Verify the authorized source binding

Use the existing authorized Steam/game installation binding for AppID 780310 / BuildID 22623738, if it is genuinely available in the Codex environment. Read only ordinary existing installation metadata needed to confirm the pinned build and data archives. Do not perform a broad disk search, create a new installation, or ask the user to copy large files.

If the authorized source is unavailable, report the exact unavailable binding/operation and stop native acquisition. Do not claim the game files are globally absent.

### 2. Establish the bounded item-definition denominator

Across every applicable data archive in the pinned installation:

- Enumerate all member occurrences under `entities/items/**/*.ent`.
- Report per-archive occurrence counts, unique member paths, duplicate/variant occurrences, bytes and hashes.
- Include every applicable pack; do not silently omit pack04 or assume that the historical 00/01/02/03 projection is exhaustive.
- Search the complete bodies of this bounded item-Blueprint set for:
  - `compressed_resource`, `compress`, `_compressed`;
  - `InventoryItemDesc`, `TypeDesc`, `base_blueprint`, `item_bp`;
  - resource amount/type components and explicit item identity references.
- Return exact source-line windows for every candidate hit and a denominator-backed no-match result where appropriate.

Also inspect only the already identified Decompressor/Compressor native members and any additional `.ent` member directly referenced by the discovered code. Do not expand to an unrestricted all-archive scan.

### 3. Trace item creation and acquisition

Use the exact discovered item Blueprint, if any, to trace its static creation and acquisition path:

- Identify explicit item creation, spawn, grant, drop, inventory insertion, pickup, transfer, and equip callsites.
- Read the full bounded bodies of the already identified `entity_add_and_equip_item.lua` and `logic_wait_on_item_equiped.lua`.
- Extract the actual graph node identity/registration contract from the helper, then search the bounded `.logic` asset denominator for callers of that exact node identity. Report denominator, hits, and source windows; do not infer callers from file names.
- Search relevant Lua source directories for exact item-creation/equip references, recording their directory/member denominators and archive variants.
- Keep loot acquisition, player resource credit, and inventory-item acquisition as separate mechanisms unless direct source edges connect them.

### 4. Close the Decompressor bridge

- Search the authorized local source for the definition and all references of `BuildingService:ReplaceProductionByCompressedItem`.
- If it is only an engine/native API call with no accessible implementation, explicitly mark that boundary as opaque; do not invent its internal semantics.
- Compare pack00/01/03 `liquid_decompressor.lua` bodies and exact call presence/absence. Keep variants separate; do not infer loader selection.
- Connect the actual item identity to `MOD_1.allow_types="compressed_resource"` only when a typed source reference or explicit item contract proves the edge.

### 5. Evidence and validation

- Keep raw original game files local in the authorized environment. Do not upload or publish complete native/Lua originals, private installation paths, secrets, or restricted content.
- Return only the smallest necessary source-line projections, exact archive/member/occurrence identities, byte counts, SHA-256, method, and explicit denominator.
- Distinguish direct source observation, normalized projection, inference, and unknown.
- Independent checks must validate archive/member identity, occurrence, hashes, line ranges, denominator counts, and cross-reference joins.
- Preserve actual failures/retries/repairs; do not erase failed attempts.

## Exclusions and stop conditions

- No full archive scan; no runtime/gameplay or executable inspection; no binary inspection; no game modification; no internet or external game-lore substitution.
- Do not repeat R1 Liquid Resource Resolution, the five completed liquid Resource/Volume native-definition acquisitions, or already returned R9/R25 windows.
- Do not treat Specimen, biomass items, energy armor, defensive/offensive equipment, or the generic resource-giver path as compressed-resource evidence without a direct source link.
- If no matching Item Blueprint exists in the complete bounded item-definition denominator, report the exact complete denominator and no-match evidence. Then determine only whether an accessible static generator/API explains item creation; otherwise leave the creation mechanism UNKNOWN.
- If source access is unavailable or an engine boundary is opaque, return the precise unresolved edge. Do not fabricate a complete lifecycle.

## Return artifacts

Publish a compact candidate return under the fixed return location:

1. `INDEX.json` — delivery/run/attempt identity, archive/build anchors, stage statuses, return file hashes, and exact continuation point.
2. `COMPRESSED_ITEM_LIFECYCLE.json` — item candidates, source denominator, item Blueprint contract, creation/acquisition/equip edges, Decompressor bridge, pack variants, and unresolved boundaries.
3. `INDEPENDENT_CHECK.json` — independently reproducible identity, count, hash, window, and join checks.
4. `READBACK.json` — verify the fixed return files and INDEX references after publication.

Keep the result candidate-only. No automatic Check closure, canonical Game admission, or formal project-state change.
