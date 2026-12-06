# ARC-06｜CH3-E02 定向原生規則取得

狀態：2026-12-06 使用者已核可正式交付，依 main ACTIVE R19 生效，須由使用者於執行端明確啟動。協作版本 GGK-COLLAB-20261205-R2；指定分支 handoff/arc-06；唯一可寫回傳範圍 handoffs/ARC-06/return/CH3-E02/。研究基準 Architecture RECORD v40。依 DC-R2、零人工限制、CH2/CH3 研究；沿用 ARC-06，不新增 Task。既有 E01 固定回傳 23d987be59b14c98b1920a2a53a10c50f9a1c83c、REVIEW 80ff50fa548d1eb98c7d563b3607b77a99ae84e6、ACTIVE R18 7eec455a341bcc066f786ed6f48b27187e801049（blob bc984b009a62af8066b7ada058e8a026bb2a375b）仍停止。本次固定 REQUEST 與 ACTIVE R19 僅授權下列定向取證操作，不恢復歷史交付。執行端不需假定能讀取 Library。

## 0. 先決條件：合法證據通路
- 核對實際遊戲版本及四核心 entry 的既有定位/指紋記錄，僅必要時驗證來源快照，不重取建築或研究樹正文。歷史 BuildID 22623738 不當作當前已驗事實。
- 先查適用授權條款及實際保存、轉存、研究端存取的權限。若無確定公開授權，原文及受限衍生內容不進 public repo；私有存放亦不自動等於合法轉存。前次截取未證公開授權，不重新散布。僅使用既有具授權的位置，不建 repo、不擴權、不要求人工搬運。
- 若合法本機唯讀可行但無 Chat 可讀通路，仍可保存合法操作及可公開的定位/能力/缺口；不得把它當作規則已證。若連取得權限也未確定，停止相關操作。合法可公開的條款來源與版本、範圍及判斷依據另記。

## 1. 首選來源與實際操作
從 E01 SEARCH_RESULTS/DIFF 已知定位開始，非重新掃描全部遊戲：
- A：packs/00_win_data.zip :: lua/buildings/resources/carbonium_factory.lua（歷史回報 1662 bytes、SHA256 194c7d3150661c22064e56e4fe0891731f656a68e0635638472e6f8612376787）。
- B：packs/00_win_data.zip :: logic/objectives/build_carbonium_factory.logic（歷史回報 11069 bytes、SHA256 3845dcb1fa35e5aed6a4539ebc7adb6b2fd16743e739a698e245e27191db0fba）。
使用現有 PowerShell/.NET ZIP 或 Python zipfile 以唯讀方式開啟明確 entry，核對所有同名候選（先枚舉 00/03/04 內對應 entry；其他適用封包僅依已知索引及具體引用追加）。記實際 raw bytes 指紋、編碼、整數行號、結構邊界與實際讀取結果。取得 A/B 的合法完整必要區塊（若可合法完整取得則保留完整小檔），包括函式/事件/條件/動作、呼叫與依賴、父區塊；不僅擷取命中行。既有字面零命中不證無作用；不假定 A/B 是建造規則使用端，目標檔也可能只描述教學任務。

## 2. Q1–Q3 定向搜尋（只取得，不解釋遊戲語意）
| Q | 取得目標 | 起始名稱/候選搜尋詞（非已證 API） | 必要上下文 |
|---|---|---|---|
| Q1 成本配置 | 成本名稱選擇、預設/覆蓋、資源檢查/扣除 | costs, BuildingCostInfo, building_cost, building_time, default；A/B 實際出現的呼叫名稱 | 宣告及引用、分支、引數/回傳、父區塊、消耗相關動作 |
| Q2 合法位置 | 地形排除、占地/空間、資源需求與能源/HQ 條件 | exclude_terrain_types, resource_requirement, carbon_vein, headquarters；實際發現的 placement/terrain/resource 類名稱 | 判定所在階段、呼叫上下文、位置/對象參數、接受/拒絕相關分支 |
| Q3 施工與完成 | 建造請求、接受、施工狀態、完成、取消/失敗及運作分界 | building_time；A/B 的實際事件/動作/狀態名稱，探索 build/construct/finish 等候選詞 | 起終事件及條件、消耗時點、狀態/效果、後續呼叫與引用 |
先讀 A/B，從其中實際存在的名稱、引用與呼叫追蹤第一跳；第二跳只在能直接補 Q1–Q3 時取得。優先明確目標，不將推測詞當 API 或將字面命中當語意證據。若沒有實際引用可追，僅在已知三封包中做限定 .lua/.logic/.bindings/.cfg/.xml/.txt/.rt 的字面搜尋（單 entry ≤2 MiB；候選數量過多先返回清冊，不任意擴張）。這是本次候選成本上限，不是全域規則。記實際掃描數、命中/未命中、跳過、不可讀、範圍及停止原因；不重做 E01 已有建築截取或廣域統計。若必要規則只存在不可合法存取的引擎層，保留缺口；不反編譯、啟動或觀察遊戲。

## 3. 交付及核對
沿用既有 handoffs 機制；唯一回傳目錄 handoffs/ARC-06/return/CH3-E02/（handoff/arc-06）。INDEX/RESULT 或等效記錄：固定來源、快照、Q 對應、原生定位、內容範圍、原件與截取各自 SHA256、編碼、合法性依據及 Chat 可讀性；每個來源的完整必要結構、實際命令/可重跑腳本、精確工具版本、退出碼、stdout/stderr、原始引用和候選目標（可公開部分）。遮蔽須明示，不把原文 hash 當截取 hash；行號必須正整數且在實際範圍內。路徑存在不等於語意解析。無法回傳完整必要上下文時標記 PARTIAL/BLOCKED，而非補寫摘要。開始與交付前依 AGENTS 實際 fetch 核對 main、兩分支 AGENTS、ACTIVE R19、固定 REQUEST/REVIEW、工作起始 commit、遠端 head、工作區與授權；保存實際版本、逐項操作結果、零人工作業及限制。僅於上述回傳範圍普通 fast-forward push，推送後讀回；不得改 main、AGENTS、ACTIVE、REQUEST、REVIEW、歷史成果或 GGK 本體。

## 4. 停止
完成 A/B 檢查及有界追蹤，或可辨識的合法/工具/來源限制出現，即停止並交回實際材料與缺口。不得要求 Codex 回答 Steel 是否零、地形是否合法或 Guide 是否可建；Chat 根據回傳自行判定。不得執行人工取件、搬運、推導、遊玩、行為觀測、遊戲更新、GGK 開發或新工具工程。允許小型唯讀操作腳本。既有 ARC-06 L01–03 PARTIAL、D05 DESIGN-ONLY、INT02-L02 未完成、INT03-D02/INT04-D03 未放行不變。