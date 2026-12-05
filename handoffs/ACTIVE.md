# GGK｜有效工程交付索引

協作版本：GGK-COLLAB-20261205-R1
索引修訂：2026-12-05-R02
本檔僅以遠端 main 的版本為權威；是研究端維護的當前交付定位及允許接續範圍，不是第二份任務管理或進度表。任務、Checklist 及正式驗收以 Library /ggk 現行定義及核可為權威。索引無自動觸發或擴權效力。

## ISO-PROBE｜現行唯一有效工程交付

- 交付 ID：ISO-PROBE-20261205-R1；ARC-06 隔離資源前置驗證，不新增正式 Task 或 Checkpoint。
- 工作分支：handoff/isolation-probe
- REQUEST：handoffs/ISOLATION-PROBE/REQUEST.md @ cce884e336db09f626bfcec90b31ed446a19a93f（blob 1f7b9da510ed90193acbd2ab870edd7885fcfc49）。
- REVIEW：尚無（null）。
- 狀態：等待使用者啟動；只進行實際環境盤點與符合條件的合成測試。無第二執行端或無合法隔離位置，據實回報，不假裝雙端測試成功。
- 唯一可寫回範圍：handoff/isolation-probe 分支 handoffs/ISOLATION-PROBE/return/，僅無敏感性觀測證據。不得改權限、帳號、正式研究、遊戲、其他分支、main 或任務；不開 Issue/PR/Release、不合併。
- 依 AGENTS.md 核對 main/AGENTS/ACTIVE、固定 REQUEST 及工作起始 commit；本次 REVIEW 為 null。

## ARC-06｜暫緩，非啟用交付

- 交付 ID：ARC-06-R01；原分支 handoff/arc-06 保留。
- REQUEST：f8eda47674c1ebcad3d4be50d445257d9bdcab0e；REVIEW：cad2d7011b0aa610a9f482041f52baa9afad76ab。
- 最新已驗收補缺回傳：eeb3d54346991ef95bcdbd4f36a08eddcdf37a30。協作版本一致，L01/L02 部分完成，L03 未完成。實際結構解析/參照追蹤的可重現證據及具體 Guide 數值仍待補缺；獨立答案隔離待 ISO-PROBE 結果及研究端後續決定。
- 本索引未授權繼續 ARC-06 或其他 Task；隔離探針通過也不自動結案或啟動下游。

若入口有衝突、缺漏、未授權變更或權限不足，依 AGENTS.md 回報，不擅自選擇其他工作。
