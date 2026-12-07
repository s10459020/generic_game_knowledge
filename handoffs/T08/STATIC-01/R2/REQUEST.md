# T11｜STATIC-01-R2 有界真實原件驗收
研究端已自行修復 STATIC-01-R1，固定本目錄的 STATIC_WIKI.py、VERIFY_STATIC01.py；本端完整 Python 合成回歸 27/27 通過，SYNTHETIC_RESULT.json 明確不是遊戲證據。INDEPENDENT_EXPECTED.ps1 為保留的 R1 獨立直接原件方法，未經本端 PowerShell 實測。沿用 ../CONTRACT.md、main AGENTS.md、原合法本機唯讀範圍。這次 Codex 只執行本機真實驗收，不負責設計、解析器修復或推導有效遊戲語意。
## 執行
從固定 main 交付目錄使用實際合法 GAME_ROOT，不修改候選程式或原件。先執行獨立原件方法，保留其原始 JSON（resources 為有序陣列，不需手動改成舊 EXPECTED 物件）：
```powershell
pwsh -NoProfile -File ./INDEPENDENT_EXPECTED.ps1 -GameRoot "$GAME_ROOT" | Set-Content -Encoding utf8 INDEPENDENT_RAW.json
python ./VERIFY_STATIC01.py --game-root "$GAME_ROOT" --expected ./INDEPENDENT_RAW.json
```
GAME_ROOT 由既有本機環境實際取得，不要求使用者手動提供。確認 PowerShell 成功後才執行 Python，記錄實際命令、順序、退出碼及完整必要 JSON stdout（保存為 VERIFIED.json 或等價實際檔）。驗收應沿用 AppID780310 BuildID22623738 manifest SHA256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37；P/K 分別為 00_win_data.zip 的已知 member、occurrence1，原件 digest a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7 / d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b。若實際來源不同，明示差異，不冒充舊基準通過。對兩個真實樣本核對獨立觀測與候選的身分、版本、位置、四組父區塊、時間、直接資源有序序列、引用、可變查詢、有效值未知及拒絕錯版本/非法 occurrence。不得用候選程式產出的值補獨立預期。若執行失敗或原生格式不適用，返回具體診斷、實際失敗步驟及仍有效部分，不修改固定程式、另做工程或重跑無關研究。若只需正常環境命令適配可自行處理，不改候選邏輯。
## 回傳
沿用 handoff/arc-06 起始 db12b14c876dbadffae63f014b3baebffc33849f，僅新增 handoffs/T11/return/STATIC-01-R2/ 下的原始獨立必要 JSON、實際驗收 JSON、實際版本/命令/退出碼/限制簡述。保留歷史。public repo 僅提交已確認合法可公開必要事實性資訊；完整原件、受限內容、私人路徑/秘密留本機，必要證據無法公開則明示。不遊玩、不觀測、不修改遊戲、不合併或發布，不啟動 T04 A/B。研究端正式裁決 T11 有界首版可用性及 Check，Codex 不自行宣告完整 Task/Target。
