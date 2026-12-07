# GGK｜AI-Native Framework R3

2026-12-08｜正式規範。依使用者核可 AI-Native R3 方向建立。適用後續 GGK 工作及新交付；既有交付維持原契約，回傳後適配。補充並於重疊處取代 Architecture R2 與 FACT-02 Framework R1 的通用設計；原有有界工程契約、證據、驗收紀錄依當時版本保留。不改 TWINMOD 採用、Task、Check、Target、權重、來源授權或既有正式判定。規範成立不等於工程實現或 AI 遵從性實證。

## 1｜AI 使用入口與權威

GGK 是由 AI 讀取、遵守、操作及逐步建構的遊戲分析知識框架，不是必須由特定程式接管推理的軟體產品。使用者提供合法 Source（遊戲、版本、可用位置、資格、授權與限制）以及最高層 Guide（初始條件、目標、限制）；亦可提出 Wiki 問題。AI 依本規範發掘、分析、建構、驗證、推導、補證及保存，具體工作可由人員與 AI 協作。現有合法本機靜態原件真值政策不變；不遊玩、觀測行為、修改遊戲、公開受限內容或將 AI 常識當作遊戲真值。使用者未提供的初態不可補成事實；必要時詢問或明示假設。框架規範由 GGK 管理權威維護，個別遊戲定義在受控文法下演進；AI 可直接執行已授權普通工作，不新增逐筆人工核可。重大通用文法、目的、授權變更仍依正式契約核可。

採用「AI 可讀規範＋結構化資料＋可替換工具」：純自然語言難以一致儲存，固定引擎限制自主研究；前者可供解釋、後者可輔助計算但均非唯一權威。Working Environment（WE）是存取、組裝、工作狀態、恢復及驗證工具，非第五 Domain。仍須完成既定 TG16 可運作參考實現、TG17 異質實證等標準。現行 `/ggk/readme.md`、config、research、tasks、record、planning、collaboration 為管理權威；本文為專門的通用框架規範。歷史候選不能自動取得規範權威。

AI 啟動：讀取本規範→讀取指定遊戲 manifest、適用定義及合法來源描述→讀取 Guide/Wiki 需求及已有成果→判定重用、缺口、合法操作及預期交付。不必事前全讀全遊戲；只讀必要資料集、引用與定義。若規範缺失、版本不明或存取不足，保留缺口，不猜測或繞過。可用自然語言、程式或其他合法工具完成操作，但交付內容須符合下文。

## 2｜四 Domain × 五責任

| Domain | Specification | Structure | Processing | Interface | Content |
|---|---|---|---|---|---|
| Source | 資格、合法範圍、快照、原生定位及搜尋充分性 | SourceDefinition、Snapshot、Locator、SearchRecord、Acquisition | 探索、描述、定位、搜尋、取得、保真核對 | SA 取得及補證 | 來源、清冊、搜尋及原生取得結果/合法引用 |
| Analyze | 解析、映射、證據、適用性、裁決 | Observation、AnalysisRule、Mapping、Claim、AnalysisResult、Gap | 解析、理解、映射、推導、裁決 | AG 語意分析交換、反向原生需求 | 觀測、分析規則、映射、有據主張、未知 |
| Game | 共通知識文法、具名定義、量綱、適用性及不變量 | Definition、Object、Property、Relationship、Mechanism、StateDefinition、共用情境及證據 | 組織、驗證、檢索、追溯、組合、評估 | GA 知識存取及需求 | 遊戲專屬定義、實例、可重建知識視圖 |
| App | Wiki/Guide 問題、答案與充分性、路徑驗證 | Question、Goal、StateSnapshot、Constraint、KnowledgeDemand、ApplicationResult | 需求分解、查詢、比較、解釋、推理、驗證 | 使用者需求與結果、反向補證 | 已有問題、假設、求解、未決義務及答案 |

五責任非20個實體元件。各域必須有可定位的適用規則、資訊形狀、合法處理及供需語意，不強制服務、DB、固定程式語言或每責任一檔。共同語意契約先於個別遊戲；Source 不裁決語意，Analyze 持有主張裁決，Game 維持定義與主張引用/投影（不可第二次獨立改寫同一主張），App 持有問題特定的推導與假設，不改遊戲真值。StateDefinition 屬 Game，實際/假設/推導 StateSnapshot 與 Transition 可由 App 按問題保存。請求可反向，建構仍 Source→Analyze→Game→App。

## 3｜正式儲存、識別及版本契約

### 3.1 載體及入口
規範使用 UTF-8 Markdown；新結構化內容使用 UTF-8 JSON object/array 或 JSONL（由 manifest 宣告），不依賴專屬執行器。JSON 禁止重複 key、NaN、Infinity；字串需保留原生 token，不使用浮點近似替代原始精度。不同檔案可分批或分域；預設邏輯位置 spec/、games/<game-id>/{source,analyze,game,app}/、workspace/，實體位置由 manifest 定位，可引用 Library、固定 GitHub 工程或合法本機。不得為路徑一致而搬移、複製大量原件或公開受限內容。舊格式可透過固定相容映射只讀承接，不能宣稱原資料天然符合新 schema。

Manifest（schema `ggk.manifest.r3`）必含：id、scope（遊戲識別）、frameworkRevision（本規範 `AI-Native-R3`）、sourceSnapshots（來源快照引用陣列）、knowledgeRevision（具名不可混同遊戲版本的知識基準）、datasets（每項含 domain、kind/record schema、encoding、location、revision、status、可查核內容引用或完整性摘要）、definitions（定義資料集引用）、references（可解析引用索引）、compatibility（舊格式、適用性及限制）。候選與已接受資料集須分開，manifest 不宣告未知部分已完整。工作狀態另存，不是知識真值。

所有新增可交換記錄採 `ggk.record.r3` 外框：`id, schema, kind, scope, context, status, qualification, content, inputs, evidence, coverage`；id 非空且在 scope 唯一，kind 取下文具名類型，schema 為外框版本。context 為 object（至少 sourceSnapshot 或明示 common/not_applicable，另按需要含 mode、nativeVariant、knowledgeRevision、time/event、assumptions 等）；inputs、evidence 為引用陣列，無適用引用可空但須有理由且不能用於無證事實；coverage 為 `{state,demandRefs,limits}`；status 與 qualification 獨立。具體內容欄位見 §4–7；可選擴充放 `extensions` 命名空間，不可代替必填語意。資料集內不同 kind 按各自 content 驗證，不允許自由 role 代替 definitionRef。

Ref 為 `{scope,id,revision}`（revision 指被引用產物版本）；外部 AssetRef 為 `{location,revision,digest?,selector?}`，固定 commit/path/blob 或合法本機 locator；不同種類明確標記。不以檔名作語意 ID。ID 可用 `<scope>:<kind>:<local-id>` 或既有穩定 ID，引用須解析到同一作用域及適用版本；跨 scope 只允許明確共享定義或有據映射，不自動合併同名對象。原生來源快照、框架修訂、定義/映射規則版本、知識修訂、工程版本與 App 情境分開。來源更新不必改同一語意 ID；歷史版本不覆寫。

操作 status：ok/error/rejected/unsupported/ambiguous/unknown；qualification：observed/candidate/supported/unknown/conflict；presence（值/關係時必填）：present/unobserved/absent/not_applicable；coverage.state：partial/sufficient_for_named_demand/unknown。absent 須有證據，not_applicable 有適用規則；零不是缺失，未搜尋不是查無，查無不是語意不存在；unknown 不等於 false 或0，衝突不可默默取一，ok 不表示完整或真確。supported 必須說明支持何主張（如原生宣告而非有效行為）。引用存在不證實原件內容；hash 不證合法性、載入優先或語意。

## 4｜Source（S）

新記錄 kind 與 content 必填（共用外框另計）：
- `source.definition`: sourceType, allowedOperations, qualificationBasis, format/locatorScheme, accessBoundary；不把某一遊戲檔案結構固定成通用 Source。來源提供資格由使用者/合法政策確立；AI 僅能在已授權範圍探索。
- `source.snapshot`: sourceDefinitionRef, gameVersion, sourceRevision, identityEvidence, accessStatus；以實測或明示未知記錄，不以猜測版本補值。
- `source.locator`: snapshotRef, nativeAddress（可巢狀 archive/member/occurrence/index/block/line 等）, identityEvidence, ambiguity；適用時保存 bytes/hash，重名須保留候選，不能自動選第一。
- `source.search`: snapshotRef, locatorRefs 或明確 scope, methodRef（含版本）, selector, coverageBound, hits（引用或可核對投影）, unsearched, limits；完整掃描與部分掃描分開。正負結果均按價值保存。
- `source.acquisition`: snapshotRef, locatorRef, operation, resultRef 或合法內容, nativeContext, integrityEvidence, diagnostics；保留必要原值、型態、父上下文、順序、重複與參照，缺失及不可讀明示。

Processing: Discover/Describe/Locate/Search/Acquire/Verify；操作按實際需求、合法存取、方法、範圍與完成條件。先檢索已有來源及搜尋結果，僅相容方法、snapshot、selector、覆蓋足夠時重用；獨立驗證或上下文必要重讀不視作浪費。SA: `AcquireRequest(scope,snapshotConstraint,selector,allowedOperation,neededContext,completeness)`→source.acquisition 或有據失敗；Analyze 不自行繞過 Source 再開原件。原生讀取可共用成熟工具，Source 不決定遊戲欄位有效語意。

## 5｜Analyze（AN）

- `analyze.observation`: acquisitionRef, nativeLocator, nativeKey/token, sequenceOrOccurrence, parentContext, observationLimits。只記直接觀測，保留未解析值。
- `analyze.rule`: ruleId/version, ruleKind（parsing/structural/semantic_mapping/derivation/adjudication）, applicability, inputs, procedure, targetDefinitionRef（若有）, validation, failurePolicy。自然語言規則可用，須可核對；程式須有同一版本化規則依據。
- `analyze.mapping`: observationRefs, ruleRef, targetDefinitionRef, bindings（角色、分組、值及情境）, outcome, limits。規則/目標不適用不能造合法主張。
- `analyze.claim`: definitionRef, mappingRefs 或明示既有裁決方法, assertion（對應 §6 的 kind/content）, applicability, qualificationBasis, conflictRefs。證據不足保留 candidate/unknown；已證字面方向不等於已證實際機制。
- `analyze.result`: questionOrDemandRef, observationRefs, mappingRefs, claimRefs, gapRefs, validationRefs；可只供應有界局部。
- `analyze.gap`: demandRef（若有）, missingKnowledgeOrSource, attemptedMethods, reason, nextEvidenceOrStopCondition。

Processing: Parse→Interpret→Map→Derive/Adjudicate（按需要，不是固定流水線）；核對原生保真、規則版本/適用性、語意、獨立證據與反例。語法成功不證語意；同源重述不算獨立。已有分析足夠則直接重用；新規則先有證據、適用性與反例，若超出共通文法留缺口。AG: `AnalyzeRequest(acquisitionRefs,ruleRefs,question,requiredQualification)`→analyze.result；Game 消費共同語意、定義引用、主張與覆蓋，不依賴 ENT/ZIP 解析或原生 key。Analyze 可先使用共同語意及遊戲定義候選，不要求已有 Game 實例；未解的語意保留於 Analyze。

## 6｜Game（G）知識文法

### 6.1 定義、共用類型與擴充
`game.definition` content: definitionId, definitionRevision, knowledgeKind（object/property/relationship/mechanism/state）, meaning, applicability（主體類型/情境/版本）, valueOrRoleSpec（型別、值域、基數、參與角色、量綱/單位、比較政策按類型）, validation, uncertaintyPolicy, provenance。Definition ID+revision 唯一，與具體遊戲實例分離；通用知識種類固定於本規範，遊戲專屬定義可按實際需求新增。新定義先以 candidate 保存，具來源、語意、適用條件、正反未知與相容性核對；既有合格定義內的新增事實可自主驗收，不逐筆向人核可。若新定義符合通用文法並經必要獨立審查，可納入遊戲 registry；若改通用類型/不變量，提出規範缺口及替代候選，依正式決策。未登錄定義的內容留 Analyze 候選，不進有效 Game 推理。legacy role 只讀相容映射不准用於新貢獻。

Quantity（數量值）：`{token, numeric, quantityKind, dimension, unit, basis, resourceRef}`。numeric 為可證精度的數字或十進位字串，無法證明則 null；quantityKind 如 declared_token/amount/capacity/rate/duration 等，無證為 unknown；dimension/unit/basis 未知明示 unknown，不由名稱猜測。資源種類不相容不得混加；容量、週期數量、速率分開；只在相同角色及相容單位/條件下比較或計算。Classification 使用具名定義及可核查成員/衍生規則，不隨意貼標籤。Context 支援版本、原生變體、世界/玩家/實例、模式、時間與有效條件，不能隱式默認全遊戲適用。Evidence 指向 Analyze 主張/觀測及 Source locator；不能只以對話結論代替。

### 6.2 五種知識記錄
- `game.object`: definitionRef, semanticId, name/aliases, nativeIdentityRefs, variantRefs, identityQualification。未解析引用不是已證實體；同名不證同物。
- `game.property`: definitionRef, subjectRef, value（型別及必要 Quantity）, presence, analysisClaimRef；按定義核對量綱、基數與情境；未證有效值不得填入有效值。
- `game.relationship`: definitionRef, participants（role/ref 陣列）, groupRef（必要時）, attributes, presence, analysisClaimRef；核對角色、方向、基數、適用性。多方配方/資源轉換分組不得拆散；未解析 participant 標示引用候選。直接與衍生關係分開，保留衍生依據。
- `game.mechanism`: definitionRef, applicability, parameters/participants, conditions, behavior, effects, timing, constraints, evaluationSupport, analysisClaimRefs。條件至少可區分布林/比較/存在/具名條件，效果至少可表達增加、減少、賦值、建立、移除、啟用、停用、轉換；具體遊戲尚未知者用具名 unknown，非空 effects 即無效果。保留公式順序、量綱、取整、例外、時序/分支/並行/機率與共享約束（適用時），未支援求值不等於不合法。可讀描述、局部可求值表達式與有效世界規則分開；只有已證條件及效果才能推演世界狀態。無需強制 AST 或固定求解器，數學/邏輯表達可用任何有明確可核對語意的格式，須標記表示法版本。
- `game.state_definition`: definitionRef, variableId, ownerScope, valueSpec, initialization, allowedTransitions, invariants, analysisClaimRefs。實際/假設/推導 snapshot 由 App 管理，機制與狀態定義不得因求解分支被改寫。

Game Build: 消費已裁決 Analyze 主張，驗證定義、身分、引用、角色、量綱、情境、分組、資格及一致性；Game 保持原分析引用，可建立只讀可重建 projection，不能另立競爭主張權威。Resolve(selector,scope)、Retrieve(subject,definition/context/filter,coverage)、Trace(ref)、Compose/Assess(knowledgeRefs,conditions) 為 GA 語意，不是強制 API。相容知識可供多次 Wiki/Guide，不必重新分析原件；查詢資訊不足向 Analyze/Source 提出 demand，App 不直讀原生格式。

## 7｜App（A）與最高層 Guide

- `app.question`: userRequest, goalRefs, initialStateRef 或 unknown, constraints, gameScope/versions, requiredEvidence, successCriteria。Wiki 支援 Identify/Inspect/Search/Compare/Relate/Explain/Verify；Guide 目標、初態、限制及必要充分性由使用者需求形成，不預設攻略。
- `app.goal`: goalCondition, stateScope, parentGoalRef（如有）, constraints, successTest。分解出必要中間條件與知識義務，不強制固定 goal 數量。
- `app.state_snapshot`: stateDefinitionRefs, values, provenance（initial/observed/assumed/derived）, branchId, timeOrEvent, knowledgeRevision, unknowns；推導分支隔離，不能覆寫實際玩家狀態。未知或未覆蓋的效果不能假定維持不變。
- `app.transition`: beforeRef, mechanismRef, parameterBindings, preconditionResult, effects, afterRef, qualification, verificationRefs；條件、成本、時間、共享約束、狀態效果與例外明示；無足夠知識不得標支持。
- `app.demand`: questionRef, goalRefs, requiredKnowledge（definition/subject/context/qualification）, reason, knownRefs, missing, sufficiencyCondition, statusDetail（open/satisfied/blocked/superseded）；去重時保留所有相關目標，按新知識重新評估，不只因有記錄即完成。
- `app.result`: questionRef, knowledgeRevision, usedKnowledgeRefs, assumptions, goalEvaluation, routeTransitionRefs 或 Wiki answer, resultKind, unresolvedDemandRefs, verificationRefs, limits。Guide resultKind: feasible（完整有據路徑）、infeasible_proven（指定範圍充分不可行證明）、not_found（實際範圍未找到）、insufficient_evidence（缺證）、conditional（明示未證前提）；Wiki resultKind 為 supported/partial/unknown/conflict 並說明適用性。可行不等於最優，不要求全遊戲或所有路徑；隨機可行與保證成功分開。

App 處理：理解需求→界定初態/目標/限制→檢索 Game→分解必要義務→有據推理與候選路徑→逐步驗證→回傳可理解結果與未決。若需要缺失知識，向 Game/Analyze/Source 反向請求；不以外部常識、未證規則或生成敘事補齊。AI 可以自行推理，GGK 不強制自研 solver；仍須有獨立可核對的規則與驗算，不把生成答案視為驗證。

## 8｜完整工作方式及跨 AI 儲存/交換

兩條互補流程：來源導向（在合法範圍主動發掘未知概念、機制與關聯並保存）；Guide 導向（目標→必要知識→既有 Game→Analyze→有界 Source 補證→正向建構→重新推導）。每次先載入固定 manifest、適用規範/定義與必要既有資產；只補缺口，合法必要重讀獨立記錄；對有價值的搜尋、觀測、映射、知識、負面結果及需求增量保存。停止依指定需求充分性、資源及合法限制，不為維持進度虛構資料。可先保存有據局部，不要求四域一次完整。

新交付 `ggk.contribution.r3`：id、scope、baseManifestRef、frameworkRevision、sourceSnapshotRefs、definitionRevisionRefs、changes（按 domain、kind 分組的新增/修訂 record；修訂含 priorRef、reason，不覆蓋歷史）、unresolvedRefs、verificationRefs、executionRecordRef。交付可引用已固定檔案而非複製內容。接受方獨立讀回、驗證、逐項決定接受/拒絕/部分/候選；發布新的 manifest/knowledgeRevision 時明確保留未受影響內容。重送相同 ID+相同內容為 no-op；同 ID 異內容拒絕或形成有據版本修訂/衝突，不默默選值。候選、已接受、過期/失效分開；來源、映射、定義或需求變更依引用追蹤實際影響，保留無關成果；尚無自動失效工具時由 AI 有據核對，不假稱已具備自動化。禁止用 JSON 格式合法直接證明內容真確。重要實際協作紀錄依 collaboration，區分直接觀測、自述、補記，不要求私有推理或全量逐字稿。

驗收三層：A 格式/引用（外框、kind 必填、型別、scope/版本、定義、引用、唯一性）；B 語意/證據（原件/父上下文、映射、定義適用、原值、量綱、條件、分組、獨立真值、未知與衝突）；C 實際使用（另一合法 AI/程式實際讀取、按規範建構、重用、推導、拒絕錯誤、保存讀回、重複提交及受影響回歸）。A/B/C 不相互替代；驗收需區分測試合成與真實證據。新規範採用不等於 Check/Target 達成。

## 9｜既有資產承接及驗收邊界

保留 R5 固定基準 d4986086c6d3df52ecdf8a6da7389c37d50dfba6，workspace-state.json blob f5cac6a269c5d4df9dc31dc64fcebf47e64216f3、workspace.js blob 5cc8102eae86607b1c7adf2085628b89d6b84cb8；112主張、44對象（含來源引用）、2原生表達式規則、30來源、25搜尋、13未知、11需求、34操作與全部既有分析/應用及歷史固定版本保留。相容映射按原 role 精確識別、保留原值/情境/資格/引用，不把原生字串升格為共通語意。歷史 55 筆未被 catalog refs 覆蓋的主張應補 MSRC-02、G01 來源索引；規則需補 progress/unified 等引用，修正目錄100/快照112差異，不重做原件研究。歷史候選保留原狀，資料遷移不自動增加成果計權。新 manifest 先引用固定 R5，舊格式適配可讀且明示限制，不允許新寫入沿用自由 role。

有據案例：Connector L40 distribution_radius 5 僅原生觀測，未證單位/有效傳遞；P00 out energy 100/K00 in energy 20 僅宣告方向與 token，缺相容量綱、週期、有效定義、網路、供料、阻塞及仲裁，不能推出淨80或持續運作；construction progress=duration/limit 僅在相容量綱且 limit>0 下局部求值，branch true 不證世界完成。18有方向資源列、8相鄰觀測、32科技宣告關係等保留其原始資格；不把科技 award 當實際解鎖。完整 Guide 未證。現行 CROSS-AI-ENERGY-R1 固定交付 8b1db9c2610f2b3f4aba50755b65924dbde0ae9b 保持原契約，回傳後按本規範適配，不要求中途重跑。

後續驗收：以相同實際資料驗證定義、語意映射及格式/引用、再讓另一 AI 直接讀取規範及新資料完成新問題；測試錯版本、缺定義/引用、非法量綱、分組遺失、未證有效值、重複/衝突及真實應用。已有工作環境可輔助，但不把其回歸當作規範遵從實證。既有成果軌六 Aspect/22 Target、19 Task/71 Check 維持；依原 TG07/08/20/09/10、TG04/05/06/19、TG11/12/13、TG14/15/22、TG16/17/18 評估。未執行全量歷史重驗、不提前宣告完整框架或跨遊戲成功。

## 10｜承接來源

- `/ggk/GGK-AI-Native-Framework-R3-candidate.md`（核可研究方向及原始候選）。
- `/ggk/GGK-FACT-02-framework-R1.md`（原正式有界規格）、`/ggk/GGK-Architecture-R2.md`（正式前版）、`/ggk/Architecture/domain-contract-research-20261206.md`（G3/MC1/ST1/AN1/USI1/DC1 等歷史研究，非整份升格）、`/ggk/DEMAND-R1.md`、`/ggk/MVP-Guide-Dependency.md`、現行管理文件及 collaboration。
- 固定 R5、MSRC-02 R2、G01 R2、能源 R1–R3、Dependency、Unified、Mechanism、Progress、Composition、Goal、WE1–5 及當前 CROSS-AI 交付。後續承接清冊提供可查核引用，不重新核可歷史證據。正文定義為 R3 正式規範，具體相容遷移、驗證工具及跨 AI 實證仍依實際交付評估。
