# 數學動畫與互動解題

先按[學科畫面設計規則](lesson-design.md)確認方向板、風格卡與影片構圖。用實際模型或算式驗收，保留互動版和影片版的不同用途。

## 從教學問題開始

1. 復述已知、未知、定義域與單位。遇到圖片題保留原始符號和數值。若圖形比例和條件衝突，以明示條件推導，註明示意圖限制。
2. 找出學生容易誤判的地方。例如「底邊不動，錐高加倍，角度也會加倍嗎？」先畫可測試的關係，再計算答案。
3. 分成預測、建構、推導、驗算四步，每步 6 秒。固定變數顏色與標籤，使用一個滑桿做控制變因實驗。指定了其他時長、旁白或不同問題時可另寫客製分鏡。
4. 符合下表才使用內建題型。題目超出範圍時依原題擴寫，禁止悄悄改數據。對照原式、幾何結構與參數極值，解答報告保留精確值，顯示小數才取近似。

## 題型與驗算

| 題型 | 可變與固定參數（整數） | 觀察與驗算 |
|---|---|---|
| `ellipse` | 長半軸 a 4–9，短半軸 b 1–3 | 焦點 (±f,0)，f²=a²−b²。點 P=(a cos θ,b sin θ) 到焦點的距離為 a±f cos θ，利用 a>f 確認開方的正號。驗算距離和 2a。 |
| `pyramid` | 高 h 1–9，底邊 side 2–10 | 正四角錐底面中心 O、頂點 S、稜 AB 中點 M。OM、SM 同時垂直 AB，二面角取 ∠SMO。tan ∠SMO = 2h/side。報告中的精確角以弧度表示，課堂用度數。 |
| `derivative` | 切點橫座標 a −3–3，常數 c −2–2 | y=x²+c。h≠0 時才可將差商化簡為 2a+h，取極限後用微分交叉驗算。圖形橫縱軸比例不同，斜率取座標差。 |
| `quadratic` | 水平線高度 k −3–7，平移量 h −2–2 | 在實數範圍解 (x−h)²=k。檢查 k<0、k=0、k>0，分別為零、一、兩個交點。 |
| `sequence` | 項數 n 2–12，公差 d 1–5，首項 1 | 將兩份等差數列反向配對，每欄等高。除以二得到前 n 項和，以逐項加法驗算。另測奇數個項。 |

每次講義只變第一個參數。按「還原題目」回到原值，拖時間軸或用左右鍵移動一格。預測題可重試。前端預載所有答案以支援離線回饋，適合課堂練習，請勿當成保密測驗。

## 在技能目錄執行

```bash
python -m pip install sympy
python scripts/math_lesson.py --list
python scripts/math_lesson.py ellipse --seed 42 --style chalkboard -o out/ellipse.html --report out/ellipse.json
python scripts/math_lesson.py pyramid --style blueprint -o out/pyramid.html --report out/pyramid.json
node scripts/math_check.mjs out/ellipse.html out/pyramid.html
node scripts/render_seek.mjs out/pyramid.html - --scan 0.25
node scripts/render_seek.mjs out/pyramid.html out/pyramid.mp4
```

題型可以換成 JSON 路徑，例如以下檔案。

```json
{"topic":"pyramid","params":{"side":6,"h":4},"style":"blueprint","seed":42}
```

使用 `--seed` 時固定隨機種子，只補未指定的參數。命令列的 `--style` 與 `--seed` 優先於檔案。可選 `math-dark`、`blueprint`、`whiteboard` 和 `chalkboard`。輸入只接受白名單和整數，不能傳入 Python 或任意代數程式。教師報告的 `rows` 包含所有可選值的題幹、解題步驟、驗算結果與顯示答案。

## 設計與驗收

- 圓錐曲線用相同比例的橫縱軸。立體題用 Three.js 正交鏡頭投影到 SVG，顯示虛實線、交稜和截面。正對截面時才畫角弧。量值從空間座標推導，避免拿螢幕投影直接量角。
- 使用舊題生成變式時保留原題另存檔案，分清原題與練習。先給一個預測問題，再讓學生改值、對照、驗算，最後說明為什麼另一個答案不成立。
- 預設影片 24 秒、30 fps。匯出固定原題。檢查第 0、180、360、540 格及相鄰格，再看最後一格。驗收工具另測 390 像素寬度、斷網、作答、參數、重播與播放。影片另驗幀率、時長和文字遮擋。
- 交付 HTML、參數來源、驗算報告，使用者需要影片時另附 MP4。需逐字配音的客製題依 `build_captions.py` 的幕表對時，保留可重播的時間函式。
