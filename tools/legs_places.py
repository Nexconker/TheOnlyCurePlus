"""sticker en encaje, muslo o espinilla, con y sin firmas y con pintura, con los archivos REALES de la copia. python legs_places.py Male|Female"""
import sys; SEX = sys.argv[1]; sys.argv = sys.argv[:1]
import sim_clothes as SC, numpy as np, re
from PIL import Image
SC.MOD = "../stage/TheOnlyCurePlus/42/media"; SC.N = 512; W = (1, 1, 1); rows = []
def decal(T, name):
    s = open(SC.MOD + "/clothing/clothingDecals/%s.xml" % name).read(); g = lambda t: re.search("<%s>(.*?)</" % t, s).group(1); x, y, w, h = (int(g(k)) * 2 for k in ("x", "y", "width", "height"))
    d = np.array(Image.open(SC.MOD + "/textures/" + g("texture") + ".png").convert("RGBA").resize((w, h), 1), float) / 255; T = T.copy(); q = T[y:y + h, x:x + w]; a = d[..., 3:]; q[..., :3] = d[..., :3] * a + q[..., :3] * (1 - a); return T
for n, a in (("PegLeg", "pegLeg"), ("MedicalLeg", "medicalLeg"), ("CyberLeg", "cyberLeg"), ("MechLeg", "mechLeg")):
    C = []; mech = n == "MechLeg"
    for lv, sd, col, dec in (("", "R", None, None), ("", "R", None, "Skull_Shin"), ("", "L", "red", "Star_s_Shin"), ("Thigh", "R", None, "Heart_Thigh"), ("Thigh", "R", None, "Biohazard_s_Shin"), ("Thigh", "L", "blue", "Smiley_s_Thigh"), ("Ankle", "R", None, "Skull_s")):
        dec = re.sub("_(Shin|Thigh)$", "", dec) if dec and mech else dec; z = {"": "StumpLook_LowerLeg_%s_" + ("0010" if sd == "L" else "0001"), "Thigh": "StumpLook_UpperLeg_%s_" + ("0020" if sd == "L" else "0002"), "Ankle": "Amputation_Foot_%s"}[lv] % sd
        M = SC.compose(SEX, [(z, W), ("Prost_%s%s_%s" % (n, lv, sd), W)]); v, f, uv, T = M[-1]; T = SC.tex("Prosthesis/Paint/%s_%s" % (a, col) if col else "Prosthesis/" + a).copy()
        M[-1] = (v, f, uv, decal(T, "TOCD_%s%s_%s_%s" % (a, lv, sd, dec)) if dec else T); C.append(SC.draw(M, "right3" if sd == "R" else "left3", (.12 if sd == "R" else -.12, .24, .50), 270))
    rows.append(("%s %s | pantorrilla: limpia, espinilla, roja+firmas+espinilla | muslo: muslo, firmas+espinilla, azul+firmas+muslo | tobillo" % (SEX, n), C))
SC.sheet("out/lp/legs_places_%s.png" % SEX, rows, 270)
