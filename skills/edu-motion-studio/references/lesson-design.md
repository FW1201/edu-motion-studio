# 數學、理工與地理的畫面設計規則

學科模組負責算式、物件、單位和錨點。**每次新製作仍須走原有的分鏡體檢、方向板、風格卡與畫面驗收**。內建講義可作為分鏡原型。影片要另看實際出片的畫面。

## 方向板如何選

1. 在分鏡寫下學生第一眼要看哪裡，哪個動作能讓他理解因果。依 [taste profile](taste-profile.md) 定義變化、動態與資訊密度，依 [方向板](direction-boards.md) 做三個不同構圖。沿用原流程的確認、自主與修改規則。
2. 每張放同一題的實際數據、同一時刻的圖或模型。比較主角大小、視線順序、取景和標記方式。把深底換成淺底但保留其餘安排，只算一個提案。選定後記在 `direction-approved.md`，保存 `style/tokens.json`。需要新構圖時按 [風格系統](style-system.md) 設計，別讓內建風格限制提案。
3. 依卡片的字體、色彩語意、構圖、材質、鏡頭和招牌動作製作。先取一張關鍵幀和一段包含轉折的短預覽。若看不出選定的風格，或遮住主要關係，先修版面與動作。

| 問題 | 適合的起點 | 畫面與動作 |
|---|---|---|
| 橢圓、投影、立體幾何 | `blueprint` | 格線、正交圖和虛實線。兩條焦半徑各用一色，公式、線段和量尺互相對應。動點移動時，兩色交界移動，總長不變。 |
| 函數、極限、數列 | `math-dark`、`chalkboard`、`whiteboard` | 曲線或數列佔主要面積，逐步補輔助線。亮色保留給正在推導的量，算式和說明分層。 |
| 肺部、分子、精細地貌 | `cinematic-3d` | 主光交代體積，輪廓光拉開層次，標記接到實體。比較 WebGL 和 Cycles 同幀，保留能看清內部或起伏的版本。 |
| 物理機構、磁場、震波 | `blueprint`、`low-poly` | 用量測刻度、方向箭頭或分面顯示關係。探針讀數跟物件同步，固定同一種量的顏色。 |
| 地形、集水區、坡度 | `cinematic-3d`、`low-poly`、`blueprint` | 先用斜光看地勢，再將同一座山轉到北向俯視。比例、等高距、垂直誇張與示意假設都要可讀。 |

內建數學 CLI 可用前兩列的四張卡，自然科單科 CLI 可用後三列的三張卡。其他卡和自訂構圖依原產線客製。寫實模型需保有結構精度，`low-poly` 只切換光影分面，不刪減數據或改動量測。鏡頭緩動與公式進場可用風格卡的時間參數，物理量、幀表和旁白同步必須維持原義。

## 產出與核對

從技能目錄執行。下例產生同一地形的三張預覽，可在建立方向板時挑選。正式方向板仍須有完整構圖、色票和動態設計。

```bash
for card in cinematic-3d blueprint low-poly; do
  python scripts/science_3d.py contours --style "$card" -o "out/$card.html"
  node scripts/render_seek.mjs "out/$card.html" "out/$card" --gl --at 11 --overlap
done
python scripts/math_lesson.py ellipse --style blueprint -o out/ellipse.html
node scripts/render_seek.mjs out/ellipse.html out/ellipse --at 2,8,13.5,20 --overlap
python scripts/style_lint.py assets/styles/blueprint.json templates/film.css templates/math --strict
node scripts/render_seek.mjs out/ellipse.html - --scan 0.25
```

- **講義和出片各看一次**。互動版要能拖曳、暫停和重播，手機直式可操作。`render_seek.mjs` 進入 `film` 構圖後，畫面應移除控制列、幀號、時鐘和作答欄，保留概念、步驟、讀數、來源。單張樣張也從該構圖截取。
- **縮圖檢查**。縮到手機寬度時，能否從主角看出題意？閱讀順序是否從圖形、標記走到結論？中文字按詞組斷行，避免一字獨占一行。圖面不疊裝飾性假刻度。
- **動態檢查**。逐段看開始、過渡、極值和結尾，核對色彩、對比、投影、遮擋與重播。焦點、投影線和箭頭要跟隨同一個物件。長片須依分鏡變化景別，避免連續套用同一分欄。
- **發佈檢查**。按 [驗收清單](qa-checklist.md) 跑風格與重疊掃描，並目視原尺寸和縮圖。改比例、加字幕或裁切後重新配置，保留單位和署名。自動檢查無錯不能取代人工審圖。

## 有教材與靜態參考時

先讀 [教材解析與設計](textbook-design.md)。教學圖、背景紙層、標籤與來源分開製作。只把核准維度帶入風格卡，檢查圖表、語意色、公式和鏡頭投影。對照同一時點的橫版和直版，再按 [課堂交付](classroom.md) 驗證操作與還原。
