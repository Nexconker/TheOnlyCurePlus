"""3.3.13: muleta que se APOYA. Hasta aquí el nodo usaba Bob_Walk*Limp*_Bat: el personaje la llevaba cruzada como un bate.
Parte del clip de cojera del juego (piernas, tronco y el otro brazo quedan iguales) y rehace el brazo de la muleta:
  - la contera se planta mientras debería cargar la pierna mala y retrocede a la velocidad de la zancada: no resbala, sea cual sea
    la velocidad del nodo; luego se levanta y adelanta mientras carga la buena;
  - la almohadilla va bajo la axila; la mano, en la empuñadura (cinemática inversa de brazo y antebrazo, codo hacia atrás).
Salida: anims_X/Bob/TOC_Crutch_Walk_<pierna mala>_<mano>.X y TOC_Crutch_Idle_<mano>.X; nodos AnimSets/player/{movement,idle}.
Uso: python make_crutch_anims.py [carpeta media de destino]"""
import os, sys, math
DST = sys.argv[1] if len(sys.argv) > 1 else None; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pose_x as P, build_assets as BA
from make_mirror_anims import decompose
MEDIA = DST or BA.MOD; BOB = os.path.join(P.ANIMS, "Bob")
TIP, PAD = 0.444, 0.185                 # de la empuñadura a la contera y a la almohadilla (modelo Crutch.X)
FLIP = np.diag([1.0, -1.0, -1.0])       # rotate = 180 0 0 de los anclajes Bip01_Prop1/2
PROP = {"R": "Bip01_Prop1", "L": "Bip01_Prop2"}; OUTW = {"R": -1.0, "L": 1.0}
unit = lambda v: v / np.linalg.norm(v)
def frame(x, hint):
    """base ortonormal (filas) con el primer eje x y el segundo lo más cerca posible de hint"""
    x = unit(x); y = unit(hint - x * np.dot(hint, x)); return np.array([x, y, np.cross(x, y)])
def with_rot(R, pos): M = np.eye(4); M[:3, :3] = R; M[3, :3] = pos; return M
def tip_path(ph, bad, stride, plant, z_mid):
    """z (respecto a z_mid) y altura de la contera en la fase ph (0..1). La pierna mala pisa de 0 a 0.5 en todos estos clips."""
    a, n = plant; u = (ph - a) % 1.0; half = stride * n / 2
    if u <= n: return -half + stride * u, 0.0
    s = (u - n) / (1 - n); m = stride * (1 - n)                   # Hermite: sale y llega con la velocidad del suelo
    z = (2*s**3 - 3*s**2 + 1) * half + (s**3 - 2*s**2 + s) * m + (-2*s**3 + 3*s**2) * -half + (s**3 - s**2) * m
    return z, 0.035 * math.sin(math.pi * s) ** 2
def solve(W, clip, hand, tip, fingers, lean, pad=None, up=1.0):
    """cambia en W (mundos) el brazo `hand` y su Prop para sujetar la muleta con la contera en tip (pad: almohadilla fuera de la axila, al golpear)"""
    s = OUTW[hand]; n = lambda b: "Bip01_%s_%s" % (hand, b); par = lambda b: clip["bones"][b]["parent"]
    L = {b: W[b] @ np.linalg.inv(W[par(b)]) for b in W if par(b)}
    S = W[n("UpperArm")][3, :3].copy(); pad = S + np.array([s * lean, -0.055, 0.012]) if pad is None else pad
    d = unit(pad - tip); grip = tip + d * TIP
    fwd = np.array([0, 0, -1.0]) * up + np.array([0, 1.0, 0]) * (1 - up); H = frame(-d + 0.25 * fwd, fwd * (1 if hand == "R" else -1))     # dedos abajo, pulgar delante
    off = HAND_PROP[hand]; wrist = grip - off @ H
    l1 = np.linalg.norm(L[n("Forearm")][3, :3]); l2 = np.linalg.norm(L[n("Hand")][3, :3]); v = wrist - S; dist = np.linalg.norm(v); reach = min(dist, (l1 + l2) * 0.995)
    miss = dist - reach; wrist = S + unit(v) * reach
    a = (l1*l1 - l2*l2 + reach*reach) / (2 * reach); h = math.sqrt(max(0, l1*l1 - a*a)); pole = np.array([s * 0.45, 0.0, 1.0]); v = unit(v); pole = unit(pole - v * np.dot(pole, v)); E = S + v * a + pole * h
    old = lambda b: W[b][:3, :3] / np.linalg.norm(W[b][:3, :3], axis=1, keepdims=True)
    nrm0 = np.cross(W[n("Forearm")][3, :3] - S, W[n("Hand")][3, :3] - W[n("Forearm")][3, :3]); nrm1 = np.cross(E - S, wrist - E)
    for b, p0, p1, q0, q1 in (("UpperArm", S, E, S, W[n("Forearm")][3, :3]), ("Forearm", E, wrist, W[n("Forearm")][3, :3].copy(), W[n("Hand")][3, :3].copy())):
        D = frame(q1 - q0, nrm0).T @ frame(p1 - p0, nrm1); L[n(b)] = None; L["_" + b] = with_rot(old(n(b)) @ D, p0)
    W[n("UpperArm")], W[n("Forearm")], W[n("Hand")] = L["_UpperArm"], L["_Forearm"], with_rot(H, wrist)
    for f in [b for b in clip["bones"] if b.startswith(n("Finger"))]: W[f] = fingers.get(f, L[f]) @ W[par(f)]
    C = frame(d, -fwd); C = np.array([np.cross(C[0], C[1]), C[0], C[1]])                                        # X lateral, Y arriba, Z atrás
    W[PROP[hand]] = with_rot(FLIP @ C, wrist + off @ H); return miss
_idle = P.load_clip(os.path.join(BOB, "Bob_Idle.X")); _Wi = P.worlds_at(_idle, 0, False)
HAND_PROP = {h: (_Wi[PROP[h]] @ np.linalg.inv(_Wi["Bip01_%s_Hand" % h]))[3, :3] for h in "LR"}
def fist():
    c = P.load_clip(os.path.join(BOB, "Bob_WalkHeavyLimpL_Bat.X")); W = P.worlds_at(c, 0, False); out = {}
    for b, i in c["bones"].items():
        if "_Finger" in b: out[b] = W[b] @ np.linalg.inv(W[i["parent"]])
    return out
def num(x, d=5): s = ("%.*f" % (d, x)).rstrip("0"); return "0.0" if s in ("-0.", "0.") else s + ("0" if s.endswith(".") else "")
def build(src, name, hand, bad=None, plant=(0.0, 0.56), z_off=0.0, x_out=0.05, lean=0.02):
    c = P.load_clip(os.path.join(BOB, src + ".X")); ts = sorted({t for k in c["keys"].values() for l in k.values() for t, _ in l}); T = ts[-1] - ts[0]; F = fist()
    mv = c["keys"]["Translation_Data"]["T"]; stride = float(np.linalg.norm(np.array(mv[-1][1]) - np.array(mv[0][1]))) if bad else 0.0
    sh = np.array([P.worlds_at(c, t, False)["Bip01_%s_UpperArm" % hand][3, :3] for t in ts]).mean(0); keys = {b: [] for b in c["bones"]}; prev = {}; worst = 0
    for b in PROP.values(): c["keys"].setdefault(b, {})
    for t in ts:
        W = P.worlds_at(c, t, False); ph = (t - ts[0]) / T
        z, y = tip_path(ph, bad, stride, plant, 0) if bad else (0.0, 0.0)
        tip = np.array([sh[0] + OUTW[hand] * x_out, y, sh[2] + z_off + z]); worst = max(worst, solve(W, c, hand, tip, F, lean))
        for b, i in c["bones"].items():
            sc, q, tr = decompose(W[b] @ np.linalg.inv(W[i["parent"]]) if i["parent"] else W[b]); q = -q if b in prev and np.dot(prev[b], q) < 0 else q; prev[b] = q; keys[b].append((t, sc, q, tr))
    text = open(os.path.join(BOB, src + ".X"), encoding="utf-8", errors="ignore").read(); import re; i = re.search(r"(?m)^AnimTicksPerSecond\s*\{", text).start()
    out = [re.sub(r"\n[ \t]+", "\n", text[:i].replace("\r", "")) + "AnimTicksPerSecond {\n%d;\n}\nAnimationSet %s {\n" % (c["ticks"], name)]
    for b in c["bones"]:
        if b not in c["keys"]: continue
        out.append("Animation {\n{ %s }\n" % b)
        for kn, kt, n, g in (("S", 1, 3, 1), ("R", 0, 4, 2), ("T", 2, 3, 3)):
            ks = keys[b]; same = all(np.abs(np.array(k[g]) - ks[0][g]).max() < 1e-6 for k in ks); ks = [ks[0], ks[-1]] if same else ks
            out.append("AnimationKey %s {\n%d;\n%d;\n%s;\n}\n" % (kn, kt, len(ks), ",\n".join("%d;%d;%s;;" % (round(k[0]), n, ",".join(num(v, 6 if kn == "R" else 5) for v in k[g])) for k in ks)))
        out.append("}\n")
    p = os.path.join(MEDIA, "anims_X", "Bob", name + ".X"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write("".join(out) + "}\n")
    print("%-24s zancada %.3f  brazo corto como mucho %.1f mm  %d KB" % (name, stride, worst * 1750, os.path.getsize(p) // 1024))
VARS = ["TOC_Crutch%d" % i for i in range(1, 8)]
def node(folder, name, clip, conds, speed):
    def cond(n, t, v): return "\t<m_Conditions x_name=\"toc-%s\">\n\t\t<m_Name>%s</m_Name>\n\t\t<m_Type>%s</m_Type>\n\t\t<m_Value>%s</m_Value>\n\t</m_Conditions>\n" % ((n + "-" + v).lower(), n, t, v)
    s = '<?xml version="1.0" encoding="utf-8"?>\n<animNode>\n\t<m_Name>%s</m_Name>\n\t<m_Priority>10</m_Priority>\n\t<m_AnimName>%s</m_AnimName>\n\t<m_Looped>true</m_Looped>\n\t<m_BlendTime>0.30</m_BlendTime>\n\t<m_SpeedScale>%s</m_SpeedScale>\n' % (name, clip, speed)
    s += "".join(cond(v, "BOOL", "true") for v in VARS) + "".join(cond(n, "STRING", v) for n, v in conds)
    if folder == "movement": s += "\t<m_Transitions>\n\t\t<m_Target>Idle</m_Target>\n\t\t<m_blendInTime>0.3</m_blendInTime>\n\t\t<m_blendOutTime>0.3</m_blendOutTime>\n\t</m_Transitions>\n"
    p = os.path.join(MEDIA, "AnimSets", "player", folder, name + ".xml"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(s + "</animNode>\n")
if __name__ == "__main__":
    for h in "LR":
        for bad in "LR":
            # un solo clip para pierna que falta y pierna herida (cojera leve: paso largo); sólo cambia la velocidad, TOC_CrutchSpeed
            n = "TOC_Crutch_Walk_%s_%s" % (bad, h); build("Bob_WalkLightLimp" + bad, n, h, bad, x_out=0.085 if h == bad else 0.05)
            node("movement", "A_TOC_CrutchWalk%s_%s" % (bad, h), n, [("TOC_CrutchSide", bad), ("TOC_CrutchHand", h)], "TOC_CrutchSpeed")
        build("Bob_Idle", "TOC_Crutch_Idle_" + h, h, z_off=-0.05); node("idle", "A_TOC_CrutchIdle_" + h, "TOC_Crutch_Idle_" + h, [("TOC_CrutchHand", h)], "0.48")
