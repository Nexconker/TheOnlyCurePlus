"""la protesis no puede atravesar la capa real del zapato (ShoeShellH): distancia de cada vertice y centro de cara a la superficie. python shell_probe.py [tomb] [R]"""
import json, os, sys, numpy as np
TB = "tomb" in sys.argv; ON = "R" if "R" in sys.argv else "RL"; sys.argv = sys.argv[:1]
import build_assets as BA, pzx
from lowpoly_legs import surf
SRC = json.load(open("out/sect_legs%s.json" % ("_tomb" if TB else ""))); PM = "out/lp/media" + ("_tomb" if TB else ""); ST = "../stage/TheOnlyCurePlus%s/42/media" % ("TombBody" if TB else ""); bad = 0
def rd(f): m = pzx.read_mesh(BA.find_mesh(pzx.parse(f))); return np.array(m["verts"], float) * 1000, np.array([list(x) for x in m["faces"]])
for sex in ("Male", "Female"):
    for sd in ON:
        SV, SF = rd("%s/models_X/Shoes/ShoeShellH_%s_%s.X" % (ST, sd, sex)); Q = SV[SF]; g = Q.mean(1); g = (g - np.array([g[np.abs(g[:, 1] - y) < 40].mean(0) for y in g[:, 1]])) * [1, 0, 1]
        if (np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) * g).sum() < 0: Q = Q[:, ::-1]
        O = {}
        for n in ("mechLeg", "medicalLeg", "cyberLeg"):
            for lv in ("AnkleUnder", "", "Thigh"):
                f = "%s/models_X/Prosthesis/%s%s_%s_%s.X" % (PM, n, lv, sd, sex[0]); PV, PF = rd(f); P = np.vstack([PV, PV[PF].mean(1)]); P = P[(P[:, 1] < 500 - 268) & (P[:, 1] > 6)]; d = np.concatenate([surf(q, Q)[0] for q in np.array_split(P, max(1, len(P) // 1500))]); m = d > .2
                if m.any(): i = d.argmax(); O[n + lv] = (round(float(d[i]), 1), "t%d" % (500 - P[i, 1]), int(m.sum())); bad += 1
        print("tomb" if TB else "normal", sex, sd, O or "ok")
print("mal:", bad)
