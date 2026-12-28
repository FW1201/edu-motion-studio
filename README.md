# Edu Motion Studio｜教學動態影像工作室

**把學生看不懂的那一步，做成能看、能停、能動手試的教材。**

Edu Motion Studio 是給老師與教材設計者使用的 AI 技能。把題目、課本頁面或一段講解交給 Claude Code 或 Codex，它會規劃分鏡、設計畫面，用程式製作 **MP4 教學影片** 或 **HTML 互動教材**。你可以全程用中文描述需求，不必自己寫程式。

[第一次使用](#第一次使用) · [直接套用提問範例](#提問範例) · [看動畫示範](#動畫與手稿) · [進階製作手冊](docs/production.md)

[![讀懂等高線。Blender 立體地形上，金色等高線沿著山脊和山谷延伸，等高距為 100 公尺。](examples/gallery/cover.webp)](examples/gallery/)

## 什麼時候值得做動畫？

備課時先問自己，**如果只給學生看最後一張圖，他會漏掉哪一步？**

| 教學時機 | 學生卡在哪裡 | 可以請技能怎麼做 |
|---|---|---|
| 課前引起動機 | 會背「線密坡陡」，卻看不出地圖和山坡的關係 | 做一段短片，讓同一座山從側面轉到俯視，停在兩側坡面讓學生猜 |
| 課中拆解過程 | 看得懂吸氣和吐氣兩張圖，說不出胸腔怎麼變化 | 用 3D 剖面呈現橫膈移動和胸腔容積變化，讓標籤跟著構造移動 |
| 課中探索規律 | 以為橢圓上的點一移動，兩段焦半徑的和也會改變 | 做互動講義，讓學生先猜、再拖動點，比較兩段長度與總和 |
| 課後檢查理解 | 照例題會算，換一個條件就不會判斷 | 改變水平線高度，請學生預測它和拋物線有幾個交點，再顯示解釋 |

如果只是查一個名詞、抄一張表，或需要慢慢對照長文，先用靜態講義就好。等你找到想讓學生觀察的變化，再把那一段做成動畫。

## 第一次使用

1. **[安裝技能](#安裝技能)**。已安裝的人直接開啟 Claude Code 或 Codex，在教材專案中開始新對話。
2. **貼上題目或附上教材**。有整本課本時，指定章節或 PDF 頁碼。沒有附件也可以從一個常見誤解開始。
3. **先試做一幕**。把下面這段貼進對話，換掉年級、觀念或輸出格式即可。

> 請用 edu-motion-studio 幫我教國二地理。學生常把「等高線變少」理解成「山變平了」。請固定同一座山和比例尺，把等高距從 150 公尺改成 300 公尺。先讓學生猜，再讓他們操作滑桿，最後請他們解釋山坡有沒有變。做成手機能開的互動 HTML，先給我看一幕，不用配音。

**還不確定怎麼呈現？** 可以先說「請讀這兩頁，找出最值得動起來的一個概念，說明學生要看哪裡，先給我分鏡就好。」

## 怎麼想，才能讓動作幫助理解？

用上面的等高線課為例，從學生最後要能說出的那句話，倒推畫面。

1. **先定學習目標。** 學生能解釋「等高距改變了，山坡本身沒有變」。
2. **決定什麼動、什麼不動。** 固定山體、比例尺和視角，只改等高距。學生才看得出線條疏密為什麼變化。
3. **把答案留給學生。** 操作前先預測，操作後追問「要比較兩張地圖的坡度，還要確認哪些條件？」讓學生把規律用到新題目。
4. **最後才選畫風。** 建立空間感用 3D，追蹤推導用手寫板書，比對證據用 Vox 紙張拼貼。每次切鏡、放大或上色，都要能指出它幫學生看見了什麼。

全班要在同一刻停下討論，選 **MP4**。希望每個人能反覆試不同條件，選 **HTML**。兩者都需要時，可先做可操作的模型，再把選好的操作過程匯出成影片。

## 提問範例

通用句型可以記成 **教誰 → 卡在哪裡 → 讓他看到或操作什麼 → 怎麼確認學會了 → 交付形式**。知道多少就寫多少。

**手寫數學｜讓學生接著推下一步**

> 用高中生看得懂的方式推導等差數列求和。先寫出一列，再把同一列倒過來排在下方。對齊第一組後停兩秒，讓學生猜下一組的和。做成橫式 MP4，附上字幕，最後才出公式。

**課本與參考圖｜分清楚內容和畫風**

> 以附件 PDF 第 8 到 10 頁為內容依據，先列出要核對的數字、單位和圖號。另一張圖片只借左圖右文的構圖和留白。用 Vox 拼貼先給全圖，再放大關鍵證據，標示來源。先給我三張同題的畫面草圖。

**修改現有作品｜說清楚要保留什麼**

> 第 12 秒學生還在看橫膈，鏡頭就轉走了。請保留原配色和模型，讓視角多停兩秒，標籤跟著橫膈下降，下一句旁白和字幕一起往後移。先給我看修改前後的片段。

## 製作時要看什麼？

一般模式會在選畫面方向和第一幕樣片時等你確認。你可以要求「直接產出，最後說明設計理由」，讓助手自行選擇並驗收。付費生成、外部上傳或發布仍須先取得同意。

| 拿到的成果 | 最值得檢查的事 |
|---|---|
| 腳本與分鏡 | 題意、數值、單位和來源正確嗎？有沒有在學生預測前就說出答案？ |
| 三張方向板（同一幕的不同構圖） | 縮到手機大小，第一眼會看見要比較的兩條線，還是只看見大標題？ |
| 第一幕樣片 | 關掉聲音，還能看出哪個量在變嗎？標記有跟著物件嗎？ |
| 影片或互動講義 | 用實際上課的設備看一次。字幕讀得完嗎？學生能自己操作、重試並解釋結果嗎？ |

## 動畫與手稿

### 地理｜放大證據，讓學生自己判讀

[![Vox 動態拼貼。先看完整地形圖，再放大西坡，用紅筆圈出等高線密集的地方。](examples/gallery/vox.webp)](examples/vox/)

第一次播放先找出較陡的坡面。第二次看紅圈內的線距，說說判斷的依據。[看 Vox 拼貼分鏡](examples/vox/)

### 數學｜把圓上的高度畫成一條波

[![單位圓上的黃點逆時針移動，右邊同高度的綠點同步描出正弦曲線。](examples/gallery/wave.webp)](examples/gallery/wave.html)

看著左邊的黃點，猜猜右邊的綠點什麼時候會回到橫軸。[看正弦波原始碼](examples/gallery/wave.html)

### 自然觀察｜在花盤裡找數學

[![植物觀察手稿。向日葵花盤上的種子依黃金角排列，左側用兩條半徑標出約 137.5 度。](examples/gallery/seeds.webp)](examples/gallery/seeds.webp)

這張手稿用一條簡單的規則排出 840 顆種子。每放一顆就轉約 137.5°，再往外移一點。你能找到兩個方向的螺旋嗎？[看花盤的繪製方式](examples/gallery/seeds.html)

### 國文｜用紙偶演出「相爭」

[![鷸蚌相爭皮影戲。鷸鳥拍動翅膀，嘴尖仍被兩片蚌殼夾住，遠處可見漁船。](examples/gallery/puppet.webp)](examples/showcase/puppet.html)

看鷸鳥掙扎時，哪個部位始終留在原地？再請學生找出故事裡的第三個角色。[看紙偶關節設計](skills/edu-motion-studio/references/puppet-style.md)

[重製本頁配圖](examples/gallery/) · [手寫板書與數學藍圖](examples/showcase/) · [瀏覽 25 種風格](skills/edu-motion-studio/references/style-library.md) · [兩章互動課與題庫](examples/classroom/) · [更多作品](examples/)

## 安裝技能

使用支援 Agent Skills、可讀寫檔案和執行程式的工具。**第一次安裝**可[下載 ZIP](https://github.com/FW1201/edu-motion-studio/archive/refs/heads/main.zip) 並解壓縮，將裡面的 `skills/edu-motion-studio` 整個資料夾複製到下列位置。若目錄不存在，先建立它。

| 工具 | 放好後應該能找到的檔案 | 開始對話 |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | `~/.claude/skills/edu-motion-studio/SKILL.md` | `/edu-motion-studio` 後面接需求 |
| Codex | `~/.agents/skills/edu-motion-studio/SKILL.md` | `$edu-motion-studio` 後面接需求 |

`~` 代表你的使用者主目錄。也可以把技能裝在單一專案中，把上表的 `~` 換成專案根目錄即可。若曾安裝舊名 `code-animation-explainer`，先備份自訂內容，將舊版移出技能目錄，避免重複載入。

<details>
<summary>用 Git 安裝（擇一平台執行）</summary>

macOS 或 Linux。以下示範 Claude Code，Codex 請把兩處 `.claude` 換成 `.agents`。

```bash
git clone https://github.com/FW1201/edu-motion-studio.git
mkdir -p ~/.claude/skills
cp -R edu-motion-studio/skills/edu-motion-studio ~/.claude/skills/
```

Windows PowerShell。以下示範 Codex，Claude Code 請把 `.agents` 換成 `.claude`。

```powershell
git clone https://github.com/FW1201/edu-motion-studio.git
$destination = Join-Path $HOME ".agents/skills"
New-Item -ItemType Directory -Force -Path $destination
Copy-Item -Recurse -Path "edu-motion-studio/skills/edu-motion-studio" -Destination $destination
```

</details>

重新開啟工具後，先說「請用 edu-motion-studio 檢查製作互動講義需要的環境」。助手可執行 `scripts/doctor.py`，依任務補齊工具。只支援聊天的環境可以先規劃腳本和分鏡，輸出檔案需要可執行程式的環境。

## 進階使用與注意事項

- [教材與參考圖](skills/edu-motion-studio/references/textbook-design.md) 可以只借構圖、色調或留白。掃描辨識可能漏字，數字、負號和單位請對照原頁。展示原圖前確認使用權。
- [自然科 3D 與 Blender](docs/production.md#自然科-3d-實驗與動畫錨定) 優先尋找可用的開放模型，核對授權並標註來源。找不到合適模型時再自建。
- [數學動畫](docs/production.md#數學動畫與互動解題) 與 [互動課程](skills/edu-motion-studio/references/classroom.md) 提供參數範例、課中提問、跨章續讀和 SCORM 1.2 封裝。
- [製作手冊](docs/production.md) 收錄試做指令、工具安裝、配音、字幕、渲染和測試。[API 金鑰](skills/edu-motion-studio/references/api-keys.md) 請在自己的環境設定，不貼進對話或提交到 Git。

[技能規則](skills/edu-motion-studio/SKILL.md) · [更新紀錄](CHANGELOG.md) · [授權與來源](NOTICE.md)

<details>
<summary>致謝與設計參考</summary>

- 風格構築方法（方向板、定格幀構圖、hero element 連續敘事、運鏡預算、色彩推導、中文排印、反 AI 模板感、音訊雙軌、評審量表）改寫自 [huashu-design](https://github.com/alchaincyf/huashu-design)（MIT © alchaincyf 花叔）。
- 風格語法層（辨識特徵、原生招式、運鏡詞彙、媒材陷阱、變化空間）、閱讀時間規則、三候選結構與不重複檢查、聲音導演規則，以及白板、等距資訊圖、水墨、實機錄影四種風格，改寫自 [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)（MIT © LemoLab）。
- 手寫圖層使用 [Rough.js](https://github.com/rough-stuff/rough)（MIT © Preet Shihn，已附在 `assets/vendor/`），手寫草圖風格參考 [Excalidraw](https://excalidraw.com)（MIT）；Excalifont 字型為 [OFL-1.1](https://plus.excalidraw.com/excalifont)。
- 讀音檢核使用 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)（Apache-2.0）的離線模型 zipformer-ctc-zh 與 [SenseVoice](https://github.com/FunAudioLLM/SenseVoice)，拼音轉換使用 [pypinyin](https://github.com/mozillazg/python-pinyin)（MIT）。
- 分鏡體檢（`slideshow_risk.py`、`variation_check.py`）、taste profile、參考影片分析（`ref_analyze.py`）移植自 [OpenMontage](https://github.com/OpenMontageInc/OpenMontage)（AGPL-3.0）。
- 風格方向參考：[awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles)（CC BY 4.0 © HiAPI）、[awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)（MIT © yihui-dev）；只引用配方與原帖連結（第二輪）。
- 中文筆順資料 [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Make Me a Hanzi，字形取自文鼎 AR PL KaitiM），[Arphic Public License](skills/edu-motion-studio/vendor/hanzi/ARPHICPL.TXT)；`SK.write` 用它照筆順寫字。

以上皆調整為臺灣教學影片情境。

感謝 [DozenTwelve/Papermorph](https://github.com/DozenTwelve/Papermorph) 的教材結構、互動學習和動態驗收設計啟發。Vox 進階編排參考使用者提供的 Vox Explainer 工作流程。採用範圍見 [NOTICE](NOTICE.md)。

</details>

## License

[AGPL-3.0](LICENSE) © 2026 Kevin Wu (FW1201)。第三方元件與移植來源見 [`NOTICE.md`](NOTICE.md)；範例影片中的第三方截圖著作權屬原網站所有。

白話說明：
- **自己用、在課堂用、拿來做影片**：自由使用，做出來的影片不受 AGPL 約束。
- **修改這個 skill 再公開發布**（或架成網路服務給別人用）：修改後的版本也必須用 AGPL 開源。
- v2 以前的版本是 MIT，已經拿到那些版本的人不受影響。
