"""Personajes y objetos de las imagenes del Workshop 3.6 (modelos nuevos de out/ws36/media). python ws_art/export_ws36.py [nombre...] -> out/ws36/scene"""
import os, sys, json, re
ONLY = sys.argv[1:]; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TOC_MEDIA"] = os.path.join(T, "out", "ws36", "media")
sys.argv = sys.argv[:1]; os.chdir(T); sys.path.insert(0, T)
import builtins; _pr = builtins.print; builtins.print = lambda *a, **k: None
s = open("hero_art/export_ctx.py", encoding="utf-8").read(); s = s[:s.index("# --- amputacion")].replace("os.path.abspath(__file__)", repr(os.path.join(T, "hero_art", "x.py")))
exec(compile(s, os.path.join(T, "hero_art", "x.py"), "exec")); builtins.print = _pr
DEV = MOD; TEX["cyberLeg"] = "cyberLeg"; TEX["mechLeg"] = "mechLeg"; P.OUT = os.path.join(T, "out", "ws36", "scene"); TMP = os.path.join(T, "out", "ws36", "tex"); os.makedirs(TMP, exist_ok=True)
def decal(tex, name):
    """textura + calcomania tal como la dibuja el juego (espacio 256x256 sobre todo el atlas)"""
    if not name: return tex
    g = lambda t: re.search("<%s>(.*?)</" % t, x).group(1); x = open(os.path.join(MOD, "..", "..", "..", "..", "stage", "TheOnlyCurePlus", "42", "media", "clothing", "clothingDecals", name + ".xml")).read() if 0 else open(os.path.join(T, "..", "stage", "TheOnlyCurePlus", "42", "media", "clothing", "clothingDecals", name + ".xml")).read()
    im = Image.open(tex).convert("RGBA"); im = im.resize((1024, 1024 * im.height // im.width), 0); kx, ky = im.width / 256, im.height / 256; X, Y, w, h = (int(g(k)) for k in ("x", "y", "width", "height"))
    d = Image.open(os.path.join(MOD, "textures", g("texture") + ".png")).convert("RGBA").resize((round(w * kx), round(h * ky)), Image.LANCZOS); im.alpha_composite(d, (round(X * kx), round(Y * ky)))
    p = os.path.join(TMP, os.path.basename(tex)[:-4] + "_" + name + ".png"); im.save(p); return p
def cut(me, W, side, tmax):
    v = np.asarray(me["v"]); p = lambda b: W["Bip01_" + b][3, :3]; o = "R" if side == "L" else "L"
    def dist(a, b): d = b - a; t = np.clip(((v - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(v - (a + t[:, None] * d), axis=1)
    dl = lambda q: np.minimum(dist(p(q + "_Thigh"), p(q + "_Calf")), dist(p(q + "_Calf"), p(q + "_Foot"))); a, d = p(side + "_Thigh"), p(side + "_Calf") - p(side + "_Thigh"); t = ((v - a) @ d) / (d @ d); dk = p(side + "_Foot") - p(side + "_Calf"); t2 = ((v - p(side + "_Calf")) @ dk) / (dk @ dk)
    t = np.where(t < 1, t, 1 + np.clip(t2, 0, None)); bad = (dl(side) < dl(o)) & (t > tmax); me["f"] = np.array([f for f in me["f"] if not bad[f].any()], int)
def who(W, sex, shirts=("TShirt_Grey.png",), arms=(), legs=(), stumps=(), lower="shorts", cuts=(), hair=None, beard=None, sk=2, grime=.3, blood=0, meshes=(), hide=(), boots=True, headonly=False):
    F = sex == "Female"; body = ("FemaleBody%02d" if F else "MaleBody%02d") % sk; hd = list(hide); SX, sx = ("Female", "F") if F else ("Male", "M")
    for a in arms: hd += [SIDE[a[0]] + h for h in ARM_HIDE[a[1]]]
    for l in list(legs) + list(stumps): hd += [SIDE[l[0]] + h for h in LEG_HIDE[l[1]]]
    over = [O.grimy(SH(x), grime, seed=3, blood=blood) for x in shirts]
    if lower == "shorts": over.append(O.clothes_tex("Shorts_Textures", "LongShorts_Denim.png"))
    else: hd += ["LeftLeg", "RightLeg", "Crotch"]
    if boots: over.append(BOOT)
    m = [("body", O.body(W, crisp(O.body_texture(body, overlays=over, hide=tuple(hd))), SX))]; ST = lambda f: crisp(Image.open(O.stump_tex(f, body)).convert("RGBA"))
    if lower != "shorts":
        t = O.mesh(CL("Kate_Trousers.x" if F else "Bob_Trousers.x"), O.grimy(O.clothes_tex("Trousers_Mesh", lower), grime, seed=6), W)
        for sd, tm in cuts: cut(t, W, sd, tm)
        m.append(("cloth", t))
    m += list(meshes)
    if hair: m.append(("hair", O.female_hair(hair[0], W, hair[1]) if F else O.hair(hair[0], W, hair[1])))
    if beard: m.append(("hair", O.beard(beard[0], W, beard[1])))
    for a in arms:
        s_, l, ba, he, pa = (*a, None)[:5]
        m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "ArmStumpProst_%s_%s_%s.X" % (SIDE[s_], ARM_PART[l], SX)), ST("LowerLeg"), W))))
        for n, k_ in (("base%s%s" % (ba, l), ba), ("head" + he, he)): m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", "%s_%s_%s.X" % (n, s_, sx)), ptex(k_, pa), W)))
    for l in list(legs) + list(stumps): m.append(("body", O.inward(P.posed_x(os.path.join(MX, "Amputation", "Amputation_%s_%s_%s.X" % (SIDE[l[0]], LEG_PART[l[1]], SX)), ST(LEG_PART[l[1]]), W))))
    for l in legs: s_, lv, ti, pa, de = (*l, None, None)[:5]; m.append(("pros", P.posed_x(os.path.join(MX, "Prosthesis", "%s%s_%s_%s.X" % (ti, lv, s_, sx)), decal(ptex(ti, pa), de), W)))
    return m
import re
from scipy import ndimage
import sim_clothes as C_; C_.MOD = os.path.join(T, "out", "ws36", "media"); C_.N = 1024
STG = os.path.join(T, "..", "stage", "TheOnlyCurePlus", "42", "media")
def _media(p, _o=C_.media):
    p = p.replace("\\", "/"); p = p[6:] if p.lower().startswith("media/") else p
    for r in (MOD, STG, C_.PZ):
        if os.path.exists(os.path.join(r, p)): return os.path.join(r, p)
    return _o(p)
C_.media = _media
_tc = {}
def _tex(p):
    """color a pixel (estilo del juego) pero contorno suave: los bajos y cuellos salian con dientes de sierra"""
    if p not in _tc:
        f = C_.media("textures/" + p + ".png")
        if not f: _tc[p] = None
        else:
            im = Image.open(f).convert("RGBA"); N_ = C_.N; a0 = np.array(im.split()[3], float) / 255; col = np.array(im, float)[..., :3] / 255
            if im.width <= 512 and 0 < (a0 > .5).mean() < 1:
                g = lambda x: ndimage.gaussian_filter(x, 1.1 * im.width / 256); hard = ndimage.binary_dilation(a0 > .5, iterations=max(1, im.width // 256)).astype(float) if "mask" not in p.lower() else (a0 > .5).astype(float); w_ = ndimage.distance_transform_edt(a0 < .5, return_indices=True)[1]; col = col[w_[0], w_[1]]
                big = np.array(Image.fromarray((g(hard) * 255).astype(np.uint8)).resize((N_, N_), Image.BICUBIC), float) / 255; a1 = np.clip((big - .5) * 9 + .5, 0, 1) * float(np.median(a0[a0 > .5]))
            else: a1 = np.array(im.split()[3].resize((N_, N_), 0), float) / 255
            _tc[p] = np.dstack([np.array(Image.fromarray((col * 255).astype(np.uint8)).resize((N_, N_), Image.LANCZOS if p.lower().startswith("body/") else Image.BICUBIC), float) / 255, a1])
    return _tc[p]
C_.tex = _tex
def shell(m, off):
    """la ropa pintada, en su propia capa a un par de milimetros de la piel: tela mate en vez de piel brillante"""
    v = np.asarray(m["v"], float); f = np.asarray(m["f"]); u, ix = np.unique(np.round(v, 5), axis=0, return_inverse=True); ix = ix.ravel(); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(u)
    for k_ in range(3): np.add.at(n, ix[f[:, k_]], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; q = dict(m); c = (v - v.mean(0)); sg = 1 if (n[ix] * c).sum() > 0 else -1; q["v"] = v + n[ix] * off * sg; return q
_mp = C_.mesh_path; C_.mesh_path = lambda q: _mp(q[2:] if q.lower().startswith("x:") else q)          # "x:" = models_X
LV = {"Wrist": 0, "": 1, "Upper": 2, "Ankle": 0, "Thigh": 2}
def dress(W, sex, items, arms=(), legs=(), stumps=(), hem=None, sk=2, hair=None, beard=None, grime=.3, blood=0, vest=""):
    """Personaje con la composicion REAL del juego: items = prendas de abajo a arriba [(ci, tinte, textura o None)]; hem = S/L/long si lleva pantalon de malla.
    StumpLook decide el codigo de carpeta (brazo I, brazo D, pierna I, pierna D) y el portador; igual que TOC/Plus/StumpLook.lua"""
    F = sex == "Female"; code = [0, 0, 0, 0]; ls = [(l[0], l[1], None) for l in stumps] + [(l[0], l[1], l) for l in legs]
    for a in arms: code["LR".index(a[0])] = LV[a[1]]
    for l in ls: code[2 + "LR".index(l[0])] = LV[l[1]]
    if vest: code[2] = code[3] = 0
    car = next((i for i in (2, 3, 0, 1) if code[i]), None); fo = "".join(map(str, code)) + vest; w1 = (1, 1, 1); L = []; over_ = {}; painted = [i for i in items if not C_.xml(i[0])["M"]]; mesh_ = [i for i in items if C_.xml(i[0])["M"]]
    def stump(part, sd, slot): L.append(("StumpLook_%s_%s_%s" % (part, sd, fo if slot == car else "N") if code[slot] else "Amputation_%s_%s" % (part, sd), w1))
    for ci, ti, tx in painted: L.append((ci, ti)); over_[ci] = tx
    alt = []
    for sd, lv, l in ls:
        stump(LEG_PART[lv], sd, 2 + "LR".index(sd))
        if l:
            tier = {"pegLeg": "PegLeg", "mechLeg": "MechLeg", "medicalLeg": "MedicalLeg", "cyberLeg": "CyberLeg"}[l[2]]; b = "%s%s_%s" % (tier, lv, sd); ci = "Prost_" + b
            if hem == "S" and lv == "Thigh": ci = "ProstLegS_" + b
            elif hem == "S": ci = "ProstLegFull_" + b if l[2] != "pegLeg" else ci
            elif hem == "L": ci = "ProstLegL_" + b
            elif hem == "long": alt.append(ci)
            L.append((ci, w1)); over_[ci] = decal(ptex(l[2], l[3] if len(l) > 3 else None), l[4] if len(l) > 4 else None)
    for a in arms:
        stump(ARM_PART[a[1]], a[0], "LR".index(a[0]))
        if a[2] is None: continue
        pa = a[4] if len(a) > 4 else None; alt.append(L[-1][0])
        L.append(("ARM:base%s%s_%s:%s" % (a[2], a[1], a[0], ptex(a[2], pa)), w1)); L.append(("ARM:head%s_%s:%s" % (a[3], a[0], ptex(a[3], pa)), w1))
    for ci, ti, tx in mesh_: L.append((ci, ti)); over_[ci] = tx
    SX, sx = ("Female", "F") if F else ("Male", "M"); skin = "Body/%sBody%02d" % (SX, sk); flags = [True] * 16; folder = C_.BODY; data = []
    for ci, ti in reversed(L):
        if ci.startswith("ARM:"): _, m, t = ci.split(":", 2); data.append(("Prosthesis/%s_%s" % (m, sx), t, ti, [True] * 16, "none", ci)); continue
        x = C_.xml(ci); model = x["AM" if not F else "AF"] if ci in alt and x["AM"] and x["AM"] != "null" else x["F" if F else "M"]; mf = x["mf"] if x["mf"].lower() != C_.BODY.lower() else folder; fl = [True] * 16 if mf.lower() == "none" else list(flags)
        t = over_.get(ci) or ((x["tex"] or [None])[0] if model else (x["base"] or x["tex"])[0]); t = (x["tex"][min((20 if F else 0) + sk - 1, len(x["tex"]) - 1)]) if ("tump" in ci or "Amput" in ci) else t
        data.append((model, t, ti, fl, mf, ci))
        for i in x["masks"]:
            for j in C_.SUBS.get(i, (i,)): flags[j] = False
        if x["uf"].lower() != C_.BODY.lower(): folder = x["uf"]
    rgba = lambda t: np.array(Image.open(t).convert("RGBA").resize((C_.N, C_.N), 0), float) / 255 if ":" in str(t)[:3] else C_.tex(t.replace("\\", "/")).copy()
    def dirt(t, seed): im = Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8), "RGBA"); return np.array(O.grimy(im, grime, blood=blood, seed=seed), float) / 255
    Z_ = np.zeros((C_.N, C_.N, 4)); ch = C_.over(Z_, C_.tex(skin), C_.region(flags, folder)); lay = {"cloth": Z_, "leather": Z_}; ms = []
    for k_, (model, t, ti, fl, mf, ci) in enumerate(reversed(data)):
        if t is None: continue
        if ci.startswith("ARM:"): ms.append(("pros", P.posed_x(os.path.join(MOD, "models_X", model + ".X"), t, W))); continue
        if "Prost" in ci: m = P.posed_x(C_.mesh_path(model), t if ":" in str(t)[:3] else _media("textures/" + t + ".png"), W); ms.append(("pros", m)); continue
        T_ = rgba(t); T_[..., :3] *= np.array(ti); body_ = "tump" in ci or "Amput" in ci
        if not body_: T_ = dirt(T_, k_) if not ci.startswith("Tshirt") else T_
        if not model: q_ = "leather" if ci.startswith("Shoes") else "cloth"; lay[q_] = C_.over(lay[q_], T_, C_.region(fl, mf)); continue
        T_[..., 3] *= C_.region(fl, mf); im = Image.fromarray((np.clip(T_, 0, 1) * 255).astype(np.uint8), "RGBA"); m = P.posed_x(C_.mesh_path(model), crisp(im, 1, 1.45) if body_ else im, W); m["alpha"] = True; ms.append(("body" if body_ else "leather" if "eather" in ci else "cloth", m))
    im = Image.fromarray((np.clip(ch, 0, 1) * 255).astype(np.uint8), "RGBA"); ms.insert(0, ("body", O.body(W, crisp(im, 1, 1.45), SX)))
    for i_, (kd_, l_) in enumerate(lay.items()): m = shell(O.body(W, Image.fromarray((np.clip(l_, 0, 1) * 255).astype(np.uint8), "RGBA"), SX), .0022 + .0012 * i_); m["alpha"] = True; ms.append((kd_, m))
    if hair: ms.append(("hair", O.female_hair(hair[0], W, hair[1]) if F else O.hair(hair[0], W, hair[1])))
    if beard: ms.append(("hair", O.beard(beard[0], W, beard[1])))
    return ms
def on_back(W, mesh, tex, att="rifle_back"):
    """arma a la espalda con el anclaje del juego (models_characters.txt): hueso * traslacion * giro XYZ"""
    s = open(os.path.join(C_.PZ, "scripts/generated/models_characters.txt"), encoding="utf-8", errors="replace").read(); b = re.search(r"attachment %s\s*\{(.*?)\}" % att, s, re.S).group(1); n3 = lambda k_: np.array([float(x) for x in re.search(k_ + r"\s*=\s*([-\d. ]+)", b).group(1).split()])
    o, r = n3("offset"), np.radians(n3("rotate")); cx, cy, cz = np.cos(r); sx, sy, sz = np.sin(r); R = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); I_ = {k_: v.copy() for k_, v in W.items()}; I_["Bip01_Prop1"] = np.eye(4); m = held(mesh, tex, I_); v = np.asarray(m["v"]) @ R.T + o
    m["v"] = (np.hstack([v, np.ones((len(v), 1))]) @ W["Bip01_BackPack"])[:, :3]; return m
def boomstick(W, tilt=26., up=.13, side=.05, back=.055):
    """escopeta cruzada a la espalda, canones por encima del hombro izquierdo (licencia para que se vea de frente)"""
    I_ = {k_: v.copy() for k_, v in W.items()}; I_["Bip01_Prop1"] = np.eye(4); m = held("weapons/firearm/JS_2000.x", "weapons/firearm/DoubleBarrelShotgun.png", I_); v = np.asarray(m["v"]); v = v - (v.min(0) + v.max(0)) / 2          # canon = +y, alto = z
    sh = W["Bip01_L_UpperArm"][3, :3] - W["Bip01_R_UpperArm"][3, :3]; X_ = sh / np.linalg.norm(sh); sp = (W["Bip01_L_UpperArm"][3, :3] + W["Bip01_R_UpperArm"][3, :3]) / 2; U_ = sp - W["Bip01_Pelvis"][3, :3]; U_ -= X_ * (U_ @ X_); U_ /= np.linalg.norm(U_); B_ = np.cross(U_, X_); B_ *= np.sign(B_ @ (W["Bip01_BackPack"][3, :3] - sp)) or 1
    t = np.radians(tilt); ax = U_ * np.cos(t) + X_ * np.sin(t); sd = np.cross(ax, B_); m["v"] = sp + U_ * (up - .12) + X_ * side + B_ * (.10 + back) + v[:, 1:2] * ax + v[:, 2:] * sd + v[:, :1] * B_; return m
def ground(rel, tex, name=None):
    v, f, uv = load_x(os.path.join(MX, rel)); v = np.asarray(v, float); v = v - (v.min(0) + v.max(0)) / 2; return ("pros", {"v": v, "f": np.array([list(x) for x in f], int), "uv": np.asarray(uv, float), "tex": os.path.join(MOD, "textures", tex)})
SC = {}
def scene_(f): SC[f.__name__] = f; return f
exec(compile(open("ws_art/scenes36.py", encoding="utf-8").read(), "scenes36.py", "exec"))
for n, f in SC.items():
    if ONLY and n not in ONLY: continue
    for sub, W, ms in f():
        nm = n + ("_" + sub if sub else ""); dump(nm, ms)
        if W is not None: bones(nm, W)
        a = np.vstack([np.asarray(m[1]["v"]) for m in ms]) * 10; print(nm, len(ms), "x %.1f..%.1f  z %.1f..%.1f  y %.1f..%.1f" % (a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a[:, 2].min(), a[:, 2].max()))
