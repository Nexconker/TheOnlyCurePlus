"""3.6.0: bases y cabezales de brazo en el estilo de la portada (caras planas, chapas, remaches), medidos sobre el cuerpo (fit.json).
Mismos nombres, montura, huesos y niveles que blender_build.py --modular, asi que nada mas del mod cambia.
Uso: python lowpoly_arms.py [out/fit.json] [out/lp/json] [filtro]   -> JSON por modelo; blender_to_x.py los pasa a .X"""
import sys, os, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowpoly_kit import *
CL, GAP = 1.8, 9.; MRS = dict(Male=16., Female=12.5)                                    # holgura sobre la piel, radio y sitio de la montura (como blender_build.py)
import saw_chain as SC
class Arm:
    def __init__(s, src, level, M, sex):
        s.mr = MRS[sex]; s.k = s.mr / 17.5
        rec = {"Upper": lambda t: 1., "": lambda t: min(1., max(0., (t - 45) / 30)), "Wrist": lambda t: 0., None: lambda t: 0.}[level]
        s.src, s.level, s.M = src, level, M; s.b = src["bones"]; s.f = Frame(M, src, s.b["forearm"], rec); s.tm = src["forearm_len"] * 1000 + GAP
        J = src["joints"]; s.P0, s.P1 = s.f.L(J["finger0"]), s.f.L(J["finger1"]); a = s.f.B @ np.array(J["finger1_axis"], float); s.a1 = un(a if a[1] > 0 else -a)
        hx = src["hand"]; g = lambda k: (hx[k][1] - hx[k][0]) / (REF["hand"][k][1] - REF["hand"][k][0]); s.wr = (20.2 * 1.06 * g("front") + .8, 14.4 * 1.02 * g("down") ** 1.5 + .8)   # media muneca de la mano
        if level == "Upper": u = src["upper"]; tc = u["t_cut"] * 1000; s.u = Frame(M, u, u["bone"], lambda t: min(1., max(0., (t - tc - 12) / 30))); s.uL, s.tc = u["len"] * 1000, tc
I3 = np.eye(3)
class Blend:                                                   # de un contorno a la seccion de la muneca de la mano, sin escalon
    def __init__(s, e, wr, t0, t1):
        s.e, s.w, s.t0, s.t1 = e, Box(*wr), t0, t1; s.va = getattr(e, "va", s.w.va); s.ts = [t for t in getattr(e, "ts", ()) if t < t1]
    def u(s, t): u = min(1., max(0., (t - s.t0) / (s.t1 - s.t0))); return u * u * (3 - 2 * u)
    def P(s, t, th, off=0.): u = s.u(t); return s.e.P(t, th, off) * (1 - u) + s.w.P(t, th, off) * u
    def ring(s, t, off=0.): u = s.u(t); A_, th = (s.e.ring(t, off), s.e.ang(t)) if hasattr(s.e, "ring") else ([s.e.P(t, q, off) for q in s.va], s.va); return [p * (1 - u) + s.w.P(t, q, off) * u for p, q in zip(A_, th)]
def lip(a, env, t0, mat, off=0.):                              # remate hacia la mano: acaba con la seccion de su muneca (lo unico que asoma bajo la manga)
    m = a.tm; a.f.wrap("mountflange", mat, env, ((t0, -2.2), (t0 + .8, off), (m - 3, off * .6), (m + 3, 0), (m + 4, -1.2)), caps=(1, 1)); a.f.M.parts[-1]["smooth"] = True
def flange(a, mat=None, bolt=None, n=12):                      # cortes de codo y brazo: la misma banda negra medio fina une antebrazo y mano
    m = a.tm; r0 = a.mr + 2; lip(a, Blend(Ell([(0, (0, 0), r0, r0), (400, (0, 0), r0, r0)]), a.wr, m - 13, m + 2), m - 15, "black", 1.4)
def bracelet(a, kind):
    """Corte de muneca: solo la mano y un brazalete medio fino, cenido a la piel, con el estilo de su brazo. Nace a ras y acaba con la seccion de la muneca de la
    mano. El centro queda libre: ahi van pegatinas y firmas."""
    f, m = a.f, a.tm; t0 = m - 31; e = Skin(f, (t0 - 1, t0 + 9, t0 + 19, t0 + 28), 1.); b = Blend(e, a.wr, m - 14, m + 2); a.M.smooth = kind == "med"; up = lambda t, q, o: (env := b.P(t, q, o), env - b.P(t, q, -9))
    def field(mat, t1=m - 6): f.wrap("brazalete", mat, b, [(t0, -.9), (t0 + 1.2, .3)] + [(t, .5) for t in (t0 + 9, t0 + 17)] + [(t1, .4), (t1 + 1, -1)], caps=(1, 1), sock=True)
    def rim(mat, ta, tb, o): f.wrap("canto", mat, b, ((ta, -.8), (ta + .6, o), (tb - .6, o), (tb, 0)))
    if kind == "wood":
        field("leather"); f.strap(b, t0 + 4, t0 + 9, 1.5, "black", "iron", 25); lip(a, b, m - 8, "leather", 1.1)
    elif kind == "scrap":
        field("leather"); rim("rust", t0 - .6, t0 + 7, 1.7); lip(a, b, m - 9, "iron", 1.2); f.hoop("abraz", "chrome", b, m - 6.6, m - 2.8, 2.1, 1.4, b=.4); f.plate("abrazb", "iron", b, m - 7.4, m - 2, 52, 74, 3.6, 2.4, 1, .6)
        for k, q in enumerate((-60, -20, 20, 70, 120, 170, 230)): p, n = up(t0 + 3.2, q, 1.6); f.bolt("tor%d" % k, "chrome" if k % 3 else "iron", p, n, .9, 1.4)
    elif kind == "mech":
        field("leather"); rim("steel", t0 - .6, t0 + 6.4, 1.6); lip(a, b, m - 9, "iron", 1.4)
        for k in range(8): p, n = up(m - 5, 22.5 + 45 * k, 1.2); f.bolt("rem%d" % k, "brass", p, n, 1., 1.6)
    elif kind == "med":
        field("poly"); rim("rubber", t0 - .6, t0 + 4, .9); lip(a, b, m - 6, "poly", .5)
    else:
        field("black"); rim("white", t0 - .6, t0 + 7, 1.7); f.wrap("oro", "gold", b, ((t0 + 7, .2), (t0 + 7.3, 1.1), (t0 + 8.9, 1.1), (t0 + 9.2, .2))); lip(a, b, m - 9, "dark", 1.1)
        for k, q in enumerate((-60, 0, 60, 120, 180, 240)): f.plate("ran%d" % k, "black", b, t0 + 1.8, t0 + 4.4, q - 9, q + 9, 2.0, .8, 1, .2)
def sock(a, leather, rim, rim2=None):
    """Encaje sobre la piel. Devuelve (contorno, t donde acaba). La franja 0 del atlas es la del encaje: ahi van pegatinas y firmas."""
    f = a.f
    if False:
        e = Skin(f, (64, 78, 92, 106, 120, 131, 143), lambda t: CL + (1.2 if t > 114 else 0)); f.wrap("cuff", leather, e, [(t, 0) for t in (68, 78, 92, 106, 120, 131, 142)], caps=(1, 1), sock=True)
        f.wrap("rim", rim, e, ((65, .2), (65.6, 2.6), (72, 2.6), (73, 0)), caps=(1, 0)); return e, 142.
    e = Skin(f, (-20, -8, 6, 20, 34, 48), lambda t: CL + (1.2 if t < 4 else 0)); f.wrap("socket", leather, e, [(t, 0) for t in (-15, -6, 6, 20, 34, 46)], caps=(1, 1), sock=True)
    f.wrap("rim", rim, e, ((-19, .2), (-18.2, 3.2), (-9, 3.2), (-8, 0)), caps=(1, 0)); return e, 46.
def frame_env(a, e, t0, k0=0., k1=1.5, bulge=0.):              # del encaje a la montura
    c, x, y = e.ell(t0); L = a.tm - 6 - t0; g = lambda u: (t0 + u * L, c * (1 - u), x + k0 + (a.mr + k1 - x - k0) * u + bulge * np.sin(np.pi * u), y + k0 + (a.mr + k1 - y - k0) * u + bulge * np.sin(np.pi * u)); return Ell([g(u) for u in (0, .25, .5, .75, 1)]), (lambda u: t0 + u * L)
def elbow_start(a, mats):                                      # nivel brazo: el antebrazo nace en la bisagra
    f = a.f; e = Skin(f, (8, 30, 60, 90, 120), -4.); c, x, y = e.ell(16); f.wrap("ecuff", mats[0], e, ((9, -3), (10.5, .8), (17, .8), (18.5, -2)), caps=(1, 1)); h = a.half - 5.
    for k, sg in enumerate((-1, 1)): f.loft("fork%d" % k, mats[1], [[A(t, w * x_, sg * h + y_) for x_, y_ in ((-1, -2), (1, -2), (1, 2), (-1, 2))] for t, w in ((-8, 5), (-3, 9), (12, 11), (20, 9))])
    return e, 14.
def upper(a, sk, rim, shell, hoop, pin, cap, strap=None, shell2=None):
    u, L, tc = a.u, a.uL, a.tc; t0 = max(12., tc - 35); e = Skin(u, (t0 - 5, t0 + 10, tc, tc + 14, tc + 30, L - 14), lambda t: CL if t < tc + 8 else -3.5 if t > tc + 20 else CL - 6 * (t - tc - 8) / 12)
    u.wrap("usocket", sk, e, [(t, 0) for t in (t0, t0 + 10, tc, tc + 12)], caps=(1, 1), sock=True); u.wrap("urim", rim, e, ((t0 - 4, .2), (t0 - 3.2, 3), (t0 + 5, 3), (t0 + 6, 0)), caps=(1, 0))
    s0, s1 = tc + 12, L - 16; sm = s0 + (s1 - s0) * .55; u.wrap("ushell", shell, e, ((s0, 0), (s0 + 1, 1.2), (sm, 1.2), (sm + 1, -.4), (sm + 2.6, -.4), (sm + 3.6, 1), (s1 - 1, 1), (s1, -.6)), caps=(1, 1)); u.hoop("uhoop", hoop, e, s0 - 3, s0 + 4, 2.4)
    if strap: u.strap(e, tc - 9, tc - 2, 1.4, strap, cap)
    for k in range(6): p = e.P(s0 + .5, 30 + 60 * k, 2); u.bolt("ub%d" % k, cap, p, p - e.P(s0 + .5, 30 + 60 * k, -9), 1.4, 1.8)
    c, x, y = e.ell(L - 16); a.half = y + 1.5; H = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); o = A(L, 0, 0); u.cyl("upin", pin, o, H, -a.half, a.half, 9, 8, 0)
    for k, sg in enumerate((-1, 1)):
        u.loft("cheek%d" % k, hoop, [[A(t, w * x_, sg * a.half + y_) for x_, y_ in ((-1, -2.2), (1, -2.2), (1, 2.2), (-1, 2.2))] for t, w in ((L - 30, 8), (L - 8, 11), (L + 3, 10.5), (L + 10, 6))]); u.cyl("ucap%d" % k, cap, o, H, *sorted((sg * (a.half + 1.5), sg * (a.half + 5))), 7.5, 8, 1)
# ================================================================ bases
def base_mech(a):
    f, W = a.f, a.level == "Wrist"
    if a.level == "Upper": upper(a, "leather", "iron", "steel", "iron", "iron", "brass", "black"); e, t0 = elbow_start(a, ("iron", "steel"))
    else: e, t0 = sock(a, "leather", "iron")
    ts = lambda t, r: A(t, 0, 0)
    if W:
        AN = (30, 90, 150, 210, 270, 330)
        for i, q in enumerate(AN):
            f.strip("bar%d" % i, "steel", e, [(q, t, .2) for t in (75, 96, 118, 138)], 3.6, 2.4)
            for t, m_ in ((79, "brass"), (134, "iron")): p = e.P(t, q, 2.2); f.bolt("rv%d%d" % (i, t), m_, p, p - e.P(t, q, -9), 1.5, 1.9)
        f.wrap("aro0", "iron", e, ((88, 0), (88.6, 4), (94.4, 4), (95, 0))); f.wrap("aro1", "iron", e, ((120, 0), (120.6, 4), (126.4, 4), (127, 0))); f.wrap("collar", "steel", e, ((136, .4), (136.8, 2.6), (142, 2.6), (143, -3)), caps=(0, 1))
        pist = ((58, 80, 132, 6.), (302, 80, 132, 6.)); pe = e; f.strap(e, 104, 111, 1.4, "black", "brass", 0)
    else:
        env, z = frame_env(a, e, t0); up = a.level == "Upper"; f.hoop("proxring", "steel", e, t0 - 7, t0 + 4, 2.6, 3.4)
        for k in range(6): p = e.P(t0 - 1.5, 60 * k, 2.4); f.bolt("pb%d" % k, "brass", p, p - e.P(t0 - 1.5, 60 * k, -9), 1.6, 2.1)
        for i, q in enumerate((32, 90, 148, 212, 270, 328)):
            f.strip("bar%d" % i, "steel", env, [(q, t0 - 5, 2.4), (q, z(.07), 1.6), (q, z(.5), -.6), (q, z(.93), 0), (q, z(1.), 0)], 3.9, 2.8)
            for u_, m_ in ((.13, "iron"), (.90, "brass")): p = env.P(z(u_), q, 2.2); f.bolt("rv%d%d" % (i, u_ * 100), m_, p, p - env.P(z(u_), q, -9), 1.7, 1.9)
        for k, u_ in enumerate((.24, .50, .76) if up else (.36, .72)): f.hoop("aro%d" % k, "iron", env, z(u_) - 3, z(u_) + 3, .6, 2.6)
        f.cyl("eje", "iron", A(0, *(env.P(z(.3), 0)[1:] + env.P(z(.3), 180)[1:]) / 2) * A(0, .5, .5), I3, t0 - 2, a.tm - 4, 5.5, 6, 0, (0, 0))
        n = 7 if not up else 9; g = [z(.16) + (z(.66) - z(.16)) * k / (2 * n) for k in range(2 * n + 1)]; f.loft("muelle", "steel", [ngon(A(0, 0, 0), I3, t, 9.8 if k % 2 else 7.2, 8) for k, t in enumerate(g)], (0, 0))
        f.cyl("tope0", "brass", A(0, 0, 0), I3, z(.10), z(.16), 10.5, 8, 0); f.cyl("tope1", "brass", A(0, 0, 0), I3, z(.66), z(.71), 10.5, 8, 0)
        for k, (q0, q1, m_, r_) in enumerate(((-16, 10, "hose", 2.3), (12, -12, "black", 2.0), (176, 190, "hose", 2.1), (62, 70, "black", 2.0))): f.tube("mang%d" % k, m_, [env.P(z(u_), q0 + (q1 - q0) * u_ + w_, -7.5) for u_, w_ in ((-.02, 0), (.3, 5 * (-1) ** k), (.65, -4 * (-1) ** k), (1.02, 0))], r_, 5)
        f.wrap("cuello", "iron", Ell([(0, (0, 0), a.mr + 1, a.mr + 1), (200, (0, 0), a.mr + 1, a.mr + 1)]), ((a.tm - 16, -1), (a.tm - 15, .6), (a.tm - 7, .6), (a.tm - 6, -1)), caps=(1, 1)); pist = ((60, z(.05), z(.95), 6.2), (300, z(.05), z(.95), 6.2)); pe = env
    for k, (q, ta, tb, o_) in enumerate(pist):                  # piston: vastago cromado, camisa y horquillas
        p, r = pe.P(ta, q, o_), pe.P(tb, q, o_); v = lambda u_: p + (r - p) * u_; f.tube("vast%d" % k, "chrome", [v(.40), v(1)], 1.9, 6); f.tube("cam%d" % k, "iron", [v(0), v(.03), v(.50), v(.53)], [2.8, 3.7, 3.7, 2.8], 8, (1, 1)); tt = A(0, np.cos(np.radians(q)), np.sin(np.radians(q)))
        f.tube("anillo%d" % k, "brass", [v(.46), v(.53)], 4.1, 8, (1, 1))
        for j, u_ in enumerate((-.01, 1.)): c = v(u_) - (pe.P(ta, q, 1) - pe.P(ta, q, 0)) * 1.4; f.cyl("oreja%d%d" % (k, j), "steel", c, np.array([tt, A(1, 0, 0), np.cross(tt, A(1, 0, 0))]), -3.4, 3.4, 3.9, 6, 0)
    flange(a, "steel", "brass")
def base_cyber(a):
    f, W = a.f, a.level == "Wrist"
    if a.level == "Upper": upper(a, "black", "dark", "white", "dark", "black", "gold"); e, t0 = elbow_start(a, ("dark", "white"))
    else: e, t0 = sock(a, "black", "dark")
    if W: env, za, zb, zc, o = e, 76., 110., 113., 4.4; z1 = 132.
    else: g_ = a.mr / 16; env, z = frame_env(a, e, t0, .8 * g_, 5. * g_, 4.2 * g_)      # algo mas grueso (pedido 26-dic)
    if not W: za, zb, zc, z1, o = t0 + 3, z(.56), z(.59), z(.80), 0
    if not W: f.wrap("oro0", "gold", e, ((t0 - 4.4, .3), (t0 - 4, 2.4), (t0 - 1.4, 2.4), (t0 - 1, .3))); f.wrap("proxring", "dark", e, ((t0 - 1, .4), (t0 - .2, 3), (t0 + 2.2, 3), (t0 + 3, -2)), caps=(0, 1)); f.wrap("nucleo", "black", env, ((t0, -4), (z(.5), -4), (z(.82), -3.5)), caps=(1, 1))
    S0 = 38                                                    # abertura con cables hacia el pulgar-dorso, como en la portada
    f.plate("ante", "white", env, za, zb, S0 + 16, S0 + 344, o, 3, 11, 1.4, [(za + zb) / 2]); f.plate("cuello", "white", env, zc, z1, S0 + 15, S0 + 345, o + 2.2, 3.4, 11, 1.4)
    for k, (q, m_) in enumerate(((S0 - 6, "gold"), (S0 + 6, "olive"))): f.tube("cable%d" % k, m_, [env.P(t, q, o - 2.2) for t in (za - 1, (za + zb) / 2, zb, z1 + 1)], 1.7, 5)
    m = (za + zb) / 2; h = (zb - za) * .30
    f.plate("placa", "dark", env, m - h, m + h, -20, 4, o + .9, 1.6, 1, .6); f.plate("placab", "white", env, m - h + 2.4, m + h - 2.4, -15.5, -.5, o + 1.5, 1.4, 1, .5)
    for k, q in enumerate((-46, 96, 128, 232)): f.plate("raya%d" % k, "black", env, m - h * .9, m + h * .9, q - 3, q + 3, o + .35, 1, 1, .2)
    for k, t in enumerate((zc + 4.2, z1 - 8.0)):
        for j, q in enumerate((-20, -2, 176, 194)): f.plate("oro_c%d%d" % (k, j), "gold", env, t, t + 3.4, q - 6.6, q + 6.6, o + 2.8, 1.2, 1, .3)
    R = Ell([(0, (0, 0), a.mr + .5, a.mr + .5), (300, (0, 0), a.mr + .5, a.mr + .5)])
    if W: f.wrap("oro1", "gold", e, ((133, 0), (133.4, 3.4), (136, 3.4), (136.4, 0))); f.wrap("fin", "dark", e, ((136.4, .4), (137, 2.8), (142, 2.8), (143, -4)), caps=(0, 1))
    else:
        q0, q1 = z1 + 1.2, a.tm - 9; n = 3; S = []
        for k in range(n): x = q0 + (q1 - q0) * k / n; w = (q1 - q0) / n; S += [(x, -2.4), (x + w * .28, .8), (x + w * .72, .8)]
        f.wrap("fuelle", "black", R, S + [(q1, -2.4)], caps=(1, 1)); f.wrap("oro1", "gold", R, ((a.tm - 9.4, -1), (a.tm - 9, 1.2), (a.tm - 6.6, 1.2), (a.tm - 6.2, -1)), caps=(1, 1))
    flange(a, "dark", "gold")
def base_med(a):
    """Protesis de plastico moldeado, lisa y con la forma de un antebrazo de verdad: encaje ventilado, costura de molde, velcro y anillo de muneca."""
    f, W = a.f, a.level == "Wrist"; a.M.smooth = True
    if a.level == "Upper": upper(a, "poly", "rubber", "poly", "grey", "steel", "steel"); e, t0 = elbow_start(a, ("grey", "steel"))
    else: e, t0 = sock(a, "poly", "rubber")
    if a.level != "Upper": f.strap(e, *((84, 93) if W else (-5, 4)), 1.5, "grey", "steel", 25)
    if W: f.wrap("fin", "poly", e, ((130, .2), (131, 1.8), (139, 1.6), (142.5, -1), (143.5, -5)), caps=(0, 1))
    else:
        c, x, y = e.ell(t0); L = a.tm - 6 - t0; up = a.level == "Upper"; q = [(0, 1.0), (.18, 1.03 if up else 1.0), (.36, .97), (.55, .84), (.72, .70), (.86, .615), (1., .60)]; k1 = (a.mr + 1.2) / .60
        env = Ell([(t0 + u * L, c * (1 - u) ** 1.4, (x + .8) * k * (1 - u) + k1 * k * u, (y + .8) * k * (1 - u) + k1 * k * u) for u, k in q]); z = lambda u: t0 + u * L
        f.wrap("cascara", "poly", env, ((t0 - 2, -1.5), (t0 - 1, .9)) + tuple((z(u), .4) for u in (.09, .18, .36, .55, .72, .86)) + ((z(.955), .4), (z(.97), -.8)), 16, caps=(1, 1))
        for k, th in enumerate((90, 270)): f.strip("costura%d" % k, "poly", env, [(th, z(u), .1) for u in (.03, .18, .36, .55, .72, .86, .94)], .9, .75)      # rebaba del molde
        for k, u in enumerate((.12, .80)): p = env.P(z(u), 62, .3); f.bolt("torn%d" % k, "steel", p, p - env.P(z(u), 62, -9), .9, 2.1, 8)
    R = Ell([(0, (0, 0), a.mr + .5, a.mr + .5), (300, (0, 0), a.mr + .5, a.mr + .5)]); flange(a, "steel", "grey", 16)
def base_scrap(a):
    f, W = a.f, a.level == "Wrist"
    if a.level == "Upper": upper(a, "leather", "iron", "steelb", "rust", "iron", "brass", "black"); e, t0 = elbow_start(a, ("rust", "steel"))
    else: e, t0 = sock(a, "leather", "rust")
    if W: env, za, zb, o = e, 78., 136., .3; f.strap(e, 74, 80, 1.6, "black", "brass", 25)
    else: env, z = frame_env(a, e, t0, .5, 2.0, .8); za, zb, o = t0 - 3, z(.88), .4; f.wrap("nucleo", "iron", env, ((t0 - 4, -2), (z(.5), -2.6), (z(.92), -2.4)), caps=(1, 1)); f.strap(e, 22, 29, 1.6, "black", "brass", 25) if a.level == "" else None
    L = zb - za; Q = [(-34, 26, 0, .86, "steel", 1.2), (22, 84, .10, 1, "rust", .4), (80, 150, 0, .92, "steelb", 1.3), (146, 214, .06, 1, "steel", .3), (208, 268, 0, .80, "rust", 1.1), (262, 330, .05, 1, "steelb", .5)]
    for k, (q0, q1, u0, u1, m_, oo) in enumerate(Q):
        t_, T_ = za + L * u0, za + L * u1; f.plate("chapa%d" % k, m_, env, t_, T_, q0, q1, o + oo + 1.6, 2, 3, .8, [(t_ + T_) / 2])
        for j, (t, q) in enumerate(((t_ + 4, q0 + 11), (t_ + 4, q1 - 11), (T_ - 4, q0 + 12), (T_ - 4, q1 - 12))):
            if (k + j) % 5 == 3: continue
            p = env.P(t, q, o + oo + 1.5); f.bolt("tor%d%d" % (k, j), "iron" if m_ != "rust" else "chrome", p, p - env.P(t, q, -12), 1.5, 1.9)
    f.plate("parche", "steel", env, za + L * .34, za + L * .60, -26, 12, o + 4.2, 1.8, 2, .7)
    for j, (u_, q) in enumerate(((.385, -20), (.385, 6), (.555, -20), (.555, 6))): p = env.P(za + L * u_, q, o + 4.1); f.bolt("tp%d" % j, "chrome", p, p - env.P(za + L * u_, q, -12), 1.4, 1.8)
    for k, u_ in enumerate((.18, .74)):                          # abrazaderas de manguera
        t = za + L * u_; f.hoop("abraz%d" % k, "chrome", env, t - 2.4, t + 2.4, o + 4.0, 1.6, 12, 0, .4); f.plate("abrazb%d" % k, "iron", env, t - 3.4, t + 3.4, 38, 62, o + 6.6, 3.2, 1, .7); p = env.P(t, 63, o + 5.); f.bolt("abrazt%d" % k, "brass", p, env.P(t, 75, o + 5.) - p, 3, 2.1)
    if W: f.wrap("fin", "iron", e, ((136, .4), (136.6, 2.4), (142, 2.4), (143, -4)), caps=(0, 1))
    else: f.wrap("cinta", "tape", env, ((z(.86), 0), (z(.87), 2.6), (z(.955), 1.8), (z(.965), 0)), caps=(1, 1)); f.wrap("cinta2", "tape", env, ((z(.90), 0), (z(.905), 3.4), (z(.94), 3.2), (z(.945), 0)), ph=15); f.wrap("fin", "iron", env, ((z(.96), -1), (z(1.), -1.5)), caps=(1, 1))
    flange(a, "iron", "steel")
def base_wood(a):
    """Rudimentario a proposito: cuero, dos correas, un palo tallado a hachazos y una vuelta de cuerda."""
    f, W = a.f, a.level == "Wrist"
    if a.level == "Upper": upper(a, "leather", "leather", "wooda", "leather", "iron", "iron", "black"); e, t0 = elbow_start(a, ("leather", "woodb"))
    else: e, t0 = sock(a, "leather", "leather"); [f.strap(e, t, t + 7, 1.6, "black", "iron", 25) for t in ((80, 124) if W else (-2, 31))]
    if W: f.wrap("tope", "woodb", e, ((134, 0), (134.8, 2.4), (141.5, 2), (143, -4)), caps=(0, 1))
    else:
        c, x, y = e.ell(t0); L = a.tm - 6 - t0; rs = lambda u: x * .92 + (a.mr + 1.5 - x * .92) * u; j = [(0, 0, 1), (.10, .3, 1.03), (.42, -.5, .99), (.70, .6, .97), (.86, 0, .92), (1., 0, .93)]; TH = [36 * k + 8 * np.sin(k * 2.4) for k in range(10)]
        f.wrap("remate", "leather", e, ((t0 - 1, .2), (t0, 1.6), (t0 + 3, 1.4), (t0 + 4, -5)), caps=(0, 1)); R = []
        for i, (u, d_, s_) in enumerate(j): R.append([A(t0 - 1 + u * L, c[0] * (1 - u) + np.sin(np.radians(q)) * (rs(u) * s_ + 1.1 * np.sin(k * 5 + i * 2.1)), c[1] * (1 - u) - np.cos(np.radians(q)) * (rs(u) * y / x * s_ * (1 - u) + rs(u) * s_ * u + 1.1 * np.cos(k * 3 + i * 1.7))) for k, q in enumerate(TH)])
        f.loft("palo", "wooda", R); env = Ell([(t0 + u * L, c * (1 - u), rs(u) * s_, rs(u) * s_ * (y / x * (1 - u) + u)) for u, d_, s_ in j]); z = lambda u: t0 + u * L
        for k in range(4): f.hoop("cuerda%d" % k, "rope", env, z(.80) + k * 3.3, z(.80) + k * 3.3 + 3.4, (2.6, 3.0, 2.5, 2.9)[k], 3.4, 10, k * 14, .9)
        for k, (u, q) in enumerate(((.10, -14), (.10, 100), (.10, 220))): p = env.P(z(u), q, .2); f.bolt("clavo%d" % k, "iron", p, p - env.P(z(u), q, -9), 1.3, 1.9)
    flange(a, "leather", "iron", 10)
# ================================================================ manos: se cierran al agarrar (dedos en Finger1 sobre su bisagra, pulgar en Finger0)
STY = dict(mech=dict(core="iron", shell="steel", tip="iron", nail="steel", hinge="iron", pin="brass", ball="black", cuff="iron", cap="steel"),
           cyber=dict(core="black", shell="white", tip="black", nail="white", hinge="dark", pin="gold", ball="black", cuff="dark", cap="gold"),
           med=dict(core="poly", shell="poly", tip="poly", nail=None, hinge="poly", pin=None, ball="grey", cuff="poly", cap="steel"))
def digit(f, tag, J, w, h, st, bone, hb, dors, first_hinge):
    n = len(J) - 1; Fs = []
    for i in range(n): t = un(J[i + 1] - J[i]); v = un(dors - t * (dors @ t)); Fs.append(np.array([t, np.cross(v, t), v]))
    for i in range(n):
        L = np.linalg.norm(J[i + 1] - J[i]); F, o = Fs[i], J[i]; a, b = w * (1 - .06 * i), w * (1 - .06 * (i + 1)); p, q = h * (1 - .06 * i), h * (1 - .06 * (i + 1)); last = i == n - 1; s0 = 3.6
        if not last:
            f.bar(tag + "c%d" % i, st["core"], o, F, [(0, a * .72, p * .70, a * .2, 0, 0), (L, b * .72, q * .70, b * .2, 0, 0)], (0, 0), bone)
            f.bar(tag + "s%d" % i, st["shell"], o, F, [(s0, a * .82, p * .80, a * .3, 0, 0), (s0 + 1.4, a, p, a * .38, 0, 0), (L - 4.4, b * .98, q * .98, b * .38, 0, 0), (L - 3, b * .82, q * .80, b * .3, 0, 0)], (1, 1), bone)
            if st["pin"] == "brass" and i == 0: f.bolt(tag + "r%d" % i, "iron", o + F.T @ A((s0 + L - 3) / 2, 0, p * .98), F[2], 1.2, a * .3, 6, bone)
            if st["pin"] == "gold" and i == 0: f.bar(tag + "l%d" % i, "dark", o, F, [(s0 + 3, a * .32, .5, .2, 0, p * .98), (L - 6, a * .32, .5, .2, 0, q * .98)], (1, 1), bone)
        else:
            f.bar(tag + "t", st["tip"], o, F, [(2.6, a * .84, p * .82, a * .3, 0, 0), (4.0, a * .97, p * .95, a * .38, 0, 0), (L - 2, b * .92, q * .86, b * .4, 0, 0), (L + b * .4, b * .56, q * .46, b * .22, 0, -q * .12)], (1, 1), bone)
            if st["nail"]: f.bar(tag + "n", st["nail"], o, F, [(4.0, a * .74, p * .26, a * .14, 0, p * .84), (L - 2.4, b * .74, q * .28, b * .14, 0, q * .76), (L + b * .1, b * .5, q * .18, b * .1, 0, q * .58)], (1, 1), bone)
        if i > 0 or first_hinge:
            G1 = un(Fs[i][1]); H = np.array([G1, Fs[i][0], np.cross(G1, Fs[i][0])]); f.cyl(tag + "h%d" % i, st["hinge"], J[i], H, -a * .86, a * .86, p * .92, 8, 0, (1, 1), bone)
            if st["pin"]: f.cyl(tag + "p%d" % i, st["pin"], J[i], H, -a * 1.04, a * 1.04, p * .44, 6, 0, (1, 1), bone)
def rod_digit(f, tag, J, w, h, st, bone, hb, dors, first_hinge):   # dedo mecanico: barra fina, casquillo, bisagra ancha con eje de laton y tendon por el dorso
    n = len(J) - 1; T_ = []
    for i in range(n):
        t = un(J[i + 1] - J[i]); v = un(dors - t * (dors @ t)); L = np.linalg.norm(J[i + 1] - J[i]); q = 1 - .07 * i; F = np.array([t, np.cross(v, t), v]); last = i == n - 1
        if last: f.bar(tag + "t", "steel", J[i], F, [(1.5, w * .60, h * .56, w * .2, 0, 0), (4.4, w * .86, h * .80, w * .32, 0, 0), (L - 2, w * .80, h * .72, w * .32, 0, 0), (L + w * .45, w * .46, h * .38, w * .18, 0, -h * .1)], (1, 1), bone)
        else:
            f.tube(tag + "b%d" % i, "steel", [J[i], J[i + 1]], w * .50 * q, 6, (0, 0), bone); f.tube(tag + "a%d" % i, "brass" if i == 0 else "iron", [J[i] + t * L * .42, J[i] + t * L * .62], w * .70 * q, 6, (1, 1), bone)
            for k, sg in enumerate((-1, 1)): f.bar(tag + "o%d%d" % (i, k), "iron", J[i + 1], F, [(-L * .34, w * .13, h * .42 * q, .2, sg * w * .72 * q, 0), (h * .30, w * .13, h * .58 * q, .2, sg * w * .72 * q, 0)], (1, 1), bone)
        if i > 0 or first_hinge:
            G1 = un(F[1]); f.cyl(tag + "h%d" % i, "steel", J[i], np.array([G1, t, np.cross(G1, t)]), -w * .58 * q, w * .58 * q, h * .70 * q, 8, 0, (1, 1), bone); f.cyl(tag + "p%d" % i, "brass", J[i], np.array([G1, t, np.cross(G1, t)]), -w * 1.0 * q, w * 1.0 * q, h * .30 * q, 6, 0, (1, 1), bone)
        T_.append(J[i] + t * L * (.10 if i == 0 else 0) + v * h * .82 * q); T_.append(J[i] + t * L * .5 + v * h * .74 * q)
    f.tube(tag + "x", "black", T_, 1.2, 4, (1, 1), bone)
def blob(f, name, S, k, lo, hi, bone, edge, tol, cut=None):    # solido liso: union suave de conos redondeados S = (p, q, rp, rq); cut = plano t minimo
    from manifold3d import Manifold
    S = [(np.array(p, float), np.array(q, float) - p, rp, rq - rp) for p, q, rp, rq in S]; Pp = np.array([x[0] for x in S]); D = np.array([x[1] for x in S]); L2 = np.maximum((D * D).sum(1), 1e-6); Rp = np.array([x[2] for x in S]); Rd = np.array([x[3] for x in S])
    def sdf(x, y, z):
        w = A(x, y, z) - Pp; h = np.clip((w * D).sum(1) / L2, 0, 1); d = np.sqrt(((w - D * h[:, None]) ** 2).sum(1)) - Rp - Rd * h; m = d.min(); v = m - k * np.log(np.exp(-(d - m) / k).sum()); return -v if cut is None else min(-v, x - cut)
    m = Manifold.level_set(sdf, (*lo, *hi), edge, 0.).simplify(tol).to_mesh(); f.add(name, "poly", np.array(m.vert_properties)[:, :3], np.array(m.tri_verts).tolist(), bone)
def print_digit(f, tag, J, r, bone, dors, hinge0):             # dedo impreso en 3D: dos segmentos lisos, bisagra de goma con pasador blanco y punta de goma
    P2 = [J[0], J[1], J[-1]] if len(J) > 3 else list(J); up_ = lambda t: un(dors - t * (dors @ t)); n = len(P2) - 1
    for i in range(n):
        t = un(P2[i + 1] - P2[i]); v = up_(t); L = np.linalg.norm(P2[i + 1] - P2[i]); a_, b_ = (r * (1 - .06 * i), r * (.98 - .07 * i)); last = i == n - 1; side = np.cross(v, t); at = lambda u: P2[i] + t * u
        S = [(3.2, .62), (4.4, .88), (6.6, 1.), (L * .55, 1.), (L - 4.6, .95), (L - 2.8, .66)] if not last else [(3.2, .62), (4.4, .88), (6.6, 1.), (L * .56, .94)]
        f.tube(tag + "s%d" % i, "poly", [at(u) for u, _ in S], [(b_ * k, a_ * k) for _, k in S], 8, (1, 1), bone, side)
        if last: f.tube(tag + "t", "rubber", [at(u) for u in (L * .55, L * .60, L * .82, L * .98, L + r * .25)], [(b_ * k, a_ * k) for k in (.70, .97, .90, .66, .30)], 8, (1, 1), bone, side)
        if i > 0 or hinge0: G = np.array([side, t, np.cross(side, t)]); f.cyl(tag + "h%d" % i, "rubber", P2[i], G, -a_ * .74, a_ * .74, b_ * .74, 8, .6, (1, 1), bone); f.cyl(tag + "p%d" % i, "nail", P2[i], G, -a_ * .92, a_ * .92, b_ * .34, 6, 0, (1, 1), bone)
def printed(a, q, H, K, J_, T, hw, ht, kt):                    # mano medica de plastico: carcasa lisa de una pieza, tensores blancos por el dorso y dedos de dos segmentos
    f = a.f; hb, f0, f1 = a.b["hand"], a.b["finger0"], a.b["finger1"]; S = []; r1 = 7.7 * (hw + ht) / 2; up = A(0, 0, -1.)
    for i, (kn, x) in enumerate(zip(K, (-10.5, -3.6, 3.6, 10.5))): w = A(q[0] - 3, x * 1.06 * hw, 0); m = (w + kn) / 2 + A(0, 0, -1.); S += [(w, m, a.wr[1] - 5., 7.6 * ht ** 1.1), (m, kn - A(8, 0, 0), 7.6 * ht ** 1.1, r1 * .62)]
    S.append((A(q[0] + 12, 9 * hw, 3 * ht), T[0] - un(T[1] - T[0]) * 3, 6.5 * kt, 6. * kt)); blob(f, "palm", S, 4., np.array([q[0] - 7, -50, -40]), np.array([K[2][0] + 14, 50, 60]), hb, 6.2, .7, q[0] - 4)
    c = H(0, -10.6, .36); f.bar("tensor", "nail", c, np.array([A(1, 0, 0), A(0, 1, 0), up]), [(-7, 9.5 * hw, 2.6, 1.4, 0, 0), (-5.6, 11 * hw, 3.6, 1.8, 0, 0), (6, 12 * hw, 3.4, 1.8, 0, 0), (7.4, 10.5 * hw, 2.4, 1.4, 0, 0)], (1, 1), hb)
    for i, J in enumerate(J_):
        k = K[i]; x = (-7.5, -2.5, 2.5, 7.5)[i] * hw; t = un(J[1] - J[0]); f.tube("cordon%d" % i, "nail", [c + A(4, x, -1.2), c * .5 + (k + up * r1 * .9) * .5 + A(0, x * .4, -.6), k + up * r1 * 1.0 - A(3, 0, 0)], 1.05, 4, (1, 1), hb)
        B = np.array([a.a1, un(np.cross(A(0, 0, 1), a.a1)), A(0, 0, 0)]); B[2] = np.cross(B[0], B[1]); f.cyl("knuckle%d" % i, "rubber", k, B, -r1 * .80, r1 * .80, r1 * .84, 8, .8, (1, 1), hb); f.cyl("kpin%d" % i, "nail", k, B, -r1 * .97, r1 * .97, r1 * .34, 6, 0, (1, 1), hb)
        print_digit(f, "finger%d" % i, J, r1 * (.90, 1, 1.02, .98)[i], f1, up, False)
    d = un(T[1] - T[0]); G = un(np.cross(A(.25, .35, -.9), d)); f.ball("thumbball", "rubber", T[0], 7.6 * kt, 8, 4, hb, G); f.cyl("thumbpin", "nail", T[0], np.array([G, d, np.cross(G, d)]), -8.6 * kt, 8.6 * kt, 3. * kt, 6, 0, (1, 1), hb)
    print_digit(f, "thumb", [T[0], T[1], T[2] + un(T[2] - T[1]) * 3 * kt], 8. * kt, f0, un(A(.1, .75, -.65)), False)
def hand(a, kind):
    a.M.smooth = kind == "med"
    f, st, src = a.f, STY[kind], a.src; ref = REF["hand"]; hx = src.get("hand") or ref; r = lambda k: (hx[k][1] - hx[k][0]) / (ref[k][1] - ref[k][0]); hw, ht, hl = r("front"), r("down"), r("t"); hb, f0, f1 = a.b["hand"], a.b["finger0"], a.b["finger1"]
    q = A(a.tm + 3, 0, 0); H0 = a.P1 + a.a1 * ((q[1] - a.P1[1]) / a.a1[1]); Lp, dK = H0[0] - q[0], H0[2]; kx, ky = 1.06 * hw, 1.02 * ht ** 1.5
    skew = a.a1[0] / a.a1[1]                                   # los nudillos no van a escuadra: la palma se inclina con ellos
    H = lambda x, y, u: A(q[0] + u * Lp + skew * x * kx * u, x * kx, dK * u * u + y * ky)
    def sec(u, x0, x1, y0, y1, c): return [H(x, y, u) for x, y in ((x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c), (x0 + c, y0), (x1 - c, y0))]
    P = lambda n, m, S, caps=(1, 1): f.loft(n, m, [sec(*s_) for s_ in S], caps, hb); up = A(0, 0, -1)      # y negativa = dorso
    # muneca: bola fija al antebrazo y puno que gira con la mano
    wx, wy = a.wr[0] - 1.4, a.wr[1] - 1.4; f.ball("wristball", "black", q - A(1, 0, 0), min(wx, wy) * .98, 10, 5)      # rotula negra: solo se ve al doblar la muneca
    f.loft("wristcuff", "poly" if kind == "med" else "black", [[Box(x, y).P(q[0] + t, th) for th in Box(x, y).va] for t, x, y in ((-2, wx * .97, wy * .97), (1, wx, wy), (7, wx, wy))], (1, 1), hb)
    if kind == "mech":                                         # esqueleto abierto: varillas, engranaje y cables a la vista; nada de carcasas (eso es de la cyber)
        P("bloque", "steel", [(.02, -16, 17, -10, 10, 4), (.06, -19, 20, -12, 12, 4), (.20, -21, 22, -12, 12, 4), (.24, -19, 20, -10, 10, 4)]); P("cuero", "leather", [(.18, -17, 18, 5, 11, 3), (.45, -23, 23, 6, 13, 4), (.80, -27, 27, 4, 11, 4), (.90, -26, 26, 3, 8, 3)])
        for k, (x0, x1) in enumerate(((-14.5, -23.5), (-5, -8), (5, 8), (14.5, 23.5))):
            A0, A1 = H(x0, -3, .20), H(x1, -.5, .97); v = lambda u_, A0=A0, A1=A1: A0 + (A1 - A0) * u_; f.tube("metac%d" % k, "steel", [v(0), v(1)], 3.7 * hw, 6, (1, 1), hb); f.tube("casq%d" % k, "brass", [v(.02), v(.12)], 5. * hw, 6, (1, 1), hb); f.tube("casr%d" % k, "steel", [v(.80), v(1.)], 5.2 * hw, 6, (1, 1), hb)
        P("puente", "iron", [(.60, -23, 23, -7.5, -1, 1.6), (.70, -25.5, 25.5, -7.2, -1, 1.6)]); [f.bolt("pb%d" % k, "brass", H(x, -7.3, .65), up, 1.4, 2.3, 6, hb) for k, x in enumerate((-19, 0, 19))]
        g0 = H(0, -6, .40); GF = np.array([up, A(1, 0, 0), A(0, 1, 0)]); GF[2] = np.cross(GF[0], GF[1]); f.cyl("engr", "steel", g0, GF, 0, 4.4, 9.4 * hw, 12, .6, (1, 1), hb); f.cyl("engrc", "brass", g0, GF, 4, 6, 4.4 * hw, 8, .6, (1, 1), hb); f.cyl("engre", "iron", g0, GF, -9, 7.2, 1.8 * hw, 6, 0, (1, 1), hb)
        for k in range(9): c_, s__ = np.cos(2 * np.pi * k / 9), np.sin(2 * np.pi * k / 9); D_ = np.array([GF[1] * c_ + GF[2] * s__, GF[2] * c_ - GF[1] * s__, GF[0]]); f.bar("diente%d" % k, "steel", g0 + up * 2.2, D_, [(8.4 * hw, 2., 1.8, .4, 0, 0), (12. * hw, 1.4, 1.8, .4, 0, 0)], (0, 1), hb)
        for k, (x0, x1, m_) in enumerate(((-10, -16, "black"), (10, 16, "hose"))): f.tube("cable%d" % k, m_, [H(x0, -8, .14), H(x0 * 1.35, -12, .34), H(x1 * .98, -10.5, .60), H(x1, -4, .96)], 1.7, 5, bone=hb)
    elif kind == "cyber":
        P("palm", "black", [(.08, -17, 18, -11, 11, 4), (.40, -24, 24, -11.5, 12, 5), (.97, -28.5, 28.5, -6.5, 8, 4)]); P("palma0", "white", [(.10, -18.5, 19.5, -12, 12, 5), (.15, -20.5, 21.5, -13.8, 13.6, 5.6), (.40, -25.6, 25.6, -14, 14, 5.6), (.43, -24.8, 24.8, -13, 13, 5.4)])
        P("palma1", "white", [(.47, -25.6, 25.6, -13, 13, 5.4), (.50, -27, 26.8, -14, 13.8, 5.4), (.72, -30.4, 30, -12.6, 12.4, 5), (.92, -31.2, 31.4, -9.6, 9.6, 4), (.97, -30, 30, -8.2, 8.4, 3.6)])
        for k, u in enumerate((.20, .30, .55, .635, .72)): P("goma%d" % k, "black", [(u, -6.6 - k * .5, 6.6 + k * .5, y, y + 4, .5) for u, y in ((u, (-14.5, -14.7, -14.5, -13.9, -13.2)[k]), (u + .045, (-14.6, -14.7, -14.2, -13.5, -12.7)[k]))])
        for k, x in enumerate((-19, 19)): f.bolt("bc%d" % k, "gold", H(x, -13.4, .28), up, 1.3, 2.1, 6, hb)
    else:
        pass
    # dedos: curva de reposo 7 + 24 grados, como la mano del cuerpo
    AL, PH = np.radians(7), np.radians(24); wd = 7.5 * hw; hh = 8.0 * (hw + ht) / 2
    KK, JJ = [], []
    for i, (off, ln) in enumerate(((-24., 37), (-8., 45), (8., 48), (24., 44))):
        K = H0 + a.a1 * (off * hw / a.a1[1]); ln *= hl * .95; J, p = [K], K.copy()
        for k, fr_ in enumerate((.44, .31, .25)): th = AL + PH * ((k + .5) / 3) ** 1.3; p = p + A(np.cos(th), 0, np.sin(th)) * ln * fr_; J.append(p.copy())
        if kind == "med": KK.append(K); JJ.append(J); continue
        s_ = (.90, 1, 1.02, 1)[i]; (rod_digit if kind == "mech" else digit)(f, "finger%d" % i, J, wd * s_, hh * s_, st, f1, hb, up, False); B = np.array([a.a1, un(np.cross(A(0, 0, 1), a.a1)), A(0, 0, 0)]); B[2] = np.cross(B[0], B[1]); f.cyl("knuckle%d" % i, st["pin"] if kind == "cyber" else st["hinge"], K, B, -wd * .95, wd * .95, hh * 1.03, 10 if kind == "med" else 8, 0 if kind == "cyber" else 1.6, (1, 1), hb)
        if kind == "mech": f.cyl("kpin%d" % i, "brass", K, B, -wd * 1.03, wd * 1.03, hh * .42, 6, 0, (1, 1), hb)
    P0 = a.P0; kt = (hw + ht) / 2; T = [P0, P0 + A(13.5 * hl, 11 * hw, 6.5 * ht), P0 + A(27.5 * hl, 13 * hw, 15 * ht)]; tw = 8.0 * kt
    if kind == "med": return printed(a, q, H, KK, JJ, T, hw, ht, kt)
    b0 = H(11, 3, .10); m1 = b0 * .45 + P0 * .55 + A(0, 2.5, 0)
    if kind == "mech": f.tube("thumbrod", "steel", [H(12, 1, .14), P0], 4.4 * kt, 6, (1, 1), hb); f.tube("thumbcas", "brass", [H(12, 1, .14) * .75 + P0 * .25, H(12, 1, .14) * .55 + P0 * .45], 5.8 * kt, 6, (1, 1), hb)
    else: f.tube("thumbbase", st["shell"], [b0, b0 * .72 + P0 * .28 + A(0, 1.2, 0), m1, b0 * .16 + P0 * .84], [(7 * kt, 7.5 * kt), (10.5 * kt, 10.5 * kt), (11 * kt, 10.5 * kt), (8.4 * kt, 8.4 * kt)], 8, (1, 1), hb, A(0, 0, 1.))
    d_ = un(T[1] - T[0]); G = un(np.cross(A(.25, .35, -.9), d_)); f.ball("thumbball", st["hinge"], P0, (9.4 if kind == "med" else 8.6) * kt, 8, 4, hb, G)
    if st["pin"]: f.cyl("thumbpin", st["pin"], P0, np.array([G, d_, np.cross(G, d_)]), -9.4 * kt, 9.4 * kt, 3.6 * kt, 6, 0, (1, 1), hb)
    (rod_digit if kind == "mech" else digit)(f, "thumb", T, tw, tw, st, f0, hb, un(A(.1, .75, -.65)), False)
# ================================================================ otros cabezales
def head_knob(a):
    f, m = a.f, a.tm; TH = [36 * k + 7 * np.sin(k * 2.9) for k in range(10)]; c = lambda t, r, e=0, w=1.: [A(m + t, np.sin(np.radians(q)) * (r * .93 + w * np.sin(k * 4 + t)), -np.cos(np.radians(q)) * (r + w * np.cos(k * 3 + t))) for k, q in enumerate(TH)]
    f.loft("rod", "woodb", [c(-1, 14, w=.4), c(20, 12.4, w=.5), c(24, 13, w=.4)]); f.loft("knob", "wooda", [c(20, 15), c(27, 22.5), c(38, 27), c(52, 27.4), c(66, 23.5), c(78, 15.5), c(83, 8)])      # la bola, tallada a mano
    for k in range(2): f.wrap("cuerda%d" % k, "rope", Ell([(0, (0, 0), 13, 13), (400, (0, 0), 13, 13)]), ((m + 6 + k * 3.4, -1), (m + 7 + k * 3.4, 2.2), (m + 8.6 + k * 3.4, 2.2), (m + 9.6 + k * 3.4, -1)), 10, k * 18)
def head_hook(a):
    f, m = a.f, a.tm; O = A(m, 0, 0); wx, wy = (x / max(.8, a.k) for x in a.wr); f.loft("wrist", "iron", [[Box(x, y).P(m + t, th) for th in Box(x, y).va] for t, x, y in ((-1, wx * .93, wy * .93), (5, wx * .93, wy * .93), (12, 13.5, 12.5), (13.5, 11, 11))])      # el aro nace con la seccion del brazalete
    f.cyl("shaft", "steel", O, I3, 12, 42, 8.6, 8, .8); f.cyl("band", "brass", O, I3, 15, 20, 11.5, 6, 1); f.cyl("band2", "iron", O, I3, 34, 44, 13, 8, 2)
    for i, o_ in enumerate((-7.6, 7.6)):
        R, rs, n = 31., [], 10
        for k in range(n + 1):
            u = k / n; th = np.radians(176) * min(1, u / .88); w = max(0, (u - .88) / .12); r = 6.6 - 5.2 * u ** 1.5; x = A(np.cos(th), 0, np.sin(th)); c = A(m + 40 + R * np.sin(th), o_, R - R * np.cos(th)) + A(-6.5, 0, 4.5) * w; y = A(np.sin(th), 0, -np.cos(th))      # la punta se abre un poco
            rs.append([c + y * r * p + A(0, 1, 0) * r * .9 * q for p, q in ((1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5), (-.5, -1), (.5, -1), (1, -.5))])
        f.loft("prong%d" % i, "chrome", rs)
    f.bolt("prongb", "steel", A(m + 39, 0, -12.5), A(0, 0, -1), 2, 3.4)
def head_bayonet(a):
    f, m = a.f, a.tm; O = A(m, 0, 0); f.cyl("ferrule", "steelb", O, I3, -.5, 28, 11.6, 8, 1.4)
    for k in range(3): f.cyl("wrap%d" % k, "tape", O, I3, 3 + k * 5.2, 9 + k * 5.2, 13.2 + (k % 2) * .8, 8, .8)
    f.loft("guard", "iron", [[A(m + t, x * 7.5 * s_, y * 22 * s_) for x, y in ((-1, -.8), (-.5, -1), (.5, -1), (1, -.8), (1, .8), (.5, 1), (-.5, 1), (-1, .8))] for t, s_ in ((27, .92), (28, 1), (33, 1), (34, .92))])
    for k, (sg) in enumerate((-1, 1)): f.bolt("gb%d" % k, "brass", A(m + 30.5, sg * 7, 15), A(0, sg, 0), 1.2, 2.2)
    S = [(33, 8.4, 13.5, 2.9), (90, 8.4, 13.5, 2.7), (138, 8.0, 12, 2.3), (165, 5.5, 7, 1.6), (185, .4, .6, .4)]; g = lambda k: [(-w, th) for w, th in ()]
    f.loft("blade", "chrome", [[A(m + t, y, x) for x, y in ((-b, -th * .7), (-b, th * .7), (e_ * .15, th), (e_, 0), (e_ * .15, -th))] for t, b, e_, th in S]); f.loft("bladeg", "iron", [[A(m + t, y, x) for x, y in ((-4.6, -3.1), (-4.6, 3.1), (-1.8, 3.1), (-1.8, -3.1))] for t in (36, 120)])
def head_chainsaw(a):
    """Motosierra propia (antes: la del juego, 68 caras, pegada a una placa). Motor con aletas, arranque de cuerda, escape, asa y espada con cadena dentada."""
    f, m = a.f, a.tm; Q = lambda t, u, v: A(m + t, u, v); TF, TD = np.array([[0, 1., 0], [0, 0, 1], [1, 0, 0]]), np.array([[0, 0, -1.], [1, 0, 0], [0, 1, 0]])       # ejes hacia el pulgar y hacia el dorso
    def box(n, mat, c, h, b=1.): f.bar(n, mat, Q(*c), I3, [(-h[0], h[1] - b, h[2] - b, b, 0, 0), (-h[0] + b, h[1], h[2], b, 0, 0), (h[0] - b, h[1], h[2], b, 0, 0), (h[0], h[1] - b, h[2] - b, b, 0, 0)])
    # montura al antebrazo
    O = Q(0, 0, 0); f.cyl("collar", "iron", O, I3, -4, 9, 20.4, 12, 1.4); f.cyl("stem", "steel", O, I3, 8, 34, 14, 8, 0); f.cyl("stemring", "brass", O, I3, 21, 26, 17, 8, 1); box("plate", "iron", (33, 0, 0), (3, 28, 33), 1.2)
    for k in range(6): q = np.radians(30 + 60 * k); p = Q(2.5, 20 * np.sin(q), 20 * np.cos(q)); f.bolt("cb%d" % k, "brass", p, p - Q(2.5, 0, 0), 1.6, 2.4)
    for k, (u, v) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        P_, E = Q(5, u * 14, v * 14), Q(31, u * 22, v * 26); w = un(E - P_); x = un(np.cross(w, A(0, -v, u))); f.bar("strut%d" % k, "steel", P_, np.array([w, x, np.cross(w, x)]), [(0, 3, 1.8, .6, 0, 0), (np.linalg.norm(E - P_), 3, 1.8, .6, 0, 0)]); f.bolt("pb%d" % k, "brass", Q(30, u * 23, v * 28), A(-1, 0, 0), 2.2, 2.8)
    # carcasa
    body = ((36, 25, 29, 7), (42, 30, 35, 8), (100, 32, 37, 9), (124, 30, 35, 9), (137, 21, 27, 8)); f.bar("casing", "orange", O, I3, [(t, w, h, c, 0, 0) for t, w, h, c in body])
    f.bar("stripe", "white", O, I3, [(108, 32.2, 36.8, 9, 0, 0), (108.3, 32.6, 37.2, 9, 0, 0), (113.7, 32.1, 36.7, 9, 0, 0), (114, 31.7, 36.3, 9, 0, 0)]); box("tank", "black", (76, 0, 39), (28, 22, 7), 2.4); f.cyl("tankcap", "steel", Q(60, 21, 40), TF, 0, 5, 6.5, 8, .8); f.cyl("tankcap2", "brass", Q(92, 21, 40), TF, 0, 4, 5, 6, 0)
    # arranque de cuerda (pulgar): tapa con ranuras, nervios y tirador
    c = Q(74, 30, 1); f.cyl("starter", "black", c, TF, 0, 6.5, 26, 12, 0); f.cyl("starterin", "iron", c, TF, 6, 7.4, 21, 12, 0); f.cyl("hub", "orange", c, TF, 6, 10.5, 8, 8, 1); f.bolt("hubn", "chrome", c + A(0, 10.5, 0), A(0, 1, 0), 1.8, 3.4)
    for k in range(8): q = np.pi / 4 * (k + .5); r = A(np.cos(q), 0, np.sin(q)); n = A(0, 1, 0); f.bar("rib%d" % k, "orange", c + n * 8, np.array([r, np.cross(n, r), n]), [(7, 1.7, 1.3, .3, 0, 0), (22, 2.4, 1.3, .3, 0, 0)])
    f.tube("cord", "hose", [Q(48, 27, -20), Q(45, 33, -25), Q(43, 37, -31)], 1.5, 5); x = un(A(.4, .3, .5)); w = un(np.cross(x, A(0, .5, -1.))); g = Q(42.4, 38, -32.5); f.bar("pull", "black", g, np.array([w, x, np.cross(w, x)]), [(-9, 2.6, 2.6, 1, 0, 0), (-7.6, 3.4, 3.4, 1.2, 0, 0), (7.6, 3.4, 3.4, 1.2, 0, 0), (9, 2.6, 2.6, 1, 0, 0)])
    # cilindro con aletas y bujia (dorso)
    c = Q(68, 0, -33); f.cyl("barrel", "iron", c, TD, 0, 27, 14, 8, 0)
    for k in range(5): f.cyl("fin%d" % k, "steel", c, TD, 3 + 4.8 * k, 5.2 + 4.8 * k, 21 - .7 * k, 8, 0)
    f.cyl("head", "steel", c, TD, 26, 30, 13, 8, 1.2); f.cyl("plug", "white", c, TD, 29.5, 33, 3.4, 6, 0); f.cyl("boot", "black", c, TD, 32.5, 38, 4.2, 6, 1); f.tube("ht", "hose", [c + A(0, 0, -36), c + A(-13, 3, -37), c + A(-24, 7, -26), c + A(-26, 9, -8), c + A(-25, 9, 2)], 1.9, 5)
    # escape y rejilla
    box("muffler", "iron", (121, 6, -36), (11, 15, 8), 2); f.cyl("exh", "chrome", Q(121, 19, -37), TF, 0, 8, 4.6, 8, 0); f.cyl("exhin", "black", Q(121, 19, -37), TF, 7.2, 8.3, 3.2, 8, 0)
    for k in range(3): box("mslot%d" % k, "black", (114.5 + 6.5 * k, 6, -44), (1.2, 10, .5), .2)
    for k in range(5): box("vent%d" % k, "black", (50 + 6.4 * k, -31.4, -6), (1.6, .9, 15), .3)
    # tapa del embrague (lado del menique) con las dos tuercas de la espada
    f.bar("clutch", "steel", Q(0, -32, 3), I3, [(86, 2.4, 15, 1, 0, 0), (90, 4, 21, 1.4, 0, 0), (128, 4, 21, 1.4, 1, 0), (142, 3, 14, 1, 6, 0)])
    for k, t in enumerate((102, 119)): f.cyl("nutw%d" % k, "iron", Q(t, -35, 3), -TF, 0, 1.6, 6.4, 8, 0); f.bolt("nut%d" % k, "brass", Q(t, -36.4, 3), A(0, -1, 0), 3.6, 4.2)
    # asa tubular y protector de mano / freno de cadena
    H = [(98, 30, 12), (98, 37, 4), (98, 39, -34), (98, 31, -56), (98, 14, -66), (98, -14, -66), (98, -31, -56), (98, -39, -34), (98, -37, 4), (98, -30, 12)]; f.tube("wrap", "black", [Q(*p) for p in H], 3.5, 5, up=A(1, 0, 0))
    g = [Q(*p) for p in ((98, 16, -66), (98, 0, -66.5), (98, -16, -66))]; f.tube("grip", "hide", g, 4.9, 5, (1, 1), up=A(1, 0, 0))
    v = un(A(.42, 0, -1)); f.bar("guard", "black", Q(112, 0, -34), np.array([v, A(0, 1, 0), np.cross(v, A(0, 1, 0))]), [(0, 13, 1.6, .5, 0, 0), (13, 15, 1.6, .5, 0, 0), (20, 27, 1.8, .6, 0, 0), (37, 27, 1.8, .6, 0, 0), (41, 23, 1.2, .4, 0, 0)]); f.bar("guardw", "orange", Q(112, 0, -34) + v * 24, np.array([v, A(0, 1, 0), np.cross(v, A(0, 1, 0))]), [(0, 21, 2.3, .4, 0, 0), (6, 21, 2.3, .4, 0, 0)])
    # espada, cadena y pinchos de apoyo
    L, B0, W0, W1 = 338., 126., 15.5, 12.5; nose = [(L - W1 + W1 * np.sin(q), -W1 * np.cos(q)) for q in np.radians(np.arange(0, 181, 22.5))]; out = [(B0, -W0), (B0 + 60, -W0 - .6)] + nose + [(B0 + 60, W0 + .6), (B0, W0)]; Z = lambda P, u: [Q(t, u, d) for t, d in P]
    f.loft("blade", "steel", [Z(out, -1.9), Z(out, 1.9)]); C = np.array(out); T_ = np.array([un(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]) for i in range(len(C))]); N = np.stack([T_[:, 1], -T_[:, 0]], 1); C1, C2 = C - N * 1.2, C + N * 2.6; k_ = len(C)
    V = [Q(t, u, d) for P, u in ((C1, -2.9), (C2, -2.4), (C2, 2.4), (C1, 2.9)) for t, d in P]; f.add("chain", "iron", V, [[r * k_ + i, r * k_ + i + 1, (r + 1) % 4 * k_ + i + 1, (r + 1) % 4 * k_ + i] for r in range(4) for i in range(k_ - 1)] + [[0, k_, 2 * k_, 3 * k_]])
    D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; sc = f.scale[1] if f.scale else 1.                # dientes iguales: cada uno avanza hasta el siguiente (saw_chain.py)
    def tooth(x):
        i = int(np.clip(np.searchsorted(D, x, "right") - 1, 0, k_ - 2)); w = (x - D[i]) / (D[i + 1] - D[i]); p, t_, n_ = C[i] * (1 - w) + C[i + 1] * w, un(T_[i] * (1 - w) + T_[i + 1] * w), un(N[i] * (1 - w) + N[i + 1] * w)
        pr = [p + t_ * u + n_ * v for u, v in ((-4.4, 2.2), (3.4, 2.2), (4.4, 7.4), (-1.2, 6.2))]; return np.array(Z(pr, -2.7) + Z(pr, 2.7))
    n = int(D[-1] // SC.PITCH); PT = D[-1] / n
    for k in range(n):
        V0, V1 = tooth((k + .1) * PT), tooth((k + 1.1) * PT); f.loft("tooth%d" % k, "chrome", [list(V0[:4]), list(V0[4:])]); pt = f.M.parts[-1]
        if os.environ.get("TOC_CHAIN"): pt["wt"] = {        # 3.6.0 sale con la cadena rigida: animarla exige tocar los nodos de combate
         tuple(np.round(v, 3)): SC.weights(e * sc) for v, e in zip(pt["V"], V1 - V0)}
    for k, sg in enumerate((-1, 1)):
        for j_, (t0, t1) in enumerate(((172, 214), (226, 268), (280, 306))): f.bar("slot%d%d" % (k, j_), "black", Q(0, sg * 1.7, 0), I3, [(t0, .5, 2.2, .2, 0, 0), (t0 + 3, .5, 3.8, .2, 0, 0), (t1 - 3, .5, 3.8, .2, 0, 0), (t1, .5, 2.2, .2, 0, 0)])
        box("tag%d" % k, "orange", (157, sg * 1.9, 0), (8, .5, 7), .2); f.bolt("nose%d" % k, "iron", Q(L - W1, sg * 1.8, 0), A(0, sg, 0), 1.2, 6.4, 8); f.bolt("nosec%d" % k, "brass", Q(L - W1, sg * 3, 0), A(0, sg, 0), .9, 2.4)
        sp = [(130, 8), (138, 30), (146, 25.5), (139.5, 20), (149, 17), (141, 12), (150, 7), (140, 3), (130, 0)]
        for z in (1, -1): f.loft("spike%d%d" % (k, z), "iron", [Z([(t, d * z) for t, d in sp], sg * 5.2), Z([(t, d * z) for t, d in sp], sg * 8)])
    f.tube("throttle", "hose", [Q(6, 0, -22), Q(16, 0, -34), Q(30, 0, -40), Q(44, 0, -38)], 1.7, 5)
BASES = dict(baseWood=("pegArm", base_wood), baseScrap=("knifeArm", base_scrap), baseMech=("normalArm", base_mech), baseMed=("medicalArm", base_med), baseCyber=("cyberArm", base_cyber))
HEADS = dict(headKnob=("pegArm", head_knob), headHook=("hookArm", head_hook), headMechHand=("normalArm", lambda a: hand(a, "mech")), headMedHand=("medicalArm", lambda a: hand(a, "med")), headCyberHand=("cyberArm", lambda a: hand(a, "cyber")), headChainsaw=("chainsawArm", head_chainsaw), headBayonet=("knifeArm", head_bayonet))
def init(fit):
    global FITD, SAW, REF; FITD = json.load(open(fit, encoding="utf-8")); SC = json.load(open(os.path.join(os.path.dirname(fit), "sect_tomb.json" if "tomb" in fit else "sect.json")))
    for k, d in SC.items(): x, sd, part = k.split("/"); g = FITD["bodies"][x]["arms"][sd]; (g if part == "fore" else g["upper"])["sect"] = d
    SAW = FITD["saw"]; REF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fit.json"), encoding="utf-8"))["bodies"]["Male"]["arms"]["R"]
def job(j):
    n, lv, side, sex, out = j; src = FITD["bodies"][sex]["arms"][side]; atl, fn = (BASES[n][0], lambda a: bracelet(a, n[4:].lower())) if lv == "Wrist" else BASES[n] if lv is not None else HEADS[n]; M = Model(atl); a = Arm(src, lv, M, sex); a.f.scale = (a.tm, max(.8, a.k)) if n in ("headKnob", "headHook", "headBayonet", "headChainsaw") else None; fn(a); sx = sex[0]; nm = "%s%s_%s_%s" % (n, lv or "", side, sx); r = M.build(os.path.join(out, nm + ".json"))
    if lv is not None:
        M.build(os.path.join(out, "%s%sUnder_%s_%s.json" % (n, lv, side, sx)), ("mountflange",))
    return nm, r
if __name__ == "__main__":
    fit = sys.argv[1] if len(sys.argv) > 1 else "out/fit.json"; out = sys.argv[2] if len(sys.argv) > 2 else "out/lp/json"; flt = sys.argv[3].split(",") if len(sys.argv) > 3 else None; os.makedirs(out, exist_ok=True)
    J = [(n, lv, s, x, out) for x in ("Male", "Female") for s in "RL" for n, lv in [(n, l) for n in BASES for l in ("Wrist", "", "Upper")] + [(n, None) for n in HEADS] if not (n in ("headChainsaw", "headBayonet") and s == "L")]
    J = [j for j in J if not flt or any(("%s%s_%s_%s" % (j[0], j[1] or "", j[2], j[3][0])).startswith(q) or q in ("%s%s_%s_%s" % (j[0], j[1] or "", j[2], j[3][0])) for q in flt)]
    with ProcessPoolExecutor(min(8, len(J)), initializer=init, initargs=(fit,)) as ex:
        for nm, (v, t) in ex.map(job, J): print(nm, v, t)
