"""Simula ModelInstanceTextureCreator (máscaras, carpetas y orden REALES del juego) y dibuja cuerpo + ropa + muñón, para ver
sin abrir el juego cómo queda cada combinación. Uso: python sim_clothes.py  -> out/preview/sim_*.png
Una escena = lista de (tipo de ítem) de abajo a arriba + códigos de amputación."""
import os, sys, re, glob
sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import build_assets as BA, render_combos as RC, pzx
MOD = BA.MOD; PZ = BA.PZ; N = 256
PARTS = ["Head", "Torso", "Pelvis", "LeftArm", "LeftHand", "RightArm", "RightHand", "LeftLeg", "LeftFoot", "RightLeg", "RightFoot", "Dress", "Chest", "Waist", "Belt", "Crotch"]
SUBS = {1: (12, 13), 2: (14, 15)}; LEAVES = [i for i in range(16) if i not in SUBS]
def media(p):
    p = p.replace("\\", "/")
    if p.lower().startswith("media/"): p = p[6:]
    for r in (MOD, r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media", PZ):      # MOD puede ser una carpeta de pruebas sin los XML
        if os.path.exists(os.path.join(r, p)): return os.path.join(r, p)
_t = {}
def tex(p):
    if p not in _t:
        f = media("textures/" + p + ".png")
        _t[p] = np.array(Image.open(f).convert("RGBA").resize((N, N), Image.NEAREST), float) / 255 if f else None
    return _t[p]
def xml(ci):
    s = open(media("clothing/clothingItems/" + ci + ".xml"), encoding="utf-8", errors="replace").read()
    g = lambda t: re.findall(r"<%s>(.*?)</%s>" % (t, t), s)
    return dict(ci=ci, M=(g("m_MaleModel") or [""])[0], F=(g("m_FemaleModel") or [""])[0], AM=(g("m_AltMaleModel") or [""])[0], AF=(g("m_AltFemaleModel") or [""])[0],
                masks=[int(x) for x in g("m_Masks")], mf=(g("m_MasksFolder") or [BODY])[0].replace("\\", "/"), uf=(g("m_UnderlayMasksFolder") or [BODY])[0].replace("\\", "/"),
                tex=g("textureChoices"), base=g("m_BaseTextures"))
BODY = "media/textures/Body/Masks"
def region(flags, folder):
    """alfa total de las partes visibles"""
    if all(flags[i] for i in LEAVES): return np.ones((N, N))
    m = np.zeros((N, N)); f = folder[len("media/textures/"):] if folder.lower().startswith("media/textures/") else folder
    for i in LEAVES:
        if flags[i]:
            t = tex(f + "/" + PARTS[i])
            if t is not None: m = np.maximum(m, t[..., 3])
    return m
def over(dst, src, alpha):
    a = src[..., 3:] * alpha[..., None]
    out = dst.copy(); out[..., :3] = src[..., :3] * a + dst[..., :3] * (1 - a); out[..., 3:] = a + dst[..., 3:] * (1 - a); return out
def mesh_path(path):
    p = path.replace("\\", "/"); p = p if p.lower().startswith("media/") else "models_X/" + p
    return next(media(p + e) for e in ("", ".X", ".x") if media(p + e) and os.path.isfile(media(p + e)))
def mesh(path):
    p = path.replace("\\", "/"); p = p if p.lower().startswith("media/") else "models_X/" + p
    for e in ("", ".X", ".x"):
        f = media(p + e)
        if f and os.path.isfile(f):
            m = pzx.read_mesh(BA.find_mesh(pzx.parse(f))); return np.array(m["verts"], float), np.array([tuple(x) for x in m["faces"]]), np.array(m["uvs"], float)
    raise FileNotFoundError(path)
def compose(sex, items, skin=None, stump_tex=0, alt=()):
    """items: de abajo a arriba, [(clothingItem, tinte)]. Devuelve mallas para rasterizar."""
    flags = [True] * 16; folder = BODY; data = []
    for ci, tint in reversed(items):
        x = xml(ci); model = x["AM" if sex == "Male" else "AF"] if ci in alt and x["AM"] else x["M" if sex == "Male" else "F"]
        mf = x["mf"] if x["mf"].lower() != BODY.lower() else folder
        fl = [True] * 16 if mf.lower() == "none" or "clothes/hat/masks" in mf.lower() else list(flags)
        t = (x["tex"] if model else (x["base"] or x["tex"])); t = t[min(stump_tex, len(t) - 1)] if "tump" in ci or "Amput" in ci else (t[0] if t else None)
        data.append((model, t, tint, fl, mf))
        for i in x["masks"]:
            for j in SUBS.get(i, (i,)): flags[j] = False
        if x["uf"].lower() != BODY.lower(): folder = x["uf"]
    skin = skin or ("Body/MaleBody01" if sex == "Male" else "Body/FemaleBody01")
    ch = over(np.zeros((N, N, 4)), tex(skin), region(flags, folder)); out = []
    for model, t, tint, fl, mf in reversed(data):
        if t is None: continue
        T = tex(t.replace("\\", "/")).copy(); T[..., :3] *= np.array(tint)
        if not model: ch = over(ch, T, region(fl, mf)); continue
        v, f, uv = mesh(model); T[..., 3] *= region(fl, mf); out.append((v, f, uv, T))
    b = BA.load_body(sex); out.insert(0, (b["verts"], np.array(b["faces"]), b["uvs"], ch)); return out
def draw(meshes, view, crop, size=300):
    """z-buffer con recorte por alfa (como el juego). view: 'front'/'back'/'left'."""
    R = {"front": np.diag([-1., 1, -1]), "back": np.eye(3), "left": np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]), "left3": np.array([[-.75, 0, -.66], [0, 1, 0], [.66, 0, -.75]]), "right3": np.array([[-.75, 0, .66], [0, 1, 0], [-.66, 0, -.75]])}[view]
    img = np.full((size, size, 3), .32); zb = np.full((size, size), -1e9); cx, cy, w = crop; s = size / w
    L = np.array([-.35, .55, .76]); L /= np.linalg.norm(L)
    for v, f, uv, T in meshes:
        nrm = RC.smooth_normals(v, f) @ R.T; p = v @ R.T; sx = (p[:, 0] - cx) * s + size / 2; sy = size / 2 - (p[:, 1] - cy) * s
        for t in f:
            xs, ys, zs = sx[t], sy[t], p[t, 2]
            x0, x1 = max(0, int(xs.min())), min(size - 1, int(xs.max()) + 1); y0, y1 = max(0, int(ys.min())), min(size - 1, int(ys.max()) + 1)
            if x1 < x0 or y1 < y0: continue
            ar = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
            if abs(ar) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            w1 = ((X - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (Y - ys[0])) / ar; w2 = ((xs[1] - xs[0]) * (Y - ys[0]) - (X - xs[0]) * (ys[1] - ys[0])) / ar; w0 = 1 - w1 - w2
            ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ins.any(): continue
            z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]; u = w0 * uv[t[0], 0] + w1 * uv[t[1], 0] + w2 * uv[t[2], 0]; vv = w0 * uv[t[0], 1] + w1 * uv[t[1], 1] + w2 * uv[t[2], 1]
            c = T[np.clip((vv % 1 * N).astype(int), 0, N - 1), np.clip((u % 1 * N).astype(int), 0, N - 1)]
            ok = ins & (c[..., 3] > .5) & (z > zb[y0:y1 + 1, x0:x1 + 1])
            if not ok.any(): continue
            n = w0[..., None] * nrm[t[0]] + w1[..., None] * nrm[t[1]] + w2[..., None] * nrm[t[2]]; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
            sh = .5 + .55 * np.abs(n @ L); img[y0:y1 + 1, x0:x1 + 1][ok] = np.clip(c[..., :3] * sh[..., None], 0, 1)[ok]; zb[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
    return Image.fromarray((img * 255).astype(np.uint8))
def sheet(path, rows, size=300):
    W = max(len(r[1]) for r in rows); im = Image.new("RGB", (W * size, len(rows) * (size + 22)), (20, 20, 20)); d = ImageDraw.Draw(im)
    for j, (title, cells) in enumerate(rows):
        d.text((6, j * (size + 22) + 5), title, fill=(255, 255, 255))
        for i, c in enumerate(cells): im.paste(c, (i * size, j * (size + 22) + 22))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path); print(path)
