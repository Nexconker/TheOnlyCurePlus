"""calcomania del juego sobre una textura (coordenadas en 256x256, con el atlas entero)"""
import re, numpy as np
from PIL import Image
def decal(SC, T, name):
    s = open(SC.MOD + "/clothing/clothingDecals/%s.xml" % name).read(); g = lambda t: re.search("<%s>(.*?)</" % t, s).group(1); x, y, w, h = (int(g(k)) for k in ("x", "y", "width", "height"))
    d = np.array(Image.open(SC.MOD + "/textures/" + g("texture") + ".png").convert("RGBA").resize((w, h), 1), float) / 255; T = T.copy(); q = T[y:y + h, x:x + w]; a = d[..., 3:]; q[..., :3] = d[..., :3] * a + q[..., :3] * (1 - a); return T
