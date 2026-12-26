"""Los tres banners de la descripcion (Ko-fi 1200x400, guia 1260x440, Tomb 1200x420) con el estilo de las tarjetas. python ws_art/banners36.py"""
import sys; sys.argv = ["x", "none"]
src = open("ws_art/compose36.py", encoding="utf-8").read(); exec(src[:src.index("for n in sys.argv[1:]")])
def ban(n, w, h, T, sub, facts, acc, btn, size=100, y0=.13):
    k = 2; im = Image.open("%s/ban_%s.png" % (S, n)).convert("RGB"); W, H = w * k, h * k; r = max(W / im.width, H / im.height); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS); im = im.crop((im.width - W, (im.height - H) // 2, im.width, (im.height - H) // 2 + H))
    x = grade(im); xx = np.mgrid[0:H, 0:W][1] / W; x = x * (1 - (.72 * np.clip((.72 - xx) / .72, 0, 1) ** .7)[..., None]); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); X = 44 * k; y = y0 * H
    f = F(size * k); bb = f.getbbox(T); d.text((X - bb[0], y - bb[1]), T, font=f, fill=CREAM); y += bb[3] - bb[1] + 14 * k
    track(d, X, y, sub, B(21 * k, 700), acc + (255,), 3 * k); y += 42 * k
    for t in facts: plus(d, X + 7 * k, y + 13 * k, 14 * k); d.text((X + 26 * k, y), t, font=B(22 * k, 500), fill=(236, 230, 220, 255)); y += 34 * k
    if btn: f = B(25 * k, 700); y += 8 * k; bw = f.getlength(btn) + 56 * k; d.rounded_rectangle((X, y, X + bw, y + 54 * k), 10 * k, fill=(214, 34, 28, 255)); d.text((X + 28 * k, y + 13 * k), btn, font=f, fill=(255, 250, 240, 255))
    al = np.asarray(L, float) / 255; s_ = np.asarray(L.split()[3].filter(ImageFilter.GaussianBlur(14)), float)[..., None] / 255; x = x * (1 - .6 * np.clip(s_ * 1.3, 0, 1)); x = x * (1 - al[..., 3:]) + al[..., :3] * al[..., 3:]
    Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS).save("%s/banner_%s.png" % (D, n), optimize=True)
ban("kofi", 1200, 400, "ENJOYING TOC+?", "BUY THE SURGEON A COFFEE", ["It keeps the updates coming. The mod stays free."], (150, 205, 255), "ko-fi.com/nexconker", y0=.14)
ban("guide", 1260, 440, "PLAYER GUIDE", "READ BEFORE ASKING  ·  INTERACTIVE PDF", ["Bitten? What to do, step by step", "Surgery, prostheses, workbench and paint", "Recipes, sandbox options and FAQ"], (255, 196, 120), "OPEN THE GUIDE", y0=.10)
ban("tomb", 1200, 420, "TOMB'S BODY", "OPTIONAL ADD-ON INCLUDED", ["Stumps built on Tomb's body: hips and shoulders match", "Every prosthesis refitted to its shape", "Uses your Tomb texture"], (255, 170, 170), None, y0=.17)
