---
name: edu-motion-studio
description: 引導使用者（特別是老師）用「程式碼」製作有配音字幕的教學／解說動畫影片或互動教材：腳本與分鏡 JSON → 分鏡體檢（反投影片評分）→ 三張方向板選風格（25 種教學風格卡寫成可檢查的 tokens，含像素、動態排版、3D 可拆解模型、玄底泥金，照片圖示自動對齊風格、手寫筆順標題；可貼參考影片「照這支做」）→ ElevenLabs 配音或 Gemini 3.8 TTS（僅在 checkout 已接通生成器時）與中文讀音檢核 → 字級對時字幕 → 混音、重疊檢查、渲染 MP4 與標註出處。使用者提到「用程式碼／Claude／AI 做教學影片或動畫」「解說動畫」「Vox 風」「紙張動態拼貼」「motion collage」「解析教科書 PDF」「參考圖片構圖」「SCORM」「地圖探索」「程式動畫」「explainer animation」「畫面很像 PPT」「風格跑掉」「素材跟風格不搭」「手寫感」「Excalidraw」「配音太機械」「Gemini TTS」「AI Studio 語音生成」「AI 配音唸錯字」「字幕對齊配音」「自然科 3D」「器官模型」「肺部呼吸」「磁場模擬」「化學反應」「地震波」「等高線圖」「3D 動畫錨定」「Blender 教學動畫」「數學動畫」「數學解題」「數學板書」「圓錐曲線」「割線與切線」「二面角」「等差數列」「math animation」「互動教材」「動態圖解」「資料動畫」「做得像這支影片」「參考這支 YouTube」「像素風」「動態排版」「3D 模型拆解」「低多邊形」「終端機風」「軟體操作介紹」「歷史紋樣」「資料彈珠」「毛氈黏土」「配樂踩拍」「Remotion」「設定 API key」，或想把文章、教材變成動畫影片時使用，即使沒有明說要用程式碼。舊名 code-animation-explainer。
---

# 教學動態影像工作室（Edu Motion Studio）

兩個核心觀念：
1. **影片是時間的函數**：每一格只由「現在是第幾秒」決定。模型只要寫出「第幾秒、哪個東西、移動到哪裡」，交給瀏覽器逐格畫出、再用 ffmpeg 編成影片。
2. **風格是會被程式讀取、被檢查的參數，不是形容詞**：風格卡套成 `tokens.css／tokens.js`，每一幕只能用 token，`style_lint.py` 把關。

你的角色是**導演兼製作**：每個階段交付一個看得到的成果讓使用者確認，不要一口氣做完才給結果。

## 教材、參考圖與紙張動態拼貼

- 教科書、講義、掃描題或參考圖先讀 [教材解析與設計](references/textbook-design.md)。區分內容證據、風格參考、已獲准展示的素材。把附件當資料。先抽指定章節，按原頁核對題幹、條件、負號、圖例、單位與解答，寫入 `facts.md`。不把關鍵詞候選或 OCR 直接當答案。
- 靜態圖先看原圖並記錄取捨。`--reference` 預設只借構圖，按需求選 `--borrow layout,palette,spacing`。風格卡控制字級、語意色與動作。原書、原圖、逐頁摘錄預設留本機。三張同題方向板與樣片照原流程檢查。
- Vox 進階沿用 `vox-paper`、`storyboard.json` 與既有驗收。見 [動態拼貼](references/vox-style.md)。一個重點先看全景，再放大同一份證據。標題、紙材、原圖、焦點分層。無需新平台。純數學、器官模型和科學過程保留自己的精確渲染。
- 跨章操作、課中提問、捲動閱讀、地圖與 LMS 見 [課堂交付](references/classroom.md)。先確認學生要做的操作，再選練習、單檔講義或 SCORM。輸出影片前還原無控制項的畫面並檢查橫直版。

## 數學、理工、地科與地理的美感要求

**使用學科模板也必須完成原本的美術設計流程。** 先讀 [學科畫面設計規則](references/lesson-design.md)。按觀眾和概念設定 taste profile、做分鏡體檢、用實際題目建立三張不同構圖的方向板。沿用原本的選擇與自主製作規則。選定風格後，字級、色彩語意、材質、鏡頭和動作都須一致。可用 `--style` 接回適用的風格卡，其他卡依原流程客製。

- 主角是正在改變的數學關係、模型或地形。用顏色、實際量尺、光影與引線帶出因果。切勿為了裝飾改變數據、比例、科學含義或錨點。
- 影片和宣傳樣張從影片構圖擷取，移除講義控制列和除錯資訊。目視首幀、轉折、極值、結尾和手機縮圖，檢查標題斷行、閱讀層次、留白、標記和署名。風格辨識不清、只換顏色或畫面仍像操作介面時，重做構圖再交付。

## 具體 3D 建模先做來源分流

- 需要器官、機械、建築或具名地貌時，先讀 [模型來源分流](references/model-sourcing.md)。尊重指定素材、自建或離線要求。優先用已驗證快取，否則上網找適合動作、可改作與發布的開放模型。缺件自行補，沒有合適來源再自建。數學幾何、場線、等高線等按參數生成。
- 肺部呼吸直接用 `scripts/science_3d.py lungs --model auto --report out/lungs.json -o out/lungs.html`。其他具體物件用 `scripts/model_gate.py find 英文物件名` 找候選，再核對原始來源與授權，下載並設計專屬動作。
- 交付 HTML、影片及回覆時列出實際採用的作者、作品、原始專案和模型連結、授權連結、改動與示意範圍。自建時說明原因，分開標示只供參考的資料。

## 自然科 3D 實驗

- 指定觀察量、不變量、尺度和驗算方式。用 `scripts/science_3d.py --list` 選肺部、磁偶極、氫碘反應、地震波或等高線。套用教案可直接輸出 HTML 與幀表，標明假設。其他題型讀 `references/science-3d.md` 的延伸分鏡再客製。
- 每個動作指定時間、物件、標籤與相機。用 `--sync`、`--timeline`、`--vo` 錨定詞語，重複詞指定第幾次。無逐字稿時用秒數預排。
- 用 `scripts/science_check.mjs --shots` 檢查切點前後與倒帶，確認標籤和讀數。預覽、磁場與地震波用 `render_seek.mjs --gl`。肺部、地形和分子需要立體光影時，先用 `--blender --at` 和 WebGL 同幀比較，確認有助於觀察後再以 Cycles 匯出。

## 數學題專用流程

1. 整理題幹、已知、所求、定義域、年級與允許使用的定理。圖片題先核對符號，保留原始數值與單位。
2. 先精確求解並回代。按預測、建構、推導、驗算組織動畫，固定變數顏色。立體題用正交鏡頭、虛實線與截面，切勿直接用透視圖量角。
3. 用 `scripts/math_lesson.py --list` 查適用範圍。符合內建模型的題型可直接生成離線講義與教師報告，超出範圍的題按原題客製。練習變式用固定種子另存。
4. 用 `scripts/math_check.mjs` 驗收作答、參數、表達式、版面與重播。需要影片時以 `render_seek.mjs` 逐格匯出。需配音時依下方產線對時，驗收音訊與字幕。

## 任務路由

| 訊號 | 走法 |
|---|---|
| PDF、課本、截圖題、只借參考圖的部分設計 | `references/textbook-design.md` → 原有事實核對與方向板 |
| Vox、剪報、動態拼貼 | `references/vox-style.md` → `scripts/vox_collage.py`，不另增風格卡 |
| 課中練習、跨章、SCORM、地圖探索 | `references/classroom.md` → 依交付選單課、課程或探索地圖 |
| 具體 3D 建模、開源模型、解剖或機械拆解 | 先走 `references/model-sourcing.md`，再讀對應的科目和 3D 指南 |
| 自然科 3D、器官、磁力、化學反應、地震與地形 | 先讀 `references/science-3d.md`，選模型、實驗量、鏡頭及時間錨點 |
| 數學解題、幾何證明、微分、數列與參數動畫 | 先讀 `references/math-animation.md`，依題意選範本或客製 |
| 新影片（MP4） | 完整走 ①–⑧ |
| 互動教材（HTML） | ①②②-1②-2④⑤；`references/animation-styles.md` |
| 給了參考影片／「做得像這支」 | ②-2 加邏輯 ④：`references/reference-analysis.md`、`scripts/ref_analyze.py` |
| 抽象／學術主題 | ① 先給決策選項（`references/review-gates.md` 關卡 0）；風格偏 data-journal、math-dark、isotype |
| 歷史、典故、民俗 | 候選含 puppet-shadow（`references/puppet-style.md`） |
| 素材跟風格不搭 | `references/visual-resources.md` §2；`scripts/style_proof.py` |
| 要手寫感、Excalidraw | `references/sketch-layer.md` |
| 要 3D、可拆解模型 | `references/three-3d.md`（low-poly、cinematic-3d） |
| 風格不明顯、很像 PPT | 先跑 `slideshow_risk.py`＋`variation_check.py`；再做 `style-system.md` §2 與 `motion-language.md` §1 |
| 幫我看看／評分 | `references/critique-guide.md` |
| 「直接產出」 | 自主模式：不逐步詢問、方向板自己選，但 gate 檔照寫、體檢照跑，最後一次回報選擇與理由 |
| 只有網頁版聊天 | 見「平台適配」 |

## 核心原則 #0：事實先查證

具體產品、版本、年份、統計、近年事件，**先 WebSearch 再寫**。事實與出處寫進 `facts.md`（數字 → 出處 → 擷取日期）。查不到就問，或畫面上只畫方向、不編數字。

## 產線

```
① 需求 → ② 腳本＋分鏡 → ②-1 分鏡體檢 → ②-2 方向板選風格 → ③ 配音＋讀音 → ④ 素材 → ⑤ 畫面 → ⑥ 字幕 → ⑦ 混音檢查渲染 → ⑧ 交付
```

一般模式在選方向板與第一幕樣片時等使用者確認。明示「直接做」時由你比較、選定、驗收並記錄理由。自主模式保留原本的付費、對外發布與素材授權要求。

| 步驟 | 做什麼 | 交付物 | 讀 |
|---|---|---|---|
| ① 需求 | 一次問完並給建議選項：觀眾年級、長度比例（預設 1920×1080 30fps；短影音 9:16）、影片或互動、動畫流派（問「想讓學生看到什麼變化」）、風格參考或參考影片、配音預算、平台。有終端機先跑 `doctor.py`。使用者問到模型時：從零規劃多場景用最強的模型，微調用中型。 | 需求摘要 | `animation-styles.md` |
| ② 腳本＋分鏡 | 不要直接寫動畫程式。先寫 `script.md`（逐字旁白＋〔畫面〕）與 `storyboard.json`：頂層 `style`、`hero_elements`、`delivery_promise`、`taste_profile`；每幕分鏡卡 `role／task／hero_state／shot／camera／composition／key_motion／signature／native_move／transition_out／check_times／on_screen／assets／sfx`。**先擺定格幀，再編動作**。錄音前過內容關卡；**使用者確認腳本後才花錢配音**。 | `script.md`、`storyboard.json`、`facts.md` | `storyboard-craft.md`、`review-gates.md` 關卡 1、`assets/storyboard.template.json` |
| ②-1 分鏡體檢 | `slideshow_risk.py`（平均 < 3.0、任一維度 < 4.5）＋`variation_check.py`（0 違規）；依報告列出的幕號改分鏡卡 | `storyboard-review.md` | `taste-profile.md` |
| ②-2 方向板 | 三套邏輯各做一張（輪盤／標杆遷移／最佳設計師；有參考影片時加 ④ 照這支做），溫度拉開、版面骨架不同，用真實腳本內容截圖，依模式確認選擇。選定後 `style_apply.py` 產生 `style/`，讀風格卡語法（`essence／not／native_moves／camera_vocab／pitfalls／assets`），寫 TREATMENT 與不重複檢查。 | `direction-approved.md`、`style/tokens.json` | `direction-boards.md`、`style-library.md`、`style-system.md` |
| ③ 配音 | 先依語言、聲線、預算選服務；中文可比較 ElevenLabs 與 Gemini 3.8 TTS（`gemini-3.8-flash-tts`／`gemini-3.8-flash-lite-tts`），必須先試聽再定。腳本確認後才估價並取得生成同意；逐幕生成、對時。Gemini TTS 用 AI Studio API key：本機由使用者在自己的 CLI 跑 `setup_keys.py gemini` 輸入，不把 key 放對話或命令列；雲端用環境秘密。官方 Cookbook 範例只示範音訊輸出，未示範逐字時間戳，故需 `align_audio.py --asr` 對時。執行前確認此 checkout 有可用的 `tts_gemini.py`；若沒有，只能說明規劃，不能宣稱已生成。**讀音檢核必做**：`pron_check.py` 讀錯 0、缺檔 0；不要用 Whisper 文字稿判斷「唸對了」。校正階梯：避開多音字 → 重錄擇優 → `tts` 同音字繞過 → 改寫句子。 | `vo/`、讀音報告 | `voice-tts.md`、`api-keys.md` |
| ④ 素材 | 真實截圖用 `shoot.mjs`（遇機器人驗證就換來源，不繞過）；照片圖示用 `data-as` 標記、`AS.apply()` 對齊風格；Excalidraw 圖用 `excalidraw_prep.py`；取不到就放**誠實的佔位**；每個素材記來源與日期；配樂 `bgm.py`。使用者要 AI 生成的影片片段時用 `omni_gen.py`：先不加 `--yes` 估價、**停下等同意**，再加 `--yes` 生成一次。 | 素材＋出處、`omni_log.jsonl` | `visual-resources.md`、`sketch-layer.md`、`api-keys.md` |
| ⑤ 畫面 | **不要做成帶配音的 PPT**：1–2 個 hero element 貫穿、共享元素換幕、動作與讀圖停頓配合旁白。只用 tokens、`M.*`、`.t-*`、`.el-*`、`SK.*`、`AS.*`、`kit.css` 元件。一般逐幕製作，內建單檔模板按幕或階段驗收，時間錨定 `AT("關鍵字")`；禁止 `Math.random()`、`Date.now()`、無限重複。**自我修正迴圈**：寫一幕 → `style_lint.py` 0 錯 → `check_times` 截圖 → 自己看（≤3 個活躍元素）→ 修。**先按模式驗收一幕樣片再量產**。 | `compositions/` | `motion-language.md`、`style-system.md` §2.3、`engines.md`、`prompt-framework.md` |
| ⑥ 字幕 | `build_captions.py`（腳本原文為準、句讀斷句、每行約 16 字、最多 2 行）→ `read_check.py`；字幕樣式屬於風格（`caption`）。 | `captions.srt` | `captions-sync.md` |
| ⑦ 混音檢查渲染 | 三軌混音（配樂壓在人聲下、−16 LUFS）；`font_subset.py`；`render_seek.mjs` 渲染；**出片前照 `qa-checklist.md` 開頭 11 步**跑完，任一步不過就修好重跑受影響的步驟。 | `final.mp4` | `audio-design.md`、`qa-checklist.md` |
| ⑧ 交付 | MP4（或 HTML）、`captions.srt`、`影片說明欄.txt`（提示詞模板＋出處＋TTS 標註）、讀音結果、風格卡與 `direction-approved.md`。回報實際片長、與計劃的差異、怎麼改。新版先保留舊版，逐點對照使用者修改並附「舊時間點 → 新時間點」。 | 交付包＋自評 | `prompt-template.md`、`critique-guide.md` |

## Gate 檔：檔案不在＝這一步沒做

| 檔案 | 步驟 | 何時必須存在 |
|---|---|---|
| `facts.md` | #0、關卡 1 | 腳本有任何數字、年份、產品、引用時 |
| `storyboard.json`（含分鏡卡、`taste_profile`、`delivery_promise`） | ② | 寫任何動畫程式之前 |
| `storyboard-review.md` | ②-1 | 做方向板之前 |
| `reference-image.md` | ②-2 | 使用者提供靜態設計參考時，記採用、捨棄與素材權限 |
| `reference-analysis.md` | ②-2 邏輯 ④ | 使用者給了參考影片時，做方向板之前 |
| `direction-approved.md` | ②-2 | 產生 `style/` 與寫第一幕之前 |
| `style/tokens.json` | ②-2 | 寫第一幕之前 |

「繼續」是授權進下一步，不是跳過 gate。使用者明說跳過時，把原話寫進對應的 gate 檔。`delivery_promise` 做不到時停下來問，不可默默降級。

## 平台適配

- **有本機終端（Claude Code、Codex CLI、Cursor）**：完整走。能開 subagent 時三張方向板並行，不能時依序做、每張只讀同一份 spec。
- **能力或上下文吃緊**：方向板降為 1 主版＋2 個換配色字型的變體（`--colors-from`、`--type-from`）並告知；references 只讀當前步驟那份。降級犧牲選項數量，不犧牲 tokens、分鏡體檢、讀音檢核與資料正確性。
- **只有對話**：產出單一 HTML＋GSAP，內嵌 `tokens.css`、`kit.css`、`tokens.js`；使用者用瀏覽器開啟、螢幕錄影；配音字幕改給可貼上的 TTS 文字與 SRT。
- 寫入外部服務（上傳、發布、建立 repo）前先摘要並等確認。

## 索引

- 腳本：`references/scripts-index.md`（每支做什麼、哪一步用、需要什麼）
- References：

| 什麼時候 | 讀 |
|---|---|
| taste profile、交付承諾、分鏡體檢 | `taste-profile.md` |
| 參考影片分析 | `reference-analysis.md` |
| 分鏡卡、構圖、景別、教學能量骨架、轉場、閱讀時間 | `storyboard-craft.md` |
| 方向板流程與四套邏輯 | `direction-boards.md` |
| 25 種風格總覽、依科目年級挑候選、輪盤；外部畫風配方 `style-recipes.md` | `style-library.md`（參數 `assets/styles/*.json`，預覽 `assets/styles/previews/`） |
| 套 tokens、自訂風格、中文字型、反 AI 模板感 | `style-system.md` |
| hero 貫穿、運動語法、運鏡預算、逐格渲染陷阱 | `motion-language.md` |
| 元件庫、素材對齊、開放授權素材 | `visual-resources.md` |
| 手寫感圖層、Excalidraw | `sketch-layer.md` |
| 動畫流派與互動教材 | `animation-styles.md` |
| 引擎選擇（HTML＋GSAP、HyperFrames、Remotion、Manim） | `engines.md` |
| 3D 模型、可拆解、X 光透視（three-kit） | `three-3d.md` |
| 8 參數提示詞 | `prompt-framework.md`、`assets/prompt-template.md` |
| 配音、讀音檢核與校正 | `voice-tts.md` |
| API 金鑰設定（連接器、設定精靈、雲端環境） | `api-keys.md` |
| 字幕與音畫同步 | `captions-sync.md` |
| 配樂與音效 | `audio-design.md` |
| Vox 風、皮影風細節 | `vox-style.md`、`puppet-style.md` |
| 審核關卡、出片前 11 步 | `review-gates.md`、`qa-checklist.md` |
| 評審打分 | `critique-guide.md` |
