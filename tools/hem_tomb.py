"""bajo (y minima) de pantalones y shorts de malla del juego y de TombBodyCompat. python hem_tomb.py"""
import os, glob, numpy as np, build_assets as BA, pose_x as P
def lo(f): return np.array(P.pzx.read_mesh(P.find_mesh(P.pzx.parse(f)))["verts"], float)[:, 1].min()
R = "D:/SteamLibrary/steamapps/workshop/content/108600/3431734923"; VAN = {os.path.basename(f).lower(): f for f in glob.glob(os.path.join(BA.PZ, "models_X", "**", "*.[xX]"), recursive=True)}
for f in sorted(set(glob.glob(R + "/**/*.[xX]", recursive=True))):
    k = os.path.basename(f).lower()
    if any(w in k for w in ("short", "trouser", "pants")):
        try: print("%-44s tomb %.3f  juego %s" % (k, lo(f), "%.3f" % lo(VAN[k]) if k in VAN else "-"))
        except Exception as e: print(k, "ERR", str(e)[:70])
