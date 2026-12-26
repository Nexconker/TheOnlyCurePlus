"""Plano azul de la mesa (tarjeta ONE BASE): dibuja las aristas de los modelos reales y deja plan.json con el sitio de cada pieza."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SR = "out/ws36/scene/"; w, h, cx, cy = 17.6, 8.7, 0, -.78; PX = 190; W, H = int(w * PX), int(h * PX)
def B(s, wt=600): f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s); f.set_variation_by_axes([wt, 100]); return f
def g(n): return [(np.array(m["verts"]) * 10, np.array(m["faces"])) for m in json.load(open(SR + n + ".json"))]                # x, alto, y de la mesa
P = lambda x, y: ((x - cx + w / 2) * PX, (cy + h / 2 - y) * PX)
im = Image.new("RGB", (W, H), (17, 58, 128)); d = ImageDraw.Draw(im, "RGBA"); WH = lambda a: (225, 238, 255, a)
for k in range(0, int(w * 4) + 1): d.line((k * PX / 4, 0, k * PX / 4, H), fill=WH(34 if k % 4 else 70), width=2)
for k in range(0, int(h * 4) + 1): d.line((0, k * PX / 4, W, k * PX / 4), fill=WH(34 if k % 4 else 70), width=2)
d.rectangle((40, 40, W - 40, H - 40), outline=WH(230), width=7)
def dash(a, b, col=WH(235), wd=5, on=26, off=16):
    a, b = np.array(P(*a)), np.array(P(*b)); L = np.linalg.norm(b - a); u = (b - a) / max(L, 1); t = 0
    while t < L: d.line((*(a + u * t), *(a + u * min(L, t + on))), fill=col, width=wd); t += on + off
def draw(n, x, y, rot, s, a=150, wd=3):
    TH = .97 if n == "plan_0" else .8
    c, si = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    for v, f in g(n):
        _, ix = np.unique(np.round(v, 4), axis=0, return_inverse=True); ix = ix.ravel(); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; E = {}
        for k, t in enumerate(f):
            for i in range(3): E.setdefault(tuple(sorted((ix[t[i]], ix[t[(i + 1) % 3]]))), []).append((k, t[i], t[(i + 1) % 3]))
        for q in E.values():
            if len(q) == 2 and fn[q[0][0]] @ fn[q[1][0]] > TH: continue
            A, C = v[q[0][1]][[0, 2]] * s, v[q[0][2]][[0, 2]] * s; d.line((*P(x + A[0] * c - A[1] * si, y + A[0] * si + A[1] * c), *P(x + C[0] * c - C[1] * si, y + C[0] * si + C[1] * c)), fill=WH(a), width=wd)
def text(x, y, t, s=44, a="mm", al=240): d.text(P(x, y), t, font=B(s), fill=WH(al), anchor=a)
LEN = lambda n, k: max(np.ptp(v[:, k]) for v, _ in g(n))
S = 2.65; Y = .95; items = []; x0 = [-5.75, -4.75, -3.5]                                     # casquillo | estructura | muneca, separados
for i in range(3): items.append(["plan_%d" % i, x0[i], Y, 0, S, .55 * S * .45, 0])
hx = 1.9; items.append(["items_headMechHand", hx, Y, 90, S, .5, 1])
dash((-8.3, Y), (5.2, Y))
heads = [("headKnob", "KNOB"), ("headHook", "HOOK"), ("headMedHand", "MEDICAL HAND"), ("headCyberHand", "CYBERNETIC HAND"), ("headBayonet", "BAYONET"), ("headChainsaw", "CHAINSAW")]; YB = -.55
dash((-7.1, YB), (7.1, YB)); dash((0.35, Y), (0.35, YB))
for i, (n, t) in enumerate(heads):
    x = -7.1 + i * 2.84; s = min(2.45 / LEN("items_" + n, 2), 2.35); dash((x, YB), (x, -1.5)); items.append(["items_" + n, x, -2.75, 180 if n in ("headMedHand", "headBayonet") else 0, s, .45 * s + .06, 0]); text(x, -4.42, t, 46)
    r = 1.38; a, b = P(x - r, -2.75 + r), P(x + r, -2.75 - r); d.rectangle((*a, *b), outline=WH(120), width=4)
text(-7.15, 2.95, "SOCKET", 46); text(-4.55, 2.95, "MECHANICAL FRAME", 46); text(-1.4, 2.95, "WRIST", 46); text(hx, 2.95, "MECHANICAL HAND", 46)
draw("plan_0", 5.9, 1.95, 0, 1.1, 210); draw("plan_1", 5.9, 1.95, 0, 1.1, 210); draw("plan_2", 5.9, 1.95, 0, 1.1, 210); draw("items_headMechHand", 7.55, 1.95, 90, 1.1, 210)
a, b = P(4.75, 1.02), P(8.4, .05); d.rectangle((*a, *b), outline=WH(230), width=5); text(6.57, .72, "MODULAR ARM", 58); text(6.57, .3, "TOC+   SHEET 1   RIGHT SIDE", 34)
items += [["plan_wrench", 8.1, -1.05, 8, .9, .16, 0], ["plan_driver", 4.0, .1, -24, .8, .16, 0]]
rng = np.random.default_rng(3); x = np.asarray(im, float); n = np.asarray(Image.fromarray((rng.random((H // 60, W // 60)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float) / 255; x *= (.86 + .24 * n)[..., None]
for f in (.25, .5, .75): c = int(W * f); x[:, c - 3:c] *= 1.22; x[:, c:c + 4] *= .72                      # dobleces
c = H // 2; x[c - 3:c] *= 1.2; x[c:c + 4] *= .74
Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).save("out/ws36/blueprint.png"); json.dump(dict(w=w, h=h, cx=cx, cy=cy, items=items), open("ws_art/plan.json", "w"))
