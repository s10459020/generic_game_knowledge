# GGK｜研究協作與工程執行入口

協作版本：GGK-COLLAB-20261205-R2（2026-12-05，Asia/Taipei）
適用本 repository 全部現行研究交付。此為暫定協作環境規則，不是 GGK 最終 Workflow、領域規格或架構選型。

## 權威與責任

- Library /ggk/config.md、/ggk/research.md、/ggk/tasks.md、/ggk/record.md 及使用者核可決策，由研究端依 TWINMOD v1.2 Core + Planning 維護；以 /ggk/readme.md 及 M05 正式發布驗收確認單一 GGK Project 權威，舊 ARC/SPC/WFL/INT 定義與交付僅供歷史追溯；未啟用 Scheduling 或 Reporting。Codex 不需假定可存取 Library，也不得自行宣告已讀取。研究端負責提供足夠、有效的任務、Checklist、必要背景、規則及授權快照；Repository 不是第二份正式研究管理權威。
- GitHub main 的 AGENTS.md 是本協作操作入口；main 的 handoffs/ACTIVE.md 是唯一有效交付索引。索引指向固定 REQUEST/REVIEW commit、指定分支、可寫範圍與阻礙。REQUEST 描述核可範圍；索引指定的最新 REVIEW 補充或收窄該範圍，不自行擴權。使用者明確授權與安全限制優先；發現權威衝突或缺規則時，停止受影響工作並回報研究端。其他合法獨立部分可進行。
- ChatGPT 研究端負責研究、規劃、工程交付、正式驗收與 Library RECORD；Codex 或其他具授權執行者負責當次工程及測試。單次交付一個負責執行者；獨立查核須以獨立於被測輸出的真值與方法進行；執行者自查不能替代獨立驗收，不要求不同 OS、帳號或秘密封存。公開事前預期、直接原件查證、固定實作版本後新增並事前固定預期的測例均可。只有具體盲測或資料保護需求才要求適用隔離。
- 2026-12-04 後的新研究不預定 GGK 架構、Schema、規格技術、工作框架或 Agent 數量。formal/ggk-v3.0.2/ 是保留的歷史證據，僅在當前交付明確需要且重新評估有效性時引用；有限 TLA+ 結果不是普遍符合性或遊戲真值。
- 舊 Matt Pocock 強制工作流、GitHub Issues 及 .scratch tickets 不再是本研究的權威或必要交接渠道。不得僅因舊文件或技能指示而啟動、改寫、擴張工作。未經新核可不新增 Issue、PR、Release、合併、正式工程變更或發布。

## 現行研究基準

TWINMOD v1.2 遷移基準 M02 R3、M03 R3、M04 R2：以單一 GGK 的現行 Task/Check、Target Criteria 及當次核可為準。首款有界 Wiki 事實、機制解釋及 Guide 各自獨立驗收，同一有效基準三者通過才稱完整 MVP；局部成功不宣稱全案或跨遊戲達成。依實際缺陷、第二款遊戲及維護需求演進。依固定交付範圍、真值、版本、正反未知、可重跑證據及正式驗收工作；只有具實質需要才新增替代比較。所有技術、寫入、發布及重大範圍變更仍須現行核可。

## 每次開始、接續或重試的預檢（必須）

1. 核對目前 Git remote 為 s10459020/generic_game_knowledge，先檢查 git status、所在分支與未提交成果。從實際遠端 fetch main 及指定交付分支；不可僅使用本地舊檔、舊聊天或快取。保留本機未知變更；不要 reset --hard、force checkout、force-push、stash 他人工作或擅自清除。必要時使用獨立乾淨工作區；無安全接續條件則回報。
2. 以新取得的 origin/main 讀取 AGENTS.md 與 handoffs/ACTIVE.md（例如 git show origin/main:AGENTS.md 和 git show origin/main:handoffs/ACTIVE.md）。記錄實際 main commit、協作版本及索引 blob。若本機入口不同，以實讀的遠端入口為準；交付分支的 AGENTS 若與 main 不同，停止受影響工作並要求修復，不能自行混用。讀取索引列出的交付分支、狀態、固定 REQUEST/REVIEW commit 及路徑。核對固定檔案存在、屬於交付分支歷史、現行分支內容未被未授權替換。索引缺失、不可讀、版本不明、交付未啟用、需重大新決策或所需權限不足時，不執行相應部分。
3. 核對實際執行環境、版本、所需原件、可用前置、授權及適用的資料安全／隔離條件。由當次使用者明確啟動才執行；ACTIVE 只索引有效交付，不是自動執行指令或額外授權。僅依本次有效範圍工作，不自選其他 Task。重大選型、範圍變更、權限擴張或無法決定的必要條件交由研究端／使用者確認；低風險細節可自主完成。
4. 按 Checklist 實際操作、保存可查的版本、命令、輸入輸出、測試結果、失敗、未知、未執行事項與重跑方式；區分文件、模擬、實測及自述。不得把計畫、成功 commit、CI、局部輸出或同源資料當作完整驗收。任務中如發現規則或交付版本更新，先核對差異及影響，保存仍有效成果；不得自動混用版本。
5. 提交或回傳前再次 fetch main 及交付分支，核對 AGENTS、ACTIVE、固定 REQUEST/REVIEW、遠端 head 與允許寫入路徑。若入口／索引已變或遠端有未知工作，先停止提交，按新規則評估影響並回報；不覆蓋他人工作。只在指定分支及路徑提交合法成果，普通 fast-forward push；不可修改 AGENTS、ACTIVE、REQUEST、REVIEW、main 或其他任務。推送後讀回確認實際 commit、檔案及內容。

## 回傳與驗收

- 沿用指定任務回傳格式；RESULT 或等效紀錄包含 Task/交付 ID、實際適用協作版本、預檢 main commit、AGENTS/ACTIVE blob（或可核對固定定位）、REQUEST/REVIEW commit、工作起始 commit、實際執行版本、Checklist 逐項證據、未完成原因與限制。回傳 commit 由提交後的 Git 實際結果取得，不要求檔案自含自身 commit hash。保留歷史，修補只在核可路徑追加或正常更新。
- Repo 為 public，所有分支均非私有區。不得提交遊戲原件、無公開授權的衍生資料、私人路徑、帳戶資料、秘密，以及確需保密的測例答案或可洩漏其內容的腳本／日誌／低熵指紋。僅傳確認可公開的最小必要證據；合法可公開的預期答案不必隱藏。不可公開者留在合法私有位置並說明可核對範圍及缺口。僅在適用盲測或資料保護確有隔離需求時，須有實際權限或獨立環境證據；分支、共用 workspace 或 hash 不等於隔離。不得擅改權限、建立分享、更新遊戲或改遊戲原件。
- 研究端讀取固定回傳 commit，依現行正式 Check、Task 前置及 Target 完整 Criteria 驗收，保存至 Library。受阻或部分交付如實記錄；Codex 不認列研究權重或正式結案。研究端以 REVIEW/更新 ACTIVE 回覆，不要求 Issues 或人工轉貼正文。

遷移不構成啟動；在 Library M05 最終一致性驗收正式通過、當次另有使用者明確授權及新有效固定交付之前，禁止執行任何舊或新工程交付。休眠工作分支在重新啟用前才依當次授權同步入口。協作機制版本 R2 不變。

有效交付唯一入口：[handoffs/ACTIVE.md on main](https://github.com/s10459020/generic_game_knowledge/blob/main/handoffs/ACTIVE.md)。

## 全案零人工執行限制（2026-12-06 核可，DC-R2）

研究、資料取得／整理／轉錄、資訊建構、推導、驗算、驗收及維護僅由具授權 AI／程式執行。禁止人工執行、實際遊玩及遊戲行為觀測（含自動遊玩）。使用者僅負責需求、起終點、版本政策、授權與重大決策，不提供分析答案或代做操作。無合法能力或充分證據時由 AI 補證、保留未知或受阻，不轉交人工。真值以合法靜態來源、獨立於被測輸出的 AI／程式查證建立；允許同源獨立方法，不強制第二來源或一鍵全自動，不降低真實正例與完整 Guide 合法性。框架及工具本身的實測仍必要。核可次數與人工執行次數分開，後者必須為零。歷史交付中不相容的人工或遊玩要求不得執行。此同步不改變協作機制 R2、不新增任務或授權。
