"""3.4.0: la muleta sigue apoyada al apuntar, al moverse apuntando y al atacar con la otra mano; se levanta un poco al girar; y con la
muleta en la mano derecha, un golpe propio: estocada corta con la contera (de pie) y picada (al que está en el suelo).
Nodos completos en aim / aim-strafe / strafe / melee / ranged / idle, copias de los del juego (herencia resuelta) con el brazo apoyado.
NO usar maskingleft/maskingright (parecía lo natural): con la máscara puesta el motor rechaza el estado "turning"
(ActionStateContainer.tryInsertChildState: ninguno de los dos admite al otro) y no se podría girar en el sitio.
Las capas turning* del juego dan peso 0 a los brazos: el brazo sale del estado base, por eso basta con el de idle.
Los ataques van en una capa sobre aim: el brazo se calcula sobre la pose compuesta (piernas de aim + tronco del golpe).
Uso: python make_crutch_combat.py [carpeta media]"""
import os, sys, re, math
# los procesos hijos vuelven a importar este archivo sin argumentos: el destino les llega por el entorno
if len(sys.argv) > 1: os.environ["TOC_CRUTCH_DST"] = os.path.abspath(sys.argv[1])
DST = os.environ.get("TOC_CRUTCH_DST"); sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
import pose_x as P, make_crutch_anims as C, make_mirror_anims as MM
MEDIA = DST or C.BA.MOD; GAME = os.path.join(os.path.dirname(P.ANIMS), "AnimSets", "player"); TPL = open(os.path.join(C.BOB, "Bob_Idle.X"), encoding="utf-8", errors="ignore").read()
S1 = "Bip01_Spine1"; REP = {"Bip01_L_Clavicle": S1, "Bip01_R_Clavicle": S1, "Bip01_Prop1": "Bip01_R_Hand", "Bip01_Prop2": "Bip01_L_Hand", "Bip01_L_Thigh": "Bip01", "Bip01_R_Thigh": "Bip01"}   # IsoPlayer: addBoneReparent
DEFW = [(S1, .5, True), ("Bip01_Neck", 1, True), ("Bip01_BackPack", 1, True), ("Bip01_Prop1", 1, True), ("Bip01_Prop2", 1, True)]      # AnimNode: pesos si el nodo no trae
def arm(b, h): return b == C.PROP[h] or (b.startswith("Bip01_%s_" % h) and any(k in b for k in ("Clavicle", "UpperArm", "Forearm", "Hand", "Finger")))
def order(c):
    done = []; todo = list(c["bones"])
    while todo:
        b = todo.pop(0); p = REP.get(b) or c["bones"][b]["parent"]
        if p and p in c["bones"] and p not in done: todo.append(b)
        else: done.append(b)
    return done
def bone_weights(c, ws):
    out = {}
    for name, w, desc in ws:
        for b in c["bones"]:
            q = b
            while q and q != name and desc: q = c["bones"][q]["parent"]
            if q == name: out[b] = max(out.get(b, 0), w)
    return out
def compose(c, base, over, ws):
    """mundos de una capa (over, con pesos ws) sobre otra (base), como AnimationPlayer"""
    w = bone_weights(c, ws); W = {}
    for b in order(c):
        if b not in base: W[b] = over[b]; continue                 # huesos auxiliares que sólo trae un clip
        p = REP.get(b) or c["bones"][b]["parent"]; loc = lambda X: X[b] @ np.linalg.inv(X[p]) if p else X[b]; f = w.get(b, 0)
        if f <= .001: L = loc(base)
        elif f >= .999: L = loc(over)
        else:
            (s0, q0, t0), (s1, q1, t1) = MM.decompose(loc(base)), MM.decompose(loc(over)); q1 = -q1 if np.dot(q0, q1) < 0 else q1; q = q0 * (1 - f) + q1 * f; q = q / np.linalg.norm(q)
            L0 = loc(base); L1 = loc(over); L = np.eye(4); U, _, V = np.linalg.svd(L0[:3, :3] * (1 - f) + L1[:3, :3] * f); L[:3, :3] = U @ V; L[3, :3] = L0[3, :3] * (1 - f) + L1[3, :3] * f
        W[b] = L @ W[p] if p else L
    return W
def load(n): return P.load_clip(os.path.join(C.BOB, n + ".X"))
def times(c): return sorted({t for k in c["keys"].values() for l in k.values() for t, _ in l})
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def thin(ks, g, tol):
    """quita las claves que la interpolación lineal ya reproduce (el juego admite canales con menos claves)"""
    keep = [0, len(ks) - 1]; v = np.array([k[g] for k in ks]); t = np.array([k[0] for k in ks], float)
    def rec(a, b):
        if b - a < 2: return
        f = ((t[a+1:b] - t[a]) / (t[b] - t[a]))[:, None]; e = np.abs(v[a] * (1 - f) + v[b] * f - v[a+1:b]).max(1); i = int(e.argmax())
        if e[i] > tol: m = a + 1 + i; keep.append(m); rec(a, m); rec(m, b)
    rec(0, len(ks) - 1); keep = sorted(set(keep))
    if len(keep) == 2 and np.abs(v[0] - v[-1]).max() < tol: keep = [0, len(ks) - 1]
    return [ks[i] for i in keep]
def write(c, src, name, frames):
    """frames: [(t, mundos)]"""
    keys = {b: [] for b in c["bones"]}; prev = {}
    for t, W in frames:
        for b, i in c["bones"].items():
            s, q, tr = MM.decompose(W[b] @ np.linalg.inv(W[i["parent"]]) if i["parent"] else W[b]); q = -q if b in prev and np.dot(prev[b], q) < 0 else q; prev[b] = q; keys[b].append((t, s, q, tr))
    text = open(os.path.join(C.BOB, src + ".X"), encoding="utf-8", errors="ignore").read(); i = re.search(r"(?m)^AnimTicksPerSecond\s*\{", text).start()
    out = [re.sub(r"\n[ \t]+", "\n", text[:i].replace("\r", "")) + "AnimTicksPerSecond {\n%d;\n}\nAnimationSet %s {\n" % (c["ticks"], name)]
    for b in c["bones"]:
        if b not in c["keys"]: continue
        out.append("Animation {\n{ %s }\n" % b)
        for kn, kt, n, g, tol in (("S", 1, 3, 1, 1e-3), ("R", 0, 4, 2, 6e-4), ("T", 2, 3, 3, 2e-4)):
            ks = thin(keys[b], g, tol); out.append("AnimationKey %s {\n%d;\n%d;\n%s;\n}\n" % (kn, kt, len(ks), ",\n".join("%d;%d;%s;;" % (round(k[0]), n, ",".join(C.num(v, 5 if kn == "R" else 4) for v in k[g])) for k in ks)))
        out.append("}\n")
    p = os.path.join(MEDIA, "anims_X", "Bob", name + ".X"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write("".join(out) + "}\n"); return os.path.getsize(p) // 1024
def planted(a):
    """brazo h apoyado en la muleta sobre el clip src; si el clip se desplaza, la contera se planta y se adelanta en esa dirección.
    under = (clip, pesos[, "over"]): el clip se ve como capa encima de ese otro (o debajo, con "over")"""
    src, name, h, lift, under = a; c = load(src); ts = times(c); T = max(ts[-1] - ts[0], 1); F = C.fist(); s = C.OUTW[h]; body = lambda t: P.worlds_at(c, t, False); full = body
    if under: ub = load(under[0]); U = P.worlds_at(ub, times(ub)[0], False); full = (lambda t: compose(ub, body(t), U, under[1])) if len(under) > 2 else (lambda t: compose(c, U, body(t), under[1]))
    sh = np.array([full(t)["Bip01_%s_UpperArm" % h][3, :3] for t in ts]).mean(0); mv = c["keys"].get("Translation_Data", {}).get("T"); mv = np.array(mv[-1][1]) - np.array(mv[0][1]) if mv and (not under or len(under) > 2) else np.zeros(3); L = float(np.linalg.norm(mv)); fr = []; worst = 0; hi = lo = None
    if L > .05:                                            # planta la contera mientras el pie de ese lado está en el aire
        ft = np.array([body(t)["Bip01_%s_Foot" % h][3, 1] for t in ts[:-1]]); k = np.exp(2j * np.pi * np.arange(len(ft)) / len(ft)); ph = (np.angle(((ft - ft.min()) * k).sum()) / (2 * np.pi)) % 1; plant = ((ph - .30) % 1, .60)
    for t in ts:
        W = full(t); z, y = C.tip_path((t - ts[0]) / T, h, L, plant, 0) if L > .05 else (0.0, 0.0)
        d = -mv / L if L > .05 else np.zeros(3); tip = np.array([sh[0] + s * .06, y + lift, sh[2] - .03]) + d * z; worst = max(worst, C.solve(W, c, h, tip, F, .02))
        if under: O = body(t); M = np.linalg.inv(W[S1]) @ O[S1]; O.update({b: W[b] @ M for b in W if arm(b, h)}); fr.append((t, O))
        else: fr.append((t, W))
    kb = write(c, src, name, fr); return "%-36s brazo corto %3.0f mm  %d KB" % (name, worst * 1750, kb)
def aim_arm(W, c, h, grip, d, F, up):
    """mano en grip y muleta hacia d (unitario, de la empuñadura a la contera)"""
    tip = grip + d * C.TIP; n = lambda b: "Bip01_%s_%s" % (h, b); S = W[n("UpperArm")][3, :3]
    pad = grip - d * C.PAD
    # solve() orienta la muleta de la almohadilla (S + desplazamiento) a la contera: se le da el desplazamiento que deja esa recta
    return C.solve(W, c, h, tip, F, 0, pad=pad, up=up)
def bend(W, c, deg):
    """inclina el tronco hacia delante (-Z) desde Bip01_Spine"""
    p = W["Bip01_Spine"][3, :3].copy(); a = math.radians(-deg); R = np.eye(4); R[1:3, 1:3] = [[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]; A = np.eye(4); A[3, :3] = -p; B = np.eye(4); B[3, :3] = p
    def under(b):
        while b:
            if b == "Bip01_Spine": return True
            b = c["bones"][b]["parent"]
        return False
    for b in W:
        if under(b): W[b] = W[b] @ A @ R @ B
#          instante, empuñadura, dirección a la contera, inclinación del tronco
STRIKE = {"Jab":   [(0, None, None, 0), (.20, (-.170, .47, .02), (.10, -.30, -.95), -4), (.36, (-.075, .60, -.27), (.10, .02, -1.0), 14), (.50, (-.080, .59, -.25), (.10, 0, -1.0), 12), (1, None, None, 0)],
          "Floor": [(0, None, None, 0), (.24, (-.120, .72, -.13), (.02, -.93, -.36), -4), (.40, (-.060, .46, -.26), (.08, -.88, -.46), 20), (.54, (-.060, .47, -.26), (.08, -.88, -.46), 19), (1, None, None, 0)]}
def strike(kind):
    c = load("Bob_IdleAim1Hand"); F = C.fist(); W0 = P.worlds_at(c, times(c)[0], False); S0 = W0["Bip01_R_UpperArm"][3, :3]; tip0 = np.array([S0[0] - .06, 0, S0[2] - .03]); pad0 = S0 + np.array([-.02, -.055, .012]); d0 = C.unit(tip0 - pad0); g0 = tip0 - d0 * C.TIP
    K = [(t, np.array(g, float) if g else g0, C.unit(np.array(d, float)) if d else d0, l) for t, g, d, l in STRIKE[kind]]; N = 30; fr = []; worst = 0; front = 0; low = 9
    for i in range(N + 1):
        t = i / N; j = next(j for j in range(len(K) - 1) if t <= K[j+1][0] + 1e-9); a, b = K[j], K[j+1]; f = smooth((t - a[0]) / (b[0] - a[0])); W = P.worlds_at(c, times(c)[0], False); bend(W, c, a[3] * (1 - f) + b[3] * f)
        g = a[1] * (1 - f) + b[1] * f; d = C.unit(a[2] * (1 - f) + b[2] * f); worst = max(worst, aim_arm(W, c, "R", g, d, F, max(0, 1 - 2.5 * abs(d @ d0 - 1)))); fr.append((i * c["ticks"] / N, W)); tip = g + d * C.TIP
        if K[1][0] < t < K[3][0]: front = min(front, tip[2]); 
        low = min(low, tip[1])
    c["ticks"] = c["ticks"]; kb = write(c, "Bob_IdleAim1Hand", "TOC_Crutch_" + kind, fr); return "%-32s brazo corto %3.0f mm  alcance %.2f u  contera mín %+.0f mm  %d KB" % ("TOC_Crutch_" + kind, worst * 1750, -front, low * 1750, kb)
def cond(root, n, t, v, tag=""):
    e = ET.SubElement(root, "m_Conditions", {"x_name": ("toc-%s-%s%s" % (n, v, tag)).lower()})
    for k, x in (("m_Name", n), ("m_Type", t), ("m_Value", v)): ET.SubElement(e, k).text = x
def flat(folder, f, name):
    r = MM.load_node(os.path.join(GAME, folder, f)); r.attrib.pop("x_extends", None); r.find("m_Name").text = name; return r
def weights(r, ws):
    for e in r.findall("m_SubStateBoneWeights"): r.remove(e)
    for b, w, d in ws:
        e = ET.SubElement(r, "m_SubStateBoneWeights"); ET.SubElement(e, "boneName").text = b
        if w != 1: ET.SubElement(e, "weight").text = "%.2f" % w
        if not d: ET.SubElement(e, "includeDescendants").text = "false"
def read_weights(r): return [(e.findtext("boneName"), float(e.findtext("weight", "1")), e.findtext("includeDescendants", "true") == "true") for e in r.findall("m_SubStateBoneWeights")] or DEFW
def save(r, folder, name, vars=True):
    if vars:
        for v in C.VARS: cond(r, v, "BOOL", "true")
    ORDER = ["m_Name", "m_Priority", "m_AnimName"]; ks = list(r); r[:] = sorted(ks, key=lambda e: ORDER.index(e.tag) if e.tag in ORDER else 9)
    ET.indent(r, "\t"); p = os.path.join(MEDIA, "AnimSets", "player", folder, name + ".xml"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(r, encoding="unicode") + "\n")
def rename(r, fn, jobs):
    """cambia los clips del nodo por los nuestros y apunta los que hay que generar"""
    for e in [r.find("m_AnimName")] + [b.find("m_AnimName") for b in r.findall("m_2DBlends")]:
        if e is not None and e.text: e.text = fn(e.text, jobs)
OTHER = {"L": "R", "R": "L"}
WEAPONS = {"L": ("", "1handed", "knife", "handgun"), "R": ("1handed",)}        # lo que lleva en la derecha; en R la propia muleta
def main():
    jobs = {}
    def ours(h, under=None, tag=""):
        def f(src, jobs):
            n = "TOC_Crutch_%s_%s%s" % (h, tag, re.sub(r"^Bob_", "", src)); j = (src, n, h, 0.0, under); assert jobs.get(n, j) == j, "dos nodos piden %s con capas distintas" % n; jobs[n] = j; return n
        return f
    def drop(r, *tags):
        for tag in tags:
            for e in r.findall(tag): r.remove(e)
    for h in "LR":
        # brazo de la muleta: manda el estado strafe (contera plantada y adelantada); el resto, como la capa del juego
        o = OTHER[h]; free = [(S1, .5, False), ("Bip01_Neck", 1, False), ("Bip01_Head", 1, True), ("Bip01_BackPack", 1, True), ("Bip01_%s_Clavicle" % o, 1, True), (C.PROP[o], 1, True)]   # las clavículas cuelgan del cuello: sin descendientes
        for w in WEAPONS[h]:
            g = w == "handgun"; t = {"": "None", "1handed": "1H", "knife": "Knife", "handgun": "Handgun"}[w]
            up = "Bob_IdleAimHandgun" if g else "Bob_IdleAim1Hand"
            for folder, f in (("aim", "aim_handgun.xml" if g else "aim_1handed.xml"), ("aim-strafe", "aim_handgun.xml" if g else "aim_1handed.xml"), ("strafe", "strafeHandgun.xml" if g else "strafeDefault.xml")):
                nm = "A_TOC_Crutch%s%s_%s" % ({"aim": "Aim", "aim-strafe": "AimStrafe", "strafe": "Strafe"}[folder], t, h); r = flat(folder, f, nm); drop(r, "m_Conditions", "m_Transitions"); rename(r, lambda n, jobs: ours(h, (up, free, "over") if folder == "strafe" and "_IdleAim" not in n else None)(n, jobs), jobs)
                cond(r, "Weapon", "STRING", w); cond(r, "Aim", "BOOL", "true"); cond(r, "TOC_CrutchHand", "STRING", h)
                if folder == "aim-strafe": weights(r, free)
                save(r, folder, nm)
        # girar en el sitio: contera a 6 cm del suelo mientras dura el giro
        nm = "A_TOC_CrutchTurn_" + h; n = "TOC_Crutch_%s_Turn" % h; jobs[n] = ("Bob_Idle", n, h, .035, None); r = ET.parse(os.path.join(C.BA.MOD, "AnimSets", "player", "idle", "A_TOC_CrutchIdle_%s.xml" % h)).getroot()
        r.find("m_Name").text = nm; r.find("m_AnimName").text = n; r.find("m_BlendTime").text = "0.12"; cond(r, "isTurning", "BOOL", "true"); save(r, "idle", nm, False)
    # atacar con la derecha y la muleta en la izquierda: nodos del juego con el brazo izquierdo apoyado
    for folder, base, files in (("melee", "Bob_IdleAim1Hand", ["1handed/" + x for x in ("1HDefault.xml", "1HDefaultCrit.xml", "1HMiss.xml", "1HOnFloor.xml", "1HOverhead.xml", "1HOverheadCrit.xml", "1HUppercut.xml", "1HUppercutCrit.xml", "KnifeDefault.xml", "KnifeOnFloor.xml")]),
                                ("ranged", "Bob_IdleAimHandgun", ["handgun/HandgunDefault.xml", "handgun/HandgunEmpty.xml"])):
        for f in files:
            nm = "A_TOC_Crutch_" + os.path.basename(f)[:-4]; r = flat(folder, f, nm); ws = read_weights(r)
            tag = "Empty_" if "Empty" in f else ""
            ang = lambda n: re.sub("(Down|Up)(45|75)$", lambda m: m.group() if m.group() != "Down45" else "Down", "_" + n.rsplit("_", 1)[1]) if folder == "ranged" and n.endswith(("45", "75")) else ""
            rename(r, lambda n, jobs: ours("L", (base + ang(n), ws), tag)(n, jobs), jobs); cond(r, "TOC_CrutchHand", "STRING", "L"); save(r, folder, nm)
    # golpe propio con la muleta en la derecha
    for kind, f, fl in (("Jab", "1HDefault.xml", "false"), ("Floor", "1HOnFloor.xml", "true")):
        nm = "A_TOC_Crutch" + kind; r = flat("melee", "1handed/" + f, nm); drop(r, "m_2DBlends", "m_2DBlendTri", "m_Scalar", "m_Scalar2")
        r.find("m_AnimName").text = "TOC_Crutch_" + kind; cond(r, "TOC_CrutchHand", "STRING", "R")
        for e in r.findall("m_Events"):
            if e.findtext("m_EventName") == "AttackCollisionCheck": e.find("m_TimePc").text = "0.35" if kind == "Jab" else "0.39"
            if e.findtext("m_ParameterValue", "").startswith("ZombieHitReaction=HeadLeft"): e.find("m_ParameterValue").text = "ZombieHitReaction=Uppercut"
        weights(r, [("Bip01_Spine", 1, False), (S1, 1, True), ("Bip01_Neck", 1, True), ("Bip01_BackPack", 1, True), ("Bip01_Prop1", 1, True), ("Bip01_Prop2", 1, True)]); save(r, "melee", nm)
    with ProcessPoolExecutor(10) as ex:
        a = [ex.submit(planted, j) for j in jobs.values()] + [ex.submit(strike, k) for k in STRIKE]
        for x in a: print(x.result())
if __name__ == "__main__": main()
