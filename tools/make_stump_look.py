"""3.3.12: muñones que respetan la ropa. Genera todo lo que usa TOC/Plus/StumpLook.lua.

POR QUÉ. La camiseta, las medias, la ropa interior... de este juego van PINTADAS sobre el cuerpo. El muñón anterior ocultaba
el brazo entero del cuerpo (máscaras LeftArm + LeftHand, que empiezan casi en el cuello) y ponía otro de piel desnuda: con
sólo la mano o el antebrazo cortado desaparecían la manga y el hombro de cualquier camiseta, y asomaba el tirante blanco del
sujetador pintado en la piel. AHORA el cuerpo se queda, con su ropa, sangre y tatuajes, y sólo se borra lo amputado:
  - una carpeta de máscaras propia (m_UnderlayMasksFolder) cuyo LeftArm.png termina en el corte;
  - el muñón es sólo el extremo: un anillo de piel de ~2 cm y la tapa con la herida.

UNA SOLA CARPETA MANDA (ModelInstanceTextureCreator): la de la prenda más baja que traiga una propia. Por eso:
  - el código de carpeta lleva los cuatro miembros "abcd" (brazo I, brazo D, pierna I, pierna D; 0 = nada o sólo mano/pie,
    1 = antebrazo / pantorrilla, 2 = brazo / muslo) y la pone el muñón parcial más bajo ("portador"); los demás van sin
    carpeta (variante "N");
  - las chaquetas, chalecos y petos traen la suya, pensada para su torso. Con chaleco / peto / camiseta de bolos (que dejan
    el brazo al aire) hay carpetas combinadas (_v<k>); con lo demás se usa el modelo completo de siempre: va dentro de la manga.
La mano y el pie no necesitan carpeta: su máscara vanilla (LeftHand / LeftFoot) ya termina en la muñeca / el tobillo.

El MAPA UV es casi el mismo en los cuatro cuerpos (hombre, mujer y los dos de Tomb: mediana < 1 mm, cola < 9 mm), así que las
máscaras valen para todos; el anillo tapa la diferencia. Los modelos sí se hacen con cada cuerpo.

Uso: python make_stump_look.py          (mod principal: máscaras, modelos, XML, ítems y tabla Lua)
     python make_stump_look.py --tomb   (submod TombBody: modelos de su malla y los mismos XML con las texturas del cuerpo)"""
import os, sys, re, uuid, itertools, shutil
TOMB = "--tomb" in sys.argv; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import build_assets as BA, make_arm_stumps as MS

_MODDIR = os.path.dirname(os.path.dirname(BA.MOD))                               # .../mods/TheOnlyCurePlus
SUB = os.path.join(os.path.dirname(_MODDIR), os.path.basename(_MODDIR).replace("TheOnlyCurePlus", "TheOnlyCurePlusTombBody", 1), "42", "media")
MEDIA = SUB if TOMB else BA.MOD
PZT = os.path.join(BA.PZ, "textures")
N = 256
MASK_DIR = "media/textures/TOC/StumpMasks/"
# corte (|x| en brazos, y en piernas) y cuánto antes se corta la máscara (el anillo tapa la diferencia entre cuerpos).
# Antebrazo: por encima del codo (0.238): antes 0.25, y la punta se doblaba con un antebrazo que no existe.
CUT = {"Hand": 0.374, "ForeArm": 0.232, "UpperArm": 0.146, "Foot": 0.075, "LowerLeg": 0.25, "UpperLeg": 0.40}
RING = 0.014; MASK_BACK = 0.005; PUFF = 0.0011
LIMBS = [("Arm", "L"), ("Arm", "R"), ("Leg", "L"), ("Leg", "R")]                  # orden del código
LEVELS = {"Arm": {1: "ForeArm", 2: "UpperArm"}, "Leg": {1: "LowerLeg", 2: "UpperLeg"}}
ORDER = [2, 3, 0, 1]                                                              # de la ubicación más baja a la más alta
HIDE = {("Arm", "L"): 4, ("Arm", "R"): 6, ("Leg", "L"): 8, ("Leg", "R"): 10}
PART = {("Arm", "L"): "LeftArm", ("Arm", "R"): "RightArm", ("Leg", "L"): "LeftLeg", ("Leg", "R"): "RightLeg"}
VESTS = {"1": "Clothes/BulletVest/Masks_BulletVest", "2": "Clothes/BulletVest/Masks_HighViz", "3": "Clothes/BulletVest/Masks_SheepSkinVest",
         "4": "Clothes/Dungarees/Masks_Dungarees", "5": "Clothes/Shirt_Tshirt_Textures/Bowling_Masks"}

# ------------------------------------------------------------------ máscaras
def raster(body, coord):
    out = np.full((N, N), np.nan); UV = body["uvs"] * N
    for f in body["faces"]:
        if BA.face_is_hidden(body, f): continue
        p = UV[list(f)]; c = coord[list(f)]
        d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
        if abs(d) < 1e-9: continue
        x0, y0 = np.floor(p.min(0) - .5).astype(int); x1, y1 = np.ceil(p.max(0) + .5).astype(int)
        X, Y = np.meshgrid(np.arange(max(0, x0), min(N, x1 + 1)), np.arange(max(0, y0), min(N, y1 + 1)))
        px, py = X + .5, Y + .5
        a = ((p[1, 1] - p[2, 1]) * (px - p[2, 0]) + (p[2, 0] - p[1, 0]) * (py - p[2, 1])) / d
        b = ((p[2, 1] - p[0, 1]) * (px - p[2, 0]) + (p[0, 0] - p[2, 0]) * (py - p[2, 1])) / d
        g = 1 - a - b; ok = np.minimum(np.minimum(a, b), g) >= -.02
        out[Y[ok], X[ok]] = (a * c[0] + b * c[1] + g * c[2])[ok]
    return out

def coord_maps():
    """texel -> |x| (brazos) e y (piernas), media de los dos cuerpos vanilla, extendido a los texeles de alrededor."""
    from scipy.ndimage import distance_transform_edt
    res = []
    for ax in (0, 1):
        m = np.stack([np.abs(raster(b, b["verts"][:, ax])) for b in (BA.load_body("Male"), BA.load_body("Female"))])
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); m = np.nanmean(m, 0)
        idx = distance_transform_edt(np.isnan(m), return_distances=False, return_indices=True)
        res.append(m[tuple(idx)])
    return res

def load_mask(folder, part):
    p = os.path.join(PZT, folder.replace("/", os.sep), part + ".png")
    if not os.path.exists(p): return None
    return np.array(Image.open(p).convert("RGBA").resize((N, N), Image.NEAREST))[..., 3] > 127

def save_mask(path, m):
    a = np.zeros((N, N, 4), np.uint8); a[m] = 255                # RGBA como las del juego (nada de LA ni 1 bit)
    Image.fromarray(a, "RGBA").save(path, optimize=True)

def codes(arms_only=False):
    for c in itertools.product((0, 1, 2), repeat=4):
        if any(c) and not (arms_only and (c[2] or c[3])): yield c

def cs(c): return "".join(map(str, c))

def build_masks():
    xm, ym = coord_maps(); root = os.path.join(BA.MOD, "textures", "TOC", "StumpMasks")
    if os.path.isdir(root): shutil.rmtree(root)
    parts = [f[:-4] for f in os.listdir(os.path.join(PZT, "Body", "Masks")) if f.endswith(".png") and f != "Mask.png"]
    n = 0
    for vest, src in [("", "Body/Masks")] + [("_v" + k, v) for k, v in VESTS.items()]:
        base = {p: (load_mask(src, p) if load_mask(src, p) is not None else load_mask("Body/Masks", p)) for p in parts}
        for c in codes(arms_only=bool(vest)):
            d = os.path.join(root, cs(c) + vest); os.makedirs(d)
            for p in parts:
                m = base[p]
                for i, limb in enumerate(LIMBS):
                    if c[i] and PART[limb] == p:
                        cut = CUT[LEVELS[limb[0]][c[i]]]
                        m = m & ((xm <= cut - MASK_BACK) if limb[0] == "Arm" else (ym >= cut + MASK_BACK))
                save_mask(os.path.join(d, p + ".png"), m); n += 1
    print("máscaras:", n, "archivos en", len(os.listdir(root)), "carpetas")

# ------------------------------------------------------------------ modelos: anillo + tapa
DISTAL = {"Hand": ("Bip01_%s_Forearm", ("Hand", "Finger0", "Finger1"), 0.3), "Foot": ("Bip01_%s_Calf", ("Foot", "Toe0"), 0.4)}

def clamp_weights(w, part, side):
    """La punta del muñón de mano / pie no debe girar con la mano / el pie que ya no está (era el "trocito que baila")."""
    if part not in DISTAL: return w
    keep, far, mx = DISTAL[part]; far = ["Bip01_%s_%s" % (side, b) for b in far]
    s = sum(w.get(b, 0) for b in far); tot = sum(w.values()) or 1
    if s / tot <= mx: return w
    out = {b: x for b, x in w.items() if b not in far}
    out[far[0]] = mx * tot; out[keep % side] = out.get(keep % side, 0) + (s - mx * tot)
    return out

def limb_tube(body, limb, side):
    """Caras del miembro (por su zona del mapa de texturas): evita torso, axila y la otra pierna."""
    ids = {("Arm", "L"): (3, 4), ("Arm", "R"): (5, 6), ("Leg", "L"): (7, 8), ("Leg", "R"): (9, 10)}[(limb, side)]
    return [f for f in MS.hidden_faces(body, ids) if all((body["verts"][i][0] > -0.002) == (side == "L") or abs(body["verts"][i][0]) < 0.002 for i in f)]

def stump_tip(body, limb, side, part, cut, start):
    """Trozo del cuerpo entre start y cut más la tapa. start=None: sólo la tapa. Devuelve lo que pide MS.write."""
    arm = limb == "Arm"; tmp = dict(body)
    if arm: tmp["verts"] = body["verts"][:, [1, 0, 2]].copy()
    s = 1 if (not arm or side == "L") else -1
    above = (side == "R") if arm else True                                   # lado que se conserva
    faces = limb_tube(body, limb, side)
    nv, nuv, nw, nf, edge = BA.clip_mesh(tmp, faces, s * cut, keep_above=above)
    # lazo del corte: sólo el mayor (por si el plano roza otra pieza)
    if start is not None:
        b2 = dict(tmp); b2["verts"], b2["uvs"], b2["weights"] = nv, nuv, nw
        iv, iuv, iw, ifc, _ = BA.clip_mesh(b2, nf, s * start, keep_above=not above)
    else:
        iv, iuv, iw, ifc = np.zeros((0, 3)), np.zeros((0, 2)), [], []
    # tapa sobre el borde del corte, con sus propios vértices
    pts = sorted({p for e in edge for p in e}); remap = {p: i for i, p in enumerate(pts)}
    cv, cuv, cw, cf = BA.add_cap(nv[pts], nuv[pts], [nw[p] for p in pts], [], [(remap[a], remap[b]) for a, b in edge],
                                 normal_down=(side == "L") if arm else True, cap=BA.cap_for("Hand" if arm else "Foot", side))
    k = len(iv); used = sorted({i for f in cf for i in f}); r2 = {v: k + i for i, v in enumerate(used)}
    V = np.vstack([iv, cv[used]]) if k else cv[used]
    UV = np.vstack([iuv, cuv[used]]) if k else cuv[used]
    W = [clamp_weights(w, part, side) for w in (list(iw) + [cw[i] for i in used])]
    F = [tuple(f) for f in ifc] + [tuple(r2[i] for i in f) for f in cf]
    if arm: V = V[:, [1, 0, 2]].copy()
    return V, UV, W, F, k

def normals_for(body, V, F, k):
    bv, bn = (body["verts"], body["normals"]) if "normals" in body else MS.body_normals(body["sex"])
    return MS.seam_normals(V, F, k, bv, bn)

def write_model(name, body, tex, V, UV, W, F, k, puff):
    Nn = normals_for(body, V, F, k); V = np.array(V, float)
    if puff and k:
        axis = np.zeros(3)
        V[:k] += Nn[:k] * puff                                    # el anillo, un pelo por fuera de la piel que tapa
        # el borde de la tapa se ensancha igual para que no quede rendija con el anillo
        for i in range(k, len(V)):
            d = np.linalg.norm(V[:k] - V[i], axis=1); j = int(d.argmin())
            if d[j] < 0.004: V[i] = V[j]
    d = os.path.join(MEDIA, "models_X", "Amputation"); os.makedirs(d, exist_ok=True)
    MS.write(os.path.join(d, name + ".X"), name, tex, body["sex"], body, V, UV, W, F, Nn)

def bodies():
    if not TOMB: return [BA.load_body("Male"), BA.load_body("Female")]
    import make_tomb_stumps as TS
    return [TS.tomb_body("Male"), TS.tomb_body("Female")]

def model_name(kind, part, side, sex): return "StumpTip%s_%s_%s_%s" % (kind, part, side, sex)

def tuck(r, fa, side):
    """3.6.0: la punta de la muñeca dentro del brazalete fino: se recoge hacia el eje y va fija al antebrazo. Con el peso de la
    mano, al doblar la muñeca asomaba 3-5 mm por el borde del brazalete (check_arm_width.py)."""
    V, UV, W, F, k = r; o, B = np.array(fa["o"]), np.array([fa["axis"], fa["front"], fa["down"]]); q = (np.asarray(V, float) - o) @ B.T
    t = q[:, 0]; t0 = t.min() + .003; u = np.clip((t - t0) / max(1e-6, t.max() - .006 - t0), 0, 1); m = t > np.median(t); c = (q[m, 1:].max(0) + q[m, 1:].min(0)) / 2
    q[:, 1:] = c + (q[:, 1:] - c) * (1 - .22 * u)[:, None]; W2 = []
    for w, x in zip(W, u):
        far = {b: v for b, v in w.items() if "Hand" in b or "Finger" in b}; out = {b: v * (1 - x) if b in far else v for b, v in w.items()}; fb = "Bip01_%s_Forearm" % side
        out[fb] = out.get(fb, 0) + sum(far.values()) * x; W2.append({b: v for b, v in out.items() if v > 1e-6})
    return q @ B + o, UV, W2, F, k

def build_models(only=None):
    import json
    fitf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fit.json")
    fit = json.load(open(fitf, encoding="utf-8"))
    for body in bodies():
        sex = body["sex"]
        tex = ("Body/%sBody01" % sex) if TOMB else ("Amputations/Human/LowerLeg/" + ("skin01_b" if sex == "Male" else "skinF01_b"))
        for limb, side in LIMBS:
            for part in ("Hand", "ForeArm", "UpperArm") if limb == "Arm" else ("Foot", "LowerLeg", "UpperLeg"):
                cut = CUT[part]
                if part == "Hand": start = 0.352                            # la máscara vanilla de la mano empieza en 0.36
                elif part == "Foot": start = 0.098                          # la del pie llega hasta 0.086
                else: start = cut - RING if limb == "Arm" else cut + RING
                if only and part not in only: continue
                r = stump_tip(body, limb, side, part, cut, start)
                write_model(model_name("", part, side, sex), body, tex, *r, puff=PUFF)
                rep = [part, side, sex, len(r[0]), len(r[3])]
                if limb == "Arm":
                    # con prótesis: sin anillo (asomaría por el encaje), sólo la tapa que cierra el hueco del borde
                    c2 = min(cut, MS.prost_cut(fit["bodies"][sex]["arms"][side], part)) - (0.004 if part != "Hand" else 0)
                    r = stump_tip(body, limb, side, part, c2, 0.352 if part == "Hand" else None)
                    if part == "Hand": r = tuck(r, fit["bodies"][sex]["arms"][side], side)
                    write_model(model_name("Prost", part, side, sex), body, tex, *r, puff=0)
                print("  ", *rep)

# ------------------------------------------------------------------ XML, ítems, tabla Lua
def textures():
    if TOMB:
        import make_tomb_stumps as TS
        return TS.body_textures()
    s = open(os.path.join(BA.MOD, "clothing", "clothingItems", "Amputation_ForeArm_L.xml"), encoding="utf-8").read()
    return re.findall(r"<textureChoices>(.*?)</textureChoices>", s)

def variants():
    """(nombre, parte, lado, id de máscara que oculta, carpeta o None)"""
    for i, (limb, side) in enumerate(LIMBS):
        for lv, part in LEVELS[limb].items():
            yield "StumpLook_%s_%s_N" % (part, side), part, side, HIDE[(limb, side)], None
    for vest in [""] + ["_v" + k for k in VESTS]:
        for c in codes(arms_only=bool(vest)):
            i = next(j for j in ORDER if c[j]); limb, side = LIMBS[i]; part = LEVELS[limb][c[i]]
            yield "StumpLook_%s_%s_%s%s" % (part, side, cs(c), vest), part, side, HIDE[(limb, side)], MASK_DIR + cs(c) + vest

def write_xml(name, part, side, hide, folder, guid, tex):
    arm = part in ("Hand", "ForeArm", "UpperArm")
    L = ['<?xml version="1.0" encoding="utf-8"?>', "<clothingItem>"]
    for tag, kind, sx in (("m_MaleModel", "", "Male"), ("m_FemaleModel", "", "Female")) + ((("m_AltMaleModel", "Prost", "Male"), ("m_AltFemaleModel", "Prost", "Female")) if arm else ()):
        L.append("    <%s>Amputation\\%s</%s>" % (tag, model_name(kind, part, side, sx), tag))
    L += ["    <m_GUID>%s</m_GUID>" % guid, "    <m_Static>false</m_Static>", "    <m_AllowRandomHue>false</m_AllowRandomHue>",
          "    <m_AllowRandomTint>false</m_AllowRandomTint>", "    <m_Masks>%d</m_Masks>" % hide]
    if folder: L.append("    <m_UnderlayMasksFolder>%s</m_UnderlayMasksFolder>" % folder)
    L += ["    <textureChoices>%s</textureChoices>" % t for t in tex] + ["</clothingItem>"]
    d = os.path.join(MEDIA, "clothing", "clothingItems"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, name + ".xml"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")

def guid_table():
    ci = os.path.join(MEDIA, "clothing", "clothingItems"); L = ['<?xml version="1.0" encoding="utf-8"?>', "<fileGuidTable>"]
    for f in sorted(os.listdir(ci)):
        g = re.search(r"<m_GUID>([^<]+)</m_GUID>", open(os.path.join(ci, f), encoding="utf-8", errors="ignore").read()).group(1)
        L += ["    <files>", "        <path>media/clothing/clothingItems/%s</path>" % f, "        <guid>%s</guid>" % g, "    </files>"]
    open(os.path.join(MEDIA, "fileGuidTable.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["</fileGuidTable>"]) + "\n")

def build_defs():
    ci = os.path.join(MEDIA, "clothing", "clothingItems")
    for f in os.listdir(ci):
        if f.startswith("StumpLook_"): os.remove(os.path.join(ci, f))
    tex = textures(); items = []
    for name, part, side, hide, folder in variants():
        write_xml(name, part, side, hide, folder, str(uuid.uuid5(uuid.NAMESPACE_URL, "TOCPlus/" + name)), tex)
        loc = ("Arm_" if part in ("ForeArm", "UpperArm") else "Leg_") + side
        items.append("\titem %s\n\t{\n\t\tItemType = base:clothing,\n\t\tDisplayCategory = Amputation,\n\t\thidden = true,\n\t\tClothingItem = %s,\n\t\tBodyLocation = toc:%s,\n\t\tWeight = 0,\n\t\tCanHaveHoles = false,\n\t}\n" % (name, name, loc))
    # mano y pie: el mismo ítem de siempre, con la punta nueva
    for part, ids in (("Hand", {"L": 4, "R": 6}), ("Foot", {"L": 8, "R": 10})):
        for side, h in ids.items():
            p = os.path.join(ci, "Amputation_%s_%s.xml" % (part, side))
            g = re.search(r"<m_GUID>([^<]+)</m_GUID>", open(p, encoding="utf-8").read()).group(1)
            write_xml("Amputation_%s_%s" % (part, side), part, side, h, None, g, tex)
    items += prost_full(ci)
    guid_table()
    if not TOMB:
        open(os.path.join(BA.MOD, "scripts", "TOC_stump_looks.txt"), "w", encoding="utf-8", newline="\n").write(
            "/* GENERADO por tools/make_stump_look.py: no son objetos del juego, sólo aspectos del muñón que elige TOC/Plus/StumpLook.lua\n"
            "   según la ropa (ItemVisual:setItemType). Nunca se crean ni se guardan como objetos. */\nmodule TOC\n{\n\timports { Base }\n\n" + "".join(items) + "}\n")
    print("variantes:", len(items))

def prost_full(ci):
    """Prótesis de brazo sin modelo "bajo la manga": para ponchos, camisetas de fútbol, mangas remangadas..."""
    out = []
    for f in sorted(os.listdir(ci)):
        if f.startswith("ProstFull_"): os.remove(os.path.join(ci, f))
    for f in sorted(os.listdir(ci)):
        m = re.match(r"Prost_(Base\w+)_([LR])\.xml$", f)
        if not m: continue
        name = "ProstFull_%s_%s" % m.groups(); s = open(os.path.join(ci, f), encoding="utf-8").read()
        s = re.sub(r"\s*<m_Alt(Male|Female)Model>.*?</m_Alt(Male|Female)Model>", "", s)
        s = re.sub(r"<m_GUID>[^<]*<", "<m_GUID>%s<" % uuid.uuid5(uuid.NAMESPACE_URL, "TOCPlus/" + name), s)
        open(os.path.join(ci, name + ".xml"), "w", encoding="utf-8", newline="\n").write(s)
        out.append("\titem %s\n\t{\n\t\tItemType = base:clothing,\n\t\tDisplayCategory = Amputation,\n\t\thidden = true,\n\t\tClothingItem = %s,\n\t\tBodyLocation = toc:ArmProst_%s,\n\t\tWeight = 0,\n\t\tCanHaveHoles = false,\n\t}\n" % (name, name, m.group(2)))
    return out

def lua_table():
    """Qué prendas del juego traen carpeta de máscaras propia, y cuáles de manga larga no lo son."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import glob
    rows, short = [], []
    import pzx
    def ext(m):
        p = m.replace("/", "\\"); p = os.path.join(os.path.dirname(BA.PZ), p) if p.lower().startswith("media") else os.path.join(BA.PZ, "models_X", p)
        for e in ("", ".X", ".x"):
            if os.path.isfile(p + e):
                try: return float(np.abs(np.array(pzx.read_mesh(BA.find_mesh(pzx.parse(p + e)))["verts"], float)[:, 0]).max())
                except Exception: return None
    inv = {v.lower(): k for k, v in VESTS.items()}
    COVER = {"jersey", "jacket_suit", "jacketsuit", "jacket", "jacket_down", "sweater", "sweater_hat", "sweaterhat", "jacket_bulky", "jacket_hat", "jackethat",
             "jackethat_bulky", "jacket_hat_bulky", "boilersuit", "fullsuithead", "full_suit_head", "fullsuit", "full_suit", "bathrobe", "bath_robe", "fullrobe", "full_robe"}
    for f in sorted(glob.glob(os.path.join(BA.PZ, "scripts", "generated", "items", "*.txt"))):
        s = open(f, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"\n\s*item (\w+)\s*\{(.*?)\n    \}", s, re.S):
            ci = re.search(r"\bClothingItem\s*=\s*(\w+)", m.group(2)); bl = re.search(r"\bBodyLocation\s*=\s*base:(\w+)", m.group(2))
            if not ci: continue
            p = os.path.join(BA.PZ, "clothing", "clothingItems", ci.group(1) + ".xml")
            if not os.path.exists(p): continue
            x = open(p, encoding="utf-8", errors="replace").read()
            uf = re.search(r"<m_UnderlayMasksFolder>(.*?)</m_UnderlayMasksFolder>", x)
            if uf:
                u = uf.group(1).replace("\\", "/").lower().replace("media/textures/", "")
                if u != "body/masks": rows.append((m.group(1), inv.get(u, "0")))
            mm = re.search(r"<m_MaleModel>(.+?)</m_MaleModel>", x)
            if bl and mm and bl.group(1).lower() in COVER:
                e = ext(mm.group(1))
                if e is not None and e < 0.33: short.append(m.group(1))
    L = ["-- GENERADO por tools/make_stump_look.py a partir de los archivos del juego: no editar a mano.",
         "-- UNDERLAY: prendas con carpeta de máscaras propia. \"0\" = usar el muñón completo; \"1\"..\"5\" = carpeta combinada _v<k>.",
         "-- SHORT: prendas de malla en una ubicación \"de manga larga\" que en realidad dejan el antebrazo al aire.", "return {", "    UNDERLAY = {"]
    L += ['        ["Base.%s"] = "%s",' % r for r in rows] + ["    },", "    SHORT = {"] + ['        ["Base.%s"] = true,' % n for n in short] + ["    },", "}"]
    open(os.path.join(BA.MOD, "lua", "shared", "TOC", "Plus", "StumpLookData.lua"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("prendas con máscara propia:", len(rows), " de manga corta:", len(short), short)

if __name__ == "__main__":
    print("destino:", MEDIA)
    if not TOMB: build_masks(); lua_table()
    build_models(); build_defs()
