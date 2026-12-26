"""Piel que asoma por el encaje de las piernas con animaciones del juego: cuerpo visible hasta el corte + punta StumpTip que usa el mod, contra la seccion exterior de la protesis en
la misma postura. Uso: python check_leg_fit.py CARPETA_MEDIA Male|Female R|L"""
import sys, os, json, numpy as np
MED, SEX, SD = sys.argv[1:4]; ENV = {} if MED == "env" else None; sys.argv = sys.argv[:1]
import pose_x as P, build_assets as BA, export_sections as ES
MOD = r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"; TB = "_tomb" if os.environ.get("TOMB") else ""; MOD = MOD.replace("TheOnlyCurePlus", "TheOnlyCurePlusTombBody") if TB else MOD; src = json.load(open("out/sect_legs%s.json" % TB))["%s/%s" % (SEX, SD)]; o = np.array(src["o"]); B = np.array([src["axis"], src["front"], src["down"]], float); b = BA.load_body(SEX)
if TB: import make_tomb_stumps as MTS; b = dict(MTS.tomb_body(SEX))
T = ("pegLeg", "mechLeg", "medicalLeg", "cyberLeg")
def load(f):
    m = P.pzx.read_mesh(P.find_mesh(P.pzx.parse(f))); V = np.array(m["verts"], float); W = [[] for _ in V]; off = {}
    for k in m["skin"]: off[k["bone"]] = k["offset"]; [W[i].append((k["bone"], x)) for i, x in zip(k["indices"], k["weights"])]
    return V, np.array([list(x) for x in m["faces"]]), W, off
C = []
for n, us in (("Bob_Idle", (0,)), ("Bob_Walk", (0, .25, .5, .75)), ("Bob_Run", (.1, .35, .6, .85)), ("Bob_RunSneak", (.2, .5, .8)), ("Bob_Sprint", (.2, .6)), ("Bob_AttackFloorStamp", (.3, .5))):
    f = os.path.join(P.ANIMS, "Bob", n + ".X")
    if not os.path.exists(f): continue
    c = P.load_clip(f); K = max(k[-1][0] for q in c["keys"].values() for k in q.values() if k); C += [("%s@%g" % (n, u), P.worlds_at(c, u * K, False)) for u in us]
BV = np.array(b["verts"], float); BT = (BV - o) @ B.T * 1000; F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)]); bw = [sorted(w.items(), key=lambda t: -t[1])[:4] for w in b["weights"]]; sg = src["out"]; an = np.radians(np.arange(0, 360, 10))
F = F[(BV[F][:, :, 0].mean(1) * sg > .002) & (BT[F][:, :, 0].mean(1) > -60)]; F = F[[not any("Hand" in k or "arm" in k.lower() or "Finger" in k for i in t for k in b["weights"][i]) for t in F]]
def cut_(V, F, t):
    q = ((V - o) @ B.T * 1000)[F]; z = q[:, :, 0] - t; S = []
    for i in range(3):
        j = (i + 1) % 3; m = z[:, i] * z[:, j] < 0; u = np.where(m, z[:, i] / np.where(m, z[:, i] - z[:, j], 1), np.nan)[:, None]; S.append((q[:, i] + (q[:, j] - q[:, i]) * u)[:, 1:])
    S = np.stack(S, 1); ok = (~np.isnan(S[:, :, 0])).sum(1) == 2
    if ok.sum() < 3: return None
    P_ = np.array([r[~np.isnan(r[:, 0])] for r in S[ok]]); return np.vstack([P_[:, 0] * (1 - w) + P_[:, 1] * w for w in np.linspace(0, 1, 60)])
def rmax(E, c):                                                   # radio exterior por sector de 5 grados desde c
    d = E - c; k = (np.round(np.degrees(np.arctan2(d[:, 0], -d[:, 1])) / 5) % 72).astype(int); r = np.zeros(72); np.maximum.at(r, k, np.hypot(*d.T)); return r
def rad(E, c): d = E - c; a = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360; i = np.argsort(a); return np.interp(np.degrees(an), a[i], np.hypot(*d.T)[i], period=360)
bad = 0
import sim_clothes as SC
def visible(part, cut):
    """triangulos partidos en 16 que siguen visibles tras la mascara que pone el mod (alfa del cuerpo compuesto)"""
    ci = "Amputation_%s_%s" % (part, SD) if part == "Foot" else "StumpLook_%s_%s_%s" % (part, SD, {"RLowerLeg": "0001", "RUpperLeg": "0002", "LLowerLeg": "0010", "LUpperLeg": "0020"}[SD + part]); T_ = SC.compose(SEX, [(ci, (1, 1, 1))], skin="Body/" + ("FemaleBody02" if SEX == "Female" else "MaleBody02"), alt=(ci,))[0][3]; H, W_ = T_.shape[:2]; uv = np.array(b["uvs"], float); L = []
    n = 4; tri = [((i, j), (i + 1, j), (i, j + 1)) for i in range(n) for j in range(n - i)] + [((i + 1, j), (i + 1, j + 1), (i, j + 1)) for i in range(n) for j in range(n - i - 1)]
    for t in F:
        if BT[t][:, 0].min() > cut + 60: continue
        for q in tri:
            w = np.array([[(n - i - j) / n, i / n, j / n] for i, j in q]); u, v = (w.mean(0) @ uv[t]) % 1
            if T_[min(H - 1, int(v * H)), min(W_ - 1, int(u * W_)), 3] > .4: L.append((t, w))
    return L
for lv, part, cut, bone, ts in (("Ankle", "Foot", 425, "foot", (396, 402, 408, 414, 420, 425, 428)), ("", "LowerLeg", 250, "calf", (194, 201, 210, 219, 228, 237, 246, 250)), ("Thigh", "UpperLeg", 100, "thigh", (82, 88, 94, 99))):
    bone = src["bones"]["calf" if lv != "Thigh" else "thigh"]; sv, sf, sw, so = load(os.path.join(MOD, "models_X", "Amputation", "StumpTip_%s_%s_%s.X" % (part, SD, SEX))); vis = visible(part, cut); tv = np.array([t for t, _ in vis]); wv = np.array([w for _, w in vis]); ids = np.unique(tv); re = {i: k for k, i in enumerate(ids)}; tk = np.array([[re[i] for i in t] for t in tv]); f = np.arange(len(vis) * 3).reshape(-1, 3); f0 = np.einsum("tij,tj->ti", wv, BT[tv][:, :, 0]).mean(1); s0 = ((sv - o) @ B.T * 1000)[sf][:, :, 0].mean(1); print("   visible hasta t = %.0f (corte %d)" % (f0.max(), cut))
    if ENV is not None:                                           # python check_leg_fit.py env Male R: envolvente de la carne visible en todas las posturas, en el hueso del encaje
        if lv == "Thigh": continue
        dirs = np.array([[np.cos(a), np.sin(a)] for a in np.radians(np.arange(0, 360, 10))]); e = ENV[lv] = {}
        for t in (np.arange(396, 432, 2.5) if lv == "Ankle" else [*np.arange(190, 214, 2.5), *np.arange(238, 257, 2.5)]):
            bone = src["bones"]["thigh" if t < 215 else "calf"]; acc = []
            for cn, W in C:
                M = np.linalg.inv(np.array(b["offsets"][bone], float).reshape(4, 4) @ W[bone]); g = lambda v, w, of: (np.c_[P.skin(v, w, of, W), np.ones(len(v))] @ M)[:, :3]
                q = np.einsum("tij,tjk->tik", wv, g(BV[ids], [bw[i] for i in ids], b["offsets"])[tk]).reshape(-1, 3); st = g(sv, sw, so); near = lambda x: np.abs(x - t) < 32
                acc += [z for z in (cut_(q, f[near(f0)], t + .013), cut_(st, sf[near(s0)], t + .013)) if z is not None]
            if acc: Z = np.vstack(acc); e["%.1f" % t] = Z[(Z @ dirs.T).argmax(0)].round(2).tolist()
        r_ = {t: [round(float(x), 1) for x in np.ptp(np.array(z), 0) - np.ptp(np.array(src["sect"][min(src["sect"], key=lambda k: abs(float(k) - float(t)))]), 0)] for t, z in e.items()}; print(SEX, SD, lv or "Calf", "ensancha (f, d):", r_); continue
    for n in T:
        pv, pf, pw, po = load(os.path.join(MED, "models_X", "Prosthesis", "%s%s_%s_%s.X" % (n, lv, SD, SEX[0]))); used = np.nonzero(((pv - o) @ B.T * 1000)[:, 0] < cut + 25)[0]; mk = np.zeros(len(pv), bool); mk[used] = True; pf = pf[mk[pf].all(1)]; w0 = []
        p0 = ((pv - o) @ B.T * 1000)[pf][:, :, 0].mean(1)
        for (cn, W), up in [(c_, u_) for c_ in C for u_ in ((0, 1) if lv == "" else (0,))]:
            bone = src["bones"]["thigh" if lv == "Thigh" or up else "calf"]; tt = [t for t in ts if lv or (t < 215 if up else t > 240)]
            M = np.linalg.inv(np.array(b["offsets"][bone], float).reshape(4, 4) @ W[bone]); g = lambda v, w, of: (np.c_[P.skin(v, w, of, W), np.ones(len(v))] @ M)[:, :3]
            pp = np.zeros_like(pv); pp[used] = g(pv[used], [pw[i] for i in used], po); q = g(BV[ids], [bw[i] for i in ids], b["offsets"]); q = np.einsum("tij,tjk->tik", wv, q[tk]).reshape(-1, 3); st = g(sv, sw, so)
            for t in tt:
                near = lambda x: np.abs(x - t) < 32
                E = cut_(pp, pf[near(p0)], t + .013); Z = [z for z in (cut_(q, f[near(f0)], t + .013), cut_(st, sf[near(s0)], t + .013)) if z is not None]
                if E is None or not Z: continue
                Z = np.vstack(Z); c = (Z.max(0) + Z.min(0)) / 2; r = rmax(E, c); z = rmax(Z, c); ok = (r > 5) & (z > 5); d = np.where(ok, z - r, -9); k = int(d.argmax()); w0.append((round(float(d[k]), 1), t, k * 5, cn, round(float((d > .6).mean() * 100))))
        w0.sort(reverse=True); no = w0[0][0] > 1.; bad += no; print("%s %s %-6s %-10s %s" % (SEX[0], SD, lv or "Calf", n, "MAL" if no else "ok "), w0[:3])
json.dump(ENV, open("out/leg_env%s_%s%s.json" % (TB, SEX, SD), "w")) if ENV is not None else print("mal:", bad)
