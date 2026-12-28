# 哪一側比較陡？

三幕、六鏡、27 秒。自製示意地形，北朝上，每 50 公尺一條等高線。用西坡與東坡的水平間距帶出判讀條件。地形是此例獨立的數學模型，沒有對應真實地點。`relief.py` 可用 NumPy 和 Pillow 重繪 `ridge.png`。

在儲存庫根目錄執行。已附地圖，建置 HTML 只需 Python 與 Pillow。重製影片須先依主說明安裝 Playwright、Chromium、ffmpeg 與繁中字型。

```bash
python skills/edu-motion-studio/scripts/vox_collage.py examples/vox/storyboard.json -o out/vox.html
node skills/edu-motion-studio/scripts/render_seek.mjs out/vox.html out/frames/ --at 2,6,11,16,20,25
node skills/edu-motion-studio/scripts/render_seek.mjs out/vox.html out/vox.mp4 --size 720x1280 --fps 24
```

HTML 可拖曳重播。影片為無聲視覺樣片，`storyboard.json` 內有旁白稿。橫版可分別指定 `--theme field`、`--theme press`、`--theme archive`，用同一秒比較三種方向。改圖後重新量測 `focus` 和核對 `source`。[編排與動效說明](../../skills/edu-motion-studio/references/vox-style.md)
