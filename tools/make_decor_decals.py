"""3.5.0: stickers y firmas de las prótesis (pedido: "que a las prótesis se les pudiera firmar o poner stickers").
Una calcomanía del juego (ClothingDecal) por prenda, así que cada archivo lleva sticker y/o firmas ya combinados. Van en
el ENCAJE (banda de arriba del atlas): en el resto de la pieza el UV se repite en cada varilla y el dibujo saldría varias
veces. Medido en los .X: hacia fuera y un poco al frente (el frente del
cuerpo es -z) es u=190 (izquierda) y u=66 (derecha) en todas. La pata de palo va en la madera: su encaje es un aro.
Las coordenadas del XML van siempre en un espacio de 256x256 (TextureCombiner), sea cual sea la textura.
Salida: textures/Prosthesis/Decor/<diseño>[_s]_<lado>.png, clothing/clothingDecals/TOCD_*.xml, clothing/clothingDecals.xml
y <m_DecalGroup> en los clothingItems de bases y piernas. Uso: python make_decor_decals.py [carpeta media]"""
import os, sys, re, glob, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MEDIA = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"
GROUP = "TOCProsthesis"
# mismo orden que Decor.STICKERS en TOC/Plus/ProsthesisDecor.lua
STICKERS = ["Smiley", "Skull", "Heart", "Star", "Lightning", "Paw", "Flower", "Biohazard", "Bandage", "EightBall"]
W, H = 140, 50                       # tamaño del dibujo en unidades de u (1/256 de vuelta)
CX = {"L": 190, "R": 66}             # centro del sticker en u
X0 = {"L": 75, "R": 41}              # borde izquierdo de la calcomanía
# atlas -> (y, alto) en filas de v: alto = 50 x (filas por unidad de u a igual distancia real, medido en los modelos)
# brazos 3.6.0: tambien un juego por nivel (arm_sock_probe.py): el mapa del encaje es igual en las cinco bases; el de cyberArm mide 512 filas
BAND = {a + l: (round(y * k), round(h * k)) for a, k in (("pegArm", 1), ("knifeArm", 1), ("normalArm", 1), ("medicalArm", 1), ("cyberArm", .57)) for l, (y, h) in {"Wrist": (3, 51), "": (13, 38), "Upper": (11, 42)}.items()}
for _a in ("pegArm", "knifeArm", "normalArm"): BAND[_a + "Upper"] = (3, 42)      # fuera de la correa de cuero
# piernas 3.6.0: un juego por nivel (sock_probe.py): (y, alto, centro del sticker en u: izquierda, derecha)
for _a, _k in (("pegLeg", .5), ("mechLeg", 1), ("medicalLeg", .5), ("cyberLeg", .5)):      # atlas de 512 filas: la mitad
    for _l, (_y, _h, *_c) in {"Ankle": (1, 61, 174, 81), "": (14, 32, 182, 74), "Thigh": (9, 45, 231, 141)}.items(): BAND[_a + _l] = (round(_y * _k), round(_h * _k), *_c)
# muslo y espinilla (zone_probe.py; atlas de 256x512 con sitio propio para las carcasas): centro en u, fila del centro, ancho en u y alto en filas de 512
ZU = {"L": 166, "R": 90}; ZONE = {"Shin": (109, 64, 29), "Thigh": (241, 44, 53), "Pole": (109, 61, 19)}
PLACES = {(a, l): [(p, "Pole" if (a, l, p) == ("pegLeg", "Thigh", "Shin") else p) for p in q] for a in ("pegLeg", "medicalLeg", "cyberLeg") for l, q in (("", ["Shin"]), ("Thigh", ["Thigh", "Shin"]))}
Z = 10                               # sobremuestreo
WHITE = (250, 250, 246, 255); INK = (24, 24, 28, 255)

@functools.lru_cache(None)
def sticker(name):
    n = 46 * Z; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    def circ(x, y, r, **k): d.ellipse((c + x * n - r * n, c + y * n - r * n, c + x * n + r * n, c + y * n + r * n), **k)
    def poly(p, **k): d.polygon([(c + x * n, c + y * n) for x, y in p], **k)
    if name == "Smiley":
        circ(0, 0, .42, fill=(250, 208, 40, 255)); circ(-.15, -.10, .06, fill=INK); circ(.15, -.10, .06, fill=INK)
        d.arc((c - .25 * n, c - .22 * n, c + .25 * n, c + .27 * n), 20, 160, fill=INK, width=int(.06 * n))
    elif name == "Skull":
        circ(0, 0, .42, fill=(30, 30, 34, 255)); circ(0, -.06, .27, fill=WHITE); d.rounded_rectangle((c - .15 * n, c + .08 * n, c + .15 * n, c + .30 * n), 20, fill=WHITE)
        circ(-.11, -.04, .075, fill=INK); circ(.11, -.04, .075, fill=INK); poly([(0, .06), (-.04, .13), (.04, .13)], fill=INK)
        for x in (-.06, .06): d.line((c + x * n, c + .19 * n, c + x * n, c + .30 * n), fill=INK, width=int(.025 * n))
    elif name == "Heart":
        t = np.linspace(0, 2 * math.pi, 90); poly([(.026 * 16 * math.sin(a) ** 3, -.026 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + .02) for a in t], fill=(218, 34, 48, 255)); circ(-.18, -.15, .06, fill=(255, 170, 178, 255))
    elif name == "Star":
        poly([((.43 if k % 2 == 0 else .19) * math.sin(k * math.pi / 5), -(.43 if k % 2 == 0 else .19) * math.cos(k * math.pi / 5) + .02) for k in range(10)], fill=(64, 140, 232, 255))
    elif name == "Lightning":
        circ(0, 0, .42, fill=(108, 52, 160, 255)); poly([(.10, -.36), (-.20, .06), (-.02, .06), (-.10, .36), (.20, -.08), (.02, -.08)], fill=(255, 224, 60, 255))
    elif name == "Paw":
        circ(0, 0, .42, fill=(40, 150, 140, 255)); d.ellipse((c - .17 * n, c - .01 * n, c + .17 * n, c + .27 * n), fill=WHITE)
        for x, y in ((-.23, -.05), (-.09, -.19), (.09, -.19), (.23, -.05)): circ(x, y, .078, fill=WHITE)
    elif name == "Flower":
        for k in range(6): circ(.25 * math.cos(k * math.pi / 3), .25 * math.sin(k * math.pi / 3), .165, fill=(240, 120, 176, 255))
        circ(0, 0, .15, fill=(252, 214, 70, 255))
    elif name == "Biohazard":
        circ(0, 0, .42, fill=(240, 150, 24, 255))
        for k in range(3):
            a = -math.pi / 2 + k * 2 * math.pi / 3; x, y = .165 * math.cos(a), .165 * math.sin(a); circ(x, y, .17, outline=INK, width=int(.062 * n))
        for k in range(3):
            a = -math.pi / 2 + k * 2 * math.pi / 3; circ(.30 * math.cos(a), .30 * math.sin(a), .075, fill=(240, 150, 24, 255))
        circ(0, 0, .05, fill=INK)
    elif name == "Bandage":
        b = Image.new("RGBA", (n, n), (0, 0, 0, 0)); g = ImageDraw.Draw(b); g.rounded_rectangle((.07 * n, .34 * n, .93 * n, .66 * n), .15 * n, fill=(232, 178, 132, 255)); g.rectangle((.36 * n, .35 * n, .64 * n, .65 * n), fill=(250, 226, 200, 255))
        for x in (.16, .25, .75, .84):
            for y in (.43, .57): g.ellipse((x * n - 9, y * n - 9, x * n + 9, y * n + 9), fill=(180, 122, 84, 255))
        im = b.rotate(32, Image.BICUBIC)
    elif name == "EightBall":
        circ(0, 0, .42, fill=(18, 18, 22, 255)); circ(0, -.03, .20, fill=WHITE)
        circ(0, -.10, .062, outline=INK, width=int(.042 * n)); circ(0, .035, .078, outline=INK, width=int(.042 * n)); circ(-.2, -.25, .04, fill=(150, 150, 160, 255))
    # borde blanco troquelado
    a = im.split()[3].filter(ImageFilter.MaxFilter(2 * int(.022 * n) + 1)); base = Image.new("RGBA", (n, n), (0, 0, 0, 0)); base.paste(WHITE, (0, 0), a); base.alpha_composite(im); return base

@functools.lru_cache(None)
def signatures():
    """mensajes de rotulador claro (el encaje es oscuro), como los de una escayola; quién firmó y qué puso se lee en la ficha"""
    im = Image.new("RGBA", (90 * Z, H * Z), (0, 0, 0, 0))
    def write(txt, font, cx, cy, w, col, tilt):
        lay = Image.new("RGBA", (120 * Z, 40 * Z), (0, 0, 0, 0)); g = ImageDraw.Draw(lay); f = ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", font), 200)
        box = g.textbbox((0, 0), txt, font=f); f = ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", font), int(200 * w * Z / (box[2] - box[0])))
        g.text((60 * Z, 20 * Z), txt, font=f, fill=INK, anchor="mm", stroke_width=int(1.25 * Z), stroke_fill=INK); g.text((60 * Z, 20 * Z), txt, font=f, fill=col, anchor="mm", stroke_width=int(.35 * Z), stroke_fill=col); lay = lay.rotate(tilt, Image.BICUBIC); im.alpha_composite(lay.crop((max(0, 60 * Z - int(cx * Z)), max(0, 20 * Z - int(cy * Z)), 120 * Z, 40 * Z)), (max(0, int(cx * Z) - 60 * Z), max(0, int(cy * Z) - 20 * Z)))
    write("Get well!", "segoescb.ttf", 45, 13, 74, (250, 250, 244, 255), 5); write("xoxo", "segoeprb.ttf", 22, 36, 34, (255, 132, 150, 255), 7)
    write("Kate", "segoescb.ttf", 66, 37, 40, (255, 216, 80, 255), -5)
    return im

def raw(design, signed, side, mirror):
    im = Image.new("RGBA", (W * Z, H * Z), (0, 0, 0, 0)); cx = (CX[side] - X0[side]) * Z
    if design:
        s = sticker(design).rotate(-7, Image.BICUBIC); s = s.transpose(Image.FLIP_LEFT_RIGHT) if mirror else s; im.alpha_composite(s, (cx - 23 * Z, 2 * Z))
    if signed:
        g = signatures(); g = g.transpose(Image.FLIP_LEFT_RIGHT) if mirror else g; im.alpha_composite(g, (0 if side == "L" else 50 * Z, 0))
    return im

def shrink(im, size):
    pre = np.array(im.convert("RGBA")).astype(float); al = pre[..., 3:] / 255; pm = Image.merge("RGBA", [Image.fromarray(np.uint8(np.clip(x, 0, 255))) for x in (*(pre[..., i] * al[..., 0] for i in range(3)), pre[..., 3])])
    lo = np.array(pm.resize(size, Image.LANCZOS)).astype(float); a = np.maximum(lo[..., 3:], 1) / 255; out = np.dstack([np.clip(lo[..., :3] / a, 0, 255), lo[..., 3:]]).astype(np.uint8); out[out[..., 3] < 4] = 0; return Image.fromarray(out, "RGBA")

def full(design, side, lv, zone, mirror):
    """firmas en el encaje y sticker en otro sitio: un solo dibujo del tamaño de todo el atlas (256x512)"""
    o = Image.new("RGBA", (256, 512), (0, 0, 0, 0)); y, h, *c = BAND["medicalLeg" + lv]; o.alpha_composite(shrink(raw(None, True, side, mirror), (W, h * 2)), (X0[side] + c[side == "R"] - CX[side], y * 2))
    r, w, h = ZONE[zone]; s = sticker(design).rotate(-7, Image.BICUBIC); o.alpha_composite(shrink(s.transpose(Image.FLIP_LEFT_RIGHT) if mirror else s, (w, h)), (ZU[side] - w // 2, r - h // 2)); return o

def compose(design, signed, side, mirror):
    im = raw(design, signed, side, mirror)
    # a la resolución con la que se ve de verdad (evita dientes de sierra al reducir) y de vuelta a 256 de ancho: el juego
    # hace la textura combinada tan ancha como la mayor de las dos, y así un atlas de 128 sube a 256
    pre = np.array(im.convert("RGBA")).astype(float); al = pre[..., 3:] / 255; pm = Image.merge("RGBA", [Image.fromarray(np.uint8(np.clip(x, 0, 255))) for x in (pre[..., 0] * al[..., 0], pre[..., 1] * al[..., 0], pre[..., 2] * al[..., 0], pre[..., 3])])
    lo = np.array(pm.resize((W, 64), Image.LANCZOS).resize((256, 128), Image.BICUBIC)).astype(float); a = np.maximum(lo[..., 3:], 1) / 255
    out = np.dstack([np.clip(lo[..., :3] / a, 0, 255), lo[..., 3:]]).astype(np.uint8); out[out[..., 3] < 4] = 0
    return Image.fromarray(out, "RGBA")

def main(mirror={"L": False, "R": False}):
    tex = os.path.join(MEDIA, "textures", "Prosthesis", "Decor"); dec = os.path.join(MEDIA, "clothing", "clothingDecals"); os.makedirs(tex, exist_ok=True); os.makedirs(dec, exist_ok=True)
    n = 0; done = set()
    for side in "LR":
        for design in [None] + STICKERS:
            for signed in (False, True):
                if not design and not signed: continue
                key = (design or "None") + ("_s" if signed else ""); compose(design, signed, side, mirror[side]).quantize(128, method=Image.FASTOCTREE).save(os.path.join(tex, "%s_%s.png" % (key, side)), optimize=True)
                for atlas, (y, h, *c) in BAND.items():
                    x = X0[side] + (c[side == "R"] - CX[side] if c else 0); assert 0 <= x <= 256 - W, (atlas, x)
                    n += 1; open(os.path.join(dec, "TOCD_%s_%s_%s.xml" % (atlas, side, key)), "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="utf-8"?>\n<clothingDecal>\n\t<texture>Prosthesis/Decor/%s_%s</texture>\n\t<x>%d</x>\n\t<y>%d</y>\n\t<width>%d</width>\n\t<height>%d</height>\n</clothingDecal>\n' % (key, side, x, y, W, h))
    def xml(name, t, x, y, w, h): assert min(x, y) >= 0 and x + w <= 256 and y + h <= 256, name; open(os.path.join(dec, name + ".xml"), "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="utf-8"?>\n<clothingDecal>\n\t<texture>Prosthesis/Decor/%s</texture>\n\t<x>%d</x>\n\t<y>%d</y>\n\t<width>%d</width>\n\t<height>%d</height>\n</clothingDecal>\n' % (t, x, y, w, h))
    for side in "LR":
        for (atlas, lv), ps in PLACES.items():
            for place, zone in ps:
                r, w, h = ZONE[zone]; k = w / 46; hh = h / 2 * H / 46
                for design in STICKERS:
                    n += 2; f = "%s%s%s_%s" % (design, lv or "Calf", zone, side); p = os.path.join(tex, f + ".png")
                    xml("TOCD_%s%s_%s_%s_%s" % (atlas, lv, side, design, place), "%s_%s" % (design, side), round(ZU[side] - (CX[side] - X0[side]) * k), round(r / 2 - hh / 2), round(W * k), round(hh))
                    if f not in done: done.add(f); full(design, side, lv, zone, mirror[side]).quantize(64, method=Image.FASTOCTREE).save(p, optimize=True)
                    xml("TOCD_%s%s_%s_%s_s_%s" % (atlas, lv, side, design, place), f, 0, 0, 256, 256)
    # grupo sin calcomanías: el juego elige una al azar del grupo al crear la prenda, y así no elige ninguna
    open(os.path.join(MEDIA, "clothing", "clothingDecals.xml"), "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="utf-8"?>\n<clothingDecals>\n\t<group>\n\t\t<name>%s</name>\n\t</group>\n</clothingDecals>\n' % GROUP)
    k = 0
    for f in glob.glob(os.path.join(MEDIA, "clothing", "clothingItems", "Prost*_*.xml")):
        if not re.match(r"Prost(Full)?_(Base\w+|(Peg|Mech|Medical|Cyber)Leg\w*)_[LR]\.xml$", os.path.basename(f)): continue
        s = open(f, encoding="utf-8").read(); s = re.sub(r"[ \t]*<m_DecalGroup>.*?</m_DecalGroup>\n", "", s); s = s.replace("    <m_MasksFolder>", "    <m_DecalGroup>%s</m_DecalGroup>\n    <m_MasksFolder>" % GROUP, 1); assert GROUP in s, f
        open(f, "w", encoding="utf-8", newline="\n").write(s); k += 1
    print(n, "calcomanías,", k, "prendas")
if __name__ == "__main__": main()
