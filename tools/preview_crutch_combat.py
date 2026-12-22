"""Video de la muleta al apuntar, moverse apuntando, girar y golpear, compuesto por capas como el juego: out/preview/muleta_combate.mp4.
Imprime la altura de la contera y la separación mano-muleta sobre la pose compuesta. Uso: python preview_crutch_combat.py [carpeta media]"""
import sys, os
if len(sys.argv) > 1: os.environ["TOC_CRUTCH_DST"] = os.path.abspath(sys.argv[1])
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_crutch_combat as K, make_crutch_anims as C, sim_anim as A, sim_clothes as S, pose_x as P, numpy as np, subprocess, tempfile, shutil, xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageOps
OUR = os.path.join(K.MEDIA, "anims_X", "Bob"); NODES = os.path.join(K.MEDIA, "AnimSets", "player"); FPS = 25; Q = 400
W1 = (1, 1, 1); IT = [("Tshirt_DefaultTEXTURE", (.75, .25, .25)), ("StumpLook_LowerLeg_L_0010", W1)]
CR = (S.media("models_X/Weapons/Crutch.X"), S.media("textures/Weapons/crutch.png"))
def clip(n): return P.load_clip(os.path.join(OUR if n.startswith("TOC_") else C.BOB, n + ".X"))
def w_of(folder, node): return K.read_weights(ET.parse(os.path.join(NODES, folder, node + ".xml")).getroot())
TURNW = [("Bip01_Pelvis", 1, False), ("Bip01_Spine", .25, False), ("Bip01_BackPack", .2, True), ("Bip01_L_Thigh", 1, True), ("Bip01_R_Thigh", 1, True), ("Bip01", 1, False), ("Translation_Data", 1, False)]
#     título, clip de abajo, clip de encima, pesos, mano de la muleta, velocidad, ¿arma en la derecha?
PAN = [("Apuntar quieto", "TOC_Crutch_L_IdleAim1Hand", None, None, "L", 1), ("Avanzar apuntando", "TOC_Crutch_L_WalkAim1Hand", "TOC_Crutch_L_IdleAim1Hand", ("aim-strafe", "A_TOC_CrutchAimStrafe1H_L"), "L", .8),
       ("De lado apuntando", "TOC_Crutch_L_Strafe_Left", "TOC_Crutch_L_IdleAim1Hand", ("aim-strafe", "A_TOC_CrutchAimStrafe1H_L"), "L", .8), ("Girar en el sitio", "TOC_Crutch_L_Turn", "Bob_IdleTurn90L", TURNW, "L", .8),
       ("Golpe con la otra mano", "TOC_Crutch_L_IdleAim1Hand", "TOC_Crutch_L_Attack1Hand01_Hit", ("melee", "A_TOC_Crutch_1HDefault"), "L", 1), ("Pistola", "TOC_Crutch_L_IdleAimHandgun", "TOC_Crutch_L_AttackHandgun", ("ranged", "A_TOC_Crutch_HandgunDefault"), "L", .8),
       ("Estocada con la muleta", "TOC_Crutch_R_IdleAim1Hand", "TOC_Crutch_Jab", ("melee", "A_TOC_CrutchJab"), "R", 1), ("Picada al suelo", "TOC_Crutch_R_IdleAim1Hand", "TOC_Crutch_Floor", ("melee", "A_TOC_CrutchFloor"), "R", 1)]
def worlds(p, sec):
    _, b, o, ws, h, sp = p; cb = clip(b) if isinstance(b, str) else b; at = lambda c, s: P.worlds_at(c, (lambda t: t[0] + (s * c["ticks"]) % max(t[-1] - t[0], 1e-6))(K.times(c)), False)
    W = at(cb, sec * sp)
    if o: co = clip(o); W = K.compose(co, W, at(co, sec * sp), w_of(*ws) if isinstance(ws, tuple) else ws)
    return W
def part(i):
    p = PAN[i]; h = p[4]; act = A.Actor("Male", IT, os.path.join(C.BOB, "Bob_IdleAim1Hand.X"), CR, C.PROP[h]); cb, co = clip(p[1]), clip(p[2]) if p[2] else None; ws = w_of(*p[3]) if isinstance(p[3], tuple) else p[3]; F = ImageFont.truetype("arialbd.ttf", 21); tips = []; gr = []
    ln = lambda c: (K.times(c)[-1] - K.times(c)[0]) / c["ticks"]
    old = P.worlds_at; cur = {}
    P.worlds_at = lambda c, t, m=False: cur["W"] if c is act.clip else old(c, t, m)
    for k in range(int(4 * FPS)):
        s = k / FPS * p[5]; at = lambda c, once=False: old(c, K.times(c)[0] + (min(s % (ln(c) + .4), ln(c)) if once else s % ln(c)) * c["ticks"], False)
        W = at(cb); once = p[2] and p[3] and (p[3] is TURNW or p[3][0] in ("melee", "ranged"))
        if co: W = K.compose(co, W, at(co, once), ws)
        cur["W"] = W; G = W[C.PROP[h]]; ax = G[:3, :3]; H = W["Bip01_%s_Hand" % h]; gr.append((np.linalg.inv(H[:3, :3].T) @ (G[3, :3] - H[3, :3])))
        m, _ = act.pose(0); held = m[-1][0]; tips.append(float(held[:, 1].min())); im = ImageOps.mirror(S.draw(A.turn(m, 35), "left", (0, .43, 1.35), Q)); d = ImageDraw.Draw(im); d.text((10, 8), p[0], font=F, fill=(255, 255, 255)); im.save(os.path.join(TMP, "%d_%04d.png" % (i, k)))
    gr = np.array(gr); return "%-26s contera %+4.0f a %+4.0f mm   baile mano-muleta %.1f mm" % (p[0], min(tips) * 1750, max(tips) * 1750, np.linalg.norm(gr - gr[0], axis=1).max() * 1750)
TMP = os.path.join(tempfile.gettempdir(), "toc_crutch_combat")
if __name__ == "__main__":
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(part, range(len(PAN))): print(r)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "preview", "muleta_combate.mp4"); inp = sum([["-framerate", str(FPS), "-i", os.path.join(TMP, "%d_%%04d.png" % i)] for i in range(8)], [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack", "-pix_fmt", "yuv420p", "-crf", "18", out], check=True); print(out)
    fr = [2, 8, 12, 18, 24]; sh = Image.new("RGB", (Q * len(fr), Q * 8))
    for i in range(8):
        for j, k in enumerate(fr): sh.paste(Image.open(os.path.join(TMP, "%d_%04d.png" % (i, k))), (j * Q, i * Q))
    sh.resize((sh.width * 3 // 5, sh.height * 3 // 5)).save(out[:-4] + ".png")
