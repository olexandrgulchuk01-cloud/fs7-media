import os, sys, subprocess, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
import render2 as r2

R = os.environ.get('WORK', '/home/claude/work'); OUT = R + '/scenes/'; os.makedirs(OUT, exist_ok=True)
F = R + '/frames/'
J = json.load(open(R + '/sent.json')); SENT = J['sent']; DUR = J['dur']
HL = {w: AMBER for w in ['люблю', 'інакше', 'історії', 'батьків', 'тридцять', 'душі', 'шість', 'син', 'гірше', 'тріснуло',
                         'уперше', 'дата', 'народження', 'викинути', 'дряпають', 'заблокований', 'тиша', 'дихає', 'зошит', 'навскіс']}
f_sub = font(F_SUB, 80)
SUBS = []
for txt, s0, s1 in SENT:
    chs = r2.chunks_of(txt) if (s1 - s0) > 1.0 else [txt.split()]
    wts = [len(' '.join(c)) + 3 for c in chs]; t = s0
    for c, wg in zip(chs, wts):
        dur = (s1 - s0) * wg / sum(wts)
        cols = [HL.get(re.sub(r"[^\w'-]", '', w).lower(), WHITE) for w in c]
        SUBS.append([t - 0.04, t + dur, text_sprite(c, f_sub, cols, max_w=920)]); t += dur
for k in range(len(SUBS)):
    nxt = SUBS[k + 1][0] if k + 1 < len(SUBS) else 999
    SUBS[k][1] = min(SUBS[k][1] + 0.3, nxt)
PART = r2.spaced('ТРИ ЧОТИРНАДЦЯТЬ  ·  СЕЗОН 2  ·  СЕРІЯ 1', font(F_UI_SEMI, 28), (235, 235, 235, 255), 6)


def draw_subs(fr, t, y):
    for t0, t1, spr in SUBS:
        if t0 <= t < t1:
            p = (t - t0) / 0.12
            paste_center(fr, spr, W / 2, y, alpha=ease_out(p), scale=0.94 + 0.06 * ease_out(p))


SRC = {}
def src(p):
    if p not in SRC: SRC[p] = prep_source(F + p + '.jpg')
    return SRC[p]


def grade_arr(fr, dark=1.0, cold=False):
    a = np.asarray(fr.convert('RGB')).astype(np.float32)
    if cold:
        l = a.mean(2, keepdims=True); a = l + (a - l) * 0.6; a *= np.array([0.88, 0.97, 1.1])
    return np.clip(a * dark, 0, 255).astype(np.uint8)


def mv(x, z0, z1, c0, c1):
    x = ease_io(x) * 0.35 + 0.65 * x
    return z0 + (z1 - z0) * x, c0[0] + (c1[0] - c0[0]) * x, c0[1] + (c1[1] - c0[1]) * x


def img(p, z0, z1, c0, c1=None, dark=1.0, cold=False):
    c1 = c1 or c0
    def fn(t, t0, t1, i):
        z, cx, cy = mv((t - t0) / max(t1 - t0, 1e-3), z0, z1, c0, c1)
        return grade_arr(kb_frame(src(p), z, cx, cy), dark, cold), True
    return fn


f_ui = font(F_UI_SEMI, 44); f_ui_s = font(F_UI, 34); f_big = font(F_SUB, 64)


def sc_block(t, t0, t1, i):
    b = kb_frame(src('22_телефон_палець'), 1.25, 0.45, 0.4).filter(ImageFilter.GaussianBlur(26))
    fr = Image.fromarray((np.asarray(b.convert('RGB')).astype(np.float32) * 0.35).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([94, 134, W - 94, 1186], radius=74, fill=(40, 40, 46, 255))
    d.rounded_rectangle([110, 150, W - 110, 1170], radius=60, fill=(12, 12, 16, 255))
    d.ellipse([W / 2 - 110, 290, W / 2 + 110, 510], fill=(92, 94, 108, 255))
    d.text((W / 2, 400), 'Т', font=font(F_SUB, 120), fill=(235, 235, 240, 255), anchor='mm')
    d.text((W / 2, 590), 'Тато', font=f_big, fill=(245, 245, 250, 255), anchor='mm')
    d.text((W / 2, 660), 'мобільний', font=f_ui_s, fill=(150, 150, 160, 255), anchor='mm')
    for k, lab in enumerate(['повідомл.', 'дзвінок', 'відео']):
        x = W / 2 - 230 + k * 230
        d.rounded_rectangle([x - 95, 730, x + 95, 850], radius=28, fill=(32, 32, 38, 255))
        d.text((x, 815), lab, font=font(F_UI, 26), fill=(120, 120, 130, 255), anchor='mm')
        d.ellipse([x - 16, 752, x + 16, 784], outline=(120, 120, 130, 255), width=3)
    p = ease_out((t - 83.9) / 0.3)
    d.rounded_rectangle([150, 920, W - 150, 1040], radius=30, fill=(32, 32, 38, 255))
    d.text((W / 2, 980), 'Розблокувати абонента', font=f_ui, fill=(255, 80, 80, int(140 + 115 * p)), anchor='mm')
    if p > 0:
        d.text((W / 2, 1100), 'Абонента заблоковано · 6 років', font=f_ui_s, fill=AMBER + (int(255 * p),), anchor='mm')
    z = 1.0 + 0.06 * ease_io(min(1, (t - t0) / (t1 - t0)))
    out = fr.convert('RGB'); cw, ch = W / z, H / z
    out = out.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * 0.35, (W + cw) / 2, (H - ch) * 0.35 + ch))
    return np.asarray(out), True


S = SENT
def st(i): return 0.0 if i == 0 else max(0.0, S[i][1] - 0.15)

# (sentence index, fn, extra)
PLAN = [
    (0, img('01_гачок_велосипед', 1.0, 1.1, (0.5, 0.6), (0.5, 0.58)), 'fadein'),
    (1, img('01_гачок_велосипед', 1.8, 1.95, (0.33, 0.68)), 'flash'),
    (2, img('01_гачок_велосипед', 1.6, 1.75, (0.75, 0.6), (0.73, 0.58)), None),
    (3, img('02_майстерня_ззовні', 1.0, 1.1, (0.5, 0.55), (0.5, 0.52)), 'dipin'),
    (4, img('02_майстерня_ззовні', 1.9, 2.05, (0.6, 0.55)), None),
    (5, img('03_дзвіночок', 1.1, 1.3, (0.45, 0.4), (0.45, 0.38)), 'flash'),
    (6, img('04_марко_входить', 1.0, 1.1, (0.5, 0.5), (0.48, 0.45)), None),
    (7, img('04_марко_входить', 2.3, 2.45, (0.45, 0.3)), 'flash'),
    (8, img('04_марко_входить', 1.6, 1.75, (0.45, 0.6), (0.45, 0.55)), None),
    (9, img('05_кладе_годинник', 1.0, 1.15, (0.45, 0.5), (0.4, 0.5)), 'flash'),
    (10, img('05_кладе_годинник', 1.9, 2.1, (0.6, 0.62), (0.62, 0.66)), None),
    (11, img('06_тріснуте_скло', 1.1, 1.45, (0.5, 0.5)), 'flash'),
    (12, img('08_марко_на_табуреті', 1.0, 1.1, (0.4, 0.5), (0.38, 0.47)), None),
    (13, img('07_ярема_дивиться', 1.0, 1.1, (0.5, 0.45)), 'flash'),
    (14, img('23_ярема_пише', 2.0, 2.2, (0.35, 0.62), (0.35, 0.6), dark=1.05), None),
    (15, img('07_ярема_дивиться', 1.9, 2.05, (0.5, 0.33)), None),
    (16, img('08_марко_на_табуреті', 2.1, 2.25, (0.38, 0.38)), 'flash'),
    (17, img('10_гараж', 1.0, 1.15, (0.5, 0.55)), 'dipin'),
    (18, img('09_ванна', 1.0, 1.15, (0.5, 0.5)), None),
    (19, img('11_кухня_сварка', 1.0, 1.12, (0.5, 0.5), (0.5, 0.45), dark=0.8), 'flash'),
    (20, img('13_син', 1.0, 1.1, (0.5, 0.45)), None),
    (21, img('12_батько', 1.0, 1.08, (0.5, 0.45)), 'flash'),
    (22, img('12_батько', 1.45, 1.7, (0.5, 0.36)), 'shake'),
    (23, img('13_син', 1.6, 1.8, (0.5, 0.36)), 'flash'),
    (24, img('14_хапає_за_руку', 1.0, 1.15, (0.5, 0.5)), 'shake'),
    (25, img('15_удар_об_одвірок', 1.0, 1.25, (0.55, 0.42)), 'flash'),
    (26, img('06_тріснуте_скло', 1.9, 2.3, (0.5, 0.5)), 'flash'),
    (27, img('16_марко_на_ліжку', 1.0, 1.1, (0.5, 0.5), dark=0.95), 'dipin'),
    (28, img('16_марко_на_ліжку', 2.0, 2.15, (0.45, 0.45), dark=0.95), None),
    (29, img('17_мама_пакет', 1.0, 1.12, (0.45, 0.5), (0.42, 0.45)), 'dipin'),
    (30, img('17_мама_пакет', 2.0, 2.15, (0.4, 0.62)), None),
    (31, img('17_мама_пакет', 2.3, 2.45, (0.35, 0.38)), None),
    (32, img('17_мама_пакет', 2.5, 2.8, (0.35, 0.36)), None),
    (33, img('18_відкриває_кришку', 1.0, 1.15, (0.5, 0.5)), 'dipin'),
    (34, img('19_подряпини', 1.0, 1.1, (0.5, 0.5)), 'flash'),
    (35, img('19_подряпини', 1.25, 1.6, (0.5, 0.5)), None),
    (36, img('19_подряпини', 1.6, 1.72, (0.5, 0.5)), 'flash'),
    (37, img('20_марко_завмер', 1.0, 1.08, (0.5, 0.45)), None),
    (38, img('20_марко_завмер', 1.6, 1.95, (0.5, 0.36)), None),
    (39, img('21_ярема_говорить', 1.0, 1.08, (0.5, 0.45)), 'dipin'),
    (40, img('21_ярема_говорить', 1.5, 1.75, (0.45, 0.32)), None),
    (41, img('22_телефон_палець', 1.0, 1.15, (0.45, 0.45)), 'flash'),
    (42, sc_block, 'flash'),
    (44, img('22_телефон_палець', 1.8, 2.1, (0.4, 0.42)), None),
    (45, img('23_ярема_пише', 1.0, 1.12, (0.5, 0.5)), 'dipin'),
    (46, img('24_стаціонарний_телефон', 1.0, 1.1, (0.5, 0.55)), 'shake'),
    (47, img('24_стаціонарний_телефон', 1.8, 1.95, (0.55, 0.58)), 'shake'),
    (48, img('24_стаціонарний_телефон', 1.3, 1.5, (0.5, 0.55)), None),
    (49, img('25_ярема_трубка', 1.0, 1.1, (0.5, 0.45)), 'flash'),
    (50, img('25_ярема_трубка', 1.5, 1.6, (0.5, 0.35), dark=0.8), None),
    (51, img('25_ярема_трубка', 2.0, 2.35, (0.42, 0.3), dark=0.72), None),
]
Y = 1270
SCENES = []
for k, (si, fn, ex) in enumerate(PLAN):
    t0 = st(si); t1 = st(PLAN[k + 1][0]) if k + 1 < len(PLAN) else DUR
    SCENES.append((f'S{k:02d}', t0, t1, fn, Y, ex))


def render_frame(sc, t, i):
    name, t0, t1, fn, suby, extra = sc
    a, photo = fn(t, t0, t1, i)
    a = finish(a, i, grain=1.0 if photo else 0.55, vig=photo)
    fr = Image.fromarray(a).convert('RGBA')
    if t < 3.6: paste_center(fr, PART, W / 2, 150, alpha=min(1, t / 0.4) * (1 - ease((t - 3.0) / 0.6)))
    draw_subs(fr, t, suby)
    out = np.asarray(fr.convert('RGB')).astype(np.float32)
    if extra == 'flash' and t - t0 < 0.16: out = out + (255 - out) * 0.35 * (1 - (t - t0) / 0.16)
    if extra == 'fadein' and t - t0 < 0.4: out *= ease((t - t0) / 0.4)
    if extra == 'dipin' and t - t0 < 0.3: out *= ease((t - t0) / 0.3)
    if extra == 'shake' and t - t0 < 1.0:
        dx = int(7 * np.sin(t * 95) * (1 - (t - t0)))
        out = np.roll(out, dx, axis=1)
    return np.clip(out, 0, 255).astype(np.uint8)


def render_scene(sc):
    name, t0, t1 = sc[:3]
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    tmp = OUT + f'{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(render_frame(sc, fi / FPS, fi).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, OUT + f'{name}.mp4')
    print('done', name, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        os.makedirs(R + '/prev', exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); sc = next(s for s in SCENES if s[1] <= t < s[2])
            Image.fromarray(render_frame(sc, t, int(t * FPS))).save(R + f'/prev/p_{ts}.jpg', quality=85)
    elif sys.argv[1] == 'list':
        print(','.join(s[0] for s in SCENES))
    else:
        names = sys.argv[2].split(',')
        for s in SCENES:
            if s[0] in names: render_scene(s)
