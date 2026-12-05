# ARC-06-R02 supplement-R1｜第二次研究端驗收

2026-12-05；MVP-R1 / GGK-COLLAB-20261205-R2。
固定回傳 ae98413050c7e321616debc45a40d67f019dc585，相對 a0aa8b6d052db0c831cb4410a9e5ac0ebae26308 ahead 1/behind 0，僅 R02 八檔更新，全部實讀。歷史保留。判定 PARTIAL，不結案，無跳過。

- 協作版本 FAIL：REPORT、RESULT、SOURCE_REGISTER 的 main f429fd92653baef171e4b4e3aacc987496a12cdf 正確，但 ACTIVE blob 11a4cae0ac51f80155ff52226ace8dbed20375c6 是 R05；固定 main 實讀為 R07 blob 899e1c34d8140d19da8f8b89768252f6668ce16d。須核對實際載入及提交前預檢，不能僅更正字串。
- L01 PARTIAL：新探針確有讀文字、關鍵字搜尋、比較三組 signature，但 manifest 只匹配 appid 或 buildid，package list 只查非空，未提取版本或解析列表；結構判斷僅 regex，research 無條件成立，引用僅計數，未循語意參照。Key-Signature 使用 -replace 's',''（刪字母 s 非空白），不是欄位級比較。雜湊是文字解碼再編碼非原始 bytes；研究樹 hash 相對前次變動且未說明。OBSERVATION 含 target_entries/independent_arithmetic 等，實際腳本輸出 entries/entries_read，matrix 是布林而非 PASS 字串，不能由 RERUN 指令生成所交觀測；未含十項斷言。錯誤訊息亦可能洩露本機路徑。保留局部讀取登錄，不認證重跑。
- L02 PARTIAL：兩步材料帳本 150/20 → 50/0 → 0/0 算術正確（以前提值為限），已有正例骨架，仍無逐負例固定輸入及逐例實際結果、覆蓋義務對照；不宣稱 runtime 可達。
- L03 PARTIAL：未提供逐值原件欄位定位、獨立原件查證及可重跑斷言。研究端無本機原件；不能確認遊戲真值。10 assertions 仍為聲明。
- 公開路徑：八份現行回傳實讀及常見絕對路徑樣式掃描未見私人路徑，前次具體問題已修正；歷史仍可見，不改歷史。原件公開資格仍須核對。

建議停止重複盲目派發；先建立小型固定驗收接縫：用合成 fixture 直接重跑真實探針，校驗輸出契約、原始 byte hash、錯誤/未知/反例；此僅證工具行為，不能替代本機真值。再於原切片選最小可證案例，以直接原件定位及獨立驗算取得合法證據，實際命令生成同一格式觀測。若原件不可供獨立核對，保留缺口並由使用者選合法渠道。不得擴張範圍、要求啟動遊戲或秘密封存。此 REVIEW 不授權重派或新增研究 Task。

ARC-06 未結案，Architecture 9/14、10%；全案 16/45、2/35 CP 不變，不認列 C02/C05/C06。研究端只做遠端文件、程式靜態核對及材料算術，未實機重跑。