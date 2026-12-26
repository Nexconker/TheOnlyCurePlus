"""Prueba (no es del mod): zapato del juego sobre la protesis con pie. El cuerpo se deja ver SOLO donde llega el calzado y la protesis pierde el pie. python shoe_demo.py"""
import json, sys, numpy as np
_S = sys.argv[1:]; sys.argv = sys.argv[:1]
import build_assets as BA, sim_clothes as SC
from lowpoly_legs import UNDER
from PIL import Image
ST = "out/lp/media"; SEX, SD = (_S[0] if _S else "Male"), "R"; b = BA.load_body(SEX); src = json.load(open("out/sect_legs.json"))["%s/%s" % (SEX, SD)]; o = np.array(src["o"]); B = np.array([src["axis"], src["front"], src["down"]], float); sg = src["out"]
V = np.array(b["verts"], float); T = (V - o) @ B.T * 1000; uv = np.array(b["uvs"], float); N = SC.N; F0 = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)]); leg = (V[F0][:, :, 0].mean(1) * sg > .002) & (T[F0][:, :, 0].mean(1) > 90)
SC.MOD = ST; P = SC.media
def tex(p): import os; f = os.path.join(BA.PZ, "textures", p + ".png"); return np.array(Image.open(f).convert("RGBA").resize((N, N), 0), float) / 255
def zone(top):                                                    # mascara: texeles de esta pierna por debajo de la altura "top"
    m = np.zeros((N, N))
    for f in F0[leg]:
        n = 24
        for i in range(n + 1):
            for j in range(n + 1 - i):
                w = np.array([n - i - j, i, j]) / n
                if w @ T[f][:, 0] > top: u, v = w @ uv[f] % 1; m[min(N - 1, int(v * N)), min(N - 1, int(u * N))] = 1
    return m
body = lambda cut: (np.ones((N, N)) - zone(cut)).clip(0, 1)
ATL = dict(pegLeg="pegLeg", mechLeg="mechLeg", medicalLeg="medicalLeg", cyberLeg="cyberArm")
def load(n, lv):
    import os; f = os.path.join(ST, "models_X", "Prosthesis", "%s%s_%s_%s.X" % (n, lv, SD, SEX[0])); m = SC.pzx.read_mesh(BA.find_mesh(SC.pzx.parse(f))); t = os.path.join(ST, "textures", "Prosthesis", ATL[n] + ".png"); tx = np.array(Image.open(t).convert("RGBA").resize((N, N), 0), float) / 255
    return np.array(m["verts"], float), np.array([tuple(x) for x in m["faces"]]), np.array(m["uvs"], float), tx
rows = []; skin = tex("Body/%sBody02" % SEX + ""); SH = [("(sin zapato)", None, 0), ("Trainers_White", "Trainers_White", 417), ("Sneakers", "Sneakers", 384), ("ArmyBoots", "ArmyBoots", 346), ("CowboyBoots", "CowboyBoots_Brown", 276)]
for n in ("mechLeg", "medicalLeg", "cyberLeg"):
    for lv, cut in (("Ankle", 425), ("", 250)):
        C = []
        for lab, s, top in SH:
            ch = skin.copy(); vis = body(cut); v, f, u, tx = load(n, lv); t = (v - o) @ B.T * 1000
            if s:
                sh = tex("clothes/shoes_socks_textres/" + s); a = sh[..., 3:]; ch[..., :3] = sh[..., :3] * a + ch[..., :3] * (1 - a); vis = np.maximum(vis, zone(200) * (sh[..., 3] > .5)); lim = 421 if lv == "" else (421 if top > 400 else 0)
                if lv == "Ankle" and top < 400: v, f, u, tx = load(n, lv + "Under")            # la bota tapa el brazalete
            ch[..., 3] = vis; M = [(V, F0, uv, ch), (v, f, u, tx)]; C.append(SC.draw(M, "left3" if SD == "L" else "right3", (o[0] * .6 + .05, .16, .42), 300))
        rows.append(("%s %s   |  %s" % (n, lv or "Calf", "   ".join(x[0] for x in SH)), C))
SC.sheet("out/lp/shoe_demo2_%s.png" % SEX, rows)
