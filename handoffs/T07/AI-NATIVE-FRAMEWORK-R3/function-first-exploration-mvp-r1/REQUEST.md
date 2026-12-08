# GGK-R3-FUNCTION-FIRST-EXPLORATION-MVP-R1
2026-12-08｜正式工程交付（TWINMOD v2.0；Library /ggk/ 管理權威；AI-Native-R3 正式知識契約）。使用者明確要求以陌生遊戲探索加速、穩定探索/儲存架構及功能落成為優先，停止將 T09 純比較作為前置。此次為現有 T08/T03/T05/T19 相關功能的集中工程釋出，不重開已結案 T02/T07，不增加 Task/Check，不先改成果計權。ChatGPT 負責研究與接收裁決，Codex 負責可運行工程、實際操作測試與必要自主修復。不要再做表示法優劣比較。
## 固定輸入
- ggk/GGK-AI-Native-Framework-R3.md @ c1cd060eb93df82ece8c44fdf17bb955f6ca5f19 blob 8549610f9abb561d9ffa5174b8ddf1be65991b72
- handoffs/T15/WORKING-ENV-R5/workspace-state.json @ d4986086c6d3df52ecdf8a6da7389c37d50dfba6 blob f5cac6a269c5d4df9dc31dc64fcebf47e64216f3
- handoffs/T15/WORKING-ENV-R5/workspace.js @ d4986086c6d3df52ecdf8a6da7389c37d50dfba6 blob 5cc8102eae86607b1c7adf2085628b89d6b84cb8
- handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json @ 3807eda37e1fb39e5203f88a45c597ffd3b1c5f3 blob d66a4ffc64d52ffb2c74879f64042dec8cdea530
- handoffs/T07/AI-NATIVE-FRAMEWORK-R3/native-mechanism-exploration-r1/source-recovery-basis-r1.json @ d0745ce68b3d15649c08f2b2c0178008770ea2e4 blob 074d56550c2d86e8a3d96451300e5b8963fbaaf6
- handoffs/ARC-06/return/SRC-PREP-R1/INDEX.json @ d4986086c6d3df52ecdf8a6da7389c37d50dfba6 blob d443139e2592ee1c32afdace580be06a6db46b39
- handoffs/T07/AI-NATIVE-FRAMEWORK-R3/goal-directed-effect-demands-r1/native-frontier.json @ 6b51e0b4af6a39f238540438fa2f880f3936aae7 blob 2dc10a857a6ead420e59040568a94582a7cf8549
以固定 R3 §3–8 為準，歷史 R5 只讀承接、現行 reconciled manifest/已接受資料不改。實際讀取遠端 main HEAD/AGENTS/ACTIVE 及本 REQUEST，保留證據；既有 AGENTS 開頭 R2/v1.2 為歷史引用，現行版由 Library 與此固定契約界定。
## 功能目標
交付能由 AI 直接使用、可持久續接的最小陌生遊戲探索工作環境。人只需提供合法來源與頂層 Guide/研究需求；不需要逐個列出物件/檔名。工具不假裝自帶通用語意理解：AI 自主規劃、選樣、分析、提出定義/主張與追蹤，程式提供穩定、可驗證的操作及儲存。復用現有資產/成熟工具，選擇最簡可維護實作；不做 GUI、通用遊戲引擎、全量解析、額外 schema、成本最佳化或額外管理流程。
## 必須可實際運行的接縫
1. 初始化隔離的 game scope/workspace，接收明示合法本機目錄或封存來源以及頂層需求，記錄實際可用版本/未知、來源邊界、manifest 與工作狀態；不以固定 Riftbreaker 路徑當通用假設。來源 unavailable 時仍可合法以固定歷史投影工作，但清楚分開 historical projection 與 native access。
2. Source: 有界枚舉/類型與分母、可查詢 locator、重名/occurrence、部分覆蓋及未搜尋、候選格式、依 selector 取得原值與上下文（支援有界 byte/block，不僅 line），引用追蹤線索及正/負搜尋；本機原始內容留本機，不要求全量輸出或把原件搬到 public repo。任意輸入不可越過授權根，防止 traversal、symlink escape、過量解壓；不用遊戲執行/修改。可先成熟標準庫或現成索引。
3. Analyze/Game: AI 以 R3 記錄提交實際 observation、rule/mapping/claim/gap/definition 及可支持 Game 知識；確認外框、必填語意、作用域、revision、來源引用、已接受/候選隔離、重送/衝突；不得用 schema 合法冒充真值。保留未理解類型；不將已知七個建築硬編碼成一般探索規則。可復用現行已接受 R3 manifest 和 legacy R5 相容入口。新真值由實際原生證據與研究端接收裁決，不自動升格。
4. App: AI 能查詢既有知識、追溯證據、保存問題/goal/未決 demand/result，從問題反推待探索線索；支持至少一個真實歷史 Wiki 問題及變更問題重用（由既有 admitted records 查詢，不預寫答案），缺證 Guide 回傳 conditional/insufficient_evidence 而非虛構路徑。工具提供可查詢資訊，AI 負責語意推理，不要求自研 solver。
5. 保存與續接: 固定規範/manifest/引用/候選/探索續接點可重新載入；第二次執行由同一 workspace 繼續而非重新掃描；實際演示重複讀寫、錯版本/作用域/歧義、未搜尋不等於不存在、同 ID 異內容、失敗不破壞既有有效資料。保留可重跑的 CLI 或等效介面、AI 操作說明（最短正常路徑）、小型測試與可讀輸出。
## 實際驗收
- **工程功能不依賴新的遊戲原件**：必須先以已固定合法歷史投影完成可運行入口、真實 Wiki 問題、保存/重新載入/新需求接續；原生取得 adapter 可使用明示測試 fixture 核對通用讀取與邊界，fixture 僅證工具，不證真實陌生遊戲。不要因目前無新 native path 就只回 metadata blocker 而不做可行工程。
- 若實際執行環境具有既有授權的原生根綁定，使用已知歷史 anchors 核對實際版本，再讓 AI 從未預指定物件的有界素材自行選樣、發現至少一個有價值的未知原生單元/參照、保存證據和續接點，建立可合法分享且可核對的事實投影，獨立靜態核對必要值與上下文。無實際可用根時明示「真實原生自主探索驗收未做」，不重新跑五工程檔 gate，不要求人工搬運、不改權限。
- Terraria 是既有第二款方向；僅實際已有合法入口時可進行其首次異質探索，不猜測可用性，不額外下載或遊玩。沒有則明確保留 T13/T18 真實異質缺口，不阻塞上述工程。
- 同一次交付內優先完成可工作最小功能、正常修復及測試；所有檢查與未知按實際條件記錄，不追求不必要的完整框架。回傳實際程式、固定測試輸入/輸出、最短重跑方法、保存重載與真實歷史資料的使用證據、剩餘不足、必要 EXECUTION/COLLABORATION。固定 return 目錄 handoffs/T07/AI-NATIVE-FRAMEWORK-R3/function-first-exploration-mvp-r1/return/，branch handoff/arc-06。不得公開未授權原件、私人路徑、秘密；必要原始結果保留合法本機。工程自測不等同正式 Task/Check 驗收，未證不入現行 manifest；沒有背景啟動。
