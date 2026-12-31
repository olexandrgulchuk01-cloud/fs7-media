import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image
import wave

Q = os.environ.get('WORK', '/home/claude/work'); os.makedirs(Q, exist_ok=True); S = Q + '/src/'
P = {'platform': 'Old_man_on_railway_platform_ac9b5f86_2K.jpg', 'kitchen': 'Elderly_man_sitting_alone_waiting_9560a63c_2K.jpg',
     'phone': 'Rotary_telephone_on_table_99d53deb_2K.jpg', 'woman': 'Man_looking_at_family_photo_d1a87888_2K.jpg',
     'r_man': 'Man_looking_at_photo_b575bdd8_2K.jpg', 'r_woman': 'Elderly_woman_holding_photo_c04fdc6d_2K.jpg',
     'sage': 'Sage_standing_in_shadow_d89454cd_2K.jpg'}
_c = {}
def img(k):
    if k not in _c:
        im = Image.open(S + P[k]).convert('RGB'); w, h = im.size; sc = 1229 / w
        _c[k] = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    return _c[k]

def enc(name, frames_fn, n, audio=None):
    tmp = f'{Q}/{name}.tmp.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-']
    if audio: cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frames_fn(i).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, f'{Q}/{name}.mp4')

# ---------- music: slow piano, A minor ----------
SR = 48000
def piano(f, l):
    k = np.arange(int(l * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * h * k * (1 + 0.0004 * h)) * np.exp(-k * (0.9 + 0.5 * h)) for h, a in ((1, 1), (2, .45), (3, .18), (4, .08), (5, .04)))
    return s * np.minimum(1, k / 0.004)
def reverb(x):
    rng = np.random.default_rng(3); n = int(2.8 * SR); k = np.arange(n) / SR
    ir = rng.normal(0, 1, n) * np.exp(-k * 2.2); ir[0] = 0
    y = np.convolve(x, ir[::4].repeat(4)[:n] * 0.012, mode='full')[:len(x)] if False else np.real(np.fft.ifft(np.fft.fft(x, len(x) + n) * np.fft.fft(ir * 0.02, len(x) + n)))[:len(x)]
    return x * 0.75 + y
def music(dur, seed=0):
    N = int(dur * SR); x = np.zeros(N)
    A = 220.0; st = lambda s: A * 2 ** (s / 12)
    prog = [(-12, [0, 3, 7, 12]), (-16, [0, 4, 7, 12]), (-9, [0, 4, 7, 12]), (-14, [0, 4, 7, 11])]  # Am F C G(ish)
    bar = 3.0; t0 = 0.0; b = 0
    while t0 < dur:
        root, ch = prog[b % 4]
        for j, iv in enumerate([0, 7, 12, 15][:4]):
            pass
        notes = [root - 12, root, root + ch[1], root + ch[2]]
        for j, s in enumerate(notes):
            at = t0 + j * 0.55; i = int(at * SR)
            if i < N:
                y = piano(st(s), 3.2) * (0.9 if j == 0 else 0.5); x[i:i + len(y)] += y[:N - i]
        mel = [ch[3] + root + 12, ch[2] + root + 12][b % 2]
        i = int((t0 + 1.8) * SR)
        if i < N: y = piano(st(mel), 3.0) * 0.35; x[i:i + len(y)] += y[:N - i]
        t0 += bar; b += 1
    x = reverb(x); x /= np.max(np.abs(x)) + 1e-9
    t = np.arange(N) / SR
    x *= np.interp(t, [0, 0.4, dur - 1.2, dur], [0, 1, 1, 0])
    return x

def write_wav(path, st):
    st = np.clip(st, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

def loud(src, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', dst], check=True)

def load_voice(path, dur):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32); out = np.zeros(int(dur * SR)); out[:min(len(v), len(out))] = v[:len(out)]; return out

def mix(dur, voice=None, mus_db=-16, name='a'):
    m = music(dur)
    if voice is not None:
        from scipy.signal import butter, sosfilt
        env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(voice)); env /= env.max() + 1e-9
        m *= 1 - 0.4 * np.clip(env * 4, 0, 1)
        L = m * 10 ** (mus_db / 20) + voice * 0.9
    else:
        L = m * 0.8
    write_wav(f'{Q}/{name}_raw.wav', np.stack([L, L], 1)); loud(f'{Q}/{name}_raw.wav', f'{Q}/{name}.wav')
    return f'{Q}/{name}.wav'

# ---------- text ----------
f_q = font(F_LORA, 66, 'Medium')
def stack(lines, gap=-42):
    sp = [text_sprite(l.split(), f_q, [AMBER if w == 'фотографії.' else WHITE for w in l.split()], max_w=1000) for l in lines]
    h = sum(x.height for x in sp) + gap * (len(sp) - 1); w = max(x.width for x in sp)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for x in sp: out.alpha_composite(x, ((w - x.width) // 2, y)); y += x.height + gap
    return out
def quote_sprite():
    return stack(['Ми завжди думаємо,', 'що ще встигнемо', 'сказати головне.']), stack(['А потім говоримо це', 'фотографії.'])
f_sub = font(F_SUB, 80)
SUBS = [('Ми завжди думаємо,', 0.2, 1.55), ('що ще встигнемо', 1.55, 2.75), ('сказати головне.', 2.75, 4.9),
        ('А потім говоримо це', 5.15, 6.55), ('фотографії.', 6.55, 8.6)]
HL = {'головне.': AMBER, 'фотографії.': AMBER}
_ss = {}
def subs(fr, t):
    for txt, a, b in SUBS:
        if a <= t < b:
            if txt not in _ss:
                ws = txt.split(); _ss[txt] = text_sprite(ws, f_sub, [HL.get(w, WHITE) for w in ws])
            al = min(1, (t - a) / 0.12, (b - t) / 0.12)
            paste_center(fr, _ss[txt], W / 2, 1270, alpha=al)
    return fr

# ---------- scenes ----------
def paint_seq(seq, t, dur, xf=0.9):
    """seq: list of (key, t0, t1, z0, z1, cx, cy). Returns PIL RGB with crossfades."""
    layers = []
    for k, a, b, z0, z1, cx, cy in seq:
        if a - xf <= t <= b + xf:
            p = (t - a) / (b - a)
            fr = kb_frame(img(k), z0 + (z1 - z0) * p, cx, cy)
            w = np.clip(min((t - (a - xf / 2)) / xf, ((b + xf / 2) - t) / xf), 0, 1)
            layers.append((fr, w))
    if not layers: return Image.new('RGB', (W, H))
    out = np.zeros((H, W, 3), np.float32); tw = 0
    for fr, w in layers: out += np.asarray(fr, np.float32) * w; tw += w
    return Image.fromarray(np.clip(out / max(tw, 1e-6), 0, 255).astype(np.uint8))

def sage_overlay(base, t, t0, t1, peak, cx, cy, h):
    a = np.interp(t, [t0, t0 + 1.0, t1 - 1.0, t1], [0, peak, peak, 0])
    if a <= 0.002: return base
    s = img('sage'); sc = h / s.height; sp = s.resize((int(s.width * sc), int(s.height * sc)), Image.BICUBIC)
    sp = np.asarray(sp, np.float32) / 255.0
    lum = sp.mean(2, keepdims=True); m = np.clip((lum - 0.035) / 0.08, 0, 1)
    b = np.asarray(base, np.float32) / 255.0
    x0, y0 = int(cx - sp.shape[1] / 2), int(cy - sp.shape[0] / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + sp.shape[1]), min(H, y0 + sp.shape[0])
    reg = b[ys:ye, xs:xe]; spr = sp[ys - y0:ye - y0, xs - x0:xe - x0]; mm = m[ys - y0:ye - y0, xs - x0:xe - x0] * a
    reg[:] = reg * (1 - mm) + np.clip(spr * 2.2 + 0.04, 0, 1) * mm
    return Image.fromarray(np.clip(b * 255, 0, 255).astype(np.uint8))

def make_paint(name, sage=False):
    dur = 13.0; n = int(dur * 30)
    seq = [('platform', 0.0, 3.6, 1.02, 1.08, .5, .52), ('kitchen', 3.6, 6.8, 1.08, 1.02, .5, .5),
           ('phone', 6.8, 9.8, 1.03, 1.09, .5, .5), ('woman', 9.8, 12.6, 1.08, 1.03, .5, .5), ('platform', 12.6, 16.0, 1.02, 1.08, .5, .52)]
    qa, qb = quote_sprite()
    def fr(i):
        t = i / 30; im = paint_seq(seq, t, dur)
        if sage:
            im = sage_overlay(im, t, 4.3, 6.9, 0.32, 640, 1250, 540)
            im = sage_overlay(im, t, 10.5, 12.6, 0.17, 150, 1120, 720)
        im = im.convert('RGBA')
        paste_center(im, qa, W / 2, 560); paste_center(im, qb, W / 2, 560 + qa.height / 2 + qb.height / 2 + 6)
        return finish(np.asarray(im.convert('RGB')), i, grain=0.8)
    enc(name, fr, n, mix(dur, name=name))

def make_real(name):
    dur = 8.6; n = int(dur * 30)
    seq = [('r_man', 0.0, 4.6, 1.0, 1.10, .5, .45), ('r_woman', 4.6, 9.5, 1.10, 1.02, .52, .48)]
    v = load_voice(Q + '/v_short.mp3', dur)
    def fr(i):
        t = i / 30; im = paint_seq(seq, t, dur, xf=0.5).convert('RGBA')
        subs(im, t)
        return finish(np.asarray(im.convert('RGB')), i, grain=1.0)
    enc(name, fr, n, mix(dur, v, -20, name=name))

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'paint': make_paint('A_kartyny')
    if what == 'sage': make_paint('E_kartyny_mudrets', sage=True)
    if what == 'real': make_real('D_realni_kadry')
