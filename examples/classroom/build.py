"""Generate an original mini textbook, read it locally, then package two reviewed lessons."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "skills/edu-motion-studio/scripts"


def textbook(path):
    with pymupdf.open() as doc:
        doc.set_metadata({"title": "從圖形找出不變量"})
        outline = []
        for n, (title, explain, question) in enumerate(
            [
                (
                    "橢圓的兩條焦半徑",
                    "定義　橢圓上任一點到兩焦點的距離和為 2a。",
                    "例題　長半軸 a = 5，短半軸 b = 3。兩條焦半徑的和是多少？",
                ),
                (
                    "等高線與坡度",
                    "定義　等高線連接海拔相同的點。",
                    "活動　將等高距從 150 公尺改為 300 公尺，實際坡度改變了嗎？",
                ),
            ],
            1,
        ):
            outline.append([1, title, n])
            page = doc.new_page(width=700, height=400)
            for y, text, size in [(80, title, 26), (144, explain, 17), (216, question, 16)]:
                page.insert_text((48, y), text, fontname="china-t", fontsize=size)
        doc.set_toc(outline)
        doc.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    a = parser.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)

    def run(name, *args):
        subprocess.run([sys.executable, SCRIPTS / (name + ".py"), *args], check=True)

    textbook(out / "source.pdf")
    run("textbook", out / "source.pdf", "-o", out / "private")
    run("image_reference", HERE.parent / "showcase/sketch.png", "-o", out / "direction")
    for script, topic, style in [
        ("math_lesson", "ellipse", "blueprint"),
        ("science_3d", "contours", "cinematic-3d"),
    ]:
        run(
            script,
            topic,
            "--style",
            style,
            "--reference",
            out / "direction/profile.json",
            "--borrow",
            "layout,spacing",
            "--practice",
            "-o",
            out / (topic + ".html"),
        )
    shutil.copyfile(HERE / "course.json", out / "course.json")
    run("course", out / "course.json", "-o", out / "study.html")
    run("course", out / "course.json", "--scorm", "-o", out / "study-scorm.zip")
    run("explore_map", HERE / "map.json", "-o", out / "map.html")
