"""Network-independent coverage using synthetic triangles, no third-party asset in Git."""
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess

import pytest

from conftest import SCRIPTS
import lung_model
import model_gate as gate
from science_3d import compile_scene, render


def model_bytes(**changes):
    names = ['trachea', 'left_main_bronchus', 'right_main_bronchus',
             'left_anterior_bronchopulmonary_segment']
    names += [f'test_{i}_bronchopulmonary_segment' for i in range(19)]
    binary = struct.pack('<9f3Hxx', -.02, .5, 0, .02, .5, 0, 0, .55, 0, 0, 1, 2)
    prim = dict(attributes={'POSITION': 0}, indices=1)
    doc = dict(asset={'version': '2.0'}, buffers=[dict(byteLength=len(binary))],
               nodes=[dict(mesh=i) for i in range(len(names))],
               meshes=[dict(name='VH_M_'+n, primitives=[prim]) for n in names],
               accessors=[dict(bufferView=0, count=3, type='VEC3', componentType=5126),
                          dict(bufferView=1, count=3, type='SCALAR', componentType=5123)],
               bufferViews=[dict(buffer=0, byteLength=36), dict(buffer=0, byteOffset=36, byteLength=6)])
    doc.update(changes)
    raw = json.dumps(doc).encode()
    raw += b' ' * (-len(raw) % 4)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(raw)+len(binary), len(raw), b'JSON')
            + raw + struct.pack('<I4s', len(binary), b'BIN\0') + binary)


@pytest.fixture
def record():
    return json.loads(gate.LUNGS.read_text(encoding='utf-8'))


@pytest.mark.parametrize('change', [
    {'license': 'CC-BY-ND-4.0'}, {'license': 'CC-BY-NC-4.0'}, {'license_source': ''},
    {'creators': ''}, {'revision': 'main'}, {'path': '../other.glb'},
    {'project': 'https://example.org/asset'}, {'bytes': gate.MAX_SIZE+1}, {'sha256': 'invalid'},
])
def test_reject_before_download(record, change, tmp_path, monkeypatch):
    monkeypatch.setattr(gate, 'download', lambda *_: pytest.fail('unexpected network'))
    with pytest.raises(ValueError):
        gate.acquire(dict(record, **change), tmp_path)


def test_search_shortlist_does_not_download_or_send_query(monkeypatch):
    def index(url, limit):
        assert 'heart' not in url
        if 'KhronosGroup' in url:
            raise TimeoutError('offline')
        return json.dumps(dict(sha=next(iter(gate.LIBRARIES.values())),
                               tree=[dict(path=f'VH/v1.{i}/Heart.glb', size=50) for i in range(10)]
                               + [dict(path='UnderReview/heart.glb', size=100)])).encode()

    monkeypatch.setattr(gate, 'download', index)
    result = gate.find('heart')
    assert result['status'] == 'review_required' and len(result['candidates']) == 5
    assert result['candidates'][0]['path'] == 'VH/v1.9/Heart.glb'
    assert 'offline' in result['errors'][0]
    assert not gate.find('unknown')['candidates']


@pytest.mark.parametrize('bad', [b'bad', model_bytes(images=[{'uri': 'https://example.org/a.png'}]),
                                 model_bytes(buffers=[{'uri': 'file:///test'}]), model_bytes(meshes=[])])
def test_invalid_glb_rejected(bad):
    with pytest.raises(ValueError):
        gate.glb_chunks(bad)


def test_download_cache_and_repair(record, tmp_path, monkeypatch):
    data = model_bytes()
    record.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
    calls = []

    def download(url, limit):
        calls.append(url)
        assert limit == len(data)
        return data

    monkeypatch.setattr(gate, 'download', download)
    source, _, file, origin = gate.acquire(record, tmp_path)
    assert origin == 'download' and source['license_url'] == 'https://creativecommons.org/licenses/by/4.0/'
    assert calls == [f"https://raw.githubusercontent.com/{record['project']}/{record['revision']}/{record['path']}"]
    assert gate.acquire(record, tmp_path, offline=True)[3] == 'cache'
    assert gate.acquire(record, tmp_path)[3] == 'cache'
    file.write_bytes(data[:-1]+b'x')
    with pytest.raises(ValueError, match='SHA-256'):
        gate.acquire(record, tmp_path, offline=True)
    assert gate.acquire(record, tmp_path)[3] == 'download'
    assert len(calls) == 2 and file.read_bytes() == data


def test_offline_and_unavailable_modes(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, 'download', lambda *_: pytest.fail('unexpected network'))
    for mode in ['cached', 'procedural']:
        model, parts = lung_model.resolve_lungs(mode, tmp_path)
        assert model['kind'] == 'procedural' and parts is None and 'source' not in model
    monkeypatch.setattr(gate, 'download', lambda *_: b'corrupt')
    assert 'SHA-256' in lung_model.resolve_lungs('auto', tmp_path)[0]['reason']
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match='SHA-256'):
        lung_model.resolve_lungs('open', tmp_path)


def test_cli_offline_self_build(run, tmp_path):
    report, html = tmp_path/'model.json', tmp_path/'lungs.html'
    args = ['--model', 'cached', '--cache-dir', tmp_path, '-o', html, '--report', report]
    r = run('science_3d.py', 'lungs', *args)
    assert not r.returncode and '自建' in r.stderr
    scene = json.loads(report.read_text(encoding='utf-8'))
    assert scene['model']['kind'] == 'procedural'
    assert 'HuBMAP' not in html.read_text(encoding='utf-8')
    assert run('science_3d.py', 'reaction', *args).returncode


def test_open_lungs_and_attribution(run, monkeypatch, tmp_path, record):
    def no_network(*args):
        raise TimeoutError('unreachable')

    monkeypatch.setattr(gate, 'download', no_network)
    assert 'TimeoutError' in lung_model.resolve_lungs('auto', tmp_path)[0]['reason']
    data = model_bytes()
    record.update(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
    fixture = tmp_path/'test.json'
    fixture.write_text(json.dumps(record), encoding='utf-8')
    monkeypatch.setattr(lung_model, 'LUNGS', fixture)
    monkeypatch.setattr(gate, 'download', lambda *_: data)
    model, parts = lung_model.resolve_lungs('auto', tmp_path)
    assert model['kind'] == 'open' and model['meshes'] == 23
    assert model['source']['changes'] and model['source']['retrieved']
    scene = dict(compile_scene('lungs'), model=model)
    page = render(scene, parts)
    assert '/*MESHES*/' not in page and 'left_main_bronchus' in page
    assert 'xyz' not in json.dumps(scene)
    with pytest.raises(ValueError, match='錨點'):
        lung_model.extract(model_bytes(meshes=[{'name': 'other'}]))

    if not shutil.which('node') or not (Path(SCRIPTS)/'node_modules/playwright').is_dir():
        pytest.skip('requires Node and Playwright')
    html = tmp_path/'lungs.html'
    html.write_text(page, encoding='utf-8')
    r = run('science_check.mjs', html, runner=['node'])
    assert not r.returncode, r.stdout+r.stderr
    if shutil.which('ffmpeg') and shutil.which('ffprobe'):
        mp4 = tmp_path/'lungs.mp4'
        r = run('render_seek.mjs', html, mp4, '--gl', '--to', '0.1', '--size', '960x540', runner=['node'])
        assert not r.returncode, r.stdout+r.stderr
        tags = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format_tags=comment',
                                        '-of', 'json', str(mp4)])
        comment = json.loads(tags)['format']['tags']['comment']
        for key in ['title', 'creators', 'project_url', 'asset_url', 'license_url', 'doi', 'changes']:
            assert model['source'][key] in comment
