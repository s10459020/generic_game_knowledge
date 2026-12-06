# ARC-06 R04-STATIC report

## 身分與邊界

- Task / 交付：ARC-06 / R04-STATIC
- 協作版本：GGK-COLLAB-20261205-R2；DC-R2 + 全案零人工執行限制
- 遠端 main 預檢：`ba8cbeb7fd6930cfe135f1a15dec52804637330e`
- AGENTS.md blob：`5b334eb509861003af4e239d667e00e76f833b93`
- ACTIVE.md blob：`5d794e314da12702658568bb736e664498907175`
- 固定 REQUEST：`456e1e414819ed7bb806bf77a55ec151e70b5998`，blob `6ef5ff0274ea37ab7ed8d269e981ee2fbd632fbf`
- 固定 REVIEW：`912231cb768b484c4eb6d6060a9cd83d35c18ce0`，blob `14f06085ab3e87e08b34f6804a2cbf1020e8c083`
- 工作分支：`handoff/arc-06`
- 工作起始 commit：`456e1e414819ed7bb806bf77a55ec151e70b5998`
- 唯一寫入範圍：`handoffs/ARC-06/return/R04-STATIC/`

本回傳只提供可公開的最小證據；未寫入 GGK 本體、AGENTS、ACTIVE、REQUEST、REVIEW、main 或歷史回傳。未啟動遊戲、未更新/修改安裝、存檔或設定。實際人工作業次數為 0；核可啟動另計。

## 實際環境與可重跑方法

以唯讀 PowerShell、System.IO.Compression.ZipFile、Get-FileHash 直接從合法本機安裝讀取；未安裝工具、未擴權。命令以公開佔位符表示：

```powershell
$steam='STEAM_ROOT'
$game='GAME_ROOT'
Get-FileHash -Algorithm SHA256 "$game\packs\valid_package_list.txt"
Get-FileHash -Algorithm SHA256 "$steam\steamapps\appmanifest_780310.acf"
[IO.Compression.ZipFile]::OpenRead("$game\packs\04_win_data.zip").GetEntry('scripts/research/research_tree.rt')
[IO.Compression.ZipFile]::OpenRead("$game\packs\00_win_data.zip").GetEntry('entities/buildings/energy/plant_biomass_powerplant.ent')
[IO.Compression.ZipFile]::OpenRead("$game\packs\00_win_data.zip").GetEntry('entities/buildings/resources/carbonium_factory.ent')
[IO.Compression.ZipFile]::OpenRead("$game\packs\03_win_data.zip").GetEntry('entities/buildings/resources/carbonium_factory.ent')
```

實際預檢確認 AppID `780310`、BuildID `22623738`；manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`；valid package list SHA-256 `c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d`。四個 ZIP entry 均 found=true；完整定位、大小、entry SHA-256 與命令見 EVIDENCE.json。

## O1–O7 判定

- O1：**PARTIAL/PASS（靜態身分）**。兩目標的相對原件定位、同名變體、build 版本及模式基礎已直接查得；完整 runtime 載入有效性未宣稱。
- O2：**PASS（原件參照）**。`basic_energy_production` 在 research_tree 第 2687 行，require `buildings_handling` 第 2678–2683 行，award `plant_biomass_powerplant` 第 2716–2720 行；`basic_structures` 第 2760 行，require 第 2749–2756 行，award `carbonium_factory` 第 2813–2817 行。
- O3：**PARTIAL**。plant default 成本直接見 carbonium 100、steel 20；carbonium factory default 直接見 carbonium 50。未列 Steel 不推為零，載入後是否有其他覆蓋仍未知。
- O4：**PASS（方向/數值，速率未證）**。plant 輸入 biomass_plant 1、輸出 energy 100、storage max 100；carbonium factory 輸入 energy 20 + carbon_vein 1、輸出 carbonium 1。原生 reset interval/priority 被記錄，但未將值宣稱為每秒速率。
- O5：**PARTIAL**。headquarters、building_time 10 及 carbon_vein resource_requirement 已直接讀取；建造/放置/施工/運作各階段與礦脈條件實際作用時機未由 runtime 證明。
- O6：**PARTIAL/PASS（差異描述）**。00/03 同名 carbonium factory entry 分別 9056/9102 bytes、SHA 不同，但本次比較欄位的 require、building_time、carbonium、resource_requirement、converter 值一致；完整 loader precedence 仍未知。
- O7：**CONDITIONAL ONLY**。在已觀測的 cost/requirement/award 前提成立且 HQ、研究、施工情境有效時，G01 的材料帳本通過；不把它升格為完整合法 runtime Guide。

## Guide / case 結果

G01：輸入 HQ 已存在、兩研究已完成、兩目標未建、C=150、S=20、biomass_plant=1、carbon_vein=1。靜態條件式帳本為 plant 接受後 C=50/S=0，再以 carbonium 50 建造 factory 後 C=0/S=0；energy 及 carbon_vein 的必要關係均保留。研究與放置/施工/終態的 runtime 合法性仍 UNKNOWN。

G02：C=149/S=20 時 plant 接受後 C=49/S=0；按已直接讀得的 carbonium 50 成本，第二步材料不足，拒絕預期成立。這是指定切片內的條件式反例，不宣稱全域無解。

G03：carbon_vein=0 時，factory 的直接原件仍要求 resource_requirement `carbon_vein` 且 converter input value=1；因作用階段尚未由 runtime 證明，結論保留為 **UNKNOWN（施工或運作拒絕階段未定）**，不人工補判。

U01：reset_interval 0.5、priority 4/9 及 converter value 不是已證每秒速率；完整載入規則、覆蓋優先序、實際建造/運作時機與 Guide 終態均未宣稱。

## Checklist / 下游對照

- L01：**PARTIAL**。指定原件、版本、相對定位、直接命令、entry 大小與 SHA-256、上下文行號已保留；非全量原件清冊重跑。
- L02：**PARTIAL**。W01/W02、G01–G03、U01 具體輸入與靜態預期已保留；無實際 runtime Guide。
- L03：**PARTIAL**。獨立程式直接取件、行號上下文及獨立算術均完成；未知作用階段與 loader precedence 仍影響完整真值。
- INT-02-D05：沿用 REVIEW 的 DESIGN-ONLY bounded partial；本回傳補強原件直接查證與可重跑定位，不宣稱結案。
- INT-03-D02 / INT-04-D03：未放行，未執行。
- 停止條件：必要靜態範圍已取證；剩餘未知會影響完整 runtime Guide，因此依文件停止額外探索並如實保留 UNKNOWN/PARTIAL。未重跑舊合成實驗、未開發解析器/loader/共用核心/新框架。

正式驗收與 Library 保存由研究端依固定 REVIEW/Checklist 判定；本回傳是實際局部證據，不是自評結案。
