"""piernas con las texturas REALES de la copia: original, pintura y stickers por nivel. python legs_decor.py Male|Female"""
import sys; SEX = sys.argv[1]; sys.argv = sys.argv[:1]
import sim_clothes as SC, numpy as np, re
from PIL import Image
SC.MOD = "../stage/TheOnlyCurePlus/42/media"; W = (1, 1, 1); rows = []
def decal(T, name):
    s = open(SC.MOD + "/clothing/clothingDecals/%s.xml" % name).read(); g = lambda t: re.search("<%s>(.*?)</" % t, s).group(1); x, y, w, h = (int(g(k)) for k in ("x", "y", "width", "height"))
    d = np.array(Image.open(SC.MOD + "/textures/" + g("texture") + ".png").convert("RGBA").resize((w, h), 1), float) / 255; T = T.copy(); q = T[y:y + h, x:x + w]; a = d[..., 3:]; q[..., :3] = d[..., :3] * a + q[..., :3] * (1 - a); return T
for n, a in (("PegLeg", "pegLeg"), ("MechLeg", "mechLeg"), ("MedicalLeg", "medicalLeg"), ("CyberLeg", "cyberLeg")):
    C = []
    for lv, st in (("Ankle", "Amputation_Foot_%s"), ("", "StumpLook_LowerLeg_%s_0001"), ("Thigh", "StumpLook_UpperLeg_%s_0002")):
        for sd, col, dec in (("R", None, None), ("R", "red", None), ("R", None, "Skull_s"), ("L", "blue", "Smiley_s")):
            z = st % sd; z = z.replace("0001", "0010").replace("0002", "0020") if sd == "L" else z; M = SC.compose(SEX, [(z, W), ("Prost_%s%s_%s" % (n, lv, sd), W)]); v, f, uv, T = M[-1]
            T = SC.tex("Prosthesis/Paint/%s_%s" % (a, col) if col else "Prosthesis/" + a).copy()
            if dec: T = decal(T, "TOCD_%s%s_%s_%s" % (a, lv, sd, dec))
            M[-1] = (v, f, uv, T); C.append(SC.draw(M, "right3" if sd == "R" else "left3", (.13 if sd == "R" else -.13, .24, .52), 230))
    rows.append(("%s %s | tobillo, pantorrilla, muslo: original / rojo / calavera+firma / azul+carita" % (SEX, n), C))
SC.sheet("out/lp/legs_decor_%s.png" % SEX, rows, 230)
