# 從兩頁課本到互動課

在儲存庫根目錄執行。建置時請指定新目錄。

```bash
python -m pip install numpy sympy "PyMuPDF>=1.25,<2" "Pillow>=11,<13"
python examples/classroom/build.py out/mini-course
```

1. `source.pdf` 是程式自製的繁體中文小課本。`private/` 有分章索引、逐頁摘錄、頁圖和備課草案，`direction/` 是專案手寫樣張的參考圖分析。
2. 腳本以事先校訂的 `course.json` 和兩個對應範本示範教師選擇。只借用版面和留白，橢圓保留藍圖，等高線保留 3D 光影。換教材要重新核對題意、設計分鏡和題庫。
3. 用支援 WebGL 的瀏覽器開 `study.html`。按「動手試試」拖動橢圓上的點，或在等高線章調整等高距。也可切換「捲動閱讀」。`study-scorm.zip` 供 SCORM 1.2 平台測試。`map.html` 是獨立虛構流域探索。
4. 自訂題庫示例可另跑 `python skills/edu-motion-studio/scripts/math_lesson.py ellipse --questions examples/classroom/questions.json -o out/custom.html`。更改題目參數時一併修正題庫。

[教材和參考圖流程](../../skills/edu-motion-studio/references/textbook-design.md) · [章節與評量](../../skills/edu-motion-studio/references/classroom.md)
