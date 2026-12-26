"""Las dos opciones con zapatos (capa ShoeShell real del mod): ver el zapato / ver el pie de la protesis. python shoe_opts.py [tomb]"""
import json, os, sys, numpy as np
TB = "tomb" in sys.argv; sys.argv = sys.argv[:1]
import build_assets as BA, sim_clothes as SC
from PIL import Image
PM = "out/lp/media" + ("_tomb" if TB else ""); ST = "../stage/TheOnlyCurePlus%s/42/media" % ("TombBody" if TB else ""); N = SC.N; SRC = json.load(open("out/sect_legs%s.json" % ("_tomb" if TB else "")))
def tx(f): return np.array(Image.open(f).convert("RGBA").resize((N, N), 0), float) / 255
def mdl(f): m = SC.pzx.read_mesh(BA.find_mesh(SC.pzx.parse(f))); return np.array(m["verts"], float), np.array([tuple(x) for x in m["faces"]]), np.array(m["uvs"], float)
def clip(V, F, uv, sg, y):                                         # como la mascara del juego: corte recto a la altura del munon
    v, f, u = [], [], []
    for g in F:
        C = [(V[i], uv[i]) for i in g]
        if V[g][:, 0].mean() * sg > .002 and V[g][:, 1].max() < .55:
            Q = []
            for a, b in zip(C, C[1:] + C[:1]):
                da, db = a[0][1] - y, b[0][1] - y
                if da >= 0: Q.append(a)
                if da * db < 0: w = da / (da - db); Q.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
            C = Q
        n = len(v); v += [c[0] for c in C]; u += [c[1] for c in C]; f += [(n, n + j, n + j + 1) for j in range(1, len(C) - 1)]
    return np.array(v), np.array(f), np.array(u)
rows = []
for sex in ("Male", "Female"):
    if TB: import make_stump_look as K, make_tomb_stumps as MT; b = MT.tomb_body(sex)
    else: b = BA.load_body(sex)
    V, uv = np.array(b["verts"], float), np.array(b["uvs"], float); F = np.array([f for f in b["faces"] if TB or not BA.face_is_hidden(b, f)]); src = SRC[sex + "/R"]; sg = src["out"]; skin = tx(BA.PZ + "/textures/Body/%sBody02.png" % sex)
    for n, atl in (("mechLeg", "mechLeg"), ("medicalLeg", "medicalLeg"), ("cyberLeg", "cyberLeg")):
        for lv, cut in (("Ankle", 425), ("", 250)):
            C = []
            for shoe, tall in (("Trainers_Blue", 0), ("ArmyBoots", 1), ("CowboyBoots_Brown", 1)):
                st = tx(BA.PZ + "/textures/clothes/shoes_socks_textres/" + shoe + ".png"); a = st[..., 3:]; body = skin.copy(); body[..., :3] = st[..., :3] * a + body[..., :3] * (1 - a)
                CV, CF, CU = clip(V, F, uv, sg, .5 - cut / 1000); pt = tx("out/lp/media/textures/Prosthesis/%s.png" % atl)
                for show in (1, 0):
                    p = mdl("%s/models_X/Prosthesis/%s%s%s_R_%s.X" % (PM, n, lv, "Under" if show and tall and lv else "", sex[0])); M = [(CV, CF, CU, body), (*p, pt)]
                    if show: M.append((*mdl("%s/models_X/Shoes/ShoeShellH_R_%s.X" % (ST, sex)), st))
                    C.append(SC.draw(M, "right3", (src["o"][0] * .6 + .05, .16, .42), 230))
            rows.append(("%s  %s   |  zapatilla: ver zapato / ver pie    bota militar: ver zapato / ver pie    bota vaquera: ver zapato / ver pie" % (sex, n + lv), C))
SC.sheet("out/lp/shoe_opts%s.png" % ("_tomb" if TB else ""), rows)
