import os, sys, subprocess, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from chat import Chat, DAY_H, TOP, BOTTOM, BUB_W, BUB_H, BG, PILL, f_pill, f_small, f_status, f_input, draw_ticks

R2 = os.environ.get('WORK','/home/claude/work')
OUT = R2 + '/scenes/'
os.makedirs(OUT, exist_ok=True)
os.makedirs(R2 + '/prev', exist_ok=True)

SEGS = [(0.00, 1.06), (1.40, 4.74), (5.62, 7.26), (7.83, 12.16), (12.84, 13.63), (14.36, 14.85), (15.32, 15.86),
        (16.40, 17.36), (17.82, 18.43), (18.97, 19.50), (20.01, 20.52), (20.92, 21.35), (21.92, 22.92),
        (23.52, 26.22), (26.64, 27.83), (28.17, 30.02), (30.89, 31.44), (31.98, 34.48), (35.00, 37.42),
        (37.75, 39.72), (40.28, 40.98), (41.47, 42.92), (43.54, 44.02), (44.57, 46.92), (47.47, 48.16),
        (48.44, 50.44), (51.35, 53.36), (53.70, 56.85), (57.45, 59.51), (60.02, 64.82), (65.57, 66.15),
        (66.43, 67.39), (67.73, 69.26), (69.89, 70.39), (70.84, 72.76), (73.26, 73.71), (74.05, 75.59),
        (76.20, 76.66), (76.97, 78.00), (78.76, 81.21), (81.71, 82.71), (83.11, 83.89), (84.51, 85.24),
        (85.81, 88.57), (89.11, 90.33), (91.03, 92.01), (92.52, 92.94), (93.62, 93.99), (94.31, 95.76),
        (96.57, 98.35), (99.44, 100.36), (100.89, 101.98), (102.53, 103.32), (103.61, 104.30)]
# (text, first seg, last seg, style)
SENT = [('Серія друга.', 0, 0, ''), ('Хтось прослухав його голосове о третій чотирнадцять.', 1, 1, ''),
        ('Ярема не спить до ранку.', 2, 2, ''), ('Дві сині галочки світяться в темряві, як сліди на свіжому снігу.', 3, 3, ''),
        ('Хтось пройшов.', 4, 4, ''), ('А кого — не видно.', 5, 6, ''),
        ('Він набирає:', 7, 7, ''), ('«Ти слухала?»', 8, 8, 'q'), ('Стирає.', 9, 9, ''), ('Набирає:', 10, 10, ''),
        ('«Доню».', 11, 11, 'q'), ('Стирає і це.', 12, 12, ''),
        ('За сто тридцять днів він навчився:', 13, 13, ''), ('одне зайве слово —', 14, 14, ''),
        ('і людина знову зачиняє двері.', 15, 15, ''), ('Двері.', 16, 16, ''),
        ('Він досі чує, як вони тоді грюкнули.', 17, 17, ''), ('Соломія стояла на порозі з валізою,', 18, 18, ''),
        ('а він сказав їй одне речення.', 19, 19, ''), ('Спокійно.', 20, 20, ''), ('Не підвищуючи голосу.', 21, 21, ''),
        ('Правду.', 22, 22, ''), ('Після такої правди не кричать.', 23, 23, ''),
        ('Після неї мовчать сто тридцять днів.', 24, 25, ''), ('О шостій Ярема встає,', 26, 26, ''),
        ('наливає воду в чайник і забуває його ввімкнути.', 27, 27, ''), ('Ноги самі ведуть у лівий кут.', 28, 28, ''),
        ('Уперше за тридцять років він підходить до маминого годинника впритул.', 29, 29, ''),
        ('На склі,', 30, 30, ''), ('біля цифри три,', 31, 31, ''), ('свіжий відбиток пальця.', 32, 32, ''),
        ('Не його.', 33, 33, ''), ('Хтось торкався цього скла.', 34, 34, ''), ('Хтось,', 35, 35, ''),
        ('хто мав ключ від майстерні.', 36, 36, ''), ('Ключів було тільки два.', 37, 38, ''),
        ('О сьомій телефон здригається на столі.', 39, 39, ''), ('Нове голосове.', 40, 40, ''),
        ('Від Соломії.', 41, 41, ''), ('Три секунди.', 42, 42, ''),
        ('Ярема довго тримає палець над кнопкою.', 43, 43, ''), ('Потім натискає.', 44, 44, ''),
        ('Жіночий голос.', 45, 45, ''), ('Чужий.', 46, 46, ''), ('Тихий,', 47, 47, ''),
        ('ніби поруч хтось спить.', 48, 48, ''), ('«Вона не може вам відповісти».', 49, 49, 'f')]
HL = {'сині': BLUE, 'правду': AMBER, 'правди': AMBER, 'сто': AMBER, 'тридцять': AMBER, 'днів': AMBER,
      'відбиток': AMBER, 'пальця': AMBER, 'два': AMBER, 'соломії': AMBER, 'чужий': AMBER, 'чотирнадцять': AMBER,
      'третій': AMBER}
GLUE = {'і', 'й', 'а', 'в', 'у', 'на', 'о', 'із', 'з', 'до', 'не', 'як', 'ніби', 'його', 'він', 'їй', 'хто',
        'цього', 'від', 'над', 'за', 'після', 'такої', 'дві'}
f_sub = font(F_SUB, 80)
f_quote = font(F_LORA_I, 78, 'SemiBold')
f_fem = font(F_LORA_I, 84, 'SemiBold')


def chunks_of(text):
    words = text.split()
    out, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        clen = len(' '.join(cur))
        nxt = words[k + 1] if k + 1 < len(words) else None
        bare = re.sub(r"[^\w']", '', w).lower()
        if nxt is None:
            out.append(cur); cur = []
        elif (len(cur) >= 3 or clen >= 15 or w[-1] in '.,:?!»—') and bare not in GLUE and nxt != '—':
            out.append(cur); cur = []
    return out


SUBS = []
for txt, a, b, st in SENT:
    s0, s1 = SEGS[a][0], SEGS[b][1]
    chs = chunks_of(txt) if (s1 - s0) > 1.0 else [txt.split()]
    wts = [len(' '.join(c)) + 3 for c in chs]
    t = s0
    for c, wg in zip(chs, wts):
        dur = (s1 - s0) * wg / sum(wts)
        cols = [HL.get(re.sub(r"[^\w']", '', w).lower(), (255, 238, 214) if st else WHITE) for w in c]
        fnt = f_fem if st == 'f' else (f_quote if st == 'q' else f_sub)
        SUBS.append([t - 0.04, t + dur, text_sprite(c, fnt, cols, max_w=900)])
        t += dur
for k in range(len(SUBS)):
    nxt = SUBS[k + 1][0] if k + 1 < len(SUBS) else 999
    SUBS[k][1] = min(SUBS[k][1] + 0.3, nxt)


def draw_subs(fr, t, y):
    for t0, t1, spr in SUBS:
        if t0 <= t < t1:
            p = (t - t0) / 0.12
            paste_center(fr, spr, W / 2, y, alpha=ease_out(p), scale=0.94 + 0.06 * ease_out(p))


def spaced(text, fnt, color, spacing=8):
    w = sum(fnt.getlength(ch) for ch in text) + spacing * (len(text) - 1)
    asc, desc = fnt.getmetrics()
    im = Image.new('RGBA', (int(w) + 40, asc + desc + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 20
    for ch in text:
        d.text((x, 20), ch, font=fnt, fill=color)
        x += fnt.getlength(ch) + spacing
    return im


SRC = {}


def src(k, night=False):
    if k not in SRC:
        p = R2 + f'/frames/{k}.jpg' if k.startswith('b') else os.environ.get('WORK','/home/claude/work')+f'/frames/{k}.jpg'
        SRC[k] = prep_source(p, night=night)
    return SRC[k]


def lerp(a, b, x):
    return a + (b - a) * x


def img_scene(k, z0, z1, c0, c1, jitter=0, night=False, dark=1.0, zfn=None, shake=None, mem=False):
    def f(t, t0, t1, i):
        x = (t - t0) / max(t1 - t0, 1e-3)
        z = zfn(t - t0) if zfn else lerp(z0, z1, x)
        cx, cy = lerp(c0[0], c1[0], x), lerp(c0[1], c1[1], x)
        jit = (0, 0)
        if jitter:
            jit = (jitter * (np.sin(t * 23.1) * .6 + np.sin(t * 37.7) * .4), jitter * (np.sin(t * 29.3 + 1) * .6 + np.sin(t * 41.9) * .4))
        if shake and shake[0] <= t < shake[1]:
            a = 9 * (1 - (t - shake[0]) / (shake[1] - shake[0]))
            jit = (a * np.sin(t * 140), a * np.cos(t * 170))
        im = kb_frame(src(k, night), z, cx, cy, jit)
        arr = np.asarray(im)
        if mem:  # flashback: desaturate, soft
            g = arr.astype(np.float32)
            l = g.mean(2, keepdims=True)
            g = l + (g - l) * 0.45
            g = g * 0.92 + 14
            arr = np.clip(g, 0, 255).astype(np.uint8)
        if dark != 1.0:
            arr = (arr.astype(np.float32) * dark).astype(np.uint8)
        return arr, True
    return f


CH = None


def chat():
    global CH
    if CH is None:
        CH = Chat()
    return CH


def header_status(fr, text, col):
    d = ImageDraw.Draw(fr)
    d.rectangle([236, 170, 1000, 222], fill=(16, 22, 28, 255))
    d.text((240, 176), text, font=f_status, fill=col + (255,))


def ring(fr, x, y, alpha, col=(255, 255, 255)):
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(o).ellipse([x - 58, y - 58, x + 58, y + 58], outline=col + (int(230 * alpha),), width=5)
    fr.alpha_composite(o)


TITLE = spaced('ТРИ ЧОТИРНАДЦЯТЬ', font(F_UI_SEMI, 38), (255, 255, 255, 225), 10)
SER2 = spaced('СЕРІЯ 2', font(F_UI_SEMI, 30), AMBER + (255,), 9)


def sc_recap(t, t0, t1, i):
    c = chat()
    tb = c.today_bottom
    zc = c.tick_screen_pos(tb, 0)
    fr = c.frame(tb, '03:14', online=1.0, blue_mix=1.0).convert('RGBA')
    ring(fr, zc[0] - 8, zc[1], 0.5 + 0.5 * np.sin(t * 5) ** 2, BLUE)
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(o).rounded_rectangle([200, 300, W - 200, 470], radius=30, fill=(0, 0, 0, 170))
    fr.alpha_composite(o)
    paste_center(fr, TITLE, W / 2, 350)
    paste_center(fr, SER2, W / 2, 420)
    return np.asarray(fr.convert('RGB')), False


TYPE_EVENTS = [  # (t, text)
    (16.9, ''), (17.05, 'Т'), (17.15, 'Ти'), (17.3, 'Ти '), (17.45, 'Ти с'), (17.55, 'Ти сл'), (17.68, 'Ти слу'),
    (17.8, 'Ти слух'), (17.92, 'Ти слуха'), (18.05, 'Ти слухал'), (18.18, 'Ти слухала'), (18.32, 'Ти слухала?'),
    (19.05, 'Ти слухала'), (19.12, 'Ти слухал'), (19.18, 'Ти слуха'), (19.24, 'Ти слух'), (19.3, 'Ти слу'),
    (19.36, 'Ти сл'), (19.42, 'Ти с'), (19.48, 'Ти '), (19.54, 'Ти'), (19.6, 'Т'), (19.66, ''),
    (20.75, 'Д'), (20.9, 'До'), (21.05, 'Дон'), (21.2, 'Доню'),
    (22.05, 'Дон'), (22.15, 'До'), (22.25, 'Д'), (22.35, '')]


def typed_at(t):
    s = ''
    for tt, tx in TYPE_EVENTS:
        if t >= tt:
            s = tx
    return s


def input_overlay(fr, text, t):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([40, BOTTOM + 34, 880, BOTTOM + 124], radius=45, fill=(30, 38, 46, 255))
    fi = font(F_UI_REG, 40)
    if text:
        d.text((90, BOTTOM + 56), text, font=fi, fill=(240, 240, 240, 255))
        cx = 90 + fi.getlength(text) + 4
    else:
        d.text((90, BOTTOM + 58), 'Повідомлення', font=f_input, fill=(110, 124, 136, 255))
        cx = 88
    if int(t * 2.2) % 2 == 0:
        d.rectangle([cx, BOTTOM + 58, cx + 3, BOTTOM + 104], fill=BLUE + (255,))
    if text:  # send button instead of mic
        mx, my = 975, BOTTOM + 79
        d.ellipse([mx - 50, my - 50, mx + 50, my + 50], fill=(46, 120, 160, 255))
        d.polygon([(mx - 18, my - 22), (mx + 24, my), (mx - 18, my + 22), (mx - 10, my)], fill=(255, 255, 255, 255))


def sc_typing(t, t0, t1, i):
    c = chat()
    fr = c.frame(c.today_bottom, '03:16', online=0.0, blue_mix=1.0).convert('RGBA')
    header_status(fr, 'була в мережі о 03:14', (130, 145, 158))
    input_overlay(fr, typed_at(t), t)
    return np.asarray(fr.convert('RGB')), False


def sc_history(t, t0, t1, i):
    c = chat()
    start = c.today_bottom - DAY_H
    span = 30 * DAY_H

    def pos(tt):
        return start - span * ease_io((tt - t0 - 0.1) / (t1 - t0 - 0.3))
    by = pos(t)
    v = pos(t + 1 / FPS) - by
    samples = [by + v * s for s in np.linspace(0, 1, 8)] if abs(v) > 25 else None
    fr = c.frame(by, '03:16', blur_samples=samples).convert('RGBA')
    header_status(fr, 'була в мережі о 03:14', (130, 145, 158))
    return np.asarray(fr.convert('RGB')), False


# morning canvas: night-labelled blue canvas + new day block with incoming bubble
_MORN = None


def morning():
    global _MORN
    if _MORN is None:
        c = chat()
        base = c.blue
        y0 = base.height - 40 + 0
        im = Image.new('RGB', (W, base.height + DAY_H), BG)
        im.paste(base, (0, 0))
        d = ImageDraw.Draw(im)
        lab = 'Сьогодні'
        tw = f_pill.getlength(lab)
        d.rounded_rectangle([W / 2 - tw / 2 - 26, y0, W / 2 + tw / 2 + 26, y0 + 54], radius=27, fill=PILL)
        d.text((W / 2 - tw / 2, y0 + 9), lab, font=f_pill, fill=(150, 166, 178))
        _MORN = (im, y0 + 82, y0 + 82 + BUB_H + 40)
    return _MORN


def incoming_bubble(fr, sy, prog=0.0, playing=False, scale=1.0):
    x, y = 40, sy
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([x, y, x + BUB_W, y + BUB_H], radius=36, fill=(36, 46, 56, 255))
    cx, cy = x + 66, y + 58
    d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=(83, 189, 235, 255))
    if playing:
        d.rectangle([cx - 13, cy - 16, cx - 5, cy + 16], fill=(20, 30, 40, 255))
        d.rectangle([cx + 5, cy - 16, cx + 13, cy + 16], fill=(20, 30, 40, 255))
    else:
        d.polygon([(cx - 11, cy - 17), (cx - 11, cy + 17), (cx + 18, cy)], fill=(20, 30, 40, 255))
    rng = np.random.default_rng(77)
    hs = np.clip(rng.gamma(2.0, 0.25, 38), 0.1, 1.0)
    hs[:3] *= 0.4
    hs[-6:] *= 0.3
    for k, hh in enumerate(hs):
        hp = 6 + hh * 46
        col = BLUE if k / 38 < prog else (120, 140, 155)
        d.rounded_rectangle([x + 124 + k * 11, cy - hp / 2, x + 129 + k * 11, cy + hp / 2], radius=3, fill=col + (255,))
    secs = 3 - int(prog * 3) if playing else 3
    d.text((x + 124, y + 92), f'0:0{max(secs, 0)}', font=f_small, fill=(150, 170, 185, 255))
    d.text((x + BUB_W - 110, y + 92), '07:00', font=f_small, fill=(150, 170, 185, 255))
    if not playing and prog < 1.0:  # unplayed dot sits right after the duration
        dx = x + 124 + f_small.getlength('0:03') + 12
        d.ellipse([dx, y + 104, dx + 12, y + 116], fill=BLUE + (255,))


def morning_frame(slide, prog=0.0, playing=False, zoom=1.0):
    c = chat()
    im, bub_y, mb = morning()
    vh = BOTTOM - TOP
    bottom = (c.today_bottom) + (mb - c.today_bottom) * slide
    top = int(round(bottom - vh))
    fr = Image.new('RGB', (W, H), BG)
    fr.paste(im.crop((0, top, W, top + vh)), (0, TOP))
    fr = fr.convert('RGBA')
    sy = TOP + bub_y - top
    if slide > 0:
        incoming_bubble(fr, sy, prog, playing)
    fr.alpha_composite(c.get_chrome('07:00', 1.0))
    if zoom > 1.001:
        zc = (W * 0.38, sy + BUB_H / 2)
        cw, ch = W / zoom, H / zoom
        x0 = min(max(zc[0] - cw / 2, 0), W - cw)
        y0 = min(max(zc[1] - ch / 2, 0), H - ch)
        fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    return fr


def sc_incoming(t, t0, t1, i):
    slide = ease_out((t - 81.75) / 0.45)
    fr = morning_frame(slide)
    if t > 83.1:
        im, bub_y, mb = morning()
        ring_y = TOP + bub_y - int(round(mb - (BOTTOM - TOP))) + BUB_H / 2
        ring(fr, 40 + 66, ring_y, 0.5 + 0.5 * np.sin((t - 83.1) * 5) ** 2, BLUE)
    return np.asarray(fr.convert('RGB')), False


def sc_female(t, t0, t1, i):
    prog = min(max((t - 96.57) / 1.85, 0), 1)
    z = 1.25 + 0.2 * ease_io((t - t0) / (t1 - t0))
    fr = morning_frame(1.0, prog, playing=prog < 1, zoom=z)
    a = np.asarray(fr.convert('RGB')).astype(np.float32) * 0.55
    return a.astype(np.uint8), False


CARD_Q = text_sprite(['Чий', 'це', 'голос?'], font(F_LORA, 128, 'Bold'), [WHITE] * 3, max_w=1000)
CARD_C = text_sprite('Напиши в коментарях'.split(), font(F_UI, 46), [(230, 230, 230)] * 3, max_w=900)
CARD_S3 = spaced('СЕРІЯ 3  ·  ЗАВТРА', font(F_UI_SEMI, 42), AMBER + (255,), 9)


def sc_card(t, t0, t1, i):
    fr = Image.new('RGBA', (W, H), (6, 7, 9, 255))
    p = ease_out((t - 99.4) / 0.4)
    paste_center(fr, CARD_Q, W / 2, 820 - 24 * (1 - p), alpha=p)
    paste_center(fr, CARD_C, W / 2, 990, alpha=0.9 * ease_out((t - 100.85) / 0.4))
    q = ease_out((t - 102.5) / 0.4)
    paste_center(fr, CARD_S3, W / 2, 1160, alpha=q)
    if q > 0:
        d = ImageDraw.Draw(fr)
        d.line([(W / 2 - 260 * q, 1230), (W / 2 + 260 * q, 1230)], fill=AMBER + (int(160 * q),), width=2)
    paste_center(fr, TITLE, W / 2, 300, alpha=0.55)
    return np.asarray(fr.convert('RGB')), True


def stamp(txt):
    return text_sprite([txt], font(F_THIN, 120), [WHITE])


ST06, ST07 = stamp('06:00'), stamp('07:00')
Y_SUB = 1270
SCENES = [
    ('HK', 0.00, 5.18, sc_recap, 720, 'subbox'),
    ('N1', 5.18, 7.55, img_scene('b01', 1.02, 1.10, (0.5, 0.45), (0.45, 0.40), night=True), Y_SUB, None),
    ('N2', 7.55, 10.0, img_scene('b02', 1.0, 1.08, (0.5, 0.5), (0.6, 0.45), night=True), Y_SUB, None),
    ('N3', 10.0, 14.0, img_scene('b03', 1.0, 1.12, (0.5, 0.6), (0.5, 0.68), night=True), Y_SUB, None),
    ('N4', 14.0, 16.13, img_scene('b01', 1.7, 1.62, (0.40, 0.30), (0.40, 0.31), night=True), Y_SUB, None),
    ('TY', 16.13, 23.22, sc_typing, 720, 'subbox'),
    ('N5', 23.22, 26.43, img_scene('nL', 1.05, 1.14, (0.5, 0.5), (0.55, 0.48), night=True), Y_SUB, None),
    ('N6', 26.43, 30.45, img_scene('b02', 1.35, 1.25, (0.62, 0.45), (0.6, 0.45), night=True), Y_SUB, None),
    ('D1', 30.45, 34.74, img_scene('b06', 1.0, 1.10, (0.5, 0.5), (0.47, 0.45), mem=True, shake=(33.7, 34.2)), Y_SUB, 'mem'),
    ('D2', 34.74, 37.58, img_scene('b04', 1.15, 1.30, (0.5, 0.5), (0.47, 0.45), mem=True), Y_SUB, 'mem'),
    ('D3', 37.58, 40.0, img_scene('b05', 1.05, 1.12, (0.5, 0.45), (0.5, 0.42), mem=True), Y_SUB, 'mem'),
    ('D4', 40.0, 43.23, img_scene('b05', 1.75, 1.95, (0.52, 0.27), (0.52, 0.27), mem=True), Y_SUB, 'mem'),
    ('D5', 43.23, 44.30, img_scene('b04', 2.3, 2.45, (0.47, 0.40), (0.47, 0.40), mem=True), Y_SUB, 'mem'),
    ('D6', 44.30, 47.20, img_scene('b05', 1.2, 1.02, (0.5, 0.42), (0.5, 0.5), mem=True), Y_SUB, 'mem'),
    ('HS', 47.20, 50.90, sc_history, 720, 'subbox'),
    ('M1', 50.90, 53.53, img_scene('b07', 1.0, 1.10, (0.5, 0.5), (0.5, 0.55)), Y_SUB, '06'),
    ('M2', 53.53, 57.15, img_scene('b08', 1.0, 1.10, (0.5, 0.5), (0.45, 0.45)), Y_SUB, None),
    ('M3', 57.15, 59.77, img_scene('08', 1.0, 1.12, (0.5, 0.5), (0.48, 0.45), night=True), Y_SUB, None),
    ('M4', 59.77, 65.20, img_scene('b09', 1.0, 1.14, (0.5, 0.5), (0.45, 0.42)), Y_SUB, None),
    ('M5', 65.20, 69.57, img_scene('b10', 1.05, 1.7, (0.55, 0.48), (0.68, 0.47)), Y_SUB, None),
    ('M6', 69.57, 73.00, img_scene('b09', 1.8, 1.7, (0.62, 0.36), (0.62, 0.37)), Y_SUB, None),
    ('M7', 73.00, 78.38, img_scene('b11', 1.0, 1.25, (0.5, 0.45), (0.56, 0.38)), Y_SUB, None),
    ('P1', 78.38, 81.46, img_scene('b12', 1.0, 1.08, (0.5, 0.55), (0.5, 0.58), shake=(78.8, 81.2)), Y_SUB, '07'),
    ('P2', 81.46, 85.53, sc_incoming, 720, 'subbox'),
    ('P3', 85.53, 90.68, img_scene('b13', 1.0, 1.10, (0.5, 0.5), (0.5, 0.55), jitter=1.5), Y_SUB, 'press'),
    ('P4', 90.68, 96.16, img_scene('b14', 1.0, 1.22, (0.5, 0.42), (0.52, 0.32)), Y_SUB, None),
    ('FV', 96.16, 98.90, sc_female, 1000, None),
    ('END', 98.90, 106.0, sc_card, None, 'fadeout'),
]


def render_frame(sc, t, i):
    name, t0, t1, fn, suby, extra = sc
    a, photo = fn(t, t0, t1, i)
    a = finish(a, i, grain=1.0 if photo else 0.55, vig=photo)
    fr = Image.fromarray(a).convert('RGBA')
    if extra == '06':
        paste_center(fr, ST06, W / 2, 380, alpha=ease_out((t - t0 - 0.2) / 0.5))
    if extra == '07':
        paste_center(fr, ST07, W / 2, 380, alpha=ease_out((t - t0 - 0.2) / 0.5))
    if suby:
        if extra == 'subbox' and any(x0 <= t < x1 for x0, x1, _ in SUBS):
            o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(o).rounded_rectangle([60, suby - 130, W - 60, suby + 130], radius=40, fill=(0, 0, 0, 150))
            fr.alpha_composite(o.filter(ImageFilter.GaussianBlur(6)))
        draw_subs(fr, t, suby)
    out = np.asarray(fr.convert('RGB')).astype(np.float32)
    if extra == 'press' and 89.1 <= t < 89.35:
        out = out + (255 - out) * 0.5 * (1 - (t - 89.1) / 0.25)
    if extra == 'mem' and t - t0 < 0.15:
        out = out + (255 - out) * 0.35 * (1 - (t - t0) / 0.15)
    if extra == 'fadeout':
        out *= 1 - ease((t - 105.5) / 1.1)
    return np.clip(out, 0, 255).astype(np.uint8)


def render_scene(sc):
    name, t0, t1 = sc[:3]
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    tmp = OUT + f'{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                          '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(render_frame(sc, fi / FPS, fi).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, OUT + f'{name}.mp4')
    print('done', name, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts)
            sc = next(s for s in SCENES if s[1] <= t < s[2])
            Image.fromarray(render_frame(sc, t, int(t * FPS))).save(R2 + f'/prev/s_{ts}.jpg', quality=88)
    else:
        names = sys.argv[2].split(',')
        for s in SCENES:
            if s[0] in names:
                render_scene(s)
