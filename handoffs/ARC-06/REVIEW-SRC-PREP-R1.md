# ARC-06 SRC-PREP-R1｜研究端正式驗收 2026-12-06

固定回傳 864ed692b6e7657754a557784daec27013cf9971，相對 REQUEST 93e224b4846311810539394625fc06176fe13dce ahead 1 behind 0，僅新增指定回傳目錄六檔。實際核對 main 2a6821e38e542f894b5054fafb57245cc642a7d5、ACTIVE R21 blob 77192f01e94961ae0f8ad4f39547dc8ae0d12eec、AGENTS main/工作分支 5b334eb509861003af4e239d667e00e76f833b93、REQUEST blob 2c0b05082665645322e83d1a830f0a5f0a65aa3a、既有 REVIEW 0fe90e9ae555d7de8b0f2d95e43d71bbeacd1835，INDEX 權威指紋相符。前次 ACTIVE 追溯錯誤未在本次回報重現。回傳六檔實讀：INDEX d443139e2592ee1c32afdace580be06a6db46b39、SOURCE_MAP 56cdbf3662deebd86299f9298647e2daccf54c93、SOURCE_INDEX a6f0638474c0f02c8ee312e315dc6dba2afbe3bb、NATIVE_UNITS_REFERENCES 7b3f60f841de506fb58ecff69b7d8355b8b35dcc、TYPE_NOTES ca87ce01cdf002c6784740c2435a2026c13df1f8、RESULT_EXECUTION 5fc498e9d4609b9b090f4cc44e7c6b7a4d0d1acc。原件唯讀、零人工及未遊玩均為執行端回報，非研究端直接觀測。

## SA1–SA6 實際驗收

- SA1 PARTIAL：AppID 780310、BuildID 22623738、manifest/package list hash 延續既有回報；13容器、74872成員、835同名群組、10個樣本定位可讀；兩原件獨立讀取與同名探針為執行端回報。缺可核對成員 occurrence/完整清冊、實際指令及快照閉合。兩分支與公開回傳版本追溯 PASS，不等於原件獨立重取。
- SA2 PARTIAL：兩種讀取工具對兩個原件 hash 一致是有價值的局部方法證據；Chat 不可直接重算原件。與歷史同 hash 的 research_tree.rt、carbonium_factory.lua、build_carbonium_factory.logic 本次報一行，前次為多行（後二者50/719）；需釐清換行/讀取計數口徑，不能判原件變化。平衡大括號計數不證原生結構。未見完整必要上下文、逐段定位/原件與投影核對、可重跑實際腳本。不能認列保真全通過。
- SA3 PARTIAL：公開回傳有原生路徑、字節/行/括號提示及格式候選，缺可查詢原生單元、父區塊、順序、重複欄位與完整上下文；未證本機索引提供這些能力。未知格式保留正確，不強制 AST。
- SA4 PARTIAL：六筆參照候選含同名歧義及 self.ent 未解；缺實際起點細定位、作用域/文法、目標 locator 及讀取資格；exact path hit 不足證 resolved。plant_biomass_powerplant.ent 指向 carbonium_factory.lua 的異常候選尤其不得當作已證關係。不捏造修正。保留原始回報。
- SA5 PARTIAL：研究端程式重算13容器與目錄分布各74872、列出副檔名分布72575（剩2297未列，非矛盾）、10樣本字節合計665309，與回報相符；數量在核可上限內。實際反覆讀取總量、完整枚舉終點、樣本代表性/未選分母、參照分母、查詢執行、重跑輸出及續接義務不足。不能以10/48或6筆參照稱覆蓋完成。兩次工具錯誤（H/Get-History 名稱衝突、ZipArchive dispose 後讀取）及修正均為回報，缺原始退出碼/stdout/stderr及可重跑命令。無新錯誤觀測。
- SA6 PARTIAL：保留原生格式及規則候選，未擅定語意/loader/有效值，符合責任分界。文法、實際參照解析規則、版本適用與有效來源尚未證；不把缺規則判為規則不存在。

## 分離判定與停止

P-LOCAL PARTIAL（不同於執行端自評 PASS）：清冊分布、樣本定位、原生格式候選、讀取/雜湊方法回報可重用，但必要結構查詢、保真、參照及續接未充分證明。P-ACCESS BLOCKED：Chat 已讀取六份公開回傳，可查清冊摘要及10個樣本 metadata，不能讀此前未指定樣本的原生結構；無已確認合法且實際可用的共同內容通路。執行端未公開原文屬適當保守處理；不以 repo license 或本機/私有位置自動證明轉存權。不宣告已知違法或全域無合法途徑。P-TRUTH 不變，ARC-06 L01–03 PARTIAL，ARC-C02/C05/C06 UNVERIFIED，INT-02-D05 DESIGN-ONLY、INT-02-L02 未完成、INT-03-D02/INT-04-D03 未放行，無新增 CP。

保留新增來源地圖（含 licenses/、conf/、原生資料包及其他候選位置）、六個新增格式/樣本定位及既有原件索引；不重取同類原件、不重複派定位。後續研究端優先設計本機結構化查詢及合法最小事實性投影，必須證明原生結構保真與研究端可核對性，不能以摘要替代；若客觀資訊仍不能合法傳輸，保留 BLOCKED 或另經核可改在本機 AI 端研究。維持本機遊戲資訊限定、零人工、不遊玩、不開發 GGK 本體、不改權限、不新建 repo、不修改正式規劃。SRC-PREP-R1 本輪 PARTIAL，正式停止交付；不自動派發新交付。
