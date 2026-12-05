# ARC-06 公開案例輸入（補缺 R1；不含答案）

本檔固定公開問題、必要輸入、重取方式與判準；不含事前答案或隔離答案對應。

## 預檢與固定來源

- 協作版本：GGK-COLLAB-20261205-R1。
- main commit：`3602fd4bf0bfeda12fda7225d9d61f0f6968f871`。
- main AGENTS blob：`5313979113c92cc915ca785a2c0e262e2b3d97b2`。
- ACTIVE blob：`05a10ba2d9b2cd1c472544ec5a652ee827ea02ea`。
- REQUEST commit：`f8eda47674c1ebcad3d4be50d445257d9bdcab0e`。
- REVIEW commit：`cad2d7011b0aa610a9f482041f52baa9afad76ab`。
- 工作起始交付分支 commit：`c01bc83085da19987a6f1f0fe495cb76ac100e24`。
- 遊戲版本輸入：Steam AppID 780310、BuildID 22623738；執行端必須重新核對。

## 有界義務集合

不是全遊戲分母。本輪只要求以下 10 個義務：

1. `basic_structures` 研究身分、要求與 award blueprint 關係。
2. `basic_energy_production` 研究身分、要求與 award blueprint 關係。
3. 碳工廠 base：身分、建造成本欄位、礦脈要求、converter 欄位、升級參照。
4. 鋼工廠 base：同上。
5. 植物生質能發電 base：身分、建造成本欄位、converter 欄位、能源儲存欄位、升級參照。
6. 能源儲存 base：身分、建造成本欄位、容量欄位、升級參照。
7. 碳工廠 base→Lv2→Lv3 升級參照。
8. 鋼工廠 base→Lv2→Lv3 升級參照。
9. 能源儲存 base→Lv2 升級參照。
10. 明確標記其他建築、其他 DLC、其他模式、runtime 覆蓋與週期規則為未查／未知／排除。

每項均需回報：成功取得、成功解析、已觀測結構、未觀測欄位、適用模式未知與重取定位。不得以 13 個 entry 宣稱全遊戲覆蓋。

## Guide 公開起點與終點

### 正例輸入

- 起點：HQ 已存在；兩個指定研究節點已完成；必要建築可在目前模式選單中使用；持有建造所需資源；植物生質能發電的 converter 輸入可用；目標資源礦脈可用。
- 資源數量：由執行端明示為不少於所選建造步驟的原件成本總和；不得把未知成本補成零。
- 目標：依合法前置建立能源供應、再建立指定資源工廠；以原件的研究參照、`require`、converter/storage 欄位及升級參照核對終點。
- 產能判準：若原件沒有週期時間，僅核對 converter 欄位，不宣稱每秒／每分鐘產能。

### 負例變體

- 缺少指定研究節點之一。
- HQ 不存在。
- 建造資源不足。
- 生質能 converter 輸入不可用。
- 資源工廠要求的礦脈不可用。
- 使用錯誤 ZIP entry 或未核對的同名候選。
- 只有局部路徑失敗；不得推成全域無解。

### 未知例

- runtime 載入覆蓋優先序未證實。
- 適用模式／DLC 未由靜態原件確定。
- converter 週期與實際運作時間未取得。
- 完整研究樹、其他建築或第二獨立來源未查。

## 發放規則

建構端只可取得本檔、SOURCE_REGISTER、OBSERVATION、RERUN 與公開探針；事前答案、逐步驗算、隔離樣本及私有對應不得公開。L03 條件尚未成立。
