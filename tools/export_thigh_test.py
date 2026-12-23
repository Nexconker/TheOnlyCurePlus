"""Prótesis de muslo de cerca (frente, 3/4, lado, atrás), con y sin pantalón corto. python export_thigh_test.py [etiqueta]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); TAG = sys.argv[1] if len(sys.argv) > 1 else "a"
exec(compile(open(os.path.join(HERE, "export_workshop33.py"), encoding="utf-8").read().split("# ---- héroe")[0], "ws33", "exec"))
P.OUT = os.path.join(HERE, "out", "scene_thigh"); os.makedirs(P.OUT, exist_ok=True); jobs = {}
f = REST["Bip01_L_Thigh"][3, :3] * .45 + REST["Bip01_L_Calf"][3, :3] * .55
for t in ("pegLeg", "mechLeg", "medicalLeg", "cyberLeg"):
    for sex in ("Male", "Female"):
        n = "%s_%s" % (t, sex); P.export(n, person(REST, sex, leg=("L", "Thigh", t), lower="shorts" if sex == "Male" else "none", hair=("Bob", (34, 26, 22)) if sex == "Female" else ("Short", (40, 30, 24))))
        for a in ((180, 90) if sex == "Male" else (180, 0)): jobs["%s_%s_%d" % (TAG, n, a)] = [n, a, bl(f, .3), 4.2, 5, "nocull"]
json.dump(jobs, open(os.path.join(P.OUT, "tomb_jobs.json"), "w"), indent=0)
