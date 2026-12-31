import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 34.5
SC = [(1, 0.0, 3.0, 1.10, 1.02, .5, .5, .5, .45, ''),
      (2, 3.0, 6.2, 1.02, 1.09, .5, .55, .5, .5, 'candle'),
      (3, 6.2, 9.0, 1.08, 1.02, .5, .45, .5, .5, ''),
      (4, 9.0, 12.3, 1.02, 1.08, .5, .5, .5, .45, ''),
      (5, 12.3, 16.6, 1.10, 1.02, .5, .55, .5, .55, ''),
      (6, 16.6, 18.5, 1.02, 1.08, .5, .5, .5, .5, ''),
      (7, 18.5, 20.7, 1.08, 1.02, .5, .5, .5, .5, ''),
      (8, 20.7, 24.4, 1.02, 1.08, .5, .5, .5, .5, ''),
      (9, 24.4, 28.2, 1.10, 1.02, .5, .55, .5, .55, ''),
      (10, 28.2, 30.1, 1.02, 1.07, .5, .5, .5, .5, ''),
      (11, 30.1, 34.6, 1.02, 1.10, .5, .55, .5, .5, '')]
XF = 0.45
SUBS[:] = [('Ми можемо роками', 0.05, 1.2), ('не розмовляти', 1.2, 1.9), ('з людиною...', 1.9, 2.9),
           ('лише щоб не сказати', 3.26, 4.5), ('одне слово.', 4.5, 6.0),
           ('Брат не дзвонить', 6.53, 7.5), ('з самого весілля.', 7.5, 9.0),
           ('Подругу викреслили', 9.26, 10.5), ('після однієї сварки.', 10.5, 12.1),
           ('Батько вже старий —', 12.63, 14.0), ('а ми все ще', 14.24, 15.0), ('«принципові».', 15.0, 16.5),
           ('Бо «я не винен».', 16.8, 18.4), ('Бо «нехай він перший».', 18.58, 20.6),
           ('Бо гордість', 20.97, 22.0), ('важить більше,', 22.23, 23.0), ('ніж роки.', 23.0, 24.4),
           ('Одне слово.', 24.92, 26.3), ('Два склади.', 26.63, 28.0), ('Вибач.', 28.56, 30.0),
           ('Кому ти досі', 30.32, 31.3), ('не можеш', 31.3, 32.0), ('його сказати?', 32.0, 33.4)]
for w in ['слово.', 'весілля.', 'роки.', 'Вибач.', 'сказати?']: HL[w] = AMBER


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
wind = nrm(bp(nz(N), 300, 1500)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * T))
FX += wind * (win(0.0, 3.0, .1, .4) + win(18.5, 24.4, .4, .4) + win(28.2, 34.5, .4, .8)) * db(-41)
rip = nrm(bp(nz(int(.5*SR)), 1500, 7000)) * np.linspace(1, 0, int(.5*SR)); add(rip, 9.4, -38)
for a in np.arange(12.6, 16.5, 1.0): add(tick(), a, -39)
add(thump(0.9, 70, 45), 16.8, -32)
add(thump(0.9, 70, 45), 18.58, -32)
add(thump(0.6, 90, 50), 24.92, -34)
add(thump(0.6, 90, 50), 26.63, -34)
add(thump(), 28.56, -28)

v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
mus *= np.interp(T, [0, 24.3, 24.9, 29.6, 30.2, DUR], [1, 1, 0.15, 0.15, 0.45, 0.45])
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (1.5, 4.5, 7.5, 10.5, 15.5, 23.5, 31.5)]
        s = Image.new('RGB', (7 * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('H_vybach', frame, int(DUR * 30), Q + '/H.wav')
