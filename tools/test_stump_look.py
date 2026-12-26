"""Prueba por fuerza bruta de StumpLook.lua (sin abrir el juego): atuendos al azar con ropa REAL del juego y de los mods del
Workshop instalados, todas las amputaciones, y el mismo cálculo de máscaras que hace ModelInstanceTextureCreator.
  A) la zona amputada no se dibuja nunca (ni piel ni ropa pintada);
  B) con el cuerpo recortado, el resto queda exactamente igual que sin amputación.
Uso: python test_stump_look.py [atuendos]"""
import os, sys, re, glob, random, collections, time
NOUT = int(sys.argv[1]) if len(sys.argv) > 1 else 2500; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lupa
import make_stump_look as K, build_assets as BA
WS = r"D:\SteamLibrary\steamapps\workshop\content\108600"; BODY = "media/textures/body/masks"
LUA = os.path.join(BA.MOD, "lua", "shared")
# ---------- ropa
def tag(t, s): return [x.strip() for x in re.findall(r"<%s>(.*?)</%s>" % (t, t), s)]
order = [m.group(1).lower().replace("_", "") for m in re.finditer(r"getOrCreateLocation\(ItemBodyLocation\.(\w+)\)", open(BA.PZ + r"\lua\shared\NPCs\BodyLocations.lua", encoding="utf-8").read())]
[order.remove(x) for x in ("pants", "shortpants", "shortsshort")]; i = order.index("longdress"); order[i + 1:i + 1] = ["toc:leg_l", "toc:leg_r", "shortsshort", "shortpants", "pants"]; i = order.index("vesttexture"); order[i + 1:i + 1] = ["toc:arm_l", "toc:arm_r", "toc:armprost_l", "toc:armprost_r"]
IDX = {o: i for i, o in enumerate(order)}
class G: pass
def garment(full, loc, xmlpath, root, modid):
    s = open(xmlpath, encoding="utf-8", errors="replace").read(); g = G()
    g.full, g.loc, g.xml, g.root, g.mod = full, loc, s, root, modid
    g.model = bool("".join(tag("m_MaleModel", s) + tag("m_FemaleModel", s))); g.masks = [int(x) for x in tag("m_Masks", s) if x.isdigit()]
    f = lambda t: ((tag(t, s) or [""])[0].replace("\\", "/").rstrip("/").lower() or BODY)
    g.mf, g.uf = f("m_MasksFolder"), f("m_UnderlayMasksFolder"); return g
def items_of(scripts):
    for f in scripts:
        s = open(f, encoding="utf-8", errors="replace").read(); mod = (re.search(r"\bmodule\s+(\w+)", s) or [0, "Base"])[1]
        for m in re.finditer(r"\bitem\s+(\w+)\s*\{(.*?)\}", s, re.S):
            ci = re.search(r"\bClothingItem\s*=\s*([\w ]+)", m.group(2)); bl = re.search(r"\bBodyLocation\s*=\s*([\w:]+)", m.group(2))
            if ci and bl: yield mod + "." + m.group(1), bl.group(1).lower().replace("base:", "").replace("_", ""), ci.group(1).strip()
W = []
CI = os.path.join(BA.PZ, "clothing", "clothingItems")
for full, loc, ci in items_of(glob.glob(BA.PZ + r"\scripts\generated\items\*.txt")):
    p = os.path.join(CI, ci + ".xml")
    if loc in IDX and os.path.exists(p): W.append(garment(full, loc, p, BA.PZ, "pz-vanilla"))
nv = len(W); mods = set()
for md in glob.glob(WS + r"\*\mods\*"):
    if "Only-Cure" in md: continue
    xs = {}
    for sub in ("common", "42", "42.13", "42.15", "42.0", ""):
        for p in glob.glob(os.path.join(md, sub, "media", "clothing", "clothingItems", "*.xml")): xs[os.path.basename(p)[:-4].lower()] = p
    if not xs: continue
    for full, loc, ci in items_of(glob.glob(md + r"\**\scripts\**\*.txt", recursive=True)):
        p = xs.get(ci.lower())
        if p and loc in IDX:
            g = garment(full, loc, p, p[:p.lower().index("clothing\\clothingitems") - 1], "mod:" + os.path.basename(md)); W.append(g); mods.add(os.path.basename(md))
print("prendas: %d del juego, %d de %d mods" % (nv, len(W) - nv, len(mods)))
BYXML = {(g.mod, g.full): g.xml for g in W}
# ---------- máscaras (mismas reglas que el juego)
PARTS = {0: "Head", 3: "LeftArm", 4: "LeftHand", 5: "RightArm", 6: "RightHand", 7: "LeftLeg", 8: "LeftFoot", 9: "RightLeg", 10: "RightFoot", 11: "Dress", 12: "Chest", 13: "Waist", 14: "Belt", 15: "Crotch"}
SUBS = {1: (12, 13), 2: (14, 15)}; BIT = {p: 1 << n for n, p in enumerate(PARTS)}; ALL = (1 << 14) - 1
_dir, _png, _reg = {}, {}, {}
def folder_dir(f, roots):
    k = (f, roots[0])
    if k not in _dir:
        _dir[k] = next((d for r in roots for d in [os.path.join(os.path.dirname(r), f.replace("/", os.sep))] if os.path.isdir(d)), None)
    return _dir[k]
def png(d, p):
    from PIL import Image
    k = (d, p)
    if k not in _png:
        f = os.path.join(d, p + ".png"); _png[k] = (np.array(Image.open(f).convert("RGBA").resize((256, 256), 0))[..., 3] > 127) if os.path.exists(f) else None
    return _png[k]
def region(fl, folder, roots):
    if fl == ALL: return ONE
    d = folder_dir(folder, roots); k = (fl, d)
    if k not in _reg:
        m = np.zeros((256, 256), bool)
        for p, n in PARTS.items():
            if fl & BIT[p] and d:
                a = png(d, n)
                if a is not None: m = m | a
        _reg[k] = m
    return _reg[k]
ONE = np.ones((256, 256), bool)
def hide(masks):
    r = 0
    for i in masks:
        for j in SUBS.get(i, (i,)): r |= BIT.get(j, 0)
    return r
def compose(ws):
    """zona visible del cuerpo y de cada prenda pintada. ws de abajo a arriba."""
    fl, folder, roots, out = ALL, BODY, (BA.PZ,), {}
    for n in range(len(ws) - 1, -1, -1):
        g = ws[n]; mf, r = (g.mf, (g.root, BA.PZ)) if g.mf != BODY else (folder, roots)
        if not g.model: out[n] = ONE if mf == "none" else region(fl, mf, r)
        fl &= ~hide(g.masks) & ALL
        if g.uf != BODY: folder, roots = g.uf, (g.root, BA.PZ)
    out["body"] = region(fl, folder, roots); return out
# ---------- Lua real
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute("isServer=function() return true end; Events=setmetatable({},{__index=function() return {Add=function() end} end}); CharacterTrait={} BodyPartType=setmetatable({ToString=function(x) return x end},{__index=function(_,k) return k end}) luautils={stringStarts=function(s,x) return s:sub(1,#x)==x end}")
STAT = L.execute("return { LEG_PARTS_IND_STR = { Foot = true, LowerLeg = true, UpperLeg = true } }")
DATA = L.execute(open(os.path.join(LUA, "TOC", "Plus", "StumpLookData.lua"), encoding="utf-8").read())
L.globals().require = lambda n: STAT if n == "TOC/StaticData" else DATA
GF = {g.full: g for g in W}
L.globals().PYMOD = lambda f: GF[f].mod if f in GF else None
L.globals().PYXML = lambda p: GF[p[len("media/clothing/clothingItems/"):-4]].xml.replace("\r", "")
L.execute("""
function getScriptManager() return { getItem = function(_, f) local m = PYMOD(f); if not m then return nil end
    return { getModID = function() return m end, getClothingItem = function() return f end } end } end
function getModFileReader(mod, path) local t = PYXML(path); local it = string.gmatch(t .. "\\n", "(.-)\\n")
    return { readLine = function() return it() end, close = function() end } end""")
SL = L.execute(open(os.path.join(LUA, "TOC", "Plus", "StumpLook.lua"), encoding="utf-8").read())
COVER = {x.lower().replace("_", "") for x in "JERSEY JACKET_SUIT JACKET JACKET_DOWN SWEATER SWEATER_HAT JACKET_BULKY JACKET_HAT JACKET_HAT_BULKY BOILERSUIT FULL_SUIT_HEAD FULL_SUIT BATH_ROBE FULL_ROBE".split()}
covers = lambda t: t in GF and GF[t].loc in COVER
# ---------- zonas amputadas (con margen para el borde)
MESH = ~np.isnan(K.raster(BA.load_body('Male'), BA.load_body('Male')['verts'][:, 0])) | ~np.isnan(K.raster(BA.load_body('Female'), BA.load_body('Female')['verts'][:, 0]))
xm, ym = K.coord_maps(); B = os.path.join(BA.PZ, "textures", "Body", "Masks")
def zone(slot, part):
    limb, side = K.LIMBS[slot]; hand = K.HIDE[(limb, side)]
    z = png(B, PARTS[hand])
    if part not in ("Hand", "Foot"): z = z | (png(B, K.PART[(limb, side)]) & ((xm > K.CUT[part] - K.MASK_BACK) if limb == "Arm" else (ym < K.CUT[part] + K.MASK_BACK)))
    return z
ZONE = {(s, p): zone(s, p) for s in range(4) for p in (("Hand", "ForeArm", "UpperArm") if s < 2 else ("Foot", "LowerLeg", "UpperLeg"))}
PARTS_ALL = np.zeros((256, 256), bool)
for _n in PARTS.values(): PARTS_ALL |= png(B, _n)
MESH &= PARTS_ALL            # sólo texeles que dibuja algún cuerpo
MARGIN = 80
def tocg(name, loc): return garment("TOC." + name, loc, os.path.join(BA.MOD, "clothing", "clothingItems", name + ".xml"), BA.MOD, "toc")
_tg = {}
def tg(full):
    if full not in _tg:
        n = full[4:]; m = re.match(r"(?:Amputation|StumpLook)_(\w+?)_([LR])", n); _tg[full] = tocg(n, "toc:%s_%s" % ("leg" if m.group(1) in ("Foot", "LowerLeg", "UpperLeg") else "arm", m.group(2).lower()))
    return _tg[full]
byloc = collections.defaultdict(list)
for g in W: byloc[g.loc].append(g)
rnd = random.Random(7); bad = collections.Counter(); modes = collections.Counter(); show = []; t0 = time.time(); done = 0
for it in range(NOUT):
    if time.time() - t0 > 75: break
    locs = rnd.sample([l for l in byloc if not l.startswith("make")], rnd.randint(1, 9)); ws = sorted((rnd.choice(byloc[l]) for l in locs), key=lambda g: IDX[g.loc])
    amp = {s: rnd.choice(("Hand", "ForeArm", "UpperArm") if s < 2 else ("Foot", "LowerLeg", "UpperLeg")) for s in range(4) if rnd.random() < .45}
    if not amp: amp = {rnd.randint(0, 1): "ForeArm"}
    st = [tg("TOC.Amputation_%s_%s" % (p, K.LIMBS[s][1])) for s, p in amp.items()]; full = sorted(ws + st, key=lambda g: IDX[g.loc])
    ch = SL.Resolve(L.table_from([g.full for g in full]), covers); look = list(full)
    for i, want in dict(ch).items(): look[i - 1] = tg(want)
    cut = any("StumpLook" in g.full for g in look); modes["recortado" if cut else ("mano/pie" if all(p in ("Hand", "Foot") for p in amp.values()) else "completo")] += 1
    r0, r1 = compose(ws), compose(look); gone = np.zeros((256, 256), bool)
    for s, p in amp.items(): gone |= ZONE[(s, p)]
    pos = {id(g): n for n, g in enumerate(look)}; low = min(n for n, g in enumerate(look) if g.mod == "toc")
    pairs = [("body", "body")] + [(n, pos[id(g)]) for n, g in enumerate(ws) if not g.model and g.mf != "none" and pos[id(g)] < low]      # "none": anillos pintados, se quitan con la mano
    for a, b in pairs:
        if (r1[b] & gone & MESH).sum() > MARGIN: bad["A se ve lo amputado" + (" (completo)" if not cut else "")] += 1; show.append(("A", b, int((r1[b] & gone & MESH).sum()), sorted(amp.items()), [g.full for g in look]))
        if cut and "StumpLook" in "".join(g.full for g in look):
            legs_full = any(g.full.startswith("TOC.Amputation_") and g.full.split("_")[1] in ("LowerLeg", "UpperLeg") for g in look)
            skip = np.zeros((256, 256), bool)
            if legs_full:
                for s in (2, 3):
                    if s in amp: skip |= png(B, K.PART[K.LIMBS[s]]) | png(B, PARTS[K.HIDE[K.LIMBS[s]]])
            lost = (r0[a] & ~gone & ~r1[b] & ~skip & MESH).sum()
            if lost > MARGIN: bad["B falta algo"] += 1; show.append(("B", int(lost), sorted(amp.items()), [g.full for g in look]))
    done += 1
print("atuendos probados:", done, dict(modes), "%.0f s" % (time.time() - t0)); print("fallos:", dict(bad) or 0)
for s in show[:12]: print("  ", s)
sys.exit(1 if bad else 0)
