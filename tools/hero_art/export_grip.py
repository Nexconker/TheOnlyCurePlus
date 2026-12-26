"""Brazo cyber con agarre 'de verdad' (solo para la imagen): cada falange se cierra tangente al mango y el pulgar cruza por delante.
-> out/hero/scene/ctx_armg.json. Variables: DZERO (mango hacia los nudillos, mm), TAU (inclinacion en la palma), TILT (muneca), VIEW (giro de camara hacia el pulgar)"""
import os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(T, "hero_art", "export_ctx.py"), encoding="utf-8").read(); exec(compile(s[:s.index("# --- amputacion")], os.path.join(T, "hero_art", "y.py"), "exec"))
E_ = lambda k, d: float(os.environ.get(k, d)); unit = lambda v: v / np.linalg.norm(v)
# ---------- malla de la mano en reposo (mm), por piezas
m = P.pzx.read_mesh(__import__("render_icons").find_mesh(P.pzx.parse(os.path.join(MX, "Prosthesis", "headCyberHand_R_M.X"))))
V = np.array(m["verts"], float) * 1000; F = np.array([list(f) for f in m["faces"]], int); off = {sk["bone"]: np.array(sk["offset"], float).reshape(4, 4) for sk in m["skin"]}
fore = np.zeros(len(V), bool)
for sk in m["skin"]:
    if "Forearm" in sk["bone"]:
        for vi, w in zip(sk["indices"], sk["weights"]): fore[vi] |= w > .5
key = {}; idx = np.array([key.setdefault(tuple(np.round(v / 1000, 5)), len(key)) for v in V]); par = list(range(len(key)))
def fd(a):
    while par[a] != a: a = par[a]
    return a
for f in F:
    for j in f[1:]: par[fd(idx[j])] = fd(idx[f[0]])
comp = np.array([fd(i) for i in idx]); parts = [np.where(comp == c)[0] for c in np.unique(comp)]
def near(p): return min(parts, key=lambda s: np.linalg.norm(V[s].mean(0) - p))
FING = [[(-452.4, 703.5, 5.4), (-459, 701.4, 4.7), (-465.8, 699.6, 4.1), (-472, 696.6, 3.3), (-478.3, 693.9, 2.4), (-484.1, 690, 2)],
        [(-452.7, 705.3, 20.5), (-459.9, 703.1, 19.7), (-466.9, 701, 18.8), (-474.1, 697.8, 18.2), (-480.8, 694.7, 17.6), (-487.3, 690.5, 16.9)],
        [(-452.9, 707, 35.7), (-459.7, 704.9, 34.9), (-466.6, 703.2, 34.5), (-472.9, 700, 33.6), (-479.6, 697.4, 33), (-485.4, 693.1, 32.2)],
        [(-453.2, 708.8, 50.9), (-458.8, 707.1, 50.4), (-464.3, 705.7, 49.7), (-469.7, 703, 49.1), (-475, 700.9, 48.5), (-479.8, 697.5, 48)]]
THUMB = [(-427.7, 713.5, 14.4), (-431.6, 710.4, 8.4), (-435.7, 707.2, 2.4), (-440.5, 703.1, .1), (-445.2, 699, -2.2), (-448.9, 695.4, -2)]
d = unit(np.array([-.93, -.37, 0])); n = np.array([-d[1], d[0], 0]); n = n if n[1] < 0 else -n; z = np.array([0, 0, 1.]); K0 = np.array([-452.8, 706.2, 0])
palm = near((-419, 721.6, 31.4)); q = V[palm] - K0; sel = (q @ d > -26) & (q @ d < 2); pn = np.quantile(q[sel] @ n, .97); print("palma n", pn.round(1))
HK = E_("HK", .86); RH, RF = 11.4 * HK, E_("RF", 5.2); R = RH + RF; TAU = np.radians(E_("TAU", 12)); D0 = E_("DZERO", -4); N0 = pn + RH - E_("SINK", 2.2)
cen = lambda zz: np.array([D0 + np.tan(TAU) * (27 - zz), N0])                 # centro del mango en (d, n) a la altura zz
def frame(a, p): p = unit(p - a * (p @ a)); return np.array([a, p, np.cross(a, p)])
NEW = V.copy()
def place(s, c0, F0, c1, F1, sc=1.0, wd=1.0):
    q = (V[s] - c0) @ F0.T; q[:, 0] *= sc; q[:, 1:] *= wd; NEW[s] = q @ F1 + c1
def chain(pts, side, scale, zs, pal0, wd=1.0):
    pts = [np.array(p, float) for p in pts]; S = [near(p) for p in pts]; pts = [V[s].mean(0) for s in S]
    J = [pts[0], pts[2], pts[4], pts[4] + unit(pts[5] - pts[4]) * (np.linalg.norm(pts[5] - pts[4]) * 1.9)]; L = [np.linalg.norm(J[i + 1] - J[i]) * scale for i in range(3)]
    P_ = pts[0].copy(); Q = [P_]
    for i in range(3):
        zc = zs[i]; w = P_ - K0; p2 = np.array([w @ d, w @ n]); C = cen(zc); dz = zc - P_[2]; l = np.sqrt(max(L[i] ** 2 - dz ** 2, 4)); v = C - p2; D = np.linalg.norm(v); ph = np.arctan2(v[1], v[0]); RR = R * side[1]
        an = ph - side[0] * np.arcsin(min(1, RR / D)); P_ = P_ + d * np.cos(an) * l + n * np.sin(an) * l + z * dz; Q.append(P_)
    print("puntas", [(round(float((x - K0) @ d), 1), round(float((x - K0) @ n), 1), round(float(x[2]), 1)) for x in Q])
    for i in range(3):
        a0, a1 = unit(J[i + 1] - J[i]), unit(Q[i + 1] - Q[i]); mid = (Q[i] + Q[i + 1]) / 2; C = cen(mid[2]); toC = K0 + d * C[0] + n * C[1] + z * mid[2] - mid
        F0, F1 = frame(a0, pal0), frame(a1, toC)
        place(S[2 * i + 1], J[i], F0, Q[i], F1, scale, wd)                         # falange
        if i < 2: place(S[2 * i + 2], pts[2 * i + 2], F0, Q[i + 1], F1, 1, wd)      # articulacion
for f_ in FING:
    zz = f_[0][2]; chain(f_, (1, 1.0), E_("FL", 1.36), [zz * E_("ZC", .92) + 1.6] * 3, n, E_("FW", 1.3))
# pulgar con las piezas del propio modelo, en postura anatomica: metacarpo desde la muneca, falange hacia la camara y punta en diagonal sobre los dedos
SM = lambda v: K0 + d * v[2] - n * v[1] + z * (28 - v[0])          # (x lado pulgar, y fondo, z arriba) mm desde los nudillos -> malla
TH = [np.array([float(x) for x in t.split(",")]) for t in os.environ.get("TH", "19,-5,-52 34,-20,-30 28,-49.5,-15.5 9,-53.5,1").split()]; TWD = [float(x) for x in os.environ.get("TWD", "1.3,1.5,1.4").split(",")]
pts = [np.array(p, float) for p in THUMB]; S = [near(p) for p in pts]; pts = [V[s_].mean(0) for s_ in S]; J = [pts[0], pts[2], pts[4], pts[4] + unit(pts[5] - pts[4]) * (np.linalg.norm(pts[5] - pts[4]) * 1.9)]; Q = [SM(v) for v in TH]; pal = unit(n * .6 - z * .8)
for i in range(3):
    a0, a1 = unit(J[i + 1] - J[i]), unit(Q[i + 1] - Q[i]); mid = (Q[i] + Q[i + 1]) / 2; C = cen(mid[2]); toC = K0 + d * C[0] + n * C[1] + z * mid[2] - mid; F0, F1 = frame(a0, pal), frame(a1, toC)
    place(S[2 * i + 1], J[i], F0, Q[i], F1, np.linalg.norm(Q[i + 1] - Q[i]) / np.linalg.norm(J[i + 1] - J[i]), TWD[i])
    if i < 2: place(S[2 * i + 2], pts[2 * i + 2], F0, Q[i + 1], F1, TWD[i + 1], TWD[i + 1])
for s_ in (S[0], S[1]): NEW[s_] = SM(np.array([5, 0, -45])) + (V[s_] - V[s_].mean(0)) * .2      # piezas del metacarpo: escondidas, las sustituye la base facetada
UV = np.array(m["uvs"], float); lo_, hi_ = UV[S[5]].min(0), UV[S[5]].max(0); UV[S[5], 1] = .20 + (UV[S[5], 1] - lo_[1]) / max(hi_[1] - lo_[1], 1e-6) * .06    # punta del pulgar en blanco para que se lea
# base del pulgar: prisma facetado que nace dentro de la palma, como el resto del modelo
def facet(P_, R_, sides=7):
    P_ = [np.array(p_, float) for p_ in P_]; vs, fs, us = [], [], []; up = np.array([.2, -1., .1])
    for i, (c, (ra, rb)) in enumerate(zip(P_, R_)):
        t = unit(P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]); b1 = unit(np.cross(t, up)); b2 = np.cross(b1, t)
        for k_ in range(sides): g = 2 * np.pi * (k_ + .5) / sides; vs.append(SM(c + b1 * np.cos(g) * ra + b2 * np.sin(g) * rb)); us.append((k_ / sides, .2 + .05 * i))
    for i in range(len(P_) - 1):
        for k_ in range(sides): a_, b_ = i * sides + k_, i * sides + (k_ + 1) % sides; fs.append([a_, b_, b_ + sides, a_ + sides])
    fs += [list(range(sides))[::-1], [(len(P_) - 1) * sides + k_ for k_ in range(sides)]]; return np.array(vs), [[f[0], f[i], f[i + 1]] for f in fs for i in range(1, len(f) - 1)], np.array(us)
THV, THF, THU = facet([(8, -1, -58), (16, -6, -50), (26, -13, -39), TH[1] + (TH[1] - np.array([26, -13, -39])) * -.12], [(6, 7), (10.5, 10.5), (10.5, 10), (7.6, 7.4)])
# ---------- pose del brazo
W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0); U = W["Bip01_R_UpperArm"][3, :3] * 10; U = np.array([U[0], U[2], U[1]])
ik(W, "R", U + np.array([.10, -.15, 2.62]), U + np.array([-3, -.6, 1])); H = "Bip01_R_Hand"; hn = [b for b in W if "_R_" in b and any(x in b for x in ("Hand", "Finger", "Thumb"))]
# mano alineada con el antebrazo (d = eje de los dedos hacia arriba), luego ladeada en el plano de la camara
MH = lambda: (off[H] @ W[H])[:3, :3]
fa = unit(W[H][3, :3] - W["Bip01_R_Forearm"][3, :3]); rot_about(W, hn, W[H][3, :3].copy(), align(d @ MH(), unit(fa + np.array([0, .25, 0]))))
nP = n @ MH(); tP = -z @ MH(); az = np.arctan2(nP[0], -nP[2]); a2 = np.arctan2(tP[0], -tP[2]); dlt = (a2 - az + np.pi) % (2 * np.pi) - np.pi; az += np.sign(dlt) * np.radians(E_("VIEW", 4))
view = np.array([np.sin(az), 0, -np.cos(az)]); f = np.radians(E_("TILT", 30)); Kx = np.array([[0, -view[2], view[1]], [view[2], 0, -view[0]], [-view[1], view[0], 0]])
for sg in (1, -1):                                                                  # el lado que sube la cabeza del hacha
    Rr = np.eye(3) + np.sin(sg * f) * Kx + (1 - np.cos(f)) * Kx @ Kx
    if (Rr @ tP)[1] > tP[1]: break
rot_about(W, hn, W[H][3, :3].copy(), Rr)
M = off[H] @ W[H]; app = lambda X: (np.hstack([X / 1000, np.ones((len(X), 1))]) @ M)[:, :3]
hv = app(NEW); hv[fore] = (np.hstack([V / 1000, np.ones((len(V), 1))]) @ (off["Bip01_R_Forearm"] @ W["Bip01_R_Forearm"]))[fore][:, :3]
# ---------- hacha: eje local +y -> hacia el pulgar; filo (-z local) -> hacia los nudillos
axe = held("weapons/2handed/FireAxe.X", "weapons/2handed/FireAxe.png", {"Bip01_Prop1": np.eye(4)}); a = np.asarray(axe["v"]) * 1000
json.dump(dict(v=np.asarray(axe["v"]).tolist(), f=[list(map(int, f)) for f in axe["f"]], uv=np.asarray(axe["uv"]).tolist()), open(os.path.join(P.OUT, "axe_src.json"), "w"))
hd = a[:, 1] < 290; a[hd, 0] = .3 + (a[hd, 0] - .3) * HK; a[hd, 2] = 2.7 + (a[hd, 2] - 2.7) * HK      # mango un poco mas fino
u = unit(-z * np.cos(TAU) + d * np.sin(TAU)); e = unit(d - u * (d @ u)); xl = np.cross(u, -e); G = np.array([.3, E_("GY", 160), 2.7]); c_ = cen(27); C3 = K0 + d * c_[0] + n * c_[1] + z * 27
if np.linalg.det(np.array([xl, u, -e])) < 0: xl = -xl
axe["v"] = app((a - G) @ np.array([xl, u, -e]) + C3)
ms = [("pros", P.posed_x(os.path.join(MX, "Prosthesis", "baseCyberUpper_R_M.X"), ptex("Cyber"), W)), ("pros", {"v": hv, "f": F, "uv": UV, "tex": ptex("CyberHand")}), ("pros", {"v": app(THV), "f": THF, "uv": THU, "tex": ptex("CyberHand")}), ("axe", axe)]
do("armg", W, ms); j = os.path.join(P.OUT, "ctx_armg_bones.json"); b = json.load(open(j)); b["_az"] = float(np.degrees(az)); json.dump(b, open(j, "w")); print("az", np.degrees(az).round(1))
