"""Brazo cyber mejorado en estilo del juego: pocas caras, planos marcados. Solo para la imagen. -> out/hero/scene/armlow.json
Marco de la mano (mm): x = lado del pulgar, y = hacia el fondo, z = arriba; origen en los nudillos. 'fore': t hacia el codo; 'axe': s a lo largo, e hacia el filo, grosor."""
import os, json, numpy as np
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = lambda *v: np.array(v, float); un = lambda v: v / np.linalg.norm(v); OUT = []
def add(name, mat, grp, vs, fs, uv=None, tex=None): OUT.append(dict(name=name, mat=mat, grp=grp, v=np.round(np.array(vs, float), 3).tolist(), f=[[int(i) for i in f] for f in fs], uv=uv, tex=tex))
def loft(name, mat, grp, rings):                                   # anillos con el mismo numero de puntos + tapas
    n = len(rings[0]); vs = [p for r in rings for p in r]; fs = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rings) - 1) for k in range(n)]
    add(name, mat, grp, vs, fs + [list(range(n))[::-1], [(len(rings) - 1) * n + k for k in range(n)]])
def oct_(w, h, c): return [(w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h)]
def bar(name, mat, o, F, secs, grp="hand"): loft(name, mat, grp, [[o + F.T @ A(t, u + du, v + dv) for u, v in oct_(w, h, c)] for t, w, h, c, du, dv in secs])     # secs: (t, semiancho, semialto, chaflan, du, dv)
def ngon(o, F, t, r, n, ph=.5, r2=None): return [o + F.T @ A(t, r * np.cos(2 * np.pi * (k + ph) / n), (r2 or r) * np.sin(2 * np.pi * (k + ph) / n)) for k in range(n)]
def cyl(name, mat, o, F, t0, t1, r, n=10, b=.8, grp="hand"): loft(name, mat, grp, [ngon(o, F, t0, r - b, n), ngon(o, F, t0 + b, r, n), ngon(o, F, t1 - b, r, n), ngon(o, F, t1, r - b, n)])
I3 = np.eye(3)
# ---------- mango: mismas constantes que sculpt_arm.py
TAU = np.radians(9); HO = A(0, -18.5, -11.5); Fa = np.array([[np.cos(TAU), 0, np.sin(TAU)], [-np.sin(TAU), 0, np.cos(TAU)], [0, 1, 0]])
KN = [A(23.2, 1.5, -1), A(7.6, 0, 2.6), A(-7.9, .8, .8), A(-22.8, 2.8, -4.4)]; LEN = [(26.5, 18.5, 14.5), (29, 20, 15), (28.5, 19, 14.5), (23.5, 15.5, 13)]; WD = [7.0, 7.1, 6.8, 6.1]
cH = lambda x: (HO[1], HO[2] + np.tan(TAU) * x)
def finger(i):
    p = KN[i].copy(); J = [p.copy()]
    for L in LEN[i]:
        cy, cz = cH(p[0]); v = A(cy - p[1], cz - p[2]); D = np.hypot(*v); R = 11.6 + WD[i] * .93; an = np.arctan2(v[1], v[0]) - np.arcsin(min(1, R / D)); p = p + L * A((np.sign(-p[0]) * .02 if i != 1 else 0), np.cos(an), np.sin(an)); J.append(p.copy())
    return J
def frames(J, dors):
    o = []
    for i in range(len(J) - 1): t = un(J[i + 1] - J[i]); v = dors((J[i] + J[i + 1]) / 2); v = un(v - t * (v @ t)); o.append(np.array([t, np.cross(v, t), v]))
    return o
def digit(tag, J, Fs, w, first=0):
    n = len(J) - 1
    for i in range(first, n):
        L = np.linalg.norm(J[i + 1] - J[i]); F, o = Fs[i], J[i]; a, b = w * (1 - .05 * i), w * (1 - .05 * (i + 1)); c = .42
        if i < n - 1:
            bar(f"{tag}c{i}", "black", o, F, [(1, a * .7, a * .7, a * .3, 0, 0), (L - 1, b * .7, b * .7, b * .3, 0, 0)])
            s0 = 4.6; s1 = L - 4.8; bar(f"{tag}s{i}", "white", o, F, [(s0, a * .84, a * .80, a * .3, 0, 0), (s0 + 1.8, a, a * .97, a * c, 0, 0), (s1 - 1.8, b * .98, b * .94, b * c, 0, 0), (s1, b * .82, b * .78, b * .3, 0, 0)])
            bar(f"{tag}l{i}", "dark", o, F, [(s0 + 3.2, a * .30, .5, .2, 0, a * .97), (s1 - 3.2, b * .30, .5, .2, 0, b * .94)])      # rebaje del dorso
        else:
            bar(f"{tag}t", "black", o, F, [(3.4, a * .82, a * .78, a * .3, 0, 0), (5.2, a * .96, a * .92, a * c, 0, 0), (L - 2, b * .94, b * .86, b * c, 0, 0), (L + b * .42, b * .62, b * .5, b * .25, 0, -b * .1)])
            bar(f"{tag}n", "white", o, F, [(5.8, a * .70, a * .22, a * .12, 0, a * .86), (7.2, a * .80, a * .30, a * .16, 0, a * .88), (L - 2.4, b * .74, b * .28, b * .16, 0, b * .80), (L + b * .1, b * .5, b * .18, b * .1, 0, b * .66)])
        if i > 0:
            G = Fs[i] + Fs[i - 1]; G1 = un(Fs[i][1]); G0 = un(G[0] - G1 * (G[0] @ G1)); H = np.array([G1, G0, np.cross(G1, G0)])
            cyl(f"{tag}h{i}", "dark", J[i], H, -a * .88, a * .88, a * .92, 8, 1.0); cyl(f"{tag}p{i}", "gold", J[i], H, -a * 1.02, a * 1.02, a * .46, 6, .5)
for i in range(4):
    J = finger(i); digit("f%d" % i, J, frames(J, lambda m: m - A(m[0], *cH(m[0]))), WD[i]); cyl("k%d" % i, "gold", KN[i], np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]), -WD[i] * .86, WD[i] * .86, WD[i] * 1.0, 8, 1.2)
TJ = [A(17, -4, -54), A(35.5, -21, -30), A(28.5, -50.5, -15.5), A(9, -55, .5)]; TW = 8.0
def td(m):
    if m[2] < -30: return A(.55, -.75, -.25)
    return un(m - A(m[0], *cH(m[0]))) + A(.35, -.3, -.25)
TF = frames(TJ, td); digit("th", TJ, TF, TW, first=1)
# ---------- palma: secciones en xy por alturas; frente (y-) libre para el mango
def sec(z, x0, x1, y0, y1, c, bulge=1.5): m = (x0 + x1) / 2; return [A(x1, y0 + c, z), A(x1, y1 - c, z), A(x1 - c, y1, z), A(m, y1 + bulge, z), A(x0 + c, y1, z), A(x0, y1 - c, z), A(x0, y0 + c, z), A(x0 + c, y0, z), A(m, y0 - bulge * .4, z), A(x1 - c, y0, z)]
loft("palma0", "white", "hand", [sec(-65, -18, 20.5, -11.5, 14, 5.5), sec(-62, -20.5, 22.5, -13.2, 15.6, 6.5), sec(-47.5, -25, 25, -13.4, 15, 6.5), sec(-46, -25, 25, -12.4, 14, 6.5)])
loft("palma1", "white", "hand", [sec(-43.6, -25.2, 25, -12.2, 13.5, 6.3), sec(-42, -26.2, 25.6, -13.2, 14.6, 6.3), sec(-29, -30, 29, -11, 14, 5.5), sec(-24, -31, 30, -8, 13.5, 4.5), sec(-9, -31, 31.5, -6.8, 11.5, 4), sec(-4.5, -29.5, 30.5, -6, 9.5, 4)])
loft("palmac", "black", "hand", [sec(-64, -17, 19, -11, 13, 5), sec(-45, -24, 24, -11.6, 13, 6), sec(-24, -29, 28, -7.5, 12, 5), sec(-1, -28, 29, -5, 8, 4)])
for k in range(5): z = (-57.4, -51.6, -38.4, -33, -27.6)[k]; x = -1.5 - k * .9; hw = 6.4 + k * .5; y = np.interp(z, [-65, -62, -47, -42, -29], [-12.1, -13.8, -14.0, -13.8, -11.6]); loft("goma%d" % k, "black", "hand", [[A(x + sx * hw * q, y + yy, zz) for sx, yy in ((-1, 1.5), (-1, -1.0), (1, -1.0), (1, 1.5))] for zz, q in ((z - 1.9, 1), (z + 1.9, 1))])
def tube(name, mat, P, R, n=9, up=A(.2, -1., .1)):
    P = [A(*p) for p in P]; rs = []
    for i, (p, (ra, rb)) in enumerate(zip(P, R)): t = un(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); b1 = un(np.cross(t, up)); b2 = np.cross(b1, t); rs.append([p + b1 * np.cos(2 * np.pi * (k + .5) / n) * ra + b2 * np.sin(2 * np.pi * (k + .5) / n) * rb for k in range(n)])
    loft(name, mat, "hand", rs)
tube("ten0", "white", [(9, -1, -61), (14, -5, -54), (20, -9.6, -46.6), (21, -10.4, -45.4)], [(7, 7), (11.6, 11), (12.6, 11.4), (11.6, 10.4)]); tube("ten1", "white", [(22.4, -11.4, -43.8), (23.6, -12.3, -42.5), (30, -17.2, -35.4), (32, -18.7, -33.2)], [(11.4, 10.4), (12.3, 11.2), (10.4, 9.6), (8.4, 7.8)])
tube("tenc", "black", [(14, -5, -54), (24, -12.5, -42), (35.5, -21, -30)], [(10, 9.5), (10.6, 9.6), (6.2, 6.2)])
G1 = TF[1][1]; H = np.array([G1, TF[1][0], np.cross(G1, TF[1][0])]); cyl("tenh", "dark", TJ[1], H, -TW * .9, TW * .9, TW * .95, 8, 1.0); cyl("tenp", "gold", TJ[1], H, -TW * 1.05, TW * 1.05, TW * .46, 6, .5)
nb = un(A(.42, -.88, -.1)); Fb = np.array([nb, un(np.cross(nb, A(0, 0, 1))), np.zeros(3)]); Fb[2] = np.cross(Fb[0], Fb[1]); cyl("perno", "gold", A(16.5, -7, -50.5), Fb, 9, 14.2, 2.9, 6, .6)
# ---------- muneca y antebrazo
TH = np.radians(15); WC = A(1.5, 1.5, -69); WC = WC + A(1.6, 0, 8); dn = un(A(-np.sin(TH), .06, -np.cos(TH))); r0 = A(np.cos(TH), 0, -np.sin(TH)); rx = un(r0 - dn * (r0 @ dn)); Ff = np.array([dn, rx, np.cross(dn, rx)])
if Ff[2][1] > 0: Ff[2] = -Ff[2]
O = A(0, 0, 0); cyl("puno", "dark", A(1.2, 1, 0), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]), -73, -63.5, 22.6, 12, 1.6); cyl("bola", "black", A(1.4, 1.2, 0), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]), -80, -66, 19.5, 12, 4)
N = 12; SA = np.radians(38); PH = SA / (2 * np.pi) * N + .5
fg = lambda t, r: ngon(O, I3, t, r, N, PH)
bl = [fg(4, 11)]
for k in range(6): bl += [fg(6 + k * 4.0, 20.6), fg(8 + k * 4.0, 20.6), fg(9 + k * 4.0, 18.0)]
loft("fuelle", "black", "fore", bl)
def ring(name, mat, t0, t1, r, b=.9): loft(name, mat, "fore", [fg(t0, r - b), fg(t0 + b, r), fg(t1 - b, r), fg(t1, r - b)])
ring("oro1", "gold", 28.5, 31.6, 22.4); ring("os1", "dark", 31.8, 38.2, 23.8, 1.4)
fr = lambda t: 25.4 + 6.6 * np.sin(np.clip((t - 38) / 105, 0, 1) * np.pi * .62) ** 1.1
def shell(name, ts, rs, th=3.2, skip=(0,)):                        # cascara con la abertura del costado; caras 0 = la que mira a SA
    vs, fs = [], []; ks = [k for k in range(N) if k not in skip]
    for t, r in zip(ts, rs): vs += fg(t, r)
    for t, r in zip(ts, rs): vs += fg(t, r - th)
    m = len(ts); Q = lambda i, k, s: (i + s * m) * N + (k - 1) % N
    for k in ks:
        for i in range(m - 1): fs += [[Q(i, k, 0), Q(i, k + 1, 0), Q(i + 1, k + 1, 0), Q(i + 1, k, 0)], [Q(i, k, 1), Q(i + 1, k, 1), Q(i + 1, k + 1, 1), Q(i, k + 1, 1)]]
        for i in (0, m - 1): fs.append([Q(i, k, 0), Q(i, k, 1), Q(i, k + 1, 1), Q(i, k + 1, 0)])
        for kk, nb_ in ((k, k - 1), (k + 1, k + 1)):
            if nb_ % N in skip: fs += [[Q(i, kk, 0), Q(i + 1, kk, 0), Q(i + 1, kk, 1), Q(i, kk, 1)] for i in range(m - 1)]
    add(name, "white", "fore", vs, fs)
shell("cuello", [38.6, 40.4, 57, 58.6], [fr(39) + .8, fr(40) + 2.6, fr(57) + 2.6, fr(58) + 1.0]); shell("ante", [60.4, 62, 78, 96, 118.6, 120], [fr(60) - 1, fr(62), fr(78), fr(96), fr(118), fr(120) - 1]); shell("ante2", [122.4, 124, 142, 144], [fr(122) - 1, fr(124), fr(142), fr(144) - 1.2])
loft("nucleo", "dark", "fore", [fg(t, fr(t) - 2.6) for t in (39, 60, 80, 100, 120, 144)])
def arm_plate(name, mat, a_, ts, hw, r_, h=.9, c=.9):              # placa plana sobre una cara (centro a_ en grados)
    a_ = np.radians(a_); nn, tt = A(0, np.cos(a_), np.sin(a_)), A(0, -np.sin(a_), np.cos(a_)); ap = np.cos(np.pi / N); L = []
    for t, k_, hh in ((ts[0], 1, -.6), (ts[0], 1, h * .5), (ts[0] + c, 1 - c / hw, h), (ts[1] - c, 1 - c / hw, h), (ts[1], 1, h * .5), (ts[1], 1, -.6)): L.append([A(t, 0, 0) + nn * (r_(t) * ap + x_) + tt * s_ * hw * k_ for s_, x_ in ((-1, -.8), (-1, hh), (1, hh), (1, -.8))])
    loft(name, mat, "fore", L)
for a_ in (98, 128): arm_plate("placa%d" % a_, "white2", a_, (68, 112), 5.4, fr)
for k, a_ in enumerate((68, 158)): arm_plate("raya%d" % k, "dark", a_, (74, 106), 1.6, fr, .5, .5)
for k, t in enumerate((44, 50)): arm_plate("oro_c%d" % k, "gold", 98, (t, t + 3), 4.6, lambda t_: fr(t_) + 2.6, .5, .5); arm_plate("oro_d%d" % k, "gold", 128, (t, t + 3), 4.6, lambda t_: fr(t_) + 2.6, .5, .5)
for s_ in (-2.3, 2.3):                                             # cables dentro de la abertura
    nn, tt = A(0, np.cos(SA), np.sin(SA)), A(0, -np.sin(SA), np.cos(SA)); loft("cable%+d" % s_, "gold" if s_ < 0 else "olive", "fore", [[A(t, 0, 0) + nn * (fr(t) - 2.4 + 1.5 * np.sin(g)) + tt * (s_ + 1.5 * np.cos(g)) for g in np.radians([30, 90, 150, 210, 270, 330])] for t in (39, 60, 80, 100, 120, 144)])
ring("os2", "dark", 144.4, 152, 32.4, 1.6); ring("codo", "black", 150, 178, 25, 6); cyl("eje", "gold", A(168, 0, 0), np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]), -29, 29, 10, 8, 1.2, "fore"); ring("brazo", "white", 182, 300, 33.5, 4)
# ---------- hacha del juego, con su textura; el mango algo mas ovalado para que llene el puno
e = next(x for x in json.load(open(os.path.join(T, "out", "hero", "scene", "ctx_armg.json"))) if x["kind"] == "axe")
src = json.load(open(os.path.join(T, "out", "hero", "scene", "axe_src.json"))); a = np.array(src["v"]) * 1000; k = np.clip((300 - a[:, 1]) / 25, 0, 1)
ss = a[:, 1] - 160; ee = -(a[:, 2] - 2.7) * (1 + .16 * k); yy = (a[:, 0] - .3) * (1 - .14 * k); add("hacha", "axe", "axe", np.stack([ss, ee, yy], 1), src["f"], src["uv"], e["tex"])
json.dump(dict(parts=OUT, Ff=Ff.tolist(), WC=WC.tolist(), Fa=Fa.tolist(), HO=HO.tolist()), open(os.path.join(T, "out", "hero", "scene", "armlow.json"), "w")); print("piezas", len(OUT), "caras", sum(len(o["f"]) for o in OUT))
