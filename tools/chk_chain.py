"""Dientes de la motosierra: (1) al final del paso cada diente cae sobre el siguiente, (2) sin el clip cuanto se separan de la espada con animaciones del juego."""
import os, sys, glob, numpy as np; MED = sys.argv[1]; sys.argv = sys.argv[:1]
import pose_x as P, saw_chain as SC, build_assets as BA
C = P.load_clip(os.path.join(MED, "anims_X", "Bob", "TOC_SawChain.X")); SKIN = ("Bip01_R_Forearm", *SC.BONES)
for sx in os.environ.get("SEX", "MF"):
    m = P.pzx.read_mesh(BA.find_mesh(P.pzx.parse(os.path.join(MED, "models_X", "Prosthesis", "headChainsaw_R_%s.X" % sx)))); V = np.hstack([np.array(m["verts"], float), np.ones((len(m["verts"]), 1))]); w = np.zeros((len(V), 4)); O = {}
    for k in m["skin"]: O[k["bone"]] = np.array(k["offset"], float).reshape(4, 4); w[k["indices"], SKIN.index(k["bone"])] = k["weights"]
    ti = w[:, 0] < .9999; pos = lambda W: sum(w[:, [i]] * (V @ O[b] @ W[b])[:, :3] for i, b in enumerate(SKIN)); rig = lambda W: (V @ O[SKIN[0]] @ W[SKIN[0]])[:, :3]
    W = P.worlds_at(P.load_clip(os.path.join(P.ANIMS, "Bob", "Bob_Idle.X")), 0, False); a, b = pos(SC.apply(W, C, 0))[ti], pos(SC.apply(W, C, .1247))[ti]; g = np.array([np.linalg.norm(a - q, axis=1).min() for q in b]) * 1000
    print(sx, "vertices de diente", ti.sum(), "suma pesos", w.sum(1).min().round(5), w.sum(1).max().round(5), "peso menor", w[w > 0].min().round(6), "| fase 0 vs rigido %.3f mm" % (np.abs(a - rig(W)[ti]).max() * 1000), "| empalme: mediana %.2f, p90 %.2f mm" % (np.median(g), np.percentile(g, 90)), "| avance medio %.1f mm" % (np.linalg.norm(b - a, axis=1).mean() * 1000)); worst = []
    for f in sorted(glob.glob(os.path.join(P.ANIMS, "Bob", "Bob_*.X")))[::int(os.environ.get("STEP", 12))]:
        try: c = P.load_clip(f); K = max(k[-1][0] for kk in c["keys"].values() for k in kk.values() if k); worst.append((max(np.linalg.norm(pos(q)[ti] - rig(q)[ti], axis=1).max() for q in (P.worlds_at(c, u * K, False) for u in (0, .3, .6, .9))) * 1000, os.path.basename(f)))
        except Exception as e: worst.append((0, "ERR %s %s" % (os.path.basename(f), e)))
    print("  sin el clip, desvio maximo en %d animaciones del juego:" % len(worst), [(round(x, 1), n) for x, n in sorted(worst)[-4:]], "mediana %.1f" % np.median([x for x, _ in worst]), [n for x, n in worst if n[:3] == "ERR"][:3])
