# GGK｜有效工程交付索引

協作版本：GGK-COLLAB-20261205-R2
索引修訂：2026-12-06-R26（R1-S1 已驗收；零啟用交付）
研究基準：GGK TWINMOD v1.2 Core + Planning；M05 已正式生效；零人工執行不變。本索引非第二管理權威，不自動啟動或擴權。

## T02 R1-S1｜已驗收 PARTIAL，停止執行
- 固定回傳 437c8a2cfbca15368f4ac4396f99939cccc85ed5；固定 REVIEW handoffs/T01-T02/REVIEW-R1-S1.md @ 36022716a5a74fafa9bccc941e2acb5e98fba0cf（blob e4ef18fc9f65da7a55f2b30e3720fc5ab4454e51）。
- CK005/006/007 未完成：結構掃描局部有效；block類型計數389不等495，同一解析器比較非獨立結構預期，缺必要值/引用/上下文消費及可核對原始執行輸出。保留有效證據，不宣稱造假或遊戲真值。
- T01 正常結案及 T02/D01 有界本機通路維持。T02 2/5，未結案；下游真實切片依賴未釋出。正式狀態依 Library RECORD。
- 停止重複同型摘要交付；本次不新增 REQUEST、不啟用其他任務。歷史回傳保留，不覆寫，不具新增執行或寫入授權。

## R25 歷史索引（以下全部僅供追溯，非有效授權）
## T01/T02 R1｜已驗收，停止執行
固定回傳 a71ef37cbaad3e0ab0dd077be993b44489dd24ef；REVIEW-R1.md @ 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1（blob d85684cd446d02f4fb637dbafb5f6c8f73bc64b9）。CK001 通過；CK005/006/007 未完成；保留原回傳及所有有效局部。T01 結案、T02/D01 有界釋出以 Library RECORD 寫回及讀回驗收為準。原 R1 不再啟用，禁止重跑。

## T02 R1-S1｜唯一補缺交付（待研究端完成 RECORD 保存驗收及使用者啟動）
- 固定 REQUEST：handoffs/T01-T02/REQUEST-R1-S1.md @ 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1（blob a5f6d9d964c1479f1c5930dcca9d19899b27f4fa）；REVIEW：handoffs/T01-T02/REVIEW-R1.md 同 commit（blob d85684cd446d02f4fb637dbafb5f6c8f73bc64b9）。
- 指定分支 handoff/arc-06；起始 commit 9368dc5177a1e9c246c5a4f91ea4d6bc43f242d1；AGENTS blob 61f866ac0432fe0fabed6ea0b3c13b3adc0b6595；唯一新增回傳範圍 handoffs/T01-T02/return/R1-S1/。
- 僅 CK005/006/007，沿 R1 同一原件及版本，只補原生結構、獨立保真與實際內容消費。不得重新研究授權、重新選樣、全量枚舉、人工取件、遊玩、修改遊戲或正式產品，不擴大公開分發。
- 使用者已核可本交付。研究端完成正式 RECORD 保存驗收後，使用者才於既有本機 Codex 啟動。未收到該啟動前不執行。任何下游 Task 或 Target 不自動釋出。

### R24 原交付（歷史，不再有效）
## GGK T01/T02｜R1 已啟用，待使用者在既有本機 Codex 啟動

- 固定 REQUEST：handoffs/T01-T02/REQUEST-R1.md @ 8d0a69903a81108f46899fb9a295dadf4d2e15d6（blob 42aa3f6c727838627ef2ba882f042758ce580358）；指定工作分支 handoff/arc-06；起始 commit 8d0a69903a81108f46899fb9a295dadf4d2e15d6；唯一新增回傳範圍 handoffs/T01-T02/return/R1/。
- 入口 AGENTS blob 61f866ac0432fe0fabed6ea0b3c13b3adc0b6595；Library RECORD v8，僅 CK001/005/006/007；CK002/003/004/008 已完成。先實際驗證 CK001 通路與本次限定操作，成立才進行 T02 的有界取件；不成立則停止。正式依賴釋出、Check 與 Task 驗收由研究端負責，不由 Codex 宣告。
- 使用者已核可本次交付發布並確認既有檔案研究資格；不重做授權、清冊、歷史研究或已完成 Check，不擴大公開分發。禁止人工取件、遊玩、改遊戲、安裝工具、改正式產品或自選後續工作。依 AGENTS 實際啟動、執行、回傳並讀回；索引本身不自動啟動。無其他有效交付。


以下 R22 原始交付正文全部為歷史追溯，不是新 Task 或現行放行依據。ARC-06 的有效證據由 GGK T01–T04 按現行標準引用；原 INT-02/03/04 之判定只屬歷史。不得自動映射為新授權、完成或重新開工。

## ARC-06｜SRC-PREP-R1 已驗收，PARTIAL，停止執行

- 固定回傳 864ed692b6e7657754a557784daec27013cf9971；最新 REVIEW handoffs/ARC-06/REVIEW-SRC-PREP-R1.md @ 5ade1a2720e0308491be1e9473cbe55fc894ede3（blob 8bc3f8fb20513740bfce4f3b8ae0505a8b91aa9c）。
- 六份核可回傳、R21權威追溯及公開清冊算術一致；保留13容器、74872成員、835同名群組、10樣本及新格式/來源候選之回報。P-LOCAL PARTIAL（SA1–6 尚不足以證完整結構查詢、保真及續接）、P-ACCESS BLOCKED（無已證合法共同內容通路），P-TRUTH 不變。既有原件行數口徑及部分參照未決，不作遊戲語意裁決。
- 研究端接續本機結構查詢與合法最小事實性投影研究，不重複同類定位取件。維持本機遊戲來源限定、零人工、不遊玩、不擴權、不散布受限原件、不開發GGK本體。
- ARC-06 L01–03 PARTIAL、INT-02-D05 DESIGN-ONLY、INT-02-L02 未完成、INT-03-D02/INT-04-D03 未放行；無新增CP。停止本輪，無新執行授權。
- 歷史 REQUEST handoffs/ARC-06/REQUEST-SRC-PREP-R1.md @ 93e224b4846311810539394625fc06176fe13dce（blob 2c0b05082665645322e83d1a830f0a5f0a65aa3a）；工作分支 handoff/arc-06；歷史回傳 handoffs/ARC-06/return/SRC-PREP-R1/。保留，不覆寫，無現行寫入或執行授權。

## ARC-06｜CH3-E02 歷史交付（已驗收、停止執行）

- 固定回傳 54249f9b1a3840b9c15f44ddb40b00f5681488cb；最新 REVIEW handoffs/ARC-06/REVIEW-CH3-E02.md @ 8f56a898f610eb2e74038c4da08ff0e2add72a90（blob 0fe90e9ae555d7de8b0f2d95e43d71bbeacd1835）。
- 六份核可回傳及定位候選保留；ACTIVE blob 回報屬 R17，R19 預檢追溯 FAIL，原因未明。原生完整上下文交換 BLOCKED、授權及有效規則未證，Q1–Q3 PARTIAL。Chat 已接續 CH4 候選分析及合成反例，不認定完整 Guide。不得散布受限內容、不擅改權限或刪除、不要求人工或遊玩。
- ARC-06 L01–03 PARTIAL、INT-02-D05 DESIGN-ONLY、INT-02-L02 未完成、INT-03-D02/INT-04-D03 未放行；無新增 CP。停止本輪，不自動派發新交付。
- 歷史 REQUEST handoffs/ARC-06/REQUEST-CH3-E02.md @ 98bd22fad412fc0640fd032f301688bed97b365f（blob c635934c9e9aa7e51e9dd0b0de870539de6a88ba）；工作分支 handoff/arc-06；歷史回傳 handoffs/ARC-06/return/CH3-E02/。保留，不覆寫，無現行執行或寫入授權。

## ARC-06｜CH1-E01 歷史交付（已驗收、停止執行）

- 固定回傳 23d987be59b14c98b1920a2a53a10c50f9a1c83c；最新 REVIEW handoffs/ARC-06/REVIEW-CH1-E01.md @ 80ff50fa548d1eb98c7d563b3607b77a99ae84e6（blob a4f77ec43522327437d00ed80d81a936df28944c）。
- 已確認九份核可回傳、結構可讀，保留有效局部材料；完整原件獨立核對、合法公開依據、部分搜尋及引用義務仍不足。研究端已接續成本配置、地形資格、研究獎勵與可見性、建造/運作分界推演；不認定遊戲真值或完整 Guide。不得繼續散布受限原件，不擅改權限或刪除。
- ARC-06 L01–L03 PARTIAL；INT-02-D05 DESIGN-ONLY、INT-02-L02 未完成、INT-03-D02/INT-04-D03 未放行；無新增 CP。停止本輪，不自動派發新交付。
- 歷史 REQUEST handoffs/ARC-06/REQUEST-CH1-E01.md @ 57d3cc02200b32702f776656e7bd9b9ad65a1e91（blob 88dedbd2d009259864dad4f3dfad9a755e0e3a22）；工作分支 handoff/arc-06；歷史回傳 handoffs/ARC-06/return/CH1-E01/。保留，不覆寫，無現行執行或寫入授權。

## ARC-06｜R04-STATIC 歷史交付（已驗收、停止執行）

- 固定回傳 83f09e4640f792117f702bf6bf6544f781a232dd；最新 REVIEW：handoffs/ARC-06/REVIEW-R04-STATIC.md @ 096b45c95325f8625dc1b6bd200bf9fa983278db（blob 506873a944dbf7f15157d839ef9be742ef4cc6aa）。
- 交付範圍及版本一致；新定位及觀測回報可重用。實際完整命令/上下文/可獨立核對途徑不足；G01 未知 Steel 卻接受、G03 未知作用階段卻拒絕。未證有界靜態規則追蹤耗盡；禁止遊玩及人工補證。停止本輪，不重複同源摘要，不自動開新交付。
- ARC-06 L01–L03 PARTIAL；INT-02-D05 DESIGN-ONLY；INT-02-L02 真實正例不足、INT-03-D02/INT-04-D03 未放行。無新增 CP；完整 Guide 標準不變。
- 歷史 REQUEST：handoffs/ARC-06/REQUEST-R04-STATIC.md @ 456e1e414819ed7bb806bf77a55ec151e70b5998（blob 6ef5ff0274ea37ab7ed8d269e981ee2fbd632fbf）；分支 handoff/arc-06；歷史回傳 handoffs/ARC-06/return/R04-STATIC/。保留，不覆寫，無新增寫入或執行授權。

## ARC-06｜R03-S1 歷史交付（已停止，以下僅保留證據，不具執行授權）

- 固定回傳 bfa8b4c0a44cd8ac34b72b3bc3e29f707a63670d；最新 REVIEW：handoffs/ARC-06/REVIEW-R03-S1.md @ 912231cb768b484c4eb6d6060a9cd83d35c18ce0（blob 14f06085ab3e87e08b34f6804a2cbf1020e8c083）。
- INT-02-D05 設計用途局部放行：版本與可重取定位、具體問題及有條件預期足供設計，不認定原件真值。ARC-06 L01–L03 仍 PARTIAL，INT-03-D02/INT-04-D03 不放行；INT-02 結案仍須滿足正式 L02/L03。停止同源重複補件，不啟用其他交付，無新增寫入授權。

- 固定補缺 REQUEST：handoffs/ARC-06/REQUEST-R03-S1.md @ 00934820ab0d200e378c48adf65c44b157aba318（blob 0a7306689b0fdaa1d1a71fcc1ef05c0d10b76c36）；分支 handoff/arc-06；歷史回傳範圍 handoffs/ARC-06/return/R03/supplement-S1/，不得覆寫。
- 使用者已核可只補版本追溯及合法可核對原件上下文。不得重跑整套實驗、開發新工具或要求人工取件。保留 R03 原回傳。依 AGENTS 在 Codex 執行端啟動；無法補證則回報阻礙並停止。

### R03 原回傳與驗收

- 固定 REQUEST：handoffs/ARC-06/REQUEST-R03.md @ 91f64557441ae8518582826d24ca963cda9a0928（blob a123b0240dfe42ca71f721e7dc3c6bc7c0500bcd）；指定分支 handoff/arc-06；歷史回傳範圍 handoffs/ARC-06/return/R03/；原 R03 回傳不得覆寫。
- 使用者已要求交付 Codex 自行取得遊戲檔案相關證據，不要求使用者人工取件。新 REQUEST 取代 R02 系列執行要求；不重跑舊合成實驗、不開發共用核心。保留合法唯讀、公開資料限制及獨立驗收。優先 INT-02-D05 局部充分性，缺證據如實回報。依 AGENTS 由使用者在 Codex 執行端啟動；索引不自動執行。
- 固定回傳 d1d0441e71a20189621b3981bcfae118aa59c8b3；最新 REVIEW：handoffs/ARC-06/REVIEW-R03.md @ b7e43d9803c3a7c00e62d60502f051eec2ff8fd1（blob 64c656756600fb4c220a48ecf308786eb985124c）。
- 回傳範圍及條件算術通過；ACTIVE blob 回報錯誤及原件可核對性不足，L01–L03 PARTIAL，D05 暫不放行。保留候選資訊，僅需最小證據補缺，不要求完整 runtime 或新工程。此為 R03 當時判定，現以 S1 最新 REVIEW 為準。

### R02 歷史回傳與失敗（非有效執行要求）

- 工作分支 handoff/arc-06；固定回傳 294ba7b49fc4d22585df67facd319c935b0e0015；固定 REQUEST-R02-S2.md @ 37c9bad34971e93f301fcc3613b48e2fe8134694（blob 078c98928de5556bd32221cbb8ecc604c997cb75）；固定實驗 ZIP 同 commit（blob 5c9127fdad4861c1c9d26a87ccd39c7b0c8c9051）。
- 最新 REVIEW：handoffs/ARC-06/REVIEW-R02-S2.md @ c29da0dc818b768afed0cf070454ed4a0a1d54b8（blob 284381025cbcb170f18c3fb9f927a35dbc11ce42）。
- G1 合成版本/輸出 PASS，整體 FAIL（real sidecar/輸出契約缺）；G2 固定答案 12/12 可重跑，但三反例 0/3，硬編碼及無共用流程，FAIL；G3 依停止條件 BLOCKED/不認列，獨立真值及實際運算不足。L01–L03 均 PARTIAL，無跳過；不認列結案或 Checkpoint。
- R02 已停止，無 R02 寫入授權。其歷史共用核心研究提議已撤回；不得將舊實驗設為 R03 前置。
- 前次 REQUEST-R02.md f03b96987ae7b39cd7c21dfb5c00a645f5ec7a1d、REVIEW-R02.md a0aa8b6d052db0c831cb4410a9e5ac0ebae26308、REVIEW-R02-S1.md b5842a60e28f95424da51c0284a83be64a6d84e6、回傳 ae98413050c7e321616debc45a40d67f019dc585 / 0ed1d54df4ea7b3c5b5b88ef25bce1b056c19cbd，以及 R01 REQUEST f8eda47674c1ebcad3d4be50d445257d9bdcab0e、REVIEW cad2d7011b0aa610a9f482041f52baa9afad76ab、補缺 eeb3d54346991ef95bcdbd4f36a08eddcdf37a30 保留。不得改歷史、規則、權限或遊戲。

## ISO-PROBE｜停用，歷史交付

- 原工作分支 handoff/isolation-probe、REQUEST commit cce884e336db09f626bfcec90b31ed446a19a93f 保留，非有效交付。
- 隔離探針不再是 ARC-06 或一般驗收前置；無權限變更、無寫入、無執行授權。只有另有具體盲測或安全需要並經核可才評估恢復。
- 休眠歷史分支維持原入口版本，不可當作現行入口；如未來需要恢復，須先同步 AGENTS 並重新核可。

僅 T02 R1-S1 為本次條件式有效補缺交付；R1 與其他交付均未啟用，勿自行執行。遇版本／權威衝突、未授權變更或權限不足，依 AGENTS.md 回報。


R26 最終裁決：目前零啟用交付；不得依任何歷史段落開始、接續或重試。