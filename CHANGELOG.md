# Changelog

## 未發布 · 從教材到課堂與 Vox 紙張拼貼

- 新增本機 PDF 分章、原頁線索、選用 OCR、備課索引和靜態參考圖分析。風格卡、單課和 Vox 共用選擇性構圖、留白與背景色調。
- 十個單課主題支援暫停練習，新增跨章 HTML、捲動閱讀、續讀與 SCORM 1.2，另有地理探索和可重製的示範課。
- `vox-paper` 新增三種編排，使用原分鏡與署名圖片輸出兩鏡動態拼貼。附六鏡地形範例。原風格目錄、舊分鏡與一般渲染入口保留。
- 加入橫直版抽格驗收、紙偶關節與口型時間表、選用的 Cycles 快取。統一自主模式與一般確認流程。

## 未發布 · 數學動畫與自然科 3D

- 數學與自然科影片接回方向板、風格卡與美術驗收。影片獨立構圖，加入雙色量尺、地形細節、三種自然科風格及四張可重製樣張。
- 具體建模先查開放來源。肺部支援 HuBMAP 模型下載與校驗、快取、離線自建、網格錨定和自動署名。
- 新增五科離線互動講義和 15 種延伸分鏡，支援旁白逐字錨定、鏡頭與三維物件對位。
- 肺部、等高線與化學模型可選 Blender Cycles 輸出 PNG 與 MP4。保留 WebGL 線條和中文標記，逐格核對投影。
- 渲染器沿用講義幀率，截取相鄰影格時自動提高檔名的秒數精度。
- 加入五種數學題、四套風格、固定種子出題、SymPy 驗算、教師報告、離線互動與影片輸出。

## v3.0 第三輪（2026-11）

新增
- `omni_gen.py`：Gemini Omni 影片素材生成（Interactions API）。預設只估價，`--yes` 才生成；快取、`omni_log.jsonl` 紀錄、`--style` 把風格卡色盤與禁忌寫進提示詞。

變更
- 影片生成改用 Gemini Omni，移除 Veo：`keys.py`、`google_video_scan.py`、`setup_keys.py`、`doctor.py`、`references/api-keys.md`。
- `keys.gemini_check()`：`AQ.` 開頭的 key 先試 Gemini API（AI Studio 新發的 key 也是 `AQ.`），失敗才改試 Vertex express。
- `SERVICE_DISABLED`、`ACCESS_DENIED` 的中文說明分清楚 Gemini API 與 Vertex AI。

## v3.0 第二輪（2026-11）

新增
- 9 張風格卡（共 25 張）：`pixel-8bit`、`kinetic-type`、`low-poly`、`cinematic-3d`、`retro-terminal`、`product-ui`、`lacquer-gold`、`data-physics`、`felt-craft`，各附預覽板與素材校樣；kit.css 新材質（pixelgrid、lowpoly、film、scanline、lacquer＋`.paper`、felt＋`.stitch`）與直式 `.stage.portrait`。
- Three.js 決定性 3D：`three-kit.js`（`TK.stage／track／label`、explode、assemble、xray、orbit、dolly、sweep、reveal、voxels），`render_seek.mjs --gl`，`references/three-3d.md`；附 three.js r159（MIT）。
- 配樂節拍格線：`bgm.py --beats`、`--mode chip`；`beat.js`（`BEAT／BAR／SNAP`）；`build_captions.py --beats`、`sync_check.py --beats`。
- 輔助工具：`patterns.js`（六種朝代紋樣帶）、`physics.js`（預先模擬的決定性堆疊與碰撞事件）、`pixel.js`（320×180 像素畫布、精靈、點陣字）。
- Remotion 範本 `templates/remotion/` 與 `style_to_remotion.py`。
- `references/style-recipes.md`：外部畫風配方（CC BY 4.0）與教學精選案例。
- API 金鑰：`setup_keys.py` 設定精靈、`keys.py`、`references/api-keys.md`；`google_video_scan.py` 唯讀掃描可用的影片模型。
- 範例：`kinetic-type-synonyms`（9:16）、`lowpoly-water-cycle`（3D）、`pixel-quiz-interactive`（影片＋互動）。

修正
- kit.css 字幕條在直式畫面超出寬度。
- `three-kit` 的 `TK.stage` 相機高度參數改名 `camHeight`（原本和畫布高度衝突）。

## v3.0 第一輪（2026-11）

**改名**：`code-animation-explainer` → `edu-motion-studio`（skill 資料夾、`SKILL.md` 的 `name`、repo）。升級步驟見 README「從舊版升級」。

**授權**：MIT → AGPL-3.0（因移植 OpenMontage）。v2 以前的版本仍是 MIT。見 `NOTICE.md`。

新增
- ②-1 分鏡體檢：`slideshow_risk.py`（6 維度反投影片評分）、`variation_check.py`（11 項變化檢查），gate 檔 `storyboard-review.md`。
- `storyboard.json` 頂層 `taste_profile`（三旋鈕＋design_read，依年級預設值）與 `delivery_promise`；`references/taste-profile.md`。
- 參考影片分析 `ref_analyze.py` 與 `references/reference-analysis.md`；方向板第四套邏輯「照這支做」。
- `references/scripts-index.md`；`tests/`（pytest）與 GitHub Actions CI。
- `doctor.py` 檢查參考影片路線的套件。

變更
- `SKILL.md` 從約 200 行精簡到 99 行，細節移到 references。
- 出片前固定檢查從 10 步變 11 步（加入分鏡體檢）。
- `bgm.py` 新增 `--mode qin`（輸出與舊 `bgm_qin.py` 逐位元組相同）。

移除
- `verify_vo.py`（Whisper 讀音檢核，抓不到聲調錯誤；改用 `pron_check.py`）。
- `bgm_qin.py`（併入 `bgm.py --mode qin`）。
