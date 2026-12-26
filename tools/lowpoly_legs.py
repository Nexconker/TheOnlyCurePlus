"""3.6.0: piernas low-poly del mismo estilo que los brazos (lowpoly_arms.py). Marco local en milesimas: t = 500 - 1000y (baja hacia el suelo), f hacia fuera, d hacia
atras; angulos: 0 = delante, 90 = fuera, 180 = detras, 270 = dentro. Corte: tobillo t=425, pantorrilla t=250, muslo t=100.
python lowpoly_legs.py prep               -> out/sect_legs.json (secciones reales de pierna y munon)
python lowpoly_legs.py out/lp/jL [filtro] -> json para blender_to_x.py"""
import os, sys, json, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
from lowpoly_kit import A, un, Model, Frame, Skin, Ell, _N, corners, ATLAS, ZONE_T
HERE = os.path.dirname(os.path.abspath(__file__)); I3 = np.eye(3); FA = np.array([[0, 1., 0], [0, 0, 1], [1, 0, 0]]); GR = 500.            # FA: ejes de un pasador que cruza la pierna
TB = "_tomb" if os.environ.get("TOMB") else ""                     # TOMB=1: medidas del cuerpo de Tomb (submod TombBody)
CUT = {"Ankle": 425., "": 250., "Thigh": 100.}; PART = {"Ankle": "Foot", "": "LowerLeg", "Thigh": "UpperLeg"}
def prep():
    """una vez: cortes exactos de la carne visible + munon, por sexo y lado, y las articulaciones"""
    sys.argv = sys.argv[:1]; import build_assets as BA, pose_x as P, export_fit_tomb_shim as TS; from export_sections import section; out = {}; fit = json.load(open(os.path.join(HERE, "out", "fit%s.json" % TB), encoding="utf-8"))
    for sex in ("Male", "Female"):
        b = BA.load_body(sex); b = TS.tomb_only(b) if TB else b; V = np.array(b["verts"], float); F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)], int); cen = V[F].mean(1)
        hand = np.array([any("Hand" in k or "arm" in k.lower() or "Finger" in k for i in t for k in b["weights"][i]) for t in F])
        for side, sg in (("L", 1), ("R", -1)):
            J = {k: np.linalg.inv(np.array(b["offsets"]["Bip01_%s_%s" % (side, k)], float).reshape(4, 4))[3, :3] for k in ("Thigh", "Calf", "Foot")}; sg = 1 if J["Foot"][0] > 0 else -1
            src = dict(o=[float(J["Foot"][0]), .5, float(J["Foot"][2])], axis=[0, -1, 0], front=[sg, 0, 0], down=[0, 0, 1], rings={"0": 0}, bones=fit["bodies"][sex]["legs"][side]["bones"], foot=fit["bodies"][sex]["legs"][side]["foot"], out=sg)
            f = F[(cen[:, 0] * sg > .002) & (cen[:, 1] < .5) & ~hand]; src["sect"] = {}
            for t in np.arange(100, 427.6, 2.5):
                s = section(V, f, src, t + .013)
                if s: src["sect"]["%.1f" % t] = s
            src["skin"] = [(((V[g] - np.array(src["o"])) @ np.array([src["axis"], src["front"], src["down"]]).T) * 1000).tolist() for g in f if V[g][:, 0].mean() * src["out"] > .002 and V[g][:, 1].min() < .27 and V[g][:, 1].mean() < .33]
            src["low"] = {"%.1f" % t: z for t in np.arange(430, 498, 2.5) for z in [section(V, f, src, t + .013)] if z}       # el pie de verdad (para que la protesis quepa en un zapato)
            q = lambda j: ((j - np.array(src["o"])) @ np.array([src["axis"], src["front"], src["down"]], float).T * 1000).round(2).tolist()
            src["knee"], src["ankle"] = q(J["Calf"]), q(J["Foot"]); src["thigh_fit"] = json.load(open(os.path.join(HERE, "out", "fit_thigh.json"), encoding="utf-8"))["tomb" if TB else "van"][sex][side]; out["%s/%s" % (sex, side)] = src
            print(sex, side, "rodilla", src["knee"], "tobillo", src["ankle"], [("%d" % t, [round(float(x)) for x in np.ptp(np.array(src["sect"]["%.1f" % t]), 0)]) for t in (150, 190, 230, 250, 300, 350, 400, 425)])
    json.dump(out, open(os.path.join(HERE, "out", "sect_legs%s.json" % TB), "w"))
class Leg:
    def __init__(s, src, lv, M):
        b = src["bones"]; s.src, s.lv, s.M = src, lv, M; s.TH, s.CA, s.FO = b["thigh"], b["calf"], b["foot"]; s.c, s.h, s.g = (Frame(M, src, x) for x in (s.CA, s.TH, s.FO))      # pantorrilla, muslo, pie
        s.K, s.J = A(*src["knee"]), A(*src["ankle"]); o = np.array(src["o"]) * 1000; ft = src["foot"]; X = sorted(((ft["xmin"] * 1000 - o[0]) * src["out"], (ft["xmax"] * 1000 - o[0]) * src["out"]))
        s.fc, s.fw, s.heel, s.toe = (X[0] + X[1]) / 2, (X[1] - X[0]) / 2, ft["zheel"] * 1000 - o[2], ft["ztoe"] * 1000 - o[2]; s.leg = Skin(s.c, (242, 262, 285, 310, 340, 375, 405), 0.)
        ev = json.load(open(os.path.join(HERE, "out", "leg_env%s_%s.json" % (TB, src["id"])), encoding="utf-8")).get(lv, {}); sc = dict(src); sc["sect"] = dict(src["sect"])      # carne visible + munon en todas las posturas (check_leg_fit.py env)
        for t, z in ev.items():
            k = "%.1f" % (round(float(t) / 2.5) * 2.5); q = np.array(src["sect"].get(k, z), float); z = np.array(z, float); lim = (3.5 if float(t) < 215 else 14.) if k in src["sect"] else 99.; g = np.array([[np.cos(a), np.sin(a)] for a in np.radians(np.arange(0, 360, 10))])
            hq = (q @ g.T).max(0); z = z - g * np.maximum(0, (z * g).sum(1) - hq - lim)[:, None]; sc["sect"][k] = np.vstack([q, z]).tolist()
        s.ce = Frame(M, sc, s.CA); s.ank = Skin(s.ce, (384, 392, 397, 402, 407, 418, 431), 1.3); s.ank.clip = None if TB and s.src["id"].startswith("Male") else (s.ce, 3.4); _, s.ax, s.ay = s.ank.ell(418)
    def bend(s, a=214., b=249.):                                  # lo que sube por encima de la rodilla sigue al muslo
        p = s.M.parts[-1]; o = s.src["o"][1] * 1000; w = {}
        for v in p["V"]: u = min(1., max(0., (o - v[1] - a) / (b - a))); k = u * u * (3 - 2 * u); w[tuple(np.round(v, 3))] = [(s.TH, 1 - k), (s.CA, k)] if .001 < k < .999 else s.CA if k > .5 else s.TH
        p["wt"] = w
    # ---- encajes
    def cuff(s, sk, rim, lip, strap=None):                      # sin pie: brazalete medio fino, a ras de piel
        f, e, t0 = s.c, s.ank, 391.; f.wrap("cuff", sk, e, [(t0, -1.1), (t0 + 1.2, .3), (t0 + 10, .5), (t0 + 20, .5), (t0 + 29, .4)], caps=(1, 1), sock=True); f.wrap("cuffrim", rim, e, ((t0 - .6, -1), (t0, 1.7), (t0 + 6, 1.7), (t0 + 6.6, 0)))
        f.wrap("cufflip", lip, e, ((t0 + 25, 0), (t0 + 25.6, 1.7 + (3.2 if TB and s.src["id"].startswith("Male") else 0)), (t0 + 40, 1.7 + (3.2 if TB and s.src["id"].startswith("Male") else 0)), (t0 + 41.6, -1), (t0 + 42.6, -8), (t0 + 43, -14)), caps=(0, 1))
        if strap: f.strap(e, t0 + 11, t0 + 17, 1.4, *strap, a=60)
        return e
    def socket(s, sk, rim, strap=None):                         # sin pantorrilla: sube por encima de la rodilla
        e = Skin(s.ce, (186, 200, 213, 230, 240, 251, 262), lambda t: 4.2 if t < 236 else 2.2 if t < 252 else 0.); f = s.c
        f.wrap("socket", sk, e, [(t, 0) for t in (191, 202, 214, 224, 234, 243)] + [(252.5, 0), (258, -8)], caps=(1, 1), sock=True); s.bend(); f.wrap("rim", rim, e, ((187, -2.6), (187.8, 2.6), (196, 2.6), (197, 0)), caps=(1, 0)); s.bend()
        for k, t in enumerate(strap[2:] if strap else ()): n = len(s.M.parts); f.strap(e, t, t + 7, 1.5, strap[0], strap[1], a=60); ps = s.M.parts; [(ps.append(ps.pop(n)), s.bend()) for _ in range(len(ps) - n)]
        c, x, y = e.ell(249); s.E = Ell([(230, tuple(c[1:] if len(c) > 2 else c), x + .6, y + .6), (262, tuple(c[1:] if len(c) > 2 else c), x + .6, y + .6)]); return e, 256.
    def tring(s, u, cl, dy=0., n=14, rest=False, yb=.392):       # muslo: borde inclinado (ingle baja, cadera alta), con lo que la carne se mueve al andar; igual que en 3.5
        T = s.src["thigh_fit"]; cx, cz = T["c"]; ys = T["ys"]; N = len(T["rest"][0]); o = 1 if cx > 0 else -1; R, Y = [], []
        for k in range(n):
            th = 2 * math.pi * k / n; w = (math.cos(th) * o + 1) / 2; w = w * w * (3 - 2 * w); yt = .424 + .050 * w - .004 * max(0., math.sin(th)) ** 2; y = yt + (yb - yt) * u + dy; Y.append(y); j = round(k * N / n); i = min(len(ys) - 1, max(0, round((y - ys[0]) / .005))); r = 0.
            for kk in (i - 1, i, i + 1):
                kk = min(len(ys) - 1, max(0, kk))
                if rest: r = max(r, T["rest"][kk][j]); continue
                for d in range(-4, 5): a, b = T["rest"][kk][(j + d) % N], T["walk"][kk][(j + d) % N]; r = max(r, a + min(.014, b - a) * min(1., max(0., math.sin(th) * 2 + .6)))
            R.append(r)
        for _ in range(0 if rest else 2): R = [max(R[k], (R[k - 1] + R[k] * 2 + R[(k + 1) % n]) / 4) for k in range(n)]
        lim = max(0., abs(cx) - .0035); out = []
        for k in range(n):
            th = 2 * math.pi * k / n; dx, dz = math.cos(th), math.sin(th); r = R[k] + cl / 1000
            if dx * o < -1e-6: r = min(r, lim / (-dx * o))
            out.append(s.h.L((cx + dx * r, Y[k], cz + dz * r)))
        return out
    def tsocket(s, sk, rim, hoop, bolt, strap=None):
        f = s.h; R = [s.tring(u, 3.2) for u in (0, .3, .65, 1)]; uv = []; n = 14
        for i in range(3): uv += [[(k / n, i / 3), ((k + 1) / n, i / 3), ((k + 1) / n, (i + 1) / 3), (k / n, (i + 1) / 3)] for k in range(n)]
        f.loft("socket", sk, R, (0, 1), sock=uv); f.loft("rim", rim, [s.tring(0, -5.5, d, rest=True) for d in (-.010, -.004)] + [s.tring(0, 4., .003)] + [s.tring(0, 3.2 + c, d) for d, c in ((.004, 2.4), (.001, 4.), (-.006, 3.8), (-.010, .3))], (0, 0))
        g = s.tring(1, 3.2); c = sum(g) / n; up = lambda t, o: [A(t, *(c[1:] + (p - c)[1:] * (1 + o / np.linalg.norm((p - c)[1:])))) for p in g]
        f.loft("thoop", hoop, [up(t, o) for t, o in ((95, .2), (95.6, 2.6), (106, 2.6), (107.5, -1), (109, -14))], (0, 1))
        for k in range(0, n, 2): p = (up(101, 2.5)[k] + up(101, 2.5)[(k + 1) % n]) / 2; f.bolt("tb%d" % k, bolt, p, p - A(101, *c[1:]), 1.5, 2.2)
        if strap:                                                # correa que sigue el borde inclinado
            q = [s.tring(u, o) for u, o in ((.42, 3.), (.44, 4.8), (.58, 4.8), (.60, 3.))]; f.loft("tstrap", strap[0], q, (0, 0)); k = 3; a = [(x[k] + x[(k + 1) % n]) / 2 for x in (s.tring(.38, 5.), s.tring(.64, 5.))]
            w = un(a[1] - a[0]); t_ = un(s.tring(.5, 5)[(k + 1) % n] - s.tring(.5, 5)[k]); nn = np.cross(w, t_); nn = nn if nn @ (a[0] - c) > 0 else -nn; f.bar("tbuckle", strap[1], a[0], np.array([w, t_, nn]), [(0, 6, 1.6, .5, 0, 0), (np.linalg.norm(a[1] - a[0]), 6, 1.6, .5, 0, 0)])
        x, y = (np.ptp(np.array(g)[:, i]) / 2 for i in (1, 2)); return A(109, *c[1:]), x, y
    # ---- contornos
    def shin(s, t0, t1, prof, r1, c1=(0., 2.), k0=0.):             # de la pierna de verdad al tobillo: prof = escala, r1 = semiejes al final
        S = []; n = len(prof)
        for i, k in enumerate(prof):
            u = i / (n - 1); t = t0 + (t1 - t0) * u; c, x, y = s.leg.ell(min(max(t, 245), 402)); w = max(0., (u - .55) / .45); w = w * w * (3 - 2 * w); c = c * (1 - w) + A(*c1) * w; S.append((t, tuple(c), (x * k + k0) * (1 - w) + r1[0] * w, (y * k + k0) * (1 - w) + r1[1] * w))
        return Ell(S)
    def taper(s, p0, x0, y0, t1, p1, x1, y1, prof=(1, 1, 1, 1, 1)): n = len(prof); return Ell([(p0[0] + (t1 - p0[0]) * u, tuple(A(*p0[1:]) * (1 - u) + A(*p1) * u), (x0 * (1 - u) + x1 * u) * k, (y0 * (1 - u) + y1 * u) * k) for u, k in zip(np.linspace(0, 1, n), prof)])
    # ---- articulaciones
    def pin(s, f, n, c, h, r, mat, cap, hub=None, rc=None):          # pasador cruzado con tapas
        f.cyl(n, mat, c, FA, -h, h, r, 8, 0)
        for k, sg in enumerate((-1, 1)): f.cyl("%scap%d" % (n, k), cap, c, FA, *sorted((sg * (h - .5), sg * (h + 3))), rc or r * .82, 8, .9)
        if hub: f.cyl(n + "hub", hub, c, FA, -h * .55, h * .55, r * 1.45, 10, 1)
    def ear(s, f, n, mat, p, q, w0, w1, x, th):                   # pletina plana (plano t-d) de p a q, a la distancia lateral x del eje
        p, q = p + A(0, x, 0), q + A(0, x, 0); w = un(q - p); f.bar(n, mat, p, np.array([w, A(0, 1, 0), np.cross(w, A(0, 1, 0))]), [(-w0 * .7, th, w0 * .6, .5, 0, 0), (0, th, w0, .5, 0, 0), (np.linalg.norm(q - p), th, w1, .5, 0, 0), (np.linalg.norm(q - p) + w1 * .7, th, w1 * .6, .5, 0, 0)])
    def ball(s, mat, r=15.): s.g.ball("football", mat, s.J, r, 10, 6, ax=A(0, 1, 0))
    def sec(s, d, w, top, bot, cx=0., c=.32, r=None):                # corte del pie a la distancia d: suela plana, empeine matado
        x = s.fc + cx; h = bot - top; e = min(w, h) * c; return [A(bot, x - w, d), A(bot, x + w, d), A(top + e, x + w, d), A(top + e * .3, x + w - e * .75, d), A(top, x + w * .34, d), A(top, x - w * .34, d), A(top + e * .3, x - w + e * .75, d), A(top + e, x - w, d)]
    def D(s, u): return s.heel + (s.toe - s.heel) * u               # 0 = talon, 1 = punta
    def pad(s, n, mat, S, t0, t1): s.g.loft(n, mat, [[A(t, s.fc + sg * w + cx, s.D(u)) for u, w, cx in S for sg in (1,)] + [A(t, s.fc - w + cx, s.D(u)) for u, w, cx in S[::-1]] for t in (t0, t1)])
SOLE = lambda W, k=1.: [(0., .42 * W * k, 0), (.05, .62 * W * k, 0), (.22, .66 * W * k, 0), (.48, .66 * W * k, 1), (.72, .92 * W * k, 1), (.88, .88 * W * k, -1), (.97, .62 * W * k, -3), (1., .36 * W * k, -4)]
# ================================================================ madera: rudimentaria a proposito, como el brazo de la bola
def stick(a, f, n, env, t0, t1, mat="wooda", N=10):                  # palo tallado a hachazos
    R = []; TS = np.linspace(t0, t1, 6)
    for i, t in enumerate(TS): R.append([env.P(t, 360 / N * k + 7 * np.sin(k * 2.4), 1.0 * np.sin(k * 5 + i * 2.1)) for k in range(N)])
    f.loft(n, mat, R)
def knob(a, f):                                                 # la bola: remate de madera con suela de cuero
    o = A(0, 0, 0); f.loft("peg_ball", "woodb", [[A(t, 1 * np.sin(k) + r * np.cos(2 * np.pi * k / 10), 2 + r * np.sin(2 * np.pi * k / 10)) for k in range(10)] for t, r in ((459, 13), (466, 21), (475, 26.5), (485, 27.5), (493, 24))]); f.cyl("peg_sole", "leather", A(0, 0, 2), I3, 492, 500, 24.6, 10, 1.6)
    for k in range(4): q = 2 * np.pi * (k + .3) / 4; c = A(478, 26 * np.cos(q), 2 + 26 * np.sin(q)); f.bolt("peg_nail%d" % k, "iron", c, A(0, np.cos(q), np.sin(q)), 1.6, 1.8)
def leg_wood(a):
    f = a.c
    if a.lv == "Ankle":
        a.cuff("leather", "leather", "leather", ("black", "iron")); e = Ell([(424, (0, 0), a.ax * .82, a.ay * .74), (440, (0, 1), 17, 18), (470, (0, 2), 14, 14)]); stick(a, f, "peg_pole", e, 423, 464)
        for k in range(3): f.hoop("peg_rope%d" % k, "rope", e, 446 + k * 3.2, 449.3 + k * 3.2, (2.4, 2.9, 2.4)[k], 3.4, 10, k * 14, .9)
        knob(a, f); return
    if a.lv == "":
        e, t0 = a.socket("leather", "leather", ("black", "iron", 199, 236)); c, x, y = e.ell(252); env = a.taper(A(t0 - 2, *c), x * .90, y * .90, 464, (0, 2), 13.5, 13.5, (1.02, .98, .93, .97, 1)); f.wrap("remate", "leather", a.E, ((249, .2), (250, 1.7), (255, 1.5), (257, -6)), caps=(0, 1)); T0 = t0 - 2; tr = 400.
    else:
        p, x, y = a.tsocket("leather", "leather", "leather", "iron", ("black", "iron")); h = a.h; e2 = a.taper(p - A(2, 0, 0), x * .84, y * .84, 214, a.K[1:], 21, 22, (1., .94, .93, .97, 1)); stick(a, h, "tpalo", e2, 106, 213)
        for k in range(3): h.hoop("tcuerda%d" % k, "rope", e2, 120 + k * 3.3, 123.4 + k * 3.3, (2.6, 3.0, 2.5)[k], 3.4, 10, k * 14, .9)
        h.hoop("tzuncho", "iron", e2, 198, 206, 1.4, 3); [a.ear(h, "horq%d" % k, "iron", A(200, *a.K[1:]), a.K, 8, 9, sg * 23.5, 1.5) for k, sg in enumerate((-1, 1))]; a.pin(h, "kpin", a.K, 24.5, 5, "iron", "iron")
        env = a.taper(A(222, *a.K[1:]), 20, 21, 464, (0, 2), 13.5, 13.5, (.98, 1.04, .97, .98, 1)); f.loft("rodilla", "woodb", [[A(t, a.K[1] + r * 1.0 * np.cos(2 * np.pi * k / 10), a.K[2] + r * np.sin(2 * np.pi * k / 10)) for k in range(10)] for t, r in ((217, 12), (222, 19), (234, 21), (244, 20.5))]); T0 = 240.; tr = 262.
        f.hoop("zuncho", "iron", env, 244, 251, 1.6, 3)
    stick(a, f, "peg_pole", env, T0, 463)
    for k in range(4): f.hoop("peg_rope%d" % k if tr > 380 else "cuerda%d" % k, "rope", env, tr + k * 3.3, tr + 3.4 + k * 3.3, (2.6, 3.0, 2.5, 2.9)[k], 3.4, 10, k * 14, .9)
    f.hoop("peg_iron", "iron", env, 448, 455, 1.6, 3, 10); knob(a, f)
# ================================================================ mecanica: esqueleto de acero, muelle y pistones
def cage(a, f, env, t0, t1, tag, rods=(35, 90, 145, 215, 270, 325), hoops=(.34, .70), spring=True):
    z = lambda u: t0 + (t1 - t0) * u
    for i, q in enumerate(rods):
        f.strip("%sbar%d" % (tag, i), "steel", env, [(q, z(u), o) for u, o in ((-.02, 2.2), (.08, 1.4), (.5, 0), (.94, 0), (1.01, 0))], 4.6, 3.2)
        for u, m_ in ((.09, "iron"), (.93, "brass")): p = env.P(z(u), q, 2.8); f.bolt("%srv%d%d" % (tag, i, u * 100), m_, p, p - env.P(z(u), q, -9), 1.7, 2.2)
    for k, u in enumerate(hoops): f.hoop("%saro%d" % (tag, k), "iron", env, z(u) - 3.4, z(u) + 3.4, .7, 3)
    C = lambda u: (env.P(z(u), 0) + env.P(z(u), 180)) / 2
    f.tube("%seje" % tag, "iron", [C(-.02), C(1.)], 6.5, 6)
    if spring: n = 9; f.loft("%smuelle" % tag, "steel", [[C(.18 + .46 * k / (2 * n)) + A(0, r * np.cos(2 * np.pi * (j + .5) / 8), r * np.sin(2 * np.pi * (j + .5) / 8)) for j in range(8)] for k in range(2 * n + 1) for r in (11.5 if k % 2 else 8.4,)], (0, 0)); [f.cyl("%stope%d" % (tag, k), "brass", C(u) * A(0, 1, 1), I3, z(u) - 3.5, z(u) + 3.5, 12.4, 8, 0) for k, u in enumerate((.16, .67))]
    for k, (q, m_, r) in enumerate(((8, "hose", 2.4), (-12, "black", 2.1), (184, "hose", 2.2))): f.tube("%smang%d" % (tag, k), m_, [env.P(z(u), q + w * (-1) ** k, -6.5) for u, w in ((-.02, 0), (.3, 6), (.65, -5), (1., 0))], r, 5)
def piston(f, tag, env, q, ta, tb, o, k=1.):
    p, r = env.P(ta, q, o), env.P(tb, q, o); v = lambda u: p + (r - p) * u; f.tube(tag + "vast", "chrome", [v(.4), v(1)], 2.2 * k, 6); f.tube(tag + "cam", "iron", [v(0), v(.03), v(.5), v(.53)], [3.2 * k, 4.3 * k, 4.3 * k, 3.2 * k], 8, (1, 1)); f.tube(tag + "an", "brass", [v(.46), v(.53)], 4.8 * k, 8, (1, 1))
    for j, u in enumerate((0, 1.)): f.ball("%sro%d" % (tag, j), "steel", v(u), 4. * k, 6, 4)
def foot_mech(a):
    g, W, D = a.g, a.fw, a.D; a.pad("footsole", "black", SOLE(W), 494.5, 500); a.pad("footplate", "iron", [q for q in SOLE(W, .93) if .02 < q[0] < .7] , 490, 494.6)
    J = a.J; hd = D(.70); g.loft("foottoe", "steel", [a.sec(d, w * W, t, 493, cx) for d, w, t, cx in ((hd - 4, .82, 483.5, 1), (D(.86), .80, 486, 0), (D(.95), .58, 489, -2), (D(.985), .40, 490.5, -3))]); g.cyl("foothinge", "iron", A(486.5, a.fc + 1, hd), FA, -W * .84, W * .84, 5.2, 8, 0)
    for k, sg in enumerate((-1, 1)): g.cyl("foothcap%d" % k, "brass", A(486.5, a.fc + 1, hd), FA, *sorted((sg * W * .83, sg * (W * .83 + 2.4))), 4, 6, .6)
    for k, sg in enumerate((-.62, 0, .62)): p, q = A(466, a.fc + sg * W * .38, D(.40)), A(484.5, a.fc + 1 + sg * W * .9, hd + 5); g.tube("footrod%d" % k, "steel" if sg else "chrome", [p, q], 3.2 if sg else 2.4, 6, (1, 1))      # metatarsos
    g.loft("foothorn", "steel", [a.sec(D(u), w * W, t, 491, 0, .4) for u, w, t in ((.03, .34, 474), (.07, .46, 466), (.20, .46, 459), (.34, .42, 459), (.42, .36, 468), (.47, .30, 478))]); g.loft("footheel", "iron", [a.sec(D(u), w * W, t, 494, 0) for u, w, t in ((.0, .44, 484), (.03, .56, 479), (.17, .60, 479), (.20, .52, 484))])
    for k, sg in enumerate((-1, 1)): a.ear(g, "footear%d" % k, "steel", A(464, a.fc * .5, J[2]), J, 10, 9.5, sg * 14.5, 1.8); g.bolt("footb%d" % k, "brass", A(468, a.fc + sg * W * .46, D(.14)), A(0, sg, 0), 1.6, 2.6); g.bolt("footc%d" % k, "brass", A(476, a.fc + sg * W * .46, D(.27)), A(0, sg, 0), 1.6, 2.6)
    a.pin(g, "footpin", J, 17.5, 6., "iron", "brass", rc=4.8); g.tube("foottendon", "chrome", [A(470, a.fc, D(.05)), A(450, 0, D(.10) - 2), A(437, 0, J[2] + 14)], 2.2, 6, (1, 1)); g.tube("foothose", "hose", [A(446, 7, J[2] - 12), A(462, 9, D(.46)), A(480, 8, D(.60))], 1.9, 5)
def yoke(a, f):                                                  # rotula del tobillo, del lado de la pantorrilla
    f.cyl("yoke", "iron", A(0, *a.J[1:]), I3, 418, 425, 17.5, 8, 1.5); f.cyl("yokeb", "steel", A(0, *a.J[1:]), I3, 424, 432, 9.5, 8, 0); f.cyl("yokec", "steel", a.J, FA, -10.5, 10.5, 10, 10, 1)
def leg_mech(a):
    f = a.c; foot_mech(a)
    if a.lv == "Ankle":
        e = a.cuff("leather", "steel", "iron"); yoke(a, f)
        for k in range(8): p = e.P(419.5, 22.5 + 45 * k, 1.6); f.bolt("rem%d" % k, "brass", p, p - e.P(419.5, 22.5 + 45 * k, -9), 1.1, 1.8)
        return
    if a.lv == "":
        e, t0 = a.socket("leather", "iron", ("black", "brass", 200)); f.hoop("proxring", "steel", a.E, 246, 257, 2.4, 5)
        for k in range(8): p = a.E.P(251, 45 * k + 12, 2.2); f.bolt("pb%d" % k, "brass", p, p - a.E.P(251, 45 * k + 12, -9), 1.6, 2.4)
        env = a.shin(254, 420, (1.0, .97, .90, .80, .72, .66, .60), (15.5, 16.5), (0, 0)); T0 = 252
    else:
        p, x, y = a.tsocket("leather", "iron", "steel", "brass", ("black", "brass")); h = a.h; e2 = a.taper(p - A(4, 0, 0), x * .93, y * .93, 208, a.K[1:], 24, 24, (1, .95, .93, .96, 1)); cage(a, h, e2, 106, 206, "t", hoops=(.45,), spring=False); h.wrap("tcollar", "iron", e2, ((198, -3), (199, 1.4), (207, 1.4), (208, -4)), caps=(1, 1))
        for k, q in enumerate((62, 298)): piston(h, "tp%d" % k, e2, q, 116, 192, 6.5)
        for k, sg in enumerate((-1, 1)): a.ear(h, "kear%d" % k, "steel", A(204, *a.K[1:]), a.K, 12, 12, sg * 25, 2)
        a.pin(h, "kpin", a.K, 28, 7, "iron", "brass", rc=8); f.cyl("khub", "steel", a.K, FA, -21, 21, 15.5, 10, 1.4); f.cyl("khubb", "black", a.K, FA, -8, 8, 16.6, 10, 0); f.loft("kneck", "iron", [[A(t, a.K[1] + x_ * sx * 1., a.K[2] + y_ * sx) for x_, y_ in ((-16, -8), (-10, -14), (10, -14), (16, -8), (16, 8), (10, 14), (-10, 14), (-16, 8))] for t, sx in ((236, .8), (244, 1.05), (254, 1.35), (260, 1.4))])
        b = a.shin(256, 420, (.92, .93, .88, .80, .72, .66, .60), (15.5, 16.5), (0, 0)); env = b; T0 = 256; f.hoop("proxring", "steel", env, 254, 263, 2.2, 4)
        piston(f, "kp", Ell([(200, tuple(a.K[1:]), 20, 20), (420, (0, 0), 20, 20)]), 180, 262, 330, 6.)
    cage(a, f, env, T0, 420, "s")
    for k, q in enumerate((62, 298)): piston(f, "p%d" % k, env, q, T0 + 10, 408, 6.8)
    f.wrap("cuello", "iron", env, ((408, -2), (409, 2), (418, 2), (419.5, -3)), caps=(1, 1)); yoke(a, f)
# ================================================================ medica: plastico moldeado azul, con la forma de una pierna de verdad
def foot_med(a):
    g, W, D = a.g, a.fw, a.D; S = ((-.0, .40, 474, 0), (.035, .56, 463, 0), (.12, .62, 453, 0), (.24, .60, 447, 0), (.36, .57, 452, 0), (.50, .62, 464, .5), (.64, .78, 474, 1), (.76, .87, 480, 1), (.88, .82, 484.5, -1), (.96, .60, 488, -3), (.995, .34, 491, -4))
    g.loft("foot", "poly", [a.sec(D(u), w * W, t, 494, cx, .42) for u, w, t, cx in S]); a.pad("footsole", "rubber", SOLE(W, .98), 493, 500); a.M.parts[-1]["smooth"] = False
    g.cyl("footneck", "poly", A(0, 0, a.J[2] + 1), I3, 440, 452, 20, 12, 1.5); g.cyl("footring", "grey", A(0, 0, a.J[2] + 1), I3, 437, 441, 18.5, 12, .8)
    x = a.fc - W * .30; g.loft("footslit", "grey", [[A(t, x + sg * 1., D(u)) for t, sg in ((t0 - .5, -1), (t0 - .5, 1), (497, 1), (497, -1))] for u, t0 in ((.80, 481.2), (.90, 485), (1.001, 490.5))])         # separacion del dedo gordo
    for k, sg in enumerate((-1, 1)): g.bolt("footpin%d" % k, "steel", A(452, sg * 19.5, a.J[2] + 1), A(0, sg, 0), 1., 3.2, 8)
def leg_med(a):
    f = a.c; a.M.smooth = True; foot_med(a); a.ball("grey", 15.5)
    if a.lv == "Ankle": a.cuff("poly", "rubber", "poly"); f.cyl("cup", "grey", A(0, *a.J[1:]), I3, 420, 429, 16.5, 12, 1); return
    if a.lv == "":
        e, t0 = a.socket("poly", "rubber", ("grey", "steel", 200)); env = a.shin(250, 424, (1.02, 1.02, 1.0, .97, .93, .90, .88), (19.5, 21), (0, 1), 1.); T0 = 250.
    else:
        p, x, y = a.tsocket("poly", "rubber", "poly", "steel", ("grey", "steel")); h = a.h; e2 = a.taper(p - A(4, 0, 0), x * .95, y * .95, 214, a.K[1:], 25, 27, (1, .96, .92, .92, 1)); h.wrap("tcascara", "poly", e2, ((104, -1), (105, .8), (125, .6), (150, .4), (175, .4), (200, .4), (211, .4), (214, -5)), 16, caps=(1, 1))
        for k, q in enumerate((90, 270)): h.strip("tcost%d" % k, "poly", e2, [(q, t, .2) for t in (108, 135, 165, 196)], 1., .8)
        a.pin(h, "kpin", a.K, 25, 9, "grey", "steel", rc=6.5); [a.ear(h, "kear%d" % k, "grey", A(206, *a.K[1:]), a.K, 12, 12.5, sg * 22.5, 2) for k, sg in enumerate((-1, 1))]; f.cyl("khub", "grey", a.K, FA, -19, 19, 16.5, 12, 1.5)
        cp = A(232, a.K[1], a.K[2] - 14); f.loft("rotula", "poly", [[cp + A(rt * np.cos(q), rf * np.sin(q), -d) for q in 2 * np.pi * np.arange(12) / 12] for d, rt, rf in ((-3, 20, 18), (3, 20, 18), (8, 16, 14), (10.5, 9, 8))])
        env = a.shin(247, 424, (.80, .93, .97, .95, .92, .90, .88), (19.5, 21), (0, 1), 1.); T0 = 247.
    z = lambda u: T0 + (424 - T0) * u; f.wrap("cascara", "poly", env, ((T0, -3), (T0 + 1.2, .6)) + tuple((z(u), .4) for u in (.10, .22, .34, .46, .58, .70, .82, .92)) + ((417, .4), (418, -1)), 16, caps=(1, 1))
    for k, q in enumerate((100, 270)): f.strip("costura%d" % k, "poly", env, [(q, z(u), .1) for u in (.04, .22, .40, .58, .76, .92)], 1., .8)
    f.wrap("anillo", "grey", env, ((416, -2), (417, .7), (422, .7), (424, -3)), caps=(1, 1)); f.cyl("cup", "grey", A(0, *a.J[1:]), I3, 421, 429, 17, 12, 1)
    for k, u in enumerate((.14, .30)): p = env.P(z(u), 118, .3); f.bolt("torn%d" % k, "steel", p, p - env.P(z(u), 118, -9), .9, 2.3, 8)
    for k in range(4): f.plate("vent%d" % k, "grey", env, z(.42) + k * 7, z(.42) + k * 7 + 2.6, 164, 196, .7, 1, 1, .2)
# ================================================================ cibernetica: carcasas blancas, ranuras negras y oro
def foot_cyber(a):
    """como su mano: carcasas blancas sobre un nucleo negro, banda dorada de nudillos y dedos segmentados; el arco queda en el aire"""
    g, W, D = a.g, a.fw, a.D; sec = lambda u, w, t, b, cx=0., x=0.: [p + A(0, x, 0) for p in a.sec(D(u), w * W, t, b, cx, .34)]
    g.loft("footcore", "black", [sec(*q) for q in ((.05, .42, 468, 488), (.14, .48, 456, 486), (.34, .46, 456, 480), (.52, .60, 468, 485), (.70, .74, 478, 494))])
    g.loft("footheelsh", "white", [sec(*q) for q in ((-.005, .40, 471, 489), (.03, .56, 460, 491), (.13, .62, 453, 490), (.235, .60, 452, 481), (.255, .56, 453, 477))]); a.g.loft("footpadh", "black", [sec(*q) for q in ((.0, .40, 488, 500), (.03, .52, 488, 500), (.17, .54, 488, 500), (.22, .44, 488, 496))])
    g.loft("footbridge", "white", [sec(*q) for q in ((.285, .55, 453, 475), (.30, .60, 452.5, 476), (.43, .62, 459, 479), (.445, .58, 461, 480))]); g.loft("footbridge2", "white", [sec(*q) for q in ((.465, .62, 460.5, 481), (.48, .68, 461, 482), (.60, .78, 470, 488), (.615, .74, 472, 489))])
    g.loft("footgold", "gold", [sec(*q) for q in ((.632, .78, 471, 491), (.645, .83, 471.5, 492), (.695, .86, 475, 494), (.708, .80, 477, 494))]); g.loft("footpadf", "black", [sec(*q) for q in ((.56, .66, 489, 496), (.60, .74, 490, 500), (.705, .80, 492, 500), (.715, .78, 492, 499))])
    X = (-.60, -.155, .235, .61); H = (.22, .165, .165, .15); L = (1., .985, .95, .90); mir = 1.                       # f negativa = dentro: dedo gordo
    for k in range(4):
        x = X[k] * W; w = H[k]; u0, u1 = .722, L[k]; um = u0 + (u1 - u0) * .47
        g.loft("footdk%d" % k, "black", [sec(u, w * .82, t, 497, 0, x) for u, t in ((.70, 482), (um, 485), (u1 - .03, 489))])
        g.loft("footda%d" % k, "white", [sec(u, w * q, t, 495, 0, x) for u, q, t in ((u0, .9, 480), (u0 + .012, 1, 479), (um - .014, 1, 482.5), (um - .004, .9, 484))]); g.loft("footdb%d" % k, "white", [sec(u, w * q, t, 495.5, 0, x) for u, q, t in ((um + .012, .9, 484), (um + .02, 1, 483), (u1 - .045, .98, 486), (u1 - .035, .9, 487))])
        g.loft("footdt%d" % k, "dark", [sec(u, w * q, t, 499, 0, x) for u, q, t in ((u1 - .028, .92, 486.5), (u1 - .012, .86, 488.5), (u1, .6, 492))]); g.loft("footdp%d" % k, "black", [sec(u, w * .9, 494.5, 500, 0, x) for u in (u0 + .01, u1 - .025)])
    for k, u in enumerate((.335, .37, .405)):
        t = 453.3 + (u - .30) * 50; g.loft("footslot%d" % k, "black", [[A(t + dt, a.fc + x, D(u + du)) for dt, du in ((-.8, 0), (.0, .016), (3, .016), (3, 0))] for x in (-W * .17, W * .17)])
    for k, sg in enumerate((-1, 1)): g.bar("footside%d" % k, "dark", A(474, a.fc + sg * W * .585, D(.07)), np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]), [(0, 1.6, 4., .6, 0, 0), (20, 1.6, 4., .6, 0, 0)]); g.bolt("footgb%d" % k, "gold", A(468, a.fc + sg * W * .60, D(.375)), A(0, sg, 0), 1.2, 2.6, 8)
    a.pin(g, "footpin", a.J, 21, 9.5, "dark", "gold", rc=7.5); [a.ear(g, "footear%d" % k, "white", A(456, 0, a.J[2] + 1), a.J, 14, 11.5, sg * 18.5, 2.2) for k, sg in enumerate((-1, 1))]
def armor(a, f, env, za, zb, zc, z1, o, tag="", back=True):
    S0 = 128; f.plate(tag + "ante", "white", env, za, zb, S0 + 14, S0 + 346, o, 3.2, 11, 1.4, [za + (zb - za) * u for u in (.25, .5, .75)]); f.plate(tag + "cuello", "white", env, zc, z1, S0 + 13, S0 + 347, o + 2., 3.6, 11, 1.4, [(zc + z1) / 2])
    for k, (q, m_) in enumerate(((S0 - 5, "gold"), (S0 + 5, "olive"))): f.tube("%scable%d" % (tag, k), m_, [env.P(t, q, o - 2) for t in np.linspace(za - 1, z1 + 1, 6)], 2., 5)
    m = (za + zb) / 2; h = (zb - za) * .30; f.plate(tag + "placa", "dark", env, m - h, m + h, -15, 15, o + 1., 1.8, 2, .6); f.plate(tag + "placab", "white", env, m - h + 3, m + h - 3, -10, 10, o + 1.7, 1.6, 2, .5)
    for j, q in enumerate((-26, 0, 26, 154 + 26, 206)): f.plate("%soro_c%d" % (tag, j), "gold", env, zc + 4.5, zc + 8.5, q - 7, q + 7, o + 2.6, 1.2, 1, .3)
def leg_cyber(a):
    f = a.c; foot_cyber(a)
    if a.lv == "Ankle":
        e = a.cuff("black", "white", "dark"); f.wrap("oro", "gold", e, ((397.4, .2), (397.7, 1.2), (399.6, 1.2), (400, .2))); f.cyl("cup", "black", A(0, *a.J[1:]), I3, 420, 430, 14, 10, 0); f.cyl("cupb", "dark", a.J, FA, -15, 15, 12, 10, 1)
        for k, q in enumerate((-60, 0, 60, 120, 180, 240)): f.plate("ran%d" % k, "black", e, 392.6, 395.4, q - 9, q + 9, 2.1, .8, 1, .2)
        return
    if a.lv == "":
        e, t0 = a.socket("black", "dark"); f.wrap("oro0", "gold", a.E, ((246.4, .3), (246.8, 2.4), (249.6, 2.4), (250, .3))); f.wrap("proxring", "dark", a.E, ((250, .4), (250.8, 3), (256, 3), (257, -3)), caps=(0, 1)); env = a.shin(256, 424, (1.0, 1.0, .98, .95, .92, .90, .90), (20, 22), (0, 1), 1.2); T0 = 259.
    else:
        p, x, y = a.tsocket("black", "dark", "dark", "gold"); h = a.h; e2 = a.taper(p - A(4, 0, 0), x * .95, y * .95, 214, a.K[1:], 26, 28, (1, .97, .94, .94, 1)); h.wrap("tnucleo", "black", e2, ((104, -4), (160, -4), (212, -4)), caps=(1, 1)); armor(a, h, e2, 111, 168, 171, 206, .4, "t")
        a.pin(h, "kpin", a.K, 27, 12, "dark", "gold", rc=9.5); [a.ear(h, "kear%d" % k, "dark", A(203, *a.K[1:]), a.K, 14, 14.5, sg * 24.5, 2.2) for k, sg in enumerate((-1, 1))]; f.cyl("khub", "black", a.K, FA, -21, 21, 17, 12, 1.5)
        cp = A(231, a.K[1], a.K[2] - 15); f.loft("rotula", "white", [[cp + A(t_ * s_, f_ * s_, -d) for t_, f_ in ((-22, -9), (-22, 9), (-9, 19), (9, 19), (22, 10), (22, -10), (9, -19), (-9, -19))] for d, s_ in ((-4, 1), (4, 1), (9, .82), (11, .55))]); f.loft("rotulab", "gold", [[cp + A(-4 + t_, f_, -d) for t_, f_ in ((0, -7), (0, 7), (4, 7), (4, -7))] for d in (10, 12)])
        env = a.shin(247, 424, (.84, .95, .97, .95, .92, .90, .90), (20, 22), (0, 1), 1.2); T0 = 250.; f.wrap("proxring", "dark", env, ((247, -4), (248, 1.6), (253, 1.6), (254, -3)), caps=(1, 1)); T0 = 256.
    f.wrap("nucleo", "black", env, ((T0 - 3, -4), (T0 + 50, -4), (T0 + 100, -4), (416, -3.6)), caps=(1, 1)); m = T0 + (408 - T0) * .62; armor(a, f, env, T0, m, m + 3, 407, .4)
    for k in range(2): t = 409.5 + k * 5; f.wrap("fuelle%d" % k, "black", env, ((t, -3), (t + 1.2, .4), (t + 3.6, .4), (t + 4.8, -3)), caps=(1, 1))
    f.wrap("oro1", "gold", env, ((419, -3), (419.4, .8), (422, .8), (422.6, -3)), caps=(1, 1)); f.cyl("cup", "black", A(0, *a.J[1:]), I3, 421, 431, 13.5, 10, 0); f.cyl("cupb", "dark", a.J, FA, -15, 15, 12, 10, 1)
LEGS = dict(pegLeg=leg_wood, mechLeg=leg_mech, medicalLeg=leg_med, cyberLeg=leg_cyber); UNDER = ("foot", "peg_", "yoke", "cup")
HEM = {"S": 121., "L": 232.}                                    # bajo pantalon corto: S = bajo a t 127-140 (shorts), L = a t 237-283 (bermudas del juego, de Tomb y de mods)
def trim(src, dst, t0, neck=True):
    """recorta la malla ya hecha por el plano t = t0 (se queda lo de abajo)"""
    m = json.load(open(src)); V, N, U, B = (m[k] for k in ("verts", "normals", "uvs", "bones")); o = {k: [] for k in ("verts", "normals", "uvs", "faces", "bones")}; y = .5 - t0 / 1000
    for f in m["faces"]:
        P = [(np.array(V[i]), np.array(N[i]), np.array(U[i]), B[i]) for i in f]; Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            da, db = y - a[0][1], y - b[0][1]
            if da >= 0: Q.append(a)
            if da * db < 0: w = da / (da - db); Q.append((*(a[i] + (b[i] - a[i]) * w for i in range(3)), a[3] if da >= 0 else b[3]))
        if len(Q) < 3: continue
        b0 = len(o["verts"])
        for q in Q: o["verts"].append([round(float(x), 5) for x in q[0]]); o["normals"].append([round(float(x), 4) for x in q[1]]); o["uvs"].append([round(float(x), 5) for x in q[2]]); o["bones"].append(q[3])
        o["faces"] += [[b0, b0 + i, b0 + i + 1] for i in range(1, len(Q) - 1)]
    if neck:
        q = np.array(o["verts"]); w = np.clip((q[:, 1] - (.5 - (t0 + 42) / 1000)) / .042, 0, 1); top = q[w > .5]; c = (top.max(0) + top.min(0)) / 2; k = 1 - (.34 if t0 > 200 else .20) * np.sqrt(w); q[:, 0] = c[0] + (q[:, 0] - c[0]) * k; q[:, 2] = c[2] + (q[:, 2] - c[2]) * k; o["verts"] = q.round(5).tolist()      # la boca se estrecha hacia arriba para no morder la tela al doblar la rodilla
    seen, mp, k = {}, [], {q: [] for q in ("verts", "normals", "uvs", "bones")}                    # vertices iguales, una sola vez
    for i in range(len(o["verts"])):
        t = (*o["verts"][i], *o["normals"][i], *o["uvs"][i]); mp.append(seen.setdefault(t, len(seen)))
        if mp[-1] == len(k["verts"]): [k[q].append(o[q][i]) for q in k]
    k["faces"] = [g for g in ([mp[i] for i in f] for f in o["faces"]) if len(set(g)) == 3]; o = k
    json.dump(o, open(dst, "w"))
KEEP = ("socket", "rim", "strap", "cuff", "rem", "prox", "pb", "oro0", "T", "t")
def slim(a, M, allow=-2.0, keep=KEEP):
    """espinilla, tobillo y pie algo mas delgados que los de verdad (allow): el calzado del juego va pintado sobre el cuerpo, asi la protesis cabe dentro de cualquier zapato o bota"""
    o, B = a.c.o, a.c.B; P = [p for p in M.parts if p["bone"] in (a.CA, a.FO) and (not p["name"].startswith(keep) or p["name"].startswith("torn")) and "wt" not in p and not (a.lv == "Ankle" and p["name"].startswith("oro"))]; T = []
    for p in P:
        L = (p["V"] - o) @ B.T; T += [L[[f[0], f[i], f[i + 1]]] for f in p["F"] for i in range(1, len(f) - 1)]
    low = sorted((float(t), np.array(z, float)) for t, z in a.src["low"].items()); body = lambda t: a.c.body(t) if t < 428 else min(low, key=lambda q: abs(q[0] - t))[1]
    T = np.array(T); ts = np.arange(259, 498, 3.); G = np.radians(np.arange(0, 360, 15)); K = np.ones((len(ts), len(G))); C = []
    def ray(q, h):                                                # radio del contorno real en la direccion h (la pantorrilla no es convexa)
        g = np.arctan2(q[:, 1], q[:, 0]); i = np.argsort(g); q, g = q[i], g[i]; j = np.searchsorted(g, h) % len(g); a0, a1 = q[j - 1], q[j]; u = np.stack([np.cos(h), np.sin(h)], 1); d = a1 - a0
        den = u[:, 0] * d[:, 1] - u[:, 1] * d[:, 0]; ok = np.abs(den) > 1e-6; return np.where(ok, (a0[:, 0] * d[:, 1] - a0[:, 1] * d[:, 0]) / np.where(ok, den, 1), np.linalg.norm(a0, axis=1))
    for n, t in enumerate(ts):
        z = T[:, :, 0] - t - .013; E = []
        for i in range(3): j = (i + 1) % 3; m = z[:, i] * z[:, j] < 0; u = (z[m, i] / (z[m, i] - z[m, j]))[:, None]; E.append((T[m, i] + (T[m, j] - T[m, i]) * u)[:, 1:])
        E = np.vstack(E); q = body(t); c = (q.max(0) + q.min(0)) / 2; C.append(c)
        if len(E) < 6: continue
        e = E - c; h = np.arctan2(e[:, 1], e[:, 0]); k = np.clip((ray(q - c, h) + allow) / np.maximum(np.linalg.norm(e, axis=1), 1e-6), .45, 1)
        for x, g in enumerate(G): w = np.abs((h - g + np.pi) % (2 * np.pi) - np.pi) < .4; K[n, x] = k[w].min() if w.any() else 1
    C = np.array(C); P1 = np.pad(K, ((2, 2), (0, 0)), "edge"); K = np.min([P1[i:i + len(K)] for i in range(5)], axis=0); K = np.minimum(np.minimum(np.roll(K, 1, 1), K), np.roll(K, -1, 1))
    P1 = np.pad(K, ((2, 2), (0, 0)), "edge"); K = sum(P1[i:i + len(K)] for i in range(5)) / 5; K = (np.roll(K, 1, 1) + 2 * K + np.roll(K, -1, 1)) / 4
    for p in P:
        L = (p["V"] - o) @ B.T; t = L[:, 0]; w = np.clip((t - 250) / 12, 0, 1); c = np.stack([np.interp(t, ts, C[:, i]) for i in (0, 1)], 1); e = L[:, 1:] - c; h = np.arctan2(e[:, 1], e[:, 0]) % (2 * np.pi) / np.radians(15); x0 = h.astype(int) % len(G); fr = h - h.astype(int)
        y = np.clip((t - ts[0]) / 3, 0, len(ts) - 1.001); y0 = y.astype(int); fy = y - y0; q = lambda a, b: K[a, b % len(G)]; k = (q(y0, x0) * (1 - fr) + q(y0, x0 + 1) * fr) * (1 - fy) + (q(y0 + 1, x0) * (1 - fr) + q(y0 + 1, x0 + 1) * fr) * fy
        L[:, 1:] = c + e * ((1 + (k - 1) * w) * (.86 if p["name"] == "nucleo" else 1))[:, None]; p["V"] = o + L @ B
    inside(a, P); return K
def surf(P, Q):
    """distancia con signo (positiva = fuera) y punto mas cercano de cada P a la superficie Q (triangulos con la normal hacia fuera)"""
    a, b, c = Q[:, 0], Q[:, 1], Q[:, 2]; ab, ac = b - a, c - a; n = np.cross(ab, ac); L = np.linalg.norm(n, axis=1); k = L > 1e-9; a, b, c, ab, ac, n = a[k], b[k], c[k], ab[k], ac[k], n[k] / L[k, None]; best = np.full(len(P), 1e9); D = np.zeros(len(P)); X = np.zeros_like(P); al = np.zeros(len(P))
    def seg(P, u, v): d = v - u; w = np.clip(((P[:, None] - u) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return u + w[..., None] * d
    ap = P[:, None] - a; h = (ap * n).sum(2); q = P[:, None] - h[..., None] * n; v = q - a; d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); d20, d21 = (v * ab).sum(2), (v * ac).sum(2); den = d00 * d11 - d01 * d01; y, z = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den; ins = (y >= 0) & (z >= 0) & (y + z <= 1)
    for C, ok in ((q, ins), (seg(P, a, b), None), (seg(P, b, c), None), (seg(P, c, a), None)):
        e = np.linalg.norm(P[:, None] - C, axis=2); e = e if ok is None else np.where(ok, e, 1e9); cs = np.abs(h) / np.maximum(e, 1e-9); m = e.min(1); j = np.where(e < m[:, None] + 1e-4, cs, -1).argmax(1); i = np.arange(len(P)); up = (m < best - 1e-4) | ((m < best + 1e-4) & (cs[i, j] > al)); best = np.where(up, np.minimum(m, best), best); al = np.where(up, cs[i, j], al); D = np.where(up, np.sign(h[i, j]) * m, D); X = np.where(up[:, None], C[i, j], X)
    return D, X
def inside(a, P, gap=1.5):
    """ultimo ajuste: ningun punto de las piezas adelgazadas queda fuera de la pierna de verdad (menos gap)"""
    Q = np.array(a.src["skin"], float); o, B = a.c.o, a.c.B
    g = Q.mean(1); g = g[:, 1:] - np.array([g[np.abs(g[:, 0] - t) < 40][:, 1:].mean(0) for t in g[:, 0]]); Q = Q if (np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])[:, 1:] * g).sum() > 0 else Q[:, ::-1]      # normales hacia fuera
    for _ in range(3):
        for p in P:
            L = (p["V"] - o) @ B.T; k = L[:, 0] > 262
            if not k.any(): continue
            d, x = surf(L[k], Q); m = d > -gap; q = L[k]; v = np.where((np.abs(d) > .2)[:, None], (x - q) * np.sign(d)[:, None], 0.); n = np.linalg.norm(v, axis=1); ok = m & (n > 0); q[ok] += v[ok] / n[ok, None] * (d[ok] + gap)[:, None]; q[:, 0] = np.minimum(q[:, 0], np.maximum(L[k][:, 0], 499)); L[k] = q; p["V"] = o + L @ B
ZONES = dict(shin=("cascara", "peg_pole", "ante", "cuello"), thigh=("tcascara", "tpalo", "tante", "tcuello"))
def zones(a, M):
    """UV cilindrica de las caras de afuera de las carcasas (muslo y espinilla), cada una en su sitio de la textura"""
    if "zones" not in ATLAS[M.atl] or a.lv == "Ankle": return
    for z, names in ZONES.items():
        fr = a.c if z == "shin" else a.h; t0, t1 = ZONE_T[z]; P = [p for p in M.parts if p["name"] in names]
        if not P: continue
        Q = np.vstack([(p["V"] - fr.o) @ fr.B.T for p in P]); T = np.arange(t0, t1 + 1, 4.); C = []
        for t in T: q = Q[np.abs(Q[:, 0] - t) <= max(26., np.abs(Q[:, 0] - t).min() + .1)][:, 1:]; C.append((q.max(0) + q.min(0)) / 2)
        C = np.array(C)
        for p in P:
            L = (p["V"] - fr.o) @ fr.B.T; m = p["V"].mean(0); vol = 0; S = []
            for f in p["F"] + p["cap"]:
                q = p["V"][f] - m
                for i in range(1, len(f) - 1): vol += q[0] @ np.cross(q[i], q[i + 1])
            for f in p["F"]:
                q = L[f]; c = np.stack([np.interp(q[:, 0], T, C[:, i]) for i in (0, 1)], 1); e = q[:, 1:] - c; n = sum(np.cross(p["V"][f[i]] - p["V"][f[0]], p["V"][f[i + 1]] - p["V"][f[0]]) for i in range(1, len(f) - 1)) * (1 if vol >= 0 else -1); n = un(fr.B @ n); r = un(A(0, *e.mean(0)))
                if n @ r < .35 or q[:, 0].min() < t0 - .5 or q[:, 0].max() > t1 + .5: S.append(None); continue
                u = np.array([fr.uang(np.degrees(np.arctan2(x, -y))) for x, y in e])
                if np.ptp(u) > .5: u = np.where(u < .5, 1., u) if (u > .5).sum() >= (u < .5).sum() else np.where(u > .5, 0., u)      # la costura, detras
                S.append(np.stack([u, np.clip((q[:, 0] - t0) / (t1 - t0), 0, 1)], 1))
            p["sock"], p["zone"] = S, z
def init(p): global SRC; SRC = json.load(open(p))
def job(j):
    """modelo completo + Under (bajo pantalon: sirve desde el largo hasta el pirata) + Hem (bajo pantalon corto)"""
    n, lv, sd, sex, out = j; F = lambda k: os.path.join(out, "%s%s%s_%s_%s.json" % (n, lv, k, sd, sex[0]))
    def make(thin): M = Model(n); a = Leg(dict(SRC["%s/%s" % (sex, sd)], id=sex + sd), lv, M); LEGS[n](a); zones(a, M); ks = slim(a, M, keep=KEEP[:-1] if n == "pegLeg" else KEEP) if thin else np.ones(1); return M, ks
    M, ks = make(n != "pegLeg"); r = M.build(F("")); full = F("")
    if n == "pegLeg" and lv != "Ankle": make(True)[0].build(F("Tmp")); full = F("Tmp")                                                           # el palo ancho no cabe en la pernera: bajo la tela va uno fino
    trim(full, F("Under"), 435. if lv == "Ankle" else 345., False)
    if full != F(""): os.remove(full)
    for h in {"Ankle": "", "": "L", "Thigh": "SL"}[lv]: trim(F(""), F("Hem" + h), HEM[h])
    return "%s%s_%s_%s" % (n, lv, sd, sex[0]), (*r, "k %.2f" % ks.min())
if __name__ == "__main__":
    if sys.argv[1] == "prep": prep(); sys.exit()
    out = sys.argv[1]; flt = sys.argv[2].split(",") if len(sys.argv) > 2 else [""]; os.makedirs(out, exist_ok=True); J = [(n, lv, s, x, out) for n in LEGS for lv in ("Ankle", "", "Thigh") for x in ("Male", "Female") for s in "RL"]; J = [j for j in J if any(q in "%s%s_%s_%s" % (j[0], j[1], j[2], j[3][0]) for q in flt)]
    with ProcessPoolExecutor(min(8, len(J)), initializer=init, initargs=(os.path.join(HERE, "out", "sect_legs%s.json" % TB),)) as ex:
        for nm, x in ex.map(job, J): print(nm, *x)
