# GGK T02｜C1 真實原生讀取（R1）
當次工程：復用固定 C1 原生讀取接縫。已完成 CK004/008、T01/T12 不重做。CK005/006/007 只取得本輪實際證據，不先宣告完成。原歷史選樣已存在：00_win_data.zip::gui/hud/action_menu.gui，occurrence 1，固定 request 如本目錄 JSON。C1 已有合成測試，不需重跑合成或交換 canary。若實際來源不匹配或不支援，回傳原因及仍可用證據，不擅改原件或固定程式。
## 操作
使用 main 此目錄的四份 Python 原始程式（與已保存 C1 相同），取至合法本機工作位置；原有 handoff/arc-06 分支用於回傳，不改歷史成果。以已知遊戲根、既有 repo 根及合法 repo 外工作目錄替換參數（不需要使用者提供路徑）。
```
python run_bundle.py --game-root <game-root> --repo-root <repo-root> --private-dir <local-work-dir> --run-id T02-C1-R1 --request request-riftbreaker-candidate.json
python consume_bundle.py --bundle <local-work-dir>/T02-C1-R1/exchange.zip --private-dir <existing-local-output-dir> --start 0 --end 4096
```
執行兩輪 freeze/read/compare；讀取與獨立直接 ZIP 解析須一致。consumer 由本機執行者實際取得內容，而非僅宣告讀取成功。若 runner 因真實錯誤停止，保留 stage/exit/實際 stdout、必要診斷及成功局部，不為失敗額外擴權。完整 native/expected/rerun/execution/consumed 留於合法本機位置，不公開完整包。C1 內部的 private_dir 是本機輸出目錄要求，並非新私有跨端通路。
## 回傳
在 handoff/arc-06 新增 handoffs/T01-T02/return/C1-R1/RESULT.json 或等效原始輸出及短說明；回傳實際使用的 main commit、程式/請求、來源版本或未知、原生定位、occurrence、實際 stage/exit、各比較結果及重跑一致性、consumer實際切片的範圍和結果、兩個字面查詢的實際命中位置/次數/必要可公開的事實性值與引用上下文。對可公開的必要短片段或精確原始事實可直接交換，不只回傳摘要/hash；不發布完整 member/base64 或含私人路徑的完整 execution log。若部分內容不可公開，提供可查核的本機獨立查證結果和具體缺口，不做通路研究。保留真實原始輸出，不手填虛構數字。字面命中不等於有效引用，semantic_status=unparsed；父子階層、語意型態和有效引用尚待研究端依內容進一步設計。
## 判準
CK005：實際定位、內容、位置、查詢及必要上下文；本階段未解析結構仍不算完整。CK006：獨立直接讀取、先 freeze、兩輪結果及實際錯誤/未知，僅原始保真，不冒稱結構真值。CK007：合法消費者實際選取及取得內容；可核對實際操作及可用內容，不以摘要代替。研究端依實際證據判定局部釋出、剩餘工作及 RECORD。無新 Task、無新遊戲行為觀測或修改、無新授權。
