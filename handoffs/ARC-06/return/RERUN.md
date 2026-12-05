# ARC-06 唯讀重跑說明（補缺 R1）

固定來源：main commit `3602fd4bf0bfeda12fda7225d9d61f0f6968f871`、AGENTS blob `5313979113c92cc915ca785a2c0e262e2b3d97b2`、ACTIVE blob `05a10ba2d9b2cd1c472544ec5a652ee827ea02ea`、REQUEST `f8eda47674c1ebcad3d4be50d445257d9bdcab0e`、REVIEW `cad2d7011b0aa610a9f482041f52baa9afad76ab`。

## 執行

探針檔：`readonly_probe.ps1`

在使用者本機以實際根目錄執行：

```powershell
pwsh -File readonly_probe.ps1 -SteamRoot "<STEAM_ROOT>" -GameRoot "<GAME_ROOT>" > OBSERVATION.json
```

本輪已以等效 inline PowerShell 實際執行；輸出只保留 manifest 欄位、相對定位、entry 是否找到、大小、SHA-256 與安全結構狀態，不輸出原件內容或私人絕對路徑。提交的 `OBSERVATION.json` 是該次觀測的安全摘要。

## 核對方式

- 容器枚舉：ZIP `OpenRead` → `GetEntry` → stream read。
- 結構內參照：研究樹 `ResearchAward.blueprint`／`ResearchNodeRequirement`；entity `BuildingDesc`／`upgrade`／`require`／`ResourceConverterDesc`／`ResourceStorageDesc`。
- 每個目標都在 `SOURCE_REGISTER.json` 與 `OBSERVATION.json` 有相對定位和讀取狀態。
- 同名不同容器只記錄候選差異，不推論 runtime 載入優先序。
- converter 欄位沒有週期時，不換算每秒／每分鐘產能。

## 安全界線

不啟動遊戲、不更新、不修改封包／存檔／設定，不提交完整原件、原件內容、私人路徑、帳戶資料、答案封存或可洩漏答案的腳本／日誌／指紋。
