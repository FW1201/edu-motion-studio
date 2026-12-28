"""Package reviewed standalone lessons only. No recursive traversal of a private textbook folder."""

import argparse
import hashlib
import json
import zipfile
from html import escape
from pathlib import Path

from style_apply import load_style, tokens_css

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="edu-course" version="1.0"
 xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
 xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2">
 <metadata><schema>ADL SCORM</schema><schemaversion>1.2</schemaversion></metadata>
 <organizations default="course"><organization identifier="course"><title>{title}</title>
 <item identifier="main" identifierref="sco"><title>{title}</title></item></organization></organizations>
 <resources><resource identifier="sco" type="webcontent" adlcp:scormtype="sco" href="index.html">
 <file href="index.html"/></resource></resources>
</manifest>"""


def build(manifest, style, scorm=False):
    config = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if config["schema"] != 1 or not config["chapters"] or not isinstance(config["title"], str):
        raise ValueError("課程需有標題、schema 1 和至少一章")
    chapters = []
    inputs = [manifest.resolve()]
    for row in config["chapters"]:
        if not all(
            isinstance(row.get(k), str) and row[k].strip() for k in ("lesson", "title", "objective")
        ):
            raise ValueError("每章請先核對 title，填寫 objective 與 lesson（已審核的 HTML）")
        path = (manifest.parent / row["lesson"]).resolve()
        if not path.is_relative_to(manifest.parent.resolve()) or path.suffix.lower() != ".html":
            raise ValueError("lesson 必須是目錄內已審核的 HTML")
        inputs.append(path)
        code = path.read_text(encoding="utf-8")
        if "window.__study=" not in code or "const lesson=" not in code:
            raise ValueError("請用 --practice 或 --questions 產生此章的講義")
        data, _ = json.JSONDecoder().raw_decode(code.split("const lesson=", 1)[1])
        if data.get("cues"):
            steps = [[c["title"], c["text"], c["frame"]] for c in data["cues"]]
        else:
            notes = next(r["notes"] for r in data["rows"] if r["n"] == data["initial"])
            steps = [
                [label, notes[i], round((i + 0.5) * data["fps"] * data["duration"] / 4)]
                for i, label in enumerate(["預測", "建構", "推導", "驗算"])
            ]
        chapters.append(
            {
                "title": row["title"],
                "objective": row["objective"],
                "html": code,
                "questions": [q["step"] for q in data["questions"]],
                "steps": steps,
            }
        )
    title = config["title"]
    payload = json.dumps({"title": title, "chapters": chapters}, ensure_ascii=False).replace("<", r"\u003c")
    key = hashlib.sha256(payload.encode()).hexdigest()[:20]
    source = (ROOT / "templates/course.html").read_text(encoding="utf-8")
    tokens = tokens_css(dict(load_style(style), _local_fonts=True))
    page = (
        source.replace("/*TOKENS*/", tokens)
        .replace("/*SCORM*/", json.dumps(scorm))
        .replace("/*KEY*/", json.dumps("edu-" + key))
        .replace("/*COURSE*/", payload)
    )
    return page, title, inputs


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("-o", "--out", type=Path, required=True)
    cli.add_argument("--scorm", action="store_true", help="封裝 SCORM 1.2 單一 SCO")
    cli.add_argument(
        "--style",
        default="blueprint",
        choices=sorted(p.stem for p in (ROOT / "assets/styles").glob("*.json")),
    )
    a = cli.parse_args()
    try:
        page, title, inputs = build(a.manifest, a.style, a.scorm)
        if a.out.resolve() in inputs or a.out.suffix.lower() != (".zip" if a.scorm else ".html"):
            cli.error("請另指定 .html，或 --scorm 搭配 .zip")
        a.out.parent.mkdir(parents=True, exist_ok=True)
        if a.scorm:
            with zipfile.ZipFile(a.out, "w", compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr("imsmanifest.xml", MANIFEST.format(title=escape(title)))
                z.writestr("index.html", page)
        else:
            a.out.write_text(page, encoding="utf-8")
        print(a.out)
    except (AttributeError, OSError, ValueError, TypeError, KeyError) as e:
        cli.error(str(e))


if __name__ == "__main__":
    main()
