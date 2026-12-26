"""Piernas nuevas con pantalon corto REAL (malla del juego) y las reglas de mascaras del juego: ahora (pantalon por debajo del munon) y con el arreglo (por encima, protesis recortada por
dentro del bajo). python export_leg_real.py CARPETA_MEDIA M|F -> out/scene_real[_F]/tomb_jobs.json"""
import sys, os, json, numpy as np
ST, X = sys.argv[1:3]; sys.argv = sys.argv[:1]
import pose_x as P, outfits as O, sim_clothes as S
from PIL import Image
F = X == "F"; SEX = "Female" if F else "Male"; BN = SEX + "Body02"; MOD = P.RC.MOD; OUT = os.path.abspath("out/scene_real" + ("_F" if F else "")); P.OUT = OUT; os.makedirs(OUT, exist_ok=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); ATL = dict(cyberLeg="cyberArm"); jobs = {}; W1 = (1, 1, 1)
for pose, clip, fr in (("rest", "Bob_Idle", 0.), ("walk", "Bob_Walk", .25)):
    c = P.load_clip(os.path.join(P.ANIMS, "Bob", clip + ".X")); K = max(t for k in c["keys"].values() for t, _ in k.get("R", [(0, 0)])); W = P.worlds_at(c, fr * K, False); hair = O.female_hair("Bob", W, (60, 40, 28)) if F else O.hair("Short", W, (46, 34, 26)); kn = W["Bip01_R_Calf"][3, :3]; fo = [float(kn[0] * 10), float(-kn[2] * 10), float(kn[1] * 10)]
    for lv, part, code in (("", "LowerLeg", "0001"), ("Thigh", "UpperLeg", "0002")):
        for g, h in (("Shorts_LongDenim", "L"), ("Shorts_ShortDenim", "S")):
            if lv == "" and h == "S": continue
            st = "StumpLook_%s_R_%s" % (part, code)
            for mode in ("antes", "despues"):
                it = [("Tshirt_DefaultTEXTURE_TINT", (.62, .63, .66))] + ([(g, W1), (st, W1)] if mode == "antes" else [(st, W1), (g, W1)]); R = S.compose(SEX, it, skin="Body/" + BN); sh = R[1 if mode == "antes" else 2][3]; x = S.xml(g); rel = x["F" if F else "M"].replace("\\", "/")
                cloth = O.mesh(os.path.relpath(S.mesh_path(rel), os.path.join(O.G, "models_X", "Skinned")), im(sh), W); cloth["alpha"] = True; tip = O.inward(P.posed_x(S.media("models_X/" + S.xml(st)["F" if F else "M"].replace("\\", "/") + ".X"), O.stump_tex("LowerLeg", BN), W))
                for t in ("pegLeg", "mechLeg", "medicalLeg", "cyberLeg"):
                    f = os.path.join(ST, "models_X", "Prosthesis", "%s%s%s_R_%s.X" % (t, lv, "" if mode == "antes" else "Hem" + h, X)); n = "r_%s_%s%s_%s_%s" % (t, lv or "Calf", h, mode, pose)
                    P.export(n, [O.body(W, im(R[0][3]), SEX), cloth, tip, hair, P.posed_x(f, os.path.join(ST, "textures", "Prosthesis", ATL.get(t, t) + ".png"), W)]); jobs[n] = [n, 235 if pose == "rest" else 270, [fo[0], fo[1], fo[2] + .2], 5.4, 6]
json.dump(jobs, open(os.path.join(OUT, "tomb_jobs.json"), "w")); print(len(jobs), "vistas")
