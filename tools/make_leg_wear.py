"""3.6.0: ropa sobre las piernas ortopédicas. Genera lo que usa TOC/Plus/LegWear.lua:
  - aspectos de la prótesis según el largo de la prenda (ProstLegFull / ProstLegL / ProstLegS / ProstLegBoot);
  - el zapato sobre el pie ortopédico (ShoeShellH / ShoeShellL): la superficie del cuerpo, con la textura del propio zapato. El calzado del juego
    va PINTADO en el cuerpo y el muñón lo borra; esta capa lo vuelve a poner sin tocar el zapato (un body visual, nunca el objeto del jugador);
  - doble juego de textureChoices en las piernas: 0-10 color, 11-21 el mismo color con el pie a la vista aunque lleve zapatos.
Uso: TOC_MEDIA=.../42/media python make_leg_wear.py            (XML, ítems, tabla Lua y capas del cuerpo normal)
     TOC_MEDIA=... SUB_MEDIA=.../42/media python make_leg_wear.py --tomb   (sólo las capas, con el cuerpo de Tomb)"""
import os, sys, re, uuid, json, glob
TOMB = "--tomb" in sys.argv; sys.argv = sys.argv[:1]
import numpy as np, build_assets as BA, make_arm_stumps as MS, make_stump_look as K
K.TOMB = TOMB; MEDIA = os.environ["SUB_MEDIA"] if TOMB else BA.MOD; CI = os.path.join(MEDIA, "clothing", "clothingItems"); HERE = os.path.dirname(os.path.abspath(__file__))
OFF = .0020; TOP = {"H": 256., "L": 444.}                         # H: hasta la rodilla; L: bajo un pantalon largo (solo lo que asoma por el bajo)
# calzado que tapa el pie entero (shoe_probe.py): textura -> t donde empieza. Fuera: sandalias, chanclas y pantuflas (dejan ver el pie)
SHOES = dict(ArmyBoots=346, ArmyBoots_Desert=346, BikerBoots=265, BlackShoes=417, BrownShoes=417, Boots_Hide=265, CowboyBoots_Black=276, CowboyBoots_Brown=276, CowboyBoots_Fancy=276, CowboyBoots_SnakeSkin=276,
    CrudeLeatherFootwear=417, RidingBoots_Black=265, RidingBoots_Brown=265, Shoes_Bowling=417, Sneakers=384, Trainers_Black=417, Trainers_Blue=417, Trainers_Red=417, Trainers_White=417, Wellies=265, Wellies_White=280,
    Socks_RagBerlap=272, Socks_RagDenim=272, Socks_RagLeather=272, Socks_RagSheet=272, Socks_Tarp=272)
guid = lambda n: str(uuid.uuid5(uuid.NAMESPACE_URL, "TOCPlus/" + n)); LF = dict(encoding="utf-8", newline="\n")

def shells():
    src = json.load(open(os.path.join(HERE, "out", "sect_legs%s.json" % ("_tomb" if TOMB else "")))); d = os.path.join(MEDIA, "models_X", "Shoes"); os.makedirs(d, exist_ok=True)
    for body in K.bodies():
        sex = body["sex"]; V = np.array(body["verts"], float); N = np.array(body["normals"] if "normals" in body else [None])
        if N[0] is None: N = np.array(MS.body_normals(sex)[1] if len(MS.body_normals(sex)[1]) == len(V) else MS.seam_normals(V, body["faces"], len(V), *MS.body_normals(sex)))
        F = [f for f in body["faces"] if TOMB or not BA.face_is_hidden(body, f)]
        for side in "LR":
            sg = src["%s/%s" % (sex, side)]["out"]
            for k, top in TOP.items():
                y = .5 - top / 1000; f = np.array([g for g in F if V[list(g)][:, 0].mean() * sg > .002 and V[list(g)][:, 1].min() < y and V[list(g)][:, 1].mean() < .33]); O = []; idx = {}; fv, vu, vn, vw = [], [], [], []
                P = V + N * OFF; UV = np.array(body["uvs"], float)
                def put(p, n, u, w):
                    q = (*np.round(p, 6), *np.round(u, 6))
                    if q not in idx: idx[q] = len(fv); fv.append(p); vn.append(n); vu.append(u); vw.append(w)
                    return idx[q]
                for g in f:                                        # recorte recto por arriba, con los datos interpolados
                    C = [(P[i], N[i], UV[i], body["weights"][i]) for i in g]; Q = []
                    for a, b in zip(C, C[1:] + C[:1]):
                        da, db = y - a[0][1], y - b[0][1]
                        if da >= 0: Q.append(a)
                        if da * db < 0:
                            w = da / (da - db); W = {}
                            for z, s in ((a[3], 1 - w), (b[3], w)):
                                for bo, x in dict(z).items(): W[bo] = W.get(bo, 0) + x * s
                            Q.append((*(a[i] + (b[i] - a[i]) * w for i in range(3)), W))
                    i = [put(*q) for q in Q]; O += [(i[0], i[j], i[j + 1]) for j in range(1, len(i) - 1) if len({i[0], i[j], i[j + 1]}) == 3]
                nn = np.array(vn); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); name = "ShoeShell%s_%s_%s" % (k, side, sex)
                MS.write(os.path.join(d, name + ".X"), name, "Clothes/Shoes_Socks_Textres/ArmyBoots", sex, body, np.array(fv), np.array(vu), [dict(w) for w in vw], O, nn); print("  ", name, len(fv), len(O))

def item(name, loc, extra=""):
    return "\titem %s\n\t{\n\t\tItemType = base:clothing,\n\t\tDisplayCategory = Amputation,\n\t\thidden = true,\n\t\tClothingItem = %s,\n\t\tBodyLocation = %s,\n%s\t\tWeight = 0,\n\t\tCanHaveHoles = false,\n\t}\n" % (name, name, loc, extra)

def defs():
    out = []; put = lambda n, s: open(os.path.join(CI, n + ".xml"), "w", **LF).write(s)
    for f in os.listdir(CI):
        if re.match(r"(ProstLeg(Full|L|S|Boot)|ShoeShell)", f): os.remove(os.path.join(CI, f))
    for f in sorted(os.listdir(CI)):
        m = re.match(r"Prost_(Peg|Mech|Medical|Cyber)Leg(Ankle|Thigh|)_([LR])\.xml$", f)
        if not m: continue
        tier, lv, sd = m.groups(); p = os.path.join(CI, f); s = open(p, encoding="utf-8").read(); tex = re.findall(r"    <textureChoices>.*?</textureChoices>\n", s); base = tex[:11]; assert len(base) == 11, f
        s = re.sub(r"(    <textureChoices>.*?</textureChoices>\n)+", lambda _: "".join(base * (1 if tier == "Peg" else 2)), s, count=1); open(p, "w", **LF).write(s)
        mod = tier.lower() + "Leg" + lv
        kinds = {"Full": mod, **({"L": mod + "HemL"} if lv != "Ankle" else {}), **({"S": mod + "HemS"} if lv == "Thigh" else {}), **({"Boot": mod + "Under"} if lv == "Ankle" and tier != "Peg" else {})}
        for k, mdl in kinds.items():
            n = "ProstLeg%s_%sLeg%s_%s" % (k, tier, lv, sd); q = re.sub(r"    <m_Alt(Male|Female)Model>.*?</m_Alt(Male|Female)Model>\n", "", s); q = re.sub(r"<m_GUID>[^<]*<", "<m_GUID>%s<" % guid(n), q)
            for tag, x in (("Male", "M"), ("Female", "F")): q = re.sub(r"<m_%sModel>.*?</m_%sModel>" % (tag, tag), lambda _: "<m_%sModel>Prosthesis\\%s_%s_%s</m_%sModel>" % (tag, mdl, sd, x, tag), q)
            put(n, q); out.append(item(n, "toc:LegProst_" + sd))
    for k in "HL":
        for sd in "LR":
            n = "ShoeShell%s_%s" % (k, sd)
            put(n, '<?xml version="1.0" encoding="utf-8"?>\n<clothingItem>\n' + "".join("    <m_%sModel>Shoes\\%s_%s</m_%sModel>\n" % (x, n, x, x) for x in ("Male", "Female")) + "    <m_GUID>%s</m_GUID>\n    <m_Static>false</m_Static>\n    <m_AllowRandomHue>false</m_AllowRandomHue>\n    <m_AllowRandomTint>true</m_AllowRandomTint>\n    <m_MasksFolder>none</m_MasksFolder>\n" % guid(n)
                + "".join("    <textureChoices>clothes\\shoes_socks_textres\\%s</textureChoices>\n" % t.lower() for t in SHOES) + "</clothingItem>\n")
            out.append(item(n, "base:zeddmg", "\t\tBloodLocation = Shoes,\n\t\tWorldRender = false,\n"))
    open(os.path.join(MEDIA, "scripts", "TOC_leg_looks.txt"), "w", **LF).write("/* GENERADO por tools/make_leg_wear.py: no son objetos del juego, sólo aspectos que elige TOC/Plus/LegWear.lua. Nunca se crean como objetos. */\nmodule TOC\n{\n\timports { Base }\n\n" + "".join(out) + "}\n")
    L = ["-- GENERADO por tools/make_leg_wear.py: no editar a mano.", "-- SHOES: textura del calzado que tapa el pie entero -> i = textureChoice en ShoeShell, tall = la caña cubre el brazalete de la prótesis de pie", "return {", "    SHOES = {"]
    L += ['        ["%s"] = { i = %d, tall = %s },' % (t.lower(), i, "true" if a < 395 else "false") for i, (t, a) in enumerate(SHOES.items())] + ["    },", "}"]
    open(os.path.join(MEDIA, "lua", "shared", "TOC", "Plus", "LegWearData.lua"), "w", **LF).write("\n".join(L) + "\n"); K.guid_table(); print("aspectos:", len(out))

if __name__ == "__main__":
    miss = [t for t in SHOES if not any(os.path.basename(p)[:-4].lower() == t.lower() for p in glob.glob(os.path.join(BA.PZ, "textures", "clothes", "shoes_socks_textres", "*.png")))]; assert not miss, miss
    shells()
    if not TOMB: defs()
