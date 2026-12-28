import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']

import numpy as _np
_OLD=[0.0, 2.32, 4.88, 7.12, 8.76, 10.2, 11.52, 12.6, 13.3, 15.64, 17.42, 19.4, 20.9, 22.96, 24.04, 24.9, 26.36, 26.9, 29.1]
_NEW=[0.0, 2.09, 4.1, np.float64(6.08), np.float64(7.68), 9.07, np.float64(9.94), np.float64(10.62), 11.91, 13.45, 15.3, 17.3, 19.14, np.float64(20.64), 21.83, np.float64(23.2), 24.19, np.float64(25.14), 26.53]
def M(t): return float(_np.interp(t,_OLD,_NEW))
DUR = 26.53
SC = [(1, 0.0, 4.5, 1.10, 1.02, .5, .55, .5, .5, 'candle'),
      (2, 4.5, 6.9, 1.02, 1.09, .5, .5, .5, .5, ''),
      (3, 6.9, 10.0, 1.08, 1.02, .5, .55, .5, .5, ''),
      (4, 10.0, 11.3, 1.02, 1.07, .5, .5, .5, .5, ''),
      (5, 11.3, 12.4, 1.07, 1.02, .5, .5, .5, .5, 'dust'),
      (6, 12.4, 15.3, 1.02, 1.10, .5, .55, .5, .5, 'dust'),
      (7, 15.3, 19.1, 1.09, 1.02, .5, .5, .5, .5, 'candle'),
      (8, 19.1, 22.6, 1.02, 1.10, .5, .55, .5, .5, ''),
      (9, 22.6, 24.6, 1.08, 1.02, .5, .5, .5, .5, 'leaves'),
      (10, 24.6, 26.2, 1.02, 1.08, .5, .5, .5, .5, ''),
      (1, 26.2, 29.6, 1.02, 1.10, .5, .5, .5, .55, 'candle')]
SC = [(s[0], M(s[1]), M(s[2])) + tuple(s[3:]) for s in SC]
XF = 0.55
SUBS[:] = [('Ти не «не встигаєш».', 0.0, 2.09), ('Ти просто не обираєш.', 2.09, 4.1), ('На серіал — встигаєш.', 4.1, np.float64(6.08)), ('На стрічку до другої ночі —', np.float64(6.08), np.float64(7.68)), ('встигаєш.', np.float64(7.68), 9.07), ('А на маму,', 9.07, np.float64(9.94)), ('на книгу,', np.float64(9.94), np.float64(10.62)), ('на себе —', np.float64(10.62), 11.91), ('«немає часу».', 11.91, 13.45), ('Часу вистачає.', 13.45, 15.3), ('Не вистачає рішення.', 15.3, 17.3), ('Бо кожне «пізніше» —', 17.3, 19.14), ('теж вибір.', 19.14, np.float64(20.64)), ('Пізніше.', np.float64(20.64), 21.83), ('Потім.', 21.83, np.float64(23.2)), ('Ніколи.', np.float64(23.2), 24.19), ('Тож ти не', 24.19, np.float64(25.14)), ('«не встигаєш»…', np.float64(25.14), 26.23)]
for w in ['обираєш.', 'рішення.', 'вибір.', 'Ніколи.']: HL[w] = AMBER

f_qq = font(F_LORA, 80, 'Medium')
_qs = {}
def question(fr, t, t0, lines):
    if t < t0: return fr
    al = min(1, (t - t0) / 0.4)
    if 'q' not in _qs:
        sp = [text_sprite(l.split(), f_qq, [WHITE] * len(l.split()), max_w=980) for l in lines]
        h = sum(x.height for x in sp) - 70 * (len(sp) - 1) + 90; w = max(x.width for x in sp)
        out = Image.new('RGBA', (w + 80, h + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
        d.rounded_rectangle((0, 0, out.width - 1, out.height - 1), 36, fill=(10, 10, 14, 120))
        y = 30
        for x in sp: out.alpha_composite(x, ((out.width - x.width) // 2, y)); y += x.height - 70
        cx = out.width // 2; d.polygon([(cx - 26, y + 84), (cx + 26, y + 84), (cx, y + 118)], fill=AMBER + (255,))
        _qs['q'] = out
    bob = 6 * np.sin((t - t0) * 4)
    paste_center(fr, _qs['q'], W / 2, 520 + bob, alpha=al)
    return fr

_im = {}
def fimg(k):
    if k not in _im:
        im = Image.open(FR + f'{k:02d}.jpg').convert('RGB'); w, h = im.size; sc = 1300 / w
        _im[k] = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    return _im[k]

rng = np.random.default_rng(5)
def particles(n, kind):
    P = []
    for _ in range(n):
        P.append([rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.4, 1.0), rng.uniform(0, 6.28)])
    return P
PART = {'dust': particles(70, 'dust'), 'snow': particles(110, 'snow'), 'leaves': particles(26, 'leaves'), 'rain': particles(140, 'rain')}

def draw_fx(fr, kind, t, a):
    d = ImageDraw.Draw(fr, 'RGBA')
    if kind == 'dust':
        for x, y, s, ph in PART['dust']:
            xx = (x + 14 * np.sin(t * .4 + ph) + t * 6 * s) % W; yy = (y - t * 10 * s + 8 * np.cos(t * .3 + ph)) % H
            r = 1.2 + 2.2 * s; al = int(a * 120 * s * (0.6 + 0.4 * np.sin(t * 1.3 + ph)))
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 225, 170, max(0, al)))
    if kind == 'snow':
        for x, y, s, ph in PART['snow']:
            xx = (x + 30 * np.sin(t * .5 + ph)) % W; yy = (y + t * 90 * s) % H; r = 2 + 6 * s * s
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(235, 240, 255, int(a * 150 * s)))
    if kind == 'rain':
        for x, y, s_, ph in PART['rain']:
            xx = (x + t * 40) % W; yy = (y + t * 1400 * (0.6 + s_)) % H; L = 30 + 40 * s_
            d.line([(xx, yy), (xx + 4, yy + L)], fill=(200, 210, 230, int(a * 55 * s_)), width=2)
    if kind == 'leaves':
        for x, y, s, ph in PART['leaves']:
            xx = (x + 60 * np.sin(t * .7 + ph) + t * 20) % W; yy = (y + t * 70 * s) % H
            ang = t * 2 + ph; L = 7 + 10 * s
            pts = [(xx + L * np.cos(ang), yy + L * .5 * np.sin(ang)), (xx - L * np.cos(ang), yy - L * .5 * np.sin(ang))]
            d.line(pts, fill=(150, 95, 40, int(a * 200)), width=int(3 + 5 * s))
    return fr

def scene_frame(sc, t):
    k, a, b, z0, z1, cx0, cy0, cx1, cy1, fx = sc
    p = np.clip((t - a) / (b - a), 0, 1); e = p * p * (3 - 2 * p) * 0.5 + p * 0.5
    fr = kb_frame(fimg(k), z0 + (z1 - z0) * e, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e)
    rf = (t - a) / 0.7
    if rf < 1: fr = fr.filter(ImageFilter.GaussianBlur(7 * (1 - max(rf, 0)) ** 2))
    if 'candle' in fx:
        fl = 1 + 0.035 * np.sin(t * 9.1) * np.sin(t * 3.7 + 1) + 0.02 * np.sin(t * 17.3)
        fr = Image.fromarray(np.clip(np.asarray(fr, np.float32) * fl, 0, 255).astype(np.uint8))
    fr = fr.convert('RGBA')
    for kind in ('dust', 'snow', 'leaves', 'rain'):
        if kind in fx: draw_fx(fr, kind, t, 1.0)
    return fr.convert('RGB')

def frame(i):
    t = i / 30; layers = []
    for sc in SC:
        a, b = sc[1], sc[2]
        if a - XF / 2 <= t <= b + XF / 2:
            w = np.clip(min((t - (a - XF / 2)) / XF, ((b + XF / 2) - t) / XF), 0, 1)
            if sc is SC[0]: w = max(w, 1.0 if t < a + XF else w)
            layers.append((scene_frame(sc, t), w))
    out = np.zeros((H, W, 3), np.float32); tw = 0
    for fr, w in layers: out += np.asarray(fr, np.float32) * w; tw += w
    out /= max(tw, 1e-6)
    out *= np.interp(t, [0, 0.15, DUR], [0.0, 1, 1])  # fade in/out
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
    subs(im, t); question(im, t, M(26.4), ['На що ти сьогодні', '«не встиг»?'])
    return finish(np.asarray(im.convert('RGB')), i, grain=1.0)

# ---------------- sound ----------------
N = int(DUR * SR); T = np.arange(N) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x)
def nz(n): return rng.normal(0, 1, n)
def nrm(x): return x / (np.max(np.abs(x)) + 1e-9)
def db(x): return 10 ** (x / 20)
def win(a, b, fi=.4, fo=.6): return np.interp(T, [a - fi, a, b, b + fo], [0, 1, 1, 0])
FX = np.zeros(N)
def add(sig, at, g):
    at = M(at); i = int(at * SR)
    if i >= N: return
    s = sig[:N - i]; FX[i:i + len(s)] += s * db(g)
def tick():
    k = np.arange(int(.03 * SR)) / SR; return nrm(bp(nz(len(k)), 2500, 9000) * np.exp(-k * 250))
def ring(l=1.2):
    k = np.arange(int(l * SR)) / SR
    r = (np.sin(2 * np.pi * 1000 * k) + np.sin(2 * np.pi * 1250 * k)) * (np.sin(2 * np.pi * 20 * k) > 0)
    return lp(r * np.minimum(1, k / .01) * np.minimum(1, (l - k) / .02), 2500)
def thump(l=1.4, f0=55, f1=35):
    n = int(l * SR); k = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * np.exp(-k * 3) * np.minimum(1, k / .006))

room = nrm(lp(nz(N), 400)); FX += room * db(-44)
def rustle(l=0.7):
    k = np.arange(int(l * SR)) / SR; return nrm(bp(nz(len(k)), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * k))) * np.sin(np.pi * k / l))
def wind(a, b):
    w = lp(bp(nz(N), 200, 1200), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * T)); return nrm(w) * win(a, b, 0.8, 0.8)
for a in np.arange(0.3, 4.4, 0.5): add(tick(), a, -38)
add(rustle(1.2), 15.4, -36)
FX += wind(19.1, 24.6) * db(-38)
add(thump(), 24.95, -25)
v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
mus *= np.interp(T, [0, M(22.7), M(23.2), M(26.1), M(26.7), DUR], [1, 1, 0.15, 0.15, 0.9, 0.9])
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (1.0, 5.5, 8.0, 13.5, 17.0, 21.0, 27.5)]
        s = Image.new('RGB', (7 * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('s40v5', frame, int(DUR * 30), Q + '/H.wav')
