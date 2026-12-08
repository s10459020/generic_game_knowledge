# T21 BUILDING-UPGRADE-R6 summary

Fourteen HQ definitions across 00/02 preserve seven levels and two archive variants. Each level 1–6 declares the next HQ blueprint in `BuildingDesc.upgrade`; level 7 is terminal in the selected files. `headquarters.lua` handles completion effects and level lookup, while `building_creator.lua` reacts to `evt:GetUpgrading()` with an upgrade effect/timer branch and resets the local flag at build exit. No selected Lua source proves the upgrade trigger, payment or physical blueprint replacement.

Research context preserves the five building-exists gates for HQ3–6 and the separate alien5 requirement on the research name HQ7. The alien5 node has no physical HQ7 `building_exists.lua` consumer. This is a bounded negative/unknown result, not proof that no engine-side condition exists.

Independent original-context verification passed 36/36 after one verifier-only repair; package integrity is recorded separately.

