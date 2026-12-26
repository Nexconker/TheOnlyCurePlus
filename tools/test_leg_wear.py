"""3.6.0: ubicaciones de pantalón corto, prendas pintadas de otros mods, aspectos de la pierna y zapatos sobre el pie. Ejecuta el Lua real con el
BodyLocations.lua real del juego. Uso: python test_leg_wear.py [42/media]"""
import sys, os, re, glob, itertools, lupa
M = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"; PZ = r"D:\SteamLibrary\steamapps\common\ProjectZomboid\media"
rd = lambda p: open(p, encoding="utf-8", errors="ignore").read(); bad = 0
def ok(c, t):
    global bad
    if not c: bad += 1; print("  FALLO:", t)
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local reg = {}
local function id(k) k = string.lower(k); if not reg[k] then reg[k] = setmetatable({ id = k }, { __tostring = function(s) return s.id end }) end; return reg[k] end
ResourceLocation = { of = function(s) return { id = s } end }
ItemBodyLocation = setmetatable({ get = function(rl) return id(rl.id) end }, { __index = function(_, n) if VAN[n] then return id("base:" .. n) end end })
ID = id
local function group(name) local g = { name = name, l = {}, r = { ex = {}, hide = {}, alt = {} }, multi = {} }
  local function rel(t, sym) return function(_, a, b) assert(a and b, "nil"); t[a.id .. ">" .. b.id] = true; if sym then t[b.id .. ">" .. a.id] = true end end, function(_, a, b) return t[a.id .. ">" .. b.id] == true end end
  g.setExclusive, g.isExclusive = rel(g.r.ex, true); g.setHideModel, g.isHideModel = rel(g.r.hide); g.setAltModel, g.isAltModel = rel(g.r.alt)
  function g:getId() return self.name end
  function g:size() return #self.l end
  function g:getLocationByIndex(i) return self.l[i + 1] end
  function g:indexOf(a) for i, x in ipairs(self.l) do if x.id == a then return i - 1 end end return -1 end
  function g:getLocation(a) for _, x in ipairs(self.l) do if x.id == a then return x end end end
  function g:getOrCreateLocation(a) assert(a, "id nil"); local x = self:getLocation(a); if x then return x end
    x = { id = a, getId = function(s) return s.id end, setMultiItem = function(s, b) g.multi[s.id.id] = b end }; table.insert(self.l, x); return x end
  function g:moveLocationToIndex(a, i) if i < 0 or i >= #self.l then return end for k, x in ipairs(self.l) do if x.id == a then table.remove(self.l, k); table.insert(self.l, i + 1, x); return end end end
  function g:setMultiItem(a, b) self.multi[a.id] = b end
  function g:isMultiItem(a) return self.multi[a.id] == true end
  return g end
local gs, order = {}, {}
BodyLocations = { getGroup = function(n) if not gs[n] then gs[n] = group(n); order[#order + 1] = gs[n] end return gs[n] end, reset = function() gs, order = {}, {} end,
  getAllGroups = function() local c = {}; for i, g in ipairs(order) do c[i] = g end return { size = function() return #c end, get = function(_, i) return c[i + 1] end } end }
BOOT, INIT, READY = {}, {}, true; Events = setmetatable({}, { __index = function(_, n) return { Add = function(f) if n == "OnGameBoot" then BOOT[#BOOT + 1] = f elseif n == "OnInitWorld" then INIT[#INIT + 1] = f end end } end })
JL = function(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end } end
isServer = function() return false end; isClient = function() return false end
''')
van = rd(PZ + r"\lua\shared\NPCs\BodyLocations.lua"); L.globals().VAN = L.table_from({n: True for n in re.findall(r"ItemBodyLocation\.(\w+)", van)}); L.execute(van)
snap = L.eval("function() local g = BodyLocations.getGroup('Human'); local o = {}; for i, x in ipairs(g.l) do o[i] = x.id.id end; return o, g.r, g.multi end")
o0, r0, m0 = snap(); o0 = list(o0.values()); R0 = {k: set(r0[k].keys()) for k in ("ex", "hide", "alt")}; M0 = {k for k, v in m0.items() if v}
# mods cargados antes: una ubicación propia pintada (gambesón), otra de malla y otra mixta
L.execute("local g = BodyLocations.getGroup('Human'); for _, n in ipairs({'hm:gambeson','kat:legpaint','kat:vest','kat:mixed','kat:ring'}) do g:getOrCreateLocation(ID(n)) end; g:setExclusive(ID('hm:gambeson'), ID('base:jersey')); g:setHideModel(ID('hm:gambeson'), ID('kat:ring')); g:setMultiItem(ID('kat:ring'), true)")
L.execute(r'''
local function it(loc, model, blood) local s = { loc = ID(loc) }; local ci = { getModel = function() if READY then return model end end, getBaseTextures = function() return JL(READY and model == "" and { "x" } or {}) end }
  s.getBodyLocation = function() return s.loc end; s.setBodyLocation = function(_, l) s.loc = l end; s.getClothingItemAsset = function() return ci end; s.getBloodClothingType = function() return JL(blood) end; return s end
ITEMS = { it("hm:gambeson", "", { "Jacket" }), it("kat:legpaint", "", { "Trousers" }), it("kat:vest", "m", { "Jacket" }), it("kat:mixed", "", { "Jacket" }), it("kat:mixed", "m", { "Jacket" }), it("kat:ring", "", {}),
  it("base:short_pants", "", { "ShortsShort" }), it("base:short_pants", "m", { "ShortsShort" }), it("base:pants", "", { "Trousers" }), it("base:pants", "m", { "Trousers" }), it("base:tshirt", "", { "Shirt" }), it("toc:leg_l", "m", {}) }
getScriptManager = function() return { getAllItems = function() return JL(ITEMS) end } end
STATIC = { LEG_PARTS_IND_STR = { Foot = true, LowerLeg = true, UpperLeg = true } }; require = function(n) if n == "TOC/StaticData" then return STATIC end end''')
L.execute(rd(M + r"\lua\shared\TOC\BodyLocations.lua")); # como al unirse a un servidor: en OnGameBoot los XML de ropa aún no están leídos; en OnInitWorld sí (y repetirlo no cambia nada)
L.execute("READY = false; for _, f in ipairs(BOOT) do f() end; READY = true; for i = 1, 2 do for _, f in ipairs(INIT) do f() end end")
o1, r1, m1 = snap(); o1 = list(o1.values()); R1 = {k: set(r1[k].keys()) for k in ("ex", "hide", "alt")}; ix = {n: i for i, n in enumerate(o1)}
ok(len(o1) == len(set(o1)), "ubicaciones repetidas"); ok(not set(o0) - set(o1), "faltan ubicaciones del juego: %s" % (set(o0) - set(o1)))
for k in R0: ok(not R0[k] - R1[k], "relaciones %s perdidas: %s" % (k, sorted(R0[k] - R1[k])[:5])); ok(all("toc:" in x or "hm:" in x for x in R1[k] - R0[k]), "relaciones %s nuevas: %s" % (k, sorted(R1[k] - R0[k])[:5]))
ok(M0 <= {k for k, v in m1.items() if v}, "multiItem perdido"); ok(m1["kat:ring"], "multiItem de otro mod perdido"); ok("hm:gambeson>base:jersey" in R1["ex"] and "hm:gambeson>kat:ring" in R1["hide"], "relaciones de otro mod perdidas")
MV = {"base:pants", "base:short_pants", "base:shorts_short"}; ok([n for n in o1 if n in o0 and n not in MV] == [n for n in o0 if n not in MV], "cambió el orden de las demás ubicaciones")
for n in ("shorts_short", "short_pants", "pants"): ok(ix["toc:legaccessory_r"] < ix["base:" + n] < ix["base:vest_texture"], n + " no quedó encima del muñón")
for n in ("hm:gambeson", "kat:legpaint", "base:pants_skinny", "base:long_dress"): ok(ix[n] < ix["toc:leg_l"], n + " debería ir debajo del muñón")
for n in ("kat:vest", "kat:mixed", "kat:ring"): ok(ix[n] > ix["toc:arm_r"], n + " no debía moverse")
locs = [str(x.loc.id) for x in L.globals().ITEMS.values()]; ok(locs[6:11] == ["base:pants_skinny", "base:short_pants", "base:pants_skinny", "base:pants", "base:tshirt"], "ubicación de prendas pintadas: %s" % locs[6:11])
print("ubicaciones: %d del juego, relaciones conservadas %s" % (len(o0), {k: len(v) for k, v in R0.items()}))

# ---- aspectos: todo lo que puede pedir Resolve existe como ítem, XML y modelo
L.execute("BloodBodyPartType = { Foot_L = 1, Foot_R = 2, LowerLeg_L = 3, LowerLeg_R = 4 }; ImmutableColor = { new = function(r, g, b) return COL(r, g, b) end }; COL = function(r, g, b) return { getRedFloat = function() return r end, getGreenFloat = function() return g end, getBlueFloat = function() return b end } end")
data = L.execute(rd(M + r"\lua\shared\TOC\Plus\LegWearData.lua")); L.globals().DATA = data; L.execute("require = function(n) return n == 'TOC/Plus/LegWearData' and DATA or STATIC end")
LW = L.execute(rd(M + r"\lua\shared\TOC\Plus\LegWear.lua")); L.globals().LW = LW; scr = "".join(rd(f) for f in glob.glob(M + r"\scripts\**\*.txt", recursive=True)); names = set(re.findall(r"\bitem\s+(\w+)", scr)); GT = rd(M + r"\fileGuidTable.xml"); seen = set(); guids = re.findall(r"<guid>(.*?)</guid>", GT); ok(len(guids) == len(set(guids)), "GUID repetidos")
def exists(n):
    if n in seen: return
    seen.add(n); p = M + r"\clothing\clothingItems\%s.xml" % n; ok(n in names, "falta el ítem " + n); ok(os.path.exists(p), "falta el XML " + n); ok("/%s.xml<" % n in GT, "falta en fileGuidTable " + n)
    if os.path.exists(p):
        s = rd(p); [ok(os.path.exists(M + r"\models_X\%s.X" % m), "falta el modelo %s de %s" % (m, n)) for m in re.findall(r"Model>([^<]+)</m_", s)]; c = len(re.findall("<textureChoices>", s)); ok(c == (len(list(data.SHOES.keys())) if n.startswith("ShoeShell") else 11 if "Peg" in n else 22), "%s: %d texturas" % (n, c))
        for t in re.findall("<textureChoices>(.*?)<", s): ok(any(os.path.exists(r + "\\textures\\" + t + ".png") for r in (M, PZ)), "falta la textura %s de %s" % (t, n))
tall, low = L.table_from({"i": 3, "tall": True}), L.table_from({"i": 5, "tall": False}); n = 0
for tier, lv, sd, hem, shoe in itertools.product(("Peg", "Mech", "Medical", "Cyber"), ("Ankle", "", "Thigh"), "LR", (None, "S", "L", "mid", "long"), (None, tall, low)):
    base = "TOC.Prost_%sLeg%s_%s" % (tier, lv, sd); r = LW.Resolve(base, hem, shoe); want, shell = r if isinstance(r, tuple) else (r, None); exists(want[4:]); n += 1
    q = LW.Resolve(want, hem, shoe); ok((q[0] if isinstance(q, tuple) else q) == want, "no es estable: " + want); q = LW.Resolve(want, None, None); ok((q[0] if isinstance(q, tuple) else q) == base, "no vuelve al original: " + want)
    ok((shell is not None) == (shoe is not None and tier != "Peg"), "zapato mal decidido: " + base)
    if shell: exists(shell.name); ok(shell.name == "ShoeShell%s_%s" % ("L" if hem == "long" else "H", sd), "capa " + shell.name)
    if hem is None and not (shoe and shoe.tall and lv == "Ankle"): ok(want == base, "cambia sin motivo " + base)
for t in ("TOC.Prost_HookArm_L", "TOC.Prost_BaseMech_L", "TOC.Amputation_Foot_L", "Base.Trousers", "TOC.Prost_HeadMechHand_R"): ok(LW.ParseLeg(t) is None, "toma por pierna " + t)
print("aspectos probados: %d combinaciones, %d distintos" % (n, len(seen)))

# ---- personaje de mentira: poner, cambiar, elegir pie, quitar
L.execute(r'''
getScriptManager = function() return { FindItem = function(_, n) return {} end } end
local function vis(t, model, tex, tint) local v = { t = t, tc = 0, bt = 0, tint = tint, blood = 0, writes = 0 }
  local ci = { getModel = function() return model end, getBaseTextures = function() return JL(tex or {}) end }
  v.getItemType = function() return v.t end; v.setItemType = function(_, x) v.t = x; v.writes = v.writes + 1 end; v.getTextureChoice = function() return v.tc end; v.setTextureChoice = function(_, i) v.tc = i; v.writes = v.writes + 1 end
  v.getBaseTexture = function() return v.bt end; v.getClothingItem = function() return ci end; v.getClothingItemName = function() return (string.gsub(v.t, "^TOC%.", "")) end; v.getTint = function() return v.tint end; v.setTint = function(_, c) v.tint = c; v.writes = v.writes + 1 end
  v.getBlood = function() return v.blood end; v.getDirt = function() return 0 end; v.getHole = function() return 0 end; v.copyBlood = function(_, o) v.blood = o.blood end; v.copyDirt = function() end; v.copyHoles = function() end; return v, ci end
function ITEM(t, loc, model, tex, blood) local v, ci = vis(t, model, tex, COL(1, 1, 1)); local it; it = { v = v, loc = ID(loc), getID = function() return 0 end, getBodyLocation = function() return it.loc end, getFullType = function() return t end, getVisual = function() return v end, getClothingItem = function() return ci end,
  getScriptItem = function() return { getBloodClothingType = function() return JL(blood or {}) end } end }; return it end
WORN, BODY = {}, {}
CHAR = { getWornItems = function() local w = {}; for i, it in ipairs(WORN) do w[i] = { getItem = function() return it end, getLocation = function() return it.loc end } end return JL(w) end,
  getHumanVisual = function() return { getBodyVisuals = function() return JL(BODY) end, addBodyVisualFromItemType = function(_, t) local v = vis(t); v.tc = 99; BODY[#BODY + 1] = v; return v end,
    removeBodyVisualFromItemType = function(_, t) for i, v in ipairs(BODY) do if v.t == t then return table.remove(BODY, i) end end end } end }
LEG = ITEM("TOC.Prost_MechLeg_L", "toc:legprost_l", "m"); BOOT_ = ITEM("Base.Shoes_ArmyBoots", "base:shoes", "", { "clothes\\Shoes_Socks_Textres\\ArmyBoots" }, { "Shoes" }); SANDAL = ITEM("Base.Shoes_Sandals", "base:shoes", "M_ShoesSandals.x", { "x" })
JEANS = ITEM("Base.Trousers", "base:pants", "bob_trousers", {}, { "Trousers" }); SHORT = ITEM("Base.Shorts_LongDenim", "base:short_pants", "bob_longshorts", {}, { "ShortsShort" }); FOOTB = ITEM("Base.Shorts_FootballPants", "base:short_pants", "", { "x" }); CARGO = ITEM("K.Cargo", "base:pants", "k", {}, { "ShortsShort" }); CAPRI = ITEM("K.Capri", "base:pants", "k", {}, { "Trousers" })
INFO = function(t) if t == "K.Cargo" or t == "K.Capri" then return { legMask = false } end return {} end
function RUN(list) WORN = list; local c = LW.Update(CHAR, INFO); local names = {}; for i, v in ipairs(BODY) do names[i] = v.t end; return c, table.concat(names, ","), LEG.v.t end
''')
run = lambda l: L.eval("function() return RUN({%s}) end" % l)(); P = "TOC.Prost_MechLeg_L"
def step(l, *want): r = run(l); ok(tuple(r) == want, "%s -> %s, esperaba %s" % (l, r, want)); r2 = run(l); ok(r2[0] is False and tuple(r2[1:]) == want[1:], "se repite sin cambios: " + l)
step("LEG", False, "", P); step("LEG,BOOT_", True, "TOC.ShoeShellH_L", P); ok(L.eval("BODY[1].tc") == data.SHOES["armyboots"].i, "textura del zapato")
L.execute("BOOT_.v.blood = .6"); step("LEG,BOOT_", True, "TOC.ShoeShellH_L", P); ok(L.eval("BODY[1].blood") == .6, "la sangre no se copia")
step("LEG,BOOT_,JEANS", True, "TOC.ShoeShellL_L", P); step("LEG,BOOT_,SHORT", True, "TOC.ShoeShellH_L", "TOC.ProstLegL_MechLeg_L"); step("LEG,CARGO,BOOT_", False, "TOC.ShoeShellH_L", "TOC.ProstLegL_MechLeg_L"); step("LEG,CAPRI,BOOT_", True, "TOC.ShoeShellH_L", P); step("LEG,FOOTB,BOOT_", False, "TOC.ShoeShellH_L", P)
L.execute("LEG.v.tc = 14"); step("LEG,BOOT_", True, "", P); L.execute("LEG.v.tc = 3"); step("LEG,BOOT_", True, "TOC.ShoeShellH_L", P); step("LEG,SANDAL", True, "", P); step("LEG,BOOT_", True, "TOC.ShoeShellH_L", P); step("BOOT_", True, "", P)
ok(L.eval("BOOT_.v.writes") == 0 and L.eval("BOOT_.v.t") == "Base.Shoes_ArmyBoots", "se ha tocado el zapato")
L.execute("for i = 1, 121 do BODY[i] = { getClothingItemName = function() return 'x' end } end"); r = L.eval("function() WORN = { LEG, BOOT_ }; LW.Update(CHAR, INFO); return #BODY end")(); ok(r == 121, "pasa del límite de body visuals")
# ---- hallazgos de la revisión: partida guardada con la prenda en su sitio viejo, cadáver, aviso a los demás, nieve
L.execute(r"""
BODY = {}; local g = { ex = {}, isExclusive = function(s, a, b) return s.ex[b.id] == true end }; BodyLocations.getGroup = function() return g end; GROUP = g
local function put(it) it.getBodyLocation = function() return it.want or it.loc end; it.getID = function() return it.id or 0 end; return it end
OLD = put(ITEM("Base.Shorts_FootballPants", "base:short_pants", "", { "x" })); OLD.want = ID("base:pants_skinny"); SKIRT = put(ITEM("Base.Skirt", "base:skirt", "m")); LEG = put(LEG); LEG.id = 77
local gw = CHAR.getWornItems; CHAR.getWornItems = function() local l = gw(); l.getItem = function(_, i) if type(i) == "number" then return nil end for _, it in ipairs(WORN) do if it.loc == i then return it end end end; l.setItem = function(_, loc, it) MOVED = loc.id; it.loc = loc end; return l end
function FIX(list) MOVED = nil; WORN = list; for _, it in ipairs(list) do put(it) end; local c = LW.FixPlaces(CHAR); return c, MOVED end""")
L.execute("OLD.loc = ID('base:short_pants'); GROUP.ex['base:skirt'] = true"); ok(L.eval("function() return FIX({ SKIRT, OLD }) end")() == (False, None), "recoloca aunque se excluya con otra prenda")
L.execute("GROUP.ex = {}"); ok(L.eval("function() return FIX({ SKIRT, OLD }) end")() == (True, "base:pants_skinny"), "no recoloca la prenda guardada"); ok(L.eval("function() return FIX({ SKIRT, OLD }) end")() == (False, None), "recoloca en bucle"); ok(L.eval("function() return FIX({ LEG, SKIRT, BOOT_ }) end")() == (False, None), "mueve ropa normal")
L.execute("WORN = { LEG, BOOT_ }; LEG.v.tc = 0; LW.Update(CHAR, INFO)"); ok(L.eval("#BODY") == 1, "falta la capa antes de morir"); L.execute("LW.ClearShells(CHAR)"); ok(L.eval("#BODY") == 0, "el zapato se queda en el cadáver")
L.execute("LEG.v.t = 'TOC.ProstLegBoot_MechLegAnkle_L'; LW.ClearShells(CHAR)"); ok(L.eval("LEG.v.t") == "TOC.ProstLegFull_MechLegAnkle_L", "el cadáver queda con el pie recortado"); L.execute("LEG.v.t = 'TOC.Prost_MechLeg_L'")
L.execute("LW.Update(CHAR, INFO); isClient = function() return true end; CHAR.isLocalPlayer = function() return false end; WORN = {}; LW.Update(CHAR, INFO)"); ok(L.eval("#BODY") == 1, "borra el zapato de un jugador que aún está llegando"); L.execute("isClient = function() return false end; LW.Update(CHAR, INFO)"); ok(L.eval("#BODY") == 0, "no limpia al quitarse todo")
L.execute("SENT, isServer = nil, function() return true end; sendServerCommand = function(m, c, a) SENT = { m = m, c = c, a = a } end; CD = nil"); L.globals().CD = L.execute(rd(M + r"\lua\shared\TOC\CommandsData.lua")); L.execute("require = function(n) return CD end; LEG.v.getDecal = function() return LEG.v.decal end; LEG.v.setDecal = function(_, d) LEG.v.decal = d end; CHAR.getOnlineID = function() return 5 end; CHAR.resetModelNextFrame = function() end; triggerEvent = function(n) FIRED = n end; getPlayerByOnlineID = function(i) return i == 5 and CHAR or nil end")
LS = L.execute(rd(M + r"\lua\shared\TOC\Plus\LookSync.lua")); L.globals().LS = LS
L.execute("LEG.v.tc = 14; LEG.v.decal = 'TOCD_x'; LS.Send(CHAR, LEG); LEG.v.tc = 0; LEG.v.decal = nil; WORN = { BOOT_, LEG }; LS.Receive(SENT.a)"); ok(L.eval("LEG.v.tc") == 14 and L.eval("LEG.v.decal") == "TOCD_x" and L.eval("FIRED") == "OnClothingUpdated" and L.eval("SENT.c") == "ReceiveLook", "los demás no ven el cambio de aspecto")
L.execute("LEG.v.decal = nil; LS.Send(CHAR, LEG); LEG.v.decal = 'viejo'; LS.Receive(SENT.a); LS.Receive({ player = 9, item = 1 }); LS.Receive(nil)"); ok(L.eval("LEG.v.decal") is None, "el sticker quitado se sigue viendo")
L.execute(r"""START = nil; Events = { OnGameStart = { Add = function(f) START = f end } }; instanceof = function() return false end; getPlayer = function() return CHAR end
P1, M1 = { { "ISnow_CS_PaintedA1", "ISnow_CS_PaintedA2" }, {} }, { { "ISnow_CS_Bag" }, {} }; ISnow = { CHAR_SHELLS = { M1, P1 }, CharSnow = { clothes = function(a, c, s) SEEN = #P1[1]; SEENM = #M1[1]; if a == 9 then error("x") end; if a == 7 and SEEN == 0 then return "removed 0, added 0" end; return "r" end } }""")
L.execute(rd(M + r"\lua\client\TOC\Plus\SnowCompat.lua")); L.execute("START(); START(); STUMP = ITEM('TOC.Amputation_Foot_L', 'toc:leg_l', 'm')")
ok(L.eval("function() WORN = { BOOT_ }; local r = ISnow.CharSnow.clothes(.5, CHAR); return r, SEEN end")() == ("r", 2), "cambia la nieve de quien no tiene amputación"); ok(L.eval("function() WORN = { STUMP, BOOT_ }; local r = ISnow.CharSnow.clothes(.5, CHAR); return r, SEEN, SEENM, #P1[1] end")() == ("r", 0, 1, 2), "nieve sobre el miembro que falta")
ok(L.eval("function() WORN = {}; CHAR.getItemVisuals = function() return JL({ STUMP.v }) end; ISnow.CharSnow.clothes(.5, CHAR); return SEEN end")() == 0, "nieve en un jugador que aún está llegando"); ok(L.eval("function() local r = ISnow.CharSnow.clothes(7, CHAR); return r, SEEN end")() == ("r", 2), "ese mod reharía las capas sin parar")
ok(L.eval("function() return pcall(ISnow.CharSnow.clothes, 9, CHAR), #P1[1] end")()[-1] == 2, "un error deja la tabla de nieve vacía"); L.execute("ISnow = nil; START()")
print("fallos:", bad); sys.exit(1 if bad else 0)
