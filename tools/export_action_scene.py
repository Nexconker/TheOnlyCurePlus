"""Los brazos nuevos en animaciones reales del juego (los .X de Bob), con ropa y arma en la mano. Uso (con TOC_MEDIA = carpeta media a mirar):
python export_action_scene.py out/scene_act [still|run|swing]   -> escenas para blender_render.py"""
import os, re, sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
AR = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(AR[0] if AR else os.environ.get("TOC_ACT_OUT", "out/scene_act")); os.environ["TOC_ACT_OUT"] = OUT; MODE = AR[1] if len(AR) > 1 else "still"
W1, W2 = "weapons/1handed/", "weapons/2handed/"
GUN = ("weapons/firearm/M9_Pistol.x", "weapons/firearm/M9_Pistol.png"); AXE = (W1 + "HandAxe.X", W1 + "HandAxe.png"); FAXE = (W2 + "FireAxe.X", W2 + "FireAxe.png")
TEX = dict(Wood="pegArm", Scrap="knifeArm", Mech="normalArm", Med="medicalArm", Cyber="cyberArm"); HEAD = dict(Wood="Knob", Scrap="Hook", Mech="MechHand", Med="MedHand", Cyber="CyberHand"); HTEX = dict(TEX, Scrap="hookArm")
PART = {"Wrist": ("Hand", ("RightHand",)), "": ("ForeArm", ("RightArm", "RightHand")), "Upper": ("UpperArm", ("RightArm", "RightHand"))}
def person(tier, lv, clip, frac, item, offx=0., center=True, sex="Male", wear="Tshirt_DefaultTEXTURE_TINT", sd="R", chain=None):
    tier, _, hd = tier.partition(":"); hd = hd or HEAD[tier]; htx = dict(Chainsaw="chainsawArm", Bayonet="knifeArm").get(hd, HTEX[tier])
    import pose_x as P, outfits as O, export_modular_showcase as E
    MOD = P.RC.MOD; MX = os.path.join(MOD, "models_X"); c = _clip(clip); K = max(k[-1][0] for kk in c["keys"].values() for k in kk.values() if k); W = P.worlds_at(c, frac * K, False); part, _ = PART[lv]
    W0 = W
    if chain is not None: import saw_chain as SC; W = SC.apply(W, P.load_clip(os.path.join(MOD, "anims_X", "Bob", "TOC_SawChain.X")), chain)          # capa con mascara de la cadena
    hide = next(h for l, p, h, _ in E.LEVELS if l == lv)
    F = sex == "Female"; bn = "FemaleBody02" if F else "MaleBody02"; import sim_clothes as S; from PIL import Image
    # ropa y munon con las reglas REALES del juego (StumpLook 3.5): la camiseta se queda y el cuerpo solo se borra desde el corte
    jac = S.xml(wear)["M"] not in ("", "null"); ci = "Amputation_Hand_" + sd if lv == "Wrist" else ("Amputation_%s_" + sd if jac else "StumpLook_%s_" + sd + ("_0%d00" if sd == "R" else "_%d000") % (1 if lv == "" else 2)) % part; tint = (.62, .63, .66) if "TINT" in wear else (1, 1, 1)
    order = [(ci, (1, 1, 1)), (wear, tint)] if jac else [(wear, tint), (ci, (1, 1, 1))]; ch = S.compose(sex, order + [("Trousers", (1, 1, 1))], skin="Body/" + bn, alt=(ci,))[0][3]
    ms = [O.body(W, Image.fromarray((np.clip(ch, 0, 1) * 255).astype(np.uint8)), sex), O.inward(P.posed_x(S.media("models_X/" + S.xml(ci)["AF" if F else "AM"].replace("\\", "/") + ".X"), O.stump_tex("LowerLeg", bn), W))]
    if jac: m_ = S.xml(wear)["F" if F else "M"].replace("\\", "/"); ms.append(O.mesh(re.sub(r"(?i)^(media/models_x/)?skinned/", "", m_) + ("" if m_[-2:].lower() == ".x" else ".x"), S.media("textures/" + S.xml(wear)["tex"][0].replace("\\", "/") + ".png"), W))
    ms += [O.mesh(os.path.join("Clothes", "Kate_Trousers.x" if F else "Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", "TrousersMesh_Black.png"), .25, seed=6), W), O.female_hair("Bob", W, (60, 40, 28)) if F else O.hair("Short", W, (46, 34, 26))]
    T = lambda n: os.path.join(MOD, "textures", "Prosthesis", n + ".png"); X = lambda n: os.path.join(MX, "Prosthesis", "%s_%s_%s.X" % (n, sd, sex[0])); ms += [P.posed_x(X("base" + tier + lv + ("Under" if jac and lv != "Wrist" else "")), T(TEX[tier]), W), P.posed_x(X("head" + hd), T(htx), W)]
    if item: ms.append(held(P, item, W))
    d = offx * np.array([np.cos(np.radians(205)), 0, -np.sin(np.radians(205))]) - (np.array([1, 0, 1]) * W["Bip01_Pelvis"][3, :3] if center else 0)
    for m in ms: m["v"] = np.asarray(m["v"], float) + d
    return ms, {b: W0["Bip01_%s_%s" % (sd, b)][3, :3] + d for b in ("Hand", "Forearm", "UpperArm", "Finger1")}
_C = {}
def _clip(n):
    import pose_x as P
    if n not in _C: _C[n] = P.load_clip(os.path.join(P.ANIMS, "Bob", n + ".X"))
    return _C[n]
def held(P, item, W):                                          # como el juego: el origen del arma en Bip01_Prop1
    G = os.path.dirname(P.ANIMS); vs, fs, uvs = [], [], []
    def walk(node, parent):
        for fr in node.all("Frame"):
            f = fr.child("FrameTransformMatrix"); m = (np.array(f.data[:16], float).reshape(4, 4) if f else np.eye(4)) @ parent
            for me in fr.all("Mesh"): d = P.pzx.read_mesh(me); b = sum(map(len, vs)); vs.append((np.hstack([np.array(d["verts"], float), np.ones((len(d["verts"]), 1))]) @ m)[:, :3]); uvs.append(np.array(d["uvs"], float)); fs.append(np.array([list(q) for q in d["faces"]], int) + b)
            walk(fr, m)
    walk(P.pzx.parse(os.path.join(G, "models_X", item[0])), np.eye(4)); V = np.vstack(vs); return {"v": (np.hstack([V, np.ones((len(V), 1))]) @ W["Bip01_Prop1"])[:, :3], "f": np.vstack(fs), "uv": np.vstack(uvs), "tex": os.path.join(G, "textures", item[1])}
bl = lambda p, up=0.: [float(p[0] * 10), float(-p[2] * 10), float(p[1] * 10 + up)]
def job(j):
    import pose_x as P
    P.OUT = OUT; nm, people, view = j; ms, foc = [], None
    for a in people: m, J = person(*a); ms += m; foc = foc or J
    P.export(nm, ms); az, zoom, el, f = view; return nm, [nm, az, bl(foc["Hand"] * .7 + foc["Forearm"] * .3) if f == "arm" else bl(foc["Hand"] * 1.7 - foc["Forearm"] * .7) if f == "saw" else bl(foc["Hand"] * 2.5 - foc["Forearm"] * 1.5) if f == "bar" else f, zoom, el]
def jobs():
    A_ = ("Wood", "Scrap", "Mech", "Med", "Cyber"); L = []
    if MODE == "still":
        for t, lv in zip(A_, ("", "Wrist", "Wrist", "", "Upper")): L.append(("run_" + t, [(t, lv, "Bob_Run", .30, None)], (235, 3.4, 14, "arm")))
        for t in A_[:2]: L.append(("push_" + t, [(t, "", "Bob_AimShove", .35, None)], (215, 3.2, 16, "arm"))) if False else L.append(("sneak_" + t, [(t, "Wrist" if t == "Wood" else "", "Bob_WalkSneak", .5, None)], (235, 3.2, 14, "arm")))
        for t in A_[2:]: L.append(("axe_" + t, [(t, "Wrist", "Bob_IdleAim1Hand", .12, AXE)], (225, 2.7, 14, "arm")))
        for t in A_[2:]: L.append(("gun_" + t, [(t, "", "Bob_IdleAimHandgun", .1, GUN)], (225, 2.5, 14, "arm")))
        for t, lv in zip(A_[2:], ("Upper", "", "Wrist")): L.append(("fire_" + t, [(t, lv, "Bob_Idle2H_Heavy", .0, FAXE)], (215, 3.0, 14, "arm")))
        for t, fr_ in zip(A_[:4], (.25, .25, .25, .25)): L.append(("hit_" + t, [(t, "", "Bob_Attack1Hand01_Hit", .30, AXE if t in A_[2:] else None)], (215, 3.4, 14, "arm")))
    elif MODE == "wear":
        for w_ in ("Tshirt_DefaultTEXTURE_TINT", "Shirt_Lumberjack", "Jacket_ArmyOliveDrab"):
            for t, lv in (("Med", "Wrist"), ("Mech", ""), ("Cyber", "Upper")): L.append(("w_%s_%s" % (w_[:6], t), [(t, lv, "Bob_Idle", .1, None, 0., True, "Male", w_)], (215, 4.6, 12, "arm")))
        L.append(("w_f1", [("Med", "", "Bob_Idle", .1, None, 0., True, "Female")], (215, 4.6, 12, "arm"))); L.append(("w_f2", [("Cyber", "Upper", "Bob_Run", .3, None, 0., True, "Female")], (215, 4.6, 12, "arm"))); L.append(("w_f3", [("Scrap", "Wrist", "Bob_Idle", .1, None, 0., True, "Female", "Shirt_Lumberjack")], (215, 4.6, 12, "arm")))
    elif MODE == "rest":
        E_ = "Tshirt_DefaultTEXTURE_TINT"; q = lambda n, t, lv, cl, f, sx, sd, v: L.append((n, [(t, lv, cl, f, None, 0., True, sx, E_, sd)], v))
        for t, lv in zip(A_, ("Wrist", "", "Wrist", "Upper", "")): q("l_" + t, t, lv, "Bob_Run", .8, "Male", "L", (145, 3.2, 14, "arm"))
        for t, lv in zip(A_, ("Upper", "Upper", "", "Wrist", "Wrist")): q("f_" + t, t, lv, "Bob_Idle", .1, "Female", "R", (215, 4.2, 12, "arm"))
        for n, t, lv, cl in (("a", "Mech:Chainsaw", "", "Bob_Idle"), ("b", "Cyber:Chainsaw", "Wrist", "Bob_Attack1Hand01_Hit"), ("c", "Scrap:Bayonet", "", "Bob_Idle"), ("d", "Mech:Bayonet", "Wrist", "Bob_Attack1Hand01_Hit")): q("h_" + n, t, lv, cl, .3, "Male", "R", (215, 4.6, 14, "arm"))
        q("h_e", "Med", "Wrist", "Bob_RunSneak", .5, "Male", "R", (250, 1.8, 14, "arm"))
    elif MODE == "saw":
        T_ = "Tshirt_DefaultTEXTURE_TINT"
        for n, t, lv, cl, f, v in (("a", "Mech:Chainsaw", "", "Bob_Idle", .1, (215, 6.5, 12, "arm")), ("b", "Mech:Chainsaw", "", "Bob_Idle", .1, (270, 5.5, 14, "arm")), ("c", "Scrap:Chainsaw", "Wrist", "Bob_Idle", .1, (325, 5.5, 14, "arm")), ("d", "Mech:Chainsaw", "", "Bob_Attack1Hand01_Hit", .3, (215, 7., 14, "arm")), ("e", "Cyber:Chainsaw", "Upper", "Bob_Run", .3, (250, 6.5, 14, "arm")), ("f", "Scrap:Chainsaw", "", "Bob_Attack1Hand01_Hit", .45, (160, 7., 20, "arm"))): L.append(("sw_" + n, [(t, lv, cl, f, None, 0., True, "Male", T_)], v))
    elif MODE == "sawc":
        T_ = "Tshirt_DefaultTEXTURE_TINT"
        for n, t, lv, cl, f, sx, v in (("a", "Mech:Chainsaw", "", "Bob_Idle", .1, "Male", (190, 3.1, 8, "saw")), ("b", "Mech:Chainsaw", "", "Bob_Idle", .1, "Male", (240, 3.1, 10, "saw")), ("c", "Mech:Chainsaw", "", "Bob_Idle", .1, "Male", (330, 3.1, 14, "saw")), ("d", "Scrap:Chainsaw", "Wrist", "Bob_Attack1Hand01_Hit", .3, "Male", (190, 3.6, 24, "saw")), ("e", "Scrap:Chainsaw", "Wrist", "Bob_Run", .3, "Female", (235, 4.2, 14, "saw")), ("f", "Med:Chainsaw", "", "Bob_Idle", .1, "Female", (215, 4.6, 12, "saw"))): L.append(("sc_" + n, [(t, lv, cl, f, None, 0., True, sx, T_)], v))
    elif MODE in ("chain", "chainatk"):                               # cadena en marcha: primer plano (un paso = 8 cuadros) y atacando
        n = 8 if MODE == "chain" else 24; T_ = "Tshirt_DefaultTEXTURE_TINT"
        for k in range(n):
            if MODE == "chain": L.append(("chain_%02d" % k, [("Mech:Chainsaw", "", "Bob_Attack1Hand01_Hit", .45, None, 0., True, "Male", T_, "R", k / 64)], (200, 4.4, 14, "bar")))
            else: L.append(("chainatk_%02d" % k, [("Mech:Chainsaw", "", "Bob_Attack1Hand01_Hit", k / (n - 1), None, 0., True, "Male", T_, "R", k * .055)], (200, 10., 12, [0, 0, 5.0])))
    elif MODE == "cyber":
        T_ = "Tshirt_DefaultTEXTURE_TINT"
        for n, lv, cl, f, sx, it, v in (("a", "", "Bob_Idle", .1, "Male", None, (215, 3.6, 12, "arm")), ("b", "Upper", "Bob_Idle", .1, "Male", None, (215, 3.6, 12, "arm")), ("c", "", "Bob_IdleAimHandgun", .1, "Male", GUN, (225, 2.7, 14, "arm")), ("d", "", "Bob_Run", .3, "Male", None, (235, 3.4, 14, "arm")), ("e", "", "Bob_Idle", .1, "Female", None, (215, 3.6, 12, "arm"))): L.append(("cy_" + n, [("Cyber", lv, cl, f, it, 0., True, sx, T_)], v))
    elif MODE == "poke":
        for t in ("Med", "Cyber"):
            for cl, fr_, it in (("Bob_IdleAimHandgun", .25, GUN), ("Bob_Attack1Hand01_Hit", .25, AXE), ("Bob_AttackBat01_Hit", .5, None)):
                for az in (215, 300): L.append(("pk_%s_%s_%d" % (t, cl[4:12], az), [(t, "Upper", cl, fr_, it)], (az, 3.4, 14, "arm")))
        for t in ("Mech", "Med"):
            for cl, fr_ in (("Bob_RunSneak", .5), ("Bob_ClimbRope", .5), ("Bob_Attack1Hand01_Hit", .25)): L.append(("pw_%s_%s" % (t, cl[4:12]), [(t, "Wrist", cl, fr_, None)], (250, 1.5, 14, "arm")))
    else:
        n = 16 if MODE == "run" else 22; ar = A_ if MODE == "run" else A_[2:]; lv = ("", "Wrist", "", "Wrist", "") if MODE == "run" else ("", "Wrist", "Upper"); cl, it = ("Bob_Run", None) if MODE == "run" else ("Bob_Attack1Hand01_Hit", AXE); w = .40 if MODE == "run" else .52
        for k in range(n): L.append(("%s_%02d" % (MODE, k), [(t, l, cl, k / n if MODE == "run" else k / (n - 1), it, (i - (len(ar) - 1) / 2) * w) for i, (t, l) in enumerate(zip(ar, lv))], (205, 20.5 if MODE == "run" else 16.5, 12, [0, 0, 5.0])))
    return L
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); J = jobs()
    with ProcessPoolExecutor(6) as ex: R = dict(ex.map(job, J))
    json.dump(R, open(os.path.join(OUT, "tomb_jobs.json"), "w")); print(",".join(R))
