#!/usr/bin/env python3
"""Конвеєр монтажу Містера Кейса. Див. README.md.

python3 mk.py setup --from "<папка 09 Конвеєр>"   # один раз на машину
python3 mk.py demo                                  # ролик з нуля однією командою (приклад v34)
python3 mk.py new v35 --voice raw.mp3 --like v34    # новий ролик: папка + обробка голосу + таймінги слів
python3 mk.py shots v35 2.0 5.5 9.3                 # кадри для перевірки -> v35/sheet.jpg
python3 mk.py check v35                             # перевірка рухів (діапазони, кейс)
python3 mk.py build v35                             # рендер + звук + ефекти + обкладинка + аркуші для ОТК
python3 mk.py usage                                 # які рухи найрідші
"""
import os, argparse, json, os, re, shutil, subprocess, sys, pathlib

TOOLS = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path(os.environ.get('MK_WORK', '/home/claude/mkwork'))
ASSETS = pathlib.Path(os.environ.get('MK_ASSETS', str(WORK / 'assets')))
os.environ['MK_WORK'] = str(WORK); os.environ['MK_ASSETS'] = str(ASSETS)
TPL = TOOLS / 'template'; LIB = TOOLS / 'lib'; EX = TOOLS / 'examples'
FX_CLIP = ASSETS / 'el'


def sh(cmd, **kw):
    print('$', cmd if isinstance(cmd, str) else ' '.join(map(str, cmd)))
    subprocess.run(cmd, shell=isinstance(cmd, str), check=True, **kw)


def vdir(name):
    p = pathlib.Path(name)
    return p if p.is_dir() and '/' in name else WORK / name


# ---------- setup ----------
def cmd_setup(a):
    src = pathlib.Path(a.src).expanduser()
    ASSETS.mkdir(parents=True, exist_ok=True)
    sh([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages',
        'playwright', 'faster-whisper', 'opencv-python-headless', 'pillow', 'numpy'])
    sh([sys.executable, '-m', 'playwright', 'install', 'chromium'])
    for sub in ['el', 'bg', 'clips_src']:
        if (src / sub).exists():
            shutil.copytree(src / sub, ASSETS / sub, dirs_exist_ok=True)
    fr = ASSETS / 'fr'; fr.mkdir(exist_ok=True)
    for w in sorted((src / 'fr_webm').glob('*.webm')):
        stem, _, start = w.stem.partition('@')   # «phone@66» = кадри починаються з 0066
        out = fr / stem
        if out.exists() and any(out.iterdir()) and not a.force:
            continue
        out.mkdir(exist_ok=True)
        # -c:v libvpx-vp9 перед -i обовʼязково: інакше прозорість (альфа) губиться
        sh(['ffmpeg', '-v', 'error', '-y', '-c:v', 'libvpx-vp9', '-i', str(w),
            '-start_number', start or '0', str(out / '%04d.png')])
    print('assets ready:', ASSETS)


# ---------- new / voice ----------
def cmd_new(a):
    d = WORK / a.name
    d.mkdir(parents=True, exist_ok=True)
    for f in TPL.iterdir():
        if f.name != 'sfx_template.py':
            shutil.copy(f, d / f.name)
    shutil.copy(TPL / 'sfx_template.py', d / 'sfx_template.py')
    (d / 'bg').mkdir(exist_ok=True)
    for b in ['case.png', 'gold.png']:
        if (ASSETS / 'bg' / b).exists():
            shutil.copy(ASSETS / 'bg' / b, d / 'bg' / b)
    fr = d / 'fr'
    if not fr.exists():
        fr.symlink_to(ASSETS / 'fr')
    if a.like:
        ex = EX / a.like
        for f in ex.iterdir():
            if f.is_file() and f.name not in ('bg.json', 'voice.mp3') and not (d / f.name).exists():
                shutil.copy(f, d / f.name)
        if (ex / 'bg.json').exists():
            for dst, srcp in json.loads((ex / 'bg.json').read_text()).items():
                shutil.copy(ASSETS / 'el' / srcp, d / 'bg' / dst)
    if a.voice:
        voice(d, a.voice)
    print('created', d)


# Темп озвучки МК (01.01, формат alex.proreels): паузи ≈0,07 с, atempo 1,1 (1,2 якщо в ElevenLabs Speed 1.0).
# Старий формат (до 04.01): MK_GAP=0.16 MK_ATEMPO=1.1.
GAP = float(os.environ.get('MK_GAP', '0.07'))
ATEMPO = float(os.environ.get('MK_ATEMPO', '1.1'))


def voice(d, raw):
    shutil.copy(raw, d / 'raw.mp3')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(d / 'raw.mp3'), '-af',
        f"silenceremove=stop_periods=-1:stop_duration={max(0.12, GAP + 0.05)}:stop_threshold=-45dB:stop_silence={GAP},atempo={ATEMPO}",
        str(d / 'voice.mp3')])
    sh([sys.executable, str(d / 'stt.py'), str(d / 'voice.mp3'), 'small', 'uk'], cwd=d)


def cmd_voice(a):
    voice(vdir(a.name), a.raw)


# ---------- assemble ----------
def assemble(d):
    pre = (d / 'js_pre.txt').read_text()
    cap = (d / 'cap.js').read_text().strip()
    pre = re.sub(r'^const CAP=.*$', lambda m: cap, pre, count=1, flags=re.M)
    js = pre + '\n' + (d / 'js_mid.txt').read_text() + (d / 'live_bg.js').read_text() + (d / 'js_render.txt').read_text()
    (d / 'script.js').write_text(js)
    html = ''.join((d / f).read_text() for f in ['head.html', 'scenes.html', 'mid.html', 'script.js'])
    (d / 'index.html').write_text(html)
    sf = (d / 'sfx_template.py').read_text()
    a, b = sf.index('# events'), sf.index('# music bed')
    ev = (d / 'sfx_events.py').read_text() if (d / 'sfx_events.py').exists() else sf[a:b]
    (d / 'sfx.py').write_text(sf[:a] + ev.rstrip() + '\n' + sf[b:])


def cmd_check(a):
    d = vdir(a.name); assemble(d)
    sh([sys.executable, str(LIB / 'validate_cs.py'), str(d)])


def cmd_shots(a):
    d = vdir(a.name); assemble(d)
    sh([sys.executable, 'shots.py', *a.t], cwd=d)
    print('->', d / 'sheet.jpg')


# ---------- build ----------
def fx_overlay(d):
    """Кільце-підпис на 0,3 с завжди + ефекти з fx.json: [{"file":"fx3/...mp4","at":11.5,"len":1.6,"fade":0.6}]"""
    items = [{'file': 'fx_ring_soft.mp4', 'at': 0.3, 'ss': 0.6, 'len': 1.05, 'fade': 0.35, 'pad': True}]
    if (d / 'fx.json').exists():
        items += json.loads((d / 'fx.json').read_text())
    inputs, chains, last = ['-i', str(d / 'final.mp4')], ['[0:v]format=gbrp[b0]'], 'b0'
    for i, it in enumerate(items, 1):
        inputs += ['-i', str(FX_CLIP / it['file'])]
        ss, ln, fd = it.get('ss', 0), it.get('len', 2.0), it.get('fade', 0.5)
        f = f'[{i}:v]trim={ss}:{ss + ln},setpts=PTS-STARTPTS,fade=t=out:st={max(0, ln - fd)}:d={fd}'
        f += ',scale=1080:1920,pad=1080:2320:0:400:black,crop=1080:1920:0:0' if it.get('pad') else ',scale=1080:1920'
        f += f",format=gbrp,setpts=PTS+{it['at']}/TB[f{i}]"
        chains.append(f)
        chains.append(f'[{last}][f{i}]blend=all_mode=screen:shortest=0:eof_action=pass[b{i}]')
        last = f'b{i}'
    chains.append(f'[{last}]format=yuv420p[v]')
    sh(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(chains), '-map', '[v]', '-map', '0:a',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-r', '30', '-c:a', 'copy', str(d / 'fx.mp4')])


def cmd_build(a):
    d = vdir(a.name); assemble(d)
    sh([sys.executable, str(LIB / 'validate_cs.py'), str(d)])
    sh([sys.executable, 'sfx.py'], cwd=d)
    if not a.only:
        (d / 'video.mp4').unlink(missing_ok=True)
    sh([sys.executable, 'render.py', *map(str, a.only)], cwd=d)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', 'video.mp4', '-i', 'voice.mp3', '-i', 'music.wav', '-i', 'sfx.wav',
        '-filter_complex', '[1:a]apad[v];[2:a]volume=0.4[m];[3:a]volume=0.7[s];[v][m][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'final.mp4'], cwd=d)
    fx_overlay(d)
    out = d / 'out'; out.mkdir(exist_ok=True)
    name = a.out or a.name
    shutil.copy(d / 'fx.mp4', out / f'{name}.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.cover), '-i', 'fx.mp4', '-frames:v', '1', '-q:v', '2', f'out/{name}_cover.jpg'], cwd=d)
    # аркуші для ОТК: усі секунди + руки/кейс крупно
    sh(['ffmpeg', '-v', 'error', '-y', '-i', 'fx.mp4', '-vf', 'fps=1,scale=180:320,tile=11x4', '-frames:v', '1', 'out/qc_all.jpg'], cwd=d)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', 'fx.mp4', '-vf', 'fps=3,crop=480:960:600:960,scale=80:160,tile=24x5', '-frames:v', '1', 'out/qc_hero.jpg'], cwd=d)
    sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'fx.mp4'], cwd=d)
    print('DONE ->', out)


def cmd_usage(a):
    sh([sys.executable, str(LIB / 'motion_usage.py')])


def cmd_demo(a):
    cmd_new(argparse.Namespace(name='demo_v34', voice=None, like='v34'))
    d = WORK / 'demo_v34'
    shutil.copy(EX / 'v34' / 'voice.mp3', d / 'voice.mp3')
    cmd_build(argparse.Namespace(name='demo_v34', only=[], out='demo_v34', cover=0.95))


p = argparse.ArgumentParser()
s = p.add_subparsers(dest='cmd', required=True)
x = s.add_parser('setup'); x.add_argument('--from', dest='src', required=True); x.add_argument('--force', action='store_true'); x.set_defaults(f=cmd_setup)
x = s.add_parser('new'); x.add_argument('name'); x.add_argument('--voice'); x.add_argument('--like'); x.set_defaults(f=cmd_new)
x = s.add_parser('voice'); x.add_argument('name'); x.add_argument('raw'); x.set_defaults(f=cmd_voice)
x = s.add_parser('shots'); x.add_argument('name'); x.add_argument('t', nargs='+'); x.set_defaults(f=cmd_shots)
x = s.add_parser('check'); x.add_argument('name'); x.set_defaults(f=cmd_check)
x = s.add_parser('build'); x.add_argument('name'); x.add_argument('--only', nargs='*', type=int, default=[]); x.add_argument('--out'); x.add_argument('--cover', type=float, default=0.95); x.set_defaults(f=cmd_build)
x = s.add_parser('usage'); x.set_defaults(f=cmd_usage)
x = s.add_parser('demo'); x.set_defaults(f=cmd_demo)
a = p.parse_args(); a.f(a)
