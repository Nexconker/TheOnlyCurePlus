"""Texturas de las fichas traits (pared de rueda de reconocimiento) y rules (tablero de opciones). python ws_art/panels36.py"""
import json, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
def B(s, w=700): f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s); f.set_variation_by_axes([w, 100]); return f
rg = np.random.default_rng(2)
def grime(im, a=.05): x = np.asarray(im, float); n = np.asarray(Image.fromarray((rg.random((im.height // 24, im.width // 24)) * 255).astype(np.uint8)).resize(im.size, 3), float) / 255 - .5; return Image.fromarray(np.clip(x * (1 + a * 4 * n[..., None]) + rg.normal(0, 3, x.shape[:2])[..., None], 0, 255).astype(np.uint8))
Z = 100; im = Image.new("RGB", (44 * Z, 14 * Z), (112, 134, 124)); d = ImageDraw.Draw(im)                 # 1 unidad = 10 cm del juego (personaje 9.8)
for i in range(1, 29):
    y = 14 * Z - i * Z // 2; big = i % 2 == 0; d.line((0, y, 44 * Z, y), fill=(44, 58, 52) if big else (88, 108, 99), width=6 if big else 3)
    if big and i >= 6:
        for x in range(150, 44 * Z, 740): d.rectangle((x - 62, y - 32, x + 62, y + 32), fill=(112, 134, 124)); d.text((x, y), str(i // 2 * 18 + 6), font=B(54), fill=(36, 48, 43), anchor="mm")
grime(im).save("out/ws36/lineup.png")
w, h, Z = 9.6, 9.4, 150; im = Image.new("RGB", (int(w * Z), int(h * Z)), (46, 50, 60)); d = ImageDraw.Draw(im); CR = (240, 230, 208)
d.rectangle((24, 24, im.width - 24, 150), fill=(150, 26, 20)); d.text((im.width / 2, 88), "SANDBOX OPTIONS", font=B(84), fill=CR, anchor="mm")
TG = [("LEG AMPUTATIONS", 1), ("SEPSIS", 1), ("PHANTOM PAIN", 0), ("PROSTHESIS WEAR", 1), ("EAT SEVERED LIMBS", 1), ("CHAINSAW ARM", 1), ("CYBERNETIC TIER", 0), ("ZOMBIE AMPUTATIONS", 1)]; out = []
for i, (t, on) in enumerate(TG):
    c, r = i % 2, i // 2; x0, y0 = 24 + c * (im.width // 2 - 12), 172 + r * 212; x1, y1 = x0 + im.width // 2 - 36, y0 + 196; d.rounded_rectangle((x0, y0, x1, y1), 12, fill=(28, 31, 38), outline=(92, 98, 112), width=4); px, py = x0 + 92, (y0 + y1) / 2; ws = t.split(" ", 1) if len(t) > 12 else [t]
    for j, l in enumerate(ws): d.text((x0 + 232, py + (j - (len(ws) - 1) / 2) * 56), l, font=B(47), fill=CR, anchor="lm")
    out.append((px / im.width, py / im.height, on))
KN = [("CURE WINDOW", "20%", 19 / 89), ("SCREAM RADIUS", "25", 25 / 80), ("REHAB DAYS", "7", 7 / 60)]; kn = []; cw = (im.width - 48) / 3
for i, (t, v, f) in enumerate(KN):
    x0, y0 = 24 + i * cw, 1030; x1, y1 = x0 + cw - 14, im.height - 24; d.rounded_rectangle((x0, y0, x1, y1), 12, fill=(28, 31, 38), outline=(92, 98, 112), width=4); d.text(((x0 + x1) / 2, y0 + 40), t, font=B(42), fill=CR, anchor="mm"); kx, ky = x0 + 128, y0 + 206
    for j in range(11): a = np.radians(225 - 27 * j); d.line((kx + 92 * np.cos(a), ky - 92 * np.sin(a), kx + 112 * np.cos(a), ky - 112 * np.sin(a)), fill=CR, width=5)
    d.rounded_rectangle((x0 + 256, ky - 56, x1 - 18, ky + 56), 10, fill=(6, 10, 8), outline=(92, 98, 112), width=4); d.text(((x0 + 256 + x1 - 18) / 2, ky), v, font=B(78), fill=(120, 255, 150), anchor="mm"); kn.append((kx / im.width, ky / im.height, f))
grime(im, .03).save("out/ws36/rules_panel.png"); json.dump(dict(w=w, h=h, toggles=out, knobs=kn), open("out/ws36/rules_panel.json", "w"))
