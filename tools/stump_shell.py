"""cuanto sobresale el munon del tobillo de la capa del zapato. python stump_shell.py"""
import json, os, numpy as np, build_assets as BA, pzx, re
from lowpoly_legs import surf
rd = lambda f: (lambda m: (np.array(m["verts"], float) * 1000, np.array([list(x) for x in m["faces"]])))(pzx.read_mesh(BA.find_mesh(pzx.parse(f))))
def orient(Q): g = Q.mean(1); g = (g - np.array([g[np.abs(g[:, 1] - y) < 40].mean(0) for y in g[:, 1]])) * [1, 0, 1]; return Q if (np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) * g).sum() > 0 else Q[:, ::-1]
if __name__ == "__main__":
    A = "../stage/TheOnlyCurePlus/42/media"; T = "../stage/TheOnlyCurePlusTombBody/42/media"
    for R in (A, T):
        for sx in ("Male", "Female"):
            for sd in "RL":
                V, F = rd("%s/models_X/Shoes/ShoeShellH_%s_%s.X" % (R, sd, sx)); Q = orient(V[F]); o = []
                for x in ("Amputation_Foot_%s" % sd, "StumpLook_Foot_%s_N" % sd):
                    f = A + "/clothing/clothingItems/%s.xml" % x
                    if not os.path.exists(f): continue
                    m = re.search("m_%sModel>([^<]+)<" % sx, open(f).read()).group(1).replace("\\", "/"); m = m.replace("media/", "").replace("models_X/", ""); m = m if m.lower().endswith(".x") else m + ".X"; p = next(q + "/models_X/" + m for q in (R, A) if os.path.exists(q + "/models_X/" + m))
                    P, PF = rd(p); P = np.vstack([P, P[PF].mean(1)]); P = P[P[:, 1] < 150]; d = surf(P, Q)[0]; o.append((os.path.basename(m), "t %d-%d" % (500 - P[:, 1].max(), 500 - P[:, 1].min()), "max %.1f en t%d" % (d.max(), 500 - P[d.argmax(), 1]), int((d > 0).sum()), len(d)))
                print(os.path.basename(os.path.dirname(os.path.dirname(R)))[-9:], sx, sd, o)
