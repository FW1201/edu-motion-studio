"""The design system should reach the exported frame, including the new teaching paths."""
from pathlib import Path
import struct
import json

import pytest

from conftest import ROOT, SCRIPTS
from science_3d import STYLES
from math_lesson import STYLES as MATH_STYLES, build, render

SKILL = Path(SCRIPTS).parent
PLATES = Path(ROOT)/'examples/showcase'


@pytest.mark.parametrize('style', STYLES)
def test_science_style_choice(style, tmp_path, run):
    page, report = tmp_path/'scene.html', tmp_path/'info.json'
    r = run('science_3d.py', 'contours', '--style', style, '--report', report, '-o', page)
    assert not r.returncode, r.stderr
    data = json.loads(report.read_text(encoding='utf-8'))
    card = json.loads((SKILL/'assets/styles'/f'{style}.json').read_text(encoding='utf-8'))
    assert data['style'] == style
    assert data['camera_move']['seconds'] == card['motion']['dur']['move']
    html = page.read_text(encoding='utf-8')
    assert '/*FILM*/' not in html and card['color']['bg'] in html and 'id="folio"' in html
    assert run('science_3d.py', 'reaction', '--style', 'missing', '-o', page).returncode != 0


@pytest.mark.parametrize('style', sorted(set(STYLES + MATH_STYLES)))
def test_film_styles_are_tokenized(style, run):
    card = SKILL/'assets/styles'/f'{style}.json'
    r = run('style_lint.py', card, SKILL/'templates/film.css', '--strict')
    assert not r.returncode, r.stdout+r.stderr
    if style in MATH_STYLES:
        scene = build(dict(topic='ellipse', style=style))
        assert scene['enter']['seconds'] == json.loads(card.read_text(encoding='utf-8'))['motion']['dur']['enter']
        assert '/*FILM*/' not in render(scene)


@pytest.mark.parametrize('name', ['sketch', 'terrain', 'puppet', 'ellipse'])
def test_shareable_still(name):
    with (PLATES/f'{name}.png').open('rb') as f:
        assert f.read(8) == b'\x89PNG\r\n\x1a\n'
        f.seek(16)
        assert struct.unpack('>II', f.read(8)) == (1920,1080)
