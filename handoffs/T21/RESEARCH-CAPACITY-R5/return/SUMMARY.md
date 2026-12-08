# T21 RESEARCH-CAPACITY-R5 summary

R4's 17 selected ResearchNodes were reparsed with block-depth roles: each node's primary `research_name` is separated from its nested `ResearchNodeRequirement` children; the previous 17 self-name candidates are no longer treated as prerequisites.

All 12 capacity award occurrences reference `lua/research/limit_increase.lua`. Independent original reads verify the database pairs: communications_hub/1 (4), ammo_storage/2 (2), traps/25 (2), laboratory/1 (4). The script requires `limit_name`, defaults `increase_amount` to 1, reports ready, and delegates to `BuildingService:IncreaseBuildingLimits`; the final engine effect remains unknown.

The four laboratory awards form a bounded source graph through alien_research_lvl1..5 and headquarters_lvl4..7. A five-node declared-count subtotal is preserved as arithmetic only. Independent verification passed 13/13 after one verifier-only repair; no gameplay or runtime was used.

