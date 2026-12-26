"""Titulo detras del personaje, resplandor, vineta y grano. python compose.py A|B render.png matte.png salida.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
mode, r, m, out = sys.argv[1:5]; O_ = dict(a.split("=", 1) for a in sys.argv[5:] if "=" in a); MINI = "mini" in sys.argv[5:]   # MINI: para 256 px, sin letra pequena
im = Image.open(r).convert("RGB"); N = im.width; U = N / 1000
matte = Image.open(m).split()[3].resize(im.size)
x = np.asarray(im, float) / 255
def blur(a, s): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s * U)), float) / 255
yy, xx = np.mgrid[0:im.height, 0:N] / N
# contraste + color
x = np.clip(x, 0, 1) ** 1.06
hi = np.clip(x - .62, 0, 1) * 1.6
x = 1 - (1 - x) * (1 - .55 * blur(hi, 14)) * (1 - .35 * blur(hi, 45))
mk = np.asarray(matte, float)[..., None] / 255
bgd = np.ones_like(yy)
if mode == "A": bgd = 1 - .62 * np.clip((.30 - yy) / .30, 0, 1) ** .7
else: bgd = 1 - .35 * np.clip((.25 - yy) / .25, 0, 1)
bg = x * bgd[..., None]
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(s * U))
def fit(txt, w):
    s = 40
    while F(s).getlength(txt) < w * U: s += 1
    return F(s), s
layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
ACC = tuple(int(v) for v in O_.get("acc", "255,120,92").split(",")) + (255,)
CREAM, RED = (244, 232, 208, 255), (255, 46, 30, 255)
def title(y, w=790):
    f, s = fit("THE ONLY CURE", w); tw = f.getlength("THE ONLY CURE"); h = s * .80 * U; ps = h * .86; gap = 24 * U
    x0 = (N - (tw + gap + ps)) / 2; box = f.getbbox("THE ONLY CURE"); d.text((x0, y * U - box[1]), "THE ONLY CURE", font=f, fill=CREAM)
    H = box[3] - box[1]; cx, cy, t = x0 + tw + gap + ps / 2, y * U + H / 2, ps * .30
    d.rectangle((cx - ps / 2, cy - t / 2, cx + ps / 2, cy + t / 2), fill=RED); d.rectangle((cx - t / 2, cy - ps / 2, cx + t / 2, cy + ps / 2), fill=RED)
    return y + H / U
def spaced(txt, cx, y, size, tr, fill):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", int(size * U)); f.set_variation_by_axes([700, 100]) if hasattr(f, "set_variation_by_axes") else None
    w = sum(f.getlength(c) + tr * U for c in txt) - tr * U; px = cx * U - w / 2
    for c in txt: d.text((px, y * U), c, font=f, fill=fill); px += f.getlength(c) + tr * U
    return w / U
def put(base, layer, behind):
    global np
    a = np.asarray(layer, float) / 255; al = a[..., 3:4]
    sh = np.asarray(layer.split()[3].filter(ImageFilter.GaussianBlur(9 * U)), float)[..., None] / 255
    vis = (1 - mk) if behind else 1
    base = base * (1 - .75 * np.clip(sh * 1.3, 0, 1) * vis); return base * (1 - al * vis) + a[..., :3] * al * vis
if mode == "A":
    bot = title(62); x = put(bg, layer, True) * (1 - mk) + x * mk
    sh = .80 * np.clip((yy - .84) / .16, 0, 1) ** .8; x = x * (1 - sh[..., None])
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    if not MINI: spaced(O_.get("tag", "AMPUTATE  ·  OPERATE  ·  REBUILD"), 500, 918, 30, 7, CREAM), spaced("BUILD 42   SINGLEPLAYER & MULTIPLAYER", 500, 960, 17, 5, ACC)
    x = put(x, layer, False)
else:
    x = bg * (1 - mk) + x * mk
    sh = .93 * np.clip((yy - float(O_.get("sh", ".60"))) / .24, 0, 1) ** 1.1; x = x * (1 - sh[..., None])
    bot = title(768 if MINI else 742, 800)
    if not MINI: spaced(O_.get("tag", "AMPUTATE  ·  OPERATE  ·  REBUILD"), 500, bot + 26, 31, 7, ACC)
    x = put(x, layer, False)
v = 1 - .42 * np.clip(np.hypot(xx - .5, yy - .5) - .42, 0, 1) / .29; x *= v[..., None]
x += np.random.default_rng(1).normal(0, .010, x.shape[:2])[..., None]
Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(out)
