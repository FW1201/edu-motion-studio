import json
import shutil
from pathlib import Path

import pytest
from conftest import ROOT, SCRIPTS
from vox_collage import compile_board

Image = pytest.importorskip("PIL.Image")
EXAMPLE = Path(ROOT) / "examples/vox/storyboard.json"


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("cut", 0),
        ("cut", float("nan")),
        ("moves", ["orbit", "static"]),
        ("image", "../hidden.png"),
        ("source", ""),
        ("focus", [1, 1.1]),
        ("effect", "warp"),
    ],
)
def test_vox_rejects(tmp_path, key, value):
    source = tmp_path / "storyboard.json"
    board = json.loads(EXAMPLE.read_text())
    board["scenes"][0]["collage"][key] = value
    source.write_text(json.dumps(board))
    with pytest.raises(ValueError):
        compile_board(source, None, {})


def test_safe_fields(tmp_path, run):
    board = json.loads(EXAMPLE.read_text())
    board["scenes"][0].update(title="</script><script>oops()", narration="PRIVATE")
    src = tmp_path / "storyboard.json"
    src.write_text(json.dumps(board))
    image = Image.new("RGB", (300, 200), "#259add")
    image.paste("#ffef9d", (40, 50, 180, 160))
    image.save(tmp_path / "ridge.png")
    for theme in ("field", "archive", "press"):
        out = tmp_path / (theme + ".html")
        r = run(
            "vox_collage.py",
            src,
            "-o",
            out,
            "--theme",
            theme,
            "--reference",
            tmp_path / "ridge.png",
            "--borrow",
            "spacing",
        )
        assert r.returncode == 0, r.stderr
        content = out.read_text()
        assert all(s not in content for s in ("</script><script>", "PRIVATE", "ridge.png", "@import"))
        assert content.count("data:image/png;base64,") == 1
        assert '"theme": "' + theme + '"' in content and '"pinned": false' in content


@pytest.mark.skipif(
    not shutil.which("node") or not (Path(SCRIPTS) / "node_modules/playwright").is_dir(),
    reason="needs Chromium",
)
def test_vox_render(tmp_path, run):
    out = tmp_path / "demo.html"
    assert run("vox_collage.py", EXAMPLE, "-o", out).returncode == 0
    r = run(Path(ROOT) / "tests/vox.cjs", out, runner=["node"])
    assert r.returncode == 0, r.stdout + r.stderr

    # Compositing the same translucent layers in separate Chromium paints can round
    # a channel by one level. Exact geometry, styles and text are checked in vox.cjs.
    import numpy as np

    for width in (960, 390):

        def frame(label, width=width):
            with Image.open(f"{out}.{width}.{label}.png") as im:
                return np.asarray(im, dtype=np.int16)

        delta = np.abs(frame("first") - frame("replay"))
        assert delta.max() <= 1 and delta.mean() < 0.001
