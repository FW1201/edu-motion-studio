import json
from pathlib import Path
import shutil

import pytest

from conftest import ROOT, SCRIPTS
from math_lesson import build, render, STYLES, TOPICS


@pytest.mark.parametrize('topic,answer', [
    ('ellipse', '10'), ('pyramid', 'atan(4/3)'), ('sequence', '49'),
    ('quadratic', '-1、3'), ('derivative', '2')
])
def test_math_default(topic, answer):
    data = build(dict(topic=topic))
    assert data['answer'] == answer
    assert all(len(r['formulas']) == len(r['notes']) == 4 for r in data['rows'])
    html = render(data)
    assert '@import url' not in html and '/*DATA*/' not in html
    assert ('three.js authors' in html) == (topic == 'pyramid')


@pytest.mark.parametrize('topic', TOPICS)
def test_seed_and_boundaries(topic):
    a = build(dict(topic=topic,seed=31))
    assert a == build(dict(topic=topic,seed=31))
    _, _, k, low, high, _, k2, lo, hi, _ = TOPICS[topic]
    for n,c in [(low,lo), (high,hi)]:
        data = build(dict(topic=topic,params={k:n, k2:c}))
        assert data['initial'] == n and data['fixed'] == c
        assert len(data['rows']) == high-low+1
    with pytest.raises(ValueError):
        build(dict(topic=topic,params={k:high+1}))


@pytest.mark.parametrize('bad', [
    {'topic':'other'}, {'topic':'ellipse','params':{'a':True}},
    {'topic':'ellipse','params':{'b':'<script>'}}, {'topic':'sequence','params':{'x':2}},
    {'topic':'pyramid','style':'../bad.json'}, {'topic':'sequence','seed':1.2}
])
def test_math_invalid(bad):
    with pytest.raises(ValueError):
        build(bad)


@pytest.mark.parametrize('style', STYLES)
def test_math_style(style, run):
    skill = Path(SCRIPTS).parent
    r = run('style_lint.py', skill/f'assets/styles/{style}.json', skill/'templates/math','--strict')
    assert r.returncode == 0, r.stdout+r.stderr
    data = build(dict(topic='quadratic',style=style))
    assert data['rows'][0]['answer'] == '無實數解'
    assert data['rows'][3]['answer'] == '1'
    assert style in render(data)


def test_math_cli(run, tmp_path):
    file = Path(ROOT)/'examples/math-lesson/pyramid.json'
    html, report = tmp_path/'lesson.html',tmp_path/'report.json'
    r = run('math_lesson.py', file, '-o', html, '--report', report)
    assert r.returncode == 0, r.stderr
    data = json.loads(report.read_text(encoding='utf-8'))
    assert data['rows'][3]['display'] == '53.13°'
    assert render(data) == html.read_text(encoding='utf-8')
    r = run('math_lesson.py', file, '-o', html, '--report', html)
    assert r.returncode != 0


@pytest.mark.skipif(not shutil.which('node') or not (Path(SCRIPTS)/'node_modules/playwright').is_dir(),
                    reason='needs Playwright Chromium')
def test_math_browser(run, tmp_path):
    files = []
    for topic in TOPICS:
        path = tmp_path/f'{topic}.html'
        path.write_text(render(build(dict(topic=topic))), encoding='utf-8')
        files.append(path)
    r = run('math_check.mjs', *files, runner=['node'])
    assert r.returncode == 0, r.stdout+r.stderr
    assert r.stdout.count('✓') == len(files)
    r = run('render_seek.mjs', files[2], tmp_path/'shots', '--at','2,9,15,21','--overlap',runner=['node'])
    assert r.returncode == 0, r.stdout+r.stderr
