import os, sys, json
import numpy as np
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, T); sys.argv = sys.argv[:1]
import pose_x as P
from render_icons import find_mesh
m = P.pzx.read_mesh(find_mesh(P.pzx.parse(os.path.join(P.RC.MOD, "models_X", "Prosthesis", "headCyberHand_R_M.X"))))
V = np.array(m["verts"], float); F = np.array([list(f) for f in m["faces"]], int); bone = [None] * len(V)
for sk in m["skin"]:
    for vi, w in zip(sk["indices"], sk["weights"]):
        if w > .5: bone[vi] = sk["bone"]
# componentes conexas soldando por posicion
key = {}; idx = np.array([key.setdefault(tuple(np.round(v, 5)), len(key)) for v in V]); par = list(range(len(key)))
def fd(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for f in F:
    a = fd(idx[f[0]])
    for j in f[1:]: par[fd(idx[j])] = a
comp = np.array([fd(i) for i in idx]); W = P.worlds_at(P.load_clip(os.path.join(P.ANIMS, "Bob", "Bob_Idle.X")), 0, False, use_bind=True)
for b in ("Bip01_R_Hand", "Bip01_R_Finger0", "Bip01_R_Finger1"): print(b, (W[b][3, :3] * 1000).round(1), "ejes", W[b][:3, :3].round(2).tolist())
for c in np.unique(comp):
    s = comp == c; v = V[s] * 1000; ct = v.mean(0); u, sv, vt = np.linalg.svd(v - ct, full_matrices=False); q = (v - ct) @ vt.T
    print(c, s.sum(), {bone[i] for i in np.where(s)[0]}, "c", ct.round(1), "ext", np.ptp(q, 0).round(1), "eje", vt[0].round(2), "uv", np.array(m["uvs"])[s].mean(0).round(2))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(21, 9))
for a, (i, j) in zip(ax, ((0, 1), (2, 1), (0, 2))):
    for c in np.unique(comp):
        s = comp == c; a.scatter(V[s, i] * 1000, V[s, j] * 1000, s=5); t = V[s].mean(0) * 1000; a.text(t[i], t[j], str(c), fontsize=8)
    a.axis("equal"); a.set_title("xyz"[i] + "xyz"[j])
plt.tight_layout(); plt.savefig(os.path.join(T, "out", "hero", "hand.png"), dpi=70)
