# Limitations

- `EntityService:IsBlueprintExist` is a source predicate; exact package presence is evidence for a static candidate, not proof of effective runtime selection.
- Egg `EggDesc`, `HatchedEvent` and `RequestDestroyPattern` expose boundaries, not actual hatch timing or resulting world transition.
- `LootDesc.loot_award = enemy_generic` is not a concrete resource identity; no award table or item amount was inferred.
- `gnerot.lua` exposes a drill/drop candidate, but the returned resource identity and later item lifecycle are unknown.
- `ItemService:FlyItemToInventory` and `resource_giver.OnPickedUpItemRequest` are separate endpoints; their engine connection is unknown.
- No complete native members, restricted originals, private installation paths, runtime output or game behavior were published. G-01 and formal Task/Check closure remain unchanged.

