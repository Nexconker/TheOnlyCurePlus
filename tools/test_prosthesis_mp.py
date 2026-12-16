"""Prueba sin arrancar el juego: ponerse prótesis en SP / servidor con los ISWearClothing e ISClothingExtraAction REALES del
juego instalado, sobre una imitación de la API (objetos, inventario, ropa puesta). Uso:
    python test_prosthesis_mp.py [ruta a la carpeta media/lua del mod]
No prueba red, Java ni modelos: sólo la lógica Lua del servidor."""
import sys, os, lupa
PZ = r"D:\SteamLibrary\steamapps\common\ProjectZomboid\media\lua"
MOD = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media\lua"

STUBS = r'''
SERVER = ...
function isServer() return SERVER end
function isClient() return false end
MSG = {}
PLAYER = nil
function getPlayer() if SERVER then return nil end return PLAYER end
unpack = unpack or table.unpack
string.contains = function(s, x) return string.find(s, x, 1, true) ~= nil end
table.wipe = function(t) for k in pairs(t) do t[k] = nil end end
function getText(k) return k end
getGameVersion = function() return "42.23" end
getTexture = function() return nil end
luautils = { stringStarts = function(s, x) return string.sub(s, 1, #x) == x end }
TOC_DEBUG = { print = function() end }
SandboxVars = { TOC = {} }
local auto
auto = function(name) return setmetatable({}, { __index = function(t, k) local v = name .. "." .. tostring(k); rawset(t, k, v); return v end }) end
ItemTag, CharacterTrait, CharacterStat, BloodBodyPartType, MoodleType = auto("tag"), auto("trait"), auto("stat"), auto("blood"), auto("mood")
ItemBodyLocation = auto("base"); ItemBodyLocation.get = function(x) return x end
ResourceLocation = { of = function(s) return s end }
BodyPartType = setmetatable({ ToString = function(x) return x end, FromIndex = function(i) return i end, ToIndex = function() return 0 end },
    { __index = function(t, k) return k end })
LuaEventManager = { AddEvent = function(n) Events[n] = { Add = function() end, Remove = function() end } end }
Events = setmetatable({}, { __index = function(t, k) local e = { Add = function() end, Remove = function() end }; rawset(t, k, e); return e end })
function triggerEvent() end
function sendServerCommand(...) MSG[#MSG + 1] = { ... } end
function sendClientCommand() end
function sendRemoveItemFromContainer() end
function sendAddItemToContainer() end
function sendClothing() end
function syncVisuals() end
function sendEquip() end
function moduleDotType(m, t) if string.find(t, ".", 1, true) then return t end return m .. "." .. t end
ModData = { getOrCreate = function() return {} end, add = function() end, remove = function() end }
HaloTextHelper = { addText = function(_, t) MSG[#MSG + 1] = t end, addBadText = function(_, t) MSG[#MSG + 1] = t end }
ISInventoryPage = {}
ISBaseObject = {}
function ISBaseObject:derive(t) local o = {}; setmetatable(o, self); self.__index = self; o.Type = t; return o end
ISBaseTimedAction = ISBaseObject:derive("ISBaseTimedAction")
function ISBaseTimedAction.new(self, c) local o = {}; setmetatable(o, self); self.__index = self; o.character = c; return o end
function ISBaseTimedAction.perform() end
function ISBaseTimedAction.stop() end
ISUnequipAction = ISBaseTimedAction:derive("ISUnequipAction")
function ISUnequipAction:complete() self.character:removeWornItem(self.item); return true end
function instanceof(o, c) return type(o) == "table" and o._class ~= nil and (o._class == c or c == "InventoryItem" and o._class == "Clothing") end

local NAMES = {}
function defItem(ft, loc, extra) NAMES[ft] = { loc = loc, extra = extra } end
function getScriptManager() return { FindItem = function(_, t) return NAMES[t] end } end
local uid = 0
local any = setmetatable({}, { __index = function() return function() return nil end end })
function instanceItem(ft)
    local d = NAMES[ft]; if not d then return nil end
    uid = uid + 1
    local it = { _class = "Clothing", id = uid, ft = ft, cond = 10, md = {} }
    local loc = setmetatable({}, { __tostring = function() return d.loc end, __eq = function(a, b) return tostring(a) == tostring(b) end })
    loc.toString = function() return d.loc end
    local M = {}
    function M:getFullType() return self.ft end
    function M:getType() return string.gsub(self.ft, "^TOC%.", "") end
    function M:getModule() return "TOC" end
    function M:getID() return self.id end
    function M:getBodyLocation() return loc end
    function M:isBroken() return false end
    function M:IsClothing() return true end
    function M:IsInventoryContainer() return false end
    function M:canBeEquipped() return "" end
    function M:getCategory() return "Clothing" end
    function M:hasTag() return false end
    function M:getCondition() return self.cond end
    function M:getConditionMax() return 10 end
    function M:setCondition(c) self.cond = c end
    function M:getVisual() return any end
    function M:getClothingItem() return {} end
    function M:getModData() return self.md end
    function M:hasModData() return false end
    function M:getClothingExtraSubmenu() return "x" end
    function M:getClothingItemExtra() return { get = function() return d.extra end } end
    function M:getClothingItemExtraOption() return { size = function() return d.extra and 1 or 0 end } end
    function M:getContainer() return self.cont end
    setmetatable(it, { __index = function(_, k) return M[k] or function() return nil end end })
    return it
end

function newPlayer(name)
    local p = { _class = "IsoPlayer", inv = {}, worn = {} }
    local inv = { _p = p }
    function inv:contains(i) for _, x in ipairs(p.inv) do if x == i then return true end end return false end
    function inv:AddItem(i) if type(i) == "string" then i = instanceItem(i) end; table.insert(p.inv, i); i.cont = inv; return i end
    function inv:Remove(i) for k, x in ipairs(p.inv) do if x == i then table.remove(p.inv, k); i.cont = nil; return end end end
    local M = {}
    function M:getUsername() return name end
    function M:getInventory() return inv end
    function M:isTimedActionInstant() return false end
    function M:getWornItem(loc) for _, w in ipairs(p.worn) do if tostring(w:getBodyLocation()) == tostring(loc) then return w end end end
    function M:setWornItem(loc, item)
        for k, w in ipairs(p.worn) do if tostring(w:getBodyLocation()) == tostring(loc) then table.remove(p.worn, k); break end end
        if item then table.insert(p.worn, item) end
    end
    function M:removeWornItem(item) for k, w in ipairs(p.worn) do if w == item then table.remove(p.worn, k); return end end end
    function M:isEquippedClothing(item) for _, w in ipairs(p.worn) do if w == item then return true end end return false end
    function M:getWornItems() return { size = function() return #p.worn end, get = function(_, i) return { getItem = function() return p.worn[i + 1] end } end } end
    function M:getHumanVisual() return { getHairModel = function() return { contains = function() return false end } end } end
    function M:isLocalPlayer() return not SERVER end
    function M:getOnlineID() return 1 end
    setmetatable(p, { __index = function(_, k) return M[k] or function() return nil end end })
    return p
end
'''


def world(server):
    L = lupa.LuaRuntime(unpack_returned_tuples=True)
    L.execute("local f = ...; _STUB = f", STUBS)
    L.execute("assert((loadstring or load)(_STUB))(" + ("true" if server else "false") + ")")

    def req(name):
        g = L.globals()
        cache = g._LOADED
        if cache[name] is not None: return cache[name]
        for p in (os.path.join(MOD, "shared", name + ".lua"), os.path.join(MOD, "server", name + ".lua"), os.path.join(PZ, "shared", name + ".lua")):
            if os.path.exists(p) and name not in ("TOC/Debug", "ISBaseObject", "TimedActions/ISBaseTimedAction"):
                r = L.execute(open(p, encoding="utf-8").read())
                cache[name] = True if r is None else r
                return cache[name]
        cache[name] = True
        return True
    L.globals()._LOADED = L.table()
    L.globals().require = req
    req("TimedActions/ISWearClothing"); req("TimedActions/ISClothingExtraAction")
    import re, glob
    for f in glob.glob(os.path.join(os.path.dirname(MOD), "scripts", "*.txt")):
        for m in re.finditer(r"item\s+(\w+)\s*\{(.*?)\n\s*\}", open(f, encoding="utf-8").read(), re.S):
            loc = re.search(r"BodyLocation\s*=\s*([\w:]+)", m.group(2)); ex = re.search(r"ClothingItemExtra\s*=\s*([\w.]+)", m.group(2))
            if loc: L.globals().defItem("TOC." + m.group(1), loc.group(1).lower(), ex.group(1) if ex else None)
    req("TOC/Handlers/ProsthesisHandler"); req("TOC/Plus/ModularProsthesis")
    return L, req


CASE = r'''
local cuts, worn, give, extra = ...
local DC, PH, CH = require("TOC/Controllers/DataController"), require("TOC/Handlers/ProsthesisHandler"), require("TOC/Handlers/CachedDataHandler")
local p = newPlayer("juan"); PLAYER = p
local dc = DC:new("juan"); dc.tocData = DC.Migrate({}); dc.isDataReady = true
for c in string.gmatch(cuts, "[%w_]+") do dc:setCutLimb(c, true, true, true) end
if not COLD then CH.CalculateCacheableValues("juan") end
local function act(item, ex)
    local a = ex and ISClothingExtraAction:new(p, item, ex) or ISWearClothing:new(p, item)
    local v = a:isValid()
    return v, v and a:complete() or false
end
for w in string.gmatch(worn, "[%w_]+") do act(p:getInventory():AddItem("TOC." .. w)) end
local it = p:getInventory():AddItem("TOC." .. give)
local v, r = act(it, extra ~= "" and ("TOC." .. extra) or nil)
local names = {}
for i, w in ipairs(p.worn) do names[i] = string.gsub(w:getFullType(), "^TOC%.", "") end
table.sort(names)
local st = {}
for _, g in ipairs({ "Top_L", "Top_R", "Bottom_L", "Bottom_R" }) do
    if dc:getIsProstEquippedGroup(g) then
        local h = dc:getProstHead(g)
        st[#st + 1] = string.gsub(tostring(dc:getProstType(g)), "^TOC%.", "") .. (h and ("+" .. string.gsub(h, "^TOC%.", "")) or "")
    end
end
table.sort(st)
return tostring(v) .. "/" .. tostring(r), table.concat(names, ","), table.concat(st, ","), #p.inv, #MSG
'''
CASES = [
    # descripción, cortes, ya puesto, objeto, otro lado, puesto esperado
    ("base izq. en antebrazo izq.", "ForeArm_L", "", "Prost_BaseWood_L", "", "Prost_BaseWood_L"),
    ("base izq. en muñeca izq.", "Hand_L", "", "Prost_BaseWood_L", "", "Prost_BaseWoodWrist_L"),
    ("base izq., sólo falta el brazo der.", "Hand_R", "", "Prost_BaseWood_L", "", "Prost_BaseWoodWrist_R"),
    ("poner en el otro lado (muñeca der.)", "Hand_R", "", "Prost_BaseWood_L", "Prost_BaseWood_R", "Prost_BaseWoodWrist_R"),
    ("cambiar de lado la puesta", "Hand_L Hand_R", "", "Prost_BaseMed_L", "Prost_BaseMed_R", "Prost_BaseMedWrist_R"),
    ("perilla sobre base", "Hand_L", "Prost_BaseWood_L", "Prost_HeadKnob_L", "", "Prost_BaseWoodWrist_L,Prost_HeadKnob_L"),
    ("perilla a la derecha", "Hand_R", "Prost_BaseWood_L", "Prost_HeadKnob_L", "", "Prost_BaseWoodWrist_R,Prost_HeadKnob_R"),
    ("mano médica con 'otro lado'", "Hand_R", "Prost_BaseMed_L", "Prost_HeadMedHand_L", "Prost_HeadMedHand_R", "Prost_BaseMedWrist_R,Prost_HeadMedHand_R"),
    ("pata de palo, pie der.", "Foot_R", "", "Prost_PegLeg_L", "", None),
    ("pata de palo, 'otro lado'", "Foot_R", "", "Prost_PegLeg_L", "Prost_PegLeg_R", None),
    ("sin amputación: se rechaza", "", "", "Prost_BaseWood_L", "", ""),
]
bad = 0
for server in (False, True):
    for cold in ((False, True) if server else (False,)):
        print("==", "SERVIDOR" + (" recién arrancado (caché vacía)" if cold else "") if server else "UN JUGADOR")
        for d, cuts, worn, give, extra, want in CASES:
            L, req = world(server)
            L.globals().COLD = cold
            try:
                vr, w, st, n, msg = L.execute(CASE, cuts, worn, give, extra)
            except Exception as e:
                print("  ERROR", d, "->", str(e)[:200]); bad += 1; continue
            state = ",".join(sorted(x for s in st.split(",") if s for x in s.split("+")))
            ok = state == w and (w == want if want is not None else w != "") and not (server and msg > 0 and want != "" and "UI_Say" in str(msg))
            bad += not ok
            print("  %s %-38s %-12s puesto=[%s] datos=[%s]" % ("OK   " if ok else "FALLA", d, vr, w, st))
print("fallos:", bad)
sys.exit(1 if bad else 0)
