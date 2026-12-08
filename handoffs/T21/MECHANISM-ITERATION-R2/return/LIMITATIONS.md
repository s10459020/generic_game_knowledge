# Limitations

- `initial_amount` is a native declaration, not observed credit.
- `PlayerService:AddResourceAmount`, entity removal, `UnitsSpawnerDesc`, difficulty replacement, `HatchedEvent` and `RequestDestroyPattern` are source-visible boundaries; their engine scheduling and effects remain unresolved.
- `time_to_spawn` and `time_to_hatch` units, spawn triggers, cap semantics, recipient resolution and effective pack precedence are unknown.
- Exact-name joins are bounded static joins; they do not prove runtime identity, effective inheritance or successful spawn.
- No game launch, gameplay, Lua execution, runtime observation, private path, credential or full native member was returned.

