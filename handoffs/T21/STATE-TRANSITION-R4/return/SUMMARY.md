# T21 STATE-TRANSITION-R4 summary

The fixed three research candidates were read from the authorized local snapshot and tied to bounded research-tree context. Shielding has two source-visible paths: research activation via `lua/research/shielding.lua` and item initialization via `lua/items/misc/shielding.lua`; both enumerate entities, delegate to `EnvironmentService:SetResistance`, and register three event handlers. The source projection supports that sequence only. The engine/world effect remains unknown.

`alien_research` has a concrete node with building-exists and add-item scripts plus laboratory/scanner awards. The building-limit family has five entity declarations and twelve preserved research-tree award occurrences, but no visible state-changing Lua consumer in this bounded scope. Independent second-read verification passed 26/26.

