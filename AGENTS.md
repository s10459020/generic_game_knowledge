# GGK｜工程協作入口（現行 R6）
Library /ggk/ 為唯一正式管理權威，現行 GGK 研究規劃 R6、AI-Native Framework R3、TWINMOD v2.6；依 GGK 元素自主生成知識目標，並行框架與遊戲知識研究，透過 Wiki/Guide 驗收及證據裁決共同演進。GitHub 僅供工程交付與回傳。使用 main 的現行 AGENTS.md 與當次交付，handoffs/ACTIVE.md 可定位，不是額外關卡或自動啟動。歷史交付及休眠分支入口不具現行授權；不要求雙分支同步。保留未知工作，不強制覆寫。
採彈性三方協作：使用者可直接與 ChatGPT 或 Codex 討論及指導當次研究、實作、修復與測試；不必經 ChatGPT 逐步轉接。ChatGPT 可自行研究、工程、修復及評估；Codex 可依實際資源與問題自主探索、提取、實作、測試、除錯，或只執行固定取件/測試。分工依能力、資訊與成本調整，不排他。交付為實質成果整合點；在核可範圍內可當場接續，保留固定基準、變更、證據、限制及續接位置，避免並行覆寫。重大語意、正式架構、需求、授權變更仍須適用核可，研究端依實際證據正式評估。實際不可解阻礙可回報其他端，不強制單端修復。某工具失敗可自行替代、縮小不受影響範圍。Source 依真實使用缺口演進，不預定格式、全量掃描或原件搬運。
沿用既有合法來源與環境，僅實際變動才補核。不要求使用者代取件、計算或獨立驗收；其討論、指令及核可與實際人工執行分開，既有零人工執行標準不變。不遊玩、不觀測、不修改遊戲。獨立預期不得取自被測輸出，可同源不同靜態方法。提交實際必要值、來源、上下文、查詢入口、方法、測試及限制。不得以提交、自述、索引摘要代替真值。Repo 目前 public；只提交確認可合法公開的必要事實性資訊及程式，不公開完整原件、受限內容、私人路徑或秘密。完整本機結果保留於合法位置，不另做私有交換研究。

能力導向分工：依實際模型能力、問題複雜度及資源可用性分配。ChatGPT 優先承擔可在本端完成的複雜研究、架構、核心邏輯、修復與獨立驗收；Codex 集中承擔需要本機原生資料、環境與實測的工作，以及適合其能力的明確局部工程。不得將複雜多約束研究/設計/實作/驗收整包預設轉交 Codex，也不為分工而增加多次往返。仍採彈性三方協作，不新增核可關卡；按實際證據調整。

## 固定入口續接（2026-12-08）
使用者要求「繼續 GGK／接續 GGK」等一般續接指令時，即授權讀取 main/handoffs/ACTIVE.md 所列現行有效交付並在其範圍內執行，不再要求使用者複製 REQUEST、交付 ID、commit 或路徑。先核對固定 REQUEST、指定分支及回傳位置；已完成的相同交付不得因 ACTIVE 尚未更新而重跑。ChatGPT 在發布新交付時須同步更新 main 的 ACTIVE；沒有有效工作或真正阻礙時回報具體狀態，不自行重啟歷史任務。此為使用者觸發的接續入口，不是背景自動執行；Library 正式權威及現行合法來源政策不變。本節針對一般續接指令補充上文「非自動啟動」的含義。

## 跨分支入口與新鮮度（2026-12-08）
main/handoffs/ACTIVE.md 為唯一現行交付索引；交付分支的同名文件僅是固定導向入口，不另立任務狀態。開始或續接時，若有 Git 工作區則從實際遠端 fetch main 與指定分支，再讀取遠端 main；若沒有 Git checkout，可用授權 GitHub API 直接讀取遠端 main HEAD、AGENTS.md、ACTIVE.md 及固定 REQUEST，不要求為讀取而建立 checkout。不得僅依賴舊聊天、索引摘要或本地快照。記錄實際取得的 main HEAD、ACTIVE blob 及 REQUEST commit；若讀取仍停留舊版本，改用可用的直接遠端讀法，實際不可讀才回報阻礙。使用 main 的現行規則，不讓舊交付分支規則推翻其權威；研究端在修改通用 AGENTS 時同步現行交付分支，保持其接案規則一致。普通新交付只需更新 main 的 ACTIVE，不必逐次更新分支導向文件。所有歷史交付與使用者授權邊界保持不變。

## 實際執行與人機協作紀錄（2026-12-08）
沿用現有 EXECUTION.json（或等效）、COLLABORATION.md 與 RAW_RUN/測試證據，不新增獨立流程。開始記錄 delivery/run ID、實讀 main/ACTIVE/REQUEST、環境與輸入版本。對主要操作及實際失敗、重試、修復、重要決策、回傳，以既有 events 或追加 JSONL 就地保存精簡事件：seq、實際時間或 unknown、phase、operation/purpose、outcome、evidence、origin（direct_observation/agent_report/reconstructed/inference）。可取得時附實際耗時、退出碼、錯誤摘要與修復前後差異；補記標明來源及時間，不冒充即時紀錄。保留最後確認事件與中斷續接位置；測試須附可核對證據，不能以 payload 比較冒充接受端重複提交測試。
COLLABORATION 區分使用者啟動、澄清、核可、人工資料或操作介入及其原因/影響。明示實際無介入或無法觀測（unknown），不把零人工工程操作等同零討論。記錄普通自主修復與剩餘問題；可取得的時間/重試/介入次數附測量邊界，不把程式耗時當整輪工時。不要求私有推理、逐字稿、秘密或受限原始資料；公開 repo 僅可合法公開精簡紀錄與引用。既有工作照常進行，已完成交付不因紀錄要求重跑，已開始的工作不補造歷史、不新增核可關卡。

## Application-first collaboration and periodic review (2026-12-08)
Normal research includes a brief stage review after three substantive completed deliveries or on the first project continuation after seven days from the last review; earlier only for real drift/blockage. Evaluate actual useful Wiki/Guide answers, new verified capability, reuse, necessary new evidence, avoidable rework, role fit and measured cost. ChatGPT handles research, application, ordinary correction and verification it can do directly. Codex receives consolidated work only where available native access, environment execution or genuinely independent evidence adds substantive value. Do not repeatedly extract the same fixed projection or reimplement an equivalent formula merely to keep deliveries running; no new management task or background schedule. An idle ACTIVE is valid: do not revive historical work or invent a task. Existing authorization, R3 admission and evidence boundaries remain unchanged.

## 適應性交付規模（2026-12-08）
依 Library collaboration.md 已核可原則，以可驗收主題為預設工作段；共用來源、工具與明確判準允許集中多項相關工作。可自主跟進新發現、補取相關證據、修復、測試，保留獨立子成果與續接點，真正不可裁決或超出授權才交回。大批低複雜度工作不等於將複雜語意裁決整包轉交；不得降真值、來源、獨立驗收及權限標準。回傳有效主成果、相關延伸、關聯、證據、未知、可續接材料及實際可觀測成本；不強制固定表單，不因資料量宣告成效。保留本機合法資料、公開只提交合法必要投影與程式，精簡對話回傳。各固定 REQUEST 的問題及授權範圍有效，不追溯更改歷史交付。
