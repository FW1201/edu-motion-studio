# NOTICE

edu-motion-studio（舊名 code-animation-explainer）
Copyright (C) 2026 Kevin Wu (FW1201)

本專案自 v3 起以 **GNU Affero General Public License v3.0**（AGPL-3.0）發布，全文見 [`LICENSE`](LICENSE)。
v2 以前（commit `b6c1241` 之前）的版本以 MIT 發布，已取得那些版本的人仍可依 MIT 使用。

## 移植自 OpenMontage（AGPL-3.0）

來源：<https://github.com/OpenMontageInc/OpenMontage>，commit `2e003e65fa99a0f329478a2c1cdcf26bc481933a`。
以下檔案移植並修改自 OpenMontage，檔頭都有標註原始路徑。修改內容：拿掉 `tools.base_tool`／`tool_registry` 框架、改讀本 skill 的 `storyboard.json` 欄位、改成可單獨執行的 CLI、加入中文規則。

| 本專案檔案 | OpenMontage 原始檔 |
|---|---|
| `skills/edu-motion-studio/scripts/slideshow_risk.py` | `lib/slideshow_risk.py` |
| `skills/edu-motion-studio/scripts/variation_check.py` | `lib/variation_checker.py` |
| `skills/edu-motion-studio/scripts/sb_fields.py` | `lib/delivery_promise.py`（類型清單） |
| `skills/edu-motion-studio/scripts/ref_analyze.py` | `tools/analysis/video_analyzer.py`、`scene_detect.py`、`frame_sampler.py`、`audio_energy.py`、`transcript_fetcher.py`、`video_downloader.py` |
| `skills/edu-motion-studio/scripts/style_to_remotion.py`、`templates/remotion/src/types.ts` | `lib/hyperframes_style_bridge.py`、`remotion-composer/src/Root.tsx`（ThemeConfig 結構，改寫） |
| `skills/edu-motion-studio/references/taste-profile.md` | `skills/meta/taste-direction.md` |
| `skills/edu-motion-studio/references/reference-analysis.md` | `skills/meta/video-reference-analyst.md` |

## 數學與動畫設計參考

本專案獨立實作講義、渲染與驗算。下列專案提供設計觀念，未引入其程式、範例媒體或字型。立體題使用既有的 Three.js，生成網頁保留 MIT 聲明。

| 參考專案與閱讀版本 | 授權 | 設計觀念 |
|---|---|---|
| [EduLab](https://github.com/wy51ai/edulab/tree/7951cb04bb8a5ea8586ccc640c8b569dc68135e5) © 2026 WY (@akokoi1) | Apache-2.0 | 精確計算、解析與立體幾何、預測練習、分步板書 |
| [AI 3D Animator](https://github.com/matinsizen/ai-3d-animator-skill/tree/9f3a91fe651c4a61d78084cfc260f48a118913bf) © 2026 matinsizen | MIT | 幀表、鏡頭設計、重播驗證 |
| [Inkworks](https://github.com/Moh4696/inkworks-skill/tree/8769b7d4191088a94448294d7bd28ae84d34906c) © 2026 exploraX | MIT | 工程圖虛實線、標註分欄、單一參數與可拖曳時間軸 |

## HuBMAP 肺部模型與示範圖

[Kristen Browne、Heidi Schlehlein（2022），3D Reference Organ for Lung, Male v1.2](https://doi.org/10.48539/HBM787.FWXN.723)，[HuBMAP CCF 3D Reference Object Library](https://github.com/hubmapconsortium/ccf-3d-reference-object-library)，資料來自美國國家醫學圖書館 Visible Human Male。[原始 GLB](https://github.com/hubmapconsortium/ccf-3d-reference-object-library/blob/f1a3a63f110e27ff0736047d52d04dba5d3087f9/VH_Male/v1.2/VH_M_Lung.glb) 按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授權，見[作品授權紀錄](https://github.com/hubmapconsortium/hra-kg/blob/7950003fff8a837f252551eb777055cfd8186e6d/digital-objects/ref-organ/lung-male/v1.2/raw/metadata.yaml)。

原始模型按需下載。開放模型版講義與 `examples/science-3d/lungs-hubmap.png` 選取肺段和氣道、重設比例及材質，另以程式加入呼吸形變、橫膈和氣流示意。轉載請保留原作署名與授權。

## 課堂與動態拼貼設計參考

- [DozenTwelve/Papermorph，參考版本 f1fb0c7](https://github.com/DozenTwelve/Papermorph/tree/f1fb0c74c6de7851170e971033db18fed3a95fcc)，[MIT](https://github.com/DozenTwelve/Papermorph/blob/f1fb0c74c6de7851170e971033db18fed3a95fcc/LICENSE)，Copyright (c) 2026 TedKaczynski。參考其教材拆解、分層視覺分析、可操作章節、角色動作與逐格驗收思路。本專案依原有風格卡和時間軸重新實作，未內附該專案的引擎或教材。
- 使用者提供之 Advibly Vox Explainer 設計文件（SKILL、beat-layer、prompt-guide、motion-collage、models-and-gotchas）。採用故事節奏、全景與局部配對、印刷層次與穩定性檢查的設計概念。新撰本機模板與示例，未收錄原文件或接入其平台。
- 選用 PDF 解析依賴 [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html)（AGPL 或商業授權）。圖像量測使用 [Pillow](https://python-pillow.org/) 與 [NumPy](https://numpy.org/)，選用 [Tesseract](https://github.com/tesseract-ocr/tesseract) 做本機 OCR。上述依賴由使用者按需另行安裝。
- `examples/vox/` 為本專案自製合成地形。`examples/classroom/` 使用原創兩頁教材、虛構地圖和本專案手寫樣張。教科書、參考照片或題庫的使用權由各自權利人保留。

## 其他第三方

| 項目 | 授權 | 位置 |
|---|---|---|
| [Rough.js](https://github.com/rough-stuff/rough) © Preet Shihn | MIT | `assets/vendor/rough.js`、`rough.LICENSE` |
| [three.js](https://github.com/mrdoob/three.js) r159 © three.js authors | MIT | `assets/vendor/three.min.js`、`three.LICENSE` |
| [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Make Me a Hanzi，字形 AR PL KaitiM） | Arphic Public License | `vendor/hanzi/ARPHICPL.TXT` |
| [huashu-design](https://github.com/alchaincyf/huashu-design) © alchaincyf | MIT | 風格構築方法（改寫） |
| [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) © LemoLab | MIT | 風格語法層、四種風格（改寫） |
| [awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles) © HiAPI，commit `66740f9` | CC BY 4.0 | 風格配方（v3 第二輪的 `references/style-recipes.md`） |
| [awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) © yihui-dev，commit `92aee2f` | MIT | 風格方向參考與案例連結（v3 第二輪） |
| 範例中的網頁截圖 | 著作權屬原網站 | `examples/` |
