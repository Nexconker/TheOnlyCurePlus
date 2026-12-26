"""Hasta donde sube cada zapato del juego en la pierna (t local: 500 = suelo, 425 = tobillo) y si deja piel a la vista en el pie."""
import json, os, glob, numpy as np, build_assets as BA, sim_clothes as SC
from PIL import Image
b = BA.load_body("Male"); src = json.load(open("out/sect_legs.json"))["Male/R"]; o = np.array(src["o"]); B = np.array([src["axis"], src["front"], src["down"]], float); V = np.array(b["verts"], float); T = (V - o) @ B.T * 1000; uv = np.array(b["uvs"], float); sg = src["out"]
F = np.array([f for f in b["faces"] if not BA.face_is_hidden(b, f)]); F = F[(V[F][:, :, 0].mean(1) * sg > .002) & (T[F][:, :, 0].mean(1) > 230)]; n = 6; S = []
for f in F:
    for i in range(n):
        for j in range(n - i): w = np.array([n - i - j - 2 / 3, i + 1 / 3, j + 1 / 3]) / n; S.append((w @ T[f][:, 0], *(w @ uv[f] % 1)))
S = np.array(S); D = os.path.join(BA.PZ, "textures", "clothes", "shoes_socks_textres")
for p in sorted(glob.glob(D + "/*.png")):
    a = np.array(Image.open(p).convert("RGBA").resize((256, 256), 0))[..., 3] / 255.; k = a[(S[:, 2] * 256).astype(int).clip(0, 255), (S[:, 1] * 256).astype(int).clip(0, 255)] > .5
    if not k.any(): continue
    foot = S[:, 0] > 445; h = [t for t in range(250, 470, 5) if k[(S[:, 0] > t) & (S[:, 0] < t + 6)].mean() > .9]
    print("%-24s cubre pie %3d%%  borde completo t=%s  empieza t=%d" % (os.path.basename(p)[:-4], 100 * k[foot].mean(), h[0] if h else "-", S[k, 0].min()))
