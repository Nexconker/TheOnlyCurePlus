"""3.5.0: miembros cocinados (texturas, modelos por estado e iconos), iconos de los stickers y de la plancha de stickers.
El juego busca <WorldStaticModel>Cooked/Burnt/Rotten e Item_<Icon>Cooked/Overdone/Rotten. Uso: python make_350_assets.py [media]"""
import os, sys, re
import numpy as np
from PIL import Image
MEDIA = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"; sys.argv = ["x", MEDIA]
import make_decor_decals as D
T = os.path.join(MEDIA, "textures")
PARTS = {"SeveredHand": "Hand", "SeveredForeArm": "Forearm", "SeveredUpperArm": "Upperarm", "SeveredFoot": "Foot", "SeveredLowerLeg": "LowerLeg", "SeveredUpperLeg": "UpperLeg"}
STATE = {"Cooked": ((150, 88, 46), 1.0, .10), "Burnt": ((44, 36, 32), .75, .16), "Rotten": ((112, 122, 74), .95, .10)}
def tone(im, state):
    """luminancia de la piel sobre el color del estado, con manchas de asado; el alfa no cambia"""
    col, gain, spots = STATE[state]; a = np.asarray(im.convert("RGBA")).astype(float); l = a[..., :3].mean(2); vis = a[..., 3] > 0
    l = l / max(1, np.percentile(l[vis], 80)); rng = np.random.default_rng(7); h, w = l.shape
    n = np.asarray(Image.fromarray((rng.random((max(2, h // 12), max(2, w // 12))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255 - .5
    k = np.clip(l * gain + n * spots * 4 * (l > .3), .12, 1.35)[..., None]; a[..., :3] = np.clip(np.array(col) * k, 0, 255); return Image.fromarray(a.astype("uint8"))
os.makedirs(os.path.join(T, "Severed"), exist_ok=True); models = ""
for item, d in PARTS.items():
    src = Image.open(os.path.join(T, "Amputations", "Human", d, "skin01_b.png")).convert("RGBA").resize((128, 128), Image.LANCZOS); ic = Image.open(os.path.join(T, "Item_%s.png" % item)).convert("RGBA")
    for st in STATE:
        tone(src, st).save(os.path.join(T, "Severed", item + st + ".png"), optimize=True); tone(ic, st).save(os.path.join(T, "Item_%s%s.png" % (item, "Overdone" if st == "Burnt" else st)), optimize=True)
        models += "    model %s%s\n\t{\n\t\tmesh = Severed/%s,\n\t\ttexture = Severed/%s%s,\n\t}\n" % (item, st, item, item, st)
p = os.path.join(MEDIA, "scripts", "TOC_models.txt"); s = open(p, encoding="utf-8").read(); a, b = "    /* 3.5.0: cooked, burnt and rotten limbs (tools/make_350_assets.py) */\n", "    /* end 3.5.0 limbs */\n"
if a in s: s = s[:s.index(a)] + s[s.index(b) + len(b):]
i = s.rstrip().rindex("}"); s = s[:i] + a + models + b + s[i:]; open(p, "w", encoding="utf-8", newline="\n").write(s)
# iconos de menú de los stickers y de la plancha
os.makedirs(os.path.join(MEDIA, "ui", "TOC"), exist_ok=True)
for n in D.STICKERS: D.sticker(n).resize((32, 32), Image.LANCZOS).save(os.path.join(MEDIA, "ui", "TOC", "Sticker_%s.png" % n), optimize=True)
from PIL import ImageDraw
im = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); g = ImageDraw.Draw(im); g.rounded_rectangle((40, 14, 216, 242), 12, fill=(238, 240, 236, 255), outline=(120, 124, 128, 255), width=8)
for k, n in enumerate(("Smiley", "Heart", "Star", "Skull", "Paw", "Lightning")): im.alpha_composite(D.sticker(n).resize((78, 78), Image.LANCZOS), (48 + 82 * (k % 2), 22 + 72 * (k // 2)))
im.rotate(-10, Image.BICUBIC).resize((32, 32), Image.LANCZOS).save(os.path.join(T, "Item_StickerSheet.png"), optimize=True)
z = lambda f, n=128: Image.open(f).convert("RGBA").resize((n, n), Image.NEAREST); W = Image.new("RGBA", (130 * 8, 130 * 7), (60, 60, 66, 255))
for r, it in enumerate(PARTS):
    for c, st in enumerate(("", "Cooked", "Overdone", "Rotten")): W.alpha_composite(z(os.path.join(T, "Item_%s%s.png" % (it, st))), (c * 130, r * 130))
    for c, st in enumerate(STATE): W.alpha_composite(z(os.path.join(T, "Severed", it + st + ".png")), ((4 + c) * 130, r * 130))
W.alpha_composite(z(os.path.join(T, "Item_StickerSheet.png")), (0, 780)); [W.alpha_composite(z(os.path.join(MEDIA, "ui", "TOC", "Sticker_%s.png" % n), 100), (140 + 90 * k, 790)) for k, n in enumerate(D.STICKERS)]; W.save("out/assets350.png")
