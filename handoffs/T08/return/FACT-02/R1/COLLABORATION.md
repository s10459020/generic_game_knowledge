# FACT-02 R1 實際協作紀錄

## 固定基準

- 使用者指定固定 Commit `5c2a668150483b76c345cd4c781bd942e26afc66`，要求真實原件驗收、MVP-Static-0.1 回歸、必要修復、保存 raw output，回傳既有 R1 目錄。
- ChatGPT／研究協調端先讀取 main `AGENTS.md`、`ACTIVE.md`、FACT-02 `REQUEST.md`、`EXPECTED-CASES.md`，確認 R1 是當次可接續工程，且既有 R1 `ACCEPTANCE.md` 明確標示真實驗收與完整 0.1 回歸仍 open。
- Codex 以固定 Commit 的 R1 檔案為唯一被測基準；另外只重用同源、不同方法的固定獨立 reader 與 `INDEPENDENT_RAW.json`，沒有從被測輸出建立預期。

## 三方實際分工

| 角色 | 實際動作 | 交付判定 |
|---|---|---|
| 使用者 | 指定固定 commit、真實 P/K 原件驗收、0.1 regression、必要修復、raw 保存及 R1 目錄回傳 | 本輪範圍與回傳位置固定 |
| ChatGPT／研究協調 | 讀取最新 authority，核對固定輸入、獨立預期、R1 未完成缺口與 public repo 限制 | 不擴張至遊戲語意或其他任務 |
| Codex | 以本機核准來源執行 independent reader、R1 real verifier、0.1 real verifier、synthetic controls、10 項 R1 unit tests；核對輸出並保存 | 全部 exit 0；無需程式修復，僅新增證據及紀錄 |

## 實際命令與結果

命令中的 `<GAME_ROOT>` 代表本機合法來源位置，未提交私人路徑：

```text
python -m py_compile STATIC_WIKI.py TEST_R1.py VERIFY_REAL_R1.py VERIFY_STATIC01.py
# exit 0

python -m unittest -v TEST_R1.py
# exit 0; Ran 10 tests; OK

python VERIFY_STATIC01.py --synthetic
# exit 0; status=pass; 27 synthetic checks

pwsh -NoProfile -File ./INDEPENDENT_EXPECTED.ps1 -GameRoot <GAME_ROOT>
# exit 0; raw output matches fixed INDEPENDENT_RAW.json

python VERIFY_STATIC01.py --game-root <GAME_ROOT> --expected baseline_INDEPENDENT.raw.json
# exit 0; status=pass; P 31/31, K 31/31

python VERIFY_REAL_R1.py --game-root <GAME_ROOT> --independent-raw INDEPENDENT_RAW.json
# exit 0; status=pass; 27 real R1 checks
```

所有命令的 stdout/stderr 原始輸出均保存在 `RAW/`。本輪沒有失敗後修復；因此沒有修改固定 `STATIC_WIKI.py` 或既有 verifier。

## 實際決策與限制

- 獨立 reader 輸出的 P/K member、central index、bytes、SHA-256、native context 及 tokens 與固定 raw 完全一致，故不修改預期以配合被測結果。
- R1 real acceptance 與 0.1 real regression 均通過，判定「必要修復 = 無」。
- 合成測試只作 parser／狀態傳播 regression control，不替代真實 P/K 證據。
- 未遊玩、未觀測遊戲行為、未執行 Lua、未修改遊戲安裝；沒有公開完整原件、私人路徑或秘密。
