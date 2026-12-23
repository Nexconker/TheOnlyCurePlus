"""tomb_only de export_fit.py, importable sin ejecutar la exportación."""
import os
import numpy as np
import build_assets as BA
from tomb_common import tomb_main_faces

def tomb_only(vb):
    """El cuerpo de Tomb como dict de cuerpo (mismo esqueleto y pose de reposo que el vanilla, comprobado en tomb_export),
    sin su membrana transparente. Sus caras llevan una UV opaca de la textura vanilla para que face_is_hidden no las descarte."""
    import json as _json
    here = os.path.dirname(os.path.abspath(__file__))
    T = _json.load(open(os.path.join(here, "out", "tomb", vb["sex"] + ".json")))["meshes"][0]
    tv = np.load(os.path.join(here, "out", "tomb", vb["sex"] + "_verts_pz.npy"))
    alpha = BA.hidden_alpha(vb["sex"])
    ys, xs = np.nonzero(alpha >= 250); opaque_uv = (xs[len(xs) // 2] / 255.0, ys[len(ys) // 2] / 255.0)
    return {"verts": tv, "faces": [tuple(int(i) for i in T["tris"][k]) for k in tomb_main_faces(T["tris"], len(tv))],
            "uvs": np.tile(opaque_uv, (len(tv), 1)), "weights": [dict(w) for w in T["weights"]], "offsets": vb["offsets"], "sex": vb["sex"]}

