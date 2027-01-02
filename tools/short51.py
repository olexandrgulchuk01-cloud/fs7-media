import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 40.0
SC = [(1, 0, 2.85, 1.03, 1.1, 0.5, 0.5, 0.5, 0.52, 'candle'), (1, 2.85, 6.2, 2.0, 2.25, 0.72, 0.72, 0.78, 0.72, 'candle'), (2, 6.2, 8.95, 1.02, 1.1, 0.5, 0.5, 0.48, 0.55, 'candle'), (2, 8.95, 10.7, 1.7, 1.9, 0.72, 0.45, 0.72, 0.48, 'dust'), (3, 10.7, 12.2, 1.03, 1.12, 0.5, 0.5, 0.45, 0.5, ''), (3, 12.2, 13.5, 1.9, 2.1, 0.28, 0.62, 0.28, 0.62, 'dust'), (4, 13.5, 15.0, 1.03, 1.1, 0.5, 0.5, 0.52, 0.48, 'candle'), (4, 15.0, 16.45, 2.0, 2.2, 0.72, 0.45, 0.72, 0.44, 'candle'), (5, 16.45, 19.0, 1.02, 1.1, 0.5, 0.5, 0.52, 0.5, 'dust'), (5, 19.0, 20.6, 1.8, 2.0, 0.68, 0.42, 0.66, 0.42, 'dust'), (6, 20.6, 23.75, 1.03, 1.14, 0.5, 0.5, 0.5, 0.47, 'candle'), (7, 23.75, 26.35, 1.02, 1.12, 0.5, 0.5, 0.55, 0.5, 'dust'), (7, 26.35, 29.25, 2.0, 2.3, 0.78, 0.58, 0.8, 0.57, 'dust'), (8, 29.25, 31.6, 1.02, 1.1, 0.5, 0.5, 0.5, 0.5, ''), (8, 31.6, 32.95, 1.8, 2.0, 0.55, 0.85, 0.55, 0.86, ''), (9, 32.95, 36.35, 1.02, 1.1, 0.5, 0.5, 0.5, 0.52, 'candle'), (1, 36.35, 40.0, 1.14, 1.03, 0.55, 0.55, 0.5, 0.5, 'candle')]
XF = 0.5
SUBS[:] = [('Ми боїмося сказати «ні» іншим —', -0.4, 2.75), ('і тому щодня', 2.9, 4.05), ('кажемо «ні» собі.', 4.05, 6.3), ('Погоджуємося підмінити колегу —', 6.5, 8.6), ('і скасовуємо свій вечір.', 8.6, 10.7), ('Беремо слухавку,', 10.95, 12.08), ('коли хотіли тиші.', 12.08, 13.5), ('Посміхаємося,', 13.75, 14.75), ('коли вже немає сил.', 14.75, 16.4), ('Обіцяємо допомогти —', 16.65, 18.0), ('і знову відкладаємо своє.', 18.0, 20.6), ('Нам здається:', 20.95, 22.25), ('так ми добрі.', 22.25, 23.75), ('Але кожне «так» без бажання —', 24.05, 26.5), ('це «ні», сказане собі.', 26.5, 29.2), ('Тихо.', 29.7, 30.8), ('Ввічливо.', 30.95, 32.0), ('Щодня.', 32.1, 33.0), ('Бо поки ми боїмося', 33.25, 34.6), ('сказати «ні» іншим,', 34.6, 36.4), ('ми кажемо його собі.', 36.65, 39.4)]
HL.clear()
for w in ['собі.', 'вечір.', 'тиші.', 'сил.', 'своє.', 'добрі.', 'сказане', 'Щодня.']: HL[w] = AMBER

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
        im = Image.open(FR + f'{k:02d}.jpg').convert('RGB'); w, h = im.size; sc = 1530 / w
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
    subs(im, t); question(im, t, 36.9, ['Кому ти найчастіше', 'кажеш «так»', 'замість «ні»?'])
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
def rustle(l=0.7):
    k = np.arange(int(l * SR)) / SR; return nrm(bp(nz(len(k)), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * k))) * np.sin(np.pi * k / l))
def wind(a, b):
    w = lp(bp(nz(N), 200, 1200), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * T)); return nrm(w) * win(a, b, 0.8, 0.8)
def sea(a, b):
    w = lp(nz(N), 700) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * T) ** 2); return nrm(w) * win(a, b, 0.9, 0.9)
def pour(a, b):
    w = bp(nz(N), 500, 3200) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 6.3 * T) * np.sin(2 * np.pi * 4.1 * T))); return nrm(w) * win(a, b, .15, .3)
FX += pour(0.1, 2.5) * db(-35); add(tick(), 2.9, -32); add(tick(), 2.98, -36)
FX += pour(6.2, 13.4) * db(-50)
add(rustle(.5), 9.0, -38); add(ring(1.0), 11.0, -38); add(ring(.8), 12.3, -41)
add(rustle(.9), 17.0, -36); add(thump(1.0, 60, 40), 19.1, -36)
k = np.arange(int(.9 * SR)) / SR; add(nrm(np.sin(2*np.pi*(190+60*np.sin(2*np.pi*3*k))*k) * np.sin(np.pi*k/.9) ** 2 * bp(nz(len(k)), 100, 900)), 24.0, -36)
add(thump(1.3, 52, 32), 27.5, -30)
for j in range(5):
    k = np.arange(int(.12 * SR)) / SR; add(np.sin(2*np.pi*(900+500*np.exp(-k*40))*k) * np.exp(-k*45), 29.8 + j * .78, -31)
add(tick(), 36.4, -34); FX += pour(36.6, 39.2) * db(-40)
v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (0, 4, 7.5, 9.8, 11.4, 12.8, 14.2, 15.8, 17.5, 19.8, 22.5, 25, 28, 30.5, 32.4, 34.5, 38.5)]
        s = Image.new("RGB", (len(ims) * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t51.jpg', quality=85)
    else:
        enc('s51', frame, int(DUR * 30), Q + '/H.wav')
