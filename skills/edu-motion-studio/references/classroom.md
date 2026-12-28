# 課堂交付與離線驗收

以下在技能目錄執行。先完成 [教材核對與設計](textbook-design.md)。只做影片時可直接沿用原有命令。練習和課程封裝都是選用功能。

## 從影片切入練習

```bash
python scripts/math_lesson.py ellipse --style blueprint --practice -o publish/ellipse.html
python scripts/science_3d.py contours --style cinematic-3d --practice -o publish/contours.html
```

五種數學和五種自然科單課各有一題。播放到題目時暫停，也可按「動手試試」。橢圓第三步可拖動點或用左右鍵，等高線可實際改變等高距。輸入錯誤看提示，答對或看解釋後回到講解。練習結束還原原本的參數與講解時間。`__study` 處理作答，影片用 `__seek(秒)`，不把練習介面錄進影片。

自訂時用 `--questions questions.json` 取代 `--practice`。下例配預設橢圓。更改參數、改題、換年級時同時修改提示、正解和原因。

```json
[
  {"step":2,"prompt":"焦點在哪條軸上？","choices":["長軸","短軸"],"answer":0,"hints":["","比較兩條直徑。"],"why":"兩焦點都在長軸上。"},
  {"step":3,"prompt":"長半軸是 5，兩焦半徑和是多少？","answer":"10","hint":"比較長軸長度。","why":"距離和是 2a，所以是 10。"}
]
```

`step` 是 1–4 的階段號，依序每階段最多一題。選擇題答案從 0 計，`hints` 逐項對應。數值答案填字串，可用整數、有限小數或分數，依有理數比較。`lowest: true` 僅接受整數或最簡分數。等高線題可加 `target: 300`，要求先操作到指定等高距。題庫隨網頁提供，適合形成性評量。

## 章節、進度與 LMS

把校訂後的 `course.json` 和可信任的單課 HTML 放在同一發布目錄。每章都需有題庫。只列出核對過的檔案，切勿將不明網頁當講義執行。

```json
{"schema":1,"title":"從圖形找不變量","chapters":[
  {"title":"橢圓","objective":"拖動 P 點，比較兩段的和。","lesson":"ellipse.html"},
  {"title":"坡度","objective":"改變等高距，實際坡度會變嗎？","lesson":"contours.html"}
]}
```

```bash
python scripts/course.py publish/course.json -o study.html
python scripts/course.py publish/course.json --scorm -o class.zip
```

- `study.html` 把指定講義嵌入單檔，支援切章、捲動閱讀、練習及清除本機紀錄。同一瀏覽器按課程內容分開儲存。無痕或本機檔案的儲存權限可能受限。捲動模式只展示重點幀，不提交答案。
- SCORM 1.2 單一 SCO 以 `cmi.suspend_data` 續讀，首答答對題數除以全課題數為成績。答對或看解釋計該題已完成，補答不改首答分數。全章都完成才回報 completed。網站瀏覽器測試不能替代目標 LMS 的匯入、續讀、成績與退課實測。超過平台資料長度或連線失敗時看頁首警示，過長課程拆包。

## 地理與歷史探索

`python scripts/explore_map.py map.json --style blueprint -o atlas.html`。`title` 與 `source` 必填。`features` 內每項放 GeoJSON `geometry`，支援 Polygon、MultiPolygon、LineString、MultiLineString，可按站號指定 `from`、`to`。`stops` 依序放 `name`、`point`（經緯度）、`text`。採等距圓柱投影，適合局部示意，不用來量測面積或精確距離。跨換日線須另行拆分。史地界線逐期核對資料版本、年代與授權。可點地圖、按鍵盤或每站六秒輸出影片。地圖和 Vox 各為獨立頁面，不當作有題庫的章節封裝。

## 檢查橫直版與轉場

```bash
node scripts/lesson_review.mjs publish/ellipse.html qa/wide --step 0.5
node scripts/lesson_review.mjs publish/ellipse.html qa/phone --portrait
node scripts/lesson_review.mjs publish/ellipse.html qa/firefox --firefox --step 2
node scripts/render_seek.mjs publish/contours.html qa/stills/ --size 1080x1920 --at 3,8,13 --gl
```

需在 scripts 安裝 Playwright 和所選瀏覽器。`frames.png` 核對閱讀順序，`trail.png` 疊看圖形漂移，`review.json` 列逐幀差異、候選重疊、近空白、安全區與停留。程式錯誤或檢出的越界會失敗。抽樣無法看出所有畫面問題，仍要核對切點前後一格、極值、來源、手機及色彩對比。判讀和結論的刻意停頓要保留。實際操作另測答錯、看提示、答對、離開還原、重載續讀。

重複試算相同的自然科 Cycles 幀時，可給 `render_seek.mjs` 加 `--gl --blender --cycles-cache work/cache`。只在模型、視角、解析度、取樣、算圖程式與 Blender 版本相符且快取校驗通過時重用。換設備或調整算圖環境後用新目錄。快取留在私有工作區。
