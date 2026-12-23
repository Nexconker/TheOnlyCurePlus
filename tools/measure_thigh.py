"""3.5.0: contorno real del muslo alrededor del eje del hueso, visto DESDE el fémur, en reposo y en varias posturas de marcha
(el encaje va rígido al hueso; la piel de la ingle y la nalga se reparte con la pelvis y se mueve respecto a él).
Escribe out/fit_thigh.json {van|tomb: {sexo: {lado: {c:[x,z], ys:[...], rest:[[r]*N], walk:[[r]*N]}}}}. python measure_thigh.py"""
import os, sys, json, math
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, build_assets as BA, pose_x as P, export_fit_tomb_shim as T
N = 84; YS = [round(.38 + .005 * i, 3) for i in range(24)]
def clip(n): return P.load_clip(os.path.join(P.ANIMS, "Bob", n))
def poses():
    out = []
    for n, k in (("Bob_Idle.X", 1), ("Bob_Walk.X", 6), ("Bob_Run.X", 6)):
        c = clip(n); D = max(q[-1][0] for kk in c["keys"].values() for q in kk.values())
        out += [P.worlds_at(c, D * i / k, False) for i in range(k)]
    return out
POSES = poses(); ang = np.arange(N) * 2 * math.pi / N; DX, DZ = np.cos(ang), np.sin(ang)
def section(v, faces, y, c):
    t = v[faces]; d = t[:, :, 1] - y; m = (d.min(1) < 0) & (d.max(1) >= 0); t, d = t[m], d[m]; A, B = [], []
    for tri, h in zip(t, d):
        p = [tri[i] + (tri[j] - tri[i]) * (h[i] / (h[i] - h[j])) for i, j in ((0, 1), (1, 2), (2, 0)) if (h[i] < 0) != (h[j] < 0)]
        if len(p) == 2: A.append(p[0][[0, 2]] - c); B.append(p[1][[0, 2]] - c)
    r = np.zeros(N)
    if not A: return r
    A, B = np.array(A), np.array(B); E = B - A
    for s in range(N):
        den = DX[s] * E[:, 1] - DZ[s] * E[:, 0]; ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1)
        tt = (A[:, 0] * E[:, 1] - A[:, 1] * E[:, 0]) / den; u = (A[:, 0] * DZ[s] - A[:, 1] * DX[s]) / den
        g = ok & (tt > 0) & (u >= -1e-6) & (u <= 1 + 1e-6)
        if g.any(): r[s] = tt[g].max()
    return r
MODS = r"C:\Users\nexco\Zomboid\mods"
def stump(kind, sex, side):
    """El muñón (otra malla) también asoma: se mide junto con el cuerpo."""
    m = P.pzx.read_mesh(P.find_mesh(P.pzx.parse(os.path.join(MODS, "TheOnlyCurePlus" + ("TombBody" if kind == "tomb" else ""), "42", "media", "models_X", "Amputation", "Amputation_%s_UpperLeg_%s.X" % ({"L": "Left", "R": "Right"}[side], sex)))))
    v = np.array(m["verts"], float); w = [[] for _ in v]; off = {}
    for sk in m["skin"]:
        off[sk["bone"]] = list(sk["offset"])
        for i, x in zip(sk["indices"], sk["weights"]): w[i].append((sk["bone"], x))
    return v, np.array([list(f) for f in m["faces"]], int), w, off
res = {}
for kind in ("van", "tomb"):
    res[kind] = {}
    for sex in ("Male", "Female"):
        b = BA.load_body(sex); b = T.tomb_only(b) if kind == "tomb" else b; V = np.array(b["verts"], float); res[kind][sex] = {}
        F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)], int); wt = [sorted(w.items(), key=lambda t: -t[1])[:4] for w in b["weights"]]
        for side, o in (("L", 1), ("R", -1)):
            th = "Bip01_%s_Thigh" % side
            if BA.bone_frame(b["offsets"], th)[0][0] * o < 0: o = -o
            cx = V[F].mean(1); f = F[(cx[:, 0] * o > -.002) & (cx[:, 1] > .3) & (cx[:, 1] < .62)]; f = f[[not any("Hand" in k or "arm" in k.lower() or "Finger" in k for i in t for k in b["weights"][i]) for t in f]]
            c = np.zeros(2)
            for _ in range(4):                       # centro = mitad de la caja del corte a y = .41
                r = section(V, f, .41, c if c.any() else V[f].reshape(-1, 3)[:, [0, 2]].mean(0)); c = c if c.any() else V[f].reshape(-1, 3)[:, [0, 2]].mean(0)
                c = c + np.array([(DX * r).max() + (DX * r).min(), (DZ * r).max() + (DZ * r).min()]) / 2
            sv, sf, sw, so = stump(kind, sex, side); rest = np.array([np.maximum(section(V, f, y, c), section(sv, sf, y, c)) for y in YS]); walk = rest.copy()
            for W in POSES:
                M = np.linalg.inv(np.array(b["offsets"][th], float).reshape(4, 4) @ W[th]); v = P.skin(V, wt, b["offsets"], W); v = (np.c_[v, np.ones(len(v))] @ M)[:, :3]
                q = P.skin(sv, sw, so, W); q = (np.c_[q, np.ones(len(q))] @ M)[:, :3]; walk = np.maximum(walk, np.array([np.maximum(section(v, f, y, c), section(q, sf, y, c)) for y in YS]))
            res[kind][sex][side] = {"c": c.round(5).tolist(), "ys": YS, "rest": rest.round(5).tolist(), "walk": walk.round(5).tolist()}
            i = [YS.index(y) for y in (.395, .41, .425, .44, .47)]; s = [0, 21, 42, 63]
            print(kind, sex, side, "c", c.round(3), "| rest (x+,z+,x-,z-):", *[rest[k][s].round(3).tolist() for k in i], "| marcha-reposo mm:", *[((walk[k] - rest[k])[s] * 1750).round(0).astype(int).tolist() for k in i])
json.dump(res, open(os.path.join(HERE, "out", "fit_thigh.json"), "w"))
