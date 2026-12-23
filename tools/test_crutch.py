"""3.3.13: ejecuta el LegMobility.lua real con un jugador falso: qué nodo de animación, velocidad, correr y resistencia en cada caso.
Uso: python test_crutch.py [carpeta media]"""
import os, sys, re, xml.etree.ElementTree as ET
from lupa import LuaRuntime
M = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"
L = LuaRuntime(unpack_returned_tuples=True); g = L.globals()
L.execute('''
MOB={NONE="NONE",CRAWL="CRAWL",CRUTCH="CRUTCH",PEG="PEG",FULL="FULL"}
CharacterStat={ENDURANCE="E"}; SandboxVars={TOC={}}; said={}; synced={}; now=0; client=false; pcallErr=nil
local rp=pcall; pcall=function(f,...) local r={rp(f,...)}; if not r[1] then pcallErr=r[2] end; return table.unpack(r) end
Events=setmetatable({},{__index=function(t,k) local e={Add=function(f) t["_"..k]=f end}; rawset(t,k,e); return e end})
getText=function(k) return k end; instanceof=function() return true end; isClient=function() return client end
getTimestampMs=function() return now end; getGameSpeed=function() return 1 end; TOC_DEBUG={print=function(x) print(x) end}
getGameTime=function() return {getRealworldSecondsSinceLastUpdate=function() return 1/60 end} end
addVariableToSyncList=function(v) synced[v]=true end; sendClientCommand=function() end; getPlayer=function() return P end
dc={cut={},eq={},ty={},rh={}}
function dc:getRehab(x) return self.rh[x] or 100 end
function dc:getIsAnyLimbCut() return next(self.cut)~=nil end
function dc:getIsCut(l) return self.cut[l]==true end
function dc:getIsProstEquippedGroup(x) return self.eq[x]==true end
function dc:getProstType(x) return self.ty[x] end
function dc:setIsProstEquipped() end; function dc:setProstType() end
mods={["TOC/Controllers/DataController"]={GetReady=function() return dc end},
["TOC/StaticData"]={MOBILITY=MOB,SIDES_STR={"L","R"},CRUTCHES={["TOC.Crutch"]={speed=1,drain=1},["TOC.CrutchBranch"]={speed=0.85,drain=1.5,secondsPerPoint=120}},GetProsthesisTier=function(t) return {sprint=t~="Peg"} end},
["TOC/Plus/Messages"]={Say=function(p,t) table.insert(said,t) end},
["TOC/Handlers/ProsthesisHandler"]={FindWornProsthesis=function() return true end,SearchAndSetupProsthesis=function() end}}
require=function(n) return mods[n] or error("sin "..n) end
function newPlayer() return {v={WalkInjury=0,WalkSpeed=0.8},prim=nil,sec=nil,run=false,spr=false,allowRun=true,allowSprint=true,cs=false,E=1,moving=true,sent=0} end
Pm={}; Pm.__index=Pm
function Pm:getUsername() return "x" end; function Pm:isLocalPlayer() return true end
function Pm:getPrimaryHandItem() return self.prim end; function Pm:getSecondaryHandItem() return self.sec end
function Pm:getWornItems() return nil end; function Pm:getVehicle() return self.veh end; function Pm:hasTrait() return false end
function Pm:getVariableFloat(k,d) local x=self.v[k]; if x==nil then return d end; return tonumber(x) end
function Pm:setVariable(k,x) self.v[k]=x; self.sent=self.sent+1 end
function Pm:setAllowRun(b) self.allowRun=b end; function Pm:setAllowSprint(b) self.allowSprint=b end
function Pm:setMoodleCantSprint(b) self.cs=b end; function Pm:setBlockMovement() end
function Pm:isRunning() return self.run end; function Pm:isSprinting() return self.spr end; function Pm:setRunning(b) self.run=b end; function Pm:setSprinting(b) self.spr=b end
function Pm:isSneaking() return false end; function Pm:setSneaking() end; function Pm:isKnockedDown() return false end; function Pm:setKnockedDown() end
function Pm:isPlayerMoving() return self.moving end
function Pm:getStats() local s=self; return {get=function() return s.E end,set=function(_,k,x) s.E=x end} end
function Pm:removeFromHands(i) if self.prim==i then self.prim=nil end; if self.sec==i then self.sec=nil end end
CR={getFullType=function() return "TOC.Crutch" end}
CB={c=10,getFullType=function() return "TOC.CrutchBranch" end,getCondition=function(s) return s.c end,setCondition=function(s,x) s.c=x end}
''')
L.execute("function _setmod(n,m) mods[n]=m end"); g._setmod("TOC/Plus/Rehab", L.execute(open(os.path.join(M, "lua/shared/TOC/Plus/Rehab.lua"), encoding="utf-8").read()))
assert re.search(r'\["TOC.CrutchBranch"\] = \{ speed = 0.85, drain = 1.5, secondsPerPoint = 120 \}', open(os.path.join(M, "lua/shared/TOC/StaticData.lua"), encoding="utf-8").read()), "cambió StaticData.CRUTCHES"
LM = L.execute(open(os.path.join(M, "lua/client/TOC/Plus/LegMobility.lua"), encoding="utf-8").read())
A = os.path.join(M, "AnimSets/player/movement"); CLIP = {"TOC_Crutch_Walk_%s_%s" % (a, b): 1.181 for a in "LR" for b in "LR"}
assert all(os.path.exists(os.path.join(M, "anims_X/Bob", c + ".X")) for c in CLIP)
nodes = []
for f in os.listdir(A):
    if "Crutch" in f or "A_TOC_Limp" in f:
        r = ET.parse(os.path.join(A, f)).getroot(); nodes.append((r.findtext("m_Name"), r.findtext("m_AnimName"), r.findtext("m_SpeedScale"), {c.findtext("m_Name"): c.findtext("m_Value") for c in r.findall("m_Conditions")}))
fail = 0
def step(n=20):
    for _ in range(n): g.now += 1000 / 60; g.Events._OnPlayerUpdate(g.P)
def pick():
    v = {"isTurningAround": "false", "sneaking": "false", "inTrees": "false", **dict(g.P.v)}; hit = [n for n in nodes if all(str(v.get(k)) == x for k, x in n[3].items())]
    if hit: best = max(len(n[3]) for n in hit); hit = [n for n in hit if len(n[3]) == best]          # como el juego: gana el que más condiciones cumple
    assert len(hit) <= 1, hit
    if hit and "Limp" in hit[0][0]: return hit[0][0], 1.181 * float(hit[0][2])
    if hit: return hit[0][0], CLIP[hit[0][1]] * float(v[hit[0][2]])
    w = abs(v["WalkInjury"]); s = 1.417 + (1.181 - 1.417) * w / .5 if w < .5 else 1.181 + (.591 - 1.181) * min(1, (w - .5) / .5)
    return "vanilla", s * 1.04
def case(name, node, run, setup, sec=1):
    global fail
    L.execute('P=setmetatable(newPlayer(),Pm); dc.cut={}; dc.eq={}; dc.ty={}; dc.rh={}; CB.c=10; SandboxVars.TOC={}; said={}; pcallErr=nil'); L.execute(setup); step(int(60 * sec))
    n, s = pick(); ok = n == node and bool(g.P.allowRun) == run and g.pcallErr is None; fail += not ok
    print("%s %-58s %-20s %.2f u/s  correr=%s  resistencia %.3f  %s" % ("OK " if ok else "MAL", name, n, s, bool(g.P.allowRun), g.P.E, list(g.said.values())), g.pcallErr or "")
    return s
v0 = case("sano", "vanilla", True, "")
for sd, nd in (("P.prim=CR", "A_TOC_CrutchWalkL_R"), ("P.sec=CR", "A_TOC_CrutchWalkR_L"), ("P.prim=CB", "A_TOC_CrutchWalkL_R")):      # 3.5.0: ya no la lleva como un arma
    v1 = case("sano con la muleta en la mano, 125 s: " + sd, nd, True, sd, 125); ok = .95 < v1 / v0 < 1.05 and g.P.E == 1 and g.CB.c == 10 and bool(g.P.allowSprint); fail += not ok; print("OK " if ok else "MAL", "igual de rápido, sin gastar: x%.2f" % (v1 / v0))
a = case("fractura grave izq. sin muleta (sale el consejo)", "vanilla", True, "P.v.WalkInjury=-1"); b = case("fractura grave izq. con muleta (mano izq.)", "A_TOC_CrutchWalkL_L", False, "P.v.WalkInjury=-1; P.sec=CR")
print("      ganancia x%.2f" % (b / a))
case("fractura media der. con muleta (0.7)", "A_TOC_CrutchWalkR_R", True, "P.v.WalkInjury=0.7; P.prim=CR"); case("cojera leve 0.4 con muleta: apoyado", "A_TOC_CrutchWalkR_R", True, "P.v.WalkInjury=0.4; P.prim=CR")
case("opción apagada", "vanilla", True, "P.v.WalkInjury=-1; P.prim=CR; SandboxVars.TOC.CrutchHelpsInjuredLeg=false")
case("en coche", "vanilla", True, "P.v.WalkInjury=-1; P.prim=CR; P.veh={}")
c = case("falta la pierna izq. con muleta, 10 s andando", "A_TOC_CrutchWalkL_R", False, 'P.prim=CR; dc.cut["Foot_L"]=true', 10); print("      antes 0.47 u/s -> x%.2f" % (c / .473))
case("falta la pierna der., velocidad 150 %", "A_TOC_CrutchWalkR_R", False, 'P.prim=CR; dc.cut["Foot_R"]=true; SandboxVars.TOC.CrutchSpeed=150')
case("falta la pierna izq. sobrecargado", "A_TOC_CrutchWalkL_R", False, 'P.prim=CR; dc.cut["Foot_L"]=true; P.v.WalkSpeed=0.2')
case("pata de palo izq. + pierna der. rota + muleta", "A_TOC_CrutchWalkR_R", False, 'P.prim=CR; dc.cut["Foot_L"]=true; dc.eq["Bottom_L"]=true; dc.ty["Bottom_L"]="Peg"; P.v.WalkInjury=1')
# 3.4.0: muleta improvisada
h = case("falta la pierna izq. con muleta de ramas, 10 s", "A_TOC_CrutchWalkL_R", False, 'P.prim=CB; dc.cut["Foot_L"]=true', 10)
ok = .80 < h / c < .92; fail += not ok; print("OK " if ok else "MAL", "la de ramas es más lenta: x%.2f" % (h / c))
case("la de ramas aguanta 2 min por punto", "A_TOC_CrutchWalkL_R", False, 'P.prim=CB; dc.cut["Foot_L"]=true', 125); ok = g.CB.c == 9; fail += not ok; print("OK " if ok else "MAL", "estado tras 125 s:", g.CB.c)
case("la de ramas quieto no se gasta", "A_TOC_CrutchWalkL_R", False, 'P.prim=CB; dc.cut["Foot_L"]=true; P.moving=false', 125); ok = g.CB.c == 10; fail += not ok; print("OK " if ok else "MAL", "estado quieto:", g.CB.c)
case("se rompe andando", "vanilla", False, 'P.prim=CB; CB.c=1; dc.cut["Foot_L"]=true', 125); ok = g.P.prim is None and LM.current == "CRAWL" and "IGUI_TOC_CrutchBroke" in list(g.said.values()); fail += not ok; print("OK " if ok else "MAL", "rota: fuera de la mano y a rastras:", LM.current)
case("fractura con la de ramas", "A_TOC_CrutchWalkR_R", False, "P.v.WalkInjury=1; P.prim=CB")
# 3.4.0: rehabilitación de la pierna
PR = 'dc.cut["Foot_L"]=true; dc.eq["Bottom_L"]=true; dc.ty["Bottom_L"]="Mech"; '
for v, node, run, spr in ((0, "A_TOC_LimpDefault_L", False, False), (24, "A_TOC_LimpDefault_L", False, False), (25, "vanilla", True, False), (59, "vanilla", True, False), (60, "vanilla", True, True), (100, "vanilla", True, True)):
    case("pierna mecánica al %d %%" % v, node, run, PR + 'dc.rh["Bottom_L"]=%d' % v); ok = bool(g.P.allowSprint) == spr; fail += not ok
    if not ok: print("MAL esprintar", g.P.allowSprint)
case("0 % con el sistema apagado", "vanilla", True, PR + 'dc.rh["Bottom_L"]=0; SandboxVars.TOC.RehabDays=0')
case("0 % con muleta: apoyado en ella", "A_TOC_CrutchWalkL_R", False, PR + 'dc.rh["Bottom_L"]=0; P.prim=CR')
case("0 % y esa pierna rota: manda la cojera del juego", "vanilla", False, PR + 'dc.rh["Bottom_L"]=0; P.v.WalkInjury=-1')
case("0 % en coche", "vanilla", True, PR + 'dc.rh["Bottom_L"]=0; P.veh={}')
case("100 % con muleta: apoyado del lado de la prótesis", "A_TOC_CrutchWalkL_R", True, PR + 'dc.rh["Bottom_L"]=100; P.prim=CR')
case("0 % con un arma a dos manos", "A_TOC_Limp2handed_L", False, PR + 'dc.rh["Bottom_L"]=0; P.v.Weapon="2handed"')
# soltar la muleta, curarse, margen en el límite, paquetes en multijugador
L.execute('P=setmetatable(newPlayer(),Pm); dc.cut={}; said={}; P.v.WalkInjury=-1; P.prim=CR'); step(); x1 = pick()[0]; L.execute("P.prim=nil"); step(); x2 = pick()[0], bool(g.P.allowRun); L.execute("P.prim=CR"); step(); L.execute("P.v.WalkInjury=-0.5"); step(); x3 = pick()[0]; L.execute("P.v.WalkInjury=-0.4"); step(); x4 = pick()[0], bool(g.P.allowRun), bool(g.P.allowSprint)
ok = x1 == "A_TOC_CrutchWalkL_R" and x2 == ("vanilla", True) and x3 == "A_TOC_CrutchWalkL_R" and x4 == ("A_TOC_CrutchWalkL_R", True, True); fail += not ok; print("OK " if ok else "MAL", "soltar / volver a coger / curarse:", x1, x2, x3, x4)
L.execute('client=true; P=setmetatable(newPlayer(),Pm); P.v.WalkInjury=-1; P.prim=CR'); step(3600); n = g.P.sent; ok = n <= 40; fail += not ok; print("OK " if ok else "MAL", "variables enviadas en 1 min de multijugador:", n, "| compartidas:", len(list(g.synced)))
L.execute('client=false; Reset=P'); LM.Reset(g.P); ok = pick()[0] == "vanilla" and bool(g.P.allowRun); fail += not ok; print("OK " if ok else "MAL", "Reset limpia todo")
print("FALLOS:", fail); sys.exit(fail > 0)
