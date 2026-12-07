# FACT-02-FW 四 Domain 真實原件驗收

## 基準與範圍

本輪以固定 Commit `3d1c6aabe78b57fe5445a6504c1534bb14e43856` 的 `FACT-02-FW/REAL-HANDOFF.md` 執行，使用固定工程 `861665884c86794dfd0e0ca03fe684c32b75e887`。依最新 main `AGENTS.md`／`ACTIVE.md`，只做 FACT-02-FW 指定的 Source→Analyze→Game→App 真實 P/K 有界驗收及受影響回歸。

## 實測

- 固定獨立 reader：PowerShell 7.7.0 / .NET 11.0.0，exit 0；重新產出的 raw 與固定 `INDEPENDENT_RAW.json` 一致。
- 四 Domain real verifier：`python VERIFY_FW_REAL.py --game-root <GAME_ROOT> --expected FW_INDEPENDENT.raw.json`，exit 0，61/61 checks。
- 新框架 synthetic：`python -m unittest -v TEST_FW.py`，exit 0，10/10。
- 舊 R1 synthetic：exit 0，10/10。
- 舊 R1 real：`VERIFY_REAL_R1.py` exit 0，27/27。
- 舊 MVP-Static-0.1 real：`VERIFY_STATIC01.py` exit 0，P 31/31、K 31/31。
- 舊 MVP-Static-0.1 synthetic：exit 0，27/27。
- 所有完整 stdout/stderr 已保存在 `RAW/`，未裁切；hash 見 `RESULT-FW.json`。

## 四 Domain 產物與交換

- `DOMAIN/SOURCE.json`：實際 Acquisition Result 的合法公開投影，含 revision、archive/member/occurrence/central index/bytes/digest、source spec、request、ID；原件 bytes 留本機。
- `DOMAIN/ANALYZE.json`：實際 Analysis Result，含 observations、mapping rules、claims、unknowns、上游 acquisition ID。
- `DOMAIN/GAME.json`：實際 Knowledge View，含定義、P/K objects、claim/observation/source chain。
- `DOMAIN/APP.json`：實際 Query/Compare/Verify/Explain outputs。
- `EXCHANGE.json`：由實際 verifier output 抽出的 SA／AG／GA upstream IDs、App upstream knowledge ID、隔離 patch checks 與 trace checks；不是預存答案。
- 四份 Domain 產物均可由 `RAW/FW_VERIFY_REAL.raw.json` 重新對照。

實際 P 原件 SHA-256：`a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`；K：`d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`。App 隔離測試阻擋 ZIP 與 Analyze 呼叫，實際由預建 Knowledge View 重用於多項操作。

## 修復與協作

所有 gates 均通過，必要修復為無；未修改固定工程、獨立預期或遊戲安裝。三方實際協作、命令、退出碼與決策見 `COLLABORATION.md`。

## 限制

本輪不公開完整原件、不執行遊戲或 Lua、不觀測行為、不推導 effective payment、條件語意、時間單位或機制；不宣稱完整遊戲知識庫、跨遊戲泛化或 TG16 完成。
