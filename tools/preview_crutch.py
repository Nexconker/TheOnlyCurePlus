"""Video comparativo de la muleta: out/preview/muleta.mp4. Suelo y pasos a la velocidad real del juego. Uso: python preview_crutch.py [segundos]"""
import sys, os
SEC = float(sys.argv[1]) if len(sys.argv) > 1 else 8; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_anim as A, sim_clothes as S, numpy as np, subprocess, tempfile, shutil
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageOps
W = (1, 1, 1); SH = ("Tshirt_DefaultTEXTURE", (.75, .25, .25)); AMP = ("StumpLook_LowerLeg_L_0010", W); FPS = 25; Q = 440
TOC = os.path.join(S.MOD, "anims_X", "Bob"); BOB = os.path.join(A.P.ANIMS, "Bob"); CR = (S.media("models_X/Weapons/Crutch.X"), S.media("textures/Weapons/crutch.png"))
P = [("Sin pierna, muleta: ANTES", [SH, AMP], BOB + "/Bob_WalkHeavyLimpL_Bat.X", .80, CR), ("Sin pierna, muleta: AHORA", [SH, AMP], TOC + "/TOC_Crutch_Walk_L_R.X", .70, CR),
     ("Pierna rota, sin muleta", [SH], BOB + "/Bob_WalkHeavyLimpL.X", 1.04, None), ("Pierna rota, con muleta", [SH], TOC + "/TOC_Crutch_Walk_L_L.X", 1.04, CR)]
FL = np.ones((S.N, S.N, 4)); FL[..., :3] = (.42, .44, .40); LN = np.ones((S.N, S.N, 4)); LN[..., :3] = (.30, .31, .29)
quad = lambda x0, x1, z0, z1, y, T: (np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float), np.array([(0, 1, 2), (0, 2, 3)]), np.zeros((4, 2)), T)
def view(ms):
    a = np.radians(12); R = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]); out = A.turn(ms, 35 - 0); c, s = np.cos(a), np.sin(a)
    # cabeceo alrededor del eje horizontal de la vista 'left' (z)
    return [(np.stack([v[:, 0] * c + v[:, 1] * s, -v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1), f, uv, T) for v, f, uv, T in out]
def part(a):
    i, w = a; t, it, clip, sp, held = P[i]; act = A.Actor("Male", it, clip, held, "Bip01_Prop2" if clip.endswith("_L_L.X") else "Bip01_Prop1"); v = act.speed * sp; F = ImageFont.truetype("arialbd.ttf", 21); F2 = ImageFont.truetype("arial.ttf", 17)
    for k in range(w, int(SEC * FPS), 4):
        s = k / FPS; m, _ = act.pose(s * sp); o = (v * s) % .4
        g = [quad(-.55, .55, -1, 1, -.012, FL)] + [quad(-.55, .55, z, z + .018, -.010, LN) for z in np.arange(-1.2, 1, .4) + o if -1 <= z <= .98]
        im = ImageOps.mirror(S.draw(view(g + m), "left", (0, .43, 1.35), Q)); d = ImageDraw.Draw(im); d.text((12, 10), t, font=F, fill=(255, 255, 255)); d.text((12, 36), "recorrido: %.1f m" % (v * s * 1.75), font=F2, fill=(255, 215, 120)); im.save(os.path.join(TMP, "%d_%04d.png" % (i, k)))
TMP = os.path.join(tempfile.gettempdir(), "toc_crutch_frames")
if __name__ == "__main__":
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    with ProcessPoolExecutor(12) as ex: list(ex.map(part, [(i, w) for i in range(4) for w in range(4)]))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "preview", "muleta.mp4"); inp = sum([["-framerate", str(FPS), "-i", os.path.join(TMP, "%d_%%04d.png" % i)] for i in range(4)], [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack", "-pix_fmt", "yuv420p", "-crf", "18", out], check=True); print(out)
