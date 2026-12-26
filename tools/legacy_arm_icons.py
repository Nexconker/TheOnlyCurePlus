"""3.6.0: iconos de los brazos de una pieza (guardados de antes y armas montadas) con las piezas nuevas. TOC_MEDIA=... python legacy_arm_icons.py"""
import os, sys; sys.argv = sys.argv[:1]
import numpy as np, render_icons as RI
from PIL import Image
MX, TX = (os.path.join(RI.MOD, *p) for p in (("models_X", "Prosthesis"), ("textures", "Prosthesis"))); S = Image.new("RGB", (600, 100), (60, 60, 60))
for i, (n, b, h, ta, tb) in enumerate((("PegArm", "Wood", "Knob", "pegArm", "pegArm"), ("HookArm", "Scrap", "Hook", "knifeArm", "hookArm"), ("MechArm", "Mech", "MechHand", "normalArm", "normalArm"), ("MedicalArm", "Med", "MedHand", "medicalArm", "medicalArm"))):
    A, B = RI.load_x(os.path.join(MX, "base%s_L_M.X" % b)), RI.load_x(os.path.join(MX, "head%s_L_M.X" % h)); t = Image.new("RGBA", (512, 256)); t.paste(RI.tex(os.path.join(TX, ta + ".png")), (0, 0)); t.paste(RI.tex(os.path.join(TX, tb + ".png")), (256, 0))
    u, w = A[2].copy(), B[2].copy(); u[:, 0] = np.clip(u[:, 0], .001, .999) / 2; w[:, 0] = np.clip(w[:, 0], .001, .999) / 2 + .5
    ic = RI.to_icon(RI.render(np.vstack([A[0], B[0]]), np.vstack([A[1], B[1] + len(A[0])]), np.vstack([u, w]), t, RI.rot(50, 0, -40), fill=.95, bright=1.35), thicken=1); ic.save(os.path.join(RI.MOD, "textures", "Item_%s.png" % n)); S.paste(ic.resize((96, 96), 0), (100 * i, 0), ic.resize((96, 96), 0))
for k, (n, o) in enumerate((("KnifeArm", "HeadBayonet"), ("ChainsawArm", "HeadChainsaw"))): ic = Image.open(os.path.join(RI.MOD, "textures", "Item_%s.png" % o)); ic.save(os.path.join(RI.MOD, "textures", "Item_%s.png" % n)); S.paste(ic.convert("RGBA").resize((96, 96), 0), (400 + 100 * k, 0), ic.convert("RGBA").resize((96, 96), 0))
S.save("out/lp/legacy_icons.png")
