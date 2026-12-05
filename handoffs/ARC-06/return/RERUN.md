# ARC-06 唯讀重跑說明

本說明只描述方法，不要求安裝工具、不啟動遊戲、不修改遊戲資料。

## 本機別名

- `STEAM_ROOT)：使用者本機 Steam 根目錄。
- `GAME_ROOT)：使用者本機 The Riftbreaker 安裝根。
- 本輪實例以 Steam manifest 的 `installdir` 解析到 `GAME_ROOT`；公開交付不記錄私人絕對路徑。

## 觀測命令形態

PowerShell 唯讀命令形態：

```powershell
Get-Content -LiteralPath "$STEAM_ROOT/steamapps/appmanifest_780310.acf" -Raw
Get-FileHash -LiteralPath "$STEAM_ROOT/steamapps/appmanifest_780310.acf" -Algorithm SHA256
Get-Content -LiteralPath "$GAME_ROOT/packs/valid_package_list.txt" -Raw
Get-ChildItem -LiteralPath "$GAME_ROOT/packs" -Recurse -File -Filter "*.zip"
```

ZIP entry 讀取使用 .NET `System.IO.Compression.ZipFile` 的 read-only `OpenRead`、`Entries`、`GetEntry`、stream read；不解壓覆蓋遊戲目錄。對每個選定 entry 計算 SHA-256，並搜尋：

- `scripts/research/research_tree.rt`
- `entities/buildings/resources/*.ent`
- `entities/buildings/energy/*.ent`

## 核對規則

- 先核對 AppID、名稱、BuildID、`installdir` 與有效封裝清單。
- 再以容器枚舉確認 entry 存在。
- 最後讀取文本結構，核對 `ResearchAward.blueprint`、`ResearchNodeRequirement`、`BuildingDesc`、`upgrade`、`require`、`building_cost`、`ResourceConverterDesc` 與 `ResourceStorageDesc`。
- 同名不同容器不得自動合併或視為獨立來源；需另有 runtime 載入證據才可裁決覆蓋優先序。
- 週期欄位未觀測時，不從 converter value 推算每秒／每分鐘產能。

## 禁止

不要啟動遊戲、Steam 更新、解鎖工具、修改封包／存檔／設定，或把原始封包、完整 entry 內容、私人路徑與答案封存提交至公開 repo。
