"""Borde del encaje de muslo de muy cerca, quieto y caminando. python export_thigh_zoom.py [etiqueta]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); TAG = sys.argv[1] if len(sys.argv) > 1 else "z"
exec(compile(open(os.path.join(HERE, "export_workshop33.py"), encoding="utf-8").read().split("# ---- héroe")[0], "ws33", "exec"))
P.OUT = os.path.join(HERE, "out", "scene_thigh"); os.makedirs(P.OUT, exist_ok=True); jobs = {}
W2 = clip_w("Bob_Walk.X", 0.75)
for t, sex, low in (("cyberLeg", "Female", "none"), ("pegLeg", "Male", "shorts")):
    for pn, W in (("rest", REST), ("w1", WALK), ("w2", W2)):
        n = "zz_%s_%s" % (t, pn); P.export(n, person(W, sex, leg=("L", "Thigh", t), lower=low))
        f = W["Bip01_L_Thigh"][3, :3] * .8 + W["Bip01_L_Calf"][3, :3] * .2
        for a in (200, 10): jobs["%s_%s_%d" % (TAG, n, a)] = [n, a, bl(f), 2.4, 8, "nocull"]
json.dump(jobs, open(os.path.join(P.OUT, "tomb_jobs.json"), "w"), indent=0)
