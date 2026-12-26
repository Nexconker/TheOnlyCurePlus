"""3.5.0: ejecuta el Lua real de stickers/firmas y de canibalismo con objetos simulados, en un jugador y en servidor.
Uso: python test_350.py [media/lua]. No prueba red, Java ni dibujo."""
import os, sys, re
import lupa
_a = sys.argv[1:]; src = open("test_prosthesis_mp.py", encoding="utf-8").read(); src = src[:src.index("CASE = r'''")]
exec(src)
MEDIA = os.path.dirname(MOD); bad = 0
def ok(name, cond, info=""):
    global bad; bad += not cond; print("%s %s %s" % ("OK " if cond else "MAL", name, info))
EXTRA = r'''
SYNC, CMD, NOW = {}, {}, 0
function getTimestampMs() return NOW end
function syncItemModData(p, i) SYNC[#SYNC + 1] = i end
function sendClientCommand(m, c, a) CMD[#CMD + 1] = { m, c, a } end
IsoUtils = { DistanceTo = function(a, b, c, d) return math.sqrt((a - c) ^ 2 + (b - d) ^ 2) end }
Metabolics = {}
local og_inst = instanceItem
function instanceItem(ft)
    if ft == "TOC.HumanMeat" or string.find(ft, "Severed") or ft == "Base.Stew" then
        local it = { _class = "Food", ft = ft, md = {}, age = 0, cooked = false, burnt = false, hung = (SC[ft] or -40) / 100, ex = nil }
        local F = { getFullType = function(s) return s.ft end, getModData = function(s) return s.md end, isCooked = function(s) return s.cooked end, isBurnt = function(s) return s.burnt end,
            getHungChange = function(s) return s.hung end, getScriptItem = function(s) return { getHungerChange = function() return SC[s.ft] end } end,
            copyAgeFrom = function(s, o) s.age = o.age end, copyCookedBurntFrom = function(s, o) s.cooked, s.burnt = o.cooked, o.burnt end,
            haveExtraItems = function(s) return s.ex ~= nil end, getExtraItems = function(s) if not s.ex then return nil end return { contains = function(_, x) for _, v in ipairs(s.ex) do if v == x then return true end end return false end } end }
        return setmetatable(it, { __index = F })
    end
    local it = og_inst(ft); if not it then return nil end
    local vis = { d = nil }
    function vis:getDecal() return self.d end
    function vis:getTextureChoice() return self.tc or 0 end
    function vis:setDecal(x) self.d = x end
    it.getVisual = function() return vis end
    return it
end
local og_player = newPlayer
function newPlayer(n)
    local p = og_player(n); p.x, p.y, p.pen, p.st, p.inf, p.md, p.reset = 0, 0, true, {}, false, {}, 0
    local inv = p:getInventory()
    inv.containsTagRecurse = function() return p.pen end
    inv.getItemWithIDRecursiv = function(_, id) for _, i in ipairs(p.inv) do if i.id == id then return i end end for _, i in ipairs(p.worn) do if i.id == id then return i end end end
    inv.containsRecursive = function(s, i) return s:contains(i) or p:isEquippedClothing(i) end
    inv.getFirstEvalRecurse = function(_, f) for _, i in ipairs(p.inv) do if f(i) then return i end end end
    p.getX = function() return p.x end; p.getY = function() return p.y end
    p.getModData = function() return p.md end; p.isDead = function() return p.dead == true end
    p.resetModelNextFrame = function() p.reset = p.reset + 1 end
    p.getDescriptor = function() return { getForename = function() return n end, getSurname = function() return "Diaz" end } end
    p.getStats = function() return { add = function(_, k, v) p.st[k] = (p.st[k] or 0) + v end } end
    p.getBodyDamage = function() return { isInfected = function() return p.inf end, setInfected = function(_, b) p.inf = b end } end
    p.Eat = function(_, it, pc) if OnEatOf[it.ft] then TOC_Cannibalism.OnEat(it, p, pc) end; return true end
    return p
end
ZombRandFloat = function() return ROLL end; ROLL = 50
CharacterStat = { UNHAPPINESS = "U", STRESS = "S" }
CharacterActionAnims = {}
ISAddItemInRecipe = ISBaseTimedAction:derive("ISAddItemInRecipe")
function ISAddItemInRecipe:complete() self.baseItem.ex = self.baseItem.ex or {}; table.insert(self.baseItem.ex, self.usedItem.ft); return true end
'''
scr = open(os.path.join(MEDIA, "scripts/TOC_severed_items.txt"), encoding="utf-8").read()
ITEMS = {m.group(1): m.group(2) for m in re.finditer(r"\n\titem (\w+)\n\t\{(.*?)\n\t\}", scr, re.S)}
for server in (False, True):
    print("==", "SERVIDOR" if server else "UN JUGADOR")
    L, req = world(server); g = L.globals(); L.execute("SC, OnEatOf = {}, {}")
    for n, b in ITEMS.items():
        h = re.search(r"HungerChange = (-?\d+)", b)
        if h: g.SC["TOC." + n] = float(h.group(1)); g.OnEatOf["TOC." + n] = "OnEat = TOC_Cannibalism.OnEat" in b
    L.execute(EXTRA); L.execute('local S = {}; ModData.getOrCreate = function(k) S[k] = S[k] or {}; return S[k] end; WIPE = function() S = {} end')
    real = open(os.path.join(PZ, "shared/TimedActions/ISEatFoodAction.lua"), encoding="utf-8").read()
    g._LOADED["TimedActions/ISAddItemInRecipe"] = True
    C = req("TOC/Plus/Cannibalism"); D = req("TOC/Plus/ProsthesisDecor")
    # ---------- stickers y firmas
    r = L.eval(r'''function(D)
        local p = newPlayer("Ana"); local out = {}
        local it = p:getInventory():AddItem("TOC.Prost_CyberLeg_L"); p:setWornItem(it:getBodyLocation(), it)
        out.none = D.DecalName(it); out.bad = D.Do(p, it, "sticker", "Hack"); out.st = D.Do(p, it, "sticker", "Skull"); out.d1 = it:getVisual():getDecal()
        out.sg = D.Do(p, it, "sign", "  hola <b>%1\n mundo " .. string.rep("x", 90), "Ana <Diaz>"); out.d2 = it:getVisual():getDecal(); out.text = it.md.TOCSigns[1].text; out.name = it.md.TOCSigns[1].name
        for i = 1, 20 do D.Do(p, it, "sign", "a", "b") end; out.n = #it.md.TOCSigns; out.tip = D.TooltipText(it)
        local new = instanceItem("TOC.Prost_CyberLeg_R"); new.md = it.md; new:getVisual():setDecal(it:getVisual():getDecal()); D.Refresh(new); out.d3 = new:getVisual():getDecal()
        D.Do(p, it, "peel"); out.d4 = it:getVisual():getDecal(); D.Do(p, it, "wipe"); out.d5 = it:getVisual():getDecal(); out.reset = p.reset; out.tip2 = D.TooltipText(it)
        out.head = D.IsDecorable(instanceItem("TOC.Prost_HeadKnob_L")); return out end''')(D)
    dec = set(os.path.splitext(f)[0] for f in os.listdir(os.path.join(MEDIA, "clothing/clothingDecals")))
    ok("sticker, firma, quitar y borrar", r.none is None and not r.bad and r.st and r.sg and r.d1.endswith("_L_Skull") and r.d2.endswith("_L_Skull_s") and r.d4.endswith("_L_None_s") and r.d5 is None and r.tip2 is None and r.reset > 3, (r.d1, r.d2, r.d4))
    ok("los decals existen", {r.d1, r.d2, r.d3, r.d4} <= dec); ok("al cambiar de lado usa el otro", "_R_" in r.d3, r.d3)
    ok("texto limpio y con límite", len(r.text) <= 40 and not re.search(r"[<>%\n]", r.text + r.name) and r.text.startswith("hola"), repr(r.text)); ok("máximo 8 firmas", r.n == 8 and r.tip.count("\n") == 8); ok("las cabezas no se decoran", not r.head)
    names = L.eval("function(D) local t={} for _, b in ipairs({'Prost_BaseWood','Prost_BaseScrap','Prost_BaseMech','Prost_BaseMed','Prost_BaseCyber','Prost_PegLeg','Prost_PegLegAnkle','Prost_PegLegThigh','Prost_MechLeg','Prost_MechLegAnkle','Prost_MechLegThigh','Prost_MedicalLeg','Prost_MedicalLegAnkle','Prost_MedicalLegThigh','Prost_CyberLeg','Prost_CyberLegAnkle','Prost_CyberLegThigh'}) do for _, s in ipairs({'L','R'}) do local it=instanceItem('TOC.'..b..'_'..s); for i=0,#D.STICKERS do for f=0,1 do it.md={TOCSticker=D.STICKERS[i],TOCSigns=f==1 and {{name='a',text='b'}} or nil}; local n=D.DecalName(it); if n then t[#t+1]=n end end end end end return t end")(D)
    miss = [n for n in names.values() if n not in dec]; ok("todas las combinaciones tienen dibujo", not miss, "%d %s" % (len(names), miss[:3]))
    r = L.eval(r'''function(D) local out, names = {}, {}; local p = newPlayer("Ana")
        local function it(t) local i = instanceItem("TOC." .. t); return i end
        for _, b in ipairs({"PegLeg","MedicalLeg","CyberLeg","MechLeg"}) do for _, l in ipairs({"","Ankle","Thigh"}) do for _, s in ipairs({"L","R"}) do for _, pl in ipairs({"Shin","Thigh","Nada"}) do for _, st in ipairs(D.STICKERS) do for f = 0, 1 do
            local i = it("Prost_" .. b .. l .. "_" .. s); D.SetSticker(i, st, pl); i.md.TOCSigns = f == 1 and {{name="a",text="b"}} or nil; names[#names+1] = D.DecalName(i) end end end end end end
        out.names = names
        local i = it("Prost_MedicalLeg_L"); out.a = D.Do(p, i, "sticker", "Skull:Shin") and i:getVisual():getDecal(); out.b = D.Do(p, i, "sticker", "Skull") and i:getVisual():getDecal(); out.c = D.Do(p, i, "sticker", "Skull:Thigh") and i:getVisual():getDecal()
        out.hack = D.Do(p, i, "sticker", "Skull:Shin:x") or D.Do(p, i, "sticker", ":Shin") or D.Do(p, i, "sticker", 5) or D.Do(p, i, "sticker", {}) or D.Do(p, i, "sticker", nil)
        D.Do(p, i, "sticker", "Paw:Shin"); D.Do(p, i, "peel"); out.peel = i.md.TOCStickerPlace == nil and i:getVisual():getDecal() == nil
        local t = it("Prost_MedicalLegThigh_L"); D.Do(p, t, "sticker", "Paw:Thigh"); local n = it("Prost_MedicalLegAnkle_L"); n.md = t.md; D.Refresh(n); out.refit = n:getVisual():getDecal(); local m = it("Prost_MechLeg_L"); D.Do(p, m, "sticker", "Paw:Shin"); out.mech = m:getVisual():getDecal()
        out.arm = #D.GetPlaces(it("Prost_BaseMed_L")); return out end''')(D)
    miss = [n for n in r.names.values() if n not in dec]; ok("stickers en muslo y espinilla: todos tienen dibujo", not miss, "%d %s" % (len(set(r.names.values())), miss[:3]))
    ok("elegir sitio, volver al encaje y sitio que no existe", (r.a, r.b, r.c) == ("TOCD_medicalLeg_L_Skull_Shin", "TOCD_medicalLeg_L_Skull", "TOCD_medicalLeg_L_Skull"), (r.a, r.b, r.c)); ok("valores raros rechazados", not r.hack); ok("quitar borra el sitio", r.peel)
    ok("al pasar a un nivel sin ese sitio vuelve al encaje", r.refit == "TOCD_medicalLegAnkle_L_Paw", r.refit); ok("la mecánica y los brazos sólo en el encaje", r.mech == "TOCD_mechLeg_L_Paw" and r.arm == 0, r.mech)
    if server:
        L.execute("CMDTAB={}; Events.OnClientCommand={Add=function(f) CMDTAB[1]=f end}")
        g.instanceof = g.instanceof; S = req("TOC/ServerItemsCommands"); CM = req("TOC/CommonMethods")
        r = L.eval(r'''function(D, S, CM) local out = {}
          local a, b = newPlayer("Ana"), newPlayer("Beto"); CM.GetPatientForServer = function(n) return n == 7 and b or nil end
          local it = b:getInventory():AddItem("TOC.Prost_PegLeg_R"); b:setWornItem(it:getBodyLocation(), it); NOW = 10000
          local function sign(t) MSG = {}; S.SignOther(a, { patientNum = 7, itemType = "TOC.Prost_PegLeg_R", text = t }); return #D.GetSigns(it), #MSG end
          out.ok, out.msg = sign("mejorate"); out.spam = sign("otra"); NOW = 20000; b.x = 9; out.far = sign("x"); b.x = 1; a.pen = false; out.nopen = sign("x"); a.pen = true; out.num = sign(55); NOW = 30000; out.again = sign("y")
          out.name = it.md.TOCSigns[1].name; out.decal = it:getVisual():getDecal()
          S.Decorate(a, { itemId = it.id, kind = "wipe" }); out.steal = #D.GetSigns(it); SYNC = {}; S.Decorate(b, { itemId = it.id, kind = "wipe" }); out.own, out.sync = #D.GetSigns(it), #SYNC
          S.Decorate(b, nil); S.Decorate(b, { itemId = it.id, kind = {}, value = {} }); S.Decorate(b, { itemId = it.id, kind = "sign", value = {} }); return out end''')(D, S, CM)
        r2 = L.eval(r'''function(LS) local out, b = {}, newPlayer("Caro"); local it = b:getInventory():AddItem("TOC.Prost_CyberLeg_L"); b:setWornItem(it:getBodyLocation(), it)
          it.md.TOCSticker = "Skull"; it:getVisual():setDecal("TOCD_cyberArm_L_Skull"); MSG = {}; LS.SendDecals(b); out.n = #MSG; out.sent = MSG[1] and MSG[1][3].decal; out.now = it:getVisual():getDecal(); return out end''')(req("TOC/Plus/LookSync"))
        ok("servidor: un sticker guardado con el nombre viejo se manda ya corregido", (r2.n, r2.sent, r2.now) == (1, "TOCD_cyberLeg_L_Skull", "TOCD_cyberLeg_L_Skull"), (r2.n, r2.sent, r2.now))
        ok("firmar la de otro: llega, avisa a los dos y queda el nombre real", r.ok == 1 and r.msg == 3 and r.name == "Ana Diaz" and r.decal == "TOCD_pegLeg_R_None_s"); ok("rechaza spam, lejos y sin bolígrafo", (r.spam, r.far, r.nopen) == (1, 1, 1), (r.spam, r.far, r.nopen))
        ok("texto que no es texto: firma sola, sin error", r.num == 2 and r.again == 3, (r.num, r.again)); ok("nadie toca la prótesis de otro con Decorate", r.steal == 3 and r.own == 0 and r.sync == 1)
    # ---------- canibalismo
    ok("todos los miembros se comen y cocinan", all("CantEat" not in b and "IsCookable = true" in b and "OnEat = TOC_Cannibalism.OnEat" in b for n, b in ITEMS.items() if n != "StickerSheet"))
    r = L.eval(r'''function(C) local out = {}; SandboxVars.TOC = {}; SandboxVars.ZombieLore = { Transmission = 1 }
        local function eat(inf, cooked, roll, pc) local p = newPlayer("Ana"); local m = instanceItem(C.MEAT); m.md.TOC_Infected = inf; m.cooked = cooked; ROLL = roll; WIPE(); C.OnEat(m, p, pc or 1); return p.inf, p.st.U end
        out.raw = eat(true, false, 79); out.rawmiss = eat(true, false, 81); out.half = eat(true, false, 41, .5); out.cook = eat(true, true, 6); out.cookbad = eat(true, true, 4); out.clean = eat(nil, false, 0)
        SandboxVars.ZombieLore.Transmission = 4; out.none = eat(true, false, 0); SandboxVars.ZombieLore.Transmission = 1
        WIPE(); local z = newPlayer('Zoe'); out.d0 = C.InfectedByEating(z); ROLL = 0; local mz = instanceItem(C.MEAT); mz.md.TOC_Infected = true; C.OnEat(mz, z, 1); out.d1 = C.InfectedByEating(z); z.inf = false; out.d2 = C.InfectedByEating(z); z.inf = true; out.d3 = C.InfectedByEating(z)
        local p = newPlayer("Ana"); local u = {}; ROLL = 99
        for i = 1, 10 do p.st = {}; C.OnEat(instanceItem(C.MEAT), p, 1); u[i] = p.st.U or 0 end; out.u1, out.u5, out.u9 = u[1], u[5], u[9]
        local limb = instanceItem("TOC.SeveredUpperLeg"); C.TagLimb(limb, true, "Ana"); limb.age, limb.cooked = 1.5, true
        local function list(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end } end
        local function cut(l) local q = newPlayer("Beto"); local meat = instanceItem(C.MEAT); C.OnButcher({ getAllConsumedItems = function() return list({ l }) end, getAllCreatedItems = function() return list({ meat }) end }, q); return q, meat end
        local q, meat = cut(limb); out.cuts = 1 + #q.inv; out.tag = meat.md.TOC_Infected and q.inv[1].md.TOC_Infected and q.inv[6].md.TOC_Owner == "Ana"; out.age = q.inv[1].age; out.ck = q.inv[1].cooked
        limb.hung = limb.hung / 2; out.halfcuts = 1 + #(cut(limb)).inv; out.hand = 1 + #(cut(instanceItem("TOC.SeveredHand"))).inv
        -- guiso
        local stew = instanceItem("Base.Stew"); local a = ISAddItemInRecipe.new(ISAddItemInRecipe, p); a.baseItem, a.usedItem = stew, meat; a:complete(); out.stew = C.IsDish(stew) and stew.md.TOC_Infected
        WIPE(); local e = newPlayer("Ana"); ROLL = 47; local act = setmetatable({ character = e, item = stew, percentage = 1 }, { __index = ISEatFoodAction }); act:complete(); out.stewinf, out.stewu = e.inf, e.st.U
        local e2 = newPlayer("Eva"); local plain = instanceItem("Base.Stew"); plain.ex = { "Base.Carrots" }; act.character, act.item = e2, plain; act:complete(); out.plain = e2.st.U
        local e3 = newPlayer("Eva"); act.character, act.item, act.percentage = e3, stew, 1; act:eat(stew, .5); out.partial = e3.st.U
        SandboxVars.TOC.Cannibalism = false; out.off = C.OnTest(limb); out.knife = C.OnTest({ getFullType = function() return "Base.KitchenKnife" end }); SandboxVars.TOC.Cannibalism = nil; out.on = C.OnTest(limb)
        out.dc = #C.CUTS; return out end''')(C)
    ok("riesgo: crudo 80 %, medio 40 %, cocinado 5 %, sano 0", (r.raw, r.rawmiss, r.half, r.cook, r.cookbad, r.clean, r.none) == (True, False, False, False, True, False, False))
    ok("la infección comida no se cura amputando", (r.d0, r.d1, r.d2, r.d3) == (False, True, False, False)); ok("la mente se acostumbra", r.u1 == 20 and r.u5 == 10 and r.u9 == 0, (r.u1, r.u5, r.u9)); ok("despiece: pierna 7, media pierna 4, mano 1", (r.cuts, r.halfcuts, r.hand) == (7, 4, 1), (r.cuts, r.halfcuts, r.hand))
    ok("la carne hereda infección, dueño, edad y cocción", bool(r.tag) and r.age == 1.5 and r.ck); ok("guiso: infecta y afecta; uno normal no; a medias, la mitad", bool(r.stew) and r.stewinf and r.stewu == 12 and r.plain is None and r.partial == 6, (r.stewu, r.partial))
    ok("opción apagada: no se despieza", not r.off and r.knife and r.on)
print("FALLOS:", bad); sys.exit(bad > 0)
