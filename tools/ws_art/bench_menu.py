"""La ventana del banco (TOC/UI/ProsthesisWorkbench.lua, 3.6.0) con sus medidas, textos EN y logica de dibujo. -> out/ws36/bench_menu.png
Escenario: brazo derecho con armazon + mano mecanicos, pierna mecanica izquierda; seleccionados armazon + mano ciberneticos."""
import os
from PIL import Image, ImageDraw, ImageFont
K = 2; FS, FM, PAD = 17, 22, 10; TH = FS + 4; BTN = max(25, FS + 8); LW, AW, SW = 360, 230, 400; ROW = max(18, FS + 2)
CARD = 6 + FS + 4 + max(34, FS * 2 + 6) + 4 + 5 * ROW + 6; W = PAD * 4 + LW + AW + SW; H = max(560, TH + PAD + FM + 6 + 3 * (CARD + 6) + 2 * (FS + 2) + PAD + BTN + PAD)
fs, fm = (ImageFont.truetype("C:/Windows/Fonts/NotoSans-Regular.ttf", z * K) for z in (13, 17)); IC = "../stage/TheOnlyCurePlus/42/media/ui/TOC/WB_%s.png"
im = Image.new("RGBA", (W * K, H * K), (14, 14, 15, 255)); d = ImageDraw.Draw(im, "RGBA"); c8 = lambda *a: tuple(int(round(v * 255)) for v in a)
def R(x, y, w, h, fill=None, out=None): d.rectangle((x * K, y * K, (x + w) * K - 1, (y + h) * K - 1), fill=fill, outline=out, width=K if out else 0)
def tw(s, f=fs): return d.textlength(s, font=f) / K
def T(x, y, s, col=(230, 230, 230, 255), f=fs, right=False): d.text(((x - (tw(s, f) if right else 0)) * K, y * K), s, font=f, fill=col)
def X(p, x, y, w, h, t=None):
    q = Image.open(p).convert("RGBA"); q.thumbnail((w * K, h * K), Image.LANCZOS) if q.width > w * K else None; q = q.resize((w * K, h * K), Image.LANCZOS) if q.size != (w * K, h * K) and q.width == q.height else q
    if t: r = q.split(); q = Image.merge("RGBA", [r[i].point(lambda v, i=i: int(v * t[i])) for i in range(3)] + [r[3]])
    im.alpha_composite(q, (int(x * K), int(y * K)))
def fit(s, w):
    if tw(s) <= w: return s
    while tw(s + "...") > w: s = s[:-1]
    return s + "..."
G = c8(.4, .4, .4, 1); R(0, 0, W, H, None, G); R(0, 0, W, TH, (38, 38, 40, 255), G); T(W / 2 - tw("Prosthesis Workbench") / 2, 1, "Prosthesis Workbench"); T(6, 1, "x", (200, 200, 200, 255))
by = H - PAD - BTN; bot = by - PAD; lh = (bot - TH - PAD * 3) // 3 - FS - 2; y = TH + PAD
def lst(y, lab, rows, sel):
    T(PAD, y, lab, (255, 255, 255, 255)); y += FS + 2; R(PAD, y, LW, lh, (0, 0, 0, 255), G); rh = FS + 6
    for i, (n, info, sw) in enumerate(rows):
        ry = y + i * rh
        if i == sel: R(PAD, ry, LW, rh, c8(.7, .35, .15, .3))
        R(PAD, ry, LW, rh, None, c8(.4, .4, .4, .25)); T(PAD + LW - 8, ry + 3, info, c8(.7, .7, .7, 1), right=True); x = PAD + 6
        if sw: R(x, ry + 4, rh - 8, rh - 8, sw + (255,), c8(.8, .8, .8, 1)); x += rh - 2
        T(x, ry + 3, fit(n, LW - (x - PAD) - tw(info) - 16), c8(.95, .95, .95, 1))
    return y + lh + PAD
y = lst(y, "Bases", [("* Mechanical Prosthesis Frame", "right  74%", None), ("Cybernetic Prosthesis Frame", "right  100%", None), ("Wooden Prosthesis Base", "left  55%", (92, 118, 56))], 1)
y = lst(y, "Attachments", [("* Mechanical Hand Attachment", "right  88%", None), ("Cybernetic Hand Attachment", "right  100%", None), ("Chainsaw Attachment", "right  81%", None), ("Hook Attachment", "left  60%", None)], 1)
lst(y, "Legs", [("* Mechanical Leg", "left  92%", None), ("Medical Prosthetic Leg", "left  97%", (44, 84, 170))], 0)
ax = PAD * 2 + LW; R(ax, TH + PAD, AW, bot - TH - PAD, (18, 18, 20, 255)); av = Image.open("out/ws36/avatar.png").convert("RGBA"); av = av.crop(av.getbbox()); s = min((AW - 16) * K / av.width, (bot - TH - PAD - 60) * K / av.height); av = av.resize((int(av.width * s), int(av.height * s)), Image.LANCZOS); im.alpha_composite(av, (int(ax * K + (AW * K - av.width) / 2), int((TH + PAD) * K + ((bot - TH - PAD) * K - av.height) / 2)))
sx = ax + AW + PAD; yy = TH + PAD; T(sx, yy, "Stats", (255, 255, 255, 255), fm); yy += FM + 6
def card(x, y, w, title, bi, hi, bn, hn, t, cmp, acc):
    ex = 1 if t.get("st") else 0; h = CARD + ex * (FS + 2); R(x, y, w, h, c8(.10, .10, .12, 1), c8(.85, .55, .25, .8) if acc else c8(.4, .4, .4, .8)); cy = y + 6; T(x + 8, cy, title, c8(1, .75, .45, 1) if acc else c8(.9, .9, .9, 1)); cy += FS + 4
    X(bi, x + 8, cy, 32, 32); T(x + 43, cy + 8, "+", c8(.7, .7, .7, 1)); X(hi, x + 54, cy, 32, 32); tx = x + 94; nw = x + w - 8 - tx; T(tx, cy, fit(bn, nw), c8(.95, .95, .95, 1)); T(tx, cy + FS + 2, fit(hn, nw), c8(.95, .95, .95, 1)); cy += max(34, FS * 2 + 6) + 4
    right = x + w - 8; vw = 46; bw = max(60, min(120, w - 8 - ROW - 4 - tw("Combat speed") - 16 - vw - 18)); OK, NO = (.45, .85, .4), (.9, .35, .3)
    def st(i, l): X(IC % i, x + 8, cy + 1, ROW - 2, ROW - 2, (.8, .8, .82)); T(x + 8 + ROW + 4, cy + 1, l, c8(.85, .85, .85, 1))
    def yn(o): X(IC % ("yes" if o else "no"), right - ROW, cy + 1, ROW - 2, ROW - 2, OK if o else NO)
    def ar(a, b, hi_):
        if b is None or abs(a - b) < 1e-4: return
        g = (a > b) == hi_; X(IC % ("up" if g else "down"), right - vw - bw - 16, cy + 3, ROW - 6, ROW - 6, OK if g else NO)
    def bar(f, c, s): f = max(0, min(1, f)); bx, b_ = right - vw - bw, cy + ROW // 2 - 4; R(bx, b_, bw, 8, c8(.05, .05, .06, .8)); f and R(bx, b_, int(bw * f), 8, c8(*c, .95)); R(bx, b_, bw, 8, None, c8(.45, .45, .45, .6)); T(right, cy + 1, s, c8(.9, .9, .9, 1), right=True)
    C = cmp or {}; st("grip", "Grip"); yn(t["grip"]); cy += ROW; st("twohand", "Two-handed"); yn(t["two"]); cy += ROW
    st("combat", "Combat speed"); ar(t["cm"], C.get("cm"), True); bar((t["cm"] - .5) / .55, (.85, .55, .25), "%d%%" % int(t["cm"] * 100 + .5)); cy += ROW
    st("speed", "Action bonus"); ar(t["tb"], C.get("tb"), True); bar(t["tb"] / 6, (.35, .65, .9), "+%d" % t["tb"]); cy += ROW
    wf = 1 - min(1, t["wp"]); st("wear", "Wear"); ar(t["wp"], C.get("wp"), False); bar(wf, (.9 - .5 * wf, .35 + .5 * wf, .3), "%.2f" % t["wp"]); cy += ROW
    if ex: T(x + 8, cy, "+1 Strength", c8(.45, .9, .45, 1))
    return h
I = "out/ws36/ic_%s.png"; mech = dict(grip=True, two=True, cm=.97 * .98, tb=2, wp=.4); cyb = dict(grip=True, two=True, cm=1., tb=5, wp=.12 * .7, st=1)
yy += card(sx, yy, SW, "Right arm", I % "baseMech", I % "headMechHand", "Mechanical Prosthesis Frame", "Mechanical Hand Attachment", mech, None, False) + 6; T(sx + 2, yy, "Left arm: nothing", c8(.6, .6, .6, 1)); yy += FS + 6
card(sx, yy, SW, "Selected", I % "baseCyber", I % "headCyberHand", "Cybernetic Prosthesis Frame", "Cybernetic Hand Attachment", cyb, mech, True)
bw = max(110, max(int(tw(t)) + 24 for t in ("Fit base / leg", "Mount attachment")))
for i, (t, en) in enumerate((("Fit base / leg", 1), ("Mount attachment", 1), ("Take off", 0), ("Paint", 1), ("Close", 1))): x = PAD + i * (bw + 6); R(x, by, bw, BTN, (0, 0, 0, 255), c8(.7, .7, .7, 1) if en else c8(.3, .3, .3, 1)); T(x + bw / 2 - tw(t) / 2, by + 4, t, (240, 240, 240, 255) if en else (110, 110, 110, 255))
im.convert("RGB").save("out/ws36/bench_menu.png"); print("menu", W, H)
