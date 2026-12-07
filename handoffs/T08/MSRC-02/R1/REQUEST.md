# MSRC-02 R1｜正式採用工程交付
2026-12-07 使用者核可。依 main AGENTS.md、Library /ggk/GGK-MSRC-02-R1.md 及 RECORD。T03 CK010 / T08 CK027，不新增 Task。固定工程基準 861665884c86794dfd0e0ca03fe684c32b75e887，FACT-02-FW 驗收 72b907774579d270f67d7c247101381516ead8a8，MSRC-01 回傳 9bc6d75dbfe19b3f0e1a066b1ad7272de9589573（有界實質33項，三項預設狀態不作實測）。在 handoff/arc-06 基於實際最新 9bc6d75dbfe19b3f0e1a066b1ad7272de9589573 接續，原固定工程保留。回傳 handoffs/T08/return/MSRC-02/R1/，提交固定版本並讀回。原 R1 公開協作紀錄只修正當前副本本機路徑為 <GAME_ROOT>，不改歷史、不宣稱已清除。不得把本機原件或受限內容提交公開 repo。
固定原件：AppID780310 BuildID22623738 manifest SHA256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37。K00/K03/P00 的固定獨立預期引用 9bc6d75dbfe19b3f0e1a066b1ad7272de9589573 的 handoffs/T03/return/MSRC-01/R1/VERIFY.json（blob c76ff125c3a7017a696f46dbfd4421e75019b15a）；舊獨立預期沿用 FACT-02-FW。不得用被測輸出更新預期。基準變動明示。

## 3. 最小工程規格（正式採用）
目標：由 K00、K03、P00 真實資料產生可獨立重放的多來源 Knowledge View，支援 Query/Compare/Verify/Explain，附完整來源與身分界限；保留舊顯式 occurrence 請求語意。不可由預存答案或固定 K/P 名稱分支代替實作。允許單程序、最小必要版本化資料形狀與相容映射；以下欄位為語意義務而非永久 API。正式契約變更須顯式版本並拒絕不相容資料；不靜默把 v1 資料當新形狀。既有 v1.2 TWINMOD 與正式 Task/Check 不變。

### 3.1 身分與資料粒度
- Source occurrence：game + source revision + archive + member + occurrence；保留 central index、bytes、hash、來源資格與擷取位置。hash 是內容識別/完整性，不是物件身分；相同 bytes 不同位置仍分立。相同 occurrence 重放可冪等去重或明確拒絕，不能累計成獨立證據；同 locator 不同 hash 在同 snapshot 中應拒絕或標明不一致。
- Definition occurrence：上游 acquisition ID + 原生結構類型 + 定義序位/結構路徑與原始位置；每個 EntityBlueprint root 獨立，即使同一文件。同版單一 occurrence 的重放穩定；行號不是跨版本語意 ID。定義未能解析時不得冒充物件。K00/K03 共四個 root、P00 一個；shard 與主體不合併，不要求理解 shard 類型/行為或從主體借值。
- Logical object candidate：遊戲作用域 + 適配器可支持的原生識別命名空間/類型 + 正規化原生名稱；視圖固定 revision。映射須含來源定義 ID、原生名稱/outer/bp/結構證據、identity rule ID/version、資格及未決。K 主體候選兩定義、shard 候選兩定義、P 主體候選一定義，候選群不聲稱 runtime 同一性或全域唯一。單純同短名、共用 script、數值相同、相同檔名/路徑不足以合併；證據矛盾或不全保留未決、可分立檢索，不能任取第一。跨 revision 不混合。若 shard 的適配證據只支持同原生 root 名，資格保留 candidate，不假定 building。
- Claim：subject candidate/definition occurrence、definition ID、role、context、原 token、可證詞法值、presence、qualification、source/observation IDs、rule ID/version。claim ID 需含來源分析/定義範圍，避免不同來源的 claim:0 碰撞。保留原始順序及多值，不抹去來源。context 分離 native declared configuration（如 default）與實際模式/適用性；後者未證。不得把未觀測當 absent；有界已確認未列僅可作原生範圍 absence，非遊戲不存在或有效0。保留量綱/單位/精度資格，不從 token 推遊戲型別。

### 3.2 裁決語意與權威
操作狀態沿用 ok/error/rejected/unsupported/ambiguous/unknown；另外表達知識 qualification、presence、coverage，不以操作 ok 暗示真值或完整性。Analyze 提供帶證據的 identity alignment 與 adjudication：
- observed：指定來源定義/情境的單筆原生主張；observed_agreement：指定候選集合內可比較的原生主張一致，保留全部 contributing IDs、集合範圍、候選數、相容情境、比較依據；不必全域閉合，但必須明示 partial。K00/K03 C50、time10、require/script 字面可有界一致。若只選到一來源則 observed，不假造共識。
- observed_difference：有據的來源差異/不同原生主張（K03 有 ResistanceComponent、K00 在已核對定義未列）；不能把「未觀測」當互斥 conflict，不必把來源變體當遊戲衝突。若同語意槽同適用情境且有互斥主張、裁決規則不足，返回 ambiguous/conflict 並列各來源；不同情境並存、不自動衝突。缺失語意或適用性不足返回 unknown，保留可用原生主張。
- effective_configuration / effective_payment：只在有實際版本/情境/候選覆蓋及已證規則、排除可改變值的因素時支持；本版真實案例一律不宣稱有效值。相同數字不證明有效值；不預設 03 覆蓋 00、繼承、合併、加總、缺欄0。未證規則有明確 reason/缺口，不新增虛構 precedence。後續若需要規則接縫僅保存 evidence/規則引用的能力，不預先實作通用 evaluator。觀測共識不等於規則不變有效值；支付與配置不同。
- Game 驗證引用完整、作用域、契約、主張/裁決一致性及資料形狀，組織並提供檢索；不得再解析原生格式、重算遊戲優先規則或創立第二個裁決權威。App 只能提出查詢、展示或比較 Game 已提供的有界知識；不得自行選來源或推有效值。結構一致性驗證不等於重新裁決遊戲語意。

### 3.3 四 Domain 交換與最小實作
SA：重用固定合法 Source 入口；實際按 locator 取得 K03 及 K00/P00 必要輸入，不重做廣泛搜尋。既有 acquisition 指紋/版本/內容驗證保留；本機原件與受限內容不提交 public repo。提供已知搜尋覆蓋，不聲稱候選全閉合。錯版/錯定位真實呼叫須拒絕，不能直接填 status。
AG：Analyze 在單一 acquisition 內辨識 root 及必要作用域，重用原生 parser 合理部分，不以第一個 root 的欄位填其他 root；輸出定義 occurrence、原生觀測、來源主張與規則引用。多來源 Analyze 接縫消費已產生且同 scope 的分析結果，按證據建候選群及裁決。每個輸入/規則可追溯，錯快照/遺失引用/不一致拒絕，隔離無關有效局部。Game 不需回饋實例才可分析；無循環依賴。
GA：Game 建立可序列化或可重建的 Knowledge View，保留 revision、coverage、上游 analysis IDs、candidate groups、definition occurrences、claims、adjudications、evidence/unknowns。Resolve 支援顯式原生 locator+root 及邏輯候選 selector；短名歧義回候選，不任取第一。Retrieve 支援指定來源觀測、候選群有界共識/差異、有效配置/支付請求。Trace 能從單來源/多來源裁決追到每個 definition occurrence、原始 observation/rule、acquisition 和 locator。App 在禁用 Source/Analyze 的狀況下重用同一視圖，Query/Compare/Verify/Explain 運作。舊明確 P00/K00 單來源查詢仍保留舊語意及相容轉接，不把群組共識當舊單一 observation。
App 行為：Query(K group,C,native agreement) 回50＋observed_agreement＋兩來源；Query(K group,C,effective configuration/payment) unknown；Query(K03,quicksand,native) 回原 token 0、語意/量綱未證；Query(K00,quicksand,native) 回有界未列或 unknown（具證據才 absent）；Compare(K00,K03,C,native) equal 且引用兩證據；Compare(P00,K group,C,native) greater 在相容有界詞法比較下，不能稱有效支付差；Verify 指定來源 C50 支持、C80 否定；群組共識 C50 支持限該集合，effective C50 unknown；Explain 差異與未知理由、各條證據；非法比較（不同角色/資格/單位不相容/錯版）拒絕或 unknown，不使用第一筆。不得從同 script 推同機制，亦不得由 K 主體向 shard 傳播成本。

## 4. 工程驗收矩陣（事前要求，未執行）
固定預期先自 MSRC-01 真實獨立投影（上述固定回傳）及 FACT-02-FW 已驗收證據建立，不由被測輸出生成；保留合法原件環境驗證與公開投影重放的差別。新增真實端到端驗收 + 小量合成控制；以下 M 為本次測例 ID，非正式 Check。開發自測不是獨立真值。
| ID | 類型 | 通過標準 |
|---|---|---|
| M01 | 真實 SA | K00/K03/P00 固定版、三 locator/index/size/hash 與既有分立投影一致；三實際 acquisition，不需再掃1013項 |
| M02 | 真實定義 | K00/K03 各2 root、P00 1 root；root 原名、範圍、位置一致，5 definition occurrences 唯一；不錯把 shard 當主體或 building |
| M03 | 真實身分 | K 主體、shard、P 分立三候選群（2/2/1）；K00/K03 對齊證據及未證資格；P 負例不因同 script/require 混入 K |
| M04 | 真實主張 | C/time/require/script/steel 的原生 token 與區塊、來源、情境、原序/量綱資格一致；K03 差異原生0，K00 有界未列，無有效0或語意抗性推論 |
| M05 | 真實裁決 | K 主體 C50 observed_agreement，兩來源、partial；P C100 observed；相同原生識別非全域唯一；來源差異可列，effective config/payment unknown，原因具體 |
| M06 | 真實 GA/App | 固定同一 view，阻擋 Source/Analyze 後實際 Query/Compare/Verify/Explain（含上述正、反、未知、來源比較、主體與 shard 隔離）；非預存答案 |
| M07 | 反例實測 | 呼叫實際來源入口給錯誤 BuildID/不存在的 member（先以有界清冊核對），觀察實際拒絕/例外；記錄輸入、返回、命令與斷言，不先手造 rejected。effective unknown 由實際 App 呼叫取得，不先手造 unknown |
| M08 | 合成接縫 | 變動原生 token（標明合成），可重放同 ID/不同位置同 bytes/同短名異全名/同 locator 異 hash/同群異值/不同 context/缺欄等最小辨別例；實際走分析/組織/應用，確保非固定答案；合成不冒充遊戲真值 |
| M09 | 完整性與追溯 | 裁決→每個主張/規則/定義→觀測→acquisition/locator；篡改或移除關鍵引用/錯契約、跨版拒絕；反覆重用不累計來源；無關有效知識不受污染 |
| M10 | 相容回歸 | 固定 FACT-02-FW 舊單來源 P/K 四操作及受影響接縫通過；沿用既有獨立預期，不必重跑不受影響全部歷史測試；若調整測試，明示轉接及原因 |
| M11 | 可交付 | 固定工程版本、實際四域產物及交換引用、真實/合成測試原始必要輸出、執行入口、限制、協作及讀回；不公開完整原件、私人路徑或秘密；修正當前公開 R1 協作紀錄中的路徑，保留原固定回傳，不聲稱歷史已刪除 |

工程以一個可運作交付為粒度：先確認固定基準及獨立預期；最小延伸 source/Analyze/root/candidate/adjudication 與 Game/App；實際運行真實 K00/K03/P00、修正普通缺陷、回歸及保存。不限定程式檔案數、資料庫、CLI 指令形式或永久 schema；可由工程端根據原件結構選最小實現。必要新增取件只限實作缺口，已確認的原生證據直接重用。不新開完整 loader 逆向、遊玩、Lua 執行、觀測行為、遊戲修改、全量資料、完整科技樹或新遊戲。不要把所有未證機制當作本版阻擋。若同版原件不可取得則真實驗收未完成，合法公開投影可用於重放，不能冒充新原件測試。工程交付時固定新工作版本與回傳入口；本次已核可工程交付。


工程端依實際資源自主實作、測試及修復，必要時與使用者/研究端討論重大語意、授權或不可解問題。保留實際人機協作、必要原始輸出與限制。有效值未證不得認列 CK010/027；研究端完成正式評估。