# FACT-02-FW 實際三方協作紀錄

## 固定協作上下文

- 使用者指定固定 Commit `3d1c6aabe78b57fe5445a6504c1534bb14e43856` 的 `FACT-02-FW/REAL-HANDOFF.md`，要求四 Domain 真實原件驗收、必要回歸、必要修復、四域產物、交換證據、raw 與紀錄。
- ChatGPT／研究協調端讀取 main 最新 `AGENTS.md`、`ACTIVE.md`、固定 handoff、四域 `CONTRACT.md`，確認合法本機來源、固定 independent raw、R1／0.1 舊驗收器及 public repo 邊界。
- Codex 依固定工程自主執行實際 reader、FW real verifier、FW synthetic、R1 real／synthetic、0.1 real／synthetic，從實測輸出保存四域產物與交換鏈。

## 三方分工與決策

| 角色 | 實際行動 | 結果 |
|---|---|---|
| 使用者 | 固定基準與交付範圍 | FACT-02-FW 四 Domain real handoff |
| ChatGPT／研究端 | authority、契約、固定預期與限制核對 | 不擴張為完整資料庫或語意推演 |
| Codex | 執行、測試、解析實際輸出、保存產物與 raw、提交讀回 | 所有 gates 通過；不需程式修復 |

## 實際命令

命令中的 `<GAME_ROOT>` 代表本機合法來源位置，未提交私人路徑：

```text
python -m py_compile COMMON.py RIFT_ADAPTER.py ANALYZE.py GAME.py APP.py PIPELINE.py TEST_FW.py VERIFY_FW_REAL.py
# exit 0

python -m unittest -v TEST_FW.py
# exit 0; 10/10

pwsh -NoProfile -File ./INDEPENDENT_EXPECTED.ps1 -GameRoot <GAME_ROOT>
# exit 0; output matches fixed INDEPENDENT_RAW.json

python VERIFY_FW_REAL.py --game-root <GAME_ROOT> --expected FW_INDEPENDENT.raw.json
# exit 0; status=pass; 61/61

# affected legacy regression, using the fixed R1/0.1 verifiers
python -m unittest -v TEST_R1.py
# exit 0; 10/10

python VERIFY_STATIC01.py --synthetic
# exit 0; 27/27

python VERIFY_STATIC01.py --game-root <GAME_ROOT> --expected FW_INDEPENDENT.raw.json
# exit 0; P 31/31, K 31/31

python VERIFY_REAL_R1.py --game-root <GAME_ROOT> --independent-raw INDEPENDENT_RAW.json
# exit 0; 27/27
```

## 實際決策與限制

- 新、舊獨立預期均先固定；未從被測輸出改寫真值。
- 新四域驗收與受影響舊回歸全通過，故必要修復為無；只新增產物、raw、結果及紀錄。
- `RAW/FW_VERIFY_REAL.raw.json` 是實際 verifier 的完整輸出；四域 JSON 是其可公開必要投影。
- 沒有人工取件、遊玩、行為觀測、遊戲修改、Lua 執行或完整原件公開。
