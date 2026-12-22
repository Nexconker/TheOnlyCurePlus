"""Dibuja al personaje (cuerpo, ropa y muñón con las reglas del juego: sim_clothes) moviéndose con un clip real de Zomboid, con un
arma en la mano como la pone el juego y el suelo pasando a la velocidad real (zancada del clip x velocidad del nodo).
Lo usan preview_crutch.py y las pruebas de animaciones."""
import os, sys
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sim_clothes as S, pose_x as P, pzx, build_assets as BA
from PIL import Image
class Actor:
    def __init__(self, sex, items, clip, held=None, prop="Bip01_Prop1", alt=()):
        """held: (malla .X, textura png)"""
        paths = []; m0 = S.mesh
        def rec(p):
            paths.append(p); return m0(p)
        S.mesh = rec
        try: self.meshes = S.compose(sex, items, alt=alt)
        finally: S.mesh = m0
        self.clip = P.load_clip(clip); b = BA.load_body(sex); self.w = []
        self.bind([(sorted(w.items(), key=lambda t: -t[1])[:4]) for w in b["weights"]], b["offsets"])
        for p in paths:
            q = p.replace("\\", "/"); q = q if q.lower().startswith("media/") else "models_X/" + q
            f = [x for x in (S.media(q + e) for e in ("", ".X", ".x")) if x and os.path.isfile(x)][0]
            m = pzx.read_mesh(BA.find_mesh(pzx.parse(f))); W = [[] for _ in m["verts"]]; off = {}
            for sk in m["skin"]:
                off[sk["bone"]] = list(sk["offset"])
                for i, w in zip(sk["indices"], sk["weights"]): W[int(i)].append((sk["bone"], w))
            self.bind(W, off)
        self.held = None
        if held:
            m = pzx.read_mesh(BA.find_mesh(pzx.parse(held[0]))); T = np.array(Image.open(held[1]).convert("RGBA").resize((S.N, S.N)), float) / 255; T[..., 3] = 1
            self.held = (np.array(m["verts"], float) @ np.diag([1., -1, -1]), np.array([tuple(f) for f in m["faces"]]), np.array(m["uvs"], float), T); self.prop = prop
        k = self.clip["keys"]["Translation_Data"]["T"]; self.len = (k[-1][0] - k[0][0]) / self.clip["ticks"]; self.t0 = k[0][0]
        self.move = np.array(k[-1][1]) - np.array(k[0][1]); self.stride = float(np.linalg.norm(self.move)); self.speed = self.stride / self.len
    def bind(self, W, off):
        bones = sorted(off); idx = {b: i for i, b in enumerate(bones)}; A = np.zeros((len(W), len(bones)))
        for i, ws in enumerate(W):
            for b, w in ws:
                if b in idx: A[i, idx[b]] += w
        self.w.append((A / np.maximum(A.sum(1, keepdims=True), 1e-9), bones, np.array([np.array(off[b], float).reshape(4, 4) for b in bones])))
    def pose(self, sec):
        """mallas en el instante sec del clip (en bucle)"""
        t = self.t0 + (sec % self.len) * self.clip["ticks"]; W = P.worlds_at(self.clip, t, False); out = []
        for (v, f, uv, T), (A, bones, off) in zip(self.meshes, self.w):
            ok = [i for i, b in enumerate(bones) if b in W]                 # algunos clips no traen Bip01_BackPack
            if len(ok) < len(bones): A = A[:, ok] / np.maximum(A[:, ok].sum(1, keepdims=True), 1e-9); bones = [bones[i] for i in ok]; off = off[ok]
            M = np.einsum("nij,njk->nik", off, np.array([W[b] for b in bones])); p = np.hstack([np.asarray(v, float), np.ones((len(v), 1))])
            out.append((np.einsum("vb,vi,bij->vj", A, p, M)[:, :3], f, uv, T))
        if self.held:
            v, f, uv, T = self.held; out.append(((np.hstack([v, np.ones((len(v), 1))]) @ W[self.prop])[:, :3], f, uv, T))
        return out, W
def turn(meshes, deg):
    a = np.radians(deg); R = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); return [(v @ R, f, uv, T) for v, f, uv, T in meshes]
