"""Ancho real (mm de fit) de cada brazo frente a la carne, a la misma altura, y piel que asoma del encaje con animaciones del juego.
Uso: python check_arm_width.py CARPETA_MEDIA [Male|Female] [R|L]"""
import sys, os, json, glob, numpy as np
AR = sys.argv[1:]; sys.argv = sys.argv[:1]
import pose_x as P, build_assets as BA, export_sections as ES
MED, SEX, SD = AR[0], (AR + ["", "Male"])[1] if len(AR) > 1 else "Male", AR[2] if len(AR) > 2 else "R"; fit = json.load(open("out/fit.json"))["bodies"][SEX]["arms"][SD]
def fr(src): return np.array(src["o"]), np.array([src["axis"], src["front"], src["down"]])
def load(f): m = P.pzx.read_mesh(P.find_mesh(P.pzx.parse(f))); return m, np.array(m["verts"], float), np.array([list(x) for x in m["faces"]])
def sec(V, F, t, lim=85, far=None):
    q = V[F]; s = q[:, :, 0] - t; o = []
    for i in range(3): j = (i + 1) % 3; m = s[:, i] * s[:, j] < 0; u = (s[m, i] / (s[m, i] - s[m, j]))[:, None]; o.append((q[m, i] + (q[m, j] - q[m, i]) * u)[:, 1:])
    p = np.vstack(o); return p[np.abs(p).max(1) < lim]
b = BA.load_body(SEX); o, B = fr(fit); bf = np.array([list(f) for f in b["faces"]]); w = lambda p: "%4.0fx%-3.0f" % tuple(np.ptp(p, 0)) if len(p) else "   -    "
X = lambda n: os.path.join(MED, "models_X", "Prosthesis", "%s_%s_%s.X" % (n, SD, SEX[0])); T = ("Wood", "Scrap", "Mech", "Med", "Cyber")
for lv, ts in (("", (-12, 0, 20, 40, 60, 80, 100, 120, 134)), ("Wrist", (75, 90, 105, 120, 135))):
    S = [((b["verts"] - o) @ B.T * 1000, bf)] + [((v - o) @ B.T * 1000, f) for _, v, f in (load(X("base%s%s" % (n, lv))) for n in T)]; print("ANTEBRAZO" if not lv else "MUNECA", "  carne  ", *["%-8s" % n for n in T])
    for t in ts: print("   %4d " % t, *[w(sec(V, F, t + .017)) for V, F in S])
S = [((b["verts"] - o) @ B.T * 1000, bf)] + [((v - o) @ B.T * 1000, f) for _, v, f in (load(X("head%sHand" % n)) for n in ("Mech", "Med", "Cyber"))]; print("MANO      carne    Mech    Med     Cyber")
for t in (150, 160, 170, 180, 190): print("   %4d " % t, *[w(sec(V, F, t + .017)) for V, F in S])
# piel que asoma: vertices del munon llevados al hueso del encaje en cada pose, contra el contorno exterior del encaje (tabla de radios cada 2 mm y 5 grados)
an = [os.path.join(P.ANIMS, "Bob", n + ".X") for n in ("Bob_Run", "Bob_IdleAimHandgun", "Bob_Attack1Hand01_Hit", "Bob_AttackBat01_Hit", "Bob_ClimbRope", "Bob_RunSneak")]
PART = {"": "ForeArm", "Wrist": "Hand", "Upper": "UpperArm"}; SN = BA.SIDE_NAME[SD]; clips = [(os.path.basename(f)[:-2], P.load_clip(f)) for f in an]; print("animaciones:", [n for n, _ in clips])
for lv in ("Wrist", "", "Upper"):
    src = fit["upper"] if lv == "Upper" else fit; o, B = fr(src); bone = src["bone"] if lv == "Upper" else fit["bones"]["forearm"]; tc = fit["upper"]["t_cut"] * 1000; tm = fit["forearm_len"] * 1000 + 9
    # lo que dibuja el juego (StumpLook 3.5): la punta StumpTipProst + el cuerpo, visible solo hasta el corte
    m, V, F = load(os.path.join(MED, "models_X", "Amputation", "StumpTipProst_%s_%s_%s.X" % (PART[lv], SD, SEX))); W = [[] for _ in V]; off = dict(b["offsets"]); tmax = ((V - o) @ B.T * 1000)[:, 0].max()
    for sk in m["skin"]: [W[i].append((sk["bone"], x)) for i, x in zip(sk["indices"], sk["weights"])]
    bt = (b["verts"] - o) @ B.T * 1000; ib = [i for i in range(len(bt)) if bt[i, 0] < tmax - 4 and (lv != 'Wrist' or abs(b['verts'][i][0]) < .362) and np.hypot(*bt[i, 1:]) < 60]; V = np.vstack([V, b["verts"][ib]]); W += [sorted(b["weights"][i].items(), key=lambda t: -t[1])[:4] for i in ib]
    lo, hi = {"Wrist": (tm - 29, tm + 2), "": (-12, 10), "Upper": (max(12, tc - 35) + 2, tc)}[lv]; tb = np.arange(lo, hi, 2.); an5 = np.radians(np.arange(-180, 180, 5)); keep = [i for i, t in enumerate(((V - o) @ B.T * 1000)[:, 0]) if lo + 2 < t < hi + 25]      # solo piel que en reposo queda dentro del encaje (la axila no cuenta)
    for n in T:
        _, PV, pf = load(X("base%s%s" % (n, lv))); cen, tab = [], []
        for t in tb: e = np.array(ES.section(PV, pf, src, t + .013)); c_ = (e.max(0) + e.min(0)) / 2; a = np.degrees(np.arctan2(*(e - c_).T)); cen.append(c_); tab.append(np.interp(np.degrees(an5), *(lambda k: (a[k], np.hypot(*(e - c_).T)[k]))(np.argsort(a)), period=360))
        res = []
        for cn, c in [("BIND", None)] + clips:
            K = max([k[-1][0] for q in c["keys"].values() for k in q.values() if k] + [1]) if c else 0; w0 = (0, 0, 0)
            for tt in np.linspace(0, K, 5 if c else 1):
                G = P.worlds_at(c, tt, False) if c else {b_: np.linalg.inv(np.array(m_, float).reshape(4, 4)) for b_, m_ in off.items()}
                if bone not in G: continue
                v = P.skin(V[keep], [W[i] for i in keep], off, G); M = np.array(off[bone], float).reshape(4, 4) @ G[bone]; q = ((np.hstack([v, np.ones((len(v), 1))]) @ np.linalg.inv(M))[:, :3] - o) @ B.T * 1000
                for p in q:
                    if not lo < p[0] < hi: continue
                    i = min(len(tb) - 1, int((p[0] - lo) / 2)); d = p[1:] - cen[i]; k = int(round((np.degrees(np.arctan2(*d)) + 180) / 5)) % 72; w0 = max(w0, (round(float(np.hypot(*d) - tab[i][k]), 1), round(float(p[0])), int(np.degrees(np.arctan2(*d)))))
            res.append((*w0, cn))
        print("piel fuera (mm fit, t) %-5s %-5s" % (lv or "Fore", n), res[0][:3], sorted(res[1:], reverse=True)[:2])
