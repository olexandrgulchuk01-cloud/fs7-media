#!/Users/oleksandr/FS7-machine/venv/bin/python
"""Автоматичний монтаж короткого ролика FS7.

Використання:
    render_short.py <папка ролика> [--out DIR] [--name NAME] [--force] [--dry]

Бере:  кадри/01..NN.jpg, звук/озвучка.mp3, сценарій/текст.txt
Дає:   <out>/<name>.mp4 (1080x1920, 30 fps, crf 22) + <out>/<name>.jpg (обкладинка-гачок)
За замовчуванням out = <папка ролика>/відео, name = назва папки; існуючий файл НЕ перезаписується без --force.

Розмітка тексту (необов'язково): *слово* у текст.txt — слово жовтим. Без зірочок жовтим іде
останнє слово останнього речення кожного рядка.
"""
import os, sys, re, json, argparse, subprocess, wave, difflib, glob, time
HOME = os.path.expanduser('~/FS7-machine')
os.environ['PATH'] = HOME + '/bin:' + os.environ.get('PATH', '')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.signal import butter, sosfilt
from fs7common import *

FFMPEG = HOME + '/bin/ffmpeg'
SR = 48000
TAIL = 1.6          # секунд після кінця озвучки
XF = 0.45           # кросфейд
SUB_Y = 1270
f_sub = font(F_SUB, 80)


# ------------------------------------------------------------------ текст
def parse_script(path):
    """-> tokens [(слово_з_пунктуацією, highlight_bool, line_idx)]"""
    toks = []
    for li, line in enumerate(open(path, encoding='utf-8').read().splitlines()):
        line = line.strip()
        if not line:
            continue
        for w in line.split():
            hl = '*' in w
            toks.append((w.replace('*', ''), hl, li))
    return toks


def norm(w):
    return re.sub(r'[\W_]+', '', w.lower())


END_P = re.compile(r'[.?!…]["»”]*$')
SOFT_P = re.compile(r'[:,;—–-]["»”]*$')


def auto_highlight(toks):
    if any(h for _, h, _ in toks):
        return [h for _, h, _ in toks]
    hl = [False] * len(toks)
    for i, (w, _, li) in enumerate(toks):
        last_of_line = i == len(toks) - 1 or toks[i + 1][2] != li
        if last_of_line and len(norm(w)) >= 4:
            hl[i] = True
    return hl


def make_chunks(toks, maxc=26):
    """Субтитрові фрази: [(i0, i1)] — індекси токенів, i1 не включно."""
    chunks, cur = [], []
    for i, (w, _, _) in enumerate(toks):
        if w in ('—', '–', '-') and cur:   # самотнє тире липне до попереднього
            cur.append(i); continue
        if cur:
            cur_len = sum(len(toks[j][0]) + 1 for j in cur)
            if cur_len + len(w) > maxc + 3:
                carry = []
                while len(cur) > 1 and len(norm(toks[cur[-1]][0])) <= 3:   # прийменник не лишаємо в кінці рядка
                    carry.insert(0, cur.pop())
                chunks.append(cur); cur = carry
        cur.append(i)
        if END_P.search(w) or SOFT_P.search(w):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    # дуже короткий хвіст без розділового знака приклеюємо до попереднього
    out = []
    for c in chunks:
        if out and len(c) == 1 and len(toks[c[0]][0]) <= 3 and not (END_P.search(toks[out[-1][-1]][0])):
            out[-1] += c
        else:
            out.append(c)
    return [(c[0], c[-1] + 1) for c in out]


# ------------------------------------------------------------------ звук / таймінг
def load_voice(path):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def whisper_words(mp3, cache, script_text):
    if os.path.exists(cache):
        return json.load(open(cache))
    from faster_whisper import WhisperModel
    last = None
    for m in ('large-v3-turbo', 'small'):
        try:
            model = WhisperModel(m, device='cpu', compute_type='int8', local_files_only=True)
            segs, _ = model.transcribe(mp3, language='uk', word_timestamps=True, vad_filter=False,
                                       initial_prompt=script_text[:400], condition_on_previous_text=False)
            words = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
            json.dump(words, open(cache, 'w'), ensure_ascii=False)
            return words
        except Exception as e:  # noqa
            last = e
    raise RuntimeError(f'whisper не спрацював: {last}')


def silence_fallback(voice, toks):
    """Запасний шлях: рівномірно по символах у межах озвученого відрізка."""
    env = np.abs(voice)
    idx = np.where(env > 0.02 * env.max())[0]
    a, b = idx[0] / SR, idx[-1] / SR
    tot = sum(len(norm(w)) + 1 for w, _, _ in toks)
    t, res = a, []
    for w, _, _ in toks:
        d = (len(norm(w)) + 1) / tot * (b - a)
        res.append((t, t + d)); t += d
    return res


def align(toks, words, voice_dur):
    """Час початку/кінця кожного слова сценарію за словами whisper."""
    sn = [norm(w) for w, _, _ in toks]
    wn = [norm(w) for w, _, _ in words]
    sm = difflib.SequenceMatcher(None, sn, wn, autojunk=False)
    T = [None] * len(toks)
    for tag, i0, i1, j0, j1 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                T[i0 + k] = (words[j0 + k][1], words[j0 + k][2])
    matched = sum(t is not None for t in T)
    # інтерполяція прогалин
    i = 0
    n = len(T)
    while i < n:
        if T[i] is None:
            j = i
            while j < n and T[j] is None:
                j += 1
            a = T[i - 1][1] if i > 0 else 0.0
            b = T[j][0] if j < n else voice_dur
            tot = sum(len(sn[k]) + 1 for k in range(i, j))
            t = a
            for k in range(i, j):
                d = (len(sn[k]) + 1) / tot * max(b - a, 0.05 * (j - i))
                T[k] = (t, t + d); t += d
            i = j
        else:
            i += 1
    # монотонність
    prev = 0.0
    for k in range(n):
        s, e = T[k]
        s = max(s, prev); e = max(e, s + 0.05); T[k] = (s, e); prev = e
    return T, matched / max(1, n)


# ------------------------------------------------------------------ розкладка кадрів по фразах
def plan_scenes(chunks, ctimes, toks, nframes, dur):
    """Повертає межі сцен [t0, t1, ...] довжини nframes+1; різ тільки між фразами."""
    m = len(chunks)
    cut = [0.0]  # cut[j] — момент різу перед фразою j (j>=1)
    for j in range(1, m):
        cut.append((ctimes[j - 1][1] + ctimes[j][0]) / 2)
    cut.append(dur)
    if m <= nframes:
        print(f'  ! фраз ({m}) не більше за кадрів ({nframes}) — рівномірний поділ за часом')
        return [dur * k / nframes for k in range(nframes + 1)]
    ideal = dur / nframes

    def bonus(j):  # якість різу перед фразою j
        last = toks[chunks[j - 1][1] - 1][0]
        if re.search(r'…["»”]*$', last): return 0.1                      # посеред думки
        if END_P.search(last): return -0.35
        if re.search(r'[:—–]["»”]*$', last): return 0.3                  # двокрапка/тире: далі продовження
        if SOFT_P.search(last): return 0.0
        return 0.25

    INF = 1e18
    best = [[INF] * (m + 1) for _ in range(nframes + 1)]
    arg = [[-1] * (m + 1) for _ in range(nframes + 1)]
    best[0][0] = 0.0
    for k in range(1, nframes + 1):
        for j in range(k, m + 1):          # сцена k закінчується перед фразою j
            for i in range(k - 1, j):
                if best[k - 1][i] >= INF: continue
                d = cut[j] - cut[i]
                c = ((d - ideal) / ideal) ** 2 + (3.0 if d < 1.8 else 0.0)
                if k < nframes: c += bonus(j)
                v = best[k - 1][i] + c
                if v < best[k][j]: best[k][j] = v; arg[k][j] = i
    bounds, j = [m], m
    for k in range(nframes, 0, -1):
        j = arg[k][j]; bounds.append(j)
    bounds.reverse()
    return [cut[b] for b in bounds]


# ------------------------------------------------------------------ картинка
def load_frames(files):
    ims = []
    for f in files:
        im = Image.open(f).convert('RGB'); w, h = im.size; sc = 1300 / w
        if h * sc < 1750: sc = 1750 / h
        ims.append(im.resize((int(w * sc), int(h * sc)), Image.LANCZOS))
    return ims


def pick_fx(im, idx):
    a = np.asarray(im.resize((64, 64)), np.float32) / 255
    lum = a.mean(); warm = a[..., 0].mean() - a[..., 2].mean()
    if lum < 0.40 and warm > 0.02: return 'candle' if idx % 2 == 0 else 'dust'
    if idx % 3 == 2: return 'dust'
    return ''


def kb_params(idx):
    zin = idx % 2 == 1
    z0, z1 = (1.02, 1.09) if zin else (1.10, 1.02)
    dy = [0.0, 0.05, -0.04, 0.03, -0.02][idx % 5]
    return z0, z1, .5, .5 + dy * 0.5, .5, .5 + dy


rng = np.random.default_rng(5)
def particles(n):
    return [[rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.4, 1.0), rng.uniform(0, 6.28)] for _ in range(n)]
PART = {'dust': particles(70)}


def draw_fx(fr, kind, t):
    d = ImageDraw.Draw(fr, 'RGBA')
    if kind == 'dust':
        for x, y, s, ph in PART['dust']:
            xx = (x + 14 * np.sin(t * .4 + ph) + t * 6 * s) % W; yy = (y - t * 10 * s + 8 * np.cos(t * .3 + ph)) % H
            r = 1.2 + 2.2 * s; al = int(120 * s * (0.6 + 0.4 * np.sin(t * 1.3 + ph)))
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 225, 170, max(0, al)))
    return fr


class Reel:
    def __init__(self, ims, bounds, phrases, dur):
        self.ims, self.bounds, self.phr, self.dur = ims, bounds, phrases, dur
        self.fx = [pick_fx(im, i) for i, im in enumerate(ims)]
        self.kb = [kb_params(i) for i in range(len(ims))]
        self.spr = {}

    def scene_frame(self, k, t):
        a, b = self.bounds[k], self.bounds[k + 1]
        z0, z1, cx0, cy0, cx1, cy1 = self.kb[k]
        p = np.clip((t - a) / max(b - a, 1e-3), 0, 1); e = p * p * (3 - 2 * p) * 0.5 + p * 0.5
        fr = kb_frame(self.ims[k], z0 + (z1 - z0) * e, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e)
        rf = (t - a) / 0.7
        if rf < 1 and k > 0: fr = fr.filter(ImageFilter.GaussianBlur(float(7 * (1 - max(rf, 0)) ** 2)))
        if self.fx[k] == 'candle':
            fl = 1 + 0.035 * np.sin(t * 9.1) * np.sin(t * 3.7 + 1) + 0.02 * np.sin(t * 17.3)
            fr = Image.fromarray(np.clip(np.asarray(fr, np.float32) * fl, 0, 255).astype(np.uint8))
        if self.fx[k] == 'dust':
            fr = draw_fx(fr.convert('RGBA'), 'dust', t).convert('RGB')
        return fr

    def subs(self, im, t):
        for ci, (txt, cols, a, b) in enumerate(self.phr):
            if a <= t < b:
                if ci not in self.spr:
                    self.spr[ci] = text_sprite(txt.split(), f_sub, cols)
                al = min(1, (t - a) / 0.12, (b - t) / 0.12)
                paste_center(im, self.spr[ci], W / 2, SUB_Y, alpha=al)
        return im

    def frame(self, i, with_subs=True):
        t = i / FPS; layers = []; n = len(self.ims)
        for k in range(n):
            a, b = self.bounds[k], self.bounds[k + 1]
            if a - XF / 2 <= t <= b + XF / 2:
                w = np.clip(min((t - (a - XF / 2)) / XF, ((b + XF / 2) - t) / XF), 0, 1)
                if k == 0 and t < a + XF: w = 1.0
                layers.append((self.scene_frame(k, t), w))
        out = np.zeros((H, W, 3), np.float32); tw = 0
        for fr, w in layers: out += np.asarray(fr, np.float32) * w; tw += w
        out /= max(tw, 1e-6)
        out *= np.interp(t, [0, 0.15, self.dur], [0.0, 1, 1])
        im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
        if with_subs: self.subs(im, t)
        return finish(np.asarray(im.convert('RGB')), i, grain=1.0)

    def frame_bytes(self, i):
        return self.frame(i).tobytes()


REEL = None
def _work(i): return REEL.frame_bytes(i)


# ------------------------------------------------------------------ музика й звук
def piano(f, l):
    k = np.arange(int(l * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * h * k * (1 + 0.0004 * h)) * np.exp(-k * (0.9 + 0.5 * h)) for h, a in ((1, 1), (2, .45), (3, .18), (4, .08), (5, .04)))
    return s * np.minimum(1, k / 0.004)


def reverb(x):
    r = np.random.default_rng(3); n = int(2.8 * SR); k = np.arange(n) / SR
    ir = r.normal(0, 1, n) * np.exp(-k * 2.2); ir[0] = 0
    y = np.real(np.fft.ifft(np.fft.fft(x, len(x) + n) * np.fft.fft(ir * 0.02, len(x) + n)))[:len(x)]
    return x * 0.75 + y


def music(dur):
    N = int(dur * SR); x = np.zeros(N)
    A = 220.0; st = lambda s: A * 2 ** (s / 12)
    prog = [(-12, [0, 3, 7, 12]), (-16, [0, 4, 7, 12]), (-9, [0, 4, 7, 12]), (-14, [0, 4, 7, 11])]
    bar = 3.0; t0 = 0.0; b = 0
    while t0 < dur:
        root, ch = prog[b % 4]
        notes = [root - 12, root, root + ch[1], root + ch[2]]
        for j, s in enumerate(notes):
            i = int((t0 + j * 0.55) * SR)
            if i < N:
                y = piano(st(s), 3.2) * (0.9 if j == 0 else 0.5); x[i:i + len(y)] += y[:N - i]
        mel = [ch[3] + root + 12, ch[2] + root + 12][b % 2]
        i = int((t0 + 1.8) * SR)
        if i < N:
            y = piano(st(mel), 3.0) * 0.35; x[i:i + len(y)] += y[:N - i]
        t0 += bar; b += 1
    x = reverb(x); x /= np.max(np.abs(x)) + 1e-9
    t = np.arange(N) / SR
    return x * np.interp(t, [0, 0.4, dur - 1.2, dur], [0, 1, 1, 0])


def build_audio(voice, dur, bounds, wav_out, tmp_dir):
    N = int(dur * SR); T = np.arange(N) / SR
    rg = np.random.default_rng(11)
    db = lambda x: 10 ** (x / 20)
    nrm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
    lp = lambda x, f, o=2: sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x)
    bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x)
    FX = np.zeros(N)
    FX += nrm(lp(rg.normal(0, 1, N), 400)) * db(-44)                       # room tone
    rustle = nrm(bp(rg.normal(0, 1, int(.7 * SR)), 2000, 8000)) * np.hanning(int(.7 * SR))
    for k in range(2, len(bounds) - 1, 4):                                 # тихий шелест на деяких різах
        i = int((bounds[k] - 0.2) * SR)
        if i + len(rustle) < N: FX[i:i + len(rustle)] += rustle * db(-41)
    v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
    mus = music(dur)
    env = sosfilt(butter(1, 6, fs=SR, output='sos'), np.abs(v)); env /= env.max() + 1e-9
    mus *= 1 - 0.35 * np.clip(env * 4, 0, 1)                               # дакінг під голос
    d0, d1 = bounds[-1 - max(2, len(bounds) // 4)], bounds[-2]            # тиха кульмінація: музика майже зникає
    mus *= np.interp(T, [0, d0, d0 + .6, d1 - .6, d1, dur], [1, 1, 0.15, 0.15, 0.45, 0.45])
    L = mus * db(-21) + FX + v * 0.95
    mixd = np.stack([L, L], 1); mixd *= np.interp(T, [0, dur - 0.3, dur], [1, 1, 0])[:, None]
    mixd /= max(1, np.abs(mixd).max() / .97)
    raw = os.path.join(tmp_dir, 'raw.wav')
    with wave.open(raw, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mixd, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', wav_out], check=True)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--out'); ap.add_argument('--name')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--dry', action='store_true', help='лише таймінг і план, без рендеру')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()
    folder = os.path.abspath(a.folder)
    name = a.name or re.sub(r'\s+', ' ', os.path.basename(folder)).strip()
    out = os.path.abspath(a.out or os.path.join(folder, 'відео'))
    mp4, jpg = os.path.join(out, name + '.mp4'), os.path.join(out, name + '.jpg')
    if os.path.exists(mp4) and not a.force and not a.dry:
        sys.exit(f'Файл уже є: {mp4}\nЗапусти з --force або вкажи --out.')
    frames = sorted(glob.glob(os.path.join(folder, 'кадри', '[0-9][0-9].jpg')))
    mp3 = os.path.join(folder, 'звук', 'озвучка.mp3')
    txt = os.path.join(folder, 'сценарій', 'текст.txt')
    for p in [mp3, txt]:
        if not os.path.exists(p): sys.exit(f'Немає {p}')
    if not frames: sys.exit('Немає кадрів кадри/NN.jpg')
    tmp = os.path.join(HOME, 'tmp', re.sub(r'\W+', '_', name)); os.makedirs(tmp, exist_ok=True)
    t_start = time.time()

    toks = parse_script(txt)
    hl = auto_highlight(toks)
    voice = load_voice(mp3); vdur = len(voice) / SR
    dur = round(vdur + TAIL, 2)
    print(f'[{name}] слів {len(toks)}, кадрів {len(frames)}, озвучка {vdur:.2f} с, ролик {dur:.2f} с')

    try:
        words = whisper_words(mp3, os.path.join(tmp, 'words.json'), ' '.join(w for w, _, _ in toks))
        T, ratio = align(toks, words, vdur)
        print(f'  таймінг: whisper, збіг слів {ratio:.0%}')
        if ratio < 0.5: raise RuntimeError('низький збіг')
    except Exception as e:
        print(f'  ! whisper недоступний/неточний ({e}) — запасний таймінг за паузами')
        sf = silence_fallback(voice, toks); T = sf

    chunks = make_chunks(toks)
    ctimes = [(T[i0][0], T[i1 - 1][1]) for i0, i1 in chunks]
    phrases = []
    for ci, (i0, i1) in enumerate(chunks):
        s, e = ctimes[ci]
        nxt = ctimes[ci + 1][0] if ci + 1 < len(chunks) else dur
        a_ = max(0.05, s - 0.05)
        b_ = min(e + 0.35, nxt - 0.09) if ci + 1 < len(chunks) else min(e + 0.9, dur - 0.3)
        b_ = max(b_, a_ + 0.5)
        words_ = [toks[k][0] for k in range(i0, i1)]
        cols = [AMBER if hl[k] else WHITE for k in range(i0, i1)]
        phrases.append((' '.join(words_), cols, a_, b_))
    bounds = plan_scenes(chunks, ctimes, toks, len(frames), dur)
    print('  сцени:', ' '.join(f'{b:.1f}' for b in bounds))
    json.dump({'phrases': [(p[0], p[2], p[3]) for p in phrases], 'bounds': bounds}, open(os.path.join(tmp, 'plan.json'), 'w'), ensure_ascii=False, indent=1)
    if a.dry: return

    os.makedirs(out, exist_ok=True)
    ims = load_frames(frames)
    global REEL
    REEL = Reel(ims, bounds, phrases, dur)

    wav = os.path.join(tmp, 'mix.wav')
    build_audio(voice, dur, bounds, wav, tmp)
    print(f'  звук готовий ({time.time() - t_start:.0f} с)')

    # обкладинка: кадр, де вже видно гачок (перша фраза, що закінчується крапкою/питанням)
    hook = next((ci for ci, (i0, i1) in enumerate(chunks) if END_P.search(toks[i1 - 1][0])), 0)
    ht = (phrases[hook][2] + phrases[hook][3]) / 2
    Image.fromarray(REEL.frame(int(ht * FPS))).save(jpg, quality=92, subsampling=0)

    n = int(dur * FPS)
    tmpmp4 = mp4 + '.part.mp4'
    cmd = [FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-maxrate', '9M', '-bufsize', '18M',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', '-f', 'mp4', tmpmp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import multiprocessing as mpc
    ctx = mpc.get_context('fork')
    with ctx.Pool(a.workers) as pool:
        for k, b in enumerate(pool.imap(_work, range(n), chunksize=6)):
            p.stdin.write(b)
            if k % 150 == 0: print(f'  кадр {k}/{n}', flush=True)
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg впав')
    os.replace(tmpmp4, mp4)
    for f in ('mix.wav', 'raw.wav'):
        try: os.remove(os.path.join(tmp, f))
        except OSError: pass
    print(f'ГОТОВО: {mp4}  ({os.path.getsize(mp4) / 1e6:.1f} МБ, {time.time() - t_start:.0f} с)\n        {jpg}')


if __name__ == '__main__':
    main()
