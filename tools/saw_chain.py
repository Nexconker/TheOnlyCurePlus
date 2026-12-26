"""Cadena de la motosierra en marcha (3.6.0). Los dientes van pegados al antebrazo y llevan una pizca de peso (1 % o menos) en tres huesos de la
mano que falta; el clip TOC_SawChain desplaza esos huesos AMP mm, asi que cada vertice avanza exactamente hasta el sitio del diente siguiente y el
bucle empalma sin salto. Sin el clip (motor parado o estados sin esa capa) la mano del juego solo los mueve un par de milimetros: siguen en la espada."""
import os, sys, numpy as np
AMP = 1250.0                     # mm que se desplaza el hueso; peso = avance del vertice / AMP
PITCH = 12.5                     # mm entre dientes
HZ, SECS = 8, 1                  # pasos de cadena por segundo y duracion del clip
FORE = "Bip01_R_Forearm"
BONES = {"Bip01_R_Finger0": (1, 0, 0), "Bip01_R_Finger1": (-1, 0, 0), "Bip01_R_Hand": (0, 0, 1)}      # (t, f, d): hacia la punta, hacia el codo, hacia la palma
def weights(d):
    """pesos de un vertice que debe avanzar d = (t, f, d) mm"""
    w = [(b, max(0.0, float(np.dot(d, ax))) / AMP) for b, ax in BONES.items()]; w = [(b, x) for b, x in w if x > 1e-5]
    return [(FORE, 1 - sum(x for _, x in w))] + w
def axes():
    """ejes (t, f, d) en el marco del hueso del antebrazo, y su matriz inversa de reposo por hueso"""
    import json, build_assets as BA
    src = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fit.json"), encoding="utf-8"))["bodies"]["Male"]["arms"]["R"]
    off = {b: np.array(BA.load_body("Male")["offsets"][b], float).reshape(4, 4) for b in (FORE, *BONES)}
    return np.array([src["axis"], src["front"], src["down"]], float) @ off[FORE][:3, :3], off
def locals_at(u):
    """matrices locales (respecto a su padre) de la mano y los dedos en la fase u (0..1) del paso"""
    B, off = _AX; W = {}
    for b, ax in BONES.items():
        W[b] = np.linalg.inv(off[b]) @ off[FORE]; W[b][3, :3] += np.array(ax, float) @ B * (AMP / 1000 * u)                # mundo con el antebrazo en el origen
    H = "Bip01_R_Hand"; return {b: W[b] if b == H else W[b] @ np.linalg.inv(W[H]) for b in BONES}
_AX = axes()
def write(media):
    import re, pose_x as P
    from make_mirror_anims import decompose
    from make_crutch_anims import num
    c = P.load_clip(os.path.join(P.ANIMS, "Bob", "Bob_Idle.X")); tk = 4800; step = tk // HZ; K = []; prev = {}
    for k in range(HZ * SECS): K += [(k * step, 0.0), ((k + 1) * step - 1, 1.0)]
    K[-1] = (tk * SECS, 1.0); text = open(os.path.join(P.ANIMS, "Bob", "Bob_Idle.X"), encoding="utf-8", errors="ignore").read(); i = re.search(r"(?m)^AnimTicksPerSecond\s*\{", text).start()
    out = [re.sub(r"\n[ \t]+", "\n", text[:i].replace("\r", "")) + "AnimTicksPerSecond {\n%d;\n}\nAnimationSet TOC_SawChain {\n" % tk]
    for b in c["bones"]:
        if b not in c["keys"]: continue
        rows = []
        for t, u in K:
            L = locals_at(u)[b] if b in BONES else P.local_at(c, b, 0, False); s, q, tr = decompose(L); q = -q if b in prev and np.dot(prev[b], q) < 0 else q; prev[b] = q; rows.append((t, s, q, tr))
        out.append("Animation {\n{ %s }\n" % b)
        for kn, kt, n, g in (("S", 1, 3, 1), ("R", 0, 4, 2), ("T", 2, 3, 3)):
            ks = rows if b in BONES and kn == "T" else [rows[0], rows[-1]]; out.append("AnimationKey %s {\n%d;\n%d;\n%s;\n}\n" % (kn, kt, len(ks), ",\n".join("%d;%d;%s;;" % (r[0], n, ",".join(num(v, 6 if kn == "R" else 5) for v in r[g])) for r in ks)))
        out.append("}\n")
    p = os.path.join(media, "anims_X", "Bob", "TOC_SawChain.X"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write("".join(out) + "}\n"); print("TOC_SawChain.X", os.path.getsize(p) // 1024, "KB")
def apply(W, clip, sec):
    """lo que hace el juego: la capa con mascara pone los locales de mano y dedos del clip sobre la animacion del cuerpo"""
    import pose_x as P
    W = dict(W); t = (sec % SECS) * clip["ticks"]
    for b in ("Bip01_R_Hand", "Bip01_R_Finger0", "Bip01_R_Finger1"): W[b] = P.local_at(clip, b, t, False) @ W[clip["bones"][b]["parent"]]
    return W
if __name__ == "__main__": write(sys.argv[1])
