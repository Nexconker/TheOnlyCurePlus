"""solo los 4 iconos de piernas. TOC_MEDIA=... python leg_icons.py"""
import os, render_icons as R
from PIL import Image
o = Image.new("RGBA", (4 * 200, 200), (60, 60, 60, 255)); D = os.path.join(os.environ["TOC_MEDIA"], "textures"); k = 0
for it in R.ITEMS:
    n, p, t, r, fill, br, th = it[:7]
    if n not in ("PegLeg", "MechLeg", "MedicalLeg", "CyberLeg"): continue
    old = Image.open(os.path.join(D, "Item_%s.png" % n)).convert("RGBA"); ic = R.to_icon(R.render(*R.load_x(p), t, R.rot(*r), fill=fill, bright=min(br, 1.25)), thicken=1); assert ic.size == old.size, (ic.size, old.size)
    for j, q in enumerate((old, ic)): q = q.resize((96, 96), 0); o.paste(q, (k * 200 + j * 100, 50), q)
    ic.save(os.path.join(D, "Item_%s.png" % n)); k += 1
o.save("out/lp/leg_icons.png")
