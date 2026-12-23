"""¿Asoma la piel por el encaje de muslo al andar/correr, o cruza el encaje el plano medio? 32 modelos x 13 posturas. python check_thigh_fit.py"""
import json, os, sys
src = open("measure_thigh.py", encoding="utf-8").read().split("for kind in (")[0]; exec(compile(src, "m", "exec"))
from collections import Counter; tot = bad = 0
for kind, d in (("van", "thigh_media"), ("tomb", "thigh_tomb_media")):
    for sex in ("Male", "Female"):
        b = BA.load_body(sex); b = T.tomb_only(b) if kind == "tomb" else b; V = np.array(b["verts"], float); wt = [sorted(w.items(), key=lambda t: -t[1])[:4] for w in b["weights"]]
        F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)], int); cen = V[F].mean(1); FT = json.load(open("out/fit_thigh.json"))[kind][sex]
        for side, o in (("L", 1), ("R", -1)):
            c = np.array(FT[side]["c"]); o = 1 if c[0] > 0 else -1; f = F[(cen[:, 0] * o > -.002) & (cen[:, 1] > .3) & (cen[:, 1] < .62)]; th = "Bip01_%s_Thigh" % side; sv, sf, sw, so = stump(kind, sex, side)
            f = f[[not any("Hand" in k or "arm" in k.lower() or "Finger" in k for i in t for k in b["weights"][i]) for t in f]]
            secs = []
            for W in POSES:
                M = np.linalg.inv(np.array(b["offsets"][th], float).reshape(4, 4) @ W[th]); g = lambda v, w, of: (np.c_[P.skin(v, w, of, W), np.ones(len(v))] @ M)[:, :3]
                v, q = g(V, wt, b["offsets"]), g(sv, sw, so); secs.append(np.array([np.maximum(section(v, f, y, c), section(q, sf, y, c)) for y in (.402, .41, .42, .435, .45, .465)]))
            for tier in ("pegLeg", "mechLeg", "medicalLeg", "cyberLeg"):
                m = P.pzx.read_mesh(P.find_mesh(P.pzx.parse("out/%s/models_X/Prosthesis/%sThigh_%s_%s.X" % (d, tier, side, sex[0])))); mv = np.array(m["verts"], float); mf = np.array([list(x) for x in m["faces"]], int)
                S = np.array([section(mv, mf, y, c) for y in (.402, .41, .42, .435, .45, .465)]); w = (DX * o + 1) / 2; w = w * w * (3 - 2 * w); brim = .424 + .05 * w - .004 * np.maximum(0, DZ) ** 2; has = (S > .02) & (np.array([.402, .41, .42, .435, .45, .465])[:, None] < brim - .004)
                worst = max(((s - S)[has]).max() for s in secs) * 1750; n = sum(((s - S)[has] > .0006).sum() for s in secs) / (has.sum() * len(secs)); mid = (mv[mv[:, 1] > .39][:, 0] * o).min() * 1750
                tot += 1; no = n > .004 or mid < -4; bad += no; print("MAL" if no else "OK ", kind, sex, side, tier, "asoma %.2f %% (max %.1f mm)" % (n * 100, worst), "plano medio %.0f mm" % mid)
print(tot, "modelos, mal:", bad)
