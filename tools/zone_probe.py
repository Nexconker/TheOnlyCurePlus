"""cuantos mm mide una unidad de u y una fila (espacio 256, atlas de 512) en las zonas de muslo y espinilla. python zone_probe.py CARPETA_JSON"""
import sys, os, re, json, numpy as np
from lowpoly_kit import ZONE_R, ZONE_T
for f in sorted(os.listdir(sys.argv[1])):
    m = re.match(r"(peg|medical|cyber)Leg(|Thigh)_([LR])_([MF])\.json$", f)
    if not m: continue
    d = json.load(open(os.path.join(sys.argv[1], f))); V = np.array(d["verts"]) * 1000; F = np.array(d["faces"]); U = np.array(d["uvs"]) * [256, 512]
    for z, tc in (("shin", 305), ("thigh", 146)):
        r0, r1 = ZONE_R[z]; a, b = ZONE_T[z]; q = U[F]; k = (q[:, :, 1] >= r0).all(1) & (q[:, :, 1] <= r1).all(1); row = r0 + (tc - a) / (b - a) * (r1 - r0); uc = 166 if m[3] == "L" else 90
        if not k.any(): continue
        P, Q = V[F[k]], q[k]; D1, D2, d1, d2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; ok = np.abs(det) > 1e-3; P, Q, D1, D2, d1, d2, det = (x[ok] for x in (P, Q, D1, D2, d1, d2, det))
        lu = np.linalg.norm((D1 * d2[:, 1:] - D2 * d1[:, 1:]) / det[:, None], axis=1); lv = np.linalg.norm((D2 * d1[:, :1] - D1 * d2[:, :1]) / det[:, None], axis=1); c = Q.mean(1); w = np.abs(det) * np.exp(-((c[:, 0] - uc) / 22) ** 2 - ((c[:, 1] - row) / 14) ** 2)
        u, v = np.average(lu, weights=w), np.average(lv, weights=w); g = P.mean(1); o = np.average(g, axis=0, weights=w); print("%-22s %-5s caras %3d  fila %3d  u %.2f mm  fila %.2f mm | 66 mm = %2.0f u x %2.0f filas(512) | afuera %+.0f delante %+.0f giro %+d" % (f[:-5], z, k.sum(), row, u * 1.75, v * 1.75, 66 / u / 1.75, 66 / v / 1.75, o[0], -o[2], np.sign(np.average(np.sign(det), weights=w))))
