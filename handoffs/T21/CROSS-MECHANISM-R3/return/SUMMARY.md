# T21 CROSS-MECHANISM-R3

This return adds a bounded cross-mechanism increment. It directly reads 12 spawner definitions, 5 egg/variant paths, 5 unit death/drop base definitions, 7 support scripts, and a held-out steel resource item.

The strongest supported result is a qualified static chain: exact spawner target and difficulty predicates; egg declaration and HatchedEvent boundary; unit LootDesc and base/wreck death boundaries; gnerot resource-drop calls; loot-collector FlyItemToInventory; and resource_giver PlayerService credit. The source does not resolve the enemy_generic award table, effective item production, engine event routing, time units, cap semantics or final world state.

Independent verification passed 31 direct declaration/identity checks and 7 script-marker checks.

