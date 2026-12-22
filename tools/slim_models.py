"""3.3.13: baja el peso de los modelos de prótesis (400 MB -> ~100 MB) sin cambio visible.
 1) Triángulos: simplificación con error máximo ABSOLUTO (meshoptimizer; 0.0003 u = 0.5 mm; en el suelo 1 mm). Sólo descarta
    vértices: los que quedan conservan posición, UV, normal y peso exactos, y respeta las costuras del mapa de texturas.
 2) Texto: el .X se escribe sin sangrías ni decimales inútiles (17 micras de precisión).
 3) Animación: la plantilla vanilla trae "Bob_Walk" entera (55 KB) en cada prenda. El juego la descarta en la ropa (usa la del
    personaje: ProcessedAiScene.applyToMesh, skinnedTo), así que se quita.
Se ejecuta DESPUÉS de los generadores (blender_to_x.py, build_assets.py...), que siguen haciendo los modelos completos.
Es idempotente: un modelo ya reducido lleva la marca "TOCSLIM" y se salta.
Uso: python slim_models.py CARPETA_MEDIA [...]      necesita node y meshoptimizer (variable MESHOPT = ruta a index.js)"""
import os, sys, re, json, struct, subprocess, tempfile, shutil
from concurrent.futures import ProcessPoolExecutor
DIRS = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, build_assets as BA, pzx
MESHOPT = os.environ.get("MESHOPT", r"C:\Users\nexco\CODING PARCHEO\SPB2\tools\node\node_modules\meshoptimizer\index.js")
MARK = "// TOCSLIM"
JS = """
import { MeshoptSimplifier as M } from '%s'; import fs from 'fs';
await M.ready; M.useExperimentalFeatures = true;
for (const j of JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))) {
  const b = fs.readFileSync(j.p + '.in'), nv = b.readUInt32LE(0), nf = b.readUInt32LE(4); let o = 8;
  const F = n => { const a = new Float32Array(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + n * 4)); o += n * 4; return a; };
  const pos = F(nv * 3), at = F(nv * 5), idx = new Uint32Array(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + nf * 12));
  const [r] = M.simplifyWithAttributes(idx, pos, 3, at, 5, [j.e * 1.5, j.e * 1.5, j.e * 1.5, j.e * 12, j.e * 12], null, 0, j.e, ['ErrorAbsolute']);
  fs.writeFileSync(j.p + '.out', Buffer.from(r.buffer, r.byteOffset, r.byteLength));
}"""

def num(x, d):
    s = ("%." + str(d) + "f") % x; s = s.rstrip("0"); s = s + "0" if s.endswith(".") else s
    return "0.0" if s in ("-0.0",) else s

def block_span(text, start):
    i = text.index("{", start); depth = 0
    for m in re.compile(r"[{}]").finditer(text, i):
        depth += 1 if m.group(0) == "{" else -1
        if depth == 0: return m.end()

def rewrite(path, faces):
    raw = open(path, encoding="latin-1", newline="").read(); text = raw.replace("\r\n", "\n")
    m = pzx.read_mesh(BA.find_mesh(pzx.parse(path)))
    used = np.unique(faces); remap = {int(o): i for i, o in enumerate(used)}
    F = [(remap[int(a)], remap[int(b)], remap[int(c)]) for a, b, c in faces]
    V, Nn, UV = [m["verts"][i] for i in used], [m["normals"][i] for i in used], [m["uvs"][i] for i in used]
    a = re.search(r"\n[ \t]*Mesh ([^\s{]*) *\{", text[text.index("\nFrame "):]); a0 = text.index("\nFrame ") + a.start() + 1
    end = block_span(text, a0); old = text[a0:end]
    mat = re.search(r"MeshMaterialList[^{]*\{(.*)", old, re.S).group(1); mat = re.search(r"\{\s*([^\s{}]+)\s*\}", mat).group(1)
    tc = re.search(r"MeshTextureCoords *([^\s{]*)", old).group(1)
    def rows(L, s): return ",\n".join(s(x) for x in L) + ";"
    tri = rows(F, lambda f: "3;%d,%d,%d;" % f)
    out = ["Mesh %s {" % a.group(1), "%d;" % len(V), rows(V, lambda v: "%s;%s;%s;" % tuple(num(c, 5) for c in v)), "%d;" % len(F), tri,
           "MeshNormals {", "%d;" % len(V), rows(Nn, lambda v: "%s;%s;%s;" % tuple(num(c, 3) for c in v)), "%d;" % len(F), tri, "}",
           "MeshMaterialList {", "1;", "%d;" % len(F), ",".join(["0"] * len(F)) + ";", "{ %s }" % mat, "}",
           "MeshTextureCoords %s {" % tc, "%d;" % len(V), rows(UV, lambda v: "%s;%s;" % (num(v[0], 5), num(v[1], 5))), "}"]
    skins = []
    for sk in m["skin"]:
        L = [(remap[int(i)], w) for i, w in zip(sk["indices"], sk["weights"]) if int(i) in remap]
        if L: skins.append((sk["bone"], L, sk["offset"]))
    if skins:
        hd = re.search(r"XSkinMeshHeader *\{([^}]*)\}", old).group(1); mv, mf = re.findall(r"\d+", hd)[:2]
        out += ["XSkinMeshHeader {", "%s;" % mv, "%s;" % mf, "%d;" % len(skins), "}"]
        for b, L, off in skins:
            out += ["SkinWeights {", '"%s";' % b, "%d;" % len(L), ",".join(str(i) for i, _ in L) + ";", ",".join(num(w, 4) for _, w in L) + ";", ",".join(num(x, 6) for x in off) + ";;", "}"]
    out.append("}")
    head = text[:a0]; head = head.replace("\n", "\n" + MARK + "\n", 1)
    new = head + "\n".join(out) + text[end:]
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="latin-1", newline="\n") as f: f.write(new)
    chk = pzx.read_mesh(BA.find_mesh(pzx.parse(tmp)))
    assert len(chk["verts"]) == len(V) and len(chk["faces"]) == len(F) and np.abs(np.array(chk["verts"], float) - np.array(V, float)).max() < 2e-5, path
    os.replace(tmp, path)

def strip_rest(path):
    """Quita la animación de la plantilla y las sangrías de lo que no es malla. Idempotente."""
    s = open(path, encoding="latin-1", newline="").read(); t = s.replace("\r\n", "\n"); n = len(s)
    for key in ("\nAnimationSet ", "\nAnimTicksPerSecond "):
        while key in t:
            i = t.index(key); t = t[:i] + t[block_span(t, i):]
    t = re.sub(r"\n[ \t]+", "\n", t); t = re.sub(r"\n{2,}", "\n", t).rstrip() + "\n"
    if t != s: open(path, "w", encoding="latin-1", newline="\n").write(t)
    return n - len(t)

def pack(args):
    paths, work = args; jobs = []
    for i, p in enumerate(paths):
        m = pzx.read_mesh(BA.find_mesh(pzx.parse(p))); v = np.array(m["verts"], "f4"); f = np.array([list(t) for t in m["faces"]], "u4")
        at = np.hstack([np.array(m["normals"], "f4"), np.array(m["uvs"], "f4")]).astype("f4"); q = os.path.join(work, "%d_%d" % (os.getpid(), i))
        open(q + ".in", "wb").write(struct.pack("<II", len(v), len(f)) + v.tobytes() + at.tobytes() + f.tobytes())
        jobs.append(dict(p=q, e=0.0006 if "_Ground" in p else 0.0003))
    jf = os.path.join(work, "jobs%d.json" % os.getpid()); json.dump(jobs, open(jf, "w"))
    subprocess.run(["node", os.path.join(work, "s.mjs"), jf], check=True)
    r = []
    for p, j in zip(paths, jobs):
        f = np.fromfile(j["p"] + ".out", "u4").reshape(-1, 3); n0 = struct.unpack("<II", open(j["p"] + ".in", "rb").read(8))[1]; s0 = os.path.getsize(p)
        rewrite(p, f); r.append((p, n0, len(f), s0, os.path.getsize(p)))
    return r

if __name__ == "__main__":
    work = tempfile.mkdtemp(); open(os.path.join(work, "s.mjs"), "w").write(JS % ("file:///" + MESHOPT.replace("\\", "/").replace(" ", "%20")))
    todo = []
    for d in DIRS:
        p = os.path.join(d, "models_X", "Prosthesis")
        for f in sorted(os.listdir(p)):
            if f.endswith(".X") and MARK not in open(os.path.join(p, f), encoding="latin-1").read(200): todo.append(os.path.join(p, f))
    parts = [todo[i::6] for i in range(6)]; res = []
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(pack, [(x, work) for x in parts if x]): res += r
    shutil.rmtree(work)
    if res: print("%d modelos: %d -> %d triángulos, %.0f -> %.0f MB" % (len(res), sum(r[1] for r in res), sum(r[2] for r in res), sum(r[3] for r in res) / 1048576, sum(r[4] for r in res) / 1048576))
    else: print("triángulos: nada que reducir")
    saved = 0
    for d in DIRS:
        for sub in ("Prosthesis", "Amputation"):
            p = os.path.join(d, "models_X", sub)
            for f in os.listdir(p):
                if f.endswith(".X"): saved += strip_rest(os.path.join(p, f))
    print("animación y sangrías: -%.0f MB" % (saved / 1048576))
