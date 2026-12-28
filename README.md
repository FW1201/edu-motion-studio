# edu-motion-studio

> 教學動態影像工作室：用「程式碼」做教學動畫影片與互動教材的完整產線 Skill。腳本與分鏡 JSON → **分鏡體檢（反投影片評分）** → 方向板選風格（可貼**參考影片「照這支做」**）→ 風格寫成可檢查的 tokens → 畫面自我修正 → 自然配音與讀音檢核 → 素材（截圖、配樂，選用 **Gemini Omni 生成影片片段**）→ 字級字幕對齊 → 混音、渲染與出處標註。
> A cross-platform agent skill for teachers: from idea to a narrated, captioned, code-rendered teaching video or interactive lesson.

> **舊名 `code-animation-explainer`**（v3 改名）。舊網址會自動轉到這裡；已安裝舊版的人請看下方「從舊版升級」。

很多人在教「用 Claude 寫程式做動畫」，但大多只示範操作。這個 skill 把背後的**製作邏輯**打包起來，讓 Agent 像導演一樣一步步帶你完成，每個階段都有看得到的成果讓你確認。

支援 6 種教學動畫流派（動態圖解、動態文字、資料敘事、互動模擬、3D 空間、粒子生成），可輸出影片或互動教材；中文配音內建讀音檢核，連聲調唸錯（猜→踩）都抓得到，避免 AI 唸錯字。

[自然科 3D 與 Blender 比較](#自然科-3d-實驗與動畫錨定) · [數學動畫與互動解題](#數學動畫與互動解題)

## 從教科書、參考圖到可操作的課

可以直接交代教學目標與參考範圍。

> 用這本地理課本第 2 章教國二學生看坡度。先找出定義、圖例和常見誤解。參考我附的圖，只借構圖和留白。開頭用 Vox 剪報放大證據，中段讓學生改變 3D 山體的等高距，再問地形有沒有改變。保留原有的畫面設計和來源標示。

| 你給的材料 | 技能會做什麼 | 你可以檢查什麼 |
|---|---|---|
| 課本 PDF、掃描講義 | 依目錄、指定章節或頁碼讀取，列出定義、圖表、算式和練習，先核對原頁 | 逐章 `lesson-brief.md`、頁碼與圖框、`facts.md` 和課程草案 |
| 喜歡的參考圖 | 估計主體位置、留白、色群，挑選要借用的部分，回到原風格卡試排 | 原圖分析、採用理由、同一題的三種構圖。預設只借構圖 |
| 課堂互動 | 五種數學、五種自然科講義可插入練習，提供提示、解說和跨章續讀 | 單檔 HTML、捲動閱讀或 SCORM 1.2 單一 SCO。地理可另做分站探索 |
| 已核准展示的證據圖 | 用原來的 `vox-paper` 分開處理主圖、紙材、標題、圈註和來源 | 全景與局部特寫、橫直版、可拖曳重播的網頁和影片 |

[教科書與參考圖操作](skills/edu-motion-studio/references/textbook-design.md) · [練習、地圖與 LMS](skills/edu-motion-studio/references/classroom.md) · [兩章示範課與題庫](examples/classroom/) · [Vox 分鏡範例](examples/vox/)

### 快速試做

從儲存庫根目錄執行以下指令。數學與科學示範使用自製兩頁 PDF，視覺參考取自本專案的手寫樣張。示範已預先核對兩章與各範本的對應。新教材仍須核對題目、條件和習題答案。

```bash
python -m pip install numpy sympy "PyMuPDF>=1.25,<2" "Pillow>=11,<13"
python examples/classroom/build.py out/mini-course
python skills/edu-motion-studio/scripts/vox_collage.py examples/vox/storyboard.json -o out/vox.html
```

用瀏覽器開啟 `out/mini-course/study.html`、`out/mini-course/map.html` 或 `out/vox.html`。3D 需要 WebGL。`study-scorm.zip` 用於學習平台測試。請用新目錄重新建置。只用原有功能時，毋須安裝 PDF 或圖像套件。

### 換成自己的教材和參考圖

```bash
python skills/edu-motion-studio/scripts/textbook.py book.pdf --list
python skills/edu-motion-studio/scripts/textbook.py book.pdf --only ch02 -o work/book
python skills/edu-motion-studio/scripts/image_reference.py reference.png -o work/pic
python skills/edu-motion-studio/scripts/science_3d.py contours --style cinematic-3d --reference work/pic/profile.json --borrow layout,spacing --practice -o out/terrain.html
```

沒有目錄可用 `--pages 2-6` 或手訂 `--sections`。掃描頁可選裝本機 Tesseract 和對應語言包，加 `--ocr chi_tra+eng`。遇數值或短行會再用另一種版面設定辨識，保留差異供核對。`--borrow` 可選 `layout`、`spacing`、`palette`，色調只影響底色與表面。用於分析的圖和整本教材都留在備課區。要直接展示原圖，另核對授權後指定素材。OCR、題型及視覺重量都是估計值，請對照原圖。

### Vox 動態拼貼

[![Vox 紙上地理，哪一側比較陡？](examples/vox/preview.png)](examples/vox/)

同一份分鏡可比較 `field` 的地理手帳、`press` 的印刷版面和 `archive` 的檔案剪報。全景先看問題，特寫放大同一張圖的指定位置。支援紙片組裝、前後景視差、落地輕震與碎紙散開。署名與教學文字獨立排字，原圖不套濾鏡。這條路線在本機運作，不需綁定廣告平台。[查看 Vox 編排規則與參數](skills/edu-motion-studio/references/vox-style.md)

```bash
npm ci --prefix skills/edu-motion-studio/scripts
npx --prefix skills/edu-motion-studio/scripts playwright install chromium
node skills/edu-motion-studio/scripts/lesson_review.mjs out/vox.html out/qa --portrait --step 1
node skills/edu-motion-studio/scripts/render_seek.mjs out/vox.html out/vox.mp4 --size 720x1280 --fps 24
```

影片需 ffmpeg 和繁體中文字型。此例只示範動效，旁白稿在分鏡檔。要配音請沿用工作室對時與混音流程。抽查圖、疊影與 `review.json` 可用來找出越界、疑似重疊及停留區段。

## 四種實際畫面

| 手寫解說 • 光合作用 | 3D 建模 • 等高線 |
|---|---|
| [![手寫解說](examples/showcase/sketch.png)](examples/showcase/sketch.png) | [![Blender 地形](examples/showcase/terrain.png)](examples/showcase/terrain.png) |
| **皮影戲 • 鷸蚌相爭** | **數學藍圖 • 橢圓的兩條焦半徑** |
| [![皮影戲](examples/showcase/puppet.png)](examples/showcase/puppet.png) | [![數學概念藍圖](examples/showcase/ellipse.png)](examples/showcase/ellipse.png) |

[查看四張原圖與重製方式](examples/showcase/)。手寫與皮影用程式繪製。3D 山體用 Blender Cycles 算圖，等高線由同一座山的網格計算。數學藍圖用兩色標出焦半徑，動點移動時下方量尺同步變化。

### 數學、理工與地理如何選擇畫風

可直接說「同一個題目先給我三種不同構圖的方向板，再照選定的畫風出片」。技能會沿用既有的分鏡體檢與美術流程，從 25 張風格卡或客製設計挑選方向。內建單科指令支援下列卡片，其餘風格依原產線客製。

| 指令 | 可直接指定的 `--style` |
|---|---|
| 數學 `math_lesson.py` | `math-dark`、`blueprint`、`whiteboard`、`chalkboard` |
| 自然科與地理 `science_3d.py` | `cinematic-3d`、`blueprint`、`low-poly` |

互動講義保留調參、作答等控制。用 `render_seek.mjs` 出片或取樣時，自動切換到專用影片構圖，保留讀數與標註。主體位置、字體、標尺、材質與動作依所選風格調整。詳見[學科畫面設計規則](skills/edu-motion-studio/references/lesson-design.md)。

**v3 新增**：
- **分鏡體檢**：寫動畫程式之前，`slideshow_risk.py` 用 6 個維度（重複、裝飾性畫面、沒有理由的運動、鏡頭意圖、文字為主、電影感撐不起來）替 `storyboard.json` 打分，`variation_check.py` 抓出景別重複、全片靜態、沒有高點、空話描述、hero 沒貫穿等 11 種問題。分數不過不准進方向板——「很像 PPT」在分鏡階段就擋下。
- **Taste profile 三旋鈕**：畫面變化、運動強度、資訊密度（1–10），依年級給預設值；每幕畫面字數上限跟著密度走。
- **交付承諾**：老師講解、資料敘事、操作示範、互動教材…在提案時鎖定，做不到要先問，不會默默降級成字卡＋配音。
- **參考影片分析**：貼一支喜歡的影片（本地檔或網址），`ref_analyze.py` 抽出鏡頭切點、平均鏡頭長、節奏、每鏡頭動態類型、色盤、響度起伏、語速與關鍵幀總覽圖，變成方向板第四套邏輯「照這支做」：保留節奏與結構、換成你的主題與風格。
- **25 種風格卡**（新增 9 種）：像素 8-bit、動態排版、低多邊形、電影感 3D、復古終端、產品 UI、玄底泥金＋紋樣演進、資料實體化／物理沙盒、毛氈黏土。
- **Three.js 決定性 3D**（`three-kit.js`）：可拆解模型、分階段組裝、X 光透視、環繞運鏡；同一時間點渲染兩次畫面一致（測試以 PSNR ≥ 45 dB 驗證）。
- **配樂節拍格線**：`bgm.py --beats`（另有 8-bit `--mode chip`），`BEAT(n)／SNAP(t)` 錨點，`build_captions --beats` 讓切點踩拍。
- **Remotion 範本**：`style_to_remotion.py` 把同一張風格卡、分鏡、字幕轉成 Remotion props。
- **API 設定精靈**：`setup_keys.py` 開網頁拿 key（ElevenLabs、Gemini）、在自己的終端機貼上、立刻驗證、錯誤翻成中文。
- **AI 影片素材（選用）**：`omni_gen.py` 用 Gemini Omni 生成短片段（Interactions API），預設只估價、同意後才生成；同一段提示詞走快取不重複花錢，`--style` 把風格卡的色盤與禁忌寫進提示詞。
- **風格配方庫**：12 類外部配方對應到風格卡，附教學精選案例。
- **自動測試與 CI**：25 張風格卡、lint、分鏡體檢、字幕與節拍同步、參考影片分析、逐格渲染與 3D 決定性都有測試。

**風格系統**。風格不再是一段形容詞，而是一張機器可讀的**風格卡**：
- **參數層**：色彩、字型、版面、材質、動態、運鏡、聲音、素材、手寫感。`style_apply.py` 把它套成 `tokens.css／tokens.js`，每一幕只能用 token；`style_lint.py` 抓出寫死的色碼、字型、字級、easing。
- **風格語法**：辨識特徵、易混淆界線、原生招式（附適合的教學內容）、運鏡詞彙、媒材陷阱、變化空間。讓每一幕「像這個風格」，而不只是「用了這個風格的顏色」。
- **素材對齊**：照片、圖示、插畫透過 `assets.js` 自動依風格處理（水墨風照片轉水墨、藍圖風轉線稿、手寫風圖示重畫成手繪線），標籤、數字、引文、強調用同一組 class、外觀跟著風格切換。
- **手寫感**：Rough.js（Excalidraw 背後的手繪引擎）包成 `sketch.js`，seed 固定、可逐筆畫出；老師在 Excalidraw 畫好的圖可以直接匯入做成動畫。

內建 25 種教學風格（★ 為 v3 新增）：

| | | |
|---|---|---|
| Vox 紙張拼貼 `vox-paper` | 資料新聞 `data-journal` | 黑板粉筆 `chalkboard` |
| 白板講解 `whiteboard` | 手繪草圖（Excalidraw 式）`sketch-board` | 扁平幾何 `flat-geo` |
| 等距資訊圖 `iso-infographic` | 藍圖工程 `blueprint` | 剪紙皮影 `puppet-shadow` |
| 水墨 `ink-wash` | 深底數學 `math-dark` | 繪本水彩 `picture-book` |
| 雜誌撞色 `magazine` | 圖形統計 `isotype` | 實機錄影（重繪）`living-screencast` |
| Neon Circuit `neon-circuit` | ★ 像素 8-bit `pixel-8bit` | ★ 動態排版 `kinetic-type` |
| ★ 低多邊形 `low-poly` | ★ 電影感 3D `cinematic-3d` | ★ 復古終端 `retro-terminal` |
| ★ 產品 UI `product-ui` | ★ 玄底泥金 `lacquer-gold` | ★ 資料實體化 `data-physics` |
| ★ 毛氈黏土 `felt-craft` | 自訂：複製一張卡改 | |

預覽（同一段內容套不同風格）在 [`skills/edu-motion-studio/assets/styles/previews/`](skills/edu-motion-studio/assets/styles/previews/)。

![Vox 紙張拼貼風格板](skills/edu-motion-studio/assets/styles/previews/vox-paper.jpg)

v3 新範例（[`examples/`](examples/)）：
- [`kinetic-type-synonyms`](examples/kinetic-type-synonyms/)：跟／對／給 近義介詞，9:16 動態排版。
- [`lowpoly-water-cycle`](examples/lowpoly-water-cycle/)：低多邊形 3D 水循環（three-kit）。
- [`pixel-quiz-interactive`](examples/pixel-quiz-interactive/)：像素風闖關測驗，同一頁可出影片也可讓學生點選。

![v3 新風格卡](skills/edu-motion-studio/assets/styles/previews/pixel-8bit.jpg)

它來自一支實際做完的影片《用程式碼拍動畫：Claude 做教學動畫的底層邏輯》（7 分 48 秒，Vox 解說風），完整腳本、分鏡與字幕放在 [`examples/`](examples/claude-opus-animation-explainer/)。

## 自然科 3D 實驗與動畫錨定

> 「讓學生從側面看山，再把鏡頭轉到正上方。等高距設 200 公尺，幫我標出哪裡最陡。」
>
> 「說到『橫膈』才讓它下降，第二次提到『呼氣』時讓肺回縮。輸出互動網頁和幀表。」

![由合成山體求出等高線，標籤跟著三維目標移動](examples/science-3d/contours.png)

| 科目 | 可直接生成的模型 | `--value` 參數 | 觀察問題 |
|---|---|---|---|
| 生物 | `lungs` 半透明肺部、分支氣道與橫膈 | 呼吸幅度 20–100%，間隔 5 | 吸氣時橫膈往哪裡移動？ |
| 物理 | `magnet` 磁偶極場、磁力線與探針 | 終點距離 1–2.5 倍，間隔 0.1 | 距離加倍，理想偶極場強剩多少？ |
| 化學 | `reaction` 氫和碘的鍵結重組 | 反應組數 1–3 | 重組前後氫、碘各有幾個原子？ |
| 地科 | `quake` 震源、震央、P 波與 S 波 | 震源深度 5–20 公里 | 深度如何影響波的到時差？ |
| 地理 | `contours` 立體山形、水平切面與等高線 | 等高距 100–300 公尺，間隔 50 | 等高距固定時，線密和坡陡有什麼關係？ |

### 產生講義、驗收與輸出

從 repo 根目錄執行。產生網頁只需要 Python，離線開啟用支援 WebGL 的瀏覽器。驗收與影片輸出需 Node.js 22+、Playwright Chromium 和 ffmpeg。

```bash
python skills/edu-motion-studio/scripts/science_3d.py --list
python skills/edu-motion-studio/scripts/science_3d.py --gallery -o out/lab.html
python skills/edu-motion-studio/scripts/science_3d.py contours --value 200 -o out/map.html --report out/map.json
npm ci --prefix skills/edu-motion-studio/scripts
npx --prefix skills/edu-motion-studio/scripts playwright install chromium
node skills/edu-motion-studio/scripts/science_check.mjs --shots out/check out/map.html
node skills/edu-motion-studio/scripts/render_seek.mjs out/map.html out/map.mp4 --gl
```

開啟 `out/lab.html` 切換五科。拖模型旋轉、拉滑桿改實驗值、點章節回到對應動作。左右鍵逐格移動。每個動作對應起始幀、世界座標、標籤與鏡頭角度。影片使用生成時的實驗值和視角。預設 16 秒、30 fps，用 `--sync examples/science-3d/preview.json` 可改成 10 秒、24 fps。

### 具體建模先找開放模型

> 「做一段肺部呼吸循環，半透明顯示氣道，吸氣時讓橫膈下降。附模型來源和授權連結。」

技能先查已驗證的快取，再上網找能合法改作和公開分享的模型。只缺部分結構時自行補上，找不到合適版本時自行建模並說明原因。磁場線、數學表面和等高線仍按公式或資料生成。

![HuBMAP 肺部模型第 300 格，右主支氣管標記與 Blender Cycles 光影](examples/science-3d/lungs-hubmap.png)

上圖與單科 `lungs` 採用 [HuBMAP CCF 3D Reference Object Library](https://github.com/hubmapconsortium/ccf-3d-reference-object-library) 的 [3D Reference Organ for Lung, Male v1.2](https://doi.org/10.48539/HBM787.FWXN.723)，Kristen Browne、Heidi Schlehlein（2022），[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。取肺段與氣道，調整材質、比例，補上橫膈、氣流與呼吸形變。動作為教學示意。

```bash
python skills/edu-motion-studio/scripts/science_3d.py lungs --model auto -o out/lungs.html --report out/lungs.json
node skills/edu-motion-studio/scripts/science_check.mjs out/lungs.html
python skills/edu-motion-studio/scripts/model_gate.py find heart
```

| 單科肺部選項 | 行為 |
|---|---|
| `--model auto`（預設） | 優先快取，缺檔或損壞時下載約 6.36 MB，校驗失敗或斷網時自建 |
| `--model open` | 必須取得通過校驗的開放模型，否則報錯 |
| `--model cached` | 離線查快取，無可用版本就自建 |
| `--model procedural` | 直接用原本的自建示意模型，不讀快取、不連網 |

五科總覽維持自建版。HTML 內嵌網格，可離線播放，並附原始檔、專案與授權連結。MP4 保留畫面署名和來源中繼資料，社群貼文也請附來源。重用可以減少重複建模，效益取決於審核、降面和綁定動作的成本。其他具體物件可查詢 HuBMAP 及 [Khronos](https://github.com/KhronosGroup/glTF-Sample-Assets) 候選，需逐件審核和客製動作。詳見[來源紀錄、快取與新增模型](skills/edu-motion-studio/references/model-sourcing.md)。

### 何時用 Blender 提高畫質

想看肺部輪廓、山脊陰影或原子表面的反光，可以說「幫我用 Blender 算一張吸氣末的畫面，和原版比較，保留右支氣管標籤」。下方比較圖保留初版講義構圖和自建肺部，現版的地形細節與排版見頁首樣張。自建肺部可加 `--model procedural`。以下是同一幀的實際截圖，左欄用 WebGL，右欄用 Blender Cycles 處理模型光影。兩欄共用原本的鏡頭、標記和幀表。

![第 330 格的等高線、肺部和分子，左欄 WebGL，右欄 Blender Cycles](examples/science-3d/blender.png)

`--blender` 支援 `contours`、`lungs`、`reaction` 單科頁面，可輸出 PNG 和 MP4。安裝[含 Cycles 的 Blender 4.0 以上版本](https://www.blender.org/download/)，將執行檔加入 PATH，或把環境變數 `BLENDER_PATH` 設成執行檔的完整路徑。互動講義、磁力線和地震波沿用 WebGL，不需安裝 Blender。

```bash
python skills/edu-motion-studio/scripts/science_3d.py lungs -o out/lungs.html
node skills/edu-motion-studio/scripts/render_seek.mjs out/lungs.html out/preview --gl --at 11 --size 1280x720
node skills/edu-motion-studio/scripts/render_seek.mjs out/lungs.html out/cycles --blender --at 11 --size 1280x720
node skills/edu-motion-studio/scripts/render_seek.mjs out/lungs.html out/lungs.mp4 --blender --samples 32 --size 1280x720
```

先比較兩個資料夾中的同一幀，再決定是否跑最後一行。Cycles 逐格計算光線，CPU 上可能每格花數秒。可用 `--from 8 --to 9` 試算一秒估時。詳見[採樣、對位與驗收](skills/edu-motion-studio/references/science-3d.md#blender-離線算圖)。

### 讓動作跟著旁白

用[模擬逐字稿](examples/science-3d/)試跑。範例中的 `nth: 2` 指定第二次出現的「呼氣」，對應第 360 格（從第 0 格起算）。

```bash
python skills/edu-motion-studio/scripts/science_3d.py lungs --sync examples/science-3d/voice.json --timeline examples/science-3d/timeline.json --vo examples/science-3d/mock-vo -o out/lungs.html --report out/lungs.json
```

實際配音請換自己的字幕幕表和逐字稿，渲染時加 `--audio mix.wav`。詳見[自然科 3D 指南](skills/edu-motion-studio/references/science-3d.md)，另含心臟雙循環、電磁感應、晶格溶解、板塊隱沒、地形剖面等 **15 種需客製的分鏡**。五個模型的教學假設列在講義及指南內。

## 數學動畫與互動解題

> 「用正四角錐解釋二面角，底邊 6、高 4。保留輔助線，讓學生轉到截面觀察，最後驗算角度。」
>
> 「用橢圓上移動的點，讓學生先猜兩條焦半徑的和會不會變。我要能離線使用和修改長半軸。」

![正四角錐的截面與二面角](examples/math-lesson/pyramid.png)

| 題型 | 可調參數 | 學習目標 |
|---|---|---|
| `ellipse` | 長半軸 a | 用兩條焦半徑驗證距離和不變 |
| `pyramid` | 錐高 h | 以正交投影與截面建立二面角 |
| `derivative` | 切點橫座標 a | 從差商極限求拋物線切線斜率 |
| `quadratic` | 水平線高度 k | 用交點判斷實數解個數 |
| `sequence` | 項數 n | 把兩份逆序排列的等差數列疊合求和 |

講義採用預測、建構、推導、驗算四步。可拖曳時間軸、修改參數、作答或還原。每個可選值都經 SymPy 驗算，教師報告另存精確答案。HTML 可單檔離線播放，不需要安裝 Blender。預設匯出 24 秒、30 fps 的影片。

```bash
python -m pip install sympy
python skills/edu-motion-studio/scripts/math_lesson.py --list
python skills/edu-motion-studio/scripts/math_lesson.py examples/math-lesson/pyramid.json -o out/pyramid.html --report out/answers.json
python skills/edu-motion-studio/scripts/math_lesson.py ellipse --seed 42 --style chalkboard -o out/ellipse.html
node skills/edu-motion-studio/scripts/math_check.mjs out/pyramid.html out/ellipse.html
node skills/edu-motion-studio/scripts/render_seek.mjs out/pyramid.html out/pyramid.mp4
```

驗收和 MP4 使用上方相同的 Node.js、Playwright 與 ffmpeg。可選 `math-dark`、`blueprint`、`whiteboard`、`chalkboard` 四套風格。複製[範例題](examples/math-lesson/)並修改 JSON 即可指定數值。重用同一 `--seed` 可重現練習。完整參數範圍與單位見[數學動畫指南](skills/edu-motion-studio/references/math-animation.md)。

設計參考 [EduLab](https://github.com/wy51ai/edulab)、[AI 3D Animator](https://github.com/matinsizen/ai-3d-animator-skill) 與 [Inkworks](https://github.com/Moh4696/inkworks-skill)。使用者無需另外安裝這三個技能，參考版本與用途見 [NOTICE](NOTICE.md)。

## 核心觀念

**影片是時間的函數**：每一格畫面只由「現在是第幾秒」決定。語言模型不必會畫圖，只要寫出「第幾秒、哪個東西、移動到哪裡」，交給瀏覽器逐格畫出、再由 ffmpeg 編成影片。

## 產線

| 步驟 | 做什麼 | 對應檔案 |
|---|---|---|
| ① 釐清需求 | 觀眾、長度、輸出方式（影片／互動）、6 種教學動畫流派、選模型 | `SKILL.md`、`references/animation-styles.md` |
| ② 腳本＋分鏡 | 逐字旁白＋`storyboard.json`（含分鏡卡：景別、運鏡、構圖、hero、驗收時間點） | `assets/storyboard.template.json`、`references/storyboard-craft.md` |
| ②-1 分鏡體檢 | 反投影片評分（6 維度）＋變化檢查（11 項）；taste profile 三旋鈕與交付承諾 | `scripts/slideshow_risk.py`、`scripts/variation_check.py`、`references/taste-profile.md` |
| ②-2 方向板 | 三套邏輯各出一張風格板（有參考影片時加第四套「照這支做」）（含素材對齊示範），使用者用眼睛選；選定後產生 `style/` tokens，寫三候選結構與不重複檢查 | `references/direction-boards.md`、`references/style-library.md`、`references/reference-analysis.md`、`scripts/style_apply.py`、`scripts/ref_analyze.py`、`assets/styles/` |
| ③ 配音 | 擺脫機械音、試聽選聲；ElevenLabs 連接器（免 key）或 API key；**讀音校正**（離線 CTC 辨識逐字比對帶調拼音、重錄擇優、同音字繞過）；逐字對時 | `references/voice-tts.md`、`scripts/pron_check.py`、`scripts/align_audio.py`、`scripts/tts_elevenlabs.py` |
| ④ 素材 | 真實截圖＋出處紀錄、開放授權圖示字型、程式合成配樂（一般／五聲音階琴音）；選用 Gemini Omni 生成影片片段（估價同意後才生成） | `scripts/shoot.mjs`、`scripts/bgm.py`（`--mode qin` 琴音）、`scripts/omni_gen.py` |
| ⑤ 畫面 | 只用 tokens 與 `M.*` 動態 helper、物件與外部素材依風格卡 `detail` 統一質感、hero element 貫穿（不做帶配音的 PPT）、原生招式、運鏡預算、手寫圖層 `SK.*`、素材對齊 `AS.*`、`AT("關鍵字")` 對時、`style_lint` 自我修正 | `references/style-system.md`、`references/motion-language.md`、`references/visual-resources.md`、`references/sketch-layer.md`、`assets/styles/kit.css`、`assets/styles/sketch.js`、`assets/styles/assets.js`、`scripts/style_lint.py`、`scripts/excalidraw_prep.py`、`references/prompt-framework.md`、`references/engines.md` |
| ⑥ 字幕 | 腳本原文＋字級時間、斷句、SRT、閱讀時間檢查 | `scripts/build_captions.py`、`scripts/read_check.py`、`references/captions-sync.md` |
| ⑦ 混音、檢查、渲染 | 出片前固定 11 步檢查（環境、分鏡體檢、lint、旁白／錨點同步、讀音、閱讀時間、重疊、截圖、片長、響度、靜音）；配音＋配樂＋音效三軌混音、逐階段截圖、容器溢出與重疊、動畫語義、資料出處、對比度、靜音與音量 | `references/audio-design.md`、`references/review-gates.md`、`references/qa-checklist.md`、`scripts/render_seek.mjs`（單一 HTML 逐格渲染＋重疊檢查） |
| ⑧ 交付 | MP4＋SRT＋說明欄（提示詞模板＋出處）＋6 維度自評 | `assets/prompt-template.md`、`references/critique-guide.md` |

## 安裝（約 5 分鐘）

> 不會寫程式也沒關係：只要會「複製、貼上」。下面每一步都有說明這一步在做什麼。

### 第 1 步：準備 Claude Code
這個 skill 裝在 **Claude Code**（Claude 的寫程式助手）裡使用。
- 還沒有的話，到 [claude.com/claude-code](https://claude.com/claude-code) 依照說明安裝（需要 Claude Pro 以上方案）。
- 用 Claude 桌面版的「Code」分頁也可以，不一定要開黑色視窗。

### 第 2 步：把 skill 放進 Claude Code
打開「終端機」——就是可以輸入文字指令的視窗：
- **Mac**：按 `⌘ + 空白鍵`，輸入「終端機」或 `Terminal`，按 Enter。
- **Windows**：按開始鍵，輸入 `PowerShell`，按 Enter。

把下面兩行**一次一行**複製、貼上、按 Enter：

```bash
git clone https://github.com/FW1201/edu-motion-studio.git
cp -r edu-motion-studio/skills/edu-motion-studio ~/.claude/skills/
```

- 第一行：把這個專案下載到你的電腦。
- 第二行：把裡面的 skill 資料夾複製到 Claude Code 的 skills 資料夾。
- **Windows** 第二行改貼這行：
  ```powershell
  Copy-Item -Recurse edu-motion-studio\skills\edu-motion-studio $HOME\.claude\skills\
  ```
- 出現 `No such file or directory`（找不到資料夾）？代表你的電腦還沒有 skills 資料夾，先貼 `mkdir -p ~/.claude/skills` 建立它，再貼一次第二行。
- 出現 `git: command not found`（找不到 git）？先到 [git-scm.com](https://git-scm.com/downloads) 安裝 Git，或直接在這個頁面按綠色 **Code → Download ZIP**，解壓縮後把 `skills/edu-motion-studio` 資料夾拖進 `~/.claude/skills/`（Mac 在 Finder 按 `⌘ + Shift + G` 輸入 `~/.claude/skills` 就能打開這個資料夾）。

### 第 3 步：開始用
打開 Claude Code，直接用說的：

> 幫我把這段教材，做成 2 分鐘的手繪風教學動畫，要有配音和字幕。

Claude 會一步一步問你：觀眾是誰、要什麼風格（會先給你看三張風格板挑選）、要不要配音。每個階段都會給你看成果再往下做。

### 第 4 步（選用）：讓配音像真人——接上 ElevenLabs
不接也能做（會是無聲影片＋字幕）。想要自然的中文配音：
1. 到 [elevenlabs.io](https://elevenlabs.io/) 免費註冊一個帳號（免費額度每月約可做 10 分鐘中文配音，影片需標註「Voice generated with ElevenLabs」）。
2. 打開 Claude →「**設定 Settings**」→「**連接器 Connectors**」→ 找到 **ElevenLabs** → 按「**連接 Connect**」並登入授權。
3. 完成！之後跟 Claude 說「要配音」，它會透過連接器幫你生成，**不需要申請或貼上任何金鑰**。

配音完成後，skill 會自動做**讀音檢核**：用兩個離線語音辨識模型逐字聽一遍，抓出唸錯的字和聲調（例如「猜」唸成「踩」），自動重錄或換說法修正，最後告訴你哪幾秒值得再聽一次。

> 熟悉程式的使用者也可以改用 API key：key 只放在專案的 `.env` 檔，**永遠不要貼進對話**。詳見 `references/voice-tts.md`。

### 第 5 步（選用）：AI 生成影片素材——Gemini Omni
動畫本身由程式畫出，不需要這一步。想加入實拍感或寫實的短片段時：
1. 到 [AI Studio](https://aistudio.google.com/apikey) 建立 API key，並在 Billing 替專案開啟帳單（Tier 1 以上才看得到 Omni 模型）。
2. 在自己的終端機執行 `python skills/edu-motion-studio/scripts/setup_keys.py gemini`，照提示貼上 key（不會顯示、不經過對話）。
3. 跟 Claude 說「這一幕要一段 AI 生成的影片」。它會先給你看提示詞與估計用量，**你同意後才生成**，每次只送一次、不自動重試。

詳見 `references/api-keys.md`。

### 從舊版（code-animation-explainer）升級
skill 的資料夾與名稱改成 `edu-motion-studio`。刪掉舊資料夾、複製新的即可（舊的專案檔不受影響）：

```bash
rm -rf ~/.claude/skills/code-animation-explainer
```

```bash
cp -r edu-motion-studio/skills/edu-motion-studio ~/.claude/skills/
```

腳本異動：`verify_vo.py` 已移除（改用 `pron_check.py`）；`bgm_qin.py` 改成 `bgm.py --mode qin`。

### 其他平台
- **Codex CLI 等支援 Agent Skills 的工具**：把同一個資料夾放進該工具的 skills 目錄（例如 `~/.codex/skills/`），或用 `npx skills add FW1201/edu-motion-studio`。
- **只能聊天的網頁版（Claude.ai、ChatGPT）**：上傳 `SKILL.md` 與 `references/` 當作專案知識。沒有本機環境時，skill 會改做「單一 HTML 動畫網頁」，你用瀏覽器開啟並螢幕錄影。

## 進階：會用到的工具

**不確定電腦裡裝了什麼？** 在 Claude 裡說「幫我檢查環境」，它會跑 `scripts/doctor.py`，列出缺哪些、並給你對應作業系統的安裝指令。不用一次全裝，用到哪條路線再裝。

| 工具 | 用途 | Mac | Windows | Linux |
|---|---|---|---|---|
| ffmpeg | 合成影片、混音、檢查音量 | `brew install ffmpeg` | `winget install Gyan.FFmpeg` | `sudo apt install ffmpeg` |
| Node.js 22+ | 逐格渲染、截圖 | `brew install node@22` | `winget install OpenJS.NodeJS.LTS` | 用 [nvm](https://github.com/nvm-sh/nvm) 安裝 22 |
| Python 3.9+ | 風格工具、字幕、讀音檢核 | `brew install python` | `winget install Python.Python.3.12` | `sudo apt install python3 python3-pip` |
| Playwright＋Chromium | 在背景開瀏覽器逐格截圖 | 在 skill 的 `scripts/` 資料夾執行：`npm i playwright && npx playwright install chromium` | 同左 | 同左 |
| Blender 4.0+（選用） | 自然科實體模型離線算圖 | [官網下載](https://www.blender.org/download/)，設定 `BLENDER_PATH` | 同左 | 同左 |
| SymPy（數學講義） | 精確值、向量與極限 | `python3 -m pip install sympy` | `python -m pip install sympy` | 同 Mac |
| 讀音檢核套件 | 抓配音唸錯的字與聲調、逐字對時 | `python3 -m pip install sherpa-onnx pypinyin numpy` | 同左（`python` 取代 `python3`） | 同左 |

> Mac 的 `brew` 是 [Homebrew](https://brew.sh)，沒有的話先照網站指示裝一次。

選用：
- 動畫引擎擇一：[HyperFrames](https://github.com/heygen-com/hyperframes)、[Remotion](https://www.remotion.dev/)、[Manim](https://www.manim.community/)；最簡單是單一 HTML＋GSAP（`npm i gsap`），不需另外的引擎。
- 批次截網頁：`npm i puppeteer-core`＋Chrome。
- 字型子集 `font_subset.py`、筆順 `hanzi_prep.py` 只需要 Python 與網路（筆順資料用 `npm pack` 下載，需要 Node）。
- 讀音檢核第一次執行會從 GitHub 下載約 400 MB 的離線模型（存在 `~/.cache/pron_check`）。
- 參考影片分析：只需要 ffmpeg；想更準再裝 `python3 -m pip install "scenedetect[opencv]" numpy`，分析網址需要 `yt-dlp`。

## 開發與測試

```bash
python3 -m pip install pytest numpy sympy "PyMuPDF>=1.25,<2" "Pillow>=11,<13"
```

```bash
python3 -m pytest tests -v
```

渲染測試另外需要 `npm ci --prefix skills/edu-motion-studio/scripts` 與 `npm ci --prefix examples/handdrawn-skill-demo`。要做跨瀏覽器檢查請安裝 `npx --prefix skills/edu-motion-studio/scripts playwright install chromium firefox`。GitHub Actions 在每個 PR 自動跑全部測試（`.github/workflows/ci.yml`）。

## 路線圖

- Omni 影片素材接進合成：目前 `omni_gen.py` 產出 mp4 素材（估價關卡、快取、提示詞與用量紀錄、`--style` 套風格卡），還沒有經 `AS.*` 放進分鏡與渲染流程。
- 繪本風格的彩色鉛筆變體。

完整計劃見 [`docs/UPGRADE_PLAN.md`](docs/UPGRADE_PLAN.md)。

## 安全與授權原則

- API key 用 `setup_keys.py` 存在 `~/.config/edu-motion-studio/.env` 或專案 `.env`（自動加進 `.gitignore`），不貼進對話、不進版控（`references/api-keys.md`）。
- 網頁截圖僅作教學評論引用並標註來源；遇到機器人驗證不嘗試繞過。
- 發布、上傳、建立外部資源前，Agent 會先摘要並等你確認。
- 會花錢的生成（配音、Omni 影片）一律先估價，等你同意才送出。

## 致謝

- 風格構築方法（方向板、定格幀構圖、hero element 連續敘事、運鏡預算、色彩推導、中文排印、反 AI 模板感、音訊雙軌、評審量表）改寫自 [huashu-design](https://github.com/alchaincyf/huashu-design)（MIT © alchaincyf 花叔）。
- 風格語法層（辨識特徵、原生招式、運鏡詞彙、媒材陷阱、變化空間）、閱讀時間規則、三候選結構與不重複檢查、聲音導演規則，以及白板、等距資訊圖、水墨、實機錄影四種風格，改寫自 [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)（MIT © LemoLab）。
- 手寫圖層使用 [Rough.js](https://github.com/rough-stuff/rough)（MIT © Preet Shihn，已附在 `assets/vendor/`），手寫草圖風格參考 [Excalidraw](https://excalidraw.com)（MIT）；Excalifont 字型為 [OFL-1.1](https://plus.excalidraw.com/excalifont)。
- 讀音檢核使用 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)（Apache-2.0）的離線模型 zipformer-ctc-zh 與 [SenseVoice](https://github.com/FunAudioLLM/SenseVoice)，拼音轉換使用 [pypinyin](https://github.com/mozillazg/python-pinyin)（MIT）。
- 分鏡體檢（`slideshow_risk.py`、`variation_check.py`）、taste profile、參考影片分析（`ref_analyze.py`）移植自 [OpenMontage](https://github.com/OpenMontageInc/OpenMontage)（AGPL-3.0）。
- 風格方向參考：[awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles)（CC BY 4.0 © HiAPI）、[awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)（MIT © yihui-dev）；只引用配方與原帖連結（第二輪）。
- 中文筆順資料 [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Make Me a Hanzi，字形取自文鼎 AR PL KaitiM），[Arphic Public License](skills/edu-motion-studio/vendor/hanzi/ARPHICPL.TXT)；`SK.write` 用它照筆順寫字。

以上皆調整為臺灣教學影片情境。

感謝 [DozenTwelve/Papermorph](https://github.com/DozenTwelve/Papermorph) 的教材結構、互動學習和動態驗收設計啟發。Vox 進階編排參考使用者提供的 Vox Explainer 工作流程。採用範圍見 [NOTICE](NOTICE.md)。

## License

[AGPL-3.0](LICENSE) © 2026 Kevin Wu (FW1201)。第三方元件與移植來源見 [`NOTICE.md`](NOTICE.md)；範例影片中的第三方截圖著作權屬原網站所有。

白話說明：
- **自己用、在課堂用、拿來做影片**：自由使用，做出來的影片不受 AGPL 約束。
- **修改這個 skill 再公開發布**（或架成網路服務給別人用）：修改後的版本也必須用 AGPL 開源。
- v2 以前的版本是 MIT，已經拿到那些版本的人不受影響。
