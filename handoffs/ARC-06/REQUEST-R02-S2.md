# ARC-06-R02｜最小實驗 v1（supplement-R2）
使用者於 2026-12-05 核可最小實驗 v1、實作前理解與合法本機獨立原件查證途徑。MVP-R1、GGK-COLLAB-20261205-R2。此為同一 ARC-06 的補缺，不新增 Task、不擴大切片。
固定設計及素材：同 commit 的 ARC-06-minimal-experiment-v1.zip，Git blob 5c9127fdad4861c1c9d26a87ccd39c7b0c8c9051，SHA256 fe7749e5a806efbd3850fb3720c104b8c6a77268c50c246f4b0d9e70b756fc2a。解壓後依 DESIGN.md、cases.json、expected.json、fixture_inventory.json、output_contract.json 執行；包內原始候選狀態文字由本次核可及 ACTIVE 明確啟用，不改固定素材。前次 REQUEST-R02、兩份 REVIEW 和回傳保留，依此 v1 對實驗方式的修訂及現行 ACTIVE 接續；原正式 L01–L03、公開安全與唯讀限制不變。
G1：實讀同一 main commit 的 AGENTS/ACTIVE、固定 REQUEST/REVIEW、起始 head；記實際版本，提交前重查；直接捕獲待測命令 stdout/exit code、安全 sidecar，不手填觀測，獨立比較實際生成與宣稱的完整 JSON；固定輸出契約及 byte hash 實際重算。
G2：先以同一待測入口、共用流程實際執行 F01–F12，固定獨立 expected，不使用硬編碼答案或 verify_fixture.py 代替待測探針。自造 JSON 不是遊戲原生格式；僅 adapter/資料根可切換。G2 不通過不得進入 G3。判定器及 fixture 自測不是 G2 已通過。
G3：原切片兩研究節點、生質能發電廠、碳工廠最小案例，T01–T09。合法本機直接原件查證須獨立於被測輸出；以原生欄位定位、版本、原始 hash、條件/單位、合法可公開最小證據及獨立算術固定預期，後執行對應測例。原件受限則留本機並提供合法可核對途徑；不足記 BLOCKED/UNKNOWN，保留局部成果，不假結案、不以歷史數值代替。無遊戲啟動、修改、更新、第二來源、秘密封存或全量重抓。
唯一可寫 handoff/arc-06 的 handoffs/ARC-06/return/R02/supplement-R2/。提交實際探針、重跑命令、固定素材/預期指紋、實際捕獲的 synthetic/real 觀測及 sidecar、逐例原件定位/驗算、覆蓋義務、失敗與未知、REPORT/RESULT。G1/G2/G3 逐關結果明列；未執行明示，不自認研究結案。只回傳合法公開資料，不傳本機路徑、受限原件或秘密；保留所有既有檔、歷史與其他工程。遵守 AGENTS、ACTIVE、普通 fast-forward；使用者於執行端明確啟動。
