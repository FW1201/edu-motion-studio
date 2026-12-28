"""把自然科模型、逐字稿與運鏡編譯為可離線播放的互動講義。"""
import argparse
import study
import image_reference
import json
import math
import sys
from pathlib import Path
from build_captions import at
from lung_model import resolve_lungs
from style_apply import load_style, tokens_css

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'templates/science'


def read(path):
    return path.read_text(encoding='utf-8')


STYLES = ('cinematic-3d', 'blueprint', 'low-poly')
CATALOG = json.loads(read(TEMPLATE / 'catalog.json'))


def number(x, label):
    if type(x) not in (float, int) or not math.isfinite(x) or x < 0:
        raise ValueError(label + ' 必須是非負有限數字')
    return x


def speech_time(entry, scenes, vo, lead):
    sid, word, nth = entry['scene'], entry['word'], entry.get('nth', 1)
    if not isinstance(sid, str) or sid not in scenes or '/' in sid or '\\' in sid:
        raise ValueError('無效幕號')
    if not isinstance(word, str) or not word.strip() or type(nth) is not int or nth < 1:
        raise ValueError('請提供詞語與正整數 nth')
    start, duration = scenes[sid]
    alignment = json.loads(read(Path(vo) / (sid + '.align.json')))['alignment']
    chars = alignment['characters']
    times = [number(t, sid) for t in alignment['character_start_times_seconds']]
    if len(chars) != len(times) or times != sorted(times) or any(len(c) != 1 for c in chars):
        raise ValueError('逐字時間長度或順序有誤')
    try:
        offset = at(word, chars, times, lead, nth - 1)
    except KeyError as err:
        raise ValueError(f'{sid} 找不到第 {nth} 次「{word}」') from err
    if offset >= duration:
        raise ValueError(f'{word} 超出幕長')
    return start + offset


def compile_scene(topic, spec=None, timeline=None, vo=None, value=None, style=STYLES[0]):
    if style not in STYLES:
        raise ValueError('未知的自然科風格')
    motion = load_style(style)['motion']
    data = dict(CATALOG[topic], style=style, camera_move=dict(
        ease=motion['ease']['move'], seconds=motion['dur']['move']))
    label, unit, low, high, step, default = data['parameter']
    value = default if value is None else number(value, label)
    ticks = (value-low)/step
    if not low <= value <= high or not math.isclose(ticks, round(ticks), abs_tol=1e-9):
        raise ValueError(f'{label} 需在 {low}–{high}{unit} 間，每格 {step}')
    if spec is None:
        spec = dict(duration=16, anchors=[{'time': i*4} for i in range(4)])
    if not isinstance(spec, dict) or set(spec)-{'duration', 'fps', 'anchors', 'lead'}:
        raise ValueError('幀表只接受 duration、fps、anchors、lead')
    fps = spec.get('fps', 30)
    if type(fps) is not int or not 12 <= fps <= 60:
        raise ValueError('fps 須為 12 到 60 的整數')
    duration = number(spec.get('duration'), 'duration')
    if not 0 < duration <= 3600:
        raise ValueError('長度須大於零，最多一小時')
    frames = round(duration * fps)
    lead = number(spec.get('lead', .5), 'lead')
    anchors = spec.get('anchors')
    if not isinstance(anchors, list) or len(anchors) != len(data['steps']):
        raise ValueError('需要四個依序排列的錨點')
    scenes = {}
    for scene in timeline or []:
        sid = scene['id']
        if sid in scenes:
            raise ValueError(f'幕號重複 {sid}')
        scenes[sid] = (number(scene['start'], '幕起點'), number(scene['dur'], '幕長'))
    cues = []
    for entry, (title, text, target, yaw, pitch) in zip(anchors, data.pop('steps')):
        if not isinstance(entry, dict):
            raise ValueError('每個錨點須是物件')
        entry = entry.copy()
        if 'view' in entry:
            view = entry.pop('view')
            if (not isinstance(view, list) or len(view) != 2
                    or not all(type(a) in (int, float) and math.isfinite(a) for a in view)
                    or not -180 <= view[0] <= 180 or not -80 <= view[1] <= 89.99):
                raise ValueError('view 須為 [水平角 -180 至 180, 仰角 -80 至 89.99]')
            yaw, pitch = view
        if set(entry) == {'time'}:
            seconds = number(entry['time'], 'time')
        elif set(entry) in ({'scene','word'}, {'scene','word','nth'}):
            if not scenes or not vo:
                raise ValueError('旁白錨點需要 --timeline 與 --vo')
            seconds = speech_time(entry, scenes, vo, lead)
        else:
            raise ValueError('錨點請用 time 或 scene、word、nth')
        frame = round(seconds * fps)
        if frame >= frames or (cues and frame <= cues[-1]['frame']):
            raise ValueError(f'「{title}」超出總長、倒序或與前一錨點同幀')
        cues.append(dict(frame=frame, seconds=round(frame/fps, 6), source=entry, title=title,
                         check_frames=[f for f in (frame-1, frame, frame+1) if 0 <= f < frames],
                         text=text, target=target, yaw=yaw, pitch=pitch))
    return dict(data, topic=topic, fps=fps, frames=frames, cues=cues, value=value)


def css(style=STYLES[0], reference=None):
    return tokens_css(dict(image_reference.apply(load_style(style),reference), _local_fonts=True))


def encode(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False).replace('<', r'\u003c')


def render(scene, meshes=None):
    if bool(meshes) != (scene.get('model', {}).get('kind') == 'open'):
        raise ValueError('模型來源與網格不符')
    script = 'lungs_hra' if meshes else scene['topic']
    assets = ROOT / 'assets'
    vendor = assets / 'vendor'
    html = read(TEMPLATE / 'stage.html')
    parts = {
        'TOKENS': css(scene['style'],scene.get('reference')),
        'PRACTICE': study.assets(scene),
        'FILM': read(TEMPLATE.parent/'film.css'),
        'THREE': '/*' + read(vendor/'three.LICENSE') + '*/\n' + read(vendor/'three.min.js'),
        'KIT': read(assets/'styles'/'three-kit.js'),
        'MODEL': read(TEMPLATE / (script + '.js')).replace('/*MESHES*/', encode(meshes)),
        'PLAYER': read(TEMPLATE / 'player.js'),
        'DATA': encode(scene),
    }
    for key, content in parts.items():
        html = html.replace('/*' + key + '*/', content)
    return html


def gallery():
    pages = [dict(subject=item['subject'], tag=item['tag'], html=render(compile_scene(topic)))
             for topic, item in CATALOG.items()]
    return (read(TEMPLATE/'gallery.html').replace('/*TOKENS*/', css())
            .replace('/*PAGES*/', encode(pages)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('topic', choices=CATALOG, nargs='?')
    cli.add_argument('--gallery', action='store_true', help='五科離線導覽頁')
    cli.add_argument('--list', action='store_true', help='列出示範、參數與四個動作錨點')
    cli.add_argument('-o', '--out', type=Path)
    cli.add_argument('--model', choices=['auto', 'open', 'cached', 'procedural'],
                     help='肺部單科預設 auto，open 需開放模型，cached 只查快取，procedural 自建')
    cli.add_argument('--cache-dir', type=Path, help='指定肺部模型快取目錄')
    cli.add_argument('--style', choices=STYLES, help='自然科單科風格卡')
    cli.add_argument('--value', type=float, help='實驗參數')
    cli.add_argument('--sync', type=Path, help='自訂時間或旁白錨點 JSON')
    cli.add_argument('--timeline', type=Path, help='字幕 timeline.json')
    cli.add_argument('--vo', type=Path, help='逐幕 .align.json 所在目錄')
    cli.add_argument('--report', type=Path, help='實際幀表、投影目標與視角 JSON')
    study.arguments(cli)
    a = cli.parse_args()
    if (a.model or a.cache_dir) and a.topic != 'lungs':
        cli.error('--model、--cache-dir 僅適用於 lungs 單科')
    if a.gallery:
        if a.practice or a.questions or a.reference or a.borrow or not a.out or a.topic or a.list or a.style or a.value is not None or a.sync or a.timeline or a.vo or a.report:
            cli.error('總覽頁用法 --gallery -o lab.html')
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(gallery(), encoding='utf-8')
        return
    if a.list:
        for key, item in CATALOG.items():
            label, unit, low, high, step, default = item['parameter']
            print(f"{key}　{item['subject']} · {item['title']}　{label} {low}–{high}{unit}（間隔 {step}，預設 {default}）")
            print('  ' + ' → '.join(row[0] for row in item['steps']))
        return
    if not a.topic or not a.out:
        cli.error('請指定題型與 -o 輸出位置，或使用 --list')
    try:
        paths = [p.resolve() for p in [a.out, a.report, a.sync, a.timeline, a.reference, a.questions] if p]
        if len(set(paths)) != len(paths):
            cli.error('輸入及輸出請分別指定不同檔案')
        if (a.timeline or a.vo) and not (a.sync and a.timeline and a.vo):
            cli.error('使用對時資料時需一併提供 --sync、--timeline、--vo')
        data = compile_scene(a.topic, json.loads(read(a.sync)) if a.sync else None,
                             json.loads(read(a.timeline)) if a.timeline else None, a.vo, a.value, a.style or STYLES[0])
        study.configure(a,data)
        meshes = None
        if a.topic == 'lungs':
            model, meshes = resolve_lungs(a.model or 'auto', a.cache_dir)
            data['model'] = model
            if meshes:
                source = model['source']
                print(f"採用 {source['title']} ({model['origin']}) · {source['license']} · {source['asset_url']}")
            else:
                print('使用自建肺部模型 · ' + model['reason'], file=sys.stderr)
        html = render(data, meshes)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(html, encoding='utf-8')
        if a.report:
            a.report.parent.mkdir(parents=True, exist_ok=True)
            a.report.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        print(a.out, data['title'], f"{data['frames']} 格 @ {data['fps']} fps",
              '、'.join(f"{c['title']} f{c['frame']}" for c in data['cues']))
    except (ImportError, OSError, KeyError, TypeError, ValueError) as error:
        cli.error(str(error))


if __name__ == '__main__':
    main()
