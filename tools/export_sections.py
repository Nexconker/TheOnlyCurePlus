"""Secciones REALES del brazo (corte exacto de la malla, perpendicular al hueso, cada 2.5 mm) para lowpoly_arms.py.
Los "rings" de fit.json suman los vertices de una franja y salen hasta 25 mm mas anchos que la carne: con ellos el brazo se veia hinchado.
Uso: python export_sections.py  -> out/sect.json y out/sect_tomb.json : cuerpo/lado/tramo -> {t_mm: [[f, d], ...] cada 5 grados}"""
import sys, os, json
sys.argv = sys.argv[:1]
import numpy as np, build_assets as BA
from export_fit_tomb_shim import tomb_only
def section(V, F, src, t):
    o = np.array(src["o"]); B = np.array([src["axis"], src["front"], src["down"]]); q = ((V - o) @ B.T * 1000)[F]; s = q[:, :, 0] - t; seg = []
    for i in range(3):
        j = (i + 1) % 3; m = s[:, i] * s[:, j] < 0; u = np.where(m, s[:, i] / np.where(m, s[:, i] - s[:, j], 1), np.nan)[:, None]; seg.append(np.where(m[:, None], (q[:, i] + (q[:, j] - q[:, i]) * u)[:, 1:], np.nan))
    S = np.stack(seg, 1); ok = (~np.isnan(S[:, :, 0])).sum(1) == 2; P = [r[~np.isnan(r[:, 0])] for r in S[ok]]
    if not P: return None
    P = np.array(P); P = P[np.abs(P).max((1, 2)) < 95]
    if len(P) < 3: return None
    pts = np.vstack([P[:, 0] * (1 - w) + P[:, 1] * w for w in np.linspace(0, 1, 12)]); c = (pts.max(0) + pts.min(0)) / 2; an = np.degrees(np.arctan2(pts[:, 0] - c[0], -(pts[:, 1] - c[1]))) % 360; r = np.hypot(*(pts - c).T); g = np.arange(0, 360, 5); R = np.full(72, np.nan)
    for k in g // 5: m = np.abs((an - k * 5 + 180) % 360 - 180) <= 2.5; R[k] = r[m].max() if m.any() else np.nan
    ok = ~np.isnan(R); R = np.interp(g, g[ok], R[ok], period=360); a = np.radians(g); return np.stack([c[0] + np.sin(a) * R, c[1] - np.cos(a) * R], 1).round(2).tolist()
if __name__ == "__main__":
    for tomb in (False, True):
        fit = json.load(open("out/fit_tomb.json" if tomb else "out/fit.json", encoding="utf-8")); out = {}
        for sex in ("Male", "Female"):
            b = BA.load_body(sex); b = tomb_only(b) if tomb else b; V = np.array(b["verts"], float)
            for side in "RL":
                a = fit["bodies"][sex]["arms"][side]
                for part, src, bones, t1 in (("fore", a, BA.ARM_BONES[side], 160), ("upper", a["upper"], ["Bip01_%s_UpperArm" % side], a["upper"]["len"] * 1000 + 5)):
                    F = np.array(BA._limb_mesh(b, bones, side)[1]); d = {}
                    for t in np.arange(-22.5, t1, 2.5):
                        s = section(V, F, src, t + .013)
                        if s: d["%.1f" % t] = s
                    out["%s/%s/%s" % (sex, side, part)] = d
        json.dump(out, open("out/sect_tomb.json" if tomb else "out/sect.json", "w"))
        for k, d in out.items(): print("tomb" if tomb else "vanilla", k, len(d), *["%s:%.0fx%.0f" % (t, *np.ptp(np.array(d[t]), 0)) for t in ("-20.0", "0.0", "20.0", "40.0", "60.0", "90.0", "120.0", "140.0") if t in d])
