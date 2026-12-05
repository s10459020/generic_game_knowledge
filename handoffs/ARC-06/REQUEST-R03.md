# ARC-06-R03｜最小本機原件取證（DC-R1）
使用者 2026-12-06 明確要求將遊戲檔案相關工作交給 Codex，不要求使用者手動取件。依 GGK-COLLAB-20261205-R2 與 main ACTIVE 執行。此為新的有限取證交付，取代 R02 系列的執行要求（舊失敗及證據保留）；不恢復舊 G1/G2/G3 實驗或共用運算核心。Library 不假定可讀。研究端負責驗收。
## 目的與邊界
優先供 INT-02-D05：真實有界範圍、合法可重取定位、足以設計具體 Wiki/Guide 問題的可核對預期。可交有效局部成果；不要求 ARC-06 全結案才能供設計。僅 The Riftbreaker 既有切片；實際版本以當次合法安裝原件為準。不得啟動/更新/修改遊戲、擴權、改 GGK 本體、建立通用 parser/loader/資料庫/測試框架、跑舊合成套件或修改歷史回傳。小型唯讀讀取、雜湊及人工/直接原件語意核對即可。沒有原件或合法公開證據就回報缺口，不猜值。不要求使用者操作。
## L01 原件定位與觀測
在已授權本機環境自行尋找 Steam 安裝（歷史 AppID 780310、BuildID 22623738 僅供定位，勿當當次真值），唯讀確認 appmanifest、packs/valid_package_list.txt、實際容器及以下 entry：
- packs/04_win_data.zip::scripts/research/research_tree.rt
- packs/00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent
- packs/03_win_data.zip::entities/buildings/resources/carbonium_factory.ent
- packs/00_win_data.zip::entities/buildings/resources/carbonium_factory.ent
記錄當次版本、相對定位、原始 bytes 長度與合法可公開指紋、讀取方式及實際結果；同一路徑的候選版本逐一核對，必要時依封裝清冊辨識其他同名 entry。核對研究 basic_structures/basic_energy_production 的實際節點、require、award blueprint 參照及目標；不可用 regex 次數當語意。直接原件核對 BuildingDesc、cost、converter、resource_requirement 等必要上下文、資源種類/量值/單位/方向/階段。缺欄不等於零；只有閉合成本向量或明示零才可判定。載入優先未知就保留競爭候選；同值僅支持已核對範圍。歷史 research hash 差異以本次相同 raw bytes 口徑查核，未知原因照實記錄。
## L02 有界案例
W01 成本/解鎖查詢與同口徑比較；W02 資源轉換及量綱；G01 明確起點到兩設施建成的指定材料帳本與必要前提；G02 足額與不足（依實際成本重算）；G03 礦脈要求及適用階段；U01 缺關鍵語意或運行前提時未知。優先 W01 與 G01/G02 的可核對局部成果，然後 W02/G03/U01 在原切片內補必要缺口。不要求全量遍歷，不由已讀筆數定覆蓋分母。明確列出已查/未查/不可讀/歧義及範圍，無合法有效規則不宣稱完整路徑。
## L03 直接原件與獨立預期
由原件而非先前被測腳本的輸出建立觀測、語意判定及預期。歷史 C100/S20、C50/S0 只是候選，不照抄；按當次證據固定成本、正負輸入及逐步帳本，明示初始狀態、解鎖、位置、施工與供電等適用條件，材料充分不等於實際建造合法；無證據不能推每秒產能或完整 Guide。保留實際執行命令、工具版本、相對定位與區塊/行號、觀測/推論分界、錯誤與未決。可公開事前預期，不要求盲測或封存。研究端依直接原件可核對證據獨立驗收；Codex 自述、hash 或成功 commit 不等於真值。
## 回傳
僅允許 handoff/arc-06 分支下 handoffs/ARC-06/return/R03/ 新檔，最小 REPORT.md（含來源清冊、實際命令、逐項觀測/預期/限制及重取方法）及 RESULT.json（AGENTS/ACTIVE/REQUEST 固定定位、工作起始 commit、實際版本、L01–L03 證據與部分/未完成原因、D05候選可用範圍）。可合併必要表格，不為格式重複工作。Repo 為 public：不得提交原始遊戲檔案、未獲公開授權的內容/衍生資料、私人路徑、帳戶、秘密；只傳確認可公開最小必要證據。限制資料留合法本機位置，回報可核對性與阻礙，不擅自建立分享或變更權限。若無法讓研究端合法核對必要證據，明示 D05 尚未充分。遵守 AGENTS 開始/提交前預檢、普通 fast-forward push、推送後讀回。不得修改其他路徑。完成後停止，不自行啟動 INT-02 或認列 Task/CP。
