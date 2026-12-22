"""Contera sobre la pose compuesta (strafe + aim-strafe, aim + melee/ranged) en todas las combinaciones. Uso: python check_crutch_combat.py [carpeta media]"""
import sys, os
if len(sys.argv) > 1: os.environ["TOC_CRUTCH_DST"] = os.path.abspath(sys.argv[1])
sys.argv = sys.argv[:1]
import preview_crutch_combat as V, make_crutch_combat as K, make_crutch_anims as C, numpy as np, glob
def tip(W, h): G = W[C.PROP[h]]; return (np.array([0, -C.TIP, 0, 1]) @ np.diag([1, -1, -1, 1]) @ G)[:3]
def run(b, o, folder, node, h):
    cb, co = V.clip(b), V.clip(o); ws = V.w_of(folder, node); tb, to = K.times(cb), K.times(co); y = []
    for i in range(12):
        f = i / 11; W = K.compose(co, K.P.worlds_at(cb, tb[0] + f * (tb[-1] - tb[0]), False), K.P.worlds_at(co, to[0] + f * (to[-1] - to[0]), False), ws); y.append(tip(W, h)[1] * 1750)
    return min(y), max(y)
bad = 0; n = 0
def show(t, r, lo=-70, hi=95):
    global bad, n; n += 1; ok = lo <= r[0] and r[1] <= hi; bad += not ok; print(("  " if ok else "X ") + "%-86s %+4.0f a %+4.0f mm" % (t, *r))
for h in "LR":
    for g in ("1Hand", "Handgun") if h == "L" else ("1Hand",):
        nm = {"1Hand": "1H", "Handgun": "Handgun"}[g]; walks = [os.path.basename(f)[:-2] for f in glob.glob(os.path.join(V.OUR, "TOC_Crutch_%s_*.X" % h)) if ("Walk" in f or "Strafe" in f) and ("Handgun" in f) == (g == "Handgun")]
        for w in walks:
            rs = [run(w, "TOC_Crutch_%s_IdleAim%s%s" % (h, g, a), "aim-strafe", "A_TOC_CrutchAimStrafe%s_%s" % (nm, h), h) for a in ("", "_Up45", "_Up75", "_Down", "_Down75")]
            show(w + " (mira a nivel)", rs[0], -20, 75); show("   ... mirando 45 y 75 grados arriba y abajo", (min(r[0] for r in rs), max(r[1] for r in rs)), -50, 130)
for f in sorted(glob.glob(os.path.join(V.OUR, "TOC_Crutch_L_Attack*.X"))):
    c = os.path.basename(f)[:-2]; hg = "Handgun" in c; show(c, run("TOC_Crutch_L_IdleAim" + ("Handgun" if hg else "1Hand") + ({"5": "_" + c.rsplit("_", 1)[1].replace("Down45", "Down")}.get(c[-1], "") if hg else ""), c, "ranged" if hg else "melee", "A_TOC_Crutch_HandgunDefault" if hg else ("A_TOC_Crutch_KnifeOnFloor" if "FloorStab" in c else "A_TOC_Crutch_1HOnFloor" if "Floor" in c else "A_TOC_Crutch_1HDefault"), "L"), -20, 20)
print(n, "combinaciones,", bad, "fuera de margen")
