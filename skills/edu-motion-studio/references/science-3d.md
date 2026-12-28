# 自然科 3D 實驗與動畫錨定

先按[學科畫面設計規則](lesson-design.md)確認方向板、風格卡與影片構圖。用實際模型或算式驗收，保留互動版和影片版的不同用途。

先寫一句能驗證的問題，例如「把磁場探針移到兩倍遠，讀值會剩多少？」指定實驗的可動參數、不變量與單位，讓學生先預測，再做一次只改一個量的對照。

器官等具體物件先走[來源分流](model-sourcing.md)。`lungs` 單科預設優先採用 HuBMAP 開放模型，首次可能連網。禁用網路可傳 `--model cached` 或 `--model procedural`。五科總覽及其他四個題型直接以程式生成。

## 直接製作五種單檔講義

從技能目錄執行。只產生 HTML 需要 Python 3。匯出與驗收另需 Node 22+、Playwright Chromium 及 ffmpeg。使用支援 WebGL 的瀏覽器離線開啟。單檔內嵌 Three.js、授權與風格卡。

```bash
python scripts/science_3d.py --list
python scripts/science_3d.py --gallery -o out/lab.html
python scripts/science_3d.py contours --value 200 -o out/map.html --report out/map.json
node scripts/science_check.mjs --shots out/check out/map.html
node scripts/render_seek.mjs out/map.html - --gl --scan 0.25
node scripts/render_seek.mjs out/map.html out/map.mp4 --gl
```

| 題型 | `--value` 與預設 | 觀察與驗算 |
|---|---|---|
| 生物 `lungs` | 幅度 20–100%，每格 5，預設 90 | 氣管分流，橫膈下降，肺擴張，放鬆後回縮。氣道末梢須留在肺輪廓內。相對擴張僅控制示意動畫，不能用來推算肺容量或血氧。 |
| 物理 `magnet` | 最終距離 1–2.5 r₀，每格 0.1，預設 2 | 理想磁偶極沿 +y，赤道面 y=0。磁力線 r=L sin²θ，θ 從正磁軸量起。場強比為 (r₀/r)³，探針方向為 −y。距離 2 r₀ 時讀 0.125。箭頭只標示方向。 |
| 化學 `reaction` | 1–3 組整數，預設 1 | H₂ + I₂ ⇌ 2 HI，只演示正向配對。每組全程保留兩個氫原子、兩個碘原子。不能從鍵淡出和重配推斷基元反應、壽命或能障。 |
| 地科 `quake` | 震源深度 5–20 km，每格 1，預設 12 | 震央至測站 20 km，斜距 d=√(20²+深度²) km。設定 vP=6、vS=3.5 km/s，兩者到時為 d/v，預設相差約 2.78 秒。色層只標深度，速度均勻，未模擬折射、地表波與震度。 |
| 地理 `contours` | 等高距 100–300 m，每格 50，預設 150 | 以合成地表三角形的邊和水平面相交，線性插值得到等高線。改變等高距時峰頂高度不變。水平一單位 500 m，垂直誇張 1.5 倍。由北朝上的俯視鏡頭比較疏密。 |

`--gallery` 讓學生切換五科，切換時重設狀態。影片和客製幀表使用單科指令。點四個步驟、拖時間軸、調實驗值、拖模型旋轉或還原視角。左右鍵可逐格檢查。肺與磁場在調值時會跳到適合比較的階段。錄影採用生成時的參數與鏡頭。要保留探索時的變更，將參數寫進 `--value`，鏡頭寫進幀表再生成。

## 四種錨點共用一張表

1. **時間**。每個模型四段，預設 30 fps、16 秒，起點為第 0、120、240、360 格。段落為左閉右開，最後一格為 479。
2. **旁白**。用 `--sync` 指定 JSON，`time` 是全片絕對秒數。也可用 `scene`、`word`、`nth` 指定幕、逐字稿中的詞、第幾次出現（從 1 起）。時間按 `build_captions.py` 計算，取幕起點 + lead + 該詞首字的相對秒數。lead 預設 0.5 秒，須與字幕建置一致。四捨五入到最近一格。
3. **物件**。每格重建三維座標，由當格相機投影。引線的一端指向世界座標，另一端留在固定標籤欄。推移或縮放時要重算。缺詞、超出幕長、重複幀或逆序時修正幀表再跑。
4. **鏡頭**。每筆可加 `"view":[水平角,仰角]`，角度範圍分別為 −180 至 180、−80 至 89.99。水平角 0 從 +z 看中心，正值轉往 +x。第一段直接設定，之後從前段視角平滑移動，段末停住。地形最後鏡頭應保留俯視北向或同步改寫文字。

```json
{
  "duration":16, "fps":30, "lead":0.5,
  "anchors":[
    {"time":0,"view":[-12,6]},
    {"scene":"s1","word":"橫膈"},
    {"scene":"s2","word":"支氣管"},
    {"scene":"s2","word":"呼氣","nth":2}
  ]
}
```

```bash
python scripts/science_3d.py lungs --sync voice.json --timeline captions/timeline.json --vo vo --report out/lungs.json -o out/lungs.html
node scripts/science_check.mjs --shots out/check out/lungs.html
node scripts/render_seek.mjs out/lungs.html out/lungs.mp4 --gl --audio mix.wav
```

`--timeline` 指向字幕陣列，每幕有 id、start、dur。`--vo` 內為各幕的 `<id>.align.json`，含 alignment.characters 與 character_start_times_seconds。`--sync` 只對時，不合成語音。第一個錨點前顯示全貌。混音總長與影片應相符，有聲輸出採用較短軌。按 `qa-checklist.md` 檢查字幕、配音與音量。

## Blender 離線算圖

用 `python scripts/doctor.py` 檢查命令列能否找到 Blender 4.0+。需含 Cycles 與 NumPy 的 Blender，可用 `BLENDER_PATH` 指定執行檔。從同一講義取同幀、同解析度的 WebGL 與 Cycles 畫面，確認額外光影能幫助觀察再匯出。

| 模型 | 算圖重點 | 驗收 |
|---|---|---|
| lungs | 肺壁依視角改變透明度，支氣管與橫膈接受柔光 | 正面看得清分支與氣流 |
| contours | 保留高程頂點色，以斜光呈現坡向 | 陰影不代表高程或真實日照 |
| reaction | 原子表面反射、輪廓光 | 檢查化學鍵漸變與原子數守恆 |
| magnet、quake | 維持 `--gl` | 箭頭、波前和深度線優先 |

```bash
node scripts/render_seek.mjs out/map.html out/quick --gl --at 0,6,11,15 --size 1280x720
node scripts/render_seek.mjs out/map.html out/cycles --blender --at 0,6,11,15 --size 1280x720 --overlap
node scripts/render_seek.mjs out/map.html out/clip.mp4 --blender --from 8 --to 9 --samples 16 --size 1280x720
```

- `--blender` 自動啟用 WebGL。每格取出網格、實例變換、頂點色與正交相機。Cycles 輸出透明底圖，WebGL 依同格深度疊回等高線、切面、氣流或鍵結。文字和引線在原頁合成，保留對時。影片用 PNG 影格交給 ffmpeg。
- 顯示標記時，Blender 重新投影世界座標並和頁面圓點比對，誤差超過 0.5 像素就中止。舊版 HTML 先重新生成以啟用此檢查。另看遮擋、顏色及語意。
- `--samples` 是每個像素的採樣上限，預設 32，允許整數 1–1024。試片可用 8–16。反光、透明處有雜訊可試 64。支援 OpenImageDenoise 時使用內建降噪，缺少它的 Blender 4.x 以法線輔助雙邊濾波。單格逾時預設 180 秒，可用 `--frame-timeout` 調整。
- 取片段時讓起訖時間對齊幀界，`--to` 不含終點。完整匯出移除 `--from` 和 `--to`。Blender 不可用或題型不支援時會報錯，改用 `--gl` 可繼續快速出片。

## 延伸選單

下列 15 種分鏡需客製。依年級與問題選 2–3 個提案。記錄資料、尺度、比例、授權與簡化假設。沿用四段與同一幀重建機制。

| 學科與方案 | 參數 → 四個錨點 | 驗收重點 |
|---|---|---|
| 生物・心臟雙循環 | 心搏週期 → 右心室、肺循環、左心室、主動脈 | 瓣膜隨壓差啟閉，顏色依含氧狀態並加圖例 |
| 生物・眼球調焦 | 物距 → 角膜、晶狀體、光束會聚、視網膜 | 近物晶狀體曲率增加，剖面標光軸 |
| 生物・腎臟剖面 | 透明度 → 皮質、髓質、腎盂、輸尿管 | 血液與尿液路徑分層，切換標倍率 |
| 物理・載流直導線 | 電流大小與正負 → 導線、同心環、右手定則、反向 | 長直導線 B 按 1/r 減弱 |
| 物理・電磁感應 | 磁鐵速度 → 接近線圈、磁通改變、停住、遠離 | 停住時感應電動勢為零，進出反向 |
| 物理・光的折射 | 入射角 → 法線、入射光、折射光、臨界角 | 角度對法線量，從高折射率到低折射率才可能全反射 |
| 化學・晶格溶解 | 溶劑比例 → 晶格、表面離子、水合層、分散 | 總電荷守恆，水分子朝向正確 |
| 化學・酸鹼中和 | 相對粒子數 → 反應前、反應粒子、生成水、旁觀離子 | 電荷守恆，區分過量情況，說明水溶液條件 |
| 化學・動態平衡 | 速率常數 → 初態、雙向變化、速率交會、濃度平台 | 平衡時正逆速率相同，濃度不必相同 |
| 地科・板塊隱沒 | 聚合位移 → 海溝、震源帶、地函楔、火山弧 | 說明深度與時間壓縮，區分板塊和熔岩 |
| 地科・地球內部 | 剖面角 → 地殼、地函、外核、內核 | 顯示半徑比例，液態外核不傳遞剪切體波 |
| 地科・月相 | 公轉角 → 日照方向、向陽半球、地面視角、相位 | 俯視與觀測者視角同步，區分月相和月食 |
| 地理・集水區 | 降雨位置 → 坡向、分水嶺、支流、出水口 | 河網連通、窪地處理，水流遵循高程 |
| 地理・地形剖面 | 剖線端點 → A 點、交線、里程高程圖、B 點 | 斷面與地表共用 DEM，標垂直誇張 |
| 地理・日照陰影 | 緯度與時刻 → 方位角、高度角、日照坡、背光坡 | 標日期、時區、北向，陰影與太陽方向相反 |

新模型在 `templates/science/catalog.json` 宣告階段與標籤位置，獨立 JS 的 `makeModel()` 回傳純時間驅動函式 `(t,value) => ({points,stats,label,center,span})`。t 的整數部分為第 0–3 段，小數部分為段內進度。points 的目標是世界座標 THREE.Vector3。center 與 span 控制鏡頭中心與可視半高。不可用上一格累積狀態。用 `science_check.mjs --shots` 驗證每個錨點前後一格、首尾、極值、投影、離線載入及倒帶，再人工確認因果和遮擋。
