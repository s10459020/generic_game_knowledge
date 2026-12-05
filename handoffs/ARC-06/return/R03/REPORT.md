# ARC-06-R03｜最小本機原件取證（DC-R1）

Task: ARC-06-R03. 協作版本 GGK-COLLAB-20261205-R2。
Preflight main: 6941c4015da11537a0c874e43e673109c5992799。
AGENTS blob: 60d7dc35b8b45fb5568b4525d58d06f2b8cc031f。
ACTIVE R11 blob: c51eb814fcdf61549c76aec27eb0c98cb56868ce。
REQUEST-R03: 91f64557441ae8518582826d24ca963cda9a0928 / blob a123b0240dfe42ca71f721e7dc3c6bc7c0500bcd。
Work start: 91f64557441ae8518582826d24ca963cda9a0928。
Branch: handoff/arc-06。只寫 R03；未重跑 R02、未修改歷史。

## 實際命令與環境

使用 PowerShell 7，唯讀執行下列等效命令；本報告只保留參數化定位，不提交私人路徑：

pwsh -File probe-real.ps1 -SteamRoot "<STEAM_ROOT>" -GameRoot "<GAME_ROOT>"

實際方法：Get-Content 讀 appmanifest；[IO.File]::ReadAllBytes 讀 valid_package_list.txt；System.IO.Compression.ZipFile.OpenRead / GetEntry / Stream.CopyTo 讀四個指定 entry；SHA-256 對原始 bytes 計算；另以同一原件內容做結構上下文及獨立算術。遊戲未啟動、未更新、未修改存檔或原件。

## L01｜原件定位與觀測

當次 manifest：AppID 780310、BuildID 22623738；manifest raw SHA256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37。
packs/valid_package_list.txt raw SHA256 c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d。

指定 entries 均 read success：

| relative container :: entry | bytes | raw SHA256 |
|---|---:|---|
| packs/04_win_data.zip :: scripts/research/research_tree.rt | 621785 | d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4 |
| packs/00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent | 8169 | a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7 |
| packs/03_win_data.zip :: entities/buildings/resources/carbonium_factory.ent | 9102 | 2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347 |
| packs/00_win_data.zip :: entities/buildings/resources/carbonium_factory.ent | 9056 | d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b |

Research semantics were checked by contiguous node context, not occurrence totals alone:

- basic_energy_production: node name line 2687; its ResearchAward block awards buildings/energy/plant_biomass_powerplant at lines 2696–2719.
- basic_structures: node name line 2760; its ResearchAward block awards buildings/resources/carbonium_factory at lines 2813–2816 and buildings/resources/steel_factory at lines 2825–2828. The node starts at line 2745 and has a buildings_handling requirement at lines 2749–2756.
- The same research tree contains later L2/L3 awards; no runtime precedence is inferred.

## L02｜有界案例與實際預期

W01 cost/unlock:
- Plant: require headquarters line 15; building_time 10 line 24; building cost Carbonium 100 / Steel 20 at lines 25–29.
- Carbonium factory: require headquarters line 15; building_time 10 line 23; Carbonium 50 at lines 24–27; resource_requirement carbon_vein line 31.
- W01 result: both research award links and costs are directly supported; no claim of complete in-game reachability.

W02 conversion/units:
- Plant ResourceConverterDesc lines 34–55: input biomass_plant value 1, output energy value 100; priority 9, reset_interval 0.5. ResourceStorageDesc lines 57–68 contains energy max 100.
- Carbonium ResourceConverterDesc lines 34–59: input energy value 20 and carbon_vein value 1; output carbonium value 1; priority 4. This is a converter field, not a claimed per-second rate.
- Carbonium 00/03 candidates have different raw bytes/hashes and sizes but the directly compared selected fields are equal for the scoped cost, HQ requirement, carbon-vein requirement and converter values. Runtime precedence remains unknown.

G01 guide account, static endpoint only:
- Initial: Carbonium 150, Steel 20, HQ present, both relevant research nodes complete, biomass_plant 1, carbon vein 1, no target buildings.
- Plant step: spend C100/S20; after C50/S0.
- Carbonium step: spend C50; after C0/S0.
- Endpoint is a source-supported static cost/prerequisite account, not proof of placement, construction completion, power sufficiency or production cadence.

G02: with initial Carbonium 149, after plant C49/S0, the second 50-C step fails for insufficient Carbonium. G03: with carbon vein 0, the carbonium factory has a direct resource_requirement, so the static prerequisite case fails. U01: runtime placement and production period remain unknown.

## L03｜直接原件、獨立計算與限制

The expected values above were read from the four original entries and then independently recalculated from the parsed cost fields. The arithmetic command returned PASS for 150-100-50=0 and 20-20=0; the C149 check returned after-plant C49 and step2_fails=true. No previous probe output was used as the source of truth.

D05 usefulness: this is a usable, bounded candidate for Wiki/Guide questions about unlock links, direct static costs, prerequisites, converter inputs/outputs and a two-step material ledger. It is not sufficient for runtime placement, actual construction legality in every mode, production rate, loader precedence, or a complete Guide. The package list and raw hashes are public minimal metadata; original game bytes and local roots are not published. Research-side independent acceptance remains pending.
