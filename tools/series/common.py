import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
import os
ROOT = os.environ.get('WORK', '/home/claude/work')

F_SUB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
F_UI = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
F_UI_SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
F_UI_REG = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
F_THIN = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraLight.otf'
F_LORA = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
F_LORA_I = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'

AMBER = (242, 182, 109)
BLUE = (83, 189, 235)
GREY = (160, 170, 180)
WHITE = (247, 244, 238)


def font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


# ---------- grading ----------
def grade(img, gain_target=0.23, night=False):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255.0
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(2)
    g = np.clip((gain_target / max(lum.mean(), 1e-3)) ** 0.5, 0.82, 1.12)
    a = a * g
    # gentle filmic S-curve
    a = np.clip(a, 0, 1)
    s = a * a * (3 - 2 * a)
    a = a * 0.72 + s * 0.28
    # saturation
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
    a = lum + (a - lum) * 0.86
    # split tone: teal shadows, warm highlights
    sh = np.clip(1 - lum * 2.2, 0, 1)
    hi = np.clip((lum - 0.45) * 2, 0, 1)
    a = a + sh * np.array([-0.012, 0.004, 0.022]) + hi * np.array([0.022, 0.008, -0.014])
    if night:
        a = a + sh * np.array([-0.01, 0.0, 0.015])
    # lifted blacks, soft roll-off
    a = 0.018 + a * 0.975
    a = np.clip(a, 0, 1)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))


def prep_source(path, scale=None, night=False):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    if scale is None:
        scale = 1229 / w
    im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))
    return grade(im, night=night)


def vignette_mask():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (x - W / 2) / (W / 2)
    ny = (y - H / 2) / (H / 2)
    r = np.sqrt(nx ** 2 * 1.0 + ny ** 2 * 0.75)
    v = 1 - 0.42 * np.clip(r - 0.45, 0, None) ** 1.6
    return np.clip(v, 0.45, 1)[..., None].astype(np.float32)


_rng = np.random.default_rng(7)
GRAIN = [(_rng.normal(0, 5.5, (H // 2, W // 2)).astype(np.float32)) for _ in range(6)]
VIG = vignette_mask()


def finish(arr_u8, i, grain=1.0, vig=True):
    a = arr_u8.astype(np.float32)
    if vig:
        a *= VIG
    if grain > 0:
        g = GRAIN[i % len(GRAIN)]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        a += g[..., None] * grain
    return np.clip(a, 0, 255).astype(np.uint8)


# ---------- Ken Burns ----------
def kb_frame(src, z, cx, cy, jitter=(0.0, 0.0)):
    """src: PIL image. z: zoom >=1 relative to cover-fit. cx,cy: center in [0,1]."""
    sw, sh = src.size
    base = min(sw / W, sh / H)  # cover-fit crop size factor
    cw, ch = W * base / z, H * base / z
    x0 = cx * sw - cw / 2 + jitter[0] * base / z
    y0 = cy * sh - ch / 2 + jitter[1] * base / z
    cw, ch = min(cw, sw), min(ch, sh)
    x0 = max(0.0, min(x0, sw - cw))
    y0 = max(0.0, min(y0, sh - ch))
    return src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


# ---------- text sprites ----------
def text_sprite(words, fnt, colors, max_w=940, shadow=True, line_gap=10, stroke=0):
    """words: list of str; colors: list of rgb per word. Returns RGBA image (word wrap)."""
    space = fnt.getlength(' ')
    lines, cur, curw = [], [], 0
    for w, c in zip(words, colors):
        lw = fnt.getlength(w)
        if cur and curw + space + lw > max_w:
            lines.append(cur)
            cur, curw = [], 0
        cur.append((w, c, lw))
        curw += (space if len(cur) > 1 else 0) + lw
    if cur:
        lines.append(cur)
    asc, desc = fnt.getmetrics()
    lh = asc + desc + line_gap
    tw = int(max(sum(x[2] for x in l) + space * (len(l) - 1) for l in lines)) + 80
    th = lh * len(lines) + 80
    img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    mask = Image.new('L', (tw, th), 0)
    d = ImageDraw.Draw(img)
    dm = ImageDraw.Draw(mask)
    y = 40
    for l in lines:
        lw = sum(x[2] for x in l) + space * (len(l) - 1)
        x = (tw - lw) / 2
        for w, c, wl in l:
            dm.text((x, y), w, font=fnt, fill=255, stroke_width=stroke + 3)
            d.text((x, y), w, font=fnt, fill=c + (255,), stroke_width=stroke,
                   stroke_fill=(10, 10, 12, 255))
            x += wl + space
        y += lh
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(14))
        sh = sh.point(lambda v: int(v * 0.85))
        shadow_img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        shadow_img.putalpha(sh)
        shadow_img = Image.alpha_composite(shadow_img, img)
        return shadow_img
    return img


def paste_center(frame, spr, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.003:
        return frame
    if abs(scale - 1) > 1e-3:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = spr.getchannel('A').point(lambda v: int(v * alpha))
        spr = spr.copy()
        spr.putalpha(a)
    frame.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
    return frame
