import os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s = open(os.path.join(T, "hero_art", "export_hero.py"), encoding="utf-8").read().split('W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0)')[0]
exec(compile(s, os.path.join(T, "hero_art", "x.py"), "exec"))
a = held("weapons/2handed/FireAxe.X", "weapons/2handed/FireAxe.png", {"Bip01_Prop1": np.eye(4)}); v = np.asarray(a["v"]) * 1000
print(v.min(0).round(1), v.max(0).round(1), len(v)); u = np.unique(v.round(1), axis=0); ax = int(np.argmax(np.ptp(v, 0)))
for q in u[np.argsort(u[:, ax])]: print(q)
