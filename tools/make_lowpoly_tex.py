"""3.6.0: atlas de pixeles de los brazos low-poly (franjas de lowpoly_kit.ATLAS) y sus variantes de pintura. Tonos planos, como los de la portada
(TONE en hero_art/render_low.py). Cada franja lleva cuatro columnas: canto (mas claro), normal, sombra y hueco. Uso: python make_lowpoly_tex.py CARPETA_MEDIA"""
import os, re, sys, numpy as np
from PIL import Image
from lowpoly_kit import ATLAS, ZONE_T
from make_paint_variants import PAINTS
HERE = os.path.dirname(os.path.abspath(__file__)); TONE = eval(re.search(r"TONE = (dict\(.*?\]\))(?:;|\n|$)", open(os.path.join(HERE, "hero_art", "render_low.py"), encoding="utf-8").read())[1])
TONE.update(orange=[(168, 74, 22), (190, 88, 28), (203, 98, 34), (220, 116, 48)], hide=[(66, 42, 29), (84, 54, 37), (97, 63, 43), (116, 78, 54)], gun=[(104, 107, 111), (119, 122, 126), (130, 133, 137), (149, 152, 156)], poly=[(122, 160, 176), (128, 166, 182), (132, 170, 186), (138, 176, 192)], nail=[(222, 225, 226), (228, 231, 232), (232, 235, 236), (238, 240, 241)], grey=[(98, 104, 112), (112, 118, 126), (122, 128, 136), (138, 144, 152)], teal=[(28, 116, 120), (36, 136, 140), (44, 150, 152), (70, 174, 174)], rubber=[(50, 54, 60), (60, 64, 71), (68, 73, 80), (82, 87, 95)],
            steelb=[(112, 116, 118), (128, 132, 134), (138, 142, 144), (156, 160, 161)], rust=[(100, 84, 74), (116, 100, 89), (126, 109, 97), (140, 121, 107)], carbon=[(30, 31, 35), (37, 38, 43), (43, 45, 50), (52, 54, 60)])
WEAR = dict(orange=(112, 104, 98), white=(128, 127, 124), grey=(78, 82, 90), dark=(112, 115, 122), steel=(126, 82, 54), steelb=(128, 74, 44), rust=(122, 66, 36), iron=(104, 68, 46), brass=(96, 72, 36), gold=(96, 72, 34), leather=(110, 80, 60), wooda=(122, 82, 48), woodb=(98, 64, 38), chrome=(140, 146, 154), hose=(120, 84, 20))
SOCK = dict(pegArm="leather", knifeArm="leather", hookArm="leather", normalArm="leather", medicalArm="poly", cyberArm="carbon"); SHADE = (1.10, 1.0, .72, .46)
PAINTABLE = dict(pegArm=("wooda", "woodb"), knifeArm=("steel", "steelb"), hookArm=("steel", "steelb"), normalArm=("steel",), medicalArm=("poly",), cyberArm=("white",))
ZMAT = dict(pegLeg="wooda", medicalLeg="poly", cyberLeg="white")      # material de las zonas de muslo y espinilla
for _l, _a in (("pegLeg", "pegArm"), ("mechLeg", "normalArm"), ("medicalLeg", "medicalArm"), ("cyberLeg", "cyberArm")): SOCK[_l] = SOCK[_a]; PAINTABLE[_l] = PAINTABLE[_a]
GUN, MEDI = ("normalArm", "mechLeg"), ("medicalArm", "medicalLeg")
def noise(w, h, seed, sx, sy):                                 # ruido en bloques: manchas de pixeles alargadas
    r = np.random.default_rng(seed); acc = np.zeros((h, w))
    for k, amp in ((1, .45), (2, .8), (4, .5)): g = r.random((max(2, int(h * k / sy) + 1), max(2, int(w * k / sx) + 1))); acc += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), float) / 255
    return (acc - acc.min()) / np.ptp(acc)
def patch(mat, w, h, seed, name=""):
    T = np.array(TONE["gun" if name in GUN and mat == "steel" else mat], float); wood = mat.startswith("wood"); n = noise(w, h, seed, 18 if wood else 9, 2.2 if wood else 4); q = np.quantile(n, (.22, .58, .87)); out = T[np.digitize(n, q)]
    if mat in WEAR: m = noise(w, h, seed + 7, 7, 3); out[m > np.quantile(m, .982 if mat not in ("steel", "steelb", "iron", "rust") else (.80 if mat == "rust" else .965))] = WEAR[mat]
    if wood: out[::11] *= .80
    if mat == "rope": y, x = np.mgrid[:h, :w]; out *= np.where((x + y) % 5 < 2, .74, 1.)[..., None]
    if mat == "tape": out[::9] *= .86
    return out
def make(name, old=None):
    a = ATLAS[name]; W, H = a["size"]; im = np.zeros((H, W, 3)); s = zlib_(name)
    if old is not None: o = np.asarray(Image.open(old).convert("RGB"), float); im[:a["sock"][1]] = o[:a["sock"][1]]
    elif a["sock"][1]:
        h = a["sock"][1]; m = patch(SOCK[name], W, h, s)
        if SOCK[name] == "leather":                            # costuras del encaje
            for y in (5, h - 6): m[y] *= .7; m[y - 1, ::4] = m[y - 1, 1::4] = (176, 140, 98)
        if SOCK[name] == "carbon": y, x = np.mgrid[:h, :W]; m *= np.where(((x // 2 + y // 2) % 2) == 0, .9, 1.06)[..., None]
        if name in MEDI:                               # encaje de plastico: borde y agujeros de ventilacion
            m[-7:-5] *= .80
            for y0 in (43, 50):
                for x0 in range(4 + (y0 == 50) * 5, W - 3, 10): m[y0:y0 + 3, x0:x0 + 3] = (44, 62, 70); m[y0 + 3, x0:x0 + 3] *= 1.05
        im[:h] = m
    for z, (r0, r1) in a.get("zones", {}).items():
        mat = ZMAT[name]; h = r1 - r0; m = patch(mat, h, W, s + 500 + r0, name).transpose(1, 0, 2) if mat.startswith("wood") else patch(mat, W, h, s + 500 + r0, name)      # la veta a lo largo
        for k in range(5): m[k] *= .74 + .05 * k; m[-1 - k] *= .74 + .05 * k      # sombra junto a los bordes
        if name == "cyberLeg":                                 # ranuras negras de la carcasa, simetricas: la textura es la misma en las dos piernas
            t0, t1 = ZONE_T[z]; c, e = (305, 23) if z == "shin" else (139.5, 14.5); y0, y1 = (int(round((q - t0) / (t1 - t0) * h)) for q in (c - e, c + e))
            for q in (48, 82, 160, 200, 278, 312): x = int(round((.5 - q / 360) % 1 * W)); m[y0:y1, x - 2:x + 2] = TONE["black"][1]; m[y1, x - 2:x + 2] = TONE["white"][3]
        im[r0:r1] = m
    for k, (mat, (r0, r1)) in enumerate(a["rows"].items()):
        cw = W // 4
        for c, sh in enumerate(SHADE): im[r0:r1, c * cw:(c + 1) * cw] = patch(mat, cw, r1 - r0, s + k * 31 + c, name) * sh
    return np.clip(im, 0, 255)
def zlib_(n): import zlib; return zlib.crc32(n.encode()) % 100000
def paint(name, im, rgb):
    out = im.copy(); cw = im.shape[1] // 4; col = np.array(rgb, float)
    for mat in PAINTABLE[name]:
        r0, r1 = ATLAS[name]["rows"][mat]; ref = np.array(TONE["gun" if name in GUN and mat == "steel" else mat][1:3], float).mean() * (1.0 if mat != "steelb" else 1.04)
        for c, sh in enumerate(SHADE):
            z = im[r0:r1, c * cw:(c + 1) * cw]; rel = z.mean(-1, keepdims=True) / (ref * sh); chip = rel < .80            # donde la pieza esta desconchada asoma el material
            rel = 1 + (np.clip(rel, .8, 1.2) - 1) * (1.6 if sum(rgb) < 450 else 1.0); out[r0:r1, c * cw:(c + 1) * cw] = np.where(chip, z, (col + (14 if sum(rgb) < 200 else 0)) * rel * sh)
    for r0, r1 in ATLAS[name].get("zones", {}).values(): z = im[r0:r1]; rel = z.mean(-1, keepdims=True) / np.array(TONE[ZMAT[name]][1:3], float).mean(); out[r0:r1] = np.where(rel < (.34 if ZMAT[name] == "wooda" else .55), z, (col + (14 if sum(rgb) < 200 else 0)) * (1 + (rel - 1) * (1.4 if sum(rgb) < 450 else 1.0)))
    if name in MEDI: h = ATLAS[name]["sock"][1]; z = im[:h]; rel = z.mean(-1, keepdims=True) / np.array(TONE["poly"][1:3], float).mean(); out[:h] = np.where(rel < .7, z, col * rel)
    return np.clip(out, 0, 255)
if __name__ == "__main__":
    D = os.path.join(sys.argv[1], "textures", "Prosthesis"); sv = lambda a, p: Image.fromarray(a.astype(np.uint8)).convert("RGBA").save(p, optimize=True); os.makedirs(os.path.join(D, "Paint"), exist_ok=True)
    for n in ATLAS:
        im = make(n if n != "hookArm" else "knifeArm"); sv(im, os.path.join(D, n + ".png"))
        if n in PAINTABLE: [sv(paint(n, im, rgb), os.path.join(D, "Paint", "%s_%s.png" % (n, c.lower()))) for c, rgb in PAINTS]
    print("atlas", len(ATLAS))
