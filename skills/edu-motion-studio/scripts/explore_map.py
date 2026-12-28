"""Build a local SVG atlas from reviewed GeoJSON features and ordered stops."""

import argparse
import json
import math
from pathlib import Path

from style_apply import load_style, tokens_css

ROOT = Path(__file__).resolve().parents[1]


def build(spec, style="blueprint"):
    if not all(isinstance(spec.get(k), str) and spec[k].strip() for k in ("title", "source")):
        raise ValueError("請附上標題、資料來源與授權")
    if not spec.get("stops") or not spec.get("features"):
        raise ValueError("至少需要一個圖徵與停靠點")
    paths, coords = [], []

    def point(v):
        if (
            len(v) != 2
            or not all(type(x) in (float, int) for x in v)
            or not -180 <= v[0] <= 180
            or not -90 <= v[1] <= 90
        ):
            raise ValueError("座標須為 [經度,緯度]")
        coords.append(v)
        return v

    for feature in spec["features"]:
        g = feature["geometry"]
        shape, coordinates = g["type"], g["coordinates"]
        if shape not in ("LineString", "MultiLineString", "Polygon", "MultiPolygon"):
            raise ValueError("僅支援線段和多邊形")
        polygon = shape.endswith("Polygon")
        for group in coordinates if shape.startswith("Multi") else [coordinates]:
            rings = group if polygon else [group]
            if not rings:
                raise ValueError("圖徵不可為空")
            for ring in rings:
                if len(ring) < 2 or polygon and (len(ring) < 4 or ring[0] != ring[-1]):
                    raise ValueError("線段至少兩點，多邊形須閉合")
                for v in ring:
                    point(v)
            start, end = feature.get("from", 1), feature.get("to", len(spec["stops"]))
            if type(start) != int or type(end) != int or not 1 <= start <= end <= len(spec["stops"]):
                raise ValueError("from、to 請填起訖站號")
            paths.append({"rings": rings, "fill": polygon, "start": start, "end": end})
    for stop in spec["stops"]:
        if not all(isinstance(stop.get(k), str) and stop[k].strip() for k in ("name", "text")):
            raise ValueError("各站需要名稱和說明")
        point(stop["point"])
    x, y = zip(*coords)
    width, height = max(x) - min(x), max(y) - min(y)
    if width > 180 or not (width or height):
        raise ValueError("請先拆分跨換日線資料，檢查可見範圍")
    factor = math.cos(math.radians((max(y) + min(y)) / 2))
    scale = min(840 / max(width * factor, 1e-9), 530 / max(height, 1e-9))

    def project(v):
        return [
            round(480 + (v[0] - (maxx + minx) / 2) * scale * factor, 2),
            round(320 - (v[1] - (maxy + miny) / 2) * scale, 2),
        ]

    minx, maxx, miny, maxy = min(x), max(x), min(y), max(y)
    for item in paths:
        item["d"] = " ".join(
            "M"
            + " L".join("{:g} {:g}".format(*tuple(project(v))) for v in ring)
            + ("Z" if item["fill"] else "")
            for ring in item.pop("rings")
        )
    data = {
        "title": spec["title"],
        "source": spec["source"],
        "paths": paths,
        "stops": [{"name": s["name"], "text": s["text"], "xy": project(s["point"])} for s in spec["stops"]],
    }
    page = (ROOT / "templates/atlas.html").read_text(encoding="utf-8")
    return page.replace("/*TOKENS*/", tokens_css(dict(load_style(style), _local_fonts=True))).replace(
        "/*DATA*/", json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("spec", type=Path)
    cli.add_argument("-o", "--out", type=Path, required=True)
    cli.add_argument("--style", choices=["blueprint", "data-journal", "whiteboard"], default="blueprint")
    args = cli.parse_args()
    try:
        if args.out.resolve() == args.spec.resolve():
            cli.error("輸入輸出須分開")
        html = build(json.loads(args.spec.read_text(encoding="utf-8-sig")), args.style)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(html, encoding="utf-8")
    except (IndexError, KeyError, TypeError, AttributeError, ValueError, OSError) as e:
        cli.error(str(e))
