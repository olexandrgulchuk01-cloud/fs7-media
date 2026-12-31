import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import font, F_LORA, F_UI_SEMI, F_UI, prep_source, kb_frame
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
AM = (242, 182, 109); WH = (247, 244, 238)
FD = '/root/.claude/skills/synced/c0a077a1-a912-4b86-b37a-bf5907de507b_1318c728-0118-48bb-8b6c-185dadf8e27d/canvas-design/canvas-fonts/'
EP = [
    (1, os.environ.get('WORK','/home/claude/work')+'/kart/kart_1.jpg', 1.0, (0.5, 0.5), ['Хто', 'слухав', 'о 3:14?']),
    (2, os.environ.get('WORK','/home/claude/work')+'/kart/kart_2.jpg', 1.0, (0.5, 0.5), ['Чий', 'це голос?']),
    (3, os.environ.get('WORK','/home/claude/work')+'/kart/kart_3.jpg', 1.0, (0.5, 0.5), ['Навіщо', 'вона', 'приходила?']),
    (4, os.environ.get('WORK','/home/claude/work')+'/kart/kart_4.jpg', 1.0, (0.5, 0.5), ['Його', 'слова.', 'Чужий голос']),
    (5, os.environ.get('WORK','/home/claude/work')+'/kart/kart_5.jpg', 1.0, (0.5, 0.5), ['Що ховав', 'годинник?']),
    (6, os.environ.get('WORK','/home/claude/work')+'/kart/kart_6.jpg', 1.0, (0.5, 0.5), ['Годинник', 'знову йде']),
]

def spaced(d, cx, cy, txt, f, sp, fill):
    w = sum(f.getlength(c) for c in txt) + sp * (len(txt) - 1); x = cx - w / 2
    for c in txt:
        d.text((x, cy), c, font=f, fill=fill, anchor='lm'); x += f.getlength(c) + sp


def make(n, path, z, c, lines):
    src = prep_source(path)
    a = np.asarray(kb_frame(src, z, c[0], c[1])).astype(np.float32)
    # cinematic grade: lift blacks slightly, warm highlights, cool shadows
    l = a.mean(2, keepdims=True) / 255
    a = a * (0.80 + 0.12 * l) + np.array([6, 4, 10]) * (1 - l)
    y = np.linspace(0, 1, H)[:, None, None]
    grad = np.clip((y - 0.45) / 0.45, 0, 1) ** 1.3                      # darken lower half for title
    top = np.clip((0.22 - y) / 0.22, 0, 1) ** 1.5
    a = a * (1 - 0.78 * grad) * (1 - 0.55 * top)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    a *= (1 - 0.55 * np.clip(r - 0.25, 0, 1) ** 1.2)[..., None]
    g = np.random.default_rng(n).normal(0, 4, (H, W, 1))
    im = Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    # header (inside the 3:4 grid-safe area 240..1680)
    spaced(d, W / 2, 330, 'ТРИ ЧОТИРНАДЦЯТЬ', font(F_UI_SEMI, 30), 10, AM + (255,))
    fN = font(F_LORA, 54, 'Regular')
    spaced(d, W / 2, 392, f'{n:02d}', fN, 14, WH + (235,))
    d.line([(W / 2 - 70, 440), (W / 2 + 70, 440)], fill=AM + (200,), width=2)
    # title
    fT = font(F_LORA, 118, 'Bold')
    lh = 132; y0 = 1360 - lh * (len(lines) - 1)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, t in enumerate(lines):
        ds.text((W / 2, y0 + i * lh), t, font=fT, fill=(0, 0, 0, 200), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        last = i == len(lines) - 1
        d.text((W / 2, y0 + i * lh), t, font=fT, fill=(AM if last else WH) + (255,), anchor='mm')
    spaced(d, W / 2, 1560, 'FS7  STUDIO', font(F_UI, 26), 8, (230, 225, 215, 170))
    out = im.convert('RGB')
    out.save(fos.environ.get('WORK','/home/claude/work')+'/cover_{n}.jpg', quality=93)
    return out


if __name__ == '__main__':
    ims = [make(*e) for e in EP]
    # profile-grid preview (3:4 crops like Instagram)
    g = Image.new('RGB', (3 * 360 + 8, 2 * 480 + 4), (255, 255, 255))
    for i, im in enumerate(ims[::-1]):
        c = im.crop((0, 240, 1080, 1680)).resize((360, 480), Image.LANCZOS)
        g.paste(c, ((i % 3) * 364, (i // 3) * 484))
    g.save(os.environ.get('WORK','/home/claude/work')+'/grid_preview.jpg', quality=90)
