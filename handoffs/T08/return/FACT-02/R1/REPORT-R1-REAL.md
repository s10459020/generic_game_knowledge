# FACT-02 R1 真實原件驗收與 0.1 回歸

## 結果

以固定 Commit `5c2a668150483b76c345cd4c781bd942e26afc66` 為基準，R1 工程檔案未需程式修復；新增 raw output、結果索引與實際三方協作紀錄。

- R1 真實驗收：`VERIFY_REAL_R1.py` exit 0，`status=pass`，27 checks，0 failures。
- MVP-Static-0.1 真實回歸：`VERIFY_STATIC01.py` exit 0，P 31/31、K 31/31。
- R1 synthetic unit regression：10 tests，exit 0，OK。
- STATIC-01 synthetic controls：exit 0，27 checks，0 failures。
- 固定獨立 reader：PowerShell 7.7.0 / .NET 11.0.0，exit 0。
- independent reader 重新產生的 raw 與固定 `INDEPENDENT_RAW.json` 完全一致。
- 實際 P 原件 SHA-256：`a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`。
- 實際 K 原件 SHA-256：`d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`。

## 保存內容

- `RESULT-R1-REAL.json`：機械化結果、固定輸入、版本、退出碼、check counts、raw SHA-256。
- `COLLABORATION.md`：使用者／ChatGPT 協調／Codex 的實際分工、命令與決策。
- `RAW/`：未裁切的原始 stdout/stderr 測試輸出。
- 固定 R1 程式與 verifier 未複製改寫；可由基準 Commit 直接讀回。

## 邊界

本輪只做 FACT-02 R1 P/K 真實來源驗收與 MVP-Static-0.1 回歸。未執行遊戲或 Lua，未做有效支付、條件語意、時間單位或機制推演，未公開完整原件或私人路徑。合成輸出僅為控制測試，不取代真實證據。
