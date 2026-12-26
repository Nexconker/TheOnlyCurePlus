"""3.6.0: caras de los brazos cuyo sentido no coincide con su normal (el juego no las dibujaria: GL_CULL_FACE). Se les pone una gemela al reves. python double_flipped.py ENTRADA SALIDA"""
import sys, json, glob, os, numpy as np
a, b = sys.argv[1:3]; os.makedirs(b, exist_ok=True); tot = 0; nf = 0
for p in glob.glob(a + "/*.json"):
    j = json.load(open(p)); V, N = np.array(j["verts"], float), np.array(j["normals"], float); s = np.zeros(len(j["faces"]))
    for i, f in enumerate(j["faces"]): q = V[f]; g = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1)); l = np.linalg.norm(g); s[i] = g @ N[f].mean(0) / l if l > 1e-12 else 0
    m = np.sign(np.median(s)); bad = [i for i in range(len(s)) if s[i] * m < -1e-3]
    if not bad: continue
    for i in bad:
        f = j["faces"][i]; k = len(j["verts"])
        for key in ("verts", "uvs", "bones"): j[key] += [j[key][x] for x in f]
        j["normals"] += [[-c for c in j["normals"][x]] if False else j["normals"][x] for x in f]; j["faces"].append(list(range(k, k + len(f)))[::-1])
    json.dump(j, open(os.path.join(b, os.path.basename(p)), "w")); tot += len(bad); nf += 1
print(nf, "archivos,", tot, "caras")
