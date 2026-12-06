# ARC-06-R03-S1｜最小證據補缺

Task: ARC-06-R03-S1. 協作版本 GGK-COLLAB-20261205-R2。
唯一寫入範圍：handoffs/ARC-06/return/R03/supplement-S1/。
固定 REQUEST-S1: 00934820ab0d200e378c48adf65c44b157aba318 / blob 0a7306689b0fdaa1d1a71fcc1ef05c0d10b76c36。
固定 R03 回傳: d1d0441e71a20189621b3981bcfae118aa59c8b3。
固定 REVIEW-R03: b7e43d9803c3a7c00e62d60502f051eec2ff8fd1 / blob 64c656756600fb4c220a48ecf308786eb985124c。
Work start: 00934820ab0d200e378c48adf65c44b157aba318。

## 1. 版本追溯補證

R03 原回傳的執行紀錄寫入 main 6941c4015da11537a0c874e43e673109c5992799、AGENTS 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f、ACTIVE c51eb814fcdf61549c76aec27eb0c98cb56868ce。這些是 R03 原紀錄，保留不改；本 S1 不把新查核值回填成舊執行值。

本次 S1 由 GitHub API 重新查核：
- current main ref -> 7db638a96fbe2ff101907f70ab01a760e53b0c00
- current main tree -> AGENTS blob 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f；ACTIVE R13 blob 5a62589e70e8a20609ffffb013099b14d3bfb012
- handoff/arc-06 before S1 -> 00934820ab0d200e378c48adf65c44b157aba318
- fixed REQUEST-S1 and REVIEW-R03 were read at their stated commits

查核命令等效為：

gh api repos/s10459020/generic_game_knowledge/git/ref/heads/main
gh api repos/s10459020/generic_game_knowledge/git/trees/7db638a96fbe2ff101907f70ab01a760e53b0c00?recursive=1
gh api repos/s10459020/generic_game_knowledge/git/ref/heads/handoff/arc-06

結果與上述 ref/tree/blob 完全一致。版本差異的原因未從舊執行環境追溯；因此保留為 provenance limitation，不宣稱 R03 舊欄位可由本次查核證明。

## 2. 原件上下文補證

本次只重取 S1 必要的最小上下文，不重跑 R02、R03 全套或新增工具。PowerShell 7 直接使用 ZipFile.OpenRead、GetEntry、Stream.CopyTo 及 SHA-256；所有提交內容只含相對 entry、行號、欄位值與 hash，不含原始 bytes、私人根路徑或秘密。

### Research links

From packs/04_win_data.zip :: scripts/research/research_tree.rt:

- basic_energy_production node name line 2687; its contiguous ResearchAward block lines 2696–2719 includes buildings/energy/plant_biomass_powerplant.
- basic_structures node begins line 2745, node name line 2760, requirement buildings_handling lines 2749–2756; its award block includes buildings/resources/carbonium_factory lines 2813–2816 and buildings/resources/steel_factory lines 2825–2828.
- The line references are contextual node/award relationships, not keyword counts. Later L2/L3 award blocks are not used to infer runtime or loader precedence.

### Plant context retained from direct original read

packs/00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent, raw size 8169, SHA256 a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7. Direct context: require headquarters line 15; building_time 10 line 24; closed cost block carbonium 100 and steel 20 lines 25–29; ResourceConverterDesc lines 34–55 has biomass_plant value 1 -> energy value 100; ResourceStorageDesc lines 57–68 has energy max 100. These are direct observations; runtime placement and production cadence remain unknown.

### Carbonium 00/03 field comparison

Both candidate entries were directly read and compared field by field:

| field | packs/03 | packs/00 |
|---|---|---|
| raw size | 9102 | 9056 |
| raw SHA256 | 2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347 | d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b |
| require | headquarters | headquarters |
| building_time | 10 | 10 |
| building cost | carbonium 50 | carbonium 50 |
| resource_requirement | carbon_vein | carbon_vein |
| converter input | energy 20 + carbon_vein 1 | energy 20 + carbon_vein 1 |
| converter output | carbonium 1 | carbonium 1 |

The equal selected fields support equivalence only for this comparison. The raw bytes differ, and no precedence or phase beyond the explicit resource_requirement/converter blocks is asserted.

## 3. Status and remaining gap

S1 version trace: PARTIAL-PASS; current provenance is now directly recorded, while the historical mismatch cause remains UNKNOWN.
S1 original-context evidence: PASS for the requested research links, closed plant cost vector, carbonium field comparison, converter and resource_requirement context.
R03 remains partial; D05 is not independently released. No runtime Guide, loader precedence, or full ARC-06 closure is claimed. No game launch/update/modification occurred.
