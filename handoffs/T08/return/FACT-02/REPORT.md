# T08/T11 FACT-02 回傳報告

## 範圍

本回傳以遠端 main 固定的 KFIX 0.1 為基礎，提供 FACT-02 0.2 的 bounded native service：

- 保留 Query，回傳 `service_version=FACT-02-0.2` 與 `contract_version=MVP-Static-0.1`。
- Compare：僅在同一遊戲來源修訂、native default configuration、同一欄位角色下比較；數字只做 exact decimal token，文字只做 exact native token。
- Verify：只核對結構化 claim 與單一原生 token；支援、矛盾、unknown、ambiguous 分開。
- Explain：回傳原生欄位、父區塊、行號、來源及引用追蹤；不把 require、building_time 或 Lua reference 解釋成遊戲語意。

未執行遊戲、未執行 Lua、未修改遊戲安裝、未做完整系統研究。

## 固定輸入與實際來源

- 起點：branch `handoff/arc-06` commit `dd2dc50e93152439debf50896dca24532c5e436c`。
- 固定程式：`handoffs/T08/FACT-02/STATIC_WIKI.py` blob `822a48769228ad1de8786298eeb2a6e7bcbf55f1`。
- 固定契約：`handoffs/T08/FACT-02/CONTRACT-01.md` blob `d9891e467071481cc66b9058876e423b600eb170`。
- 固定獨立原件預期：`handoffs/T08/FACT-02/INDEPENDENT_RAW.json` blob `db0951c7af8ab91d769b6fe09445022ecafd3074`。
- 獨立讀取器：`handoffs/T08/FACT-02/INDEPENDENT_EXPECTED.ps1` blob `cae76432fd3bff8ec5e9f9733c2e24ec9461999e`。
- 實際來源修訂：AppID `780310`、BuildID `22623738`、manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`。
- P 原件 SHA-256：`a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7`；K 原件 SHA-256：`d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`。

## 實測結果

`VERIFY_FACT02.py` 以本機實際 ZIP 來源執行，27/27 checks 通過：

- Query P/K：兩者 `ok`，版本欄位及原生定位保留。
- Compare：carbonium `"100" > "50"`；steel 因 K 未觀測為 `unknown`，未當成零；building_time `"10" = "10"`；require `"headquarters" = "headquarters"`；反向 carbonium 為 `less`。
- Verify：正確 claim `supported`；錯誤原生 token `contradicted`；K steel 缺欄 `unknown`；effective claim `unknown`。
- Explain：P carbonium 回傳 line 27 與 building_cost 父區塊；K steel 缺欄回傳 `unknown`，不宣稱不存在。
- 負例：錯 BuildID `rejected`；不支援欄位 `rejected`；effective Compare `unknown`。
- 獨立 PowerShell/.NET ZipArchive 讀取器重讀固定來源，確認 P/K member、bytes、central index、SHA-256、建造時間及資源 token。

詳細機械結果見同目錄的 `RESULT.json`；原始固定預期另存 `INDEPENDENT_RAW.json`。

## 限制與停止

本交付只覆蓋 FACT-02 指定的 P/K 實際材料及固定欄位。原生 token 不賦予單位、值域或 runtime 意義；effective payment、condition semantics、construction time unit、Lua effects 均保持 unknown。依 ACTIVE 唯一有效交付完成後停止，不延伸 Guide、GGK 或完整遊戲系統研究。
