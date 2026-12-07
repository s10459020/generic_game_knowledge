# MSRC-01 R1 — concentrated native pickup

Status: PASS for the authorized static evidence handoff. This is a research material return, not a gameplay or loader-semantics conclusion.

## Authority and scope

- Repository: `s10459020/generic_game_knowledge`
- Branch: `handoff/arc-06`
- Fixed delivery: `93ca96f2dfcbf2cfa1d4189a33c9734a7cbdf40e`
- Authority read before submission: `main` `AGENTS.md` blob `357a0ad25bac859422a06ffaea662ca22367a4f2`; `main` `handoffs/ACTIVE.md` blob `31c4c5232df31a751d2ea700ffd6fea749675fa0`
- Return directory: `handoffs/T03/return/MSRC-01/R1/`
- Game revision: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`

The local source was read directly from the authorized installation. No gameplay, Lua execution, modification, full extraction, or runtime observation was performed. Full native text capture remains in the local authorized location and is intentionally not submitted to the public repository.

## Native identity and configuration evidence

| Case | Archive member | Central index | Bytes | SHA-256 | Native identity | Configuration evidence |
|---|---|---:|---:|---|---|---|
| K00 | `00_win_data.zip::entities/buildings/resources/carbonium_factory.ent` | 63524 | 9056 | `d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b` | outer/object/blueprint `buildings/resources/carbonium_factory`; category `resources` | `building_time` line 23=`10`; carbonium line 26=`"50"`; `require` line 15=`"headquarters"`; script line 64=`lua/buildings/resources/carbonium_factory.lua` |
| K03 | `03_win_data.zip::entities/buildings/resources/carbonium_factory.ent` | 1079 | 9102 | `2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347` | same native identity as K00 | same listed configuration and reference locations; `ResistanceComponent` at line 138 |
| P00 | `00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent` | 58520 | 8169 | `a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7` | outer/object/blueprint `buildings/energy/plant_biomass_powerplant`; category `energy` | `building_time` line 24=`10`; carbonium line 27=`"100"`; steel line 28=`"20"`; `require` line 15=`"headquarters"`; script line 72 points to `lua/buildings/resources/carbonium_factory.lua` |

The complete `BuildingDesc` blocks are structurally located at lines 6–32 in all three entries. Root ranges are K00 2–414 plus shard 417–425; K03 2–417 plus shard 420–428; P00 2–382.

## K00/K03 difference

An independent `SequenceMatcher` comparison found one minimal replacement: K00 line range `[138,138]` is replaced in K03 by lines `[138,141]`:

```text
\tResistanceComponent
\t{
\t\tquicksand\t\t"0"
\t}
```

No other native content difference was reported by the independent comparison; later line numbers shift because of this insertion. The public `CAPTURE_PUBLIC.json` and `VERIFY.json` retain the bounded structural result without publishing full source text.

## Bounded reference search

Static search covered selected entries in `00_win_data.zip`, `03_win_data.zip`, and `04_win_data.zip`, targeting the requested names/paths, research tree, and relevant text candidates. The independent projection records 71 name hits, 7 exact script hits, 60 direct consumer hits, 3 candidate-search count records, and 1 unresolved limitation. The exact script hits include the two K entries, P00, other biomass/carbonium-related entities, and `lua/buildings/resources/carbonium_factory.lua`; the direct consumer projection includes `04_win_data.zip::lua/buildings/building_creator.lua`.

These are location and reference candidates only. The evidence does not establish loader selection, merge/override precedence, effective runtime value, or absent-source semantics; those remain unknown for the research side.

## Independent verification

`MSRC_CAPTURE.ps1` performed direct PowerShell/.NET `ZipArchive` acquisition and projection. `MSRC_VERIFY.py` independently reopened the archives with Python `zipfile` and independently computed identity, fixed hashes, locator checks, and the minimal diff. Result: 36/36 checks passed; wrong revision and wrong locator were rejected; effective-value interpretation was explicitly left unknown.

Submitted public artifacts:

- `CAPTURE.ps1`, `VERIFY.py`, `PUBLIC_PROJECTION.ps1`: reproducible static tooling.
- `CAPTURE_PUBLIC.json`, `VERIFY.json`: sanitized evidence projections.
- `RAW/MSRC_CAPTURE_PUBLIC.raw.json`, `RAW/MSRC_VERIFY.raw.txt`: original outputs of the public projection and independent verification commands.
- `RESULT.json`, `COLLABORATION.md`: structured result and actual collaboration/execution record.

The complete native capture and its raw output were retained locally but excluded from the public commit because the repository is public and AGENTS.md prohibits publishing complete restricted source material.
