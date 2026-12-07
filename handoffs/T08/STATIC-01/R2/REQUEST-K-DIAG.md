# K 結構診斷（僅取得資料）
沿用已核可 MVP-Static-0.1 與固定 R2，不修改任何程式或遊戲。使用 main 本目錄 DIAG_K.py（與原 STATIC_WIKI.py 同目錄）及既有合法 GAME_ROOT 執行：
```
python DIAG_K.py --game-root GAME_ROOT
```
將實際 stdout 保存 K_DIAGNOSTIC.json，記錄固定 main commit、實際命令（不含私人路徑）、Python 版本、退出碼及必要錯誤。只取得 K 原件的相同版本/指紋、根與 BuildingDesc 計數、區塊範圍、父子鏈、相關身分及 default 配置候選。若診斷失敗回傳實際結果，不修改程式、不猜測原因、不另找其他樣本。若需要額外原件上下文，交由研究端判斷，不公開完整原件或受限內容。
回傳分支 handoff/arc-06，起始 dd55a1cf80f6df5cfd2c0784eb34de33fddaef3d，僅新增 handoffs/T11/return/K-DIAG/ 下 K_DIAGNOSTIC.json 與 REPORT.md。保留歷史；不重跑 P、獨立驗收或其他研究，不修復、不合併、不發布。研究端取得實際診斷後自行修復。public repo 僅提交已確認可合法公開必要事實性投影，私人路徑及原件留本機。
