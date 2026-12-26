"""3.6.0: donde cae el encaje de los brazos en la textura: hacia donde mira u=190 (izq) / 66 (der), filas utiles y proporcion. python arm_sock_probe.py MEDIA"""
import sys, numpy as np, build_assets as BA, pzx, os
from concurrent.futures import ProcessPoolExecutor as PX
M = sys.argv[1]
def one(a):
    t, lv, sd, sx = a; m = pzx.read_mesh(BA.find_mesh(pzx.parse("%s/models_X/Prosthesis/base%s%s_%s_%s.X" % (M, t, lv, sd, sx)))); V = np.array(m["verts"], float) * 1750; F = np.array([list(f) for f in m["faces"]]); U = np.array(m["uvs"], float)
    top = (72 / 512 if t == "Cyber" else .25); q = U[F]; k = (q[:, :, 1] < top + 1e-4).all(1); P, Q = V[F[k]], q[k] * 256
    D1, D2, d1, d2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; N = np.cross(D1, D2); A = np.linalg.norm(N, axis=1); ok = (np.abs(det) > 1e-3) & (A > 1e-3); P, Q, D1, D2, d1, d2, det, N, A = (x[ok] for x in (P, Q, D1, D2, d1, d2, det, N, A))
    Tu = (D1 * d2[:, 1:] - D2 * d1[:, 1:]) / det[:, None]; Tv = (D2 * d1[:, :1] - D1 * d2[:, :1]) / det[:, None]; lu, lv_ = np.linalg.norm(Tu, axis=1), np.linalg.norm(Tv, axis=1); u0 = 190 if sd == "L" else 66; c = Q.mean(1); du = np.abs((c[:, 0] - u0 + 128) % 256 - 128); s = du < 20
    w = A * s; n = (N / A[:, None] * w[:, None]).sum(0); n /= np.linalg.norm(n); h = np.histogram(c[s, 1], bins=16, range=(0, 64), weights=A[s])[0]; out = [i * 4 for i in range(16) if h[i] > 25]
    return "%-6s %-5s %s %s mira(%+.2f %+.2f %+.2f) filas %2.0f-%2.0f ocupadas %s ancho 46u=%3.0fmm 50u->%4.1f filas giro %+.0f" % (t, lv, sd, sx, *n, Q[s][..., 1].min(), Q[s][..., 1].max(), (out[0], out[-1] + 4) if out else None, 46 * np.average(lu, weights=w), 50 * np.average(lu, weights=w) / np.average(lv_, weights=w), np.sign(np.average(np.sign(det), weights=w)))
if __name__ == "__main__":
    L = [(t, lv, sd, sx) for t in ("Wood", "Scrap", "Mech", "Med", "Cyber") for lv in ("Wrist", "", "Upper") for sd in "LR" for sx in "MF"]
    with PX(6) as ex: print("\n".join(ex.map(one, L)))
