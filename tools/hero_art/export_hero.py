"""Escena de la imagen principal: superviviente con brazo cyber + pierna mecanica + hacha, y zombis de fondo.
Uso: python hero_art/export_hero.py -> out/hero/scene"""
import os, sys
sys.argv = sys.argv[:1]
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, T)
src = open(os.path.join(T, "export_workshop33.py"), encoding="utf-8").read().split("# ---- brazos")[0]
src = src.replace("os.path.abspath(__file__)", repr(os.path.join(T, "x.py")))
head, tail = src.split("# ---- héroe")
exec(compile(head, "ws33", "exec"))
full = open(os.path.join(T, "export_workshop33.py"), encoding="utf-8").read()
h0 = full.index("GAME = os.path.dirname(P.ANIMS)"); h1 = full.index("# 2026-10-18 (pedido)")
exec(compile(full[h0:h1], "held", "exec"))
P.OUT = os.path.join(T, "out", "hero", "scene"); os.makedirs(P.OUT, exist_ok=True)
def zclip(name, frac):
    c = P.load_clip(os.path.join(P.ANIMS, "Zombie", name)); t = max(k[-1][0] for kk in c["keys"].values() for k in kk.values())
    return P.worlds_at(c, frac * t, False)

def crisp(im, k=4, con=1.45):
    """Textura del cuerpo ampliada con Lanczos, enfocada y con mas contraste: de cerca, la de 256 px lava los ojos."""
    from PIL import Image, ImageFilter, ImageEnhance
    a = im.split()[3].resize((im.width * k, im.height * k), Image.NEAREST)
    r = im.convert("RGB").resize(a.size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(5, 160, 0))
    x = np.asarray(r, float) / 255; y = x.mean(2, keepdims=True); m = np.median(y[y > .3]) if (y > .3).any() else .5
    x = np.clip(x * np.clip(y / m, 0, 1.08) ** (con - 1) * np.array([.86, .80, .76]), 0, 1)
    r = Image.fromarray((x * 255).astype(np.uint8)); r.putalpha(a); return r

def cut_leg(me, W, tmax):
    """Pernera izquierda cortada a la altura del encaje: fuera las caras de esa pierna mas alla de tmax del muslo."""
    v = np.asarray(me["v"]); p = lambda b: W[b][3, :3]
    def dist(a, b):
        d = b - a; t = np.clip(((v - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(v - (a + t[:, None] * d), axis=1)
    L = np.minimum(dist(p("Bip01_L_Thigh"), p("Bip01_L_Calf")), dist(p("Bip01_L_Calf"), p("Bip01_L_Foot")))
    R = np.minimum(dist(p("Bip01_R_Thigh"), p("Bip01_R_Calf")), dist(p("Bip01_R_Calf"), p("Bip01_R_Foot")))
    a, d = p("Bip01_L_Thigh"), p("Bip01_L_Calf") - p("Bip01_L_Thigh"); t = ((v - a) @ d) / (d @ d)
    bad = (L < R) & (t > tmax); me["f"] = np.array([f for f in me["f"] if not bad[f].any()], int)

def slide_axe(me, k):
    """Desliza el hacha k (metros) por su mango para que la mano cibernetica se vea debajo de la hoja."""
    v = np.asarray(me["v"], float); c = v.mean(0); ax = np.linalg.svd(v - c, full_matrices=False)[2][0]
    if ax[1] < 0: ax = -ax
    me["v"] = v + ax * k; return me

def hero(W, base="Cyber", hd="CyberHand", tier="mechLeg"):
    sk = "MaleBody02"
    hide = ("RightArm", "RightHand", "LeftLeg", "LeftFoot", "RightLeg", "Crotch", "LeftArm")
    over = [O.grimy(O.clothes_tex("Shirt_Tshirt_Textures", "TShirt_Grey.png"), .35, seed=3), O.clothes_tex("Shoes_Socks_Textres", "ArmyBoots.png")]
    m = [("body", O.body(W, crisp(O.body_texture(sk, overlays=over, hide=hide)), "Male"))]
    m.append(("cloth", O.mesh(os.path.join("Clothes", "Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", "TrousersMesh_DenimBlack.png"), .35, seed=6), W)))
    cut_leg(m[-1][1], W, .36)
    m.append(("leather", O.mesh(os.path.join("Clothes", "Bob_JacketLeather.X"), JACKET, W, drop_bones=("Bip01_R_UpperArm", "Bip01_R_Forearm", "Bip01_R_Hand"), drop_w=.6)))
    m.append(("hair", O.hair(os.environ.get("HAIR", "Messy"), W, (74, 54, 38)))); m.append(("hair", O.beard("Full", W, (74, 54, 38))))
    m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "ArmStumpProst_Right_UpperArm_Male.X"), crisp(Image.open(O.stump_tex("LowerLeg", sk)).convert("RGBA")), W))))
    m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "Amputation_Left_UpperLeg_Male.X"), crisp(Image.open(O.stump_tex("UpperLeg", sk)).convert("RGBA")), W))))
    for rel, k in (("base%sUpper_R_M.X" % base, base), ("head%s_R_M.X" % hd, hd), ("%sThigh_L_M.X" % tier, tier)):
        m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", rel), ptex(k), W)))
    return m
import glob, json
from PIL import Image
JACKET = [p for p in glob.glob(os.path.join(O.CLOTHES, "**", "*.png"), recursive=True) if "leather" in os.path.basename(p).lower() and "jacket" in p.lower()]
print([os.path.relpath(p, O.CLOTHES) for p in JACKET]); JACKET = O.grimy([p for p in JACKET if "Leather_Black" in p][0], .08, seed=9)
AXE = [p for p in glob.glob(os.path.join(GAME, "textures", "**", "*.png"), recursive=True) if os.path.basename(p).lower() in ("fireaxe.png", "axe.png")]
print(AXE)
def dump(name, ms):
    P.export(name, [x[1] for x in ms])
    p = os.path.join(P.OUT, name + ".json"); d = json.load(open(p))
    for e, x in zip(d, ms): e["kind"] = x[0]
    json.dump(d, open(p, "w"))
W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0)
def turn(W, bones, pivot, deg):
    f = np.radians(deg); R = np.eye(4); R[0, 0] = R[2, 2] = np.cos(f); R[2, 0] = -np.sin(f); R[0, 2] = np.sin(f)
    c = W[pivot][3, :3].copy(); A = np.eye(4); A[3, :3] = -c; B = np.eye(4); B[3, :3] = c
    for b in bones:
        if b in W: W[b] = W[b] @ A @ R @ B
HT = float(os.environ.get("HEADTURN", "-20"))     # mira a la camara
turn(W, ["Bip01_Neck", "Bip01_Head"], "Bip01_Neck", HT * .35); turn(W, ["Bip01_Head"], "Bip01_Head", HT * .65)
dump("hero", hero(W) + [("axe", slide_axe(held("weapons/2handed/FireAxe.X", os.path.relpath(AXE[0], os.path.join(GAME, "textures")), W), .13))])
Z = [("Zombie_Walk.X", .2, "M_ZedBody01_level2", "Tshirt"), ("Zombie_Walk2.X", .5, "M_ZedBody03_level2", ""), ("Zombie_Walk3.X", .75, "M_ZedBody02_level3", ""),
     ("Zombie_Walk5.X", .35, "M_ZedBody04_level1", ""), ("Zombie_WalkStumble.X", .4, "M_ZedBody01_level3", "")]
for i, (c, f, b, _) in enumerate(Z):
    W = zclip(c, f)
    shirt = "TShirt_Grey.png"
    ms = [("body", O.body(W, O.body_texture(b, overlays=[O.grimy(O.clothes_tex("Shirt_Tshirt_Textures", shirt), .8, seed=i), O.clothes_tex("Shoes_Socks_Textres", "ArmyBoots.png")]), "Male")),
          ("cloth", O.mesh(os.path.join("Clothes", "Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", "TrousersMesh_Black.png"), .4, seed=i), W))]
    if i != 1: ms.append(("hair", O.hair(("Short", "Messy")[i % 2], W, (40, 34, 30))))
    dump("zed%d" % i, ms)
