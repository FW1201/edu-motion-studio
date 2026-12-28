"""Render the four reproducible showcase stills from the skill's local assets."""
import argparse
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'skills/edu-motion-studio'
SCRIPTS = ROOT / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from style_apply import load_style, tokens_css


def illustrated(name, style, out):
    css = tokens_css(dict(load_style(style), _local_fonts=True))
    scripts = ''
    if name == 'puppet':
        scripts = '<script>'+(ROOT/'assets/styles/puppet.js').read_text(encoding='utf-8')+'</script>'
    if name == 'sketch':
        demo = HERE.parent / 'handdrawn-skill-demo'
        css += (demo/'fonts/fonts.css').read_text(encoding='utf-8').replace(
            'url("', 'url("'+(demo/'fonts').as_uri()+'/')
        for path in (ROOT/'assets/vendor/rough.js', demo/'style/hanzi.js'):
            scripts += f'<script src="{path.as_uri()}"></script>'
    source = (HERE / (name+'.html')).read_text(encoding='utf-8')
    out.write_text(source.replace('/*STYLE*/', css).replace('<!--LIBS-->', scripts), encoding='utf-8')


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('out', type=Path)
    cli.add_argument('--only', choices=['sketch','puppet','terrain','ellipse'])
    cli.add_argument('--size', default='1920x1080')
    cli.add_argument('--gl', action='store_true', help='Use WebGL in place of Blender for the terrain')
    args = cli.parse_args()
    if args.out.resolve() == HERE:
        cli.error('請指定另一個輸出目錄，以免覆寫樣張模板')
    args.out.mkdir(parents=True, exist_ok=True)
    for name, style, time in [('sketch','sketch-board',6), ('puppet','puppet-shadow',4),
                              ('ellipse','blueprint',13.5), ('terrain','cinematic-3d',11)]:
        if args.only and args.only != name:
            continue
        page = args.out/(name+'.html')
        flags = []
        if name in ('sketch','puppet'):
            illustrated(name, style, page)
        else:
            if name == 'terrain':
                command = [SCRIPTS/'science_3d.py','contours','--value','100','--sync',HERE/'camera.json']
                flags = ['--gl'] if args.gl else ['--blender','--samples','48']
            else:
                command = [SCRIPTS/'math_lesson.py',name]
            flags.append('--overlap')
            subprocess.run([sys.executable,*command,'--style',style,'-o',page], check=True)
        subprocess.run(['node',SCRIPTS/'render_seek.mjs',page,args.out/name,
                        '--at',str(time),'--size',args.size,*flags], check=True)
        (args.out/name/f't{time:06.1f}.png').replace(args.out/(name+'.png'))


if __name__ == '__main__':
    main()
