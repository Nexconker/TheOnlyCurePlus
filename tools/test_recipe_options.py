"""3.6.0: sandbox options that remove the cybernetic / chainsaw recipes. python test_recipe_options.py [media]"""
import sys, re, json, glob, os
from lupa.lua51 import LuaRuntime
M = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\nexco\Zomboid\mods\TheOnlyCurePlus\42\media"
rd = lambda p: open(os.path.join(M, p), encoding="utf-8-sig").read(); bad = 0
def ck(n, got, want):
    global bad; ok = got == want; bad += not ok; print("OK  " if ok else "FAIL", n, "" if ok else (got, want))
L = LuaRuntime(); L.execute(rd("lua/shared/TOC/Plus/RecipeOptions.lua")); R = L.globals().TOC_RecipeOptions
for sb, cy, ch in (("nil", 1, 1), ("{}", 1, 1), ("{TOC={}}", 1, 1), ("{TOC={CyberProstheses=false}}", 0, 1), ("{TOC={ChainsawProsthesis=false}}", 1, 0), ("{TOC={CyberProstheses=true,ChainsawProsthesis=true}}", 1, 1)):
    L.execute("SandboxVars = " + sb); ck(sb, (R.Cyber("item", "player"), R.Chainsaw()), (bool(cy), bool(ch)))
s = rd("scripts/TOC_recipes.txt")
for name, body in re.findall(r"craftRecipe (\w+)\s*\{(.*?)\n\t\}", s, re.S):
    out = body[body.index("outputs"):]; f = "Cyber" if "Cyber" in out else "Chainsaw" if "Chainsaw" in out else None
    # as the game does: OnTest walks the dots (getFunctionObject), OnAddToMenu is a rawget of the whole name (callLuaBool)
    t = re.search(r"OnTest = ([\w.]+),", body); m = re.search(r"OnAddToMenu = ([\w.]+),", body); res = []
    for sb in ("{TOC={}}", "{TOC={%s=false}}" % {"Cyber": "CyberProstheses", "Chainsaw": "ChainsawProsthesis"}.get(f, "x")):
        L.execute("SandboxVars = " + sb)
        res.append((L.eval(t[1])("item", "player") if f else None, L.eval("function(n) return rawget(_G, n) end")(m[1])({}) if f else None))
    ck(name, res, [(True, True), (False, False)] if f else [(None, None)] * 2)
    if not f: ck(name + " untouched", bool(m), False)
loot = rd("lua/server/TOC/Distributions.lua"); ck("not in loot", bool(re.search("Cyber|Chainsaw", loot)), False)
opts = set(re.findall(r"option TOC\.(\w+)", rd("sandbox-options.txt"))); ck("options", {"CyberProstheses", "ChainsawProsthesis"} <= opts, True)
for p in glob.glob(os.path.join(M, "lua/shared/Translate/*/Sandbox.json")):
    j = json.load(open(p, encoding="utf-8-sig")); ck(p.split(os.sep)[-2] + " translated", [o for o in opts if "Sandbox_TOC_" + o not in j or "%s" % o in ("CyberProstheses", "ChainsawProsthesis") and "Sandbox_TOC_%s_tooltip" % o not in j], [])
print("failures:", bad); sys.exit(bad > 0)
