import json
import shutil
import zipfile
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest
from conftest import ROOT, SCRIPTS
from image_reference import analyze, apply
from math_lesson import TOPICS, build
from science_3d import CATALOG, compile_scene
from study import configure
from style_apply import contrast_report, load_style

FITZ = pytest.importorskip("pymupdf")
Image = pytest.importorskip("PIL.Image")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_book(run, tmp_path):
    pdf = tmp_path / "private.pdf"
    with FITZ.open() as doc:
        for line in ["Index", "Definition of an ellipse", "Figure 1. F1 + F2 = 10", "Exercises", ""]:
            doc.new_page().insert_text((60, 80), line)
        doc.set_toc([[1, "Front", 1], [2, "Geometry", 2], [2, "Practice", 4]])
        doc.save(pdf)
    assert "ch03" in run("textbook.py", pdf, "--level", "2", "--list").stdout
    out = tmp_path / "work"
    r = run("textbook.py", pdf, "--level", 2, "--only", "ch02", "ch03", "-o", out)
    assert r.returncode == 0, r.stderr
    assert [(x["start"], x["end"]) for x in read(out / "sections.json")] == [(1, 1), (2, 3), (4, 5)]
    assert not (out / "ch01").exists()
    assert read(out / "course.json")["chapters"][0]["candidates"] == ["ellipse"]
    assert read(out / "course.json")["chapters"][1]["review"] == [5]
    assert (out / "ch03/p0005.png").exists()
    info = read(out / "ch02/pages.json")[1]
    assert info["number"] == 3 and info["items"][0]["roles"] == ["figure", "formula"]
    assert (out / "ch02/p0003.png").exists()
    assert run("textbook.py", pdf, "-o", out).returncode
    manual = tmp_path / "sections.json"
    manual.write_text('[{"start":1,"end":3,"title":"A"},{"start":3,"end":5,"title":"B"}]')
    assert run("textbook.py", pdf, "--sections", manual, "-o", tmp_path / "bad").returncode
    assert run("textbook.py", pdf, "--pages", "1-9", "-o", tmp_path / "bad").returncode
    assert (
        run("textbook.py", pdf, "--pages", "2-3", "--images", "none", "-o", tmp_path / "peek").returncode
        == 0
    )
    assert not list((tmp_path / "peek").rglob("*.png"))


def test_reference(tmp_path, run):
    im = Image.new("RGB", (240, 160), "#e7dfb3")
    im.paste("#105774", (8, 9, 95, 142))
    src = tmp_path / "private-photo.png"
    im.save(src)
    assert analyze(src)["layout"] == "left"
    im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(tmp_path / "right.png")
    assert analyze(tmp_path / "right.png")["layout"] == "right"
    profile = tmp_path / "ref"
    r = run("image_reference.py", src, "-o", profile)
    assert r.returncode == 0, r.stderr
    before = load_style("blueprint")
    result = run(
        "style_apply.py", "blueprint", "--reference", profile / "profile.json", "--out", tmp_path / "style"
    )
    assert result.returncode == 0, result.stderr
    after = read(tmp_path / "style/tokens.json")
    assert before["color"] == after["color"] and after["reference"] == {"layout": "left"}
    for card in Path(SCRIPTS).parent.joinpath("assets/styles").glob("*.json"):
        original = read(card)
        revised = apply(original, {"palette": "#e7dfb3"})
        assert all(
            b[2] >= min(a[2], a[3]) for a, b in zip(contrast_report(original), contrast_report(revised))
        )
        assert all(
            original["color"][k] == revised["color"][k] for k in ("primary", "ink", "accent", "accent-2")
        )
    out = tmp_path / "lesson.html"
    assert (
        run("math_lesson.py", "ellipse", "--reference", src, "--borrow", "spacing", "-o", out).returncode
        == 0
    )
    assert src.name not in out.read_text() and "window.__study=" not in out.read_text()
    tamper = profile / "profile.json"
    tamper.write_text('{"schema":1,"layout":"</script>","ground":"#000000","negative_space":0}')
    assert run("math_lesson.py", "ellipse", "--reference", tamper, "-o", out).returncode


@pytest.mark.parametrize("topic", list(TOPICS) + list(CATALOG))
def test_bank(topic):
    data = build({"topic": topic}) if topic in TOPICS else compile_scene(topic)
    configure(SimpleNamespace(reference=None, borrow=None, questions=None, practice=True), data)
    q = data["questions"][0]
    assert q["step"] == 3 and q["frame"] > 0 and q["why"]


@pytest.mark.parametrize(
    "bank",
    [
        [],
        [{"step": 2, "prompt": "Test", "answer": "1/0", "why": "A"}],
        [{"step": 2, "prompt": "Test", "answer": 2, "choices": ["A", "B"], "why": "B"}],
        [{"step": 5, "prompt": "Test", "answer": "1", "why": "C"}],
        [{"step": 1, "prompt": "Test", "answer": "1", "why": "A"}] * 2,
    ],
)
def test_question_input(tmp_path, run, bank):
    file = tmp_path / "bank.json"
    file.write_text(json.dumps(bank))
    assert run("math_lesson.py", "ellipse", "--questions", file, "-o", tmp_path / "lesson.html").returncode


@pytest.mark.skipif(
    not shutil.which("node") or not (Path(SCRIPTS) / "node_modules/playwright").is_dir(),
    reason="needs Playwright Chromium",
)
def test_classroom(tmp_path, run):
    rows = []
    for cli, k in [("math_lesson", "ellipse"), ("science_3d", "contours")]:
        r = run(
            cli + ".py",
            k,
            "--style",
            "blueprint",
            "--practice",
            "--reference",
            Path(ROOT) / "examples/showcase/sketch.png",
            "-o",
            tmp_path / (k + ".html"),
        )
        assert r.returncode == 0, r.stderr
        rows.append(
            {"title": k, "lesson": k + ".html", "objective": "Try it", "review": "PRIVATE-RAW-TEXT"}
        )
    source = tmp_path / "course.json"
    source.write_text(json.dumps({"schema": 1, "title": "Geometry & maps", "chapters": rows}))
    r = run("course.py", source, "-o", tmp_path / "class.html")
    assert r.returncode == 0, r.stderr
    assert "PRIVATE-RAW-TEXT" not in (tmp_path / "class.html").read_text()
    r = run("course.py", source, "--scorm", "-o", tmp_path / "course.zip")
    assert r.returncode == 0, r.stderr
    with zipfile.ZipFile(tmp_path / "course.zip") as z:
        assert set(z.namelist()) == {"index.html", "imsmanifest.xml"}
        ElementTree.fromstring(z.read("imsmanifest.xml"))
        (tmp_path / "index.html").write_bytes(z.read("index.html"))
    r = run("explore_map.py", Path(ROOT) / "examples/classroom/map.json", "-o", tmp_path / "map.html")
    assert r.returncode == 0, r.stderr
    r = run(Path(ROOT) / "tests/classroom.cjs", tmp_path, runner=["node"])
    assert r.returncode == 0, r.stderr + r.stdout


def test_ocr_flags_dropped_digits(monkeypatch):
    import ocr_review

    scans = {"3": "橢圓，短半軸 b =   。", "6": "橢圓，短半軸 b = 3。"}

    def mock_run(cmd, **kwargs):
        assert kwargs["input"] == b"pixels"
        return SimpleNamespace(returncode=0, stdout=scans[cmd[-1]].encode())

    monkeypatch.setattr(ocr_review.subprocess, "run", mock_run)
    raw, review = ocr_review.recognize(b"pixels", "chi_tra+eng")
    assert raw == scans["3"] and review["alternate"] == scans["6"]
    assert review["numbers_differ"] and review["alternate_numbers"] == ["3"]
    assert ocr_review.numbers("x = −２.５ 及 8/9") == ["-2.5", "8/9"]
    scans["3"] = scans["6"]
    assert ocr_review.recognize(b"pixels", "chi_tra+eng")[1] is None
