"""Brazo MECANICO mejorado en estilo del juego (solo para la imagen). Misma pose y ayudas que low_arm.py. -> out/hero/scene/armlow_mec.json"""
import os
T_ = os.path.dirname(os.path.abspath(__file__)); s_ = open(os.path.join(T_, "low_arm.py"), encoding="utf-8").read(); __file__ = os.path.join(T_, "low_arm.py")
exec(s_[:s_.index("def digit(")])
def hexa(name, mat, c, ax, t0, t1, r, grp="hand", n=6):                # perno: eje ax
    ax = un(ax); b = un(np.cross(ax, A(.3, .5, .81))); cyl(name, mat, c, np.array([ax, b, np.cross(ax, b)]), t0, t1, r, n, min(.5, r * .3), grp)
def tube(name, mat, P, R, n=9, up=A(.2, -1., .1), grp="hand"):
    P = [np.array(p, float) for p in P]; rs = []; R = R if isinstance(R, list) else [(R, R)] * len(P)
    for i, (p, (ra, rb)) in enumerate(zip(P, R)): t = un(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); b1 = un(np.cross(t, up)); b2 = np.cross(b1, t); rs.append([p + b1 * np.cos(2 * np.pi * (k + .5) / n) * ra + b2 * np.sin(2 * np.pi * (k + .5) / n) * rb for k in range(n)])
    loft(name, mat, grp, rs)
# ---------- dedos: varilla de hierro, chapa de acero remachada y rotula
def digit(tag, J, Fs, w, first=0):
    n = len(J) - 1
    for i in range(first, n):
        L = np.linalg.norm(J[i + 1] - J[i]); F, o = Fs[i], J[i]; a, b = w * (1 - .05 * i), w * (1 - .05 * (i + 1)); up = F[2]
        if i < n - 1:
            bar(f"{tag}c{i}", "iron", o, F, [(1, a * .66, a * .72, a * .2, 0, -a * .1), (L - 1, b * .66, b * .72, b * .2, 0, -b * .1)]); s0, s1 = 4.4, L - 4.6
            bar(f"{tag}s{i}", "steel", o, F, [(s0, a * .84, a * .5, a * .22, 0, a * .36), (s0 + 1.6, a * 1.0, a * .62, a * .3, 0, a * .38), (s1 - 1.6, b * .98, b * .60, b * .3, 0, b * .38), (s1, b * .82, b * .48, b * .22, 0, b * .36)])
            hexa(f"{tag}r{i}", "iron", o + F.T @ A((s0 + s1) / 2, 0, a * .9), up, 0, 1.3, a * .30)
        else:
            bar(f"{tag}t", "iron", o, F, [(3.4, a * .8, a * .74, a * .3, 0, 0), (5.2, a * .94, a * .88, a * .4, 0, 0), (L - 2, b * .92, b * .82, b * .4, 0, 0), (L + b * .42, b * .62, b * .5, b * .25, 0, -b * .1)])
            bar(f"{tag}n", "steel", o, F, [(5.2, a * .78, a * .24, a * .12, 0, a * .84), (6.6, a * .88, a * .32, a * .18, 0, a * .86), (L - 2.4, b * .82, b * .30, b * .18, 0, b * .78), (L + b * .1, b * .55, b * .2, b * .1, 0, b * .64)]); hexa(f"{tag}q", "iron", o + F.T @ A(8.8, 0, a * 1.12), up, 0, 1.1, a * .2)
        if i > 0:
            G1 = un(Fs[i][1]); G0 = Fs[i][0] + Fs[i - 1][0]; G0 = un(G0 - G1 * (G0 @ G1)); H = np.array([G1, G0, np.cross(G1, G0)]); cyl(f"{tag}h{i}", "iron", J[i], H, -a * .84, a * .84, a * .94, 8, 1.6); cyl(f"{tag}p{i}", "brass", J[i], H, -a * 1.04, a * 1.04, a * .42, 6, .5)
for i in range(4):
    J = finger(i); digit("f%d" % i, J, frames(J, lambda m: m - A(m[0], *cH(m[0]))), WD[i]); cyl("k%d" % i, "iron", KN[i], np.eye(3), -WD[i] * .86, WD[i] * .86, WD[i] * 1.02, 8, 1.8)
TJ = [A(17, -4, -54), A(35.5, -21, -30), A(28.5, -50.5, -15.5), A(9, -55, .5)]; TW = 8.0
def td(m): return A(.55, -.75, -.25) if m[2] < -30 else un(m - A(m[0], *cH(m[0]))) + A(.35, -.3, -.25)
TF = frames(TJ, td); digit("th", TJ, TF, TW, first=1)
# ---------- palma: nucleo de hierro, chapas a los lados, ventana con los tendones y una brida remachada
def sec(z, x0, x1, y0, y1, c, bulge=1.5): m = (x0 + x1) / 2; return [A(x1, y0 + c, z), A(x1, y1 - c, z), A(x1 - c, y1, z), A(m, y1 + bulge, z), A(x0 + c, y1, z), A(x0, y1 - c, z), A(x0, y0 + c, z), A(x0 + c, y0, z), A(m, y0 - bulge * .4, z), A(x1 - c, y0, z)]
loft("nucleo_p", "iron", "hand", [sec(-65, -17, 19.5, -9, 13, 5), sec(-47, -23.5, 24, -9.6, 14, 6), sec(-29, -28.5, 28, -8.2, 13, 5.5), sec(-9, -30, 30.5, -5.6, 10.5, 4), sec(-3, -28.5, 29.5, -5, 8.5, 4)])
def lat(name, xs, mat="steel"): loft(name, mat, "hand", [sec(z, x0, x1, y0, y1, c, .6) for z, x0, x1, y0, y1, c in xs])
lat("chapa_iz0", [(-65, -19, -7.5, -12.4, 14.4, 3.5), (-62.5, -21, -8, -14, 15.4, 4), (-48, -26, -12.5, -14.2, 16, 4), (-46.4, -26, -12.8, -13.2, 15, 4)]); lat("chapa_iz1", [(-44, -26.6, -13.4, -13.2, 15, 4), (-42.4, -27.4, -13.8, -14, 16, 4), (-29, -31.4, -17, -12, 15, 4), (-23, -32, -17.4, -8.4, 14, 3.5), (-8, -32, -18, -6.6, 11.5, 3)])
lat("chapa_de", [(-65, 11, 21.4, -11.8, 14.4, 3.5), (-46, 15, 26, -12.5, 15.5, 4), (-26, 17, 31.4, -9, 14.5, 4), (-8, 18, 32.4, -6.8, 11.5, 3)]); lat("dorso", [(-64, -18, 20, 9, 15.6, 2.5), (-42, -26, 26, 10, 17.2, 2.5), (-24, -30, 30, 9, 16, 2.5), (-6, -30, 31, 6, 12.4, 2.5)])
for k, (x0, x1, m_) in enumerate(((-3.6, -14.5, "steel"), (-.2, -6.8, "hose"), (3.2, 1.2, "steel"), (6.6, 9.6, "steel"))): tube("tendon%d" % k, m_, [(x0, -9.5, -66), (x0 * 1.05, -11.6, -57), ((x0 + x1) / 2, -11.8, -42), (x1, -9.8, -27), (x1, -6.4, -16)], 1.75 if m_ == "steel" else 2.2, 6)
loft("brida", "steel", "hand", [[A(x, y, z + dz) for y, dz in ((-9, -3.4), (-14.6 + d_, -3.4), (-15.4 + d_, -2.4), (-15.4 + d_, 2.4), (-14.6 + d_, 3.4), (-9, 3.4))] for x, z, d_ in ((-21.5, -45.4, 1.0), (-6, -46.6, 0), (13, -48, .6))])
for k, (x, z, y) in enumerate(((-17.6, -45.7, -14.6), (9.5, -47.8, -14.9), (-14.5, -58.6, -13.9), (-23.4, -36, -13.1), (-25, -26.5, -10.6))): hexa("rem%d" % k, "brass" if k < 2 else "iron", A(x, y, z), A(0, -1, 0), -1, 1.5, 2.0)
tube("ten0", "steel", [(9, -1, -61), (14, -5, -54), (20, -9.6, -46.6), (21, -10.4, -45.4)], [(7, 7), (11.6, 11), (12.6, 11.4), (11.6, 10.4)], 7); tube("ten1", "steel", [(22.4, -11.4, -43.8), (23.6, -12.3, -42.5), (30, -17.2, -35.4), (32, -18.7, -33.2)], [(11.4, 10.4), (12.3, 11.2), (10.4, 9.6), (8.4, 7.8)], 7)
tube("tenc", "iron", [(14, -5, -54), (24, -12.5, -42), (35.5, -21, -30)], [(10, 9.5), (10.6, 9.6), (6.2, 6.2)]); G1 = TF[1][1]; H = np.array([G1, TF[1][0], np.cross(G1, TF[1][0])]); cyl("tenh", "iron", TJ[1], H, -TW * .9, TW * .9, TW * .97, 8, 1.6); cyl("tenp", "brass", TJ[1], H, -TW * 1.05, TW * 1.05, TW * .44, 6, .5)
nb = A(.42, -.88, -.1); hexa("perno", "brass", A(16.5, -7, -50.5), nb, 9, 14, 2.9); hexa("perno2", "iron", A(27.5, -15.4, -38), nb, 8, 12, 2.3)
# ---------- muneca y armazon del antebrazo
TH = np.radians(15); WC = A(3.1, 1.5, -61); dn = un(A(-np.sin(TH), .06, -np.cos(TH))); r0 = A(np.cos(TH), 0, -np.sin(TH)); rx = un(r0 - dn * (r0 @ dn)); Ff = np.array([dn, rx, np.cross(dn, rx)])
if Ff[2][1] > 0: Ff[2] = -Ff[2]
Zx = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); cyl("puno", "iron", A(1.2, 1, 0), Zx, -73, -63.5, 23, 12, 1.6); cyl("bola", "black", A(1.4, 1.2, 0), Zx, -82, -66, 19.5, 12, 4)
for k in range(12): g = np.radians(15 + 30 * k); hexa("pp%d" % k, "steel", A(1.2, 1, -68.2), A(np.cos(g), np.sin(g), 0), 21.6, 23.8, 1.9)
N = 12; O = A(0, 0, 0); I3 = np.eye(3); PH = .5; fg = lambda t, r: ngon(O, I3, t, r, N, PH); P_ = lambda a, t, r: A(t, r * np.cos(np.radians(a)), r * np.sin(np.radians(a)))
def ring(name, mat, t0, t1, r, b=.9): loft(name, mat, "fore", [fg(t0, r - b), fg(t0 + b, r), fg(t1 - b, r), fg(t1, r - b)])
ring("goma0", "black", 6, 11.5, 20.5, 1.6); ring("goma1", "black", 11.7, 17, 21, 1.6); ring("cuello", "steel", 17, 20.6, 22.2, 1); ring("plato", "iron", 20.6, 28.6, 21.8, 1.2); ring("laton", "brass", 28.6, 31, 17, .8)
def hoop(name, mat, t0, t1, r, th=2.6):
    vs = fg(t0, r) + fg(t1, r) + fg(t0, r - th) + fg(t1, r - th); q = lambda j, k: j * N + k % N; fs = []
    for k in range(N): fs += [[q(0, k), q(0, k + 1), q(1, k + 1), q(1, k)], [q(2, k), q(3, k), q(3, k + 1), q(2, k + 1)], [q(0, k), q(2, k), q(2, k + 1), q(0, k + 1)], [q(1, k), q(1, k + 1), q(3, k + 1), q(3, k)]]
    add(name, mat, "fore", vs, fs)
rs = lambda t: 19.4 + (t - 24) * .050
def strip(name, mat, pts, hw, th):                                        # pletina: pts = (angulo, t, radio)
    R = []
    for a, t, r in pts: c, tt = P_(a, t, r), A(0, -np.sin(np.radians(a)), np.cos(np.radians(a))); nn = A(0, np.cos(np.radians(a)), np.sin(np.radians(a))); R.append([c + tt * sx * hw * q + nn * y for sx, q, y in ((-1, 1, 0), (-1, 1, th * .7), (-1, .8, th), (1, .8, th), (1, 1, th * .7), (1, 1, 0))])
    loft(name, mat, "fore", R)
AN = (4, 62, 118, 180, 236, 300)
for i, a in enumerate(AN):
    strip("pletina%d" % i, "steel", [(a, 21.5, rs(24) + 1.6), (a, 30, rs(30) + .8), (a, 60, rs(60)), (a, 98, rs(98) + .6), (a, 104, 27.4), (a, 121, 28.2)], 3.7, 2.8); nn = P_(a, 0, 1)
    for t, m_ in ((24.8, "brass"), (55.5, "iron"), (87.5, "iron"), (108, "brass"), (116, "brass")): hexa("rv%d_%d" % (i, t), m_, P_(a, t, (rs(t) if t < 100 else 27.9) + 2.6), nn, 0, 1.6, 1.8, "fore")
hoop("aro0", "iron", 52, 59, rs(55) + .9); hoop("aro1", "iron", 84, 91, rs(87) + .9)
cyl("eje0", "iron", O, I3, 28, 106, 6.0, 8, 1, "fore")                      # alma, resorte y mangueras
sp = []
for k in range(9): t = 37 + k * 6.6; sp.append(k); loft("esp%d" % k, "steel", "fore", [[P_(a_, t + a_ / 360 * 6.6 + dt, rr) for rr, dt in ((8.2, -1.5), (10.8, -1.5), (10.8, 1.5), (8.2, 1.5))] for a_ in range(0, 361, 30)])
cyl("tope0", "brass", O, I3, 31, 35.5, 11, 8, 1, "fore"); cyl("tope1", "brass", O, I3, 98.5, 103, 11, 8, 1, "fore")
for k, (a0, a1, m_, r_) in enumerate(((92, 78, "hose", 2.5), (84, 104, "black", 2.2), (30, 38, "black", 2.4), (150, 142, "hose", 2.0))): tube("mang%d" % k, m_, [P_(a0, 28, 14.6), P_(a0 + (a1 - a0) * .2, 42, 16), P_((a0 + a1) / 2 + 6 * (-1) ** k, 66, 16.4), P_(a1, 88, 17.4), P_(a1, 106, 20)], r_, 6, A(0, .3, 1), "fore")
strip("tir0", "iron", [(58, 59.5, rs(60) - 1.6), (31, 72, rs(72) * .9 - 1), (4, 85, rs(85) - 1.6)], 1.6, 1.6); strip("tir1", "iron", [(4, 59.5, rs(60) - 1.6), (31, 72, rs(72) * .9 + .6), (58, 85, rs(85) - 1.6)], 1.6, 1.6)
def piston(tag, a, r0, r1, w):                                            # vastago brillante, camisa de hierro y horquillas
    p, q = P_(a, 25, r0), P_(a, 112, r1); u = lambda f: p + (q - p) * f; up = A(0, .4, .9); tube(tag + "v", "chrome", [u(0), u(.5)], w * .5, 8, up, "fore"); tube(tag + "c", "iron", [u(.42), u(.44), u(.94), u(.97)], [(w * .8, w * .8), (w, w), (w, w), (w * .7, w * .7)], 8, up, "fore"); tube(tag + "a", "brass", [u(.40), u(.46)], w * 1.16, 8, up, "fore"); tube(tag + "b", "brass", [u(.86), u(.90)], w * 1.12, 8, up, "fore")
    tn = A(0, -np.sin(np.radians(a)), np.cos(np.radians(a)))
    for j, f in enumerate((0, .985)): hexa(tag + "h%d" % j, "iron", u(f), tn, -w * 1.15, w * 1.15, w * .98, "fore", 8); hexa(tag + "i%d" % j, "brass", u(f), tn, -w * 1.4, w * 1.4, w * .42, "fore")
piston("pi", 149, 24.2, 29.6, 4.5); piston("pd", 33, 24.0, 28.8, 3.8)
# ---------- encaje de cuero con correa y hebilla
loft("cuero", "leather", "fore", [fg(99, 24), fg(100, 27), fg(103.5, 28.6), fg(106, 27.6), fg(125, 28.6), fg(150, 29.5), fg(154, 27.5)])
ring("correa", "black", 122, 131, 31.0, .8); strip("hebilla", "brass", [(90, 120.5, 30.6), (90, 132.5, 30.6)], 5.8, 1.6); ring("codo", "iron", 152, 178, 23, 6); cyl("eje", "brass", A(168, 0, 0), Zx, -26, 26, 9, 8, 1.2, "fore"); ring("brazo", "steel", 182, 300, 29, 4)
for o_ in OUT:                                                      # armazon mas corto: que el cuero asome sobre el titulo
    if o_["grp"] == "fore": o_["v"] = [[t if t < 31 else 31 + (t - 31) * .80 if t < 131 else t - 20, u, v] for t, u, v in o_["v"]]
exec(s_[s_.index("# ---------- hacha del juego"):].replace("armlow.json", "armlow_mec.json"))
