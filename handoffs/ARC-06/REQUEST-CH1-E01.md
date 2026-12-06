# ARC-06｜CH1-E01 原生資料取得

2026-12-06 使用者已核可正式交付。依 main ACTIVE R17 生效，仍須使用者在執行端明確啟動。GGK-COLLAB-20261205-R2、DC-R2、零人工執行限制。分支 handoff/arc-06；唯一可寫回傳範圍 handoffs/ARC-06/return/CH1-E01/。固定前次 REVIEW：096b45c95325f8625dc1b6bd200bf9fa983278db，blob 506873a944dbf7f15157d839ef9be742ef4cc6aa。R04 停止及既有真值裁決保留；本次僅授權新定向取證，不恢復 R04 推演。研究端 CH1 已保存於 Architecture RECORD v37；本文件自包含，執行端不需假定能讀 Library。

## 目的
Chat 主導理解、未知發掘、機制推演與補證規劃；Codex 作為工程執行端，僅探索檔案、讀取、截取、搜尋、差異及參照追蹤、合法保存。提供原生結構及上下文，不要求最終語意、真值推演、完整 Guide、GGK 實作或新工具開發。重用既有定位與指紋，不重複摘要。

## 1. 前置
依 AGENTS 實際 fetch、核對 main AGENTS/ACTIVE、固定 REQUEST/REVIEW、工作分支/head、未提交變更、授權。核對實際 AppID 780310、BuildID（歷史 22623738）、原件定位及適用快照；版本不符不得混用。禁止遊戲啟動、遊玩、行為觀測（含自動遊玩）、更新或修改原件/設定/存檔。禁止人工取件、搬運、推導、驗算及查證。使用已具授權唯讀工具；不得新增權限、分享或 repo。

**資料安全優先**：現有 repo 是 public，所有 branch 均公開。遵守 AGENTS 不提交遊戲原件、未確認可公開衍生內容、私人路徑或秘密；完整原件可在合法本機位置唯讀研究/保存（不得假定可轉存或上傳）；只有已確認合法且符合 AGENTS 的最小原生上下文/觀測可公開回傳。私有位置不等於轉存授權或 Chat 可讀。無合法共同途徑則保留於已授權位置，公開索引僅記安全相對定位、可核對範圍、實際限制及缺口；不要求人工搬運、不擅設分享、不以摘要或 hash 冒充完整原件。

## 2. 原生建築定義
唯讀取得三筆 entry：
- packs/00_win_data.zip :: entities/buildings/energy/plant_biomass_powerplant.ent
- packs/00_win_data.zip :: entities/buildings/resources/carbonium_factory.ent
- packs/03_win_data.zip :: entities/buildings/resources/carbonium_factory.ent

優先保留合法完整原生文字及結構，若完整不可合法回傳則提供允許回傳的必要完整區塊。保留原生名稱、原值、順序、重複項目、父子關係、相鄰上下文、參照、區塊邊界及省略/遮蔽位置；不可自行選除看似無關欄位。原件 bytes 與截取內容指紋分開，記編碼、定位、範圍與未取得部分。不可公開內容不進 repo。

## 3. 研究節點
packs/04_win_data.zip :: scripts/research/research_tree.rt，取得 basic_energy_production、basic_structures、buildings_handling 的必要完整節點及父區塊、require、award、相關分組和原生引用。不只回傳命中行；不轉存整棵研究樹。

## 4. 有界規則探索
在上述原件及必要相關合法靜態腳本、配置、資源定義、參照內搜尋 BuildingDesc、building_cost、building_time、resource_requirement、ResourceConverterDesc、ResourceStorageDesc、carbon_vein、biomass_plant。優先父定義、預設值、繼承、覆蓋、建造前提/效果。記實際搜尋範圍、容器、相對路徑、命中位置/區塊、合法上下文、未搜尋及失敗；不全量探索、不中途擴張切片、不要求完整 loader。只回傳命中與候選位置，不裁定最終語意。

## 5. 差異及參照
比較兩份 carbonium_factory.ent 的完整原生差異；保存合法可回傳之具體不同區塊、位置及省略標記，不以選定欄位一致代替整體差異。追蹤明確引用之候選目標與解析結果，無法解析則保留原始引用和原因。必要追蹤限於原核可切片。

## 6. 交付
唯一回傳目錄 handoffs/ARC-06/return/CH1-E01/（handoff/arc-06）。
- INDEX.json：來源版本、原生定位、取得/覆蓋範圍、原件及輸出指紋、保存位置、引用、權限/合法性限制、可否由 Chat 直接讀取及依據。
- SOURCES：合法可公開的結構保真觀測或必要截取；不提交原件或未確認可公開內容。可用合法私有位置定位，勿假定 Chat 能讀。
- SEARCH_RESULTS：搜尋命中、上下文、範圍、未決及失敗。
- DIFF：同名候選差異及範圍。
- EXECUTION：實際命令/完整小型唯讀操作腳本、工具版本、實際 stdout/stderr/退出狀態、輸入輸出定位及指紋、失敗與未完成事項；僅公開合法部分，遮蔽明示。不得僅交等效描述。
以上為內容分類，不強制額外工具或目錄體系。含 RESULT 或等效自包含紀錄，列 Task/交付、協作版本、實際 main commit、AGENTS/ACTIVE blob、REQUEST/REVIEW commit、工作起始 commit、版本、逐項操作結果與證據、實際人工作業0（核可另計）、停止條件。提交前重核，普通 fast-forward，推送後讀回。不得改其他路徑、歷史回傳、GGK 本體、AGENTS/ACTIVE/REQUEST/REVIEW/main。

## 7. 停止
完成指定取得、探索、差異與引用及合法保存後停止；若傳輸或取得受限，記實際阻礙、已完成部分、未取得內容和可核對途徑，不再擴大。不得自行進行遊戲語意推演或 Guide、不得宣告 ARC-06 結案或下游放行。研究端後續接續理解與判定。INT-02-D05 DESIGN-ONLY、INT-02-L02 未完成、INT-03-D02/INT-04-D03 未放行維持，無新增 CP。此交付不自動執行。
