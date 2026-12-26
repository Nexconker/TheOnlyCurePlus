"""donde cae el encaje en la textura de cada pierna nueva: u del lado de afuera y filas (espacio 256) para que un sticker no se deforme. python sock_probe.py [media]"""
import sys, numpy as np, build_assets as BA, pzx, re, os
from concurrent.futures import ProcessPoolExecutor as PX
M = sys.argv[1] if len(sys.argv) > 1 else "../stage/TheOnlyCurePlus/42/media"
def one(a):
    t, lv, sd, sx = a; m = pzx.read_mesh(BA.find_mesh(pzx.parse("%s/models_X/Prosthesis/%sLeg%s_%s_%s.X" % (M, t, lv, sd, sx)))); V = np.array(m["verts"], float) * 1000; F = np.array([list(f) for f in m["faces"]]); U = np.array(m["uvs"], float)
    top = 72 / 512 if t == "cyber" else .25; q = U[F]; k = (q[:, :, 1] < top + 1e-4).all(1); P, Q = V[F[k]], q[k] * 256
    D1, D2, d1, d2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; ok = np.abs(det) > 1e-3; P, Q, D1, D2, d1, d2, det = (x[ok] for x in (P, Q, D1, D2, d1, d2, det))
    Tu = (D1 * d2[:, 1:] - D2 * d1[:, 1:]) / det[:, None]; Tv = (D2 * d1[:, :1] - D1 * d2[:, :1]) / det[:, None]; A = np.linalg.norm(np.cross(D1, D2), axis=1); lu, lv_ = np.linalg.norm(Tu, axis=1), np.linalg.norm(Tv, axis=1)
    c = P.mean(1); uc = Q.mean(1); s = np.sign(V[:, 0].mean()); o = c[:, [0, 2]] - c[:, [0, 2]].mean(0); di = np.array([s * .92, -.39]); w = np.maximum(0, (o @ di) / np.linalg.norm(o, axis=1)) ** 12 * A
    an = np.average(np.exp(2j * np.pi * uc[:, 0] / 256), weights=w); u0 = np.angle(an) / 2 / np.pi * 256 % 256; r = np.average(lu, weights=w) / np.average(lv_, weights=w)
    return "%-8s %-6s %s %s  u=%5.1f  v %4.1f-%4.1f  alto real %4.0f mm  50u -> %4.1f filas  giro %+.0f" % (t, lv or "calf", sd, sx, u0, Q[..., 1].min(), Q[..., 1].max(), np.ptp(P[..., 1]) * 1.75, 50 * r, np.sign(np.average(np.sign(det), weights=w)))
if __name__ == "__main__":
    L = [(t, lv, sd, sx) for t in ("peg", "mech", "medical", "cyber") for lv in ("Ankle", "", "Thigh") for sd in "LR" for sx in "MF"]
    with PX(6) as ex: print("\n".join(ex.map(one, L)))
