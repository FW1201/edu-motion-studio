"""單檔數學講義，先精確驗算每個參數值，再讓前端切換資料。"""
import argparse
import json
from pathlib import Path
from random import Random
import sympy as sp

import image_reference
import study
from style_apply import load_style, tokens_css

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'templates/math'
STYLES = ('math-dark', 'blueprint', 'whiteboard', 'chalkboard')
TOPICS = {
    'ellipse': ('橢圓的兩條焦半徑', '長半軸 a', 'a', 4, 9, 5, 'b', 1, 3, 3),
    'pyramid': ('正四角錐的二面角', '錐高 h', 'h', 1, 9, 4, 'side', 2, 10, 6),
    'derivative': ('從割線到切線', '切點橫座標 a', 'a', -3, 3, 1, 'c', -2, 2, 0),
    'quadratic': ('拋物線與水平線', '水平線高度 k', 'k', -3, 7, 4, 'h', -2, 2, 1),
    'sequence': ('等差數列的首尾配對', '項數 n', 'n', 2, 12, 7, 'd', 1, 5, 2)
}


def solve(topic, n, c):
    n, c = map(sp.Integer, (n, c))
    if topic == 'ellipse':
        focus = sp.sqrt(n*n-c*c)
        question = f'長半軸 {n}、短半軸 {c}。動點 P 到兩個焦點的距離和是多少？'
        formulas = [f'x²/{n*n} + y²/{c*c} = 1', f'f² = {n}² − {c}² = {focus**2}',
                    f'PF₁ = {n} + f cos θ\nPF₂ = {n} − f cos θ', f'PF₁ + PF₂ = 2 × {n} = {2*n}']
        notes = ['先用長短軸定位橢圓，猜猜靠近焦點時距離和會變嗎？',
                 f'兩個焦點在長軸上，離中心各 {focus} 單位。',
                 f'令 P = ({n} cos θ, {c} sin θ)，焦距的一半 f = {str(focus).replace("sqrt", "√")}。',
                 '兩個含 cos θ 的項恰好抵消。試著改變長半軸再驗算。']
        x = sp.Symbol('x')
        check = sp.expand((n*x+focus)**2+c*c*(1-x*x)-(n+focus*x)**2)
        return question, formulas, notes, 2*n, check
    if topic == 'pyramid':
        half = c/2
        angle = sp.atan(n/half)
        slant = sp.sqrt(n*n+half**2)
        question = f'底邊 {c}、高 {n}。側面與底面夾角有多大？'
        formulas = [f'SO = {n}，AB = {c}', f'OM = {half}', f'SM = √(SO² + OM²) = {slant}',
                    f'tan ∠SMO = {n/half}，∠SMO ≈ {float(sp.deg(angle)):.2f}°']
        notes = ['底面中心 O 位於頂點 S 的正下方。先找兩面相交的稜 AB。',
                 '取 AB 中點 M。底面上 OM 垂直 AB，側面上 SM 也垂直 AB。',
                 '只看垂直稜 AB 的截面 SOM。它是一直角三角形。',
                 '所求是 ∠SMO。對邊是錐高，鄰邊是底邊的一半。']
        return question, formulas, notes, angle, sp.simplify(sp.tan(angle)*half-n)
    if topic == 'derivative':
        x, h = sp.symbols('x h')
        f = x*x+c
        slope = sp.cancel((f.subs(x,n+h)-f.subs(x,n))/h)
        ans = sp.limit(slope,h,0)
        question = f'在 y = x² + ({c}) 上，x = {n} 處的切線斜率是多少？'
        formulas = [f'P = ({n}, {n*n+c})', 'Δy / Δx = [f(a+h) − f(a)] / h',
                    f'斜率 = 2a + h = {2*n} + h', f'f′({n}) = {ans}']
        notes = ['先固定一點 P，預測切線是向上、向下或水平。','在曲線上取另一點 Q，橫向相距 h。',
                 '展開分子，提出 h 後約分。這一步要求 h ≠ 0。','讓 h 從兩側趨近零，割線斜率收斂到 2a。']
        return question, formulas, notes, ans, sp.diff(f,x).subs(x,n)-ans
    if topic == 'quadratic':
        x = sp.Symbol('x',real=True)
        roots = sp.solveset((x-c)**2-n,x,domain=sp.S.Reals)
        ans = '、'.join(map(str, sorted(roots))) if roots else '無實數解'
        question = f'水平線 y = {n} 與拋物線 y = (x − ({c}))² 交點的橫座標是什麼？'
        formulas = [f'頂點 ({c}, 0)', f'(x − ({c}))² = {n}',
                    '平方值必定大於或等於零', f'橫座標　{ans}']
        notes = ['標出拋物線的對稱軸。','畫出水平線，預測交點數。',
                 '高度為正時有兩個對稱交點，為零時只有頂點，負值時沒有交點。','把求出的實數解代入原式，檢查高度是否相同。']
        check = sum(sp.simplify((z-c)**2-n)**2 for z in roots)
        return question, formulas, notes, ans, check
    terms = [1+i*c for i in range(n)]
    last = terms[-1]
    ans = n*(1+last)/2
    return (f'首項為 1，公差 {c}。前 {n} 項的和是多少？',
            [f'aₙ = 1 + ({n} − 1) × {c} = {last}', '寫出逆序的第二份數列',
             f'每一欄的和 = 1 + {last}', f'Sₙ = {n} × {1+last} ÷ 2 = {ans}'],
            ['以長條表示各項大小。','倒轉一份相同的數列，首項與末項對齊。','兩份疊合後，每一欄都一樣高。',
             '長方形包含兩份數列，所以總量要除以二。奇數項也成立。'], ans, sum(terms)-ans)


def build(spec):
    if not isinstance(spec, dict) or spec.get('topic') not in TOPICS:
        raise ValueError('未知題型')
    topic = spec['topic']
    title, label, key, low, high, initial, other, lo, hi, fixed = TOPICS[topic]
    params = spec.get('params', {})
    if not isinstance(params, dict) or set(params)-{key,other} or set(spec)-{'topic','params','style','seed'}:
        raise ValueError('題目欄位不符')
    style = spec.get('style', 'math-dark')
    if style not in STYLES:
        raise ValueError('未知風格')
    if 'seed' in spec:
        if type(spec['seed']) is not int:
            raise ValueError('seed 必須為整數')
        rng = Random(spec['seed'])
        initial, fixed = rng.randint(low,high), rng.randint(lo,hi)
    initial, fixed = params.get(key,initial), params.get(other,fixed)
    for value, start, stop in [(initial,low,high),(fixed,lo,hi)]:
        if type(value) is not int or not start <= value <= stop:
            raise ValueError(f'參數必須為 {start}–{stop} 的整數')
    rows = []
    for n in range(low,high+1):
        question, formulas, notes, answer, check = solve(topic,n,fixed)
        if sp.simplify(check) != 0:
            raise ValueError('驗算失敗')
        display = f'{float(sp.deg(answer)):.2f}°' if topic=='pyramid' else str(answer).replace('sqrt', '√')
        rows.append(dict(n=n, question=question, formulas=formulas, notes=notes,
                         answer=str(answer), display=display))
    motion = load_style(style)['motion']
    return dict(topic=topic,title=title,label=label,style=style,
                enter=dict(ease=motion['ease']['enter'],seconds=motion['dur']['enter']),
                params={key:initial,other:fixed},
                initial=initial,fixed=fixed,rows=rows,answer=rows[initial-low]['answer'],
                unit='rad' if topic=='pyramid' else '',fps=30,duration=24)


def render(data):
    style = dict(image_reference.apply(load_style(data['style']), data.get('reference')), _local_fonts=True)
    html = (TEMPLATES/'lesson.html').read_text(encoding='utf-8')
    vendor = ROOT/'assets/vendor'
    three = ''
    if data['topic']=='pyramid':
        three = '/*'+(vendor/'three.LICENSE').read_text(encoding='utf-8')+'*/\n'+(vendor/'three.min.js').read_text(encoding='utf-8')
    for name, text in [('TOKENS',tokens_css(style)),
                       ('FILM',(TEMPLATES.parent/'film.css').read_text(encoding='utf-8')),
                       ('PRACTICE',study.assets(data)),('THREE',three),('BOARD',(TEMPLATES/'board.js').read_text(encoding='utf-8')),
                       ('DATA',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))]:
        html = html.replace('/*'+name+'*/',text)
    return html


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',nargs='?',help='題型或 JSON 檔')
    p.add_argument('--topic',choices=TOPICS)
    p.add_argument('--list',action='store_true')
    p.add_argument('--seed',type=int)
    p.add_argument('--style',choices=STYLES)
    p.add_argument('-o','--out',type=Path)
    p.add_argument('--report',type=Path)
    study.arguments(p)
    a = p.parse_args()
    if a.list:
        for k,(title,label,key,l,h,n,other,lo,hi,c) in TOPICS.items():
            print(f'{k}  {title}  {key}={n} ({l}–{h})  {other}={c} ({lo}–{hi})')
        return
    if not a.out or bool(a.input)==bool(a.topic):
        p.error('指定一個題型或 JSON 檔及 -o')
    try:
        src = Path(a.input) if a.input and a.input not in TOPICS else None
        paths = [x.resolve() for x in (src,a.out,a.report,a.reference,a.questions) if x]
        if len(paths)!=len(set(paths)):
            raise ValueError('輸入及輸出不可共用檔案')
        spec = json.loads(src.read_text(encoding='utf-8')) if src else dict(topic=a.topic or a.input)
        for k in ['style','seed']:
            if getattr(a,k) is not None:
                spec[k] = getattr(a,k)
        data = build(spec)
        study.configure(a,data)
        for dest,text in [(a.out,render(data)), (a.report,json.dumps(data,ensure_ascii=False,indent=2)+'\n')]:
            if dest:
                dest.parent.mkdir(exist_ok=True,parents=True)
                dest.write_text(text,encoding='utf-8')
        print(a.out, data['title'], data['params'])
    except (ImportError,ValueError,OSError,TypeError) as err:
        p.error(str(err))


if __name__ == '__main__':
    main()
