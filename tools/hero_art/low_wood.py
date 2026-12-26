"""Brazo de MADERA improvisado en estilo del juego (solo para la imagen). Misma pose que low_arm.py. -> out/hero/scene/armlow_wood.json"""
import os
D_ = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(D_, "low_mec.py"); m_ = open(__file__, encoding="utf-8").read(); exec(m_[:m_.index("# ---------- dedos")])
WOOD = ("wooda", "woodb", "woodc")
def digit(tag, J, Fs, w, first=0, mats=("wooda",) * 3, tape=None):
    n = len(J) - 1
    for i in range(first, n):
        L = np.linalg.norm(J[i + 1] - J[i]); F, o = Fs[i], J[i]; a, b = w * (1 - .05 * i), w * (1 - .05 * (i + 1)); up = F[2]; mt = mats[i]
        if i < n - 1:
            bar(f"{tag}c{i}", "iron", o, F, [(1, a * .5, a * .5, a * .2, 0, 0), (L - 1, b * .5, b * .5, b * .2, 0, 0)]); s0, s1 = 4.2, L - 4.4
            bar(f"{tag}s{i}", mt, o, F, [(s0, a * .86, a * .82, a * .34, 0, 0), (s0 + 1.8, a * 1.02, a * .98, a * .34, 0, 0), (s1 - 1.8, b * 1.0, b * .96, b * .34, 0, 0), (s1, b * .84, b * .8, b * .32, 0, 0)])
            if mt != "steel": hexa(f"{tag}r{i}", "iron", o + F.T @ A((s0 + s1) / 2, 0, a * .92), up, 0, 1.2, a * .26)
        else: bar(f"{tag}t", mt, o, F, [(3.6, a * .84, a * .8, a * .32, 0, 0), (5.4, a * .99, a * .95, a * .36, 0, 0), (L - 2, b * .95, b * .88, b * .4, 0, 0), (L + b * .3, b * .78, b * .68, b * .34, 0, -b * .06), (L + b * .5, b * .5, b * .42, b * .2, 0, -b * .1)])
        if tape == i: t0 = 6.4; bar(f"{tag}cinta", "tape", o, F, [(t0, a * 1.10, a * 1.07, a * .4, 0, 0), (t0 + 6.8, b * 1.12, b * 1.08, b * .42, 0, 0)]); bar(f"{tag}cinta2", "tape", o, F, [(t0 + 4.4, a * 1.16, a * 1.13, a * .42, 0, 0), (t0 + 8.4, b * 1.15, b * 1.12, b * .42, 0, 0)])
        if i > 0:
            G1 = un(Fs[i][1]); G0 = Fs[i][0] + Fs[i - 1][0]; G0 = un(G0 - G1 * (G0 @ G1)); H = np.array([G1, G0, np.cross(G1, G0)]); cyl(f"{tag}h{i}", "leather", J[i], H, -a * .78, a * .78, a * .90, 8, 1.4); cyl(f"{tag}p{i}", "steel", J[i], H, -a * 1.06, a * 1.06, a * .42, 6, .5)
FM = [("wooda", "woodb", "wooda"), ("woodb", "wooda", "woodb"), ("wooda", "wooda", "wooda"), ("steel", "steel", "steel")]
for i in range(4):
    J = finger(i); digit("f%d" % i, J, frames(J, lambda m: m - A(m[0], *cH(m[0]))), WD[i], 0, FM[i], 2 if i == 2 else None); cyl("k%d" % i, "leather", KN[i], np.eye(3), -WD[i] * .86, WD[i] * .86, WD[i] * 1.0, 8, 1.6)
TJ = [A(17, -4, -54), A(35.5, -21, -30), A(28.5, -50.5, -15.5), A(9, -55, .5)]; TW = 8.0
def td(m): return A(.55, -.75, -.25) if m[2] < -30 else un(m - A(m[0], *cH(m[0]))) + A(.35, -.3, -.25)
TF = frames(TJ, td); digit("th", TJ, TF, TW, 1, ("woodb", "woodc", "woodb"))
# ---------- palma: cuatro tablas, zuncho de acero y vuelta de cinta
def sec(z, x0, x1, y0, y1, c, bulge=1.5): m = (x0 + x1) / 2; return [A(x1, y0 + c, z), A(x1, y1 - c, z), A(x1 - c, y1, z), A(m, y1 + bulge, z), A(x0 + c, y1, z), A(x0, y1 - c, z), A(x0, y0 + c, z), A(x0 + c, y0, z), A(m, y0 - bulge * .4, z), A(x1 - c, y0, z)]
ZT = [-65, -47, -29, -24, -9, -3]; ip = lambda z, v: float(np.interp(z, ZT, v)); xl = lambda z: ip(z, [-20, -26.5, -31.4, -32, -32, -31]); xr = lambda z: ip(z, [22, 26.5, 30.6, 31.4, 32.4, 31.4]); yf = lambda z: ip(z, [-12.4, -13.8, -11.8, -8.6, -6.8, -6.4]); yb = lambda z: ip(z, [14.5, 16, 15.4, 14.6, 11.6, 10])
loft("nucleo_p", "iron", "hand", [sec(z, xl(z) + 2.5, xr(z) - 2.5, yf(z) + 3, yb(z) - 2, 4) for z in (-64, -47, -29, -24, -6)])
for k, (f0, f1, m_, dy, zt) in enumerate(((0, .25, "woodb", 0, -5), (.262, .5, "wooda", -.7, -7), (.512, .75, "woodc", .2, -6), (.762, 1, "woodb", -.3, -5))):
    P = []
    for j, z in enumerate((-65.5, -64, -47, -29, -24, zt - 1.5, zt)):
        w_ = xr(z) - xl(z); e_ = 1.3 if j in (0, 6) else 0; P.append(sec(z, xl(z) + w_ * f0 + e_, xl(z) + w_ * f1 - e_, yf(z) + dy + e_, yb(z) - e_, 1.9, 0))
    loft("tabla%d" % k, m_, "hand", P)
loft("zuncho", "steel", "hand", [sec(z, xl(z) - 1.3, xr(z) + 1.3, yf(z) - 2.0, yb(z) + 1.4, 3) for z in (-60.5, -54)])
for k, x in enumerate((-16.5, -7, 2.5)): hexa("torn%d" % k, "iron", A(x, yf(-57) - 2.2, -57.2), A(0, -1, 0), 0, 1.5, 1.9)
loft("cinta_p", "tape", "hand", [sec(z, xl(z) - .9, xr(z) + .9, yf(z) - 1.7, yb(z) + 1.0, 3) for z in (-44, -33.5)]); loft("cinta_p2", "tape", "hand", [[A(p[0], p[1], p[2] + p[0] * .10) for p in sec(z, xl(z) - 1.5, xr(z) + 1.5, yf(z) - 2.4, yb(z) + 1.5, 3)] for z in (-41, -35)])
tube("ten0", "wooda", [(9, -1, -61), (14, -5, -54), (22, -11, -44), (30, -17.2, -35.4), (32, -18.7, -33.2)], [(8, 8), (12, 11.2), (12.8, 11.6), (10.6, 9.8), (8.6, 8)], 7)
G1 = TF[1][1]; H = np.array([G1, TF[1][0], np.cross(G1, TF[1][0])]); cyl("tenh", "leather", TJ[1], H, -TW * .86, TW * .86, TW * .95, 8, 1.4); cyl("tenp", "steel", TJ[1], H, -TW * 1.06, TW * 1.06, TW * .44, 6, .5); nb = A(.42, -.88, -.1); hexa("perno", "steel", A(16.5, -7, -50.5), nb, 9, 14, 3.0); hexa("perno2", "iron", A(26.4, -14.6, -39.4), nb, 8, 13.2, 2.2)
# ---------- muneca: cuerda enrollada
TH = np.radians(15); WC = A(3.1, 1.5, -61); dn = un(A(-np.sin(TH), .06, -np.cos(TH))); r0 = A(np.cos(TH), 0, -np.sin(TH)); rx = un(r0 - dn * (r0 @ dn)); Ff = np.array([dn, rx, np.cross(dn, rx)])
if Ff[2][1] > 0: Ff[2] = -Ff[2]
Zx = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); cyl("bola", "leather", A(1.2, 1, 0), Zx, -78, -64, 21.5, 12, 2)
N = 12; O = A(0, 0, 0); I3 = np.eye(3); P_ = lambda a, t, r: A(t, r * np.cos(np.radians(a)), r * np.sin(np.radians(a))); fg = lambda t, r, ph=.5, sl=0: [p + A(sl * p[2], 0, 0) for p in ngon(O, I3, t, r, N, ph)]
for k in range(7): t = 5 + k * 3.9; r_ = (22.6, 23.6, 23.2, 24.0, 23.4, 24.2, 23.6)[k]; sl = (.03, -.04, .05, .0, -.05, .03, -.02)[k]; loft("cuerda%d" % k, "rope" if k % 2 else "rope2", "fore", [fg(t, r_ - 1.6, k * .5, sl), fg(t + 1.1, r_, k * .5, sl), fg(t + 3.1, r_, k * .5, sl), fg(t + 4.2, r_ - 1.6, k * .5, sl)])
tube("nudo", "rope", [P_(98, 13, 23), P_(90, 17, 26.6), P_(82, 21, 23)], 3.4, 6, A(0, .3, 1), "fore"); tube("cabo0", "rope2", [P_(91, 17, 26.4), P_(95, 25, 29.5), P_(97, 35, 32.8), P_(94, 44, 33.4)], 1.7, 6, A(0, 1, .2), "fore"); tube("cabo1", "rope", [P_(88, 17, 26.4), P_(83, 24, 29), P_(81, 33, 32.6)], 1.7, 6, A(0, 1, .2), "fore")
# ---------- antebrazo: siete duelas, fleje, cinta, encaje de cuero
AN = [90 + 360 / 7 * k for k in range(7)]; rb_ = lambda t: 21.8 + (t - 28) * .075; TK = 7.6; HW = lambda t: (rb_(t) + TK) * np.tan(np.pi / 7) * .93
def stave(name, mat, a, pts, bev=.86):
    nn, tt = A(0, np.cos(np.radians(a)), np.sin(np.radians(a))), A(0, -np.sin(np.radians(a)), np.cos(np.radians(a))); loft(name, mat, "fore", [[A(t, 0, 0) + tt * sx * hw * q + nn * r for sx, q, r in ((-1, .8, r0_), (-1, 1, r1_ - 1.8), (-1, bev, r1_), (1, bev, r1_), (1, 1, r1_ - 1.8), (1, .8, r0_))] for t, hw, r0_, r1_ in pts])
for k, a in enumerate(AN):
    t0 = 31 + (0, 2.5, -1, 1.5, 0, 2, .8)[k]; dr = (0, -.8, .4, 0, -.5, .3, -.7)[k]; stave("duela%d" % k, WOOD[(0, 2, 1, 0, 2, 0, 1)[k]], a, [(t0, HW(t0) - 1.2, rb_(t0) + 1, rb_(t0) + TK - 1.4), (t0 + 1.6, HW(t0), rb_(t0), rb_(t0) + TK + dr), (70, HW(70), rb_(70), rb_(70) + TK + dr), (91, HW(91), rb_(91), rb_(91) + TK + dr)])
cyl("alma", "black", O, I3, 28, 112, 20, 8, 1, "fore")
def wrap(name, mat, t0, t1, off, sl=0):                                    # banda cenida a las duelas
    R = []
    for t, o_ in ((t0, off - .7), (t0 + .5, off), (t1 - .5, off), (t1, off - .7)):
        r = []
        for a in AN:
            nn, tt = A(0, np.cos(np.radians(a)), np.sin(np.radians(a))), A(0, -np.sin(np.radians(a)), np.cos(np.radians(a)))
            for sx in (-1, 1): p = nn * (rb_(t) + TK + o_) + tt * sx * (HW(t) * .90); r.append(p + A(t + sl * p[1], 0, 0))
        R.append(r)
    loft(name, mat, "fore", R)
wrap("fleje", "steel", 38, 43.5, 1.6)
for a in AN: hexa("cl%d" % a, "iron", P_(a, 40.8, rb_(41) + TK + 1.4), P_(a, 0, 1), 0, 1.5, 1.9, "fore")
wrap("cinta0", "tape", 64, 76, 1.2, .05); wrap("cinta1", "tape", 70, 81, 1.9, -.07); wrap("cinta2", "tape", 67, 74, 2.5, .10)
nn, tt = A(0, 0, 1), A(0, -1, 0); zf = rb_(53) + TK + .15                   # marcas de dias: grupo de cinco en la duela del frente
def mark(name, p, q, w=.75):
    d_ = un(A(*q) - A(*p)); s = np.cross(d_, A(0, 0, 1)); loft(name, "burn", "fore", [[c + s * w * i + A(0, 0, h) for i, h in ((-1, -.6), (-1, .35), (1, .35), (1, -.6))] for c in (A(*p), A(*q))])
for k in range(4): x = -6.6 + k * 3.5; mark("dia%d" % k, (47.5 + (k % 2) * .8, x, zf), (58.6 - (k % 3) * .6, x + .5, zf + .3))
mark("dia4", (57.4, -8.4, zf + .3), (48.8, 6.4, zf + .1), .8)
for k in range(2): a = AN[1] if k == 0 else AN[6]; hexa("clavo%d" % k, "iron", P_(a, 54, rb_(54) + TK - .8), P_(a, 0, 1), 0, 1.8, 1.7, "fore")
loft("cuero", "leather", "fore", [fg(88.4, 35), fg(89.2, 40), fg(92.8, 41.6), fg(95.4, 39.6), fg(125, 39.6), fg(150, 39), fg(154, 33)]); ring_ = lambda n_, m_, t0, t1, r: loft(n_, m_, "fore", [fg(t0, r - .8), fg(t0 + .8, r), fg(t1 - .8, r), fg(t1, r - .8)])
ring_("correa", "black", 101, 109, 41.4); stave("hebilla", "brass", 90, [(99.6, 6.6, 38, 42.4), (110.4, 6.6, 38, 42.4)]); stave("hebilla2", "black", 90, [(102.6, 4, 38, 42.7), (107.4, 4, 38, 42.7)])
for k in range(6): a = 15 + 60 * k; hexa("tach%d" % k, "brass", P_(a, 97.6, 38.4), P_(a, 0, 1), 0, 2.2, 1.6, "fore")
ring_("codo", "iron", 152, 178, 26); ring_("brazo", "woodb", 182, 300, 33.5)
exec(s_[s_.index("# ---------- hacha del juego"):].replace("armlow.json", "armlow_wood.json"))
