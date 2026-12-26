"""3.6.0: piezas low-poly de caras planas para las protesis (el estilo de la portada, hero_art/low_*.py) y su atlas de pixeles. Sin Blender.
Marco local del brazo en milesimas de unidad (1 = 0.001 u, casi 2 mm): t a lo largo (hacia la mano), f = lado del pulgar, d = palma.
Angulos th en grados: 0 = dorso, 90 = pulgar, 180 = palma. Cada cara lleva sus vertices (normales planas) y un tono del atlas segun lo
tapada que este (columnas: canto, normal, sombra, hueco), que en el juego hace de oclusion."""
import json, os, zlib, numpy as np
A = lambda *v: np.array(v, float); un = lambda v: v / (np.linalg.norm(v) or 1); PX = 2.5
# ---------------------------------------------------------------- atlas: material -> (fila0, fila1) en pixeles
def rows(h0, *L):
    o, y = {}, h0
    for m, h in L: o[m] = (y, y + h); y += h
    return o, y
ATLAS = {}
def atlas(name, size, sock, *L): r, y = rows(sock, *L); assert y == size[1], (name, y); ATLAS[name] = dict(size=size, sock=(0, sock), rows=r)
atlas("pegArm", (256, 256), 64, ("wooda", 46), ("woodb", 50), ("leather", 18), ("black", 14), ("iron", 18), ("steel", 14), ("brass", 12), ("rope", 20))
_scrap = (("steel", 36), ("steelb", 32), ("rust", 24), ("iron", 24), ("leather", 14), ("black", 14), ("brass", 12), ("tape", 16), ("chrome", 20))
atlas("knifeArm", (256, 256), 64, *_scrap); atlas("hookArm", (256, 256), 64, *_scrap)
atlas("normalArm", (256, 256), 64, ("steel", 64), ("iron", 40), ("black", 24), ("brass", 16), ("hose", 16), ("leather", 16), ("chrome", 16))
atlas("medicalArm", (256, 256), 64, ("poly", 96), ("grey", 32), ("black", 24), ("steel", 20), ("rubber", 12), ("nail", 8))
ATLAS["mechLeg"] = dict(ATLAS["normalArm"])                      # piernas: las mismas franjas que su brazo
# muslo y espinilla con sitio propio en la textura (UV cilindrica, sin repetir) para poder pegar stickers ahi: t de la pierna -> filas
ZONE_T = dict(shin=(240., 424.), thigh=(102., 216.)); ZONE_R = dict(shin=(64, 192), thigh=(192, 320))
def zoned(name, *L): r, y = rows(320, *L); assert y == 512, (name, y); ATLAS[name] = dict(size=(256, 512), sock=(0, 64), rows=r, zones=ZONE_R)
zoned("pegLeg", ("wooda", 46), ("woodb", 50), ("leather", 18), ("black", 14), ("iron", 18), ("steel", 14), ("brass", 12), ("rope", 20))
zoned("medicalLeg", ("poly", 96), ("grey", 32), ("black", 24), ("steel", 20), ("rubber", 12), ("nail", 8))
zoned("cyberLeg", ("white", 72), ("dark", 38), ("black", 42), ("gold", 24), ("olive", 16))
atlas("cyberArm", (256, 512), 72, ("white", 164), ("dark", 71), ("black", 103), ("gold", 51), ("olive", 51))      # mismas franjas que antes: la pierna cyber usa este atlas
atlas("chainsawArm", (256, 256), 0, ("orange", 88), ("white", 14), ("steel", 48), ("iron", 32), ("black", 32), ("brass", 10), ("hose", 8), ("chrome", 12), ("hide", 12))

class Model:
    def __init__(s, atl): s.atl, s.parts, s.smooth = atl, [], False
    def add(s, name, mat, bone, V, F, W=None, cap=(), sock=None):
        """V local->mundo ya aplicado; F caras; cap: caras solo para orientar; sock: (u0..u1, v0..v1) por cara, UV cilindrica del encaje"""
        V = np.array(V, float); s.parts.append(dict(name=name, mat=mat, bone=bone, V=V, F=[list(f) for f in F], cap=[list(f) for f in cap], sock=sock, smooth=s.smooth and mat in ("poly", "rubber")))
    def build(s, path, only=None, ao=True):
        P = [p for p in s.parts if only is None or p["name"].startswith(only)]; at = ATLAS[s.atl]; TW, TH = at["size"]; cw = TW // 4; faces = []
        for p in P:
            V, c, vol = p["V"], p["V"].mean(0), 0
            for f in p["F"] + p["cap"]:
                q = V[f] - c
                for i in range(1, len(f) - 1): vol += q[0] @ np.cross(q[i], q[i + 1])
            for k, f in enumerate(p["F"]):
                q = V[f]; uv = None if p["sock"] is None else np.array(p["sock"][k]) if p["sock"][k] is not None else None
                if vol < 0: q = q[::-1]; uv = None if uv is None else uv[::-1]
                n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)); ar = np.linalg.norm(n) / 2
                if ar < .02: continue
                faces.append((p, k, q, un(n), ar, uv))
        soft = {}
        for p, k, q, n, ar, uv in faces:
            if p["smooth"]: [soft.setdefault((id(p), *np.round(v, 2)), []).append(n * ar) for v in q]
        occ = _ao(faces) if ao and faces else np.zeros(len(faces)); Vo, No, UV, Fo, Wo = [], [], [], [], []
        hid = _hidden(faces, occ) if ao and faces else np.zeros(len(faces), bool)
        for (p, k, q, n, ar, uv), oc, hd in zip(faces, occ, hid):
            if hd: continue                                       # cara interior que no se ve desde ningun lado
            b0 = len(Vo)
            if uv is None:
                r0, r1 = at["rows"][p["mat"]]; e = np.roll(q, -1, 0) - q; ed = un(e[np.argmax(np.linalg.norm(e, axis=1))]); w = np.cross(n, ed); a, b = (q - q[0]) @ ed / PX, (q - q[0]) @ w / PX; a -= a.min(); b -= b.min()
                h = zlib.crc32(("%s.%d" % (p["name"], k)).encode()); hh = r1 - r0 - 2; ww = cw - 2; a *= min(1, ww / max(a.max(), 1e-6)); b *= min(1, hh / max(b.max(), 1e-6))
                thin = b.max() * PX < 1.5; col = 1 if p["smooth"] or p["name"] in ("casing", "peg_pole", "tpalo") else 3 if oc > .72 else 2 if oc > .46 else 0 if thin and oc < .4 else 1
                a = a + col * cw + 1 + (h % 997) / 997 * (ww - a.max()); b = b + r0 + 1 + (h // 997 % 991) / 991 * (hh - b.max()); uv = np.stack([a / TW, b / TH], 1)
            else: s0, s1 = at["zones"][p["zone"]] if p.get("zone") else at["sock"]; uv = np.stack([uv[:, 0], (s0 + .5 + uv[:, 1] * (s1 - s0 - 1)) / TH], 1)
            for v, t in zip(q, uv): Vo.append([round(x / 1000, 5) for x in v]); g = n if not p["smooth"] else un(sum(m for m in soft[(id(p), *np.round(v, 2))] if un(m) @ n > .55)); No.append([round(x, 4) for x in g]); UV.append([round(float(x), 5) for x in t]); Wo.append(p["wt"][tuple(np.round(v, 3))] if "wt" in p else p["bone"])
            for i in range(1, len(q) - 1): Fo.append([b0, b0 + i, b0 + i + 1])
        for r in getattr(s, "raw", []) if only is None else []:
            b0 = len(Vo); Vo += r["verts"]; No += r["normals"]; UV += r["uvs"]; Fo += [[b0 + i for i in f] for f in r["faces"]]; Wo += [r["bone"]] * len(r["verts"])
        json.dump(dict(verts=Vo, normals=No, uvs=UV, faces=Fo, bones=Wo), open(path, "w")); return len(Vo), len(Fo)

_g = (np.sqrt(5) - 1) / 2; _i = np.arange(26); _z = 1 - (_i + .5) / 26; _r = np.sqrt(1 - _z ** 2); HEMI = np.stack([_r * np.cos(2 * np.pi * _g * _i), _r * np.sin(2 * np.pi * _g * _i), _z], 1)
def _ao(faces, reach=26.):
    T = [(q[0], q[i], q[i + 1]) for _, _, q, *_ in faces for i in range(1, len(q) - 1)]; a, b, c = (np.array(x) for x in zip(*T)); e1, e2 = b - a, c - a; out = np.zeros(len(faces))
    for j, (p, k, q, n, ar, uv) in enumerate(faces):
        o = q.mean(0); o = o + n * (.35 + ((q - o) @ n).max()); x = un(np.cross(n, A(.31, .52, .79))); D = HEMI @ np.array([x, np.cross(n, x), n]); near = np.linalg.norm((a + b + c) / 3 - o, axis=1) < reach + 45; E1, E2, S = e1[near], e2[near], o - a[near]
        P = np.cross(D[:, None], E2[None]); det = (P * E1[None]).sum(-1); inv = 1 / np.where(abs(det) < 1e-9, 1e9, det); u = (P * S[None]).sum(-1) * inv; Q = np.cross(S, E1); v = (D[:, None] * Q[None]).sum(-1) * inv; t = (E2 * Q).sum(-1)[None] * inv
        out[j] = (((u > 0) & (v > 0) & (u + v < 1) & (t > .05) & (t < reach) & (abs(det) > 1e-9)).any(1) * HEMI[:, 2]).sum() / HEMI[:, 2].sum()
    return out

def _hidden(faces, occ, reach=70.):
    """caras tapadas del todo por piezas del MISMO hueso (al doblar no se destapan): ni desde el centro ni desde cerca de cada esquina sale un rayo"""
    out = np.zeros(len(faces), bool); by = {}
    for p, _, q, *_ in faces: by.setdefault(p["bone"], []).extend((q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1))
    by = {b: tuple(np.array(x) for x in zip(*T)) for b, T in by.items()}
    for j in np.nonzero(occ > .9)[0]:
        p, k, q, n, ar, uv = faces[j]; a, b, c = by[p["bone"]]; e1, e2 = b - a, c - a; m = q.mean(0); x = un(np.cross(n, A(.31, .52, .79))); D = HEMI @ np.array([x, np.cross(n, x), n]); ok = True
        for o in [m] + [m + (v - m) * .92 for v in q]:
            o = o + n * .05; near = np.linalg.norm((a + b + c) / 3 - o, axis=1) < reach + 45; E1, E2, S = e1[near], e2[near], o - a[near]; P = np.cross(D[:, None], E2[None]); det = (P * E1[None]).sum(-1); inv = 1 / np.where(abs(det) < 1e-9, 1e9, det); u = (P * S[None]).sum(-1) * inv; Q = np.cross(S, E1); v = (D[:, None] * Q[None]).sum(-1) * inv; t = (E2 * Q).sum(-1)[None] * inv
            if not ((u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > .01) & (t < reach) & (abs(det) > 1e-9)).any(1).all(): ok = False; break
        out[j] = ok
    return out

def corners(env, n, ph): return list(env.va) if n == 12 and not ph and hasattr(env, "va") else [ph + 360 / n * k for k in range(n)]
def ringof(env, t, off, n, ph): return env.ring(t, off) if n == 12 and not ph and hasattr(env, "ring") else [env.P(t, a, off) for a in corners(env, n, ph)]
class Frame:
    """Marco de un tramo del brazo sobre los datos de fit.json; todo lo que se construye va en local (t, f, d)."""
    def __init__(s, M, src, bone, shift=lambda t: 0.):
        s.M, s.bone = M, bone; s.o = np.array(src["o"], float) * 1000; s.B = np.array([src["axis"], src["front"], src["down"]], float); s.src = src; s.shift = shift; s.keys = sorted(float(k) for k in src["rings"])
        z = A(0, 0, 1); ax = s.B[0]; ux = un(z - ax * (z @ ax)); w = np.cross(ax, ux); s.uang = lambda th: (np.arctan2((np.sin(np.radians(th)) * s.B[1] - np.cos(np.radians(th)) * s.B[2]) @ w, (np.sin(np.radians(th)) * s.B[1] - np.cos(np.radians(th)) * s.B[2]) @ ux) / (2 * np.pi)) % 1.0
    scale = None                                                  # (t0, k): cabezales, a escala desde la montura
    def W(s, V):
        V = np.array(V, float)
        if s.scale: V = (V - A(s.scale[0], 0, 0)) * s.scale[1] + A(s.scale[0], 0, 0)
        return s.o + V @ s.B
    def L(s, p): return s.B @ (np.array(p, float) * 1000 - s.o)
    def body(s, t):                                               # contorno del cuerpo en t: puntos (f, d)
        if "sect" in s.src:                                       # corte real de la malla (export_sections.py), no el anillo de fit.json
            S = s.src["sect"]; ks = s.__dict__.setdefault("_sk", sorted(float(q) for q in S)); k = min(ks, key=lambda q: abs(q - t)); P = np.array(S["%.1f" % k], float); w = s.shift(t)
            if w: R_ = s.src["rings"]; dc = R_["%.3f" % min((float(q) for q in R_), key=lambda q: abs(q * 1000 - t))].get("dc"); P = P - (s.B @ np.array(dc) * 1000)[1:] * w if dc else P
            return P
        k = min(s.keys, key=lambda q: abs(q * 1000 - t)); r = s.src["rings"]["%.3f" % k if "%.3f" % k in s.src["rings"] else "%.3f" % (k + 0.)]; P = np.array(r["pts"], float); w = s.shift(t)
        if w and "dc" in r: P = P - np.array(r["dc"]) * w
        return (np.array([s.L(p) for p in P]))[:, 1:]
    # ---- primitivas
    def add(s, name, mat, V, F, bone=None, cap=(), sock=None): s.M.add(name, mat, bone or s.bone, s.W(V), F, cap=cap, sock=sock)
    def loft(s, name, mat, rings, caps=(1, 1), bone=None, sock=None):
        n = len(rings[0]); V = [p for r in rings for p in r]; F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rings) - 1) for k in range(n)]
        C = [list(range(n))[::-1], [(len(rings) - 1) * n + k for k in range(n)]]; keep = [c for c, y in zip(C, caps) if y]; s.add(name, mat, V, F + keep, bone, [c for c, y in zip(C, caps) if not y], None if sock is None else sock + [None] * len(keep))
    TINY = 3.6                                                    # piezas de menos de ~6 mm: forma simple (el juego no da para ver mas y pesan igual)
    def bar(s, name, mat, o, F, secs, caps=(1, 1), bone=None):
        q = max(min(x[1], x[2]) for x in secs) <= s.TINY; f = (lambda w, h, c: [(w, -h), (w, h), (-w, h), (-w, -h)]) if q else oct_      # el mismo sentido de giro que oct_
        s.loft(name, mat, [[o + F.T @ A(t, u + du, v + dv) for u, v in f(w, h, c)] for t, w, h, c, du, dv in secs], caps, bone)
    def cyl(s, name, mat, o, F, t0, t1, r, n=10, b=.8, caps=(1, 1), bone=None):
        if r <= s.TINY: b, n = 0, min(n, 6)
        S = ((t0, r - b), (t0 + b, r), (t1 - b, r), (t1, r - b)) if b else ((t0, r), (t1, r)); s.loft(name, mat, [ngon(o, F, t, q, n) for t, q in S], caps, bone)
    def bolt(s, name, mat, c, ax, h, r, n=6, bone=None, sink=1.): ax = un(ax); x = un(np.cross(ax, A(.3, .5, .81))); s.cyl(name, mat, c, np.array([ax, x, np.cross(ax, x)]), -sink, h, r, n, 0, (0, 1), bone)
    def tube(s, name, mat, P, R, n=6, caps=(0, 0), bone=None, up=A(.2, .1, 1.)):
        P = [np.array(p, float) for p in P]; rs = []; n = min(n, 4) if np.max([np.max(q) for q in (R if isinstance(R, (list, tuple)) else [R])]) <= s.TINY / 3 else n; R = R if isinstance(R, (list, tuple)) else [R] * len(P)
        for i, (p, r) in enumerate(zip(P, R)): ra, rb = r if isinstance(r, tuple) else (r, r); t = un(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); b1 = un(np.cross(t, up)); b2 = np.cross(b1, t); rs.append([p + b1 * np.cos(2 * np.pi * (k + .5) / n) * ra + b2 * np.sin(2 * np.pi * (k + .5) / n) * rb for k in range(n)])
        s.loft(name, mat, rs, caps, bone)
    def ball(s, name, mat, c, r, n=10, m=5, bone=None, ax=A(1, 0, 0)):
        x = un(np.cross(ax, A(.3, .5, .81))); F = np.array([ax, x, np.cross(ax, x)]); s.loft(name, mat, [ngon(c, F, -r * np.cos(np.pi * (j + .5) / m), r * np.sin(np.pi * (j + .5) / m), n) for j in range(m)], (1, 1), bone)
    # ---- piezas alrededor de un contorno (env)
    def wrap(s, name, mat, env, S, n=12, ph=0, caps=(0, 0), sock=False, bone=None):  # S: (t, resalte)
        TH = corners(env, n, ph); R = [ringof(env, t, off, n, ph) for t, off in S]; uv = None
        if sock:
            t0, t1 = S[0][0], S[-1][0]; uv = []
            for (ta, _), (tb, _) in zip(S, S[1:]):
                for k in range(n):
                    a, b = s.uang(TH[k]), s.uang(TH[(k + 1) % n]); a, b = (a, b) if abs(b - a) < .5 else (a if a > .5 else 1., 1. if a > .5 else b); va, vb = (ta - t0) / (t1 - t0), (tb - t0) / (t1 - t0); uv.append([(a, va), (b, va), (b, vb), (a, vb)])
        s.loft(name, mat, R, caps, bone, uv)
    def hoop(s, name, mat, env, t0, t1, off, th=2.6, n=12, ph=0, b=.7, bone=None):   # aro hueco
        TH = corners(env, n, ph); R = [ringof(env, t, o, n, ph) for t, o in ((t0, off - b), (t0 + b, off), (t1 - b, off), (t1, off - b), (t1, off - th), (t0, off - th))]; m = len(R); V = [p for r in R for p in r]
        s.add(name, mat, V, [[i * n + k, i * n + (k + 1) % n, (i + 1) % m * n + (k + 1) % n, (i + 1) % m * n + k] for i in range(m) for k in range(n)], bone)
    def plate(s, name, mat, env, t0, t1, a0, a1, off, th=2.2, seg=2, b=1.1, ts=(), bone=None):      # chapa curva con cantos matados
        T = sorted({round(x, 2) for x in [t0, t0 + b, t1 - b, t1] + [x for x in [*ts, *getattr(env, "ts", ())] if t0 + b + 2 < x < t1 - b - 2]}); R = []; da = np.degrees(b / 24.); g = [a0, a0 + da] + [x + y for y in (-360, 0, 360) for x in corners(env, 12, 0) if a0 + da + 3 < x + y < a1 - da - 3] + [a1 - da, a1]; N = len(g) - 1
        if t1 - t0 <= 4 or a1 - a0 <= 14:                         # chapita: cuatro caras sin canto
            g = [a0] + g[2:-2] + [a1]; T = [t0] + T[2:-2] + [t1]; s.loft(name, mat, [[env.P(t, a, off) for a in g] + [env.P(t, a, off - th) for a in (g[-1], g[0])] for t in T], (1, 1), bone); return
        for i, t in enumerate(T):
            e = i in (0, len(T) - 1); hi = off - (b * .8 if e else 0); R.append([env.P(t, a, hi - (b * .8 if k in (0, N) and not e else 0)) for k, a in enumerate(g)] + [env.P(t, a, off - th) for a in g[::-1]])
        s.loft(name, mat, R, (1, 1), bone)
    def strip(s, name, mat, env, S, hw, th, bone=None, caps=(1, 1)):                             # pletina: S = (th, t, resalte)
        R = []; S = sorted(S, key=lambda x: x[1]) if hasattr(env, "ts") else S
        if hasattr(env, "ts"): S = sorted(S + [(S[0][0], x, S[0][2]) for x in env.ts if S[0][1] + 2 < x < S[-1][1] - 2 and all(abs(x - y[1]) > 2 for y in S)], key=lambda x: x[1])
        for a, t, o in S: c = env.P(t, a, o); nn = A(0, np.sin(np.radians(a)), -np.cos(np.radians(a))); tt = A(0, np.cos(np.radians(a)), np.sin(np.radians(a))); R.append([c + tt * x * hw + nn * y for x, y in ((-1, 0), (-1, th), (1, th), (1, 0)) if hw <= 1.5] or [c + tt * x * hw + nn * y for x, y in ((-1, 0), (-1, th * .65), (-.72, th), (.72, th), (1, th * .65), (1, 0))])
        s.loft(name, mat, R, caps, bone)
    def strap(s, env, t0, t1, off, mat="black", metal="brass", a=20, bone=None):          # correa con hebilla
        s.wrap("strapx%d" % t0, mat, env, ((t0, -.4), (t0 + .5, off), (t1 - .5, off), (t1, -.4)), bone=bone); w = (t1 - t0) / 2; tm = (t0 + t1) / 2
        s.plate("buckle%d" % t0, metal, env, t0 - 1.4, t1 + 1.4, a - 9, a + 9, off + 1.6, 2.4, 1, .7, bone=bone); s.plate("buckleh%d" % t0, mat, env, tm - w * .55, tm + w * .55, a - 5, a + 5, off + 2.0, 1, 1, .3, bone=bone)
def oct_(w, h, c): return [(w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h)]
class Box:                                                      # seccion constante de rectangulo muy redondeado (la muneca de las manos)
    def __init__(s, a, b, p=3.4): s.a, s.b, s.p = a, b, p; s.va = [q + d for q in (0, 90, 180, 270) for d in ((-22, 0, 22) if q % 180 == 0 else (-33, 0, 33))]; s.va = sorted(x % 360 for x in s.va)
    def P(s, t, th, off=0.): a = np.radians(th); r = (abs(np.sin(a) / s.a) ** s.p + abs(np.cos(a) / s.b) ** s.p) ** (-1 / s.p) + off; return A(t, np.sin(a) * r, -np.cos(a) * r)
def ngon(o, F, t, r, n, ph=.5): ra, rb = r if isinstance(r, tuple) else (r, r); return [o + F.T @ A(t, ra * np.cos(2 * np.pi * (k + ph) / n), rb * np.sin(2 * np.pi * (k + ph) / n)) for k in range(n)]

_N = np.stack([np.sin(np.radians(np.arange(0, 360, 30))), -np.cos(np.radians(np.arange(0, 360, 30)))], 1)     # normales de las 12 caras (0 = dorso)
class Skin:
    """Funda de 12 caras tangentes a la carne entre las t dadas, con holgura cl. La seccion del cuerpo es casi un rectangulo: con las esquinas a angulos fijos el
    encaje salia hasta 13 mm mas ancho; con las caras a angulos fijos queda cenido y ninguna corta la piel."""
    clip = None                                                   # (Frame, holgura): ninguna esquina se aleja de la carne mas que eso (tobillo de mujer: salia un pico atras)
    def __init__(s, fr, ts, cl):
        s.ts = np.array(ts, float); sup = lambda t: (fr.body(t) @ _N.T).max(0) + (cl(t) if callable(cl) else cl); s.H = np.array([sup(t) for t in ts]); T = [(t, sup(t)) for t in np.arange(ts[0], ts[-1] + .1, 2.5)]
        for _ in range(12):                                         # lo que falte entre dos anillos se reparte entre ellos, cara a cara
            for t, h in T: i, w = s._i(t); g = np.maximum(0, h - s.H[i] * (1 - w) - s.H[i + 1] * w); s.H[i] += g * (1 - w); s.H[i + 1] += g * w
        s.va = [float(x) % 360 for x in s.ang(sum(ts) / len(ts))]
    def _i(s, t): i = int(np.clip(np.searchsorted(s.ts, t, "right") - 1, 0, len(s.ts) - 2)); return i, np.clip((t - s.ts[i]) / (s.ts[i + 1] - s.ts[i]), 0, 1)
    def V(s, t):                                                    # las 12 esquinas en t: corte de cada cara con la siguiente
        i, w = s._i(t); h = s.H[i] * (1 - w) + s.H[i + 1] * w; h2 = np.roll(h, -1); T = np.stack([-_N[:, 1], _N[:, 0]], 1); v = _N * h[:, None] + T * ((h2 - h * np.cos(np.pi / 6)) / np.sin(np.pi / 6))[:, None]
        if s.clip:
            q = np.vstack([s.clip[0].body(t + x) for x in (-6, -3, 0, 3, 6)]); c = (q.max(0) + q.min(0)) / 2; d = v - c; n = np.maximum(np.linalg.norm(d, axis=1), 1e-6); lim = ((q - c) @ (d / n[:, None]).T).max(0) + s.clip[1]; v = c + d * np.minimum(1, lim / n)[:, None]
        return v
    def _c(s, t): v = s.V(t); return (v.max(0) + v.min(0)) / 2
    def ang(s, t): v = s.V(t) - s._c(t); return np.degrees(np.arctan2(v[:, 0], -v[:, 1]))
    def ring(s, t, off=0.): v = s.V(t); d = v - s._c(t); return [A(t, *p) for p in v + d / np.linalg.norm(d, axis=1)[:, None] * off]
    def _r(s, t, a): i, w = s._i(t); h = s.H[i] * (1 - w) + s.H[i + 1] * w - _N @ s._c(t); k = _N @ A(np.sin(a), -np.cos(a)); return float((h[k > .05] / k[k > .05]).min())
    def P(s, t, th, off=0.): a = np.radians(th); r = s._r(t, a) + off; c = s._c(t); return A(t, c[0] + np.sin(a) * r, c[1] - np.cos(a) * r)
    def ell(s, t): c = s._c(t); E = np.array([s.P(t, a)[1:] - c for a in range(0, 360, 15)]); return c, abs(E[:, 0]).max(), abs(E[:, 1]).max()
class Ell:
    """Contorno liso entre secciones elipticas: (t, (cf, cd), a_f, a_d)."""
    def __init__(s, S): s.S = S; s.t = [x[0] for x in S]
    def P(s, t, th, off=0.):
        g = lambda f: float(np.interp(t, s.t, [f(x) for x in s.S])); a = np.radians(th); af, ad = g(lambda x: x[2]), g(lambda x: x[3]); r = 1 / np.hypot(np.sin(a) / af, np.cos(a) / ad) + off; return A(t, g(lambda x: x[1][0]) + np.sin(a) * r, g(lambda x: x[1][1]) - np.cos(a) * r)
    def r(s, t): return float(np.interp(t, s.t, [(x[2] + x[3]) / 2 for x in s.S]))
