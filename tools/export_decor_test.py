"""3.5.0: personajes con stickers y firmas, componiendo la textura como el juego (TextureCombiner: base ampliada al mayor
de los dos tamaños + calcomanía en su rectángulo de 256x256). python export_decor_test.py ; blender -b -P blender_render.py -- out/scene_decor out/renders_decor 700"""
import os, sys, json
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, "export_workshop33.py"), encoding="utf-8").read().split("# ---- héroe")[0], "ws33", "exec"))
from PIL import Image
P.OUT = os.path.join(HERE, "out", "scene_decor"); TMP = os.path.join(P.OUT, "tex"); os.makedirs(TMP, exist_ok=True)
DEC = [None]; _pt = ptex
def ptex(key, paint=None):
    b = _pt(key, paint); x = os.path.join(MOD, "clothing", "clothingDecals", "TOCD_%s_%s.xml" % (TEX[key], DEC[0]))
    if not DEC[0] or key in ("MechHand", "MedHand", "CyberHand", "Hook", "Knob"): return b
    r = ET.parse(x).getroot(); g = lambda t: int(r.findtext(t)); base = Image.open(b).convert("RGBA"); d = Image.open(os.path.join(MOD, "textures", r.findtext("texture") + ".png")).convert("RGBA")
    w, h = max(base.width, d.width), max(base.height, d.height); base = base.resize((w, h), Image.BILINEAR); q = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    q.paste(d.resize((round(g("width") * w / 256), round(g("height") * h / 256)), Image.BILINEAR), (round(g("x") * w / 256), round(g("y") * h / 256)))
    out = os.path.join(TMP, "%s_%s_%s.png" % (TEX[key], paint, DEC[0])); Image.alpha_composite(base, q).save(out); return out
jobs = {}
def view(n, sex, dec, arm=None, leg=None, paint=None):
    DEC[0] = dec; F = sex == "Female"; pr = arm or leg; b = "Bip01_%s_%s" % (pr[0], ({"": "Forearm", "Wrist": "Forearm", "Upper": "UpperArm"} if arm else {"": "Calf", "Ankle": "Calf", "Thigh": "Thigh"})[pr[1]])
    f = REST[b][3, :3]
    scene(n, person(REST, sex, arm=arm, leg=leg, paint=paint, hair=("Bob", (34, 26, 22)) if F else ("Short", (40, 30, 24))), n, az=(270 if pr[0] == "R" else 90) + (-42 if pr[0] == "R" else 42), focus=bl(f, -.35 if leg else -.4), zoom=3.2, elev=6)
A = [("Wood", "Knob"), ("Scrap", "Hook"), ("Mech", "MechHand"), ("Med", "MedHand"), ("Cyber", "CyberHand")]
D = ["Smiley_s", "Skull", "Heart_s", "Star", "Lightning_s", "Paw", "Flower_s", "Biohazard", "Bandage_s", "EightBall"]
LV = ["", "Wrist", "Upper"]; i = 0
for b, h in A:
    for s in "LR":
        view("d_%s_%s" % (b, s), "Male" if i % 2 else "Female", s + "_" + D[i % 10], arm=(s, LV[i % 3], b, h), paint=[None, "red", "white"][i % 3]); i += 1
for t in ("pegLeg", "mechLeg", "medicalLeg", "cyberLeg"):
    for s in "LR":
        view("d_%s_%s" % (t, s), "Male" if i % 2 else "Female", s + "_" + D[i % 10], leg=(s, ["", "Ankle", "Thigh"][i % 3], t), paint=[None, "white"][i % 2]); i += 1
json.dump(jobs, open(os.path.join(P.OUT, "tomb_jobs.json"), "w"), indent=0); print(len(jobs), "vistas")
