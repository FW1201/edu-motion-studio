"""本機量測參考圖。只將核准的構圖、背景色調或留白轉成既有風格卡參數。"""

import argparse
import copy
import json
import re
import subprocess
from pathlib import Path

FIELDS = ("layout", "palette", "spacing")


def analyze(path):
    import numpy as np
    from PIL import Image, ImageOps

    with Image.open(path) as im:
        if im.width * im.height > 50_000_000:
            raise ValueError("參考圖超過 5000 萬像素，請提供較小的圖檔")
        im = ImageOps.exif_transpose(im)
        size = im.size
        im.thumbnail((360, 360))
        im = im.convert("RGBA")
        base = Image.new("RGB", im.size, "white")
        base.paste(im, mask=im.getchannel("A"))
    if min(base.size) < 12:
        raise ValueError("參考圖太窄，無法分析構圖")
    pixels = np.asarray(base).astype(float)
    h, w = pixels.shape[:2]
    edge = np.concatenate([pixels[0], pixels[-1], pixels[:, 0], pixels[:, -1]])
    bg = np.median(edge, axis=0)
    delta = np.linalg.norm(pixels - bg, axis=2)
    gy, gx = np.gradient(pixels, axis=(0, 1))
    detail = np.sqrt((gy**2 + gx**2).sum(axis=2))
    # Combining broad shapes and fine strokes prevents small lettering dominating a filled diagram.
    mass = np.clip((delta - 18) / 90, 0, 1) + 0.6 * np.clip((detail - 6) / 48, 0, 1)
    if mass.mean() < 0.004:
        raise ValueError("圖像近乎空白，請另選有主體的參考圖")
    center = [
        float(np.average((np.arange(n) + 0.5) / n, weights=mass.sum(axis=i))) for i, n in enumerate([w, h])
    ]
    quiet = (delta < 28) & (detail < 12)
    cells = [
        [round(float(c.mean()), 3) for c in np.array_split(row, 3, axis=1)]
        for row in np.array_split(quiet, 3)
    ]
    x, y = center
    layout = "left" if x < 0.45 else "right" if x > 0.55 else "center"
    colors = (
        base.quantize(colors=8, method=Image.Quantize.MAXCOVERAGE, kmeans=3).convert("RGB").getcolors(8)
    )

    def hexcode(c):
        return "#" + "".join(f"{round(x):02X}" for x in c)

    return {
        "schema": 1,
        "size": size,
        "focus": [round(x, 3), round(y, 3)],
        "layout": layout,
        "negative_space": round(float(quiet.mean()), 3),
        "quiet_grid": cells,
        "edge_density": round(float((detail > 25).mean()), 3),
        "ground": hexcode(bg),
        "colors": [
            {"hex": hexcode(c), "share": round(n / (w * h), 4)} for n, c in sorted(colors, reverse=True)
        ],
    }


def arguments(parser):
    parser.add_argument("--reference", type=Path, help="本機參考圖，或 image_reference.py 的 profile.json")
    parser.add_argument("--borrow", help="選用 layout,palette,spacing，預設只借 layout")


def select(args, data):
    if not args.reference:
        if args.borrow:
            raise ValueError("--borrow 需要 --reference")
        return
    path = args.reference
    profile = (
        json.loads(path.read_text(encoding="utf-8-sig"))
        if path.suffix.lower() == ".json"
        else analyze(path)
    )
    fields = (args.borrow or "layout").split(",")
    if set(fields) - set(FIELDS):
        raise ValueError("--borrow 僅可選 layout,palette,spacing")
    if not isinstance(profile, dict) or profile.get("schema") != 1:
        raise ValueError("未知參考圖格式")
    layout, bg, space = (profile.get(k) for k in ("layout", "ground", "negative_space"))
    if (
        layout not in ("left", "center", "right")
        or not isinstance(bg, str)
        or not re.fullmatch("#[a-fA-F0-9]{6}", bg)
        or type(space) not in (int, float)
        or not 0 <= space <= 1
    ):
        raise ValueError("參考圖參數無效")
    # Never embed filenames, source pixels, free text or arbitrary CSS from the profile.
    data["reference"] = {
        k: v for k, v in {"layout": layout, "palette": bg, "spacing": space}.items() if k in fields
    }


def apply(card, reference):
    if not reference:
        return card
    from style_apply import contrast_report, rgb

    result = copy.deepcopy(card)
    if "palette" in reference:
        # Keep ink and the full set of semantic colours. Tint surfaces only, back off on contrast loss.
        ground = rgb(reference["palette"])
        limits = {(fg, bg): min(ratio, need) for fg, bg, ratio, need in contrast_report(card)}
        for strength in (0.28, 0.18, 0.10, 0.04, 0):
            for name in ("bg", "surface"):
                original = rgb(card["color"][name])
                result["color"][name] = "#" + "".join(
                    f"{round(255 * (v * (1 - strength) + t * strength)):02X}"
                    for v, t in zip(original, ground)
                )
            if all(ratio >= limits[fg, bg] for fg, bg, ratio, _ in contrast_report(result)):
                break
        result["tint"] = strength
    if "spacing" in reference:
        result["layout"]["safe"] = round(76 + reference["spacing"] * 48)
    result["reference"] = reference
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("image", type=Path)
    cli.add_argument("-o", "--out", required=True, type=Path, help="新建私有分析目錄")
    cli.add_argument("--ocr", help="需要核對圖中題幹與標籤時才啟用本機 OCR，例如 chi_tra+eng")
    args = cli.parse_args()
    try:
        data = analyze(args.image)
        extracted = None
        if args.ocr:
            if not re.fullmatch(r"[a-zA-Z0-9_+]+", args.ocr):
                cli.error("無效的 OCR 語言")
            job = subprocess.run(
                ["tesseract", str(args.image.resolve()), "stdout", "-l", args.ocr],
                check=False,
                capture_output=True,
                timeout=90,
            )
            if job.returncode:
                raise ValueError(job.stderr.decode(errors="replace")[:300])
            extracted = job.stdout.decode()
        args.out.mkdir(parents=True)
        (args.out / ".gitignore").write_text("*\n")
        (args.out / "profile.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        focus = {"left": "偏左，文字置右", "right": "偏右，文字置左", "center": "居中，文字分層"}[
            data["layout"]
        ]
        summary = (
            f"""# 靜態參考圖分析

尺寸 {data["size"][0]} × {data["size"][1]}。視覺重量中心 {data["focus"]}（左上為原點），估計{focus}。
接近背景的低細節區約 {data["negative_space"]:.0%}，高頻邊緣約 {data["edge_density"]:.0%}。
邊緣底色 {data["ground"]}。主要色群依面積排序為 {"、".join(c["hex"] for c in data["colors"])}。

九宮格留白比例，由上至下、由左至右

"""
            + "\n".join("　".join(f"{v:.0%}" for v in row) + "  " for row in data["quiet_grid"])
            + """

## 對照原圖後填寫

- 圖的用途（題目證據／構圖／色溫／筆觸／可直接使用的素材）與使用者原話
- 主體輪廓、圖文層次、標記線、光向與遮擋。文字密集區可能被誤判成主體
- 採用哪一項、放棄哪一項及理由。字型名稱、運動方式與精確數值不可由色塊推論
- 用同題方向板比較原版、只借構圖、只借色調。核對標籤、對比、讀數和出處
"""
        )
        if extracted is not None:
            (args.out / "ocr.txt").write_text(extracted, encoding="utf-8")
            summary += "\n圖中文字另存 ocr.txt。逐一核對負號、上下標與箭頭方向。\n"
        (args.out / "reference-image.md").write_text(summary, encoding="utf-8")
        print(summary)
    except (ValueError, OSError, ImportError, subprocess.TimeoutExpired) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
