import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 39.3
SC = [(1, 0.0, 4.0, 1.10, 1.02, .5, .5, .5, .45, 'candle'),
      (2, 4.0, 6.7, 1.02, 1.09, .5, .55, .5, .5, 'candle'),
      (3, 6.7, 11.4, 1.08, 1.02, .5, .45, .5, .5, 'candle'),
      (4, 11.4, 16.3, 1.02, 1.08, .5, .5, .5, .45, ''),
      (5, 16.3, 20.5, 1.10, 1.02, .5, .55, .5, .55, ''),
      (6, 20.5, 23.5, 1.02, 1.08, .5, .5, .5, .5, 'candle'),
      (7, 23.5, 27.0, 1.07, 1.02, .5, .5, .5, .5, ''),
      (8, 27.0, 29.2, 1.02, 1.08, .5, .5, .5, .5, 'candle'),
      (9, 29.2, 31.0, 1.08, 1.02, .5, .55, .5, .55, ''),
      (10, 31.0, 33.0, 1.02, 1.07, .5, .5, .5, .5, ''),
      (11, 33.0, 39.4, 1.02, 1.10, .5, .55, .5, .5, '')]
XF = 0.45
SUBS[:] = [('Ми майже ніколи', 0.05, 1.3), ('не слухаємо,', 1.3, 2.2), ('щоб зрозуміти...', 2.2, 3.4),
           ('Ми слухаємо,', 4.2, 5.1), ('щоб відповісти.', 5.1, 6.5),
           ('Друг розповідає', 7.02, 8.0), ('про свій біль —', 8.0, 9.2), ('а ми вже', 9.44, 10.0), ('згадуємо своє.', 10.0, 11.4),
           ('Мама говорить про тиск —', 11.84, 13.5), ('а ми киваємо', 13.64, 14.6), ('і дивимось у телефон.', 14.6, 16.3),
           ('Дитина щось пояснює —', 16.64, 18.3), ('а ми перебиваємо:', 18.3, 19.4), ('«Я знаю».', 19.4, 20.5),
           ('А людині часто', 20.77, 21.8), ('не потрібна порада.', 21.8, 23.4),
           ('Їй потрібно,', 23.79, 24.7), ('щоб її почули.', 24.7, 26.3),
           ('Без «а от у мене».', 27.44, 29.2), ('Без поспіху.', 29.67, 30.9), ('Просто — поруч.', 31.34, 33.0),
           ('Коли тебе востаннє', 33.34, 34.5), ('по-справжньому', 34.5, 35.4), ('вислухали?', 35.4, 36.4),
           ('А коли — ти?', 36.7, 38.6)]
for w in ['зрозуміти...', 'відповісти.', 'почули.', 'поруч.', 'ти?']: HL[w] = AMBER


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
def clink(l=0.5):
    k = np.arange(int(l * SR)) / SR
    return (np.sin(2*np.pi*2650*k) + .6*np.sin(2*np.pi*3980*k)) * np.exp(-k * 9)
fire = nrm(bp(nz(N), 1500, 6000)) * (np.random.rand(N) > 0.9992).astype(float)
fire = nrm(lp(fire, 4000) + 0.3 * nrm(lp(nz(N), 300)))
FX += fire * (win(6.7, 11.4, .4, .4) + win(23.5, 27.0, .4, .4) + win(33.0, 39.3, .5, 1.0)) * db(-40)
add(clink(), 11.9, -40)
buzz = np.sin(2*np.pi*170*np.arange(int(.35*SR))/SR) * (np.sin(2*np.pi*25*np.arange(int(.35*SR))/SR) > 0)
add(buzz, 14.7, -44)
rustle = nrm(bp(nz(int(.6*SR)), 2000, 8000)) * np.hanning(int(.6*SR)); add(rustle, 16.9, -40)
rain = nrm(bp(nz(N), 800, 6000)); FX += rain * win(20.5, 23.5, .3, .3) * db(-42)
add(thump(0.9, 70, 45), 27.44, -31)
add(thump(0.9, 70, 45), 29.67, -31)
water = nrm(lp(bp(nz(N), 150, 900), 600)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * T))
FX += water * win(31.0, 33.0, .3, .4) * db(-40)
for i, a in enumerate((31.3, 32.3)): add(chirp(3000 + 300 * i, 3900), a, -44)

v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
mus *= np.interp(T, [0, 26.8, 27.4, 32.6, 33.2, DUR], [1, 1, 0.15, 0.15, 0.45, 0.45])
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (1.5, 5.0, 9.8, 13.5, 18.5, 28.0, 35.0)]
        s = Image.new('RGB', (7 * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('H_pochuty', frame, int(DUR * 30), Q + '/H.wav')
