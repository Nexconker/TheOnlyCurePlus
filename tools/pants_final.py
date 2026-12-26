"""Pantalon + zapato + protesis con el orden y el modelo que elige la 3.6.0 (stage). python pants_final.py Male|Female"""
import sys; SEX = sys.argv[1]; sys.argv = sys.argv[:1]
import sim_clothes as SC, build_assets as BA
SC.MOD = "../stage/TheOnlyCurePlus/42/media"; W = (1, 1, 1); B = (.55, .6, .8); rows = []
P = [("Shorts_ShortDenim", "S"), ("Shorts_LongDenim", "L"), ("Trousers_Denim", "long")]; SH = [("Shoes_TrainerTINT", None), ("Shoes_ArmyBoots", "armyboots")]
import re; IDX = {t: int(i) for t, i in re.findall(r'\["(\w+)"\] = \{ i = (\d+)', open(SC.MOD + "/lua/shared/TOC/Plus/LegWearData.lua").read())}
import os, numpy as np
from PIL import Image
_x = SC.tex; NEW = {k.lower(): np.array(Image.open("out/lp/media/textures/Prosthesis/%s.png" % k).convert("RGBA").resize((SC.N, SC.N), 0), float) / 255 for k in ("mechLeg", "medicalLeg", "cyberArm")}
SC.tex = lambda q: NEW.get({"cyberleg": "cyberarm"}.get(q.lower().split("/")[-1], q.lower().split("/")[-1])) if "prosthesis" in q.lower() and "paint" not in q.lower() and q.lower().split("/")[-1] in ("mechleg", "medicalleg", "cyberleg", "cyberarm") else _x(q)
for lv, part, code in (("", "LowerLeg", "0001"), ("Thigh", "UpperLeg", "0002"), ("Ankle", "Foot", None)):
    st = "StumpLook_%s_R_%s" % (part, code) if code else "Amputation_Foot_R"
    for n in ("MechLeg", "MedicalLeg", "CyberLeg"):
        C = []
        for pant, hem in P:
            for shoe in (None, "ArmyBoots"):
                base = "Prost_%s%s_R" % (n, lv); look = base; alt = ()
                if lv == "Ankle":
                    if hem != "long": look = "ProstLeg%s_%s%s_R" % ("Boot" if shoe else "Full", n, lv)
                elif hem == "L": look = "ProstLegL_%s%s_R" % (n, lv)
                elif hem == "S": look = "ProstLeg%s_%s%s_R" % ("S" if lv == "Thigh" else "Full", n, lv)
                if hem == "long": alt = (look,)
                M = SC.compose(SEX, ([("Shoes_ArmyBoots", W)] if shoe else []) + [(st, W), (look, W), (pant, B)], alt=alt)
                if shoe: M.append((*SC.mesh("Shoes/ShoeShell%s_R_%s" % ("L" if hem == "long" else "H", SEX)), SC.tex("clothes/shoes_socks_textres/ArmyBoots")))
                C.append(SC.draw(M, "right3", (-.05, .30, .66), 260))
        rows.append(("%s %s%s | corto: sin / con botas    bermuda: sin / con botas    largo: sin / con botas" % (SEX, n, lv), C))
SC.sheet("out/lp/pants_final_%s.png" % SEX, rows, 260)
