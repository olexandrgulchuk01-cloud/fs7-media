import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
INS = [2.235, 5.17, 12.28, 13.335, 21.22, 27.11]; ADDS = [0.28, 0.16, 0.16, 0.16, 0.28, 0.28]
def M(t): return t + sum(a for p, a in zip(INS, ADDS) if t > p)
DUR = round(M(33.2), 2)
SC = [(1, 0.0, 5.45, 1.10, 1.02, .5, .5, .5, .5, ''), (2, 5.45, 8.3, 1.02, 1.09, .5, .55, .5, .45, 'dust'), (3, 8.3, 11.0, 1.08, 1.02, .5, .5, .5, .5, ''), (4, 11.0, 14.8, 1.02, 1.08, .5, .5, .5, .5, 'candle'), (5, 14.8, 16.7, 1.08, 1.02, .5, .5, .5, .5, ''), (6, 16.7, 19.2, 1.02, 1.09, .5, .5, .5, .5, 'snow'), (7, 19.2, 24.8, 1.08, 1.02, .5, .5, .5, .5, 'snow'), (8, 24.8, 28.4, 1.02, 1.09, .5, .5, .5, .5, 'candle'), (1, 28.4, 33.2, 1.02, 1.10, .5, .5, .5, .55, '')]
XF = 0.55
SUBS[:] = [('Ми допомагаємо всім.', 0.0, 2.28), ('І соромимось попросити', 2.28, 3.94), ('допомоги самі.', 3.94, 5.45), ('Тягнемо другові шафу', 5.54, 6.8), ("на п'ятий поверх.", 6.8, 8.3), ('Слухаємо когось', 8.46, 9.42), ('о третій ночі.', 9.42, 11.0), ('А коли важко нам —', 11.1, 12.46), ('пишемо: все нормально.', 12.46, 14.62), ('І вимикаємо світло.', 14.62, 16.6), ('Бо боїмося', 16.84, 17.72), ('стати тягарем.', 17.72, 19.2), ('Але ті,', 19.34, 20.0), ('кому ми допомагали,', 20.0, 21.6), ('теж чекають.', 21.68, 22.66), ('Шансу віддати.', 22.66, 24.8), ('Попросити —', 24.96, 25.9), ('не слабкість.', 25.9, 27.4), ('Це довіра.', 27.54, 28.44), ('Ми допомагаємо всім.', 28.44, 30.9), ('Час дозволити й собі.', 31.02, 32.95)]
SC = [(k, M(a), M(b)) + tuple(r) for (k, a, b, *r) in SC]
SUBS[:] = [(w, M(a), M(b)) for (w, a, b) in SUBS]
HL.clear()
for w in ['соромимось', 'нормально.', 'тягарем.', 'довіра.', 'собі.']: HL[w] = AMBER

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
    if rf < 1 and a > 0: fr = fr.filter(ImageFilter.GaussianBlur(7 * (1 - max(rf, 0)) ** 2))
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
    pass  # перший кадр різкий з 0 с, без затемнення й розфокусу
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
    subs(im, t); question(im, t, M(30.0), ['Коли ти востаннє', 'просив про допомогу?'])
    return finish(np.asarray(im.convert('RGB')), i, grain=1.0)

# ---------------- sound ----------------
N = int(DUR * SR); T = np.arange(N) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x)
def nz(n): return rng.normal(0, 1, n)
def nrm(x): return x / (np.max(np.abs(x)) + 1e-9)
def db(x): return 10 ** (x / 20)
def win(a, b, fi=.4, fo=.6):
    a, b = M(a), M(b); return np.interp(T, [a - fi, a, b, b + fo], [0, 1, 1, 0])
FX = np.zeros(N)
def add(sig, at, g):
    i = int(M(at) * SR)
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
def sea(a, b):
    w = lp(nz(N), 700) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * T) ** 2); return nrm(w) * win(a, b, 0.9, 0.9)
FX += wind(0.0, 5.4) * db(-42)
add(thump(1.0, 70, 45), 6.1, -32); add(thump(1.0, 70, 45), 7.3, -34)
add(ring(0.9), 8.45, -46)
for a in np.arange(8.6, 10.9, 0.5): add(tick(), a, -40)
add(rustle(1.0), 11.6, -40)
add(tick(), 15.55, -30); add(tick(), 15.6, -33)
FX += wind(16.7, 24.8) * db(-36)
add(thump(1.6, 50, 32), 17.8, -28)
add(rustle(0.8), 25.0, -40)
FX += wind(28.4, 33.0) * db(-44)
v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (0.0, 4.0, 7.0, 9.5, 13.0, 15.8, 18.0, 22.0, 27.5, 32.5)]
        s = Image.new("RGB", (len(ims) * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t5.jpg', quality=85)
    else:
        enc('s45b', frame, int(DUR * 30), Q + '/H.wav')
