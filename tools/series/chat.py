import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *

MONTHS = ['січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня',
          'вересня', 'жовтня', 'листопада', 'грудня']
BG = (11, 16, 21)
BUBBLE = (33, 76, 99)
PILL = (24, 32, 40)
TICK_GREY = (140, 158, 170)

TOP, BOTTOM = 250, 1735  # content viewport
DAY_H = 250  # pill + bubble block
BUB_W, BUB_H = 640, 132

f_pill = font(F_UI, 30)
f_small = font(F_UI_REG, 28)
f_name = font(F_UI_SEMI, 44)
f_status = font(F_UI_REG, 31)
f_time = font(F_UI_SEMI, 36)
f_input = font(F_UI_REG, 36)


def date_label(k, night=False):
    import datetime
    if night:
        k += 1  # after midnight: 2 Dec becomes 'Вчора'
    if k == 0:
        return 'Сьогодні'
    if k == 1:
        return 'Вчора'
    d = datetime.date(2026, 12, 3 if night else 2) - datetime.timedelta(days=k)
    return f'{d.day} {MONTHS[d.month - 1]}'


def draw_ticks(d, x, y, col, s=1.2):
    w = 4
    x = x - 8
    for dx in (0, 13 * s):
        d.line([(x + dx, y + 9 * s), (x + dx + 6 * s, y + 15 * s), (x + dx + 17 * s, y + 1 * s)],
               fill=col, width=w, joint='curve')


def draw_bubble(d, x, y, seed, dur, tick_col, played=False):
    d.rounded_rectangle([x, y, x + BUB_W, y + BUB_H], radius=36, fill=BUBBLE)
    # play button
    cx, cy = x + 66, y + 58
    d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=(232, 242, 247))
    d.polygon([(cx - 11, cy - 17), (cx - 11, cy + 17), (cx + 18, cy)], fill=BUBBLE)
    # waveform
    rng = np.random.default_rng(seed)
    n = 38
    hs = np.clip(rng.gamma(2.2, 0.22, n), 0.12, 1.0)
    hs = np.convolve(hs, [0.25, 0.5, 0.25], 'same')
    bx = x + 124
    for k, hh in enumerate(hs):
        hpx = 6 + hh * 46
        col = (120, 205, 245) if played else (128, 165, 185)
        d.rounded_rectangle([bx + k * 11, cy - hpx / 2, bx + k * 11 + 5, cy + hpx / 2], radius=3, fill=col)
    d.text((x + 124, y + 92), dur, font=f_small, fill=(160, 192, 208))
    d.text((x + BUB_W - 172, y + 92), '21:00', font=f_small, fill=(160, 192, 208))
    draw_ticks(d, x + BUB_W - 64, y + 98, tick_col)


def build_canvas(ndays=131, today_blue=False, night=False):
    Hc = ndays * DAY_H + 40
    im = Image.new('RGB', (W, Hc), BG)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    ys = {}
    for idx in range(ndays):
        k = ndays - 1 - idx  # days ago
        y = 20 + idx * DAY_H
        lab = date_label(k, night)
        tw = f_pill.getlength(lab)
        d.rounded_rectangle([W / 2 - tw / 2 - 26, y, W / 2 + tw / 2 + 26, y + 54], radius=27, fill=PILL)
        d.text((W / 2 - tw / 2, y + 9), lab, font=f_pill, fill=(150, 166, 178))
        by = y + 82
        secs = int(rng.integers(12, 20))
        col = BLUE if (k == 0 and today_blue) else TICK_GREY
        draw_bubble(d, W - 40 - BUB_W, by, 100 + k, f'0:{secs:02d}', col, played=(k == 0 and today_blue))
        ys[k] = by
    return im, ys


def chrome(status_time, online=0.0):
    """Status bar, header, input bar as RGBA overlay."""
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    d.rectangle([0, 0, W, TOP], fill=(16, 22, 28, 255))
    d.text((70, 30), status_time, font=f_time, fill=(240, 240, 240, 255))
    # battery + signal
    d.rounded_rectangle([930, 38, 990, 66], radius=7, outline=(230, 230, 230, 255), width=3)
    d.rectangle([936, 44, 968, 60], fill=(230, 230, 230, 255))
    d.rectangle([992, 46, 997, 58], fill=(230, 230, 230, 255))
    for k in range(4):
        d.rounded_rectangle([830 + k * 18, 62 - k * 8, 842 + k * 18, 66], radius=2, fill=(230, 230, 230, 255))
    # header
    d.line([(72, 145), (52, 168), (72, 191)], fill=(120, 190, 230, 255), width=5, joint='curve')
    cx, cy = 160, 168
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(176, 120, 140, 255))
    fl = font(F_UI_SEMI, 46)
    tw = fl.getlength('С')
    d.text((cx - tw / 2, cy - 30), 'С', font=fl, fill=(255, 255, 255, 255))
    d.text((240, 118), 'Соломійка', font=f_name, fill=(240, 240, 240, 255))
    if online < 0.5:
        d.text((240, 176), 'була в мережі давно', font=f_status, fill=(130, 145, 158, 255))
    else:
        d.text((240, 176), 'в мережі', font=f_status, fill=BLUE + (255,))
    d.line([(0, TOP), (W, TOP)], fill=(30, 40, 50, 255), width=2)
    # input bar
    d.rectangle([0, BOTTOM, W, H], fill=(16, 22, 28, 255))
    d.rounded_rectangle([40, BOTTOM + 34, 880, BOTTOM + 124], radius=45, fill=(30, 38, 46, 255))
    d.text((90, BOTTOM + 58), 'Повідомлення', font=f_input, fill=(110, 124, 136, 255))
    mx, my = 975, BOTTOM + 79
    d.ellipse([mx - 50, my - 50, mx + 50, my + 50], fill=(46, 120, 160, 255))
    d.rounded_rectangle([mx - 11, my - 28, mx + 11, my + 8], radius=11, fill=(255, 255, 255, 255))
    d.arc([mx - 22, my - 14, mx + 22, my + 22], 0, 180, fill=(255, 255, 255, 255), width=4)
    d.line([(mx, my + 22), (mx, my + 32)], fill=(255, 255, 255, 255), width=4)
    return o


class Chat:
    def __init__(self, night_blue=True):
        self.grey, self.ys = build_canvas(today_blue=False)
        self.blue, _ = build_canvas(today_blue=True, night=night_blue)
        self.grey_night, _ = build_canvas(today_blue=False, night=True)
        self.today_bottom = self.ys[0] + BUB_H + 40  # canvas y where viewport bottom sits at "now"
        self.chrome = {}

    def get_chrome(self, t, online):
        key = (t, online >= 0.5)
        if key not in self.chrome:
            self.chrome[key] = chrome(t, online)
        return self.chrome[key]

    def content(self, bottom_y, blue_mix=0.0, blur_samples=None):
        vh = BOTTOM - TOP

        def crop(src, by):
            by = int(round(by))
            top = by - vh
            band = Image.new('RGB', (W, vh), BG)
            s0, s1 = max(top, 0), min(by, src.height)
            if s1 > s0:
                band.paste(src.crop((0, s0, W, s1)), (0, s0 - top))
            return band

        if blur_samples:
            acc = None
            srcimg = self.grey_night if self.night_mode else self.grey
            for by in blur_samples:
                a = np.asarray(crop(srcimg, by), dtype=np.float32)
                acc = a if acc is None else acc + a
            return Image.fromarray((acc / len(blur_samples)).astype(np.uint8))
        g = crop(self.grey_night if self.night_mode else self.grey, bottom_y)
        if blue_mix > 0:
            b = crop(self.blue, bottom_y)
            g = Image.blend(g, b, blue_mix)
        return g

    night_mode = False

    def frame(self, bottom_y, status_time='21:00', online=0.0, blue_mix=0.0,
              zoom=1.0, zc=(W / 2, H / 2), blur_samples=None):
        self.night_mode = status_time.startswith('0')
        fr = Image.new('RGB', (W, H), BG)
        fr.paste(self.content(bottom_y, blue_mix, blur_samples), (0, TOP))
        fr = fr.convert('RGBA')
        fr.alpha_composite(self.get_chrome(status_time, online))
        fr = fr.convert('RGB')
        if zoom > 1.001:
            cw, ch = W / zoom, H / zoom
            x0 = min(max(zc[0] - cw / 2, 0), W - cw)
            y0 = min(max(zc[1] - ch / 2, 0), H - ch)
            fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        return fr

    def tick_screen_pos(self, bottom_y, k=0):
        """screen coords of ticks of bubble k days ago given viewport bottom."""
        by = self.ys[k]
        sy = TOP + (by - (bottom_y - (BOTTOM - TOP))) + 108
        sx = W - 40 - BUB_W + BUB_W - 48
        return sx, sy
