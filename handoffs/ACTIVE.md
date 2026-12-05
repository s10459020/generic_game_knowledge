# GGK｜有效工程交付索引

協作版本：GGK-COLLAB-20261205-R2
索引修訂：2026-12-05-R07
研究基準：2026-12-05 MVP-R1
本檔僅以遠端 main 的版本為權威；是工程交付索引，不是第二份正式研究管理權威，不自動啟動或擴權。

## ARC-06｜R02 最小補缺 ACTIVE

- 使用者已核可 R02 驗收結論與固定 REVIEW 的最小補缺；本次重新啟用 ARC-06-R02（接續修訂 supplement-R1），不是新 Task 或擴大範圍。
- 唯一工作分支：handoff/arc-06；啟用前遠端 head a0aa8b6d052db0c831cb4410a9e5ac0ebae26308。固定原回傳 0ed1d54df4ea7b3c5b5b88ef25bce1b056c19cbd 保留。
- 固定 REQUEST：handoffs/ARC-06/REQUEST-R02.md @ f03b96987ae7b39cd7c21dfb5c00a645f5ec7a1d（blob bafb9b62c03b32f1ac02eef5bb50326929485568）。
- 固定研究端 REVIEW：handoffs/ARC-06/REVIEW-R02.md @ a0aa8b6d052db0c831cb4410a9e5ac0ebae26308（blob 409e74bb4431864cb172ce408c891250de60c2b5）。依本次核可及索引啟用其補缺範圍；原 REVIEW 的驗收判定不變。
- L01：實際執行可重跑的原生枚舉、manifest/index 解析與指紋、結構及參照語意追蹤；必要重複欄位比較及其失敗紀錄須由實際程式產生，不以硬編碼預期或字串出現代替。提交命令、程式與實際輸出，逐項對照可再現性；保留可用 13 筆登錄。
- L02：原核可切片內補適用義務、固定輸入/終點、逐步前後資源狀態、正反未知例及逐例預期/實際。若缺必要 runtime 真值，限縮至原件支持的有界案例，不能宣稱完整遊戲可達或猜測。
- L03：逐值定位合法原件及原生欄位，交付可核對的獨立原件查證方法及實際可重跑斷言/逐步驗算、輸出與限制；獨立預期不得由被測程式輸出生成。原件或公開資格不足則留缺，不以自測 PASS 代替研究端驗收。無須第二來源、秘密封存、遊戲啟動或擴大切片。
- 唯一允許寫入：handoff/arc-06 的 handoffs/ARC-06/return/R02/ 目錄，正常追加或更新必要檔案。RERUN.md、SOURCE_REGISTER.json 及其他現行回傳檔須實際移除私人絕對路徑，改參數/占位符；提交前檢查全部現行回傳、程式和輸出無私人路徑及受限原件。保留固定歷史 commit，不重寫歷史或改權限；歷史仍可能可見。未確認公開資格的資料留在合法私有位置。
- RESULT 記交付 ID、接續修訂、實際適用協作版本、預檢 main commit、AGENTS/ACTIVE blob、REQUEST/REVIEW commit、實際起始 commit、執行版本、逐項證據與限制。提交前重新 fetch 並核對授權及版本，普通 fast-forward push，推送後讀回；不改 main、AGENTS、ACTIVE、REQUEST、REVIEW、其他任務、遊戲或正式工程。
- R01 歷史 REQUEST f8eda47674c1ebcad3d4be50d445257d9bdcab0e、REVIEW cad2d7011b0aa610a9f482041f52baa9afad76ab、補缺回傳 eeb3d54346991ef95bcdbd4f36a08eddcdf37a30 保留。L01–L03 仍 PARTIAL，不認列結案或 Checkpoint。
- 由使用者在執行端明確啟動，實際資源、版本、合法存取及安全條件依 R2 預檢；不足則回報。不開 Issue/PR/Release、不合併；索引不自動啟動 Codex。

## ISO-PROBE｜停用，歷史交付

- 原工作分支 handoff/isolation-probe、REQUEST commit cce884e336db09f626bfcec90b31ed446a19a93f 保留，非有效交付。
- 隔離探針不再是 ARC-06 或一般驗收前置；無權限變更、無寫入、無執行授權。只有另有具體盲測或安全需要並經核可才評估恢復。
- 休眠歷史分支維持原入口版本，不可當作現行入口；如未來需要恢復，須先同步 AGENTS 並重新核可。

未啟用其他 Task，勿自行執行。遇版本／權威衝突、未授權變更或權限不足，依 AGENTS.md 回報。
