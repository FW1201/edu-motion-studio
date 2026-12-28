"""本機讀取教科書。PDF 順序從 1 開始，頁碼範圍含首尾。"""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import ocr_review

TOPICS = {
    "ellipse": "橢圓|椭圆|焦半徑|ellipse",
    "sequence": "等差數列|等差数列|arithmetic sequence",
    "pyramid": "正四角錐|正四棱锥|square pyramid",
    "derivative": "切線|微分|導數|derivative|tangent line",
    "quadratic": "拋物線|抛物线|parabola",
    "contours": "等高線|等高线|等高距|contour line",
    "magnet": "磁場|磁场|磁力線|magnet",
    "lungs": "肺|支氣管|支气管|lung|bronch",
    "quake": "地震波|震央|seismic wave",
    "reaction": "碘化氫|碘化氢|hydrogen iodide",
}
MARKS = {
    "figure": r"^(?:圖|图|表|fig(?:ure)?\.?|table)\s*[0-9一二三四五六七八九十]",
    "exercise": r"^(?:例題?|练习|練習|習題|問題|思考|活動|實驗|example|exercise|question)|[?？]$",
    "concept": r"^(?:定義|定理|性質|公式|重點|definition|theorem|property)",
    "formula": r"[=∑√≈≠∫→⇌±≥≤²³]|[0-9]\s*(?:cm|km|m/s|公尺|公里|°|％|%)",
}


def sections(doc, level, manual):
    if manual:
        rows = json.loads(manual.read_text(encoding="utf-8-sig"))
    else:
        marks = [(title, page) for depth, title, page in doc.get_toc() if depth == level]
        if not marks:
            return [{"id": "ch01", "title": "全書（未分章）", "start": 1, "end": len(doc)}]
        if marks[0][1] > 1:
            marks.insert(0, ("前置頁", 1))
        rows = [
            {"title": t, "start": n, "end": marks[i + 1][1] - 1 if i + 1 < len(marks) else len(doc)}
            for i, (t, n) in enumerate(marks)
        ]
    nxt = 1
    if not isinstance(rows, list):
        raise TypeError("章節表須為陣列")
    checked = []
    for i, r in enumerate(rows, 1):
        if not isinstance(r, dict) or not isinstance(r.get("title"), str) or not r["title"].strip():
            raise ValueError(f"第 {i} 節缺少標題")
        lo, hi = r.get("start"), r.get("end")
        if type(lo) != int or type(hi) != int or not nxt == lo <= hi <= len(doc):
            raise ValueError(f"章節重疊、跳頁或書籤倒序，預期從第 {nxt} 頁起。請用 --sections 校訂")
        checked.append({"id": f"ch{i:02d}", "title": r["title"], "start": lo, "end": hi})
        nxt = hi + 1
    if nxt != len(doc) + 1:
        raise ValueError("章節表必須完整涵蓋 PDF")
    return checked


def raster(page, edge):
    import pymupdf

    zoom = min(3, edge / max(page.rect.width, page.rect.height))
    return page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).tobytes("png")


def extract(page, lang):
    # Avoid materializing embedded image data in text-only runs.
    import pymupdf

    blocks = page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES, sort=True)[
        "blocks"
    ]
    lines = []
    for block in blocks:
        for line in block.get("lines", []):
            spans = line["spans"]
            text = "".join(x["text"] for x in spans).strip()
            if text:
                lines.append((text, max(x["size"] for x in spans), line["bbox"]))
    text = "\n".join(x[0] for x in lines)
    images = [list(i["bbox"]) for i in page.get_image_info()]
    source = "text"
    review = None
    if (
        not text
        or (
            images
            and (
                len(text.strip()) < 20
                or any((x2 - x1) * (y2 - y1) > 0.65 * page.rect.get_area() for x1, y1, x2, y2 in images)
            )
        )
        or "\ufffd" in text
    ):
        source = "review"
        if lang:
            recognized, review = ocr_review.recognize(raster(page, 2600), lang)
            if recognized:
                text, source = recognized, "ocr"
                lines = [(t.strip(), 0, None) for t in text.splitlines() if t.strip()]
    items = []
    for line, size, bbox in lines:
        roles = [kind for kind, regex in MARKS.items() if re.search(regex, line, re.IGNORECASE)]
        if roles:
            items.append({"roles": roles, "text": line, "bbox": bbox})
    topics = [k for k, pattern in TOPICS.items() if re.search(pattern, text, re.IGNORECASE)]
    return {
        "number": page.number + 1,
        "label": page.get_label(),
        "source": source,
        "ocr_review": review,
        "page_box": list(page.rect),
        "rotation": page.rotation,
        "heading": max(lines, key=lambda x: x[1])[0][:120] if lines else "",
        "images": images,
        "vector_paths": len(page.get_cdrawings()),
        "items": items,
        "candidates": topics,
    }, text


def lesson_brief(row, pages):
    """Keep quotations private. Give the author page-level tasks, never a fabricated solution."""
    out = [
        f"# {row['title']} · 備課索引",
        "",
        "先對照教師指定範圍，核對圖號、定義域、單位與必備知識。下列是搜尋線索。",
        "逐頁摘錄只供核對。公開版另寫解說、重繪圖形，註明教材版本和來源。",
        "",
        "| PDF 頁 | 版面標題候選 | 證據 | 建議回看 |",
        "|---|---|---|---|",
    ]
    targets = {}
    for p in pages:
        evidence = {r for item in p["items"] for r in item["roles"]}
        labels = [
            name
            for role, name in (
                ("concept", "定義"),
                ("formula", "算式或單位"),
                ("figure", "圖說"),
                ("exercise", "例題或提問"),
            )
            if role in evidence
        ]
        if p["images"] or p["vector_paths"]:
            labels.append("圖像或向量")
        reason = []
        if p["source"] != "text":
            reason.append("核對原頁")
        if p.get("ocr_review"):
            reason.append(ocr_review.warning(p["ocr_review"]))
        if "formula" in evidence:
            reason.append("逐符號回代")
        if "figure" in evidence or p["images"]:
            reason.append("配對圖例、軸與單位")
        heading = p["heading"].replace("|", "／")[:32]
        out.append(f"| {p['number']} | {heading} | {'、'.join(labels)} | {'、'.join(reason)} |")
        for t in p["candidates"]:
            targets.setdefault(t, []).append(str(p["number"]))
    out.extend(["", "## 教案候選與原頁", ""])
    for topic, numbers in targets.items():
        tool = (
            "math_lesson"
            if topic in ("ellipse", "sequence", "quadratic", "pyramid", "derivative")
            else "science_3d"
        )
        out.append(f"- PDF {', '.join(numbers)} → `{tool}.py {topic}`。先比對參數與題意。")
    if not targets:
        out.append("未匹配內建題型。依課本概念、例題和觀察量客製。")
    out += [
        "",
        "## 分鏡前逐項完成",
        "",
        "- [ ] 用自己的話寫下本課學完能解決的問題與先備條件",
        "- [ ] 在 facts.md 記錄每個數值或引文的章節、頁碼、來源和查證結果",
        "- [ ] 設計不同數值的示範題與遷移題，各自驗算。保留原題時核對使用權利",
        "- [ ] 指定主角、不變量、允許操作的量、常見誤解和答錯時的視覺提示",
        "- [ ] 用同題比較不同構圖，填好 course.json 的 objective 與 lesson 後才封裝",
    ]
    return "\n".join(out) + "\n"


def make(args):
    import pymupdf

    with pymupdf.open(args.pdf) as doc:
        if not doc.is_pdf or doc.needs_pass or not len(doc):
            raise ValueError("需要未加密、有頁面的 PDF")
        if args.list:
            print(f"{len(doc)} 頁，以下是書籤層級、PDF 頁碼與標題")
            for depth, title, n in doc.get_toc():
                print(depth, n, title)
        if args.level < 1:
            raise ValueError("層級從 1 起")
        if args.pages:
            m = re.fullmatch(r"(\d+)(?:-(\d+))?", args.pages)
            if not m or not 1 <= int(m[1]) <= int(m[2] or m[1]) <= len(doc):
                raise ValueError("頁碼格式為 2 或 2-5，須在 PDF 內")
            rows = [{"id": "preview", "title": "指定頁面", "start": int(m[1]), "end": int(m[2] or m[1])}]
        else:
            rows = sections(doc, args.level, args.sections)
        if args.list:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
            return
        if not args.out or args.out.exists():
            raise ValueError("請用 -o 指定新目錄，避免覆寫教師校訂")
        if args.only and set(args.only) - {x["id"] for x in rows}:
            raise ValueError("找不到指定章節")
        if args.ocr and not re.fullmatch(r"[a-zA-Z0-9_+]+", args.ocr):
            raise ValueError("OCR 語言例 chi_tra+eng")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
            out = Path(tmp) / "material"
            out.mkdir()

            def write(path, data):
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            write(out / "sections.json", rows)
            (out / ".gitignore").write_text("*\n")
            course = {
                "schema": 1,
                "title": doc.metadata.get("title") or args.pdf.stem,
                "terms": {},
                "direction": "",
                "chapters": [],
            }
            for row in rows:
                if args.only and row["id"] not in args.only:
                    continue
                folder = out / row["id"]
                folder.mkdir()
                pages, content, facts = (
                    [],
                    [],
                    ["# 證據與待核對項目", "圖號、數值、正負號、單位和圖文對應須逐頁確認。"],
                )
                for n in range(row["start"], row["end"] + 1):
                    page = doc[n - 1]
                    info, text = extract(page, args.ocr)
                    pages.append(info)
                    content.extend([f"## PDF {n} · {info['source']}", text or "〔請檢視頁圖〕"])
                    facts.append(f"\n## PDF {n}")
                    if info["source"] != "text":
                        facts.append("- [ ] 回看頁圖核對全文，OCR 及無文字頁不視為已驗證")
                    if review := info["ocr_review"]:
                        filename = f"p{n:04}.alternate.txt"
                        (folder / filename).write_text(review["alternate"], encoding="utf-8")
                        facts.append(f"- [ ] {ocr_review.warning(review)} 比對 {filename} 與 text.md。")
                    for item in info["items"]:
                        facts.append(f"- [ ] {'/'.join(item['roles'])} · {item['text']}")
                    if args.images == "all" or (
                        args.images == "auto"
                        and (
                            info["source"] != "text"
                            or info["images"]
                            or info["vector_paths"]
                            or info["items"]
                        )
                    ):
                        (folder / f"p{n:04}.png").write_bytes(raster(page, 1800))
                write(folder / "pages.json", pages)
                (folder / "lesson-brief.md").write_text(lesson_brief(row, pages), encoding="utf-8")
                (folder / "text.md").write_text("\n\n".join(content), encoding="utf-8")
                (folder / "facts.md").write_text("\n".join(facts) + "\n", encoding="utf-8")
                course["chapters"].append(
                    dict(
                        row,
                        candidates=sorted({t for p in pages for t in p["candidates"]}),
                        review=[p["number"] for p in pages if p["source"] != "text"],
                        objective="",
                        lesson="",
                    )
                )
            write(out / "course.json", course)
            out.rename(args.out)
            print(json.dumps(course, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf", type=Path)
    cli.add_argument("-o", "--out", type=Path)
    cli.add_argument("--level", type=int, default=1)
    cli.add_argument("--list", action="store_true", help="檢查書籤或校訂章節表，不提取內容")
    cli.add_argument("--sections", type=Path, help="完整章節表 JSON")
    selection = cli.add_mutually_exclusive_group()
    selection.add_argument("--only", nargs="+", help="只提取指定章節，例如 ch02 ch04")
    selection.add_argument("--pages", help="預覽一段實際 PDF 頁碼，忽略書籤")
    cli.add_argument("--images", choices=["auto", "none", "all"], default="auto")
    cli.add_argument("--ocr", metavar="LANG", help="對疑似掃描頁使用本機 Tesseract")
    args = cli.parse_args()
    try:
        if args.pages and args.sections:
            cli.error("--pages 不使用章節表")
        make(args)
    except (ImportError, OSError, TypeError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        cli.error(str(exc))
