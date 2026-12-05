# GGK｜有效工程交付索引

協作版本：GGK-COLLAB-20261205-R2
索引修訂：2026-12-05-R09
研究基準：2026-12-05 MVP-R1
本檔僅以遠端 main 的版本為權威；是工程交付索引，不是第二份正式研究管理權威，不自動啟動或擴權。

## ARC-06｜R02 supplement-R2 ACTIVE（最小實驗 v1）

- 使用者已核可最小實驗 v1、實作前理解、合法本機獨立原件查證及正式啟用。唯一有效交付 ARC-06-R02 / supplement-R2；不是新 Task。
- 工作分支 handoff/arc-06；交付起始 head 37c9bad34971e93f301fcc3613b48e2fe8134694。
- 固定現行 REQUEST：handoffs/ARC-06/REQUEST-R02-S2.md @ 37c9bad34971e93f301fcc3613b48e2fe8134694（blob 078c98928de5556bd32221cbb8ecc604c997cb75）；固定素材同 commit 的 handoffs/ARC-06/ARC-06-minimal-experiment-v1.zip（blob 5c9127fdad4861c1c9d26a87ccd39c7b0c8c9051；SHA256 fe7749e5a806efbd3850fb3720c104b8c6a77268c50c246f4b0d9e70b756fc2a）。
- 固定前次 REQUEST-R02.md @ f03b96987ae7b39cd7c21dfb5c00a645f5ec7a1d；原 REVIEW-R02.md @ a0aa8b6d052db0c831cb4410a9e5ac0ebae26308；最新 REVIEW-R02-S1.md @ b5842a60e28f95424da51c0284a83be64a6d84e6（blob ac5b2ed3456827f13ea31dea2c9409fde77a35a1）。保留其實際驗收判定；以新 REQUEST 與固定 v1 素材落實已核可補缺，不混用舊執行索引。
- G1：先實讀版本、驗證素材指紋、固定命令、實際 stdout/exit/sidecar；提交前再 fetch 核對，禁止手填觀測。G2：同一待測入口執行12個固定合成案例，與獨立預期逐案比對；未通過不進 G3。G3：原核可切片內 T01–T09，合法本機直接原件查證及獨立驗算，先固定真值再測；真值、公開資格或資源不足如實 BLOCKED/UNKNOWN，保留局部成果，不假結案。自造 fixture 不等於原生遊戲格式。
- 唯一可寫 handoff/arc-06 的 handoffs/ARC-06/return/R02/supplement-R2/。保留原回傳及歷史，不更改固定素材、規則、其他檔案、遊戲、權限。公開資料最小化；禁止私人絕對路徑與受限原件。依 REQUEST 交實際可重跑程式、直接生成觀測、sidecar、逐例證據、結果、限制。
- 歷史回傳 ae98413050c7e321616debc45a40d67f019dc585、0ed1d54df4ea7b3c5b5b88ef25bce1b056c19cbd；R01 REQUEST f8eda47674c1ebcad3d4be50d445257d9bdcab0e、REVIEW cad2d7011b0aa610a9f482041f52baa9afad76ab、補缺回傳 eeb3d54346991ef95bcdbd4f36a08eddcdf37a30 均保留。L01–L03 仍 PARTIAL；不認列結案或 Checkpoint。
- 使用者於執行端明確啟動；實際本機環境、原件合法權限、獨立查證可用性尚須預檢。索引不自動啟動 Codex，不新增 Issue/PR/Release、不合併。

## ISO-PROBE｜停用，歷史交付

- 原工作分支 handoff/isolation-probe、REQUEST commit cce884e336db09f626bfcec90b31ed446a19a93f 保留，非有效交付。
- 隔離探針不再是 ARC-06 或一般驗收前置；無權限變更、無寫入、無執行授權。只有另有具體盲測或安全需要並經核可才評估恢復。
- 休眠歷史分支維持原入口版本，不可當作現行入口；如未來需要恢復，須先同步 AGENTS 並重新核可。

未啟用其他 Task，勿自行執行。遇版本／權威衝突、未授權變更或權限不足，依 AGENTS.md 回報。
