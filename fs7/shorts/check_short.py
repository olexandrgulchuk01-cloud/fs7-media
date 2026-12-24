#!/usr/bin/env python3
"""Перевірки шорта FS7 до і після монтажу.

    check_short.py <папка ролика>            — вхід: кадри, озвучка, текст
    check_short.py <папка ролика> --video    — ще й готове відео/обкладинка

Код виходу 0 = усе гаразд, 1 = є помилки (список у виводі).
"""
import os, sys, glob, json, re, subprocess

FFPROBE = 'ffprobe'


def probe(path):
    r = subprocess.run([FFPROBE, '-v', 'error', '-show_entries',
                        'format=duration,size:stream=codec_type,width,height,r_frame_rate',
                        '-of', 'json', path], capture_output=True, text=True)
    return json.loads(r.stdout or '{}')


def check_input(folder, err, warn):
    frames = sorted(glob.glob(os.path.join(folder, 'кадри', '[0-9][0-9].jpg')))
    mp3 = os.path.join(folder, 'звук', 'озвучка.mp3')
    txt = os.path.join(folder, 'сценарій', 'текст.txt')
    if not frames: err.append('немає кадрів кадри/01.jpg…')
    elif not 6 <= len(frames) <= 16: warn.append(f'кадрів {len(frames)} (норма 10–14)')
    nums = [int(os.path.basename(f)[:2]) for f in frames]
    if nums and nums != list(range(1, len(nums) + 1)): err.append(f'нумерація кадрів з пропусками: {nums}')
    if not os.path.exists(mp3): err.append('немає звук/озвучка.mp3')
    else:
        d = float(probe(mp3).get('format', {}).get('duration', 0))
        if d < 12: err.append(f'озвучка лише {d:.1f} с — схоже, ElevenLabs обрізав текст (перенос рядка?)')
        elif d > 55: warn.append(f'озвучка {d:.1f} с — довше за норму 15–45 с')
    if not os.path.exists(txt): err.append('немає сценарій/текст.txt')
    else:
        t = open(txt, encoding='utf-8').read()
        n = len(t.split())
        if n < 30 or n > 110: warn.append(f'у тексті {n} слів (норма 50–90)')
        if re.search(r'[ыэъё]', t, re.I): err.append('у тексті російські літери (ы/э/ъ/ё)')
    return frames


def check_video(folder, err, warn):
    name = re.sub(r'\s+', ' ', os.path.basename(os.path.abspath(folder))).strip()
    mp4 = os.path.join(folder, 'відео', name + '.mp4')
    jpg = os.path.join(folder, 'відео', name + '.jpg')
    if not os.path.exists(mp4): err.append(f'немає {mp4}'); return
    p = probe(mp4)
    v = [s for s in p.get('streams', []) if s.get('codec_type') == 'video']
    a = [s for s in p.get('streams', []) if s.get('codec_type') == 'audio']
    if not v or (v[0].get('width'), v[0].get('height')) != (1080, 1920): err.append('відео не 1080x1920')
    if v and v[0].get('r_frame_rate') not in ('30/1', '30000/1001'): warn.append(f"fps {v[0].get('r_frame_rate')}")
    if not a: err.append('у відео немає звуку')
    size = int(p.get('format', {}).get('size', 0)) / 1e6
    if size > 95: err.append(f'файл {size:.0f} МБ — завеликий для GitHub raw/Metricool')
    if not os.path.exists(jpg): warn.append('немає обкладинки .jpg')
    print(f'  відео: {float(p["format"]["duration"]):.1f} с, {size:.1f} МБ')


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    folder = sys.argv[1]
    err, warn = [], []
    check_input(folder, err, warn)
    if '--video' in sys.argv: check_video(folder, err, warn)
    for w in warn: print('  УВАГА:', w)
    for e in err: print('  ПОМИЛКА:', e)
    print('ПЕРЕВІРКА:', 'OK' if not err else 'є помилки')
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
