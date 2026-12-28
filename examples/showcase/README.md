# 四張教學動畫樣張

四張均由專案程式渲染，尺寸為 1920 × 1080。點圖開啟原始 PNG。

| 手寫解說 • 光合作用 | 3D 建模 • 等高線 |
|---|---|
| [![光合作用的手寫圖解](sketch.png)](sketch.png) | [![由三角網格計算等高線](terrain.png)](terrain.png) |
| **皮影戲 • 鷸蚌相爭** | **數學藍圖 • 橢圓的兩條焦半徑** |
| [![鷸蚌相爭，漁人得利](puppet.png)](puppet.png) | [![焦半徑與雙色量尺](ellipse.png)](ellipse.png) |

## 重製

從 repo 根目錄執行。需 Python、SymPy、Node.js 22+、Playwright Chromium 與繁體中文字型。地形原圖使用 Blender 4.3.2 Cycles、48 samples。沒有 Blender 可用 `--gl` 產生 WebGL 版本。

```bash
python -m pip install sympy
npm ci --prefix skills/edu-motion-studio/scripts
npx --prefix skills/edu-motion-studio/scripts playwright install chromium
python examples/showcase/build.py out/showcase
python examples/showcase/build.py out/preview --only terrain --gl --size 1280x720
```

`--only` 接受 `sketch`、`terrain`、`puppet` 或 `ellipse`。出圖可獨立分享。手寫與皮影的 HTML 原檔是建置模板，建置後的手寫網頁需保留此 repo 的字型和筆順資源位置。字型和不同 Blender 版本可能讓輸出稍有差異。

- 手寫用 `sketch-board`、[Rough.js](https://github.com/rough-stuff/rough)、[hanzi-writer-data](https://github.com/chanind/hanzi-writer-data) 和既有手寫範例的本機字型，呈現光合作用的概念關係，未配平化學方程式。
- 地形用 `cinematic-3d`、[Three.js](https://github.com/mrdoob/three.js) 及 [Blender](https://www.blender.org/)。選用程式生成的雙峰地形，讓高度、切面、等高線可逐點驗算。未引用外部地形模型或真實測繪資料。
- 皮影用 `puppet-shadow`，以 SVG 繪製鷸鳥、河蚌、漁人、透光幕布與關節。
- 藍圖用 `blueprint` 與 [SymPy](https://github.com/sympy/sympy)，由實際座標繪製兩條焦半徑與等長量尺。

專案與原始碼見 [FW1201/edu-motion-studio](https://github.com/FW1201/edu-motion-studio)，資源授權見 [NOTICE](../../NOTICE.md)。
