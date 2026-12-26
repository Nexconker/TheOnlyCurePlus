"""Personajes de los contextos: amputacion (amp), militar (mil), motosierra (saw), nieve (snow). -> out/hero/scene/ctx_*.json"""
import os, sys
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(T, "hero_art", "export_hero.py"), encoding="utf-8").read()
a, b = s.split('W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0)\n'); b = b[:b.index("HT = float")]
exec(compile(a + b, os.path.join(T, "hero_art", "x.py"), "exec"))
DEV = "C:/Users/nexco/Zomboid/mods/TheOnlyCurePlusDev/42/media"
SH = lambda n: O.clothes_tex("Shirt_Tshirt_Textures", n); BOOT = O.clothes_tex("Shoes_Socks_Textres", "ArmyBoots.png")
CL = lambda n: os.path.join("Clothes", n)
def bones(name, W): json.dump({k: [float(v[3, 0] * 10), float(v[3, 2] * 10), float(v[3, 1] * 10)] for k, v in W.items()}, open(os.path.join(P.OUT, name + "_bones.json"), "w"))
def out(m, d):
    v = np.asarray(m["v"], float); n = np.zeros_like(v)
    for f in m["f"]:
        fn = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]); n[list(f)] += fn
    m["v"] = v + n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9) * d; return m
def fig(W, sex, shirts, hide=(), arm=None, leg=None, stumpleg=None, meshes=(), hair=None, beard=None, sk=2, grime=.3, trous=None, trous_cut=None, blood=0):
    F = sex == "Female"; body = ("FemaleBody%02d" if F else "MaleBody%02d") % sk; hd = list(hide); SX, sx = ("Female", "F") if F else ("Male", "M")
    if arm: hd += [SIDE[arm[0]] + h for h in ARM_HIDE[arm[1]]]
    if leg: hd += [SIDE[leg[0]] + h for h in LEG_HIDE[leg[1]]]
    if stumpleg: hd += [SIDE[stumpleg[0]] + h for h in LEG_HIDE[stumpleg[1]]]
    if trous: hd += ["LeftLeg", "RightLeg", "Crotch"]
    m = [("body", O.body(W, crisp(O.body_texture(body, overlays=[O.grimy(x, grime, seed=3, blood=blood) for x in shirts] + [BOOT], hide=tuple(hd))), SX))]
    ST = lambda fold: crisp(Image.open(O.stump_tex(fold, body)).convert("RGBA"))
    if trous:
        t = O.mesh(CL("Kate_Trousers.x" if F else "Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", trous), grime, seed=6), W)
        if trous_cut: cut_leg(t, W, trous_cut)
        m.append(("cloth", t))
    for kind, x in meshes: m.append((kind, x))
    if hair: m.append(("hair", O.female_hair(hair[0], W, hair[1]) if F else O.hair(hair[0], W, hair[1])))
    if beard: m.append(("hair", O.beard(beard[0], W, beard[1])))
    if arm:
        s_, l, ba, he = arm
        m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "ArmStumpProst_%s_%s_%s.X" % (SIDE[s_], ARM_PART[l], SX)), ST("LowerLeg"), W))))
        m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", "base%s%s_%s_%s.X" % (ba, l, s_, sx)), ptex(ba), W)))
        m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", "head%s_%s_%s.X" % (he, s_, sx)), ptex(he), W)))
    for lg in (leg, stumpleg):
        if lg: m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "Amputation_%s_%s_%s.X" % (SIDE[lg[0]], LEG_PART[lg[1]], SX)), ST(LEG_PART[lg[1]]), W))))
    if leg: m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", "%s%s_%s_%s.X" % (leg[2], leg[1], leg[0], sx)), ptex(leg[2]), W)))
    return m
BR = (74, 54, 38)
def rot_about(W, names, pivot, R):
    A = np.eye(4); A[3, :3] = -pivot; B = np.eye(4); B[3, :3] = pivot; M = np.eye(4); M[:3, :3] = R.T
    for b in names: W[b] = W[b] @ A @ M @ B
def align(u, v):
    u, v = u / np.linalg.norm(u), v / np.linalg.norm(v); c = np.cross(u, v); s_ = np.linalg.norm(c); d = u @ v
    if s_ < 1e-9: return np.eye(3)
    K_ = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + K_ + K_ @ K_ * ((1 - d) / s_ ** 2)
def g3(p): return np.array([p[0], p[2], p[1]], float) / 10            # Blender (x10) -> juego
def ik(W, S_, wrist, pole):
    """Brazo S_ con la muneca en 'wrist' y el codo hacia 'pole' (coordenadas de Blender)."""
    n = lambda *k: [b for b in W if "_%s_" % S_ in b and any(x in b for x in k)]
    lo = n("Fore", "Hand", "Finger", "Thumb"); up = lo + n("UpperArm", "UpArm"); U, F, H = ["Bip01_%s_%s" % (S_, x) for x in ("UpperArm", "Forearm", "Hand")]
    p = lambda b: W[b][3, :3].copy(); a, c = p(U), g3(wrist); l1, l2 = np.linalg.norm(p(F) - a), np.linalg.norm(p(H) - p(F)); d = c - a; D = min(np.linalg.norm(d), (l1 + l2) * .999); d /= np.linalg.norm(d)
    x = (l1 ** 2 - l2 ** 2 + D ** 2) / (2 * D); h = np.sqrt(max(l1 ** 2 - x ** 2, 0)); q = g3(pole) - a; q -= d * (q @ d); q /= np.linalg.norm(q); e = a + d * x + q * h
    rot_about(W, up, a, align(p(F) - a, e - a)); rot_about(W, lo, p(F), align(p(H) - p(F), c - p(F)))
def static(mesh, tex, M):
    I = {"Bip01_Prop1": M}; return held(mesh, tex, I)
def helmet(W): return static("Static/Clothes/M_ArmyHelmet.X", "Clothes/Hat/ArmyHelmet.png", W["Bip01_Head"])
RX180 = np.diag([1., -1, -1, 1])
def do(name, W, ms): dump("ctx_" + name, ms); bones("ctx_" + name, W)

# --- amputacion: serrando su propio antebrazo izquierdo, apoyado en el banco
W = clip_w("Bob_IdleSawSmallItem.x", .3); turn(W, ["Bip01_Head"], "Bip01_Head", float(os.environ.get("AMPTURN", "-10")))
ik(W, "L", (1.10, -1.75, 6.16), (3.0, .3, 5.2))
_hn = [b for b in W if "_L_" in b and any(x in b for x in ("Hand", "Finger", "Thumb"))]; _h, _f = W["Bip01_L_Hand"][3, :3].copy(), W["Bip01_L_Finger1"][3, :3].copy()
rot_about(W, _hn, _h, align(_f - _h, g3((-.05, -1, -.02))))
ik(W, "R", (-1.02, -1.15, 6.86), (-3.2, .6, 6.0))
turn(W, ["Bip01_Head"], "Bip01_Head", 0); HP = W["Bip01_Head"][3, :3].copy(); a_ = np.radians(float(os.environ.get("AMPUP", "16"))); rot_about(W, ["Bip01_Head"], HP, np.array([[1, 0, 0], [0, np.cos(a_), -np.sin(a_)], [0, np.sin(a_), np.cos(a_)]]))
M = np.eye(4); t_ = np.radians(-6); M[1, :3] = (np.cos(t_), np.sin(t_), -.02); M[2, :3] = (-np.sin(t_), np.cos(t_), 0); M[0, :3] = np.cross(M[1, :3], M[2, :3]); M[3, :3] = g3((-.62, -1.2, 6.80))
do("amp", W, fig(W, "Male", [SH("TShirt_White.png")], trous="TrousersMesh_Denim.png", hair=("Messy", BR), beard=("Full", BR), grime=.45,
                 meshes=[]) + [("axe", static(DEV + "/models_X/Weapons/BoneSaw.X", DEV + "/textures/Weapons/bonesaw.png", M))])
# --- militar
W = clip_w("Bob_IdleRifle.X", 0); turn(W, ["Bip01_Neck", "Bip01_Head"], "Bip01_Neck", -8)
V = out(O.mesh(CL("Bob_BulletVest.X"), O.grimy(O.clothes_tex("BulletVest", "Vest_BulletCamoGreen.png"), .25, seed=2), W), .003)
HE = helmet(W)
RI = held("weapons/firearm/M16_Rifle.x", "weapons/firearm/M16_Rifle.png", W)
do("mil", W, fig(W, "Male", [SH("Shirt_CamoGreen.png")], arm=("R", "Upper", "Mech", "MechHand"), leg=("L", "Thigh", "mechLeg"), trous="TrousersMesh_CamoGreen.png", trous_cut=.36, beard=("Chin", BR),
                 meshes=[("cloth", V), ("cloth", HE)]) + [("gun", RI)])
W = clip_w("Bob_IdleAimRifle.X", 0)
V = out(O.mesh(CL("Bob_BulletVest.X"), O.clothes_tex("BulletVest", "Vest_BulletCamoGreen.png"), W), .003); HE = helmet(W)
do("mil2", W, fig(W, "Male", [SH("Shirt_CamoGreen.png")], trous="TrousersMesh_CamoGreen.png", meshes=[("cloth", V), ("cloth", HE)]) + [("gun", held("weapons/firearm/M16_Rifle.x", "weapons/firearm/M16_Rifle.png", W))])
# --- motosierra
W = clip_w("Bob_Attack1Hand01_Hit.X", .25); turn(W, ["Bip01_Head"], "Bip01_Head", -12)
do("saw", W, fig(W, "Male", [SH("Shirt_LumberjackRed.png")], arm=("R", "", "Mech", "Chainsaw"), trous="TrousersMesh_Denim.png", hair=("GreasedBack", (46, 34, 26)), grime=.5))
# --- nieve: muleta y pierna izquierda amputada bajo la rodilla
W = clip_w(DEV + "/anims_X/Bob/TOC_Crutch_Walk_L_R.X", .2)
PJ = O.mesh(CL("Kate_JacketPaddedDOWN.x"), O.grimy(O.clothes_tex("JacketPadded", "PaddedJacket.png"), .2, seed=2), W)
SC = out(O.mesh(CL("Kate_Scarf.X"), O.clothes_tex("Scarf", "Scarf_StripeRedWhite.png"), W), .002)
do("snow", W, fig(W, "Female", [SH("TShirt_Grey.png")], hide=("LeftArm", "RightArm"), stumpleg=("L", ""), trous="TrousersMesh_DenimBlack.png", trous_cut=.80, hair=("Bob", (150, 66, 34)),
                  meshes=[("cloth", PJ), ("cloth", SC)]) + [("axe", static(DEV + "/models_X/Weapons/Crutch.X", DEV + "/textures/Weapons/crutch.png", RX180 @ W["Bip01_Prop1"]))])
# --- zombis que se lanzan (motosierra)
for i, (c, f, b_) in enumerate([("Zombie_Lunge.X", .5, "M_ZedBody02_level2"), ("Zombie_Idle_LungeHigh.X", .5, "M_ZedBody01_level3")]):
    W = zclip(c, f); do("lunge%d" % i, W, fig(W, "Male", [SH("TShirt_Grey.png")], trous="TrousersMesh_Black.png", grime=.6)[:0] + [("body", O.body(W, O.body_texture(b_, overlays=[O.grimy(SH("TShirt_Grey.png"), .8), BOOT], hide=("LeftLeg", "RightLeg", "Crotch")), "Male")), ("cloth", O.mesh(CL("Bob_Trousers.x"), O.clothes_tex("Trousers_Mesh", "TrousersMesh_Black.png"), W))])

# --- solo el brazo con el hacha en alto
for tag, ba, he in (("arm", "Cyber", "CyberHand"), ("armm", "Mech", "MechHand")):
    W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0); U = W["Bip01_R_UpperArm"][3, :3] * 10; U = np.array([U[0], U[2], U[1]])
    par = ("Prop1",); hands = [b for b in W if ("_R_" in b and any(x in b for x in ("Fore", "Hand", "Finger", "Thumb"))) or b == "Bip01_Prop1"]
    P0 = W["Bip01_Prop1"] @ np.linalg.inv(W["Bip01_R_Hand"])                       # el hacha sigue a la mano
    ik(W, "R", U + np.array([.10, -.15, 2.62]), U + np.array([-3, -.6, 1])); W["Bip01_Prop1"] = P0 @ W["Bip01_R_Hand"]
    # muneca ladeada en el plano de la imagen (camara az=60) para que el hacha quede en diagonal
    az = np.radians(60); d = np.array([-np.sin(az), 0, np.cos(az)]); f = np.radians(float(os.environ.get("TILT", "24"))); Kx = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]])
    rot_about(W, [b for b in hands if "Fore" not in b], W["Bip01_R_Hand"][3, :3].copy(), np.eye(3) + np.sin(f) * Kx + (1 - np.cos(f)) * Kx @ Kx)
    curl = float(os.environ.get("CURL", "-28"))
    if curl:                                                                       # cerrar mas los dedos alrededor del mango (giran sobre su eje Y local)
        for fb, sg in (("Bip01_R_Finger1", 1),):
            ax = W[fb][1, :3] / np.linalg.norm(W[fb][1, :3]); f = np.radians(curl * sg); Kx = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            rot_about(W, [b for b in W if b.startswith(fb)], W[fb][3, :3].copy(), np.eye(3) + np.sin(f) * Kx + (1 - np.cos(f)) * Kx @ Kx)
    axe = held("weapons/2handed/FireAxe.X", "weapons/2handed/FireAxe.png", W); v = np.asarray(axe["v"]); c0 = v.mean(0); h = np.linalg.svd(v - c0, full_matrices=False)[2][0]; h = h if h[1] > 0 else -h
    for _ in range(3): q = (v - c0) @ h; low = v[q < np.quantile(q, .5)]; h2 = np.linalg.svd(low - low.mean(0), full_matrices=False)[2][0]; h = h2 if h2 @ h > 0 else -h2
    dx, dn = [float(x) / 10 for x in os.environ.get("GRIP", "-0.08,0.22").split(",")]                # mover el mango: hacia los dedos / hacia la palma
    fw = W["Bip01_R_Finger1"][3, :3] - W["Bip01_R_Hand"][3, :3]; fw -= h * (fw @ h); fw /= np.linalg.norm(fw); pn = np.cross(h, fw)
    axe["v"] = v + h * float(os.environ.get("SLIDE", ".16")) + fw * dx + pn * dn
    ms = [("pros", P.posed_x(os.path.join(MX, "Prosthesis", "base%sUpper_R_M.X" % ba), ptex(ba), W)), ("pros", P.posed_x(os.path.join(MX, "Prosthesis", "head%s_R_M.X" % he), ptex(he), W)),
          ("axe", axe)]
    do(tag, W, ms); print(tag, [(np.asarray(m[1]["v"]).min(0) * 10).round(1).tolist() + (np.asarray(m[1]["v"]).max(0) * 10).round(1).tolist() for m in ms])
