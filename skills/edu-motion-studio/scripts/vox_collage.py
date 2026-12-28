"""Build a local, seekable Vox paper collage from the studio's storyboard.json."""

import argparse
import base64
import io
import json
import math
import sys
from pathlib import Path

import image_reference
from style_apply import load_style, tokens_css

ROOT = Path(__file__).resolve().parents[1]
MOVES = ("static", "push_in", "pull_out", "pan", "tilt", "parallax", "element")
THEMES = ("field", "press", "archive")
EFFECTS = ("none", "assemble", "impact", "scatter")


def words(row, key):
    text = row.get(key)
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"缺少文字 {key}")
    return text.strip()


def pack_photo(path):
    # Decode the specified still only. Strip EXIF, comments, filenames and other non-pixel payloads.
    from PIL import Image, ImageOps

    with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as im:
        if im.width * im.height > 24_000_000 or getattr(im, "is_animated", False):
            raise ValueError("請提供單張 2400 萬像素以內的證據圖")
        clean = ImageOps.exif_transpose(im).convert("RGBA")
        clean.info.clear()
        stream = io.BytesIO()
        clean.save(stream, format="PNG")
        return "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode("ascii")


def compile_board(path, theme, reference):
    board = json.loads(path.read_text(encoding="utf-8-sig"))
    if (
        board.get("style") != "vox-paper"
        or not isinstance(board.get("scenes"), list)
        or not board["scenes"]
    ):
        raise ValueError("需用 vox-paper 風格卡並提供 scenes")
    theme = theme or board.get("theme", "field")
    if theme not in THEMES:
        raise ValueError(f"紙張主題限 {THEMES}")
    rows, assets, ids = [], {}, set()
    elapsed = 0
    punches = 0
    previous = None

    def number(n):
        return type(n) in (int, float) and math.isfinite(n)

    for sc in board["scenes"]:
        name = words(sc, "id")
        if name in ids:
            raise ValueError(f"重複幕號 {name}")
        ids.add(name)
        c = sc["collage"]
        duration = sc["duration_sec"]
        cut = c["cut"]
        if not (number(duration) and number(cut) and 1 <= cut <= duration - 1):
            raise ValueError(f"{name} 全景、特寫各至少一秒")
        if not (4 <= cut <= 6 and 4 <= duration - cut <= 6):
            print(f"{name} 偏離每鏡 4–6 秒的建議，核對旁白與讀圖時間", file=sys.stderr)
        moves = c["moves"]
        if not isinstance(moves, list) or len(moves) != 2 or any(m not in MOVES for m in moves):
            raise ValueError(f"{name} 請為兩鏡各選一個平面運鏡 {MOVES}")
        for move in moves:
            if previous == move:
                print(f"{name} 連續使用 {move}，確認是否有意延續視線", file=sys.stderr)
            previous = move
        effect = c.get("effect", "none")
        if effect not in EFFECTS:
            raise ValueError(f"紙張動作限 {EFFECTS}")
        punches += effect != "none"
        xy = c["focus"]
        if not isinstance(xy, list) or len(xy) != 2 or not all(number(n) and 0 <= n <= 1 for n in xy):
            raise ValueError(f"{name} focus 請填圖內相對座標 [x,y]，各為 0 到 1")
        credit = words(c, "source")
        rel = Path(words(c, "image"))
        photo = (path.parent / rel).resolve()
        if (
            rel.is_absolute()
            or not photo.is_relative_to(path.parent.resolve())
            or photo.suffix.lower() not in (".png", ".webp", ".jpg", ".jpeg")
        ):
            raise ValueError(f"{name} 圖片須位於分鏡目錄內，限 PNG、JPEG 或 WebP")
        if photo not in assets:
            assets[photo] = pack_photo(photo)
        rows.append(
            {
                "headline": words(sc, "title"),
                "label": words(c, "label"),
                "detail": words(c, "detail"),
                "image": list(assets).index(photo),
                "source": credit,
                "alt": words(c, "alt"),
                "focus": xy,
                "cut": cut,
                "moves": moves,
                "effect": effect,
                "start": elapsed,
                "duration": duration,
            }
        )
        elapsed += duration
    if punches > 2:
        print("建議只在開場和轉折保留強調動作", file=sys.stderr)
    card = image_reference.apply(load_style("vox-paper"), reference)
    data = {
        "theme": theme,
        "scenes": rows,
        "images": list(assets.values()),
        "duration": elapsed,
        "pinned": "layout" in (reference or {}),
        "layout": (reference or {}).get("layout", "right"),
        "safe": card["layout"]["safe"] / 1920,
    }
    source = (ROOT / "templates/vox.html").read_text(encoding="utf-8")
    return source.replace("/*TOKENS*/", tokens_css(dict(card, _local_fonts=True))).replace(
        "/*DATA*/", json.dumps(data, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("storyboard", type=Path)
    cli.add_argument("-o", "--out", type=Path, required=True)
    cli.add_argument("--theme", choices=THEMES, help="同一張 Vox 卡的三種編排")
    image_reference.arguments(cli)
    args = cli.parse_args()
    try:
        if args.out.suffix.lower() != ".html" or args.out.resolve() == args.storyboard.resolve():
            cli.error("請另指定 .html")
        data = {}
        image_reference.select(args, data)
        page = compile_board(args.storyboard, args.theme, data.get("reference"))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(page, encoding="utf-8")
        print(args.out)
    except (
        KeyError,
        TypeError,
        IndexError,
        ValueError,
        ImportError,
        OSError,
        OverflowError,
        AttributeError,
    ) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
