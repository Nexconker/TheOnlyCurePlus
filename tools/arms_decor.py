"""brazos con los archivos REALES de la copia: ropa compuesta como el juego, original, pintura y stickers por nivel. python arms_decor.py Male|Female [tomb]"""
import sys; SEX = sys.argv[1]; TB = "tomb" in sys.argv; NM = sys.argv[-1] if sys.argv[-1] in ("a", "b") else "a"; sys.argv = sys.argv[:1]
import sim_clothes as SC, numpy as np, re
from legs_decor_fn import decal
SC.MOD = "../stage/TheOnlyCurePlus/42/media"; W = (1, 1, 1); rows = []
H = dict(Wood="Knob", Scrap="Hook", Mech="MechHand", Med="MedHand", Cyber="CyberHand"); AT = dict(Wood="pegArm", Scrap="knifeArm", Mech="normalArm", Med="medicalArm", Cyber="cyberArm")
for n in (("Wood", "Scrap", "Mech") if NM == "a" else ("Med", "Cyber")):
    C = []; a = AT[n]
    for lv, st in (("Wrist", "Amputation_Hand_%s"), ("", "StumpLook_ForeArm_%s_0100"), ("Upper", "StumpLook_UpperArm_%s_0200")):
        for sd, col, dec in (("R", None, "Skull_s"), ("L", "blue", "Smiley")):
            z = st % sd; z = z.replace("0100", "1000").replace("0200", "2000") if sd == "L" else z
            M = SC.compose(SEX, [(z, W), ("Prost_Base%s%s_%s" % (n, lv, sd), W), ("Prost_Head%s_%s" % (H[n], sd), W)]); i = len(M) - 2; v, f, uv, T = M[i]
            T = decal(SC, SC.tex("Prosthesis/Paint/%s_%s" % (a, col) if col else "Prosthesis/" + a).copy(), "TOCD_%s%s_%s_%s" % (a, lv, sd, dec)); M[i] = (v, f, uv, T)
            s = -1 if sd == "R" else 1; t_ = np.radians(25); K_ = np.array([[1, 0, 0], [0, np.sin(t_), -np.cos(t_)], [0, np.cos(t_), np.sin(t_)]])
            M = [(np.asarray(v, float) @ K_.T, f, uv, T) for v, f, uv, T in M]; b_ = M[i][0]; C.append(SC.draw(M, "back", (s * .30, float(b_[:, 1].mean()), .40), 300))
    rows.append(("%s %s: muneca, antebrazo, brazo" % (SEX, n), C))
SC.sheet("out/lp/arms_decor_%s_%s.png" % (SEX, NM), rows, 300)
