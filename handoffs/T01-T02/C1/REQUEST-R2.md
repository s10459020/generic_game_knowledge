# GGK T02｜C1-R2 相容性修復實測
承接 C1-R1 回傳 377d858100f513a8b88f3f20f7dff3ac86ab5878。使用者已核可修復及繼續 T02。原 reader 真實讀取成功；獨立驗證 first_freeze 報 UNSUPPORTED_ZIP_VARIANT。R2 只修正 verify_native.py：單磁碟 ZIP64 EOCD/locator、中央目錄及成員 64-bit 欄位，新增具體錯誤診斷；未確認真實檔案就是 ZIP64。四個原有執行介面、固定 request、reader、runner、consumer 其餘均不變。合成針對性測試14項通過，無須在本機重跑合成。CK004/008、T01/T12 不重做。
## 執行
從 main 本目錄取得同一 commit 的四程式及原 request-riftbreaker-candidate.json；以既有本機遊戲根、repo 根及既有合法 repo 外輸出位置代入。
```
python run_bundle.py --game-root <game-root> --repo-root <repo-root> --private-dir <local-work-dir> --run-id T02-C1-R2 --request request-riftbreaker-candidate.json
```
runner 成功並產生 exchange.zip 才執行：
```
python consume_bundle.py --bundle <local-work-dir>/T02-C1-R2/exchange.zip --private-dir <fresh-existing-local-output-dir> --start 0 --end 4096
```
原 R1 run 不覆寫。實際錯誤直接回傳 stage、exit、原始 JSON code/details（含 EOCD 數值若有），不再對不存在的 exchange 呼叫 consumer。保持完整本機原始紀錄。若 reader 已有效，不重做搜尋、清冊或授權。保持原件唯讀。
## 實際回傳
使用 handoff/arc-06，在 handoffs/T01-T02/return/C1-R2/ 新增結果及短說明。回傳實際使用 commit、來源版本（可直接取得才記，否則未知）、原生定位/occurrence/central index、六步 exit 與可公開原始 stdout、獨立三項比較、重跑、consumer 實際內容範圍及結果。直接輸出必要可公開的事實性原值、型態或未解析狀態、父上下文關係、字面命中及引用位置（以實際來源為準，非摘要代替內容）；保留完整原始內容於合法本機，不把完整 member/base64、受限文字、私人路徑或完整私有 log 提交 public repo。對無法合法公開的部分明示缺口，不新增通路研究。不要猜遊戲語意、預寫答案、遊玩或人工取件。固定程式若仍失敗，記具體診斷及已有效成果，不自行改程式或用同一解析器冒充獨立預期。研究端依 CK005/006/007 驗收，原始保真不等於結構解析完成；不預認 Check、Target 或依賴釋出。
