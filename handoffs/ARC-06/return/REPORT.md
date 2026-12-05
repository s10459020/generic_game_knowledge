# ARC-06 公開取證回報（補缺 R1）

- delivery_id: ARC-06-R01
- 執行日期：2026-12-05（Asia/Taipei）
- 協作版本：GGK-COLLAB-20261205-R1
- 預檢 main commit：3602fd4bf0bfeda12fda7225d9d61f0f6968f871
- main AGENTS.md blob：5313979113c92cc915ca785a2c0e262e2b3d97b2
- main handoffs/ACTIVE.md blob：05a10ba2d9b2cd1c472544ec5a652ee827ea02ea
- 工作起始交付分支 commit：c01bc83085da19987a6f1f0fe495cb76ac100e24
- 固定 REQUEST commit：f8eda47674c1ebcad3d4be50d445257d9bdcab0e
- 固定 REVIEW commit：cad2d7011b0aa610a9f482041f52baa9afad76ab
- 遊戲：The Riftbreaker，Steam AppID 780310，BuildID 22623738
- 本輪未啟動遊戲、未修改安裝資料；公開交付不含遊戲原件、私人絕對路徑、答案或隔離答案指紋。

## 本次補缺

依 REVIEW.md 補上：

1. 可重跑的實際唯讀探針 `readonly_probe.ps1`。
2. 不含原件內容的安全觀測輸出 `OBSERVATION.json`。
3. 每個目標的容器枚舉／結構內參照解析矩陣。
4. 有界義務集合、納入／排除、適用模式未知標記，以及具體 Guide 起點、終點、材料與必要前提。
5. SOURCE_REGISTER 將同名後續封裝記為「未確認有效覆蓋候選」，不再宣稱有效 override。

## L01｜原件、來源及實際取得：補缺後仍為部分

實際執行的探針逐一：

- 讀取 manifest 並輸出 AppID、名稱、install dir、BuildID、SizeOnDisk。
- 讀取有效封裝索引並計算 SHA-256。
- 以 ZIP read-only stream 枚舉並讀取 13 個選定 entry。
- 對每個 entry 計算大小與 SHA-256；未輸出 entry 內容。
- 以研究樹的 `ResearchAward.blueprint`／`ResearchNodeRequirement` 與 entity 的 `BuildingDesc`／`upgrade`／`require`／`ResourceConverterDesc`／`ResourceStorageDesc` 做結構內參照核對。

逐例結果見 `OBSERVATION.json` 的 `entries` 與 `resolution_matrix`；本輪選定 entry 均為 found/read 成功。三組同邏輯路徑的雙封裝差異仍只代表內容差異，沒有 runtime loader 優先序證據，因此適用版本保持未知。沒有合法第二獨立來源，未把同根 ZIP 視為獨立來源。

## L02｜代表樣本、有界覆蓋及隔離素材：補缺後仍為部分

已固定一個有限、可重跑的義務集合，而非把 13 個 entry 當全遊戲分母：

- 研究關係：`basic_structures`、`basic_energy_production`，及其參照的基礎建築。
- 資源／能源對象：碳工廠、鋼工廠、植物生質能發電、能源儲存。
- 升級關係：碳／鋼工廠 Lv2/Lv3，能源儲存 Lv2；其餘未在本輪登錄者不宣稱已覆蓋。
- 每項義務要求身分、研究參照、建造成本欄位、輸入／輸出或容量欄位、升級鏈、必要前提及未知欄位標記。
- 研究模式、DLC 載入情境、runtime 覆蓋優先序未由靜態取證單獨證實，均標為未知／限制。
- Guide 正例、缺研究／缺資源／缺礦脈負例，以及錯誤 entry／未決來源例已固定在 `CASE_INPUTS.md`；公開檔不含答案。

L02 的隔離樣本仍未建立，因 L03 所需私有權限條件未成立。

## L03｜獨立答案、封存及可消費輸入：未完成

目前仍沒有可證明「建構端無權讀取」的私有位置或獨立環境。不得以共用工作區、分支、hash 或口頭保證代替隔離；本輪不建立分享、不提交答案、不提交封存指紋。待使用者確認合格私有環境後，才能先固定答案與隔離樣本，再發放必要公開輸入。

## 未決與未執行

- ZIP 同名 entry 的 runtime 覆蓋優先序。
- converter value 對應的週期時間與每秒／每分鐘產能。
- 遊戲內模式、放置合法性、UI 呈現及實際運作終點。
- 全遊戲或完整 DLC 分母。
- 第二獨立來源。
- L03 私有答案封存與隔離樣本。

## 補缺交付

- `OBSERVATION.json`：安全觀測輸出。
- `readonly_probe.ps1`：只讀探針，輸出相對定位、指紋與結構核對狀態，不輸出原件內容。
- `REPORT.md`：本報告。
- `SOURCE_REGISTER.json`：來源定位與資格修訂。
- `CASE_INPUTS.md`：有界義務與公開案例。
- `RESULT.json`：本次補缺的協作版本、固定來源、Checklist 狀態與限制。
- `RERUN.md`：實際執行方式及安全輸出說明。
