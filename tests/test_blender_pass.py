"""The browser checks also run in CI without the optional Cycles renderer."""
import os
from pathlib import Path
import shutil
import subprocess

import pytest

from conftest import SCRIPTS
from science_3d import compile_scene, render

pytestmark = pytest.mark.skipif(
    not shutil.which('node') or not (Path(SCRIPTS)/'node_modules/playwright').is_dir(),
    reason='requires Playwright Chromium')
cycles = pytest.mark.skipif(
    not shutil.which(os.environ.get('BLENDER_PATH') or 'blender'),
    reason='optional Blender with Cycles')
video = pytest.mark.skipif(not shutil.which('ffmpeg') or not shutil.which('ffprobe'), reason='ffmpeg')


def invoke(run, html, out, *args):
    return run('render_seek.mjs', html, out, '--size', '960x540', *args, runner=['node'])


def test_blender_rejects_incompatible_inputs(run, tmp_path, monkeypatch):
    html = tmp_path/'test.html'
    monkeypatch.setenv('BLENDER_PATH', str(tmp_path/'missing-blender'))
    html.write_text(render(compile_scene('magnet')), encoding='utf-8')
    r = invoke(run, html, tmp_path, '--at', '0', '--blender')
    assert r.returncode and '--gl' in r.stderr
    html.write_text(render(compile_scene('lungs')), encoding='utf-8')
    r = invoke(run, html, tmp_path, '--at', '0', '--blender', '--samples', '0')
    assert r.returncode and '--samples' in r.stderr
    r = invoke(run, html, tmp_path, '--at', '0', '--blender')
    assert r.returncode and 'BLENDER_PATH' in r.stderr
    assert not list(tmp_path.glob('*.png'))
    r = invoke(run, html, tmp_path, '--gl', '--at', '3.967,4,4.033')
    assert r.returncode == 0, r.stderr
    assert len(list(tmp_path.glob('*.png'))) == 3


@cycles
@video
@pytest.mark.parametrize('topic', ['contours', 'reaction', 'lungs'])
def test_cycles_changes_only_rendered_model(run, tmp_path, topic):
    import numpy as np
    html = tmp_path/'model.html'
    html.write_text(render(compile_scene(topic)), encoding='utf-8')

    def capture(name, *args):
        r = invoke(run, html, tmp_path/name, '--at', '11', '--overlap', *args)
        assert r.returncode == 0, r.stdout+r.stderr
        png = next((tmp_path/name).glob('*.png'))
        pixels = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', str(png),
                                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        return np.frombuffer(pixels, np.uint8).reshape(540, 960, 3)

    a = capture('web', '--gl')
    b = capture('cycles', '--blender', '--samples', '3')
    assert np.array_equal(a[:, :330], b[:, :330])
    assert np.array_equal(a[:70], b[:70])
    assert np.array_equal(a[430:], b[430:])
    assert np.count_nonzero(np.abs(a.astype(int) - b) > 8) > 1000
    assert b[110:380, 400:870].max() > 180


@cycles
def test_cycles_detects_misaligned_projection(run, tmp_path):
    html = tmp_path/'shifted.html'
    page = render(compile_scene('reaction'))
    html.write_text(page.replace('scene.userData.anchor=point.toArray();',
                                 'scene.userData.anchor=[10,10,10];'), encoding='utf-8')
    r = invoke(run, html, tmp_path, '--at', '0', '--blender', '--samples', '1')
    assert r.returncode and 'anchor drift' in r.stderr
    assert not list(tmp_path.glob('*.png'))


@cycles
@video
def test_cycles_movie_follows_timeline(run, tmp_path):
    html, mp4 = tmp_path/'molecule.html', tmp_path/'render.mp4'
    spec = dict(duration=1, fps=12, anchors=[dict(time=t) for t in (.1, .25, .5, .75)])
    html.write_text(render(compile_scene('reaction', spec, value=2)), encoding='utf-8')
    r = invoke(run, html, mp4, '--blender', '--samples', '2', '--to', '0.5')
    assert r.returncode == 0, r.stdout+r.stderr
    meta = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                    'stream=nb_frames,r_frame_rate', '-of', 'default', str(mp4)])
    assert b'nb_frames=6' in meta and b'r_frame_rate=12/1' in meta
