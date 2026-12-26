w1 = (1, 1, 1); TEE = lambda c=(.62, .62, .64): ("Tshirt_WhiteTINT", c, None); BOOTS = ("Shoes_ArmyBoots", w1, None); LUM = ("Shirt_Lumberjack", w1, "clothes/shirt_tshirt_textures/Shirt_LumberjackRed"); JEANS = ("Trousers_Denim", (1., 1.06, 1.3), None); BLKT = ("Trousers_Denim", (.33, .33, .37), None); SHORT = lambda c=(1., 1.08, 1.35): ("Shorts_ShortDenim", c, None); LONGS = lambda c=(.42, .42, .46): ("Shorts_LongDenim", c, None); BIKER = ("Vest_Leather_Biker", w1, None)
def eyes(W):
    """Dos ojos encendidos en el sitio donde los pinta la textura del zombi (uv .481/.523, .14), pegados al hueso de la cabeza"""
    b = O.BA.load_body("Male") if hasattr(O, "BA") else __import__("build_assets").load_body("Male"); v = np.array(b["verts"], float); uv = np.array(b["uvs"], float); out = []; F_ = []
    for u in ((.481, .14), (.523, .14)):
        for f in b["faces"]:
            A_, B_, C__ = uv[list(f)]; M_ = np.array([B_ - A_, C__ - A_]).T
            if abs(np.linalg.det(M_)) < 1e-9: continue
            w = np.linalg.solve(M_, np.array(u) - A_); w = np.array([1 - w.sum(), *w])
            if (w >= -1e-6).all() and v[list(f)][:, 1].min() > .8: break
        c = w @ v[list(f)]; k0 = len(out)
        for d in ((1.5, 0, 0), (-1.5, 0, 0), (0, .8, 0), (0, -.8, 0), (0, 0, .7), (0, 0, -.7)): out.append(c + np.array(d) * .0052)
        F_ += [[k0 + i for i in t] for t in ((0, 2, 5), (2, 1, 5), (1, 3, 5), (3, 0, 5), (2, 0, 4), (1, 2, 4), (3, 1, 4), (0, 3, 4))]
    return ("eyes", {"v": P.skin(np.array(out), [[("Bip01_Head", 1.0)]] * len(out), b["offsets"], W), "f": np.array(F_), "uv": np.zeros((len(out), 2)), "tex": Image.new("RGB", (4, 4), (255, 20, 10))})
BRN, BLK, RDH, BLD = (74, 54, 38), (36, 28, 24), (150, 66, 34), (176, 140, 84)
def leather(W, drop): return ("leather", O.mesh(CL("Bob_JacketLeather.X"), JACKET, W, drop_bones=tuple("Bip01_%s_%s" % (drop, b) for b in ("UpperArm", "Forearm", "Hand")), drop_w=.6))
@scene_
def arms():
    for t, ba, he in (("wood", "Wood", "Knob"), ("scrap", "Scrap", "Hook"), ("mech", "Mech", "MechHand"), ("med", "Med", "MedHand"), ("cyber", "Cyber", "CyberHand")):
        W = clip_w("Bob_Idle.X"); U = W["Bip01_R_UpperArm"][3, :3] * 10; U = np.array([U[0], U[2], U[1]]); ik(W, "R", U + np.array([.05, -.1, 5.2]), U + np.array([-3, -.6, 1]))
        yield t, W, [("pros", P.posed_x(os.path.join(MX, "Prosthesis", "base%sUpper_R_M.X" % ba), ptex(ba), W)), ("pros", P.posed_x(os.path.join(MX, "Prosthesis", "head%s_R_M.X" % he), ptex(he), W))]
@scene_
def legs():
    for t, sx, l, h, tee in (("peg", "Male", ("R", "", "pegLeg"), ("Messy", BRN), (.45, .5, .42)), ("mech", "Male", ("R", "Thigh", "mechLeg"), ("Short", BLK), (.6, .6, .62)), ("med", "Female", ("R", "Thigh", "medicalLeg"), ("Bob", RDH), (.8, .8, .78)), ("cyber", "Female", ("R", "", "cyberLeg"), ("Bob", BLK), (.42, .45, .55))):
        W = clip_w("Bob_Walk.X", .25); yield t, W, dress(W, sx, [TEE(tee), BOOTS, SHORT()], legs=[l], hem="S", hair=h)
@scene_
def hero():
    W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0); turn(W, ["Bip01_Neck", "Bip01_Head"], "Bip01_Neck", -7); turn(W, ["Bip01_Head"], "Bip01_Head", -13)
    yield "axe", W, dress(W, "Male", [TEE((.3, .3, .32)), BOOTS, SHORT((.75, .78, .9)), BIKER], arms=[("R", "", "Cyber", "CyberHand")], legs=[("L", "Thigh", "mechLeg")], hem="S", vest="_v2", hair=("Messy", BRN), beard=("Full", BRN)) + [("axe", slide_axe(held("weapons/2handed/FireAxe.X", "weapons/2handed/FireAxe.png", W), .13))]
    W = clip_w("Bob_IdleAimHandgun.X")
    yield "gun", W, dress(W, "Female", [TEE((.85, .85, .82)), BOOTS, SHORT()], arms=[("R", "", "Mech", "MechHand")], legs=[("R", "Thigh", "medicalLeg", None, "TOCD_medicalLegThigh_R_Heart_Thigh")], hem="S", hair=("Bob", RDH)) + [("gun", held("weapons/firearm/M9_Pistol.x", "weapons/firearm/M9_Pistol.png", W))]
    for t, cl, fr in [x.split(":") for x in os.environ.get("HSAW", "saw:Bob_AttackKnife01_NoBlade.X:.4").split(";")]:
        W = clip_w(cl, float(fr)); yield t, W, dress(W, "Male", [LUM, BOOTS, JEANS], arms=[("R", "", "Mech", "Chainsaw")], legs=[("L", "", "pegLeg")], hem="long", hair=("GreasedBack", BLK), grime=.45) + [("gun", boomstick(W))]
BM_ = [float(x) for x in os.environ.get("BM", "30,.22,.16").split(",")]
@scene_
def saw():
    W = clip_w("Bob_Attack1Hand01_Hit.X", .25); turn(W, ["Bip01_Head"], "Bip01_Head", -12)
    yield "", W, dress(W, "Male", [LUM, BOOTS, JEANS], arms=[("R", "", "Mech", "Chainsaw")], hem="long", hair=("GreasedBack", BLK), grime=.45) + [("gun", boomstick(W, *BM_))]
    for i, (c, f, b_) in enumerate([("Zombie_Lunge.X", .5, "M_ZedBody02_level2"), ("Zombie_Idle_LungeHigh.X", .5, "M_ZedBody01_level3")]):
        W = zclip(c, f); yield "z%d" % i, None, [("body", O.body(W, O.body_texture(b_, overlays=[O.grimy(SH("TShirt_Grey.png"), .8), BOOT], hide=("LeftLeg", "RightLeg", "Crotch")), "Male")), ("cloth", O.mesh(CL("Bob_Trousers.x"), O.clothes_tex("Trousers_Mesh", "TrousersMesh_Black.png"), W)), eyes(W)]
@scene_
def merle():
    for t, cl, fr in [x.split(":") for x in os.environ.get("MERLE", ":Bob_AttackKnife01_Hit.X:.45").split(";")]:
        W = clip_w(cl, float(fr)); yield t, W, dress(W, "Male", [("Vest_DefaultTEXTURE_TINT", (.75, .73, .68), None), BOOTS, JEANS, BIKER], arms=[("R", "", "Scrap", "Bayonet")], hem="long", vest="_v2", hair=("Short", BLD), beard=("Chin", BLD), grime=.4)
@scene_
def cyber():
    W = clip_w("Bob_IdleAimHandgun.X"); yield "", W, dress(W, "Female", [TEE((.62, .64, .68)), BOOTS, SHORT((.9, .95, 1.2))], arms=[("L", "Upper", "Cyber", "CyberHand")], legs=[("L", "Thigh", "cyberLeg")], hem="S", hair=("Bob", BLK), grime=.12) + [("gun", held("weapons/firearm/M9_Pistol.x", "weapons/firearm/M9_Pistol.png", W))]
@scene_
def paint():
    for t, sx, c, h, st, ar, tee in (("red", "Male", "red", ("Messy", BRN), "Skull_s_Shin", ("Mech", "MechHand"), (.5, .5, .52)), ("blue", "Female", "blue", ("Bob", RDH), "Smiley_s_Thigh", ("Med", "MedHand"), (.85, .85, .82)), ("yellow", "Male", "yellow", ("Short", BLK), "Star_s_Shin", ("Cyber", "CyberHand"), (.35, .36, .4))):
        W = clip_w("Bob_Idle.X", {"red": .1, "blue": .5, "yellow": .8}[t]); L = {"red": ("L", "", "medicalLeg", "red", "TOCD_medicalLeg_L_"), "blue": ("L", "Thigh", "medicalLeg", "blue", "TOCD_medicalLegThigh_L_"), "yellow": ("L", "", "cyberLeg", "yellow", "TOCD_cyberLeg_L_")}[t]
        yield t, W, dress(W, sx, [TEE(tee), BOOTS, SHORT()], arms=[("R", "", ar[0], ar[1], c)], legs=[(*L[:4], L[4] + st)], hem="S", hair=h, beard=("Full", BRN) if t == "red" else None)
@scene_
def crawl():
    W = zclip("Zombie_Crawl.X", .3)
    yield "", W, dress(W, "Male", [LUM, BOOTS, SHORT()], arms=[("R", "", "Mech", "MechHand")], stumps=[("L", ""), ("R", "")], hem="S", hair=("Messy", BRN), beard=("Full", BRN), grime=.5)
@scene_
def snow():
    W = clip_w(os.path.join(DEV, "..", "..", "..", "..", "..", "stage", "TheOnlyCurePlus", "42", "media", "anims_X", "Bob", "TOC_Crutch_Walk_L_R.X") if 0 else os.path.join(T, "..", "stage", "TheOnlyCurePlus", "42", "media", "anims_X", "Bob", "TOC_Crutch_Walk_L_R.X"), .2)
    PJ = O.mesh(CL("Kate_JacketPaddedDOWN.x"), O.grimy(O.clothes_tex("JacketPadded", "PaddedJacket.png"), .2, seed=2), W); SF = out(O.mesh(CL("Kate_Scarf.X"), O.clothes_tex("Scarf", "Scarf_StripeRedWhite.png"), W), .002)
    yield "", W, who(W, "Female", hide=("LeftArm", "RightArm"), stumps=[("L", "")], lower="TrousersMesh_Denim.png", cuts=[("L", .80)], hair=("Bob", RDH), meshes=[("cloth", PJ), ("cloth", SF)]) + [("axe", static(MOD + "/models_X/Weapons/Crutch.X", MOD + "/textures/Weapons/crutch.png", RX180 @ W["Bip01_Prop1"]))]
@scene_
def zed():
    for i, (c, f, b) in enumerate([("Zombie_Walk.X", .2, "M_ZedBody01_level2"), ("Zombie_Walk2.X", .5, "M_ZedBody03_level2"), ("Zombie_Walk3.X", .75, "M_ZedBody02_level3"), ("Zombie_Walk5.X", .35, "M_ZedBody04_level1"), ("Zombie_WalkStumble.X", .4, "M_ZedBody01_level3")]):
        W = zclip(c, f); LAST_ = [[("body", O.body(W, O.body_texture(b, overlays=[O.grimy(SH("TShirt_Grey.png"), .8, seed=i), BOOT]), "Male")), ("cloth", O.mesh(CL("Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", "TrousersMesh_Black.png"), .4, seed=i), W))] + ([("hair", O.hair(("Short", "Messy")[i % 2], W, (40, 34, 30)))] if i != 1 else [])]; yield str(i), None, LAST_[0]
        yield "r%d" % i, None, LAST_[0] + [eyes(W)]
@scene_
def mod():
    W = clip_w("Bob_Idle.X"); U = W["Bip01_R_UpperArm"][3, :3] * 10; U = np.array([U[0], U[2], U[1]]); ik(W, "R", U + np.array([.05, -.1, 5.2]), U + np.array([-3, -.6, 1])); H = W["Bip01_R_Hand"][3, :3].copy()
    X = lambda n, k_: ("pros", P.posed_x(os.path.join(MX, "Prosthesis", n + "_R_M.X"), ptex(k_), W))
    b = X("baseMechUpper", "Mech"); b[1]["v"] = np.asarray(b[1]["v"]) - H; yield "base", None, [b]
    for he in ("Knob", "Hook", "MechHand", "MedHand", "CyberHand", "Chainsaw", "Bayonet"):
        m = X("head" + he, he); m[1]["v"] = np.asarray(m[1]["v"]) - H; yield he, None, [m]
ITEMS = [("headKnob", "pegArm"), ("headHook", "hookArm"), ("headMechHand", "normalArm"), ("headMedHand", "medicalArm"), ("headCyberHand", "cyberArm"), ("headBayonet", "knifeArm"), ("headChainsaw", "chainsawArm"),
         ("baseWood", "pegArm"), ("baseScrap", "knifeArm"), ("baseMech", "normalArm"), ("baseMed", "medicalArm"), ("baseCyber", "cyberArm"), ("BoneSaw", "W:bonesaw"), ("TourniquetLeg", "S:tourniquetLeg"),
         ("pegLeg", "pegLeg"), ("mechLeg", "mechLeg"), ("medicalLeg", "medicalLeg"), ("cyberLeg", "cyberLeg"), ("Crutch", "W:crutch"), ("CrutchBranch", "W:crutchbranch")]
@scene_
def items():
    for i, (n, t) in enumerate(ITEMS):
        d, tx = {"W": ("Weapons", "Weapons/" + t[2:]), "S": ("Surgery", "Surgery/" + t[2:])}.get(t[0] if ":" in t else "", ("Prosthesis", "Prosthesis/" + t))
        k_, m = ground("%s/%s_Ground.X" % (d, n), tx + ".png"); v = m["v"]; _, _, R = np.linalg.svd(v - v.mean(0), full_matrices=False)          # largo -> z de Blender-y (arriba en la imagen), fino -> hacia la camara
        if np.linalg.det(R) < 0: R[2] *= -1
        q = v @ R.T; q = np.stack([q[:, 1], q[:, 2], q[:, 0]], 1)
        lo = q[q[:, 2] < np.quantile(q[:, 2], .25)]; hi = q[q[:, 2] > np.quantile(q[:, 2], .75)]; fl = {"headKnob": 1}.get(n, 0)
        if (np.ptp(hi[:, 0]) > np.ptp(lo[:, 0])) ^ bool(fl): q[:, 0] *= -1; q[:, 2] *= -1
        q -= (q.min(0) + q.max(0)) / 2; m["v"] = q; yield n, None, [(k_, m)]
@scene_
def wear():
    import sim_clothes as C_; C_.MOD = os.path.join(T, "..", "stage", "TheOnlyCurePlus", "42", "media"); C_.N = 1024; w = (1, 1, 1); bl_ = (.62, .7, .95)
    for t, sx, n, lv, hem, pant, shoe, look in (("a", "Male", "MechLeg", "Thigh", "S", ("Shorts_ShortDenim", bl_), None, "ProstLegS_%s"), ("b", "Female", "MedicalLeg", "", "L", ("Shorts_CamoGreenLong", (1.1, 1.1, 1.1)), ("Shoes_ArmyBoots", "H", "ArmyBoots"), "ProstLegL_%s"), ("c", "Male", "CyberLeg", "", "long", ("Trousers_Denim", (.38, .38, .42)), None, "Prost_%s"), ("d", "Female", "CyberLeg", "Thigh", "S", ("Shorts_ShortSport", w), ("Shoes_RedTrainers", "L", "trainers_red"), "ProstLegS_%s")):
        st = {"": "StumpLook_LowerLeg_R_0001", "Thigh": "StumpLook_UpperLeg_R_0002"}[lv]; lk = look % (n + lv + "_R"); alt = ("ProstLegL_%s%s_R" % (n, lv),) if 0 else ((lk,) if hem == "long" else ())
        M = C_.compose(sx, ([(shoe[0], w)] if shoe else []) + [("Tshirt_WhiteTINT" if 0 else st, w), (lk, w), pant], alt=alt, skin="Body/%sBody03" % sx); kinds = ["body", "body", "pros", "cloth"][:len(M)]
        if shoe: M.append((*C_.mesh("Shoes/ShoeShell%s_R_%s" % (shoe[1], sx)), C_.tex("clothes/shoes_socks_textres/" + shoe[2]))); kinds.append("leather")
        ms = []
        for i, (k_, (v, f, uv, tx)) in enumerate(zip(kinds, M)):
            p = os.path.join(TMP, "wear_%s%d.png" % (t, i)); im = Image.fromarray((np.clip(tx, 0, 1) * 255).astype(np.uint8), "RGBA"); im.save(p); v = np.asarray(v, float).copy(); v[:, 0] *= -1
            ms.append((k_, {"v": v, "f": np.asarray(f), "uv": np.asarray(uv), "tex": p, "alpha": True}))
        yield t, None, ms
@scene_
def noise():
    W = clip_w("Bob_BandageLeftLeg.X", .5); yield "", W, dress(W, "Male", [TEE((.85, .85, .82)), BOOTS, SHORT()], stumps=[("L", "Ankle")], hem="S", hair=("Messy", BRN), beard=("Full", BRN))
@scene_
def bench():
    W = clip_w("Bob_IdleSawSmallItem.x", .3); turn(W, ["Bip01_Head"], "Bip01_Head", 8)
    yield "", W, dress(W, "Male", [LUM, BOOTS, SHORT((1.25, 1.1, .85))], arms=[("R", "", "Mech", "MechHand")], legs=[("L", "Thigh", "mechLeg")], hem="S", hair=("Messy", BRN), beard=("Full", BRN))
def fit_skirt(m, b, gap=.006, long=1.36):
    """falda del juego ajustada al cuerpo de Tomb: suelda las costuras, pega la cintura y deja caer el vuelo"""
    v = np.asarray(m["v"], float).copy(); key = {}; w = np.array([key.setdefault(tuple(np.round(p, 4)), len(key)) for p in v]); u = np.array([v[w == i].mean(0) for i in range(len(key))])
    bv = np.asarray(b["v"], float); f = np.asarray(b["f"]); arm = np.array([any(z in q[0][0] for z in ("Arm", "arm", "Hand", "Finger", "Clavicle")) for q in b["wts"]]); f = f[~arm[f].any(1)]; T_ = bv[f]; P_ = np.vstack([T_ @ np.ones(3) / 3 if 0 else np.einsum("j,ijk->ik", np.array(c), T_) for c in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3))])
    top, bot = u[:, 1].max(), u[:, 1].min(); bd = P_[(P_[:, 1] < top + .03) & (P_[:, 1] > top - .06)]; bd = bd[np.abs(bd[:, 0] - np.median(bd[:, 0])) < .16]; c = np.array([(bd[:, 0].min() + bd[:, 0].max()) / 2, (bd[:, 2].min() + bd[:, 2].max()) / 2])
    pr, pa = np.hypot(P_[:, 0] - c[0], P_[:, 2] - c[1]), np.arctan2(P_[:, 2] - c[1], P_[:, 0] - c[0]); u0 = u.copy()
    for i, q in enumerate(u):
        t = (top - q[1]) / (top - bot); y = top - (top - q[1]) * long; a = np.arctan2(q[2] - c[1], q[0] - c[0]); r0 = np.hypot(q[0] - c[0], q[2] - c[1]); da = np.abs((pa - a + np.pi) % (2 * np.pi) - np.pi)
        ok = (da < .22) & (np.abs(P_[:, 1] - y) < .035) & (pr < .30); rb = pr[ok].max() if ok.any() else 0; r_ = rb + gap if t < .2 else rb + gap + .020 * t; u0[i] = (c[0] + np.cos(a) * r_, y, c[1] + np.sin(a) * r_)
    m = dict(m); m["v"] = u0[w]; m["alpha"] = True; print("falda", top, bot, "centro", c); return m
def tex_ci(rel):
    d_, n = os.path.split(os.path.join(C_.PZ, "textures", rel)); return os.path.join(d_, next(x for x in os.listdir(d_) if x.lower() == n.lower()))
_t = "clothes/shirt_tshirt_textures/"; _z = "clothes/shoes_socks_textres/"
TOMB_FIT = {"m": dict(hair=("Messy", BRN), make=[], wear=[("cloth", _t + "tshirt_armygreen", (.9, .9, .9)), ("cloth", "clothes/shorts_textures/LongShorts_CamoGreen", (1.15, 1.15, 1.15)), ("leather", _z + "ArmyBoots", (1, 1, 1))], extra=[("M_Glasses_Aviators.X", "aviatorglasses.png", "Bip01_Head")]),
  "f": dict(hair=("PonyTail", RDH), make=[(("makeup_0015_eyeshadowpink", (1, 1, 1)), .30), (("makeup_0015_lipstickpink", (1.25, 1, .95)), .60)], wear=[("cloth", _t + "CropTopNoArms_White", (.12, .72, .70)), ("cloth", "clothes/shorts_textures/ShortShorts_SportBlue", (1, 1, 1)), ("leather", _z + "trainers_red", (1, 1, 1))], extra=[("F_SweatBand.X", "clothes/hat/sweatband_white.png", "Bip01_Head")]),
  "f2": dict(hair=("Long", BLK), make=[(("makeup_0015_eyeshadowred", (.22, .05, .16)), 1.), (("makeup_0015_lipstickblack", (1, 1, 1)), 1.)], wear=[("cloth", _t + "tshirt_black", (.75, .72, .8)), ("leather", _z + "bikerboots", (1, 1, 1))], under="clothes/underwear/tights_blackfishnet.png", extra=[("F_Choker.X", "choker.png", .003), ("SKIRT", "clothes/dress_textures/skirtsmall.png", .0, (.34, .045, .09)), ("F_Necklace_Crucifix.X", "necklacecrucifix.png", .006)])}
@scene_
def tomb():
    import tomb_preview as TP; SUB = os.path.join(T, "..", "stage", "TheOnlyCurePlusTombBody", "42", "media", "models_X"); TP.SUB_AMP = os.path.join(SUB, "Amputation")
    for t, sx, mk, st, pc in (("m", "Male", (5, 6, 7, 8), [("arm", "ForeArm", "R"), ("leg", "LowerLeg", "L")], [("mechLeg_L", "mechLeg")]), ("f", "Female", (9, 10), [("leg", "UpperLeg", "R")], [("medicalLegThigh_R", "medicalLeg")]), ("f2", "Female", (9, 10), [("leg", "LowerLeg", "R")], [("cyberLeg_R", "cyberLeg")])):
        if t == "m": mk, st = (7, 8), st[1:]
        b = TP.tomb_body(sx, mk); im = (Image.open(b["tex"]) if isinstance(b["tex"], str) else b["tex"]).convert("RGBA"); a = im.split()[3]
        for mk_, op_ in TOMB_FIT[t]["make"]:                       # maquillaje del juego sobre la piel de Tomb
            q = Image.open(os.path.join(C_.PZ, "textures/Body/MakeUp", mk_[0] + ".png")).convert("RGBA").resize(im.size, 0); w_ = np.array(q, float); w_[..., :3] = w_[..., :3] * np.array(mk_[1]); w_[..., 3] *= op_; im.alpha_composite(Image.fromarray(np.clip(w_, 0, 255).astype(np.uint8), "RGBA"))
        if TOMB_FIT[t].get("under"): im = im.resize((1024, 1024), 0); im.alpha_composite(Image.open(tex_ci(TOMB_FIT[t]["under"])).convert("RGBA").resize((1024, 1024), 0)); a = a.resize((1024, 1024), 0)
        A_ = np.array(a.resize((C_.N, C_.N), Image.BICUBIC), float) / 255; im.putalpha(a); b["tex"] = crisp(im, 2, 1.2); b["alpha"] = True; LY = []
        for i_, (kd_, tx_, ti_) in enumerate(TOMB_FIT[t]["wear"]):
            q = C_.tex(tx_).copy(); q[..., :3] *= np.array(ti_); q[..., 3] *= A_; m_ = shell(dict(b, tex=Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), "RGBA")), .0016 + .0008 * i_); m_["alpha"] = True; LY.append((kd_, m_))
        for rel, tx_, how, *ti_ in TOMB_FIT[t]["extra"]:
            tp = tex_ci(tx_)
            if rel == "SKIRT": LY.append(("cloth", fit_skirt(O.mesh(CL("Kate_MiniSkirt.X"), Image.fromarray(np.clip(np.array(Image.open(tp).convert("RGBA"), float) * np.array([*ti_[0], 1.]), 0, 255).astype(np.uint8), "RGBA"), TP.W), b))); continue
            if ti_: q = np.array(Image.open(tp).convert("RGBA"), float); q[..., :3] *= np.array(ti_[0]); tp = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA")
            LY.append(("leather", out(O.mesh(CL(rel), tp, TP.W), how)) if isinstance(how, float) else ("cloth", static(os.path.join(C_.PZ, "models_X/Static/Clothes", rel), tp, TP.W[how])))
        hr = TOMB_FIT[t]["hair"]; LY += [("hair", O.beard("Full", TP.W, BRN))] if t == "m" else []
        yield t, None, [("body", b)] + LY + [("hair", O.hair(hr[0], TP.W, hr[1]) if t == "m" else O.female_hair(hr[0], TP.W, hr[1]))] + [("body", TP.stump_tomb(k_, p_, s_, sx)) for k_, p_, s_ in st] + [("pros", P.posed_x(os.path.join(SUB, "Prosthesis", "%s_%s.X" % (n, sx[0])), os.path.join(MOD, "textures", "Prosthesis", x + ".png"), TP.W)) for n, x in pc]

@scene_
def ins():
    """pieza sola para los recuadros: armazon de antebrazo + cabezal, tumbada con la punta a la derecha"""
    for n, ba, he in (("saw", "Mech", "Chainsaw"), ("merle", "Scrap", "Bayonet"), ("cyber", "Cyber", "CyberHand")):
        W = clip_w("Bob_Idle.X"); U = W["Bip01_R_UpperArm"][3, :3] * 10; U = np.array([U[0], U[2], U[1]]); ik(W, "R", U + np.array([.05, -.1, 5.2]), U + np.array([-3, -.6, 1]))
        ms = [("pros", P.posed_x(os.path.join(MX, "Prosthesis", q + "_R_M.X"), ptex(t), W)) for q, t in (("base" + ba, ba), ("head" + he, he))]; vs = [np.asarray(m[1]["v"], float) for m in ms]; a = np.vstack(vs); c = a.mean(0); R = np.linalg.svd(a - c, full_matrices=False)[2]
        if (vs[1].mean(0) - vs[0].mean(0)) @ R[0] < 0: R[0] *= -1
        if np.linalg.det(R) < 0: R[2] *= -1
        q = [(v - c) @ R.T for v in vs]; b = np.vstack(q); m0 = (b.min(0) + b.max(0)) / 2; L_ = np.ptp(b[:, 0])
        for m, v in zip(ms, q): m[1]["v"] = (v - m0) * (.62 / L_)
        yield n, None, ms
@scene_
def avatar():
    W = clip_w("Bob_Idle.X", .3); yield "", W, dress(W, "Male", [LUM, BOOTS, SHORT((1.25, 1.1, .85))], arms=[("R", "", "Mech", "MechHand")], legs=[("L", "Thigh", "mechLeg")], hem="S", hair=("Messy", BRN), beard=("Full", BRN))

@scene_
def plan():
    """el armazon mecanico en tres trozos (casquillo, estructura, muneca) para el despiece sobre el plano"""
    v, f, uv = load_x(os.path.join(MX, "Prosthesis/baseMech_Ground.X")); v = np.asarray(v, float); f = np.array([list(x) for x in f], int); uv = np.asarray(uv, float); v = v - (v.min(0) + v.max(0)) / 2; R = np.linalg.svd(v, full_matrices=False)[2]
    if np.linalg.det(R) < 0: R[2] *= -1
    q = v @ R.T; x = q[:, 0]; wd = lambda s_: np.ptp(q[s_][:, 1]) * np.ptp(q[s_][:, 2])
    if wd(x < np.quantile(x, .15)) < wd(x > np.quantile(x, .85)): q[:, 0] *= -1; q[:, 1] *= -1
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for n_, fn_ in (("wrench", "Wrench"), ("driver", "Screwdriver")):
        fs = lambda r, e: [os.path.join(d_, x) for d_, _, z_ in os.walk(os.path.join(C_.PZ, r)) for x in z_ if x.lower() == fn_.lower() + e][0]
        a_, b_, c_ = load_x(fs("models_X", ".x")); a_ = np.asarray(a_, float); a_ -= (a_.min(0) + a_.max(0)) / 2; R_ = np.linalg.svd(a_, full_matrices=False)[2]; R_[2] *= np.sign(np.linalg.det(R_)); a_ = a_ @ R_.T; a_ *= .24 / np.ptp(a_[:, 0]); tx_ = fs("textures", ".png")
        yield n_, None, [("pros", {"v": np.stack([a_[:, 0], a_[:, 2], a_[:, 1]], 1), "f": np.array([list(x) for x in b_], int), "uv": np.asarray(c_, float), "tex": tx_})]
    _, ix = np.unique(np.round(q, 5), axis=0, return_inverse=True); ix = ix.ravel(); g = ix[f]; n = ix.max() + 1; lb = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), shape=(n, n)), directed=False)[1][ix]; L_ = np.ptp(q[:, 0]); lo = q[:, 0].min(); C3 = {}
    for l in np.unique(lb): c = q[lb == l]; m0 = ((c[:, 0].min() + c[:, 0].max()) / 2 - lo) / L_; C3[l] = 0 if m0 < .3 else 1 if m0 < .8 else 2
    grp = np.array([C3[l] for l in lb]); print("plan", len(C3), np.bincount(grp), "largo", L_)
    for k_ in range(3):
        t = f[grp[f[:, 0]] == k_]
        if len(t): u_, inv = np.unique(t, return_inverse=True); yield str(k_), None, [("pros", {"v": np.stack([q[u_, 0], q[u_, 2], q[u_, 1]], 1), "f": inv.reshape(-1, 3), "uv": uv[u_], "tex": ptex("Mech")})]
@scene_
def insp():
    """cuatro piernas sueltas para el recuadro de MAKE IT YOURS: un sticker por pieza, como en el juego"""
    W = clip_w("Bob_Idle.X", .3)
    for i, (ci, at, col, de) in enumerate((("MedicalLegThigh", "medicalLeg", "blue", "medicalLegThigh_L_Heart_Thigh"), ("PegLeg", "pegLeg", None, "pegLeg_L_Skull_Shin"), ("CyberLeg", "cyberLeg", "yellow", "cyberLeg_L_Lightning_s_Shin"), ("MedicalLegThigh", "medicalLeg", "red", "medicalLegThigh_L_EightBall_Shin"))):
        m = P.posed_x(C_.mesh_path(C_.xml("Prost_%s_L" % ci)["M"]), decal(ptex(at, col), "TOCD_" + de), W); v = np.asarray(m["v"], float); v = v - np.array([(v[:, 0].min() + v[:, 0].max()) / 2, 0, (v[:, 2].min() + v[:, 2].max()) / 2]); m["v"] = v; yield str(i), None, [("pros", m)]
def limb(n):
    """miembro cocinado con su largo en y y el extremo fino abajo, centrado"""
    v, f, uv = load_x(os.path.join(C_.media("models_X/Severed/%s.X" % n))); v = np.asarray(v, float); v = v - (v.min(0) + v.max(0)) / 2; R = np.linalg.svd(v, full_matrices=False)[2]; R[2] *= np.sign(np.linalg.det(R)); q = v @ R.T; q = np.stack([-q[:, 1], q[:, 0], q[:, 2]], 1)
    return {"v": q, "f": np.array([list(x) for x in f], int), "uv": np.asarray(uv, float), "tex": C_.media("textures/Severed/%sCooked.png" % n), "alpha": True}
def soldier(W):
    """militar completo con prendas del juego: camuflaje, chaleco, casco, mochila ALICE, correaje, pistolera, rodillera y coderas; sin la pierna izquierda"""
    TX = lambda q: O.grimy(Image.open(os.path.join(C_.PZ, "textures", q)).convert("RGBA"), .12, seed=4)
    def ci(rel): d_, n = os.path.split(os.path.join(C_.PZ, "textures", rel)); return os.path.join(d_, next(x for x in os.listdir(d_) if x.lower() == n.lower()))
    g = lambda rel, tx, push=0, kd="cloth": (kd, (lambda q: out(q, push) if push else q)(O.mesh(rel, TX(ci(tx)), W)))
    B = "BackPacks"; b = who(W, "Male", shirts=(), hide=("LeftArm", "RightArm", "Chest", "Waist"), stumps=[("L", "")], lower="TrousersMesh_CamoGreen.png", cuts=[("L", float(os.environ.get("CUT", ".90")))], beard=("Full", BRN), grime=.12,
        meshes=[g(CL("Bob_Jacket.x"), "clothes/jacket/jacket_camogreen.png"), g(CL("Bob_BulletVest.x"), "clothes/bulletvest/vest_bulletcamogreen.png", .004), g(CL("Bob_Shemagh_Down.x"), "clothes/hat/shemaghscarf_green.png", .003),
                g(B + "/M_ALICE_BeltSus.x", "clothes/bag/alice_beltsus_camo.png", .010), g(B + "/M_ALICE_Pack.X", "clothes/bag/alicepack_camo.png", .010), g(CL("Bob_Kneepad_R.x"), "clothes/armor/kneepad_military_right.png", .003, "leather"),
                g(CL("Bob_ElbowPad_R.x"), "clothes/armor/elbowpad_military.png", .003, "leather"), g(CL("Bob_ElbowPad_L.x"), "clothes/armor/elbowpad_military.png", .003, "leather")])
    S_ = lambda n, tx, bone, kd: (kd, static(os.path.join(C_.PZ, "models_X/Static/Clothes", n), ci(tx), W[bone]))
    h = S_("M_ArmyHelmet.X", "clothes/hat/armyhelmet.png", "Bip01_Head", "cloth"); q = np.asarray(h[1]["v"]); print("casco", q.min(0), q.max(0), "cabeza", W["Bip01_Head"][3, :3])
    return b + [h, S_("M_HolsterRight.x", "holster_green.png", "Bip01_Pelvis", "leather")]
@scene_
def eat():
    W = clip_w("Bob_SitGround_Idle.X", .3); H = W["Bip01_Head"][3, :3] * 10; print("cabeza", H, "hombro", W["Bip01_R_UpperArm"][3, :3] * 10)
    ik(W, "R", (H[0] + float(os.environ.get("EX", "-1.0")), H[2] + float(os.environ.get("EY", "-1.75")), H[1] - float(os.environ.get("EZ", ".95"))), (H[0] - 2.4, H[2] - .8, H[1] - 2.6)); turn(W, ["Bip01_Head"], "Bip01_Head", float(os.environ.get("HT", "10")))
    m = limb("SeveredLowerLeg"); v = np.asarray(m["v"]); L_ = np.ptp(v[:, 1]); up = float(os.environ.get("EU", "1")); hd = W["Bip01_R_Hand"][3, :3]; pal = np.array([W["Bip01_R_Finger1"][3, i] if "Bip01_R_Finger1" in W else hd[i] for i in range(3)]); mo = W["Bip01_Head"][3, :3] + np.array([-.02, float(os.environ.get("MZ", ".02")), -.115]); c = pal; ax = mo - c; D_ = np.linalg.norm(ax); ax /= np.linalg.norm(ax); sd = np.cross(ax, [0, 0, 1.]); sd /= np.linalg.norm(sd); fw = np.cross(sd, ax)
    v = v * .78; v[:, 1] += D_ + .01 - v[:, 1].max(); m["v"] = c + v[:, :1] * sd + v[:, 1:2] * ax + v[:, 2:] * fw
    yield "man", W, soldier(W) + [("body", m)]
    r = held("weapons/firearm/M16_Rifle.x", "weapons/firearm/M16_Rifle.png", {"Bip01_Prop1": np.eye(4)}); q = np.asarray(r["v"]); q = q - (q.min(0) + q.max(0)) / 2; e_ = np.argsort(np.ptp(q, 0)); q = np.stack([q[:, e_[2]], q[:, e_[0]], q[:, e_[1]]], 1); q[:, 1] -= q[:, 1].min()   # acostado: largo en x, canto hacia arriba
    r["v"] = q; yield "m16", None, [("gun", r)]
    for n in ("SeveredForeArm", "SeveredHand", "SeveredFoot", "SeveredLowerLeg", "SeveredUpperLeg"):
        m = limb(n); q = np.asarray(m["v"]); m["v"] = np.stack([q[:, 0], q[:, 2], q[:, 1]], 1); yield n, None, [("body", m)]
    g = lambda q, t: ("gun", {**held(q, t, {"Bip01_Prop1": np.eye(4)})})
    for n, q, t in (("fork", "weapons/1handed/Fork.X", "fork.png"), ("knife", "weapons/1handed/Knife_Steak_Hand.x", "knife_steak.png")):
        fs = [os.path.join(d_, x) for d_, _, z_ in os.walk(os.path.join(C_.PZ, "textures/weapons")) for x in z_ if x.lower() == t][0]; k_, m = g(q, os.path.relpath(fs, os.path.join(C_.PZ, "textures"))); yield n, None, [(k_, m)]
@scene_
def surgeon():
    """cirujano en quirofano: gorro, mascarilla, bata, guantes, brazo medico con sierra y una taza de cafe"""
    W = clip_w("Bob_Idle.X", .3); H = W["Bip01_Head"][3, :3] * 10; H = (H[0], H[2], H[1])
    ik(W, "R", (H[0] - 1.35, H[1] - 1.9, H[2] - 2.0), (H[0] - 2.8, H[1] - .2, H[2] - 4.4)); ik(W, "L", (H[0] + 1.7, H[1] - 1.75, H[2] - 1.2), (H[0] + 2.9, H[1] - .2, H[2] - 4.0)); G = "clothes/shirt_tshirt_textures/Shirt_ScrubsGreen"
    S_ = lambda n, tx: ("cloth", static(os.path.join(C_.PZ, "models_X/Static/Clothes", n), tex_ci(tx), W["Bip01_Head"]))
    mug = held("Mug.X", "Mug_White.png", W); print("mano", W["Bip01_R_Hand"][3, :3] * 10, W["Bip01_L_Hand"][3, :3] * 10, "taza", np.asarray(mug["v"]).min(0) * 10, np.asarray(mug["v"]).max(0) * 10)
    v = np.asarray(mug["v"]); W0 = {"Bip01_Prop1": np.eye(4)}; q = np.asarray(held("Mug.X", "Mug_White.png", W0)["v"]); q = q - (q.min(0) + q.max(0)) / 2; e_ = np.ptp(q, 0); print("taza cruda", e_); hd = (W["Bip01_R_Hand"][3, :3] + W["Bip01_R_Finger1"][3, :3]) / 2 if "Bip01_R_Finger1" in W else W["Bip01_R_Hand"][3, :3]
    mug["v"] = q + hd + np.array([-.02, .035, -.075])
    yield "", W, dress(W, "Male", [("Shirt_Scrubs", w1, G), ("Gloves_Surgical", w1, None), ("Shoes_Black", w1, None), ("Trousers_Scrubs", w1, "clothes/trousers_mesh/trousersmesh_scrubsgreen")], arms=[("L", "", "Med", "MedHand")], hem="long", hair=None, grime=.05) + [S_("M_ShowerCap.X", "clothes/hat/surgicalcapgreen.png"), S_("M_SurgicalMask.X", "clothes/hat/surgicalmaskgreen.png"), ("gun", mug)]
def cover():
    """portada del manual: contraportada | portada, 1024x700"""
    from PIL import ImageDraw, ImageFont
    im = Image.new("RGB", (1024, 760), (150, 24, 20)); d = ImageDraw.Draw(im); F_ = lambda z: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", z); cr = (244, 232, 208)
    d.rectangle((0, 700, 1024, 760), fill=(225, 214, 190)); d.rectangle((500, 0, 524, 700), fill=(96, 14, 12)); d.rectangle((548, 24, 1000, 676), outline=cr, width=6); d.rectangle((24, 24, 476, 676), outline=cr, width=6)
    m = lambda y, t, z, x=774, c=cr: d.text((x, y), t, font=F_(z), fill=c, anchor="ma")
    m(48, "THE ONLY CURE", 66); m(132, "PLAYER GUIDE", 60); d.rounded_rectangle((634, 230, 914, 510), 30, fill=cr); d.rectangle((746, 255, 802, 485), fill=(214, 34, 28)); d.rectangle((659, 342, 889, 398), fill=(214, 34, 28)); m(560, "FIELD SURGERY", 58)
    for i, t in enumerate(("CUT", "STITCH", "REBUILD")): m(80 + i * 128, t, 92, 250)
    p = os.path.join(TMP, "manual.png"); im.save(p); return p
@scene_
def reader():
    """alguien leyendo el manual, con la portada hacia la camara"""
    W = clip_w("Bob_IdleReadBook.X", .3); hl, hr_ = W["Bip01_L_Hand"][3, :3], W["Bip01_R_Hand"][3, :3]; H = W["Bip01_Head"][3, :3]; print("manos", hl * 10, hr_ * 10, "cabeza", H * 10)
    c = np.array([H[0], H[1] - .19, H[2] - .30]); w_, h_ = .150, .215; op = np.radians(24); up = np.array([0, np.cos(.30), -np.sin(.30)]); 
    for sd, sg in (("R", -1), ("L", 1)): ik(W, sd, tuple((c + np.array([sg * (w_ * .86), -.110, -.005]))[[0, 2, 1]] * 10), ((H[0] + sg * .30) * 10, (H[2] - .02) * 10, (H[1] - .46) * 10))
    V, F_, U = [], [], []
    def quad(a, b_, c_, d_, uv): k0 = len(V); V.extend([a, b_, c_, d_]); U.extend(uv); F_.extend([(k0, k0 + 1, k0 + 2), (k0, k0 + 2, k0 + 3)])
    for sg, u0, u1 in ((-1, 0., .5), (1, .5, 1.)):                     # tapas en V: el lomo queda hacia la camara
        ax = np.array([sg * np.cos(op), 0, np.sin(op)]); n = np.cross(ax, up); n *= np.sign(n[2]) or 1; f0 = 700 / 760
        for off, wd, hh, page in ((0, w_, h_, 0), (.006, w_, h_, 1), (.008, w_ * .95, h_ * .94, 1), (.020, w_ * .93, h_ * .94, 1)):
            o = c + n * off; p0, p1 = o - up * hh / 2, o + up * hh / 2; e0, e1 = p0 + ax * wd, p1 + ax * wd; uL, uR = (.5, 0.) if sg < 0 else (.5, 1.)
            uv = [(uL, 1 - f0), (uR, 1 - f0), (uR, 1.), (uL, 1.)] if not page else [(.2, .03), (.8, .03), (.8, .05), (.2, .05)]; quad(p0, e0, e1, p1, uv)
        o0, o1 = c + n * .008, c + n * .020; a_ = ax * w_ * .94; t_ = up * h_ * .47; pg = [(.2, .03), (.8, .03), (.8, .05), (.2, .05)]
        quad(o0 + a_ - t_, o1 + a_ - t_, o1 + a_ + t_, o0 + a_ + t_, pg); quad(o0 + t_, o0 + a_ + t_, o1 + a_ + t_, o1 + t_, pg); quad(o0 - t_, o0 + a_ - t_, o1 + a_ - t_, o1 - t_, pg)
    U_ = np.array(U); U_[:, 1] = U_[:, 1] if os.environ.get("VF", "1") == "0" else 1 - U_[:, 1]
    book = {"v": np.array(V), "f": np.array(F_), "uv": U_, "tex": cover()}
    yield "", W, dress(W, "Female", [("Shirt_Denim", w1, None), BOOTS, JEANS], arms=[("L", "", "Mech", "MechHand")], hem="long", hair=("Bun", RDH), grime=.12) + [("cloth", static(os.path.join(C_.PZ, "models_X/Static/Clothes/F_Glasses_Reading.X"), tex_ci(re.search(r"<textureChoices>(.*?)<", open(os.path.join(C_.PZ, "clothing/clothingItems/Glasses_Reading.xml"), encoding="utf-8").read()).group(1).replace("\\", "/") + ".png"), W["Bip01_Head"])), ("pros", book)]
def clean(ms, W, bones):
    """quita los restos de malla que quedan flotando donde estaba la mano o el pie amputado"""
    n0 = len(ms[0][1]["f"])
    for k_, m in ms:
        if len(m["f"]) != n0: continue                    # solo la piel y la ropa pintada; los pantalones son otra malla
        v = np.asarray(m["v"], float); f = np.asarray(m["f"], int); c = v[f].mean(1)
        for b_, r_ in bones: f_ok = np.linalg.norm(c - W["Bip01_" + b_][3, :3], axis=1) > r_; f, c = f[f_ok], c[f_ok]
        m["f"] = f
    return ms
@scene_
def traits():
    """tres personajes recien creados, cada uno con un rasgo de amputado (munon curado, sin protesis)"""
    W = clip_w("Bob_Idle.X", .2); yield "a", W, clean(dress(W, "Male", [LUM, BOOTS, JEANS], arms=[("R", "", None)], hem="long", hair=("Messy", BRN), beard=("Full", BRN), grime=.08), W, [("R_Hand", .115)])
    W = clip_w(os.path.join(T, "..", "stage", "TheOnlyCurePlus", "42", "media", "anims_X", "Bob", "TOC_Crutch_Walk_L_R.X"), .5); yield "b", W, clean(dress(W, "Female", [("Tshirt_WhiteTINT", (.30, .62, .52), None), BOOTS, SHORT()], stumps=[("L", "")], hem="S", hair=("Demi", BLD), grime=.08), W, [("L_Foot", .15), ("L_Toe0", .12)]) + [("axe", static(MOD + "/models_X/Weapons/Crutch.X", MOD + "/textures/Weapons/crutch.png", RX180 @ W["Bip01_Prop1"]))]
    W = clip_w("Bob_Idle.X", .7); yield "c", W, clean(dress(W, "Male", [("Tshirt_WhiteTINT", (.78, .74, .66), None), BOOTS, ("Trousers_Denim", (.45, .45, .5), None)], arms=[("L", "Upper", None)], hem="long", hair=("Short", BLK), grime=.08), W, [("L_Hand", .115), ("L_Forearm", .06)])
