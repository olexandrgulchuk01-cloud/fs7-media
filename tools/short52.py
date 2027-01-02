import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shortlib import *
from PIL import ImageFilter
from scipy.signal import butter, sosfilt

FR = os.environ['FRAMES'].rstrip('/') + '/'
VO = os.environ['VOICE']
DUR = 38.3
SC = [(1, 0, 2.55, 1.02, 1.1, 0.5, 0.5, 0.5, 0.52, ''), (1, 2.55, 5.3, 1.9, 2.15, 0.48, 0.6, 0.48, 0.58, ''), (2, 5.3, 7.1, 1.02, 1.1, 0.5, 0.5, 0.55, 0.48, 'dust'), (2, 7.1, 8.7, 1.8, 1.95, 0.72, 0.4, 0.72, 0.4, 'dust'), (3, 8.7, 11.0, 1.02, 1.12, 0.5, 0.5, 0.55, 0.5, ''), (4, 11.0, 12.9, 1.03, 1.12, 0.5, 0.5, 0.5, 0.55, 'candle'), (4, 12.9, 14.55, 1.8, 2.0, 0.5, 0.68, 0.52, 0.7, 'candle'), (5, 14.55, 17.3, 1.02, 1.1, 0.5, 0.5, 0.52, 0.5, 'dust'), (5, 17.3, 19.5, 1.8, 2.1, 0.55, 0.38, 0.52, 0.36, 'dust'), (6, 19.5, 22.75, 1.02, 1.14, 0.5, 0.5, 0.5, 0.56, 'snow'), (6, 22.75, 24.5, 2.0, 2.3, 0.53, 0.75, 0.53, 0.75, 'snow'), (7, 24.5, 26.1, 1.02, 1.1, 0.5, 0.5, 0.5, 0.48, 'candle'), (7, 26.1, 28.0, 1.7, 1.95, 0.5, 0.55, 0.52, 0.6, 'candle'), (8, 28.0, 29.1, 1.02, 1.12, 0.55, 0.5, 0.6, 0.48, ''), (9, 29.1, 30.65, 1.04, 1.3, 0.5, 0.5, 0.55, 0.6, 'snow'), (10, 30.65, 34.55, 1.02, 1.1, 0.5, 0.5, 0.48, 0.5, 'dust'), (1, 34.55, 38.3, 1.12, 1.02, 0.5, 0.53, 0.5, 0.5, '')]
XF = 0.5
SUBS[:] = [('Люди шкодують, коли йдуть.', -0.4, 2.3), ('І шкодують, коли залишаються.', 2.35, 5.3), ('Лишаємося в місті,', 5.7, 7.15), ('бо тут усе знайоме, —', 7.15, 8.75), ('і заздримо тим, хто поїхав.', 8.85, 11.05), ('Їдемо —', 11.3, 12.25), ('і ночами гортаємо старі фото.', 12.3, 14.5), ('Тримаємося за роботу,', 14.85, 16.15), ('якої не любимо,', 16.15, 17.4), ('бо страшно почати з нуля.', 17.4, 19.5), ('Ми думаємо,', 19.95, 20.85), ('що є вибір без жалю.', 20.85, 22.8), ('Але його немає.', 23.1, 24.5), ('Є лише жаль,', 24.75, 25.95), ('який ми обрали самі.', 25.95, 27.9), ('Піти.', 28.35, 29.15), ('Лишитися.', 29.2, 30.65), ('Чесно.', 30.75, 31.9), ('Бо шкодувати ми будемо', 32.1, 33.65), ('однаково —', 33.65, 34.7), ('питання лише, про що.', 34.75, 37.2)]
HL.clear()
for w in ['йдуть.', 'залишаються.', 'знайоме,', 'поїхав.', 'фото.', 'нуля.', 'жалю.', 'самі.', 'Чесно.', 'що.']: HL[w] = AMBER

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
    subs(im, t); question(im, t, 34.95, ['Піти чи лишитися?', 'Що обрав би ти?'])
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
def steam(a, b):
    w = bp(nz(N), 900, 6000) * (.45 + .55 * np.maximum(0, np.sin(2 * np.pi * 1.5 * T)) ** 2); return nrm(w) * win(a, b, .3, .6)
FX += steam(0.1, 5.0) * db(-38); FX += wind(7.0, 8.8) * db(-44); FX += sea(8.8, 11.0) * db(-34)
k = np.arange(int(1.6 * SR)) / SR; horn = nrm(sum(np.sin(2*np.pi*f*k) for f in (110, 138.6, 165)) * np.minimum(1, k/.15) * np.minimum(1, (1.6-k)/.4))
add(horn, 9.0, -36)
add(rustle(.4), 13.0, -35); add(rustle(.35), 13.7, -37); add(rustle(.6), 15.0, -38)
FX += wind(19.5, 24.6) * db(-35)
add(tick(), 24.9, -30); add(tick(), 25.3, -33); add(thump(1.2, 52, 34), 26.9, -32)
FX += wind(28.0, 30.8) * db(-34); add(thump(1.2, 50, 32), 28.3, -31); add(thump(1.2, 48, 32), 29.3, -32)
FX += steam(34.5, 37.5) * db(-40)
v = load_voice(VO, DUR)
mus = music(DUR)
env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)
L = mus * db(-21) + FX + v * 0.95
mix = np.stack([L, L], 1); mix *= np.interp(T, [0, DUR - 0.3, DUR], [1, 1, 0])[:, None]
write_wav(Q + '/H_raw.wav', mix / max(1, np.abs(mix).max() / .97)); loud(Q + '/H_raw.wav', Q + '/H.wav')

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        ims = [Image.fromarray(frame(int(t * 30))) for t in (0, 3.5, 6.3, 8, 10, 12, 13.8, 16, 18.5, 21, 23.8, 25.3, 27, 28.6, 30, 32.5, 37)]
        s = Image.new("RGB", (len(ims) * 360, 640)); [s.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(ims)]; s.save(Q + '/t52.jpg', quality=85)
    else:
        enc('s52', frame, int(DUR * 30), Q + '/H.wav')
