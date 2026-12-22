"""3.4.0: rehabilitación con los Lua reales (Rehab, DataController, ServerRelayCommands, RehabProgress, RehabExerciseAction,
BaseTimedActionOverride) sobre la imitación de API de test_prosthesis_mp. Uso: python test_rehab.py [carpeta media/lua]"""
import sys, os, lupa
ARG = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media\lua"
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_prosthesis_mp.py"), encoding="utf-8").read()
ns = {"__name__": "x", "__file__": __file__}; sys.argv = ["x", ARG]; exec(src[:src.index("CASE = r'''")], ns)
L, req0 = ns["world"](False); g = L.globals(); fails = 0
def req(name):
    if g._LOADED[name] is None:
        p = os.path.join(ARG, "client", name + ".lua")
        if os.path.exists(p): g._LOADED[name] = L.execute(open(p, encoding="utf-8").read())
    return req0(name)
g.require = req
L.execute(r'''
HOUR=100; getGameTime=function() return {getWorldAgeHours=function() return HOUR end} end
EV={}; Events=setmetatable({},{__index=function(t,k) local e={Add=function(f) EV[k]=EV[k] or {}; table.insert(EV[k],f) end,Remove=function() end}; rawset(t,k,e); return e end})
fire=function(k,...) for _,f in ipairs(EV[k] or {}) do f(...) end end
xp={}; addXp=function(_,p,n) xp[p]=(xp[p] or 0)+n end; Perks=setmetatable({},{__index=function(_,k) return k end})
ISHealthPanel={setBodyPartActionForPlayer=function() end,getBandageType=function() return "LeftArm" end}; Metabolics={}; CharacterActionActionAnims={}; CharacterActionAnims={Bandage="Bandage"}
for _,n in ipairs({'setActionAnim','setAnimVariable','setOverrideHandModels'}) do ISBaseTimedAction[n]=function(s,a) LAST=n=='setActionAnim' and a or LAST end end
BodyPartType.ToString=function(x) return x end
EN=1; PAIN={}
P=newPlayer("juan"); PLAYER=P
local st={get=function() return EN end,set=function(_,_,v) EN=v end}
rawset(P,"getStats",function() return st end); rawset(P,"isAsleep",function() return ASLEEP end); rawset(P,"isDead",function() return false end); rawset(P,"getPerkLevel",function() return 0 end); rawset(P,"getVehicle",function() return VEH end)
rawset(P,"setMetabolicTarget",function() end); rawset(P,"getCombatSpeed",function() return CS end); rawset(P,"setCombatSpeed",function(_,v) CS=v end); rawset(P,"getPrimaryHandItem",function() return W end); rawset(P,"getSecondaryHandItem",function() return W2 end)
''')
DC, R, ST = req("TOC/Controllers/DataController"), req("TOC/Plus/Rehab"), req("TOC/StaticData")
def check(name, ok, *info):
    global fails; fails += not ok; print("OK " if ok else "MAL", name, *info)
L.execute('DC=require("TOC/Controllers/DataController"); function fresh(t) local d=DC:new("juan"); d.tocData=DC.Migrate(t or {}); d.isDataReady=true; return d end')
near = lambda a, b, e=.02: abs(a - b) <= e
# partidas viejas
d = L.eval('fresh()'); d.setCutLimb(d, "ForeArm_L", True, True, True); d.setCutLimb(d, "Foot_R", True, False, False); L.execute('OLD=...', d.tocData) if False else None
g.D = d; L.execute('for _,p in pairs(D.tocData.prostheses) do p.rehab=nil end; D2=DC:new("juan"); D2.tocData=DC.Migrate(D.tocData); D2.isDataReady=true')
check("partida de antes: brazo curado 100, pie recién cortado 0, lados sanos 0", [g.D2.getRehab(g.D2, x) for x in ("Top_L", "Bottom_R", "Top_R")] == [100, 0, 0])
L.execute('D=fresh(); D:setCutLimb("Hand_L",true,false,false)'); check("amputación nueva: 0", g.D.getRehab(g.D, "Top_L") == 0)
L.execute('D:setRehab("Top_L",80); D:setCutLimb("UpperArm_L",true,false,false)'); check("segunda amputación más arriba: la mitad", g.D.getRehab(g.D, "Top_L") == 40)
L.execute('D:setRehab("Top_L",500)'); a = g.D.getRehab(g.D, "Top_L"); L.execute('D:setRehab("Top_L",-3)'); check("límites 0..100", a == 100 and g.D.getRehab(g.D, "Top_L") == 0)
# ritmo
req("TOC/Plus/RehabProgress")
def world_day(typ, days=None, sessions=False):
    L.execute('ASLEEP=false; VEH=nil; EN=1; HOUR=100; xp={}; SandboxVars.TOC={}; D=fresh(); D:setCutLimb("Foot_L",true,true,true); D:setIsProstEquipped("Bottom_L",true); D:setProstType("Bottom_L",%r)' % typ)
    if days is not None: g.SandboxVars.TOC.RehabDays = days
    h = 0
    while g.D.getRehab(g.D, "Bottom_L") < 100 and h < 24 * 60:
        h += 1; g.HOUR = 100 + h; g.ASLEEP = h % 24 >= 16; g.EN = 1; g.fire("EveryHours")
        if sessions and h % 24 in (1, 7, 13): session()
    return h / 24
A = req("TOC/TimedActions/RehabExerciseAction")
def session(limb="Foot_L", group="Bottom_L"):
    g.act = A.new(A, g.P, limb, group, "Foot_L"); ok = g.act.isValid(g.act)
    if ok: g.act.start(g.act); g.act.update(g.act); g.act.perform(g.act)
    return ok
peg, med = world_day("TOC.Prost_PegLeg_L"), world_day("TOC.Prost_MedicalLeg_L"); ex = world_day("TOC.Prost_PegLeg_L", None, True); d3 = world_day("TOC.Prost_PegLeg_L", 3)
check("sólo con el uso (7 días): pata de palo %.1f, médica %.1f; con 3 sesiones al día %.1f; opción a 3 días %.1f" % (peg, med, ex, d3), 6.5 <= peg <= 7 and med < peg and 3 <= ex <= 4 and 2.5 <= d3 <= 3)
# ejercicio
L.execute('SandboxVars.TOC={}; ASLEEP=false; EN=1; HOUR=500; xp={}; PLAYER=P; D=fresh(); D:setCutLimb("Foot_L",true,true,true)')
n = 0
while session(): n += 1; g.HOUR += 6; g.EN = 1
check("sin prótesis: hasta 30 %", near(g.D.getRehab(g.D, "Bottom_L"), 30) and g.xp.Side_L == 15 * n and g.xp.ProstFamiliarity is None, g.D.getRehab(g.D, "Bottom_L"), n, "sesiones")
why = lambda: (lambda r: r if isinstance(r, tuple) else (r,))(A.Blocked(g.P, "Bottom_L"))[0]
check("pide prótesis", why() == "Tooltip_TOC_Rehab_NeedProst")
L.execute('D:setIsProstEquipped("Bottom_L",true); HOUR=HOUR+6; EN=1'); s1 = session(); e = g.EN; s2 = session(); w = why(); g.HOUR += 6; g.EN = .3; t = why(); g.EN = 1; g.VEH = L.table(); v = why(); g.VEH = None
check("con prótesis: una sesión, descanso de 6 h, cansancio y coche", s1 and not s2 and near(e, .88) and w == "Tooltip_TOC_Rehab_Wait" and t == "Tooltip_TOC_Rehab_Tired" and v == "Tooltip_TOC_Rehab_Vehicle" and g.xp.ProstFamiliarity == 15)
L.execute('D:plus().shockUntil=HOUR+5'); check("en shock no", why() == "Tooltip_TOC_Rehab_Shock")
# penalizaciones
L.execute('D=fresh(); D:setCutLimb("Hand_R",true,true,true); D:setIsProstEquipped("Top_R",true); D:setRehab("Top_R",0)')
check("brazo al 0 %: acciones x1.25, golpe x0.85", near(R.ActionMult(g.D, "Top_R"), 1.25, 1e-6) and near(R.CombatMult(g.D, False), .85, 1e-6))
L.execute('CS=1.2; W={isRanged=function() return false end}; W2=nil'); L.execute('instanceof=function() return true end; fire("OnWeaponSwing",P,W)'); a = g.CS
L.execute('CS=1.2; W.isRanged=function() return true end; fire("OnWeaponSwing",P,W)'); check("velocidad del golpe 1.2 -> %.2f; con arma de fuego %.2f" % (a, g.CS), near(a, 1.02, .001) and g.CS == 1.2)
L.execute('D:setRehab("Top_R",100)'); check("al 100 % nada", R.ActionMult(g.D, "Top_R") == 1 and R.CombatMult(g.D, True) == 1)
L.execute('D:setRehab("Top_R",0); SandboxVars.TOC.RehabDays=0'); check("opción a 0: nada", R.ActionMult(g.D, "Top_R") == 1 and R.CombatMult(g.D, True) == 1 and R.HourlyGain(None) == 0)
g.SandboxVars.TOC.RehabDays = None
check("avisos", [R.Milestone("Bottom_L", 20, 26), R.Milestone("Bottom_L", 59, 61), R.Milestone("Top_L", 49, 51), R.Milestone("Top_L", 99, 100), R.Milestone("Top_L", 20, 26)] == ["IGUI_TOC_Rehab_LegRun", "IGUI_TOC_Rehab_LegSprint", "IGUI_TOC_Rehab_ArmHalf", "IGUI_TOC_Rehab_Done", None])
# servidor
SV = req("TOC/ServerRelayCommands"); L.execute('D=fresh(); D:setCutLimb("Foot_L",true,true,true)'); g.SV = SV
L.execute('''SV.RelayRehab(P,{group="Bottom_L",rehab=43,nextSession=510}); OK1=D:getRehab("Bottom_L")==43 and D:prost("Bottom_L").rehabNext==510
SV.RelayRehab(P,{group="Bottom_L",rehab=1e9}); OK2=D:getRehab("Bottom_L")==100
for _,x in ipairs({{group="Bottom_L",rehab=0/0},{group="Nada",rehab=5},{group="Bottom_L",rehab="x"},{group=3,rehab=5},{}}) do SV.RelayRehab(P,x) end; SV.RelayRehab(P,nil); OK3=D:getRehab("Bottom_L")==100 and D.tocData.prostheses.Nada==nil''')
check("servidor: guarda, limita y descarta paquetes raros", g.OK1 and g.OK2 and g.OK3)
print("FALLOS:", fails); sys.exit(fails > 0)
