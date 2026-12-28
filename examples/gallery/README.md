# 首頁圖集

| 配圖 | 設計與來源 |
|---|---|
| [讀懂等高線](cover.webp) | [山體](mountain.py) 以 501 × 501 高度網格建模，沿用工作室的 Cycles 燈光，將等高線按同一表面的高度著色。[標題與背景](cover.html) 單獨排版。這是原創示意地形，有垂直誇張。金線每隔 100 公尺一條。 |
| [哪一側比較陡](vox.webp) | 取自 [Vox 示範課](../vox/) 第一幕。從全圖切入西坡，選取部分時間點並延長讀圖停留。這張地圖與首圖是兩個獨立模型，等高距為 50 公尺。 |
| [正弦波](wave.webp) | [原生 SVG](wave.html) 用同一個角度同步計算圓周點和正弦曲線。每六秒一圈。 |
| [向日葵裡的黃金角](seeds.webp) | [程式手稿](seeds.html) 使用理想化的葉序模型，第 n 個點的半徑與 √n 成正比，角度增量為 180° × (3 − √5)。 |
| [鷸蚌相爭](puppet.webp) | [皮影戲範例](../showcase/puppet.html) 的七秒動作。以鳥嘴與蚌殼的接觸點約束頭部的轉動。 |

## 重製

從儲存庫根目錄執行。需要 Python、Pillow、Blender 4.3、Node.js、Playwright Chromium、支援 libwebp_anim 的 ffmpeg，以及 Noto Serif CJK TC 和 Noto Sans CJK TC。下列指令會重建本資料夾的 WebP。

```bash
python -m pip install "Pillow>=11,<13"
npm ci --prefix skills/edu-motion-studio/scripts
npx --prefix skills/edu-motion-studio/scripts playwright install chromium
python skills/edu-motion-studio/scripts/vox_collage.py examples/vox/storyboard.json -o examples/gallery/renders/vox.html
python examples/showcase/build.py examples/gallery/renders --only puppet --size 832x468
blender -b -P examples/gallery/mountain.py -- examples/gallery/renders
node examples/gallery/render.cjs examples/gallery/renders
```

最後一行可加上單一名稱，例如 `wave`。靜態圖和動畫都會先在 renders 產生 PNG，方便核對畫面。中間檔已由專案的 Git 忽略規則排除。
