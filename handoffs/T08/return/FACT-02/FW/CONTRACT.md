# GGK｜FACT-02 四 Domain 最小框架實體化 R1（正式規格）

日期：2026-12-07。狀態：2026-12-07 使用者核可，正式採用為 FACT-02-FW 有界工程規格；工程與驗收狀態另見 RECORD。

## 1. 目的、基準與責任

GGK 本體是研究主體，Wiki 是跨 Domain 整合驗證，不是應被降級的交付。相同 P/K 原件即可驗證既有框架是否真正產生和消費各 Domain 產物；不以資料量、模組數或功能數代替框架能力。此候選承接已核可 MVP-Static-0.1 A（共同有界知識基準）及 FACT-02 0.2 R1；不另選長期架構。允許單程序、按需產生、暫態或持久化；邏輯產物須有可檢查輸入輸出及交換邊界。不是每 Domain 必須有獨立 DB、服務、檔案，也不是每次讀取必須重跑全部四域。

基準：Library /ggk/readme.md、config.md、research.md、tasks.md、planning.md、collaboration.md、record.md（file_000000000bd08206bfe90dda6828d4a1，尤其 L1250–1310 與 T07 正式採用及末尾 FACT-02 結算）；歷史研究參考 /ggk/Architecture/domain-contract-research-20261206.md（S1/AN1/USI1/G3/DC1，候選非強制權威），既有 ARC09/DC2/IC2/PC2/EC2/I2-R1 適用子集依 T07 正式採用紀錄，不將整份歷史候選升格。GitHub s10459020/generic_game_knowledge：main 437c6e6be876fb670be4f6abca5c0c9bd8a9100d 之 handoffs/T08/STATIC-01/CONTRACT.md blob d9891e467071481cc66b9058876e423b600eb170、handoffs/T08/FACT-02/REQUEST.md blob 5537e8fdd06b8aabc2ff363d1097a327a3351f3c、EXPECTED-CASES.md blob 3e08cd22aef7d7b5052c62abfba5924d3de9fcfd；已驗收回傳 308002eeede7312b3ac075e0ed851dea24676311 的 handoffs/T08/return/FACT-02/R1/STATIC_WIKI.py blob d6ae19f6326d30fddd015aa68ec137ae22a43b12（1043 行）、原始驗收及分立獨立原件投影 db0951c7af8ab91d769b6fe09445022ecafd3074。上一輪已讀核心及主要契約，未重新執行工程。原有 R1 126 項含重疊測試有效但不證實所有 Domain 分離。歷史文件未全部再讀，候選只依上述有效子集。

四 Domain 邏輯建構方向 Source→Analyze→Game→App；需求研究可反向；請求可由下游向上游，不能形成建構循環或逆向權威。Analyze 對來源資格、語意映射、有效主張裁決負責；Game 對知識組織、引用完整、定義符合、檢索及共用視圖負責，不另裁決同一主張。App 選擇、比較、查證、解釋知識，不解析原生格式。Source 不裁決遊戲欄位語意。授權、原件、分析規則、共同規格、具體遊戲知識及應用需求各有權威；未證值保持未知。

## 2. 最小規格與產物

五種描述責任 Specification（目的、權威、版本、適用性、不變量）、Structure（產物與資訊結構）、Processing（合法操作、前後置、失敗）、Interface（provided/required 的唯一共用交換定義）、Content（實際成果）適用各 Domain；可用少數文件及程式表達，不要求二十個元件。

| Domain | Specification/Structure | Processing | Provided/Required | 本次實際 Content |
|---|---|---|---|---|
| Source | 來源描述（遊戲作用域、快照、原生定位方式、允許操作）、取得請求與結果 | 核對資格/版本、定位、歧義拒絕、讀取、追溯 | 提供 Acquisition Result；只需要合法原生來源及適用規格 | 兩真實 member 的取得結果，內容 bytes 或合法可解析引用、來源及診斷 |
| Analyze | 共通分析約束、具名版本化 Parsing/Structural/Semantic Mapping 規則、分析請求與結果 | 解析、上下文選取、映射原生觀測至共享知識詞彙、分離取得與語意資格；證據不足不裁決 | 消費 Acquisition Result；提供 Analysis Result，不需既有 Game 知識實例 | 可檢查原生觀測及映射後候選主張，對應規則與證據；未決來源/語意 |
| Game | 共通知識定義契約；遊戲特定 Object/Property/Relationship 定義及實例、情境與證據 | 引用驗證、組織主張、建立可重建知識視圖、按身分/定義/情境檢索、追溯 | 消費 Analysis Result；提供 Knowledge View 與 Resolve/Retrieve/Trace 最小讀取語意 | P/K 知識視圖，原生觀測性主張、關係引用候選、缺口與未知；非完整遊戲資料庫 |
| App | Query/Compare/Verify/Explain 請求/答案與行為規格 | 檢索知識、核對比較相容性、查證主張、組合靜態解釋 | 消費 Game 知識介面；提供 Application Result | 與已驗收 R1 語意相容的四種實際答案；可追溯且不解析 ENT/ZIP |

規格應是可讀、可定位且工程實際引用的版本化定義，至少有實際執行的選取/驗證/分流約束；不強制宣告式規則引擎，程式映射函數可作規則實作但需具規則 ID、版本、適用條件、目標、來源及失敗政策，不能只新增未被使用的文件。

## 3. 共通交換語意與各邊界

以下為必要概念及候選欄名，不是永久 JSON Schema/API。工程可用型別、資料類別、函數簽名、映射表或其他最小形式，但需能實際驗證。不強制同一外框存四份資料。

共通外框：產物種類、契約版本、產物識別或可重建定位、遊戲作用域、來源修訂/快照參照、輸入/上游產物引用、適用範圍、操作狀態、內容、證據引用、覆蓋/缺口/診斷；原生來源修訂、知識修訂、規則版本、工程版本不同，不用單一字串混稱。身分可由遊戲命名空間+局部識別及有據對齊建立；locator/occurrence 識別原生單元，不單獨宣稱全域語意身分；快照改值不必改語意身分。未證同一性保留來源範圍。合法引用必須可由有資格消費端解決；不公開原件或私人路徑。

狀態至少區分：操作 ok/error/rejected/unsupported/ambiguous/unknown（保留既有外部語意），內容 presence=present/unobserved/absent（必須有證據）/not_applicable，語意 qualification=observed/candidate/supported/unknown/conflict（概念值，具體映射須記錄）；覆蓋 partial/對指定需求充分/未知，不能從 ok 推出完整或有效。來源不明/錯位、契約不相容、引用缺失不得被下游修補為確定值。下游可保留無關有效局部，不能靜默選第一、回退錯版本或填零。比較僅可在同角色、相容情境/版本及原生數字語意下給確定結果，詞法轉換不證遊戲型別或量綱。

### SA：Source→Analyze

Acquire(request: source scope + revision constraints + locator/selector + allowed operation) → Acquisition Result。
必需內容：來源描述引用、實測版本及資格、archive/member/occurrence/central index（適用時）、bytes/摘要及內容或合法引用、取得狀態、必要上下文與覆蓋、歧義候選/失敗。固定已存在的合法本機 root，禁止出界或隱式跨來源；本次原生 bytes 僅在本機/合法執行內流轉。Source 可使用原生格式讀取工具，不解析有效成本。Analyze 收到已取得內容時不得再自行打開 ZIP；若缺內容透過 Source 合法取得請求，不繞過來源權威。

### AG：Analyze→Game

Analyze(acquisition result, analysis rule set, bounded question) → Analysis Result。規則先由共同交換語意及當前原生格式定義，可不依賴任何已建好的 Game 實例；具體映射可引用同一共享定義版本。輸出保留 observations（原 key/token/序位/父上下文/來源位置）、mapping（來源觀測 ID、規則 ID/版本、目標共通語意定義/角色）、claims（主體候選、屬性或關係角色、值/詞法、情境、資格、引用）、unknowns。不能僅把 BuildingDesc JSON 更名為 Game model；Game 消費共通語意，不讀取 ENT 原生 key 或解析原生語法。來源取得成功不等於分析成功；結構正確不等於有效語意。原件和原始觀測是不可任意改寫的事實；同一裁決主張由 Analyze 持有，Game 引用或可重建投影，不設雙重可寫權威。

### GA：Game→App

Build(analysis results, shared definitions) → Knowledge View；Resolve(selector, scope)、Retrieve(subject, definition/role, context)、Trace(reference) 為最小提供語意，實作可合併函數。輸出為共通物件、定義/主張、值槽與來源鏈；原生詞法/位置可作證據顯示，但不是 App 判定成本、查證或比較所依賴的原生欄位結構。App 接收提供者或已建 Knowledge View，而非 game_root/ZIP reader；CLI 組裝層可發出具名取得/建構請求以按需載入，不能在 App 業務操作中直接讀原件。相同視圖可服務多次應用，不規定每次讀取都重建。App 請求/答案語意保留 0.2 相容性（必要時外層相容映射，不把舊 JSON 原生欄位變成內部通用契約）。

## 4. Game 最小知識模型（只實現本次所需）

Object：局部語意 ID、類型/候選類型、名稱、來源識別引用、情境；不以檔名或名稱單獨確認全域身分。
Property Definition：定義 ID、適用主體類型、角色、值槽型態、基數/多值策略、量綱/單位資格、比較政策。Property Assertion/Value：主體、定義引用、角色/分組、詞法及可證詞法數值、presence、context、qualification、分析主張與證據引用。
Relationship Definition/Assertion：定義、參與角色/方向、引用目標（可未解析）、分組、情境與資格。現有 require/script 僅原生引用性觀測或有據候選，不稱已證建造資格/機制。未證關係的實例不冒充已解析的遊戲 Object；可保存字面引用及未決目標。
Context：指定遊戲/修訂/來源/具名 default 配置、native scope、有效模式未知。Evidence：以原生 locator/occurrence/line 或區塊定位連同版本及觀測引用追溯。Uncertainty/Coverage：保留未觀測、未解析、未證有效語意與有限範圍。

本次不實作 Mechanism、State、有效值裁決引擎、Guide、一般化本體或完整資料庫；這些既有研究責任保留，後續真實需求驅動演進。本次共通規格不寫入 RiftBreaker 具體資源名稱、ENT 結構或資料路徑，遊戲特定映射可定義 construction cost component、time token、require reference 等候選語意，App 使用穩定定義/角色，不以字面 carbonium/steel 當通用資源清單。這不禁止具體遊戲定義帶有其名稱。

## 5. P/K 桌面走查（非新實測）

固定 AppID 780310、BuildID 22623738、manifest SHA256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37，archive 00_win_data.zip、occurrence 1。P member entities/buildings/energy/plant_biomass_powerplant.ent（central index 58520，8169 bytes，SHA256 a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7）；K member entities/buildings/resources/carbonium_factory.ent（63524，9056 bytes，SHA256 d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b）。證據來自已驗收獨立投影，不將以下候選建模當新原件驗收。

| 觀測 | Source | Analyze | Game | App 預期 |
|---|---|---|---|---|
| P carbonium | P member bytes/ref | default building_cost L27，原 token `"100"`，詞法十進位100、資源角色 carbonium | P、成本分量定義引用、原生情境、observed，effective unknown | Query 100 原生；Verify 帶引號 token 支持 |
| K carbonium | K member bytes/ref | L26 `"50"`，同角色詞法50 | K 同一可相容定義/情境類型 | P>K，反向 P<K；不稱有效成本差 |
| P steel/K steel | P/K 各來源 | P L28 `"20"`；K 未觀測，非0 | P present、K unobserved | 比較 unknown；K steel=0 未證 |
| time | 各來源 | P L24/K L23 `10` | 原生 time token，單位/遊戲型別未知 | 相等僅原生數字，不稱秒 |
| require | 各來源 | P/K L15 `"headquarters"` | 原生引用、目標及必要資格未證 | token 相等，不推建造條件成立 |
| script | 各來源 | P L72/K L64 同字面路徑 | 兩筆有來源的引用、未證機制 | Explain 不推兩者行為相同 |
| effective/錯版 | 未證有效規則/版本不合 | unknown 或 rejected | 不產生確定有效主張 | 拒絕或 unknown，不降級到 native 假裝有效 |

## 6. FACT-02 重構工作規劃（單一有界交付，非新增管理層）

R1 保持原件、固定工程、歷史證據不覆寫。候選重構以新工作成果保存，名稱暫稱 FACT-02-FW；不提前承諾 0.3 產品版本。現行 T07/CK023–026 之設計按 F02 補充，T08/CK027–031 實作，T11/CK037–039 對受影響證據重驗；不是重新開啟所有結案工作或引入反向依賴。正式採用及狀態調整另依現行核可與 RECORD；此次不改33/55、5/15、5/50/45。T03 CK010/CK027 的有效語意缺口不因架構化自動完成。

工作 A：建立最小共用定義/交換契約及各域實際使用的規則/描述，先以固定資料走查；清楚標示共同責任與遊戲適配。工作 B：從既有 `_manifest_info`、`_select_member`、`query_source` 的 ZIP 取得部分抽出 Source 接縫；保留既有解析器及 `_parse_native` 結構辨識於 Analyze，提取映射規則及觀測/主張結果；建立 Game 組織及知識檢索，使現有 App 操作消費共通定義/角色。保留 CLI 相容入口或可核對轉接；避免大改已驗收 parser。工作 C：保存/觀察四域真實產物（合法投影，原件只在本機）、實際跨域輸入引用與版本、規則追溯、各域操作入口及必要反例；重用既有獨立預期和測試，執行新增接縫測試及必要舊行為回歸。工作 D：正式評估符合性、缺陷類別（框架定義不足/工程未符合/遊戲適配/驗收不足）、實際重用與未證事項，必要框架修訂及受影響回歸；不以文件數或測試數為成功。普通工程細節自主處理，重大語意/架構/授權改變依現行核可。無新增遊戲功能、全量資料取得、遊玩、觀測或修改遊戲，無 main 合併或對外發布。

## 7. 驗收矩陣（事前判準，非已通過）

| ID（本候選測例標識，不是正式 Check） | 驗證 | 通過條件 |
|---|---|---|
| V1 | 真實 SA | P/K Acquisition Result 可檢查，原件定位/指紋與獨立預期一致，Analyze 實際以其為輸入；錯版/歧義不靜默成功 |
| V2 | 真實 AG | P/K observations 保真與映射規則引用可查；Game 實際消費 Analysis Result，無 ENT 解析/ZIP 依賴；獨立投影核對原 token、上下文、引用和缺欄 |
| V3 | 真實 GA | 預先建好真實 P/K Knowledge View 後，在禁止 Source/Analyze 呼叫的測試環境中運行四項 App 操作，與原獨立預期語意一致；不以預存答案代替知識服務 |
| V4 | 分離與重用 | 同一知識視圖多次查詢/比較/查證/解釋；更換來源提供端為相同合法取得結果的測試提供者，Analyze/Game/App 不改；合成替代只證接縫，非第二款泛化 |
| V5 | 失敗傳播 | 注入錯契約版本、錯快照/作用域、缺必要引用、重複/衝突、未觀測、未證有效語意及非法比較；提供端或消費端拒絕/unknown/ambiguous，保留不受影響有效局部；不新增真實越權 |
| V6 | 證據鏈 | 從 App 結果反向追溯 Game 主張→Analyze 觀測/規則→Source locator/revision/line；單一主張權威、引用可解決；篡改上游關鍵值或引用能被檢出，不靠固定答案 |
| V7 | 回歸 | 固定 R1 舊 Query/Compare/Verify/Explain 及 0.1 受影響回歸，真實 P/K 獨立預期與原始輸出、合成控制分開；如因內部資料形狀調整舊驗收器，先明示相容映射/差異，不修改真值迎合輸出 |
| V8 | 可交付 | 固定版本、依賴、操作入口、四域必要規格/實際產物與交換引用、原始輸出、可重跑命令、缺陷/未測及實際協作紀錄；新上下文可依說明定位，未真正重建不得宣稱 TG16 完成 |

不要求新遊戲原件或 P/K 之外的真實樣本；可用小型合成資料驗證不硬編碼與故障傳播。若同版原件不可取得或變更，真實驗收仍未完成，合成不能替代；必要新取件僅按缺口。驗收應保留真實端到端功能成果及框架中間產物，兩者分別裁決。未證跨遊戲、有效值、動態知識及完整框架泛化，後續用新的代表需求驗證。若原有架構不適合，先依 F02 說明實際反例及最小替代候選，而非為符合四層強行增加無價值轉換。

## 8. 取捨與下一步

選擇 A 單一共同有界知識基準，不重做 ARC09 A/B 比較；相對目前混合查詢視圖的主要新增成本是三個可識別交換接縫、共用知識語意映射及其實際驗收；保留同程序避免部署/儲存成本。B 分域權威待真實組合需求；不選永久 Schema、資料庫、網路 API、全面規則 DSL 或全量索引。具名產物與可注入提供者/可觀察測試是本候選新增的實質設計選擇，待核可；不把未正式採用的歷史完整模型當作原工程違規證據。正式採用後以固定 FACT-02 R1 進行一次有界框架化重構及必要獨立回歸，通過後才重新裁決框架/Check/Target 成果。此輪僅研究規劃、無工程實作與測試、無真實原件重讀、無派發或正式進度變更。