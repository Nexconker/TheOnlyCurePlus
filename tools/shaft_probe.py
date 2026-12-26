"""cuanto sobresale cada protesis de la pierna original, por altura t (positivo = fuera del cuerpo)"""
import json, numpy as np, sys
from lowpoly_kit import _N
import build_assets as BA, pzx, export_sections as ES
SRC = json.load(open("out/sect_legs.json"))
for key in ("Male/R", "Female/R"):
    src = SRC[key]; o = np.array(src["o"]); B = np.array([src["axis"], src["front"], src["down"]], float); b = BA.load_body(key.split("/")[0]); V = np.array(b["verts"], float); F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)]); F = F[(V[F][:, :, 0].mean(1) * src["out"] > .002) & (V[F][:, :, 1].mean(1) < .33)]
    print(key)
    for n in ("mechLeg", "medicalLeg", "cyberLeg"):
        for lv in ("Ankle", "", "Thigh"):
            m = pzx.read_mesh(BA.find_mesh(pzx.parse("out/lp/media/models_X/Prosthesis/%s%s_R_%s.X" % (n, lv, key[0])))); PV, PF = np.array(m["verts"], float), np.array([list(x) for x in m["faces"]]); r = []
            for t in (270, 290, 310, 330, 350, 370, 390, 405, 415, 425, 440, 455, 470, 485, 497):
                z, e = ES.section(V, F, src, t + .013), ES.section(PV, PF, src, t + .013); r.append("%5.1f" % ((np.array(e) @ _N.T).max(0) - (np.array(z) @ _N.T).max(0)).max() if z and e else "  -  ")
            print("  %-14s" % (n + lv), *r)
