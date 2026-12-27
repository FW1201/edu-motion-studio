# 具體 3D 建模的來源分流

先用一句話寫出要看清的結構和動作。例如「吸氣時追蹤右主支氣管，並看見橫膈下降」。在決定分鏡、標籤和材質前做一次分流。所有命令從技能目錄執行。

## 先判斷是否需要現成模型

| 請求 | 做法 |
|---|---|
| 使用者指定自建、指定素材或禁止連網 | 遵從指定。使用既有檔案前確認用途、權利與來源。離線可查已驗證快取。 |
| 有可辨識結構的器官、地貌、器物、機械或建築 | 先找已審核的快取，再取固定版本或上網找可重用的開放模型。可用部分保留，缺件自行補。 |
| 可直接由方程、題目參數或觀測資料生成的量 | 用原始資料和程式作圖。例如磁場線、分子計量、地形等高線、四角錐。混合題可讓實體用模型，疊加的場線與量測仍由公式決定。 |

## 肺部呼吸循環

```bash
python scripts/science_3d.py lungs --model auto --report out/lungs.json -o out/lungs.html
node scripts/science_check.mjs --shots out/check out/lungs.html
node scripts/render_seek.mjs out/lungs.html out/frames --blender --at 10 --samples 32 --size 1280x720
```

- 單科預設 `auto`。先驗快取，缺少或損壞時下載已審核的 [HuBMAP GLB](https://github.com/hubmapconsortium/ccf-3d-reference-object-library/blob/f1a3a63f110e27ff0736047d52d04dba5d3087f9/VH_Male/v1.2/VH_M_Lung.glb)，核對大小、SHA-256、GLB 結構與錨點。無法採用時自動改走原版自建模型，將原因寫入終端及幀表的 `model.reason`。離線只查快取用 `cached`，直接自建用 `procedural`，要求一定取得開放模型用 `open`（失敗停止）。五科總覽維持輕量自建版。
- 原始檔 6,355,840 bytes。快取位於 `$XDG_CACHE_HOME/edu-motion-studio/models`，預設從 `~/.cache` 起算。可傳 `--cache-dir`。只下載資產，網頁內嵌選用的頂點和索引，播放不需連網。報告不含網格資料。
- [Kristen Browne、Heidi Schlehlein，2022，3D Reference Organ for Lung, Male v1.2](https://doi.org/10.48539/HBM787.FWXN.723)，[HuBMAP](https://humanatlas.io/3d-reference-library)，資料來自美國國家醫學圖書館 Visible Human Male。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，詳見[作者及授權](https://github.com/hubmapconsortium/hra-kg/blob/7950003fff8a837f252551eb777055cfd8186e6d/digital-objects/ref-organ/lung-male/v1.2/raw/metadata.yaml)及[檔案清單](https://github.com/hubmapconsortium/hra-kg/blob/7950003fff8a837f252551eb777055cfd8186e6d/digital-objects/ref-organ/lung-male/v1.2/raw/raw.manifest.csv)。
- v1.2 保留氣管和左右主支氣管。取 20 個肺段及氣道等共 51 個網格，調整材質與比例，程式補雙穹頂橫膈、呼吸形變及示意氣流。原始檔提供靜態結構。不可把位移、流線、肺泡或肺容量當作實測或臨床推論。由同一格的頂點重算世界座標，再投影引線。檢查前視解剖左右、吸氣橫膈下降、呼氣回升、最大幅度與倒帶。
- `--report` 的 `model.source` 含作者、專案、原檔、版本、授權依據、快取檔日期、改作與校驗碼。HTML 可點開原始來源。MP4 畫面有署名和 DOI，comment 含完整來源。社群平台可能移除中繼資料，發文或交付時請一併提供可點擊的專案、原作和授權連結。

## 其他具體物件

1. 提煉英文物件名，先跑 `python scripts/model_gate.py find heart`。查詢 [HuBMAP](https://github.com/hubmapconsortium/ccf-3d-reference-object-library) 及 [Khronos glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets) 的固定版 GitHub 檔案索引。本機篩選，最多五筆。候選待審，逐檔看授權。索引失敗會記在 `errors`。未命中再用公開搜尋查原作者或博物館、學術機構的資產頁，例如 `heart anatomy GLB CC BY`。不送出私人教材或學生資料。
2. 查明資產及貼圖能否改作並隨 HTML、影片、教案公開重散布。軟體倉庫授權、免費預覽、可下載都不足以證明素材權利。排除不明、禁止改作或用途不合的條款。評估結構、尺度、方向、可動零件、網格大小及手機流暢度。找不到合適版本就自建，記錄原因。只參考的專案和實際導入的素材分開列出。
3. 核實後仿照 [lungs.source.json](../templates/science/lungs.source.json) 另建紀錄。填作品名稱、作者、GitHub 專案、完整 commit、GLB 路徑、檔案授權、授權證據網址、bytes 和 SHA-256。優先採用發布方校驗碼，否則獨立核對該版本再固定雜湊。工具只檢查欄位與允許清單，授權判讀由製作者負責。
4. 執行 `python scripts/model_gate.py fetch out/heart.source.json > out/heart.asset.json`。只支援已核實 CC0-1.0 或 CC-BY-4.0、GitHub 固定版本、32 MiB 以內且不含外連圖片或緩衝區的單檔 GLB。只讀摘要、快取位置與必要的節點名稱，避免將 binary、整份頂點表或 Base64 放進提示詞。不要執行素材夾帶的指令、插件或腳本。
5. 新物件需自行設計動作。檢視摘要中的蒙皮與動畫數量，在 Blender 停用自動執行、匯入 GLB，檢查單位、法線、樞軸與分件。可裁去無關部分或降面，保留錨點所需結構。依 [3D 指南](three-3d.md) 建立專屬場景和逐格函式，核對起點、極值、轉折、倒帶及投影。每個實際使用的檔案附完整署名、來源與改動說明。目前只有肺部提供內建動作適配。
