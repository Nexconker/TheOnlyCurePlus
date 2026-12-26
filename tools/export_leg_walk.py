"""GIF: python export_leg_walk.py CARPETA_MEDIA CLIP N -> out/scene_walk (4 personas x N cuadros, pantalon corto real por encima del munon)"""
import sys, os, json, numpy as np
ST, CL, NF = sys.argv[1], sys.argv[2], int(sys.argv[3]); sys.argv = sys.argv[:1]
import pose_x as P, outfits as O, sim_clothes as S
from PIL import Image
OUT = os.path.abspath("out/scene_walk"); P.OUT = OUT; os.makedirs(OUT, exist_ok=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); c = P.load_clip(os.path.join(P.ANIMS, "Bob", CL + ".X")); K = max(t for k in c["keys"].values() for t, _ in k.get("R", [(0, 0)])); W1 = (1, 1, 1); jobs = {}
for n, (t, lv, g, h, X) in enumerate((("pegLeg", "", "Shorts_ShortDenim", "", "M"), ("mechLeg", "Thigh", "Shorts_ShortDenim", "HemS", "M"), ("medicalLeg", "", "Shorts_LongDenim", "HemL", "F"), ("cyberLeg", "Thigh", "Shorts_ShortDenim", "HemS", "F"))):
    F = X == "F"; SEX = "Female" if F else "Male"; BN = SEX + "Body02"; st = "StumpLook_LowerLeg_R_0001" if lv == "" else "StumpLook_UpperLeg_R_0002"; R = S.compose(SEX, [("Tshirt_DefaultTEXTURE_TINT", (.62, .63, .66)), (st, W1), (g, W1)], skin="Body/" + BN); rel = S.xml(g)["F" if F else "M"].replace("\\", "/")
    for i in range(NF):
        W = P.worlds_at(c, i / NF * K, False); cl = O.mesh(os.path.relpath(S.mesh_path(rel), os.path.join(O.G, "models_X", "Skinned")), im(R[2][3]), W); cl["alpha"] = True; pv = W["Bip01_Pelvis"][3, :3]
        nm = "w%d_%02d" % (n, i); ms = [O.body(W, im(R[0][3]), SEX), cl, O.inward(P.posed_x(S.media("models_X/" + S.xml(st)["F" if F else "M"].replace("\\", "/") + ".X"), O.stump_tex("LowerLeg", BN), W)), O.female_hair("Bob", W, (60, 40, 28)) if F else O.hair("Short", W, (46, 34, 26)), P.posed_x(os.path.join(ST, "models_X", "Prosthesis", "%s%s%s_R_%s.X" % (t, lv, h, X)), os.path.join(ST, "textures", "Prosthesis", ("cyberArm" if t == "cyberLeg" else t) + ".png"), W)]
        for m in ms: m["v"] = np.asarray(m["v"], float) - np.array([pv[0], 0, pv[2]])
        P.export(nm, ms); jobs[nm] = [nm, 250, [0, 0, 3.6], 8.2, 6]
json.dump(jobs, open(os.path.join(OUT, "tomb_jobs.json"), "w")); print(len(jobs), "cuadros", K)
