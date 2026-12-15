# GGK｜工程協作入口（R10 P05 現行）

> **2026-12-15｜D10 Campaign Mainline 現行焦點（本段優先）**：Library /ggk/ 為正式管理權威；R10 五 Goal、27 Target、110 Criteria，TWINMOD v4.0.0、AI-Native R3、AR-01@1.3，V01 11 Task／11 Check／15 依賴維持 ACTIVE。使用者已要求追查 Campaign `default.logic` 與主線結構；新授權交付 `GGK-V01-G04-G06-D10-CAMPAIGN-MAINLINE-R1` 固定 REQUEST commit `f02dd5a0024064e34a885e219d3f6742f12706e3`、blob `f7691f801fdb324efbc0a8d8b143c6700859b3ac`，branch `handoff/arc-06`。目標是取得 `logic/campaigns/story/default.logic` 的全部合格 occurrence、重建 campaign-level graph／任務引用／terminal 候選，並保持 local mission win 與 campaign victory 分離。先前 `GGK-V01-G04-G06-BROAD-HIGH-PRIORITY-FRONTIER-R1` 因尚未 START_ACK，現暫緩而非取消，避免並行重疊；不得同時啟動兩者。已完成的 compressed-item、liquid-resource、unit-lifecycle 等交付不得重跑；核能 resolver/shard 仍為使用者取消。GitHub 僅作 Codex 交付與回傳；無 START_ACK 不冒稱已啟動。

## 2026-12-12｜R9-VERSION-TASK-R4 現行入口
GGK 單一執行軌正式改為 Version-Task（Library /ggk/tasks.md §1；AR-01@1.3／VERSION-TASK@1.0），V01-01～V01-11 本身為正式 Task，Check 直接註冊 Target；不再維護另一組父 Task 或 Task-work。V02/V03 只作前瞻，期末唯一人工 Review，無例行中途重評。新交付以當時有效的 GGK/Vxx-yy 與 CK-Vxx-yy 精確引用。舊固定 REQUEST/INDEX 仍依發布時 Txx/CK 與完整驗收條件解讀；原24 Task/95 Check/34依賴及未完義務見 Library tasks.md §2，非平行執行軌。GGK-V01-NATIVE-COVERAGE-R1 已回傳候選，固定 INDEX blob 4f5894366f3c027bdbd0f0223155c583dbfc786e；A/B/F1/C/F2/F3/F4/E 分別供 V01-01/02/03/04/06/07/08 接收，E 不替代 V01-05 獨立消費。不得因遷移重派或重跑、改寫固定交付、降低驗收或自動認列。下方舊 Task 名稱按歷史解讀；授權、合法原生範圍、ACK、回傳及並行協作保持。此為入口同步，不是新派工。
Library /ggk/ 為唯一正式管理權威，現行 GGK 研究規劃 R9、AI-Native Framework R3、專案管理框架 v3.0；依 GGK 元素自主生成知識目標，並行框架與遊戲知識研究，透過 Wiki/Guide 驗收及證據裁決共同演進。GitHub 僅供工程交付與回傳。使用 main 的現行 AGENTS.md 與當次交付，handoffs/ACTIVE.md 可定位，不是額外關卡或自動啟動。歷史交付及休眠分支入口不具現行授權；不要求雙分支同步。保留未知工作，不強制覆寫。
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

## Autonomous research and stage returns (2026-12-12)
Follow the adopted project-local GGK-RESEARCH/Progressive-research and GGK-HANDOFF/SG-parallel modes; R9 prioritizes G04 full source/information coverage while preserving independent G01/G02. A research Version has one planned human Review at its end; no scheduled mid-version review or fixed three-delivery review. Actual authorization, safety, unknown effects and necessary maintenance remain applicable. Prioritize real new knowledge, native evidence, useful Wiki/Guide and measured reuse, not repeated extraction, equivalent reimplementation or reports. Continue feasible independent work when a branch is blocked. Codex receives consolidated work where native access, local computation or independent evidence adds value. Do not invent work or revive superseded requests. Preserve actual outcomes and limitations; Library remains the authority.

## 適應性交付規模（2026-12-08）
依 Library collaboration.md 已核可原則，以可驗收主題為預設工作段；共用來源、工具與明確判準允許集中多項相關工作。可自主跟進新發現、補取相關證據、修復、測試，保留獨立子成果與續接點，真正不可裁決或超出授權才交回。大批低複雜度工作不等於將複雜語意裁決整包轉交；不得降真值、來源、獨立驗收及權限標準。回傳有效主成果、相關延伸、關聯、證據、未知、可續接材料及實際可觀測成本；不強制固定表單，不因資料量宣告成效。保留本機合法資料、公開只提交合法必要投影與程式，精簡對話回傳。各固定 REQUEST 的問題及授權範圍有效，不追溯更改歷史交付。

## 2026-12-11｜SG 式集中交付與啟動回執（GGK 階段驗收後正式適配）
本節為現行操作規則，覆蓋舊「等待回傳仍複製」等衝突呈現與逐項交付習慣；Library /ggk/ collaboration.md、planning.md 為正式管理權威。現行專案管理框架 v3.0 Collaboration Delegated、Planning R9、GGK AI-Native R3；R4 RC2/COMPOSITION R14 仍候選。保留彈性三方協作、既有權限與歷史固定 REQUEST。
- 依有用成果集中批次交付（共同來源、工具、判準）；ChatGPT 主導研究、規格、語意裁決、獨立驗收與採用，Codex 優先本機、大量資料/運算、工程、獨立消費實證。既有合法原生資料留本機，固定指紋及小型必要投影；不反覆搬運巨量狀態/原件。Codex 自主推進到各有用階段，不要求中途逐項核可；局部阻礙不停止其他獨立階段。
- 每次「繼續 GGK」先實讀遠端 main/AGENTS、main/ACTIVE、固定 REQUEST、指定回傳 INDEX；確認精確 delivery_id/request_commit 與已有 run/attempt。若確需新啟動，在第一個長操作之前先於同一現行共享 INDEX/STATUS 發布並遠端讀回 START_ACK：delivery_id、request_commit、唯一 run/attempt、event=START_ACK、時間與時區或 unknown、execution_state=ACKNOWLEDGED（已實際開始才 RUNNING）、return locator、各階段狀態。發布後直接執行，不等待 ChatGPT。若無可見寫入能力，明示阻礙；不冒認同步。已有同版本有效回執/結果按實際狀態續接，不重複啟動或重派；錯版本、競爭 run、過期回執不得覆蓋。
- 依 REQUEST 分階段回傳，小型 INDEX 可分別列 PENDING/RUNNING/PARTIAL/PASS/BLOCKED/FAIL，附固定成果、證據、未決、方法、環境及續接點。PASS 是執行端結果，接收端 VERIFIED/REWORK/ADOPTED 分開。保留已完成部分，不因局部缺件重跑全部，不自動合併/發布/正式採用。
- ChatGPT 於正常接續起始及實質成果節點查核小型 INDEX/RETURN，消費未驗收的新階段而不重派；不背景監控。只有確需人工啟動的新交付（READY_NOT_STARTED）才顯示「複製 Codex 指令」＋「繼續研究」；有效 START_ACK/RUNNING/已接單待回傳/已回傳待驗收隱藏複製；阻礙只有必要人工介入時提供精確操作。ACK 非即時活性，查詢失敗保留最後已知狀態，無回執不等於未執行/失敗。使用者回報啟動可先隱藏並標待核對；不補造歷史。逐交付判定，無交付亦合法。
- GGK 只規範最小可信宿主能力與知識有效性；權限隔離/私鑰/防回退服務屬工作環境，無實際需求不繼續擴張安全工程。研究重新集中實際 Wiki/Guide、獨立 AI 消費、證據裁決與真正必要相容修正。

## 2026-12-11｜SG 實證適配：遠端回執與續作裁決（使用者核可）
- ACTIVE 是定位及派發基準，不是執行狀態權威。接收端實讀遠端 main HEAD/ACTIVE 和指定工作分支 HEAD，以固定 commit 讀 INDEX，核對 delivery_id、request_commit、run/attempt；可接受等價巢狀 START_ACK。分支讀取失敗以固定 HEAD 交叉查核，不要求獨立 START_ACK.json。
- 同一交付有效 START_ACK 或使用者明示已啟動即隱藏複製指令；ACKNOWLEDGED 不等於 RUNNING。ACTIVE 仍 ready、無階段回傳或暫時讀取失敗，不能推翻最後已知接單狀態、推定停止或觸發重派。錯交付/版本/attempt 不覆蓋有效狀態。只有確需人工啟動的新交付或已確認需重新啟動才顯示複製；具體阻礙才要求必要人工操作。
- Codex ACK 後直接執行集中交付，ChatGPT 在正常研究起始及實質成果節點查核並消費新成果，並行完成其他研究。不逐步等待、不背景監控、不重做已完成工程。保留原固定 REQUEST、合法來源及正式知識採用邊界。本規則補強 /ggk/collaboration.md 的既有 SG 規則，不新增模組、Task 或權限。

## 2026-12-12｜V01 原生自主探索入口
現行 R9、TWINMOD v3.0、GGK-KNOWLEDGE/Domain、GGK-RESEARCH/Progressive-research、GGK-HANDOFF/SG-parallel、GGK-RPM/Knowledge-narrative、GGK-DIAG/On-demand；依 /ggk/config.md 之有效作用點及原位規格，非新增 Mode 或管理權威。全覆蓋優先，來源全集與內容特徵自主發現、異質資訊實際解析、具名證據保真、既有修復義務承接；大量資料與運算保留本機，依法只返回精簡必要成果。固定 REQUEST 界定交付，舊 REQUEST 的義務不因整合或版本遷移自動取消。依當次實際回執及階段回傳接續；不得將 READY_NOT_STARTED 或 404 當作未在本機執行的證明。若有重疊在途工作先保全有效結果，禁止盲目重派或覆寫。無中途例行 Review；Version 結束由人工一次 Review。
