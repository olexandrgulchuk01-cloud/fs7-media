import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 30.7
SC = [(1, 0.0, 3.2, 1.10, 1.02, .5, .5, .5, .45, ''),
      (2, 3.2, 5.95, 1.02, 1.09, .5, .55, .5, .5, ''),
      (3, 5.95, 9.0, 1.08, 1.02, .5, .45, .5, .5, ''),
      (4, 9.0, 11.85, 1.02, 1.08, .5, .5, .5, .45, 'candle'),
      (5, 11.85, 16.3, 1.10, 1.02, .5, .55, .5, .55, ''),
      (6, 16.3, 18.65, 1.02, 1.08, .5, .5, .5, .5, ''),
      (7, 18.65, 22.2, 1.07, 1.02, .5, .5, .5, .5, ''),
      (8, 22.2, 23.75, 1.02, 1.08, .5, .5, .5, .5, 'candle'),
      (9, 23.75, 25.3, 1.07, 1.02, .5, .55, .5, .55, ''),
      (10, 25.3, 27.1, 1.02, 1.07, .5, .5, .5, .5, ''),
      (11, 27.1, 31.1, 1.02, 1.10, .5, .55, .5, .5, '')]
XF = 0.45
SUBS[:] = [('Ми рідко', 0.05, 0.8), ('залишаємось там,', 0.8, 1.7), ('де добре.', 1.7, 3.1),
           ('Частіше —', 3.48, 4.4), ('там, де звично.', 4.64, 5.9),
           ('На роботі,', 6.22, 6.8), ('яку не любимо', 6.8, 7.6), ('вже п\'ятий рік.', 7.6, 8.9),
           ('У стосунках,', 9.34, 10.2), ('де давно мовчимо.', 10.2, 11.8),
           ('У місті,', 12.2, 12.9), ('з якого щовесни', 12.9, 13.9), ('обіцяємо поїхати.', 13.9, 15.8),
           ('Нас тримає не любов.', 16.88, 18.6),
           ('Нас тримає страх,', 19.02, 20.3), ('що далі буде ще гірше.', 20.3, 22.1),
           ('Знайомий біль.', 22.54, 23.8), ('Знайома клітка.', 24.03, 25.3), ('Відчинені двері.', 25.54, 27.0),
           ('Що ти терпиш', 27.67, 28.4), ('лише тому,', 28.4, 29.0), ('що звик?', 29.0, 30.4)]
for w in ['звично.', 'гірше.', 'двері.', 'звик?']: HL[w] = AMBER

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
    subs(im, t)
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
    i = int(at * SR)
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
def chirp(f0, f1, l=0.12):
    k = np.arange(int(l * SR)) / SR; f = np.linspace(f0, f1, len(k))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * k / l) ** 2
for i, a in enumerate(np.arange(0.4, 3.0, 0.7)): add(chirp(3200 + 400 * (i % 3), 4200), a, -40)
for a in np.arange(6.1, 11.8, 1.0): add(tick(), a, -34)
wind = nrm(bp(nz(N), 300, 1500)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * T))
FX += wind * win(11.9, 16.2, .3, .4) * db(-39)
waves = nrm(lp(nz(N), 700)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.12 * T) ** 2)
FX += waves * win(16.3, 18.6, .3, .3) * db(-35)
FX += wind * win(18.7, 22.1, .3, .3) * db(-36)
add(thump(0.9, 70, 45), 22.54, -29)
add(thump(0.9, 70, 45), 24.03, -29)
add(thump(), 25.54, -26)
for i, a in enumerate(np.arange(27.3, 30.4, 0.8)): add(chirp(3400 + 300 * (i % 3), 4300), a, -41)
v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
mus *= np.interp(T, [0, 21.9, 22.5, 26.8, 27.4, DUR], [1, 1, 0.15, 0.15, 0.45, 0.45])
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (1.5, 4.5, 7.5, 14.0, 20.5, 24.5, 29.0)]
        s = Image.new('RGB', (7 * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('H_klitka', frame, int(DUR * 30), Q + '/H.wav')
