import json
from pathlib import Path
import shutil
import subprocess

import pytest

from conftest import SCRIPTS, ROOT
from science_3d import CATALOG, compile_scene, render


@pytest.mark.parametrize('topic', CATALOG)
def test_science_default(topic):
    data = compile_scene(topic)
    assert (data['fps'], data['frames']) == (30, 480)
    assert [c['frame'] for c in data['cues']] == [0, 120, 240, 360]
    assert data['cues'][1]['check_frames'] == [119, 120, 121]
    html = render(data)
    assert '@import url' not in html and 'three.js authors' in html
    assert '/*DATA*/' not in html and 'function makeModel()' in html
    with pytest.raises(ValueError):
        compile_scene(topic, value=data['parameter'][3]+1)


def test_voice_and_camera_anchors():
    example = Path(ROOT)/'examples/science-3d'
    spec = json.loads((example/'voice.json').read_text(encoding='utf-8'))
    timeline = json.loads((example/'timeline.json').read_text(encoding='utf-8'))
    vo = example/'mock-vo'
    spec['anchors'][1]['view'] = [40, 25]
    cues = compile_scene('lungs', spec, timeline, vo)['cues']
    assert [c['frame'] for c in cues] == [0,120,255,360]
    assert (cues[1]['yaw'], cues[1]['pitch']) == (40,25)
    spec['anchors'][3]['nth'] = 3
    with pytest.raises(ValueError, match='第 3 次'):
        compile_scene('lungs',spec,timeline,vo)
    spec['anchors'][3]['nth'] = 2
    timeline[1]['dur'] = 3
    with pytest.raises(ValueError, match='超出幕長'):
        compile_scene('lungs',spec,timeline,vo)


@pytest.mark.parametrize('bad', [
    {'time':0.001}, {'time':-1}, {'time':10}, {'time':float('nan')}, {'time':2,'view':[0,100]},
    {'scene':'s1','word':'數值'}, {'time':1,'word':'字'}, {'time':True}
])
def test_bad_anchor(bad):
    with pytest.raises(ValueError):
        compile_scene('magnet', {'duration':10, 'anchors':[{'time':0},bad,{'time':5},{'time':8}]})


def test_science_style_and_cli(run, tmp_path):
    skill = Path(SCRIPTS).parent
    r = run('style_lint.py', skill/'assets/styles/cinematic-3d.json', skill/'templates/science', '--strict')
    assert r.returncode == 0, r.stdout+r.stderr
    gallery = tmp_path/'gallery.html'
    r = run('science_3d.py', '--gallery', '-o', gallery)
    assert r.returncode == 0, r.stderr
    page = gallery.read_text(encoding='utf-8')
    assert all(item['title'] in page for item in CATALOG.values())
    assert page.count('</script>') == 1 and '/*PAGES*/' not in page
    r = run('science_3d.py', '--list')
    assert all(topic in r.stdout for topic in CATALOG)
    r = run('science_3d.py', 'contours', '--value', '250', '-o', tmp_path/'map.html',
            '--sync', Path(ROOT)/'examples/science-3d/preview.json', '--report', tmp_path/'map.json')
    assert r.returncode == 0, r.stderr
    data = json.loads((tmp_path/'map.json').read_text(encoding='utf-8'))
    assert data['frames'] == 240 and data['value'] == 250
    assert (tmp_path/'map.html').read_text(encoding='utf-8') == render(data)


@pytest.mark.skipif(not shutil.which('node') or not (Path(SCRIPTS)/'node_modules/playwright').is_dir(),
                    reason='需要 Node 及 Playwright Chromium')
def test_science_interactive_and_render(run, tmp_path):
    files = []
    for topic in CATALOG:
        path = tmp_path/f'{topic}.html'
        path.write_text(render(compile_scene(topic)),encoding='utf-8')
        files.append(path)
    r = run('science_check.mjs', '--shots', tmp_path/'frames', *files, runner=['node'])
    assert r.returncode == 0, r.stdout+r.stderr
    assert r.stdout.count('✓') == len(files)
    assert len(list((tmp_path/'frames').glob('*/*.png'))) == 60
    if not shutil.which('ffprobe') or not shutil.which('ffmpeg'):
        pytest.skip('MP4 驗證需要 ffprobe 與 ffmpeg')
    spec = dict(duration=1, fps=12, anchors=[dict(time=t) for t in (.1,.25,.5,.75)])
    html, mp4 = tmp_path/'demo.html', tmp_path/'demo.mp4'
    html.write_text(render(compile_scene('reaction',spec)),encoding='utf-8')
    r = run('render_seek.mjs',html,mp4,'--gl','--size','640x360',runner=['node'])
    assert r.returncode == 0, r.stdout+r.stderr
    meta = subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,r_frame_rate',
                                    '-of','json',str(mp4)])
    stream = json.loads(meta)['streams'][0]
    assert stream['nb_frames']=='12' and stream['r_frame_rate']=='12/1'
