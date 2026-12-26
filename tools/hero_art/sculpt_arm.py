"""Mano, antebrazo y hacha en alta resolucion SOLO para el render (no son los modelos del mod). SDF -> malla con OpenVDB.
blender -b -P hero_art/sculpt_arm.py -- [voxel_mm]   -> out/hero/scene/armhq.npz
Marco de la mano (mm): x = derecha de la imagen (lado del pulgar), y = hacia el fondo, z = arriba (dedos). Origen: nudillos."""
import sys, os, numpy as np
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; VX = float(a[0]) if a else .5
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = {}
A = lambda *v: np.array(v, float); un = lambda v: v / np.linalg.norm(v)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rcone(p, a, b, r1, r2):
    ba = b - a; t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(p - (a + t[..., None] * ba), axis=-1) - (r1 + (r2 - r1) * t)
def loc(p, o, F): return (p - o) @ F.T                         # F filas = ejes locales
def tbox(q, L0, L1, w0, w1, h0, h1, rr=.62, re=1.0):            # caja redondeada que se afina: q = (t, u, v)
    t = np.clip((q[..., 0] - L0) / (L1 - L0), 0, 1); w, h = w0 + (w1 - w0) * t, h0 + (h1 - h0) * t; r = np.minimum(w, h) * rr
    dx, dy = np.abs(q[..., 1]) - w + r, np.abs(q[..., 2]) - h + r; d2 = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
    return smax(d2, np.maximum(L0 - q[..., 0], q[..., 0] - L1), re)
def cylx(q, ax, r, hl, re=.5):
    o = [i for i in range(3) if i != ax]; return smax(np.hypot(q[..., o[0]], q[..., o[1]]) - r, np.abs(q[..., ax]) - hl, re)
def mesh(name, mat, f, lo, hi, vx=None, grp="hand"):
    vx = vx or VX; lo, hi = A(*lo) - 2 * vx, A(*hi) + 2 * vx; n = np.ceil((hi - lo) / vx).astype(int); ax = [lo[i] + np.arange(n[i]) * vx for i in range(3)]
    S = np.empty(n, np.float32)
    for i0 in range(0, n[0], 48): S[i0:i0 + 48] = f(np.stack(np.meshgrid(ax[0][i0:i0 + 48], ax[1], ax[2], indexing="ij"), -1))
    S = np.clip(S, -3 * vx, 3 * vx); g = vdb.FloatGrid(3 * vx); g.copyFromArray(S); v, t, q = g.convertToPolygons(0.0, 0.0)
    if not len(v): print("VACIO", name); return
    OUT[name + "|" + mat + "|" + grp + "|v"] = (v * vx + lo).astype(np.float32); OUT[name + "|" + mat + "|" + grp + "|q"] = np.asarray(q, np.int32)[:, ::-1]; print(name, len(v))
def bb(pts, m): P = np.array(pts); return P.min(0) - m, P.max(0) + m
# ---------------------------------------------------------------- mango (marco del hacha: s a lo largo, e hacia el filo, y grosor)
TAU = np.radians(9); HO = A(0, -18.5, -11.5); Fa = np.array([[np.cos(TAU), 0, np.sin(TAU)], [-np.sin(TAU), 0, np.cos(TAU)], [0, 1, 0]])
def handle(q, off=0):
    s, e, y = q[..., 0], q[..., 1], q[..., 2]; c = 5.5 * np.sin(np.clip((s + 30) / 150, -1.2, 0) * np.pi) * .9; k = np.clip((-s - 120) / 70, 0, 1); k = k * k * (3 - 2 * k); c = c - 7 * k * k
    ea, ya = 12.6 + 6.5 * k + 1.8 * np.clip((s - 60) / 90, 0, 1), 10.6 + 3.0 * k + 1.2 * np.clip((s - 60) / 90, 0, 1); r = np.sqrt(((e - c) / ea) ** 2 + (y / ya) ** 2 + 1e-9)
    d = (r - 1) * np.minimum(ea, ya) * .97 - off; return smax(d, np.maximum(-192 - s + .22 * (e - c), s - 226), 2.0)
hh = lambda p, off=.35: handle(loc(p, HO, Fa), off)
# ---------------------------------------------------------------- dedos
KN = [A(23.2, 1.5, -1), A(7.6, 0, 2.6), A(-7.9, .8, .8), A(-22.8, 2.8, -4.4)]; LEN = [(26.5, 18.5, 14.5), (29, 20, 15), (28.5, 19, 14.5), (23.5, 15.5, 13)]; WD = [6.5, 6.6, 6.3, 5.6]
def cH(x): return HO[1], HO[2] + np.tan(TAU) * x
def finger(i):
    p = KN[i].copy(); J = [p.copy()]; w = WD[i]; xx = p[0]
    for L in LEN[i]:
        cy, cz = cH(p[0]); v = A(cy - p[1], cz - p[2]); D = np.hypot(*v); R = 11.9 + w * .93; ph = np.arctan2(v[1], v[0]); an = ph - np.arcsin(min(1, R / D))
        sw = (np.sign(-xx) * .02 if i != 1 else 0); p = p + L * A(sw, np.cos(an), np.sin(an)); J.append(p.copy())
    return J
def frames(J, dors):
    o = []
    for i in range(len(J) - 1): t = un(J[i + 1] - J[i]); m = (J[i] + J[i + 1]) / 2; v = dors(m); v = un(v - t * (v @ t)); o.append(np.array([t, np.cross(v, t), v]))
    return o
def digit(tag, J, Fs, w, first=0, tipw=.86):
    n = len(J) - 1
    for i in range(first, n):
        L = np.linalg.norm(J[i + 1] - J[i]); F, o = Fs[i], J[i]; last = i == n - 1; w0, w1 = w * (1 - .05 * i), w * (1 - .05 * (i + 1)); lo, hi = bb([J[i], J[i + 1]], w + 5)
        if not last:
            mesh(f"{tag}_core{i}", "black", lambda p: rcone(p, J[i], J[i + 1], w0 * .74, w1 * .74), lo, hi)
            def sh(p):
                q = loc(p, o, F); d = tbox(q, 4.6 if i or first else 5.6, L - 4.9, w0, w1 * .97, w0 * .96, w1 * .93, .66, 1.3)
                g = np.abs(np.abs(q[..., 1]) - w0 * .62) - .42; d = smax(d, -np.maximum(np.maximum(g, -(q[..., 2] - w0 * .35)), np.abs(q[..., 0] - L / 2) - L * .23), .5)      # dos ranuras en el dorso
                j1 = np.linalg.norm(q - A(L, 0, 0), axis=-1) - w1 * 1.0; j0 = np.linalg.norm(q, axis=-1) - w0 * 1.02; return smax(smax(d, -j1, .8), -j0, .8)
            mesh(f"{tag}_shell{i}", "white", sh, lo, hi)
        else:
            mesh(f"{tag}_tip", "black", lambda p: smax(tbox(loc(p, o, F), 2.0, L + w * .45, w0 * .95, w1 * tipw, w0 * .92, w1 * .78, .8, w * .75), -(np.linalg.norm(loc(p, o, F), axis=-1) - w0 * .95), .8), lo, hi)
            def nail(p):
                q = loc(p, o, F); d = tbox(q - A(0, 0, .75), 4.8, L + w * .05, w0 * .86, w1 * .74, w0 * .95, w1 * .80, .75, 2.2); return smax(d, -(q[..., 2] - w0 * .20), .8)
            mesh(f"{tag}_nail", "white", nail, lo, hi)
        if i > first or first:                                                    # bisagra
            G = Fs[i] + Fs[i - 1]; G[1] = un(Fs[i][1]); G[0] = un(G[0] - G[1] * (G[0] @ G[1])); G[2] = np.cross(G[0], G[1]); lo2, hi2 = bb([J[i]], w + 3)
            mesh(f"{tag}_hinge{i}", "dark", lambda p: cylx(loc(p, J[i], G), 1, w0 * .86, w0 * .86, .9), lo2, hi2); mesh(f"{tag}_pin{i}", "gold", lambda p: cylx(loc(p, J[i], G), 1, w0 * .42, w0 * .98, .5), lo2, hi2)
for i in range(4):
    J = finger(i); print("dedo", i, [x.round(1).tolist() for x in J]); ctr = lambda m: m - A(m[0], *cH(m[0]))
    digit("f%d" % i, J, frames(J, ctr), WD[i]); lo, hi = bb([J[0]], 10); mesh("kn%d" % i, "gold", lambda p: np.linalg.norm(p - J[0], axis=-1) - WD[i] * 1.0, lo, hi)
# pulgar: nace en la muneca, sube por el borde de la palma y cruza en diagonal por delante de indice y corazon
TJ = [A(17, -4, -54), A(36, -22, -30), A(28, -51.3, -15.5), A(9, -54.5, .5)]; TW = 7.5
def tdors(m):
    if m[2] < -30: return A(.55, -.75, -.25)
    v = m - A(m[0], *cH(m[0])); return un(v) + A(.35, -.3, -.25)
def segd(a, b, c, d):
    t = np.linspace(0, 1, 60); P = a + t[:, None] * (b - a); Q = c + t[:, None] * (d - c); return np.linalg.norm(P[:, None] - Q[None], axis=-1).min()
for i in range(4):      # holgura pulgar-dedo (negativo = se atraviesan)
    J = finger(i); print("dedo-holgura", i, [[round(float(segd(TJ[a_], TJ[a_ + 1], J[b_], J[b_ + 1]) - TW * .9 - WD[i] * .9), 1) for b_ in range(3)] for a_ in (1, 2)])
t_ = np.linspace(0, 1, 60)[:, None]; print("dedo-mango pulgar", [round(float((handle(loc(TJ[a_] + t_ * (TJ[a_ + 1] - TJ[a_]), HO, Fa)) - TW * .9).min()), 1) for a_ in (1, 2)])
TF = frames(TJ, tdors); digit("th", TJ, TF, TW, first=1, tipw=.9)
# ---------------------------------------------------------------- palma
WR = [A(12, 2, -60), A(5, 3, -62), A(-3, 3, -62), A(-10, 2, -60)]
def palm0(p, r=0):
    d = None
    for i in range(4): c = rcone(p, WR[i], KN[i] + A(0, 1.0, -3.5), 9.4 + r, 7.6 + r); d = c if d is None else smin(d, c, 7)
    d = smin(d, rcone(p, A(-11, -5, -52), A(-23, -5.5, -25), 9.5 + r, 7.8 + r), 7); return smin(d, rcone(p, A(-20, -4.5, -13), A(22, -4.5, -9), 6 + r, 6 + r), 5)      # eminencia hipotenar y almohadilla bajo los dedos
def thenar(p, r=0): return smin(rcone(p, TJ[0] + A(-3, -3, 2), TJ[1] + A(-2, 0, -2), 11.5 + r, 8.0 + r), rcone(p, A(8, -8, -46), A(25, -10, -26), 8 + r, 7 + r), 7)
PB = (A(-38, -26, -78), A(52, 18, 14))
kcut = lambda p: np.min([np.linalg.norm(p - k, axis=-1) - WD[i] * 1.12 for i, k in enumerate(KN)], 0)
mesh("palm_core", "black", lambda p: smax(smin(palm0(p, -1.0), thenar(p, -1.6), 4), -hh(p), .8), *PB)
def pwhite(p):
    d = smax(palm0(p, .25), -hh(p, 1.0), 1.2); d = smax(d, -kcut(p), .8); d = smax(d, -(thenar(p, 1.4)), .8); d = smax(d, -66 - p[..., 2], 1.2)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; pad = np.maximum(np.maximum(y + 1, np.abs(x + 2 + .22 * (z + 40)) - 7.5), np.maximum(-56 - z, z + 21)); d = smax(d, -(pad), 1.0)     # hueco del centro de la palma: goma
    g = np.maximum(np.abs(z + 17.5 - .25 * x) - .55, y - 3); d = smax(d, -g, .5); return smax(d, -np.maximum(np.abs(z + 47 + .35 * x) - .5, np.maximum(y - 2, x + 6)), .5)
mesh("palm_white", "white", pwhite, *PB)
mesh("palm_ribs", "black", lambda p: smax(smax(palm0(p, -.1 + 0) + .55 * (np.cos((p[..., 2] + .22 * p[..., 0]) * 2 * np.pi / 4.2) + 1), -hh(p), .5), np.maximum(np.abs(p[..., 0] + 2 + .22 * (p[..., 2] + 40)) - 6.7, np.maximum(-55 - p[..., 2], p[..., 1] - 0)), .6), *PB)
def thw(p):
    d = smax(thenar(p, .5), -hh(p, 1.0), 1.2); d = smax(d, -(np.linalg.norm(p - TJ[1], axis=-1) - TW * 1.12), .9); q = loc(p, TJ[0], TF[0]); L = np.linalg.norm(TJ[1] - TJ[0])
    d = smax(d, -(np.abs(q[..., 0] - L * .60 + .12 * q[..., 1]) - .5), .5); d = smax(d, p[..., 1] - 4, 1.5); return smax(d, -64 - p[..., 2], 1.2)
mesh("thenar", "white", thw, *PB)
q0 = TJ[0] + (TJ[1] - TJ[0]) * .28; nrm = un(A(.35, -.9, -.1)); hit = q0 + nrm * 13.2; Fb = np.array([nrm, un(np.cross(nrm, A(0, 0, 1))), np.zeros(3)]); Fb[2] = np.cross(Fb[0], Fb[1])
mesh("bolt", "gold", lambda p: smax(cylx(loc(p, hit, Fb), 0, 2.3, 2.2, .4), -np.maximum(np.abs(loc(p, hit, Fb)[..., 1]) - .4, 1.4 - loc(p, hit, Fb)[..., 0]), .1), *bb([hit], 5))
# ---------------------------------------------------------------- muneca y antebrazo (marco propio: t hacia el codo)
TH = np.radians(15); WC = A(1.5, 1.5, -69); dn = A(-np.sin(TH), .06, -np.cos(TH)); dn = un(dn); rx = un(A(np.cos(TH), 0, -np.sin(TH)) - dn * (A(np.cos(TH), 0, -np.sin(TH)) @ dn)); Ff = np.array([dn, rx, np.cross(dn, rx)])
if Ff[2][1] > 0: Ff[2] = -Ff[2]                                                       # tercer eje: hacia la camara
OUT["Ff"] = Ff; OUT["WC"] = WC; OUT["Fa"] = Fa; OUT["HO"] = HO
zr = lambda p: np.hypot((p[..., 0] - 1.2) / 1.12, p[..., 1] - 1.0)
mesh("cuff", "dark", lambda p: smax(smax((zr(p) - 16.6), np.abs(p[..., 2] + 67) - 3.4, 1.0), -np.maximum(np.abs(p[..., 2] + 67) - .5, 15.6 - zr(p)), .4), (-24, -24, -74), (26, 24, -60)); mesh("wball", "black", lambda p: np.linalg.norm(p - WC, axis=-1) - 14.4, WC - 16, WC + 16)
rad = lambda q: np.hypot(q[..., 1] / 1.06, q[..., 2]); an = lambda q: np.arctan2(q[..., 2], q[..., 1])
def ring(name, mat, t0, t1, r, re=.8): mesh(name, mat, lambda q: smax(rad(q) - r, np.maximum(t0 - q[..., 0], q[..., 0] - t1), re), (t0 - 2, -r * 1.1 - 2, -r - 2), (t1 + 2, r * 1.1 + 2, r + 2), None, "fore")
mesh("bellow", "black", lambda q: smax(rad(q) - (13.4 + 1.1 * np.cos(q[..., 0] * 2 * np.pi / 4.4)), np.maximum(6 - q[..., 0], q[..., 0] - 32), .6), (3, -18, -18), (35, 18, 18), None, "fore")
ring("g1", "gold", 28.5, 31.0, 16.4); ring("d1", "dark", 31.4, 37.5, 17.6, 1.2); ring("fcore", "black", 34, 152, 18.2)
def fr(t): k = np.clip((t - 38) / 105, 0, 1); return 19.6 + 8.4 * np.sin(k * np.pi * .62) ** 1.1
SA = np.radians(38)                                                                   # abertura longitudinal: a la derecha, mirando a camara
def slot(q, w): a_ = an(q) - SA; return np.maximum(np.abs(np.sin(a_)) * rad(q) - w, -np.cos(a_))
def fshell(q):
    t = q[..., 0]; r = rad(q); lip = 2.0 * np.clip((59 - t) / 1.2, 0, 1); d = r - fr(t) - lip; d = smax(d, np.maximum(38.5 - t, t - 143), 1.8); d = smax(d, -(np.maximum(slot(q, 4.6), 41 - t)), 1.0)
    for g, w in ((59.6, .6), (121, .6), (124.5, .6)): d = smax(d, -np.maximum(np.abs(t - g) - w, fr(t) - 1.6 - r), .5)
    a2 = an(q) - np.radians(118); pan = np.maximum(np.abs(np.abs(np.sin(a2)) * r - 9.0) - .5, np.maximum(-np.cos(a2), np.maximum(66 - t, t - 114))); e2 = np.maximum(np.minimum(np.abs(t - 66), np.abs(t - 114)) - .5, np.maximum(np.abs(np.sin(a2)) * r - 9.4, -np.cos(a2)))
    d = smax(d, -np.maximum(np.minimum(pan, e2), fr(t) - 1.3 - r), .4); return d                 # panel grabado
mesh("fshell", "white", fshell, (36, -34, -32), (146, 34, 32), None, "fore")
mesh("fstrip", "dark", lambda q: smax(smax(rad(q) - fr(q[..., 0]) + 1.9, slot(q, 4.0), .5), np.maximum(41 - q[..., 0], q[..., 0] - 142), .8), (38, -34, -32), (146, 34, 32), None, "fore")
for k_, o_ in enumerate((-1.9, 1.9)): mesh("fline%d" % k_, "gold", lambda q: np.hypot(np.sin(an(q) - SA) * rad(q) - o_, rad(q) - fr(q[..., 0]) + 1.7) - .85 + 10 * (np.cos(an(q) - SA) < 0) + 10 * ((q[..., 0] < 43) | (q[..., 0] > 141)), (38, -34, -32), (146, 34, 32), None, "fore")
for k_, (t_, a_) in enumerate(((49, 75), (49, 160), (133, 75), (133, 160))):
    a_ = np.radians(a_); r_ = fr(t_) + (2.0 if t_ < 59 else 0); c_ = A(t_, 1.06 * r_ * np.cos(a_), r_ * np.sin(a_)); nn = un(A(0, np.cos(a_), np.sin(a_))); mesh("fb%d" % k_, "dark", lambda q: smax(np.linalg.norm(q - c_ - ((q - c_) @ nn)[..., None] * nn, axis=-1) - 1.9, np.abs((q - c_) @ nn) - 1.0, .4), c_ - 4, c_ + 4, None, "fore")
ring("d2", "dark", 143.5, 151, 27.5, 1.5); ring("elbow", "black", 150, 178, 21, 6); mesh("hub", "gold", lambda q: cylx(q - A(168, 0, 0), 2, 10, 24, 1.2), (155, -14, -27), (181, 14, 27), None, "fore")
mesh("upper", "white", lambda q: smax(rad(q) - 27.5 - .02 * (q[..., 0] - 180), np.maximum(182 - q[..., 0], q[..., 0] - 300), 4), (178, -36, -34), (304, 36, 34), .9, "fore")
# ---------------------------------------------------------------- hacha
mesh("handle", "wood", lambda q: handle(q), (-206, -36, -18), (160, 24, 18), None, "axe")
def poly(P_):
    P_ = np.array(P_, float); N_ = np.roll(P_, -1, 0)
    def f(q):
        x, y = q[..., 0], q[..., 1]; d = np.full(x.shape, 1e9); ins = np.zeros(x.shape, bool)
        for a_, b_ in zip(P_, N_):
            e = b_ - a_; wx, wy = x - a_[0], y - a_[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(wx - e[0] * t, wy - e[1] * t))
            c = (a_[1] <= y) != (b_[1] <= y); ins ^= c & (x < a_[0] + (y - a_[1]) / np.where(e[1] == 0, 1e-9, e[1]) * e[0])
        return np.where(ins, -d, d)
    return f
bez = lambda p0, p1, p2, n=9: [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, n)[:-1]]
prof = poly(bez((160, 17), (160, 42), (142, 72)) + bez((142, 72), (189, 86), (236, 70)) + bez((236, 70), (217, 42), (217, 17)) + bez((217, 17), (219, 0), (215, -17)) + bez((215, -17), (206, -40), (180, -72)) + bez((180, -72), (178, -40), (163, -17)) + bez((163, -17), (159, 0), (160, 17)))
def head(q):
    s, e, y = q[..., 0], q[..., 1], np.abs(q[..., 2]); eye = 17.5 - .012 * e ** 2 * (np.abs(e) < 20) - 4.8 * (np.abs(e) >= 20); k = np.clip((e - 14) / 62, 0, 1); kb = np.clip((-e - 14) / 56, 0, 1); edge = np.clip((e - 57 + .0045 * (s - 189) ** 2) / 14, 0, 1)
    th = 17.0 * (1 - k) ** 1.35 * (1 - kb) ** 1.1 + 2.6 * k + 1.8 * kb; th = th * (1 - edge) + .25; d = smax(prof(np.stack([s, e], -1)), (y - th) * .92, 1.0); return d
mesh("head", "red", head, (138, -78, -21), (242, 88, 21), min(VX, .5), "axe"); mesh("top", "wood", lambda q: smax(handle(q), 200 - q[..., 0], 1), (198, -18, -16), (229, 18, 16), None, "axe")
np.savez(os.path.join(T, "out", "hero", "scene", "armhq.npz"), **OUT); print("ESCULPIDO")
