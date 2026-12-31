import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 39.0
SC = [(1, 0.0, 5.0, 1.10, 1.02, .5, .5, .5, .45, ''),
      (2, 5.0, 6.6, 1.02, 1.08, .5, .5, .5, .5, ''),
      (3, 6.6, 8.4, 1.08, 1.02, .5, .5, .5, .5, ''),
      (4, 8.4, 11.0, 1.02, 1.08, .5, .45, .5, .5, ''),
      (5, 11.0, 16.0, 1.10, 1.02, .5, .55, .5, .55, ''),
      (6, 16.0, 18.5, 1.02, 1.08, .5, .5, .5, .5, ''),
      (7, 18.5, 21.1, 1.08, 1.02, .5, .5, .5, .5, ''),
      (8, 21.1, 22.4, 1.02, 1.08, .5, .5, .5, .5, 'candle'),
      (9, 22.4, 23.9, 1.08, 1.02, .5, .5, .5, .5, ''),
      (10, 23.9, 27.2, 1.02, 1.08, .5, .55, .5, .45, ''),
      (11, 27.2, 31.0, 1.08, 1.02, .5, .5, .5, .5, 'snow'),
      (12, 31.0, 34.2, 1.02, 1.08, .5, .5, .5, .5, ''),
      (13, 34.2, 39.1, 1.02, 1.10, .5, .55, .5, .5, 'candle')]
XF = 0.45
SUBS[:] = [('Ми чекаємо великої перемоги,', 0.05, 2.3), ('щоб нарешті', 2.3, 3.4), ('собою пишатися.', 3.4, 4.7),
           ('Нової роботи.', 5.24, 6.4), ('Своєї квартири.', 6.88, 8.2), ('Ідеального тіла.', 8.7, 10.3),
           ('А тим часом не помічаємо,', 11.45, 13.4), ('як щодня перемагаємо.', 13.72, 15.9),
           ('Встав,', 16.36, 17.0), ('хоча не було сил.', 17.0, 18.4), ('Не накричав,', 18.77, 19.7), ('хоча хотілося.', 19.86, 21.0),
           ('Дочитав.', 21.44, 22.3), ('Подзвонив мамі.', 22.78, 23.9), ('Не здався', 24.3, 25.0), ('ще один день.', 25.0, 26.6),
           ('Велике життя не складається', 27.48, 29.0), ('з великих днів.', 29.0, 30.6),
           ('Воно складається', 31.04, 32.0), ('з маленьких.', 32.0, 33.8),
           ('Яку маленьку перемогу', 34.34, 35.6), ('ти сьогодні не помітив?', 35.6, 38.2)]
for w in ['пишатися.', 'перемагаємо.', 'день.', 'маленьких.', 'помітив?']: HL[w] = AMBER


_im = {}
import glob as _g
def fimg(k, t=0.0):
    vf = sorted(_g.glob(FR + f'v{k:02d}_*.jpg'))
    if vf:
        i = min(int(t * 30), len(vf) - 1); key = (k, i)
        if key not in _im:
            if len(_im) > 40: _im.clear()
            _im[key] = Image.open(vf[i]).convert('RGB')
        return _im[key]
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
    src = fimg(k, max(t - a + XF / 2, 0))
    if isinstance(_im.get(k), Image.Image) is False and k != 4: z0, z1 = 1.0 + (z0 - 1) * .4, 1.0 + (z1 - 1) * .4
    fr = kb_frame(src, z0 + (z1 - z0) * e, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e)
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
def clink(l=0.35):
    k = np.arange(int(l * SR)) / SR
    return (np.sin(2*np.pi*3100*k) + .6*np.sin(2*np.pi*4600*k)) * np.exp(-k * 12)
wind = nrm(bp(nz(N), 300, 1500)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * T))
FX += wind * (win(0, 5.0, .1, .4) + win(27.2, 31.0, .4, .4)) * db(-42)
for a in (6.9, 7.05, 7.25): add(clink(), a, -42)
for i, a in enumerate(np.arange(11.6, 15.8, 0.9)): add(chirp(3300 + 300 * (i % 3), 4300), a, -44)
rustle = nrm(bp(nz(int(.6*SR)), 2000, 8000)) * np.hanning(int(.6*SR)); add(rustle, 16.4, -40)
add(thump(0.5, 90, 60), 21.5, -36)
for a in np.arange(24.3, 27.0, 0.55): add(thump(0.15, 110, 70), a, -42)
add(thump(), 31.1, -31)
for i, a in enumerate(np.arange(34.6, 38.6, 1.0)): add(chirp(3500 + 250 * (i % 2), 4200), a, -46)

v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
mus *= np.interp(T, [0, 26.4, 27.0, 33.6, 34.2, DUR], [1, 1, 0.15, 0.15, 0.45, 0.45])
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (3.0, 14.0, 20.0, 25.5, 29.5, 32.5, 36.0)]
        s = Image.new('RGB', (7 * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('H_peremohy', frame, int(DUR * 30), Q + '/H.wav')
