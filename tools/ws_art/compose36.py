"""Rotula las tarjetas del Workshop 3.6. python ws_art/compose36.py [nombre...] -> out/ws36/final/NN_nombre.jpg (1920x1080)"""
import sys, os, numpy as np; sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S, D = "out/ws36", "out/ws36/final"; os.makedirs(D, exist_ok=True); W, H = 1920, 1080
CREAM, RED = (244, 232, 208, 255), (255, 46, 30, 255)
def F(s): return ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(s))
def B(s, w=600):
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", int(s)); f.set_variation_by_axes([w, 100]); return f
def track(d, x, y, t, f, fill, tr=0, anchor="l"):
    w = sum(f.getlength(c) + tr for c in t) - tr; x -= {"l": 0, "m": w / 2, "r": w}[anchor]
    for c in t: d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + tr
    return w
def plus(d, cx, cy, s, fill=RED): t = s * .3; d.rectangle((cx - s / 2, cy - t / 2, cx + s / 2, cy + t / 2), fill=fill); d.rectangle((cx - t / 2, cy - s / 2, cx + t / 2, cy + s / 2), fill=fill)
def grade(im):
    x = np.asarray(im.convert("RGB"), float) / 255; U = im.width / 1000
    bl = lambda a, s: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s * U)), float) / 255
    x = np.clip(x, 0, 1) ** 1.05; hi = np.clip(x - .62, 0, 1) * 1.6; return 1 - (1 - x) * (1 - .45 * bl(hi, 14)) * (1 - .25 * bl(hi, 45))
# nombre: (orden, titulo [(texto, rojo?)...] por lineas, subtitulo, datos, color de acento, sombreado: L izquierda, T arriba)
C = dict(
 hero=(1, [["THE ONLY CURE", "+"]], "AMPUTATE  ·  OPERATE  ·  REBUILD", ["Staged field surgery with real risk", "Modular prostheses, from wood to cybernetic", "Build 42  ·  Singleplayer and multiplayer"], (255, 128, 98), "L"),
 arms=(2, [["ARM PROSTHESES"]], "FIVE TIERS  ·  HAND, FOREARM OR WHOLE ARM", [], (255, 150, 120), "T"),
 mod=(3, [["ONE BASE, SEVEN ATTACHMENTS"]], "SWAP THEM WITHOUT TAKING THE BASE OFF", [], (170, 240, 160), "T"),
 legs=(4, [["LEG PROSTHESES"]], "FOUR TIERS  ·  FOOT, CALF OR THIGH", [], (130, 240, 245), "T"),
 wear=(5, [["WEAR WHAT YOU WANT"]], "BOOTS, TROUSERS AND CLOTHING MODS, OVER YOUR PROSTHESIS", [], (255, 214, 130), "T"),
 paint=(6, [["MAKE IT YOURS"]], "STICKERS  ·  PAINT  ·  SIGNATURES", [], (214, 178, 255), "L"),
 bench=(7, [["PROSTHESIS WORKBENCH"]], "FIT, COMBINE AND PAINT  ·  COMPARE THE STATS FIRST", [], (255, 196, 120), "T"),
 cyber=(8, [["CYBERNETIC TIER"]], "THE BEST THE APOCALYPSE CAN BUILD", [], (120, 226, 255), "L"),
 saw=(9, [["GROOVY."]], "THE CHAINSAW ARM", [], (150, 205, 255), "L"),
 merle=(10, [["MERLE'S ARM."]], "THE BAYONET ARM", [], (255, 208, 128), "L"),
 surgery=(11, [["FIELD"], ["SURGERY"]], "ONE BITE  ·  ONE CHANCE", ["Prep, incise, saw, stitch and bandage", "Screams, fainting, sepsis and recovery", "A cure window that closes fast"], (255, 150, 96), "L"),
 noise=(12, [["SURGERY"], ["IS LOUD"]], "EVERY SCREAM CARRIES", [], (255, 150, 130), "L"),
 crawl=(13, [["NO LEGS?"], ["THEN CRAWL."]], "ZOMBIES WILL STILL FIND YOU DOWN THERE", ["No running, no sprinting", "One leg left: grab a crutch", "A prosthesis puts you back on your feet"], (255, 140, 110), "L"),
 snow=(14, [["ONE STEP"], ["AT A TIME"]], "CRUTCHES AND REHABILITATION", [], (255, 196, 150), "L"),
 items=(15, [["TOOLS OF THE TRADE"]], "EVERY PIECE HAS ITS OWN 3D MODEL", [], (255, 206, 150), "T"),
 eat=(16, [["WASTE NOT."]], "COOK SEVERED LIMBS AND EAT THEM", [], (255, 168, 96), "L"),
 traits=(17, [["START"], ["WITH LESS"]], "TEN AMPUTEE TRAITS FOR NEW CHARACTERS", [], (150, 240, 190), "L"),
 rules=(18, [["YOUR RULES"]], "35 SANDBOX OPTIONS  ·  11 LANGUAGES", [], (178, 186, 255), "L"),
 tomb=(19, [["TOMB'S BODY"], ["SUPPORTED"]], "OPTIONAL ADD-ON INCLUDED", ["Stumps shaped to Tomb's Player Body", "Every prosthesis refitted", "Tomb's Player Body is made by Tomb"], (255, 170, 170), "L"))
# pieza en un solo bloque: imagen, nombre y datos resumidos debajo. (nombre, alto de la imagen, columnas, datos)
INS = dict(snow=("FROM A CRUTCH TO YOUR NEW LIMB", 340, 2, ["Walk and fight on a crutch", "Craft one from a branch", "New limb: 7 days to adapt", "Exercise to go faster", "Run at 25% trained", "Sprint at 60% trained"]), eat=("HUMAN MEAT", 340, 2, ["Infected, raw: 80% risk", "Infected, cooked: 5%", "Hard on the mind at first", "Fine after 8 portions", "580 calories in a thigh", "For stews and burgers"]), saw=("CHAINSAW ON A MECHANICAL FRAME", 420, 3, ["Runs on petrol", "Cuts off limbs", "Very loud"]), merle=("BAYONET ON A SCRAP FRAME", 420, 3, ["Scrap and tape", "Stabs like a knife", "Left hand free"]),
           cyber=("CYBERNETIC FRAME, HAND AND LEG", 350, 2, ["+1 Strength", "Action bonus +5", "Full combat speed", "Half the wear of medical", "Leg runs 10% faster", "Two-handed weapons"]))
NX = (1236, 512); ZX = []
LAB = dict(arms=(1008, [(.115, "WOOD"), (.308, "SCRAP"), (.5, "MECHANICAL"), (.69, "MEDICAL"), (.885, "CYBERNETIC")]), wear=(1012, [(.125, "FOOT SHOWING"), (.375, "BOOTS ON"), (.625, "LONG TROUSERS"), (.87, "TRAINERS")]), legs=(1012, [(.105, "PEG LEG"), (.295, "MECHANICAL"), (.52, "MEDICAL"), (.80, "CYBERNETIC")]))
for n in sys.argv[1:] or C:
    o, T, sub, facts, acc, mode = C[n]; im = Image.open("%s/%s.png" % (S, n)); im = im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im; x = grade(im); yy, xx = np.mgrid[0:H, 0:W] / H
    if mode == "L": sh = .62 * np.clip((.85 - xx) / .85, 0, 1) ** .8
    else: sh = .78 * np.clip((.36 - yy) / .36, 0, 1) ** .75
    if n in LAB: sh = np.maximum(sh, .75 * np.clip((yy - .84) / .16, 0, 1) ** .8)
    x = x * (1 - sh[..., None]); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); a = acc + (255,)
    size = {1: 150, 2: 150}[len(T)] if mode == "L" else 118; y = 64 if mode == "T" else (300 if n == "hero" else 96)
    if n == "hero": size = 146
    for l in T:
        f = F(size); bb = f.getbbox(l[0]); d.text((84 - bb[0], y - bb[1]), l[0], font=f, fill=CREAM); hh = bb[3] - bb[1]
        if len(l) > 1: plus(d, 84 + f.getlength(l[0]) + 78, y + hh / 2, hh * .84)
        y += hh + 24
    y += 6; track(d, 86, y, sub, B(33 if mode == "L" else 30, 700), a, 5); y += 74
    for t in facts: plus(d, 98, y + 19, 21); d.text((128, y), t, font=B(33, 500), fill=(236, 230, 220, 255)); y += 54
    if n in LAB:
        for u, t in LAB[n][1]: track(d, u * W, LAB[n][0], t, B(30, 700), CREAM, 4, "m")
    if n in INS:
        tt, h_, nc, dat = INS[n]; w_ = 780; x0, y0 = 86, y + 4; nr = -(-len(dat) // nc); ht = y0 + h_ + 52 + nr * 46 + 20
        q = grade(Image.open("%s/ins_%s.png" % (S, n)).convert("RGB").resize((w_, w_ * 9 // 16), Image.LANCZOS)); q = q[(q.shape[0] - h_) // 2:][:h_]; L.paste(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)), (x0, y0)); d = ImageDraw.Draw(L)
        d.rectangle((x0, y0 + h_, x0 + w_ - 1, ht), fill=(9, 9, 11, 255)); d.rectangle((x0, y0 + h_, x0 + w_ - 1, y0 + h_ + 2), fill=a); track(d, x0 + 26, y0 + h_ + 16, tt, B(25, 700), a, 3)
        fw = [B(27, 500).getlength(t) + 30 for t in dat]; cx_ = [x0 + 26]
        for c in range(nc - 1): cx_.append(cx_[-1] + max(fw[c::nc]) + ((w_ - 52 - sum(max(fw[k::nc]) for k in range(nc))) / (nc - 1) if nc > 2 else 70))
        for k_, t in enumerate(dat): X_, Y_ = cx_[k_ % nc], y0 + h_ + 60 + k_ // nc * 46; plus(d, X_ + 9, Y_ + 16, 18); d.text((X_ + 30, Y_), t, font=B(27, 500), fill=(236, 230, 220, 255))
        d.rectangle((x0 - 3, y0 - 3, x0 + w_ + 2, ht + 3), outline=a, width=4)
    if n == "bench":
        q = Image.open("out/ws36/bench_menu.png"); w_ = 1060; q = q.resize((w_, q.height * w_ // q.width), Image.LANCZOS); L.paste(q, (84, 276)); d = ImageDraw.Draw(L)
    if n == "noise":
        for r_, t in (((235, 235, 245), "3 tiles: a groan, heavily sedated"), ((255, 205, 60), "5 tiles: the saw itself"), ((255, 130, 40), "10 tiles: with painkillers"), ((255, 46, 30), "25 tiles: with nothing")): d.ellipse((86, y + 7, 112, y + 33), outline=r_ + (255,), width=6); d.text((132, y), t, font=B(33, 500), fill=(236, 230, 220, 255)); y += 54
    if n == "traits":
        TR = "../stage/TheOnlyCurePlus/42/media/ui/Traits/trait_Amputee_%s.png"; x0, y0, w_ = 86, y + 2, 780; rows = [("Hand", "Hand", 8, 10), ("ForeArm", "Forearm", 10, 12), ("UpperArm", "Whole arm", 20, 22), ("Foot", "Foot", 10, 10), ("LowerLeg", "Lower leg", 14, 14)]; ht = y0 + 58 + 5 * 60 + 136
        d.rectangle((x0, y0, x0 + w_ - 1, ht), fill=(9, 9, 11, 238)); track(d, x0 + 26, y0 + 16, "TRAIT", B(25, 700), a, 3); track(d, x0 + 520, y0 + 16, "LEFT", B(25, 700), a, 3, "m"); track(d, x0 + 680, y0 + 16, "RIGHT", B(25, 700), a, 3, "m"); Y_ = y0 + 58
        for i, (ic, t, l_, r_) in enumerate(rows):
            if i % 2 == 0: d.rectangle((x0, Y_, x0 + w_ - 1, Y_ + 59), fill=(26, 32, 30, 238))
            q = Image.open(TR % ic).convert("RGBA"); q = q.crop(q.getbbox()); z = min(52 / q.width, 52 / q.height); q = q.resize((round(q.width * z), round(q.height * z)), Image.NEAREST); L.alpha_composite(q, (int(x0 + 56 - q.width / 2), int(Y_ + 30 - q.height / 2))); d.text((x0 + 106, Y_ + 30), t, font=B(32, 550), fill=(236, 230, 220, 255), anchor="lm")
            for cx, v_ in ((x0 + 520, l_), (x0 + 680, r_)): d.text((cx, Y_ + 30), "+%d" % v_, font=B(35, 700), fill=(120, 235, 130, 255), anchor="mm")
            Y_ += 60
        d.rectangle((x0, Y_, x0 + w_ - 1, Y_ + 2), fill=a); Y_ += 11
        for t in ("Points to spend on other traits", "The stump has already healed", "Lost a leg? Crutches tire you half as much"): plus(d, x0 + 35, Y_ + 16, 18); d.text((x0 + 56, Y_), t, font=B(27, 500), fill=(236, 230, 220, 255)); Y_ += 39
        d.rectangle((x0 - 3, y0 - 3, x0 + w_ + 2, ht + 3), outline=a, width=4)
    if n == "rules":
        for t in ("Switch off what you don't like", "Tune times, risks and speeds", "A setup for every server"): plus(d, 98, y + 19, 21); d.text((128, y), t, font=B(33, 500), fill=(236, 230, 220, 255)); y += 54
        x0, y0, w_ = 86, y + 22, 740; LG = ["English", "Español", "Français", "Deutsch", "Italiano", "Polski", "Português (BR)", "Русский", "Українська", "Türkçe", "한국어"]; ht = y0 + 62 + 4 * 72 + 14
        d.rectangle((x0, y0, x0 + w_ - 1, ht), fill=(9, 9, 11, 238)); track(d, x0 + 26, y0 + 18, "PLAY IN YOUR LANGUAGE", B(25, 700), a, 3)
        for i, t in enumerate(LG):
            cx, cy = x0 + 22 + i % 3 * 234, y0 + 62 + i // 3 * 72; d.rounded_rectangle((cx, cy, cx + 224, cy + 58), 10, fill=(34, 37, 56, 255), outline=a[:3] + (150,), width=2); f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 27) if i == 10 else B(28, 550); d.text((cx + 112, cy + 29), t, font=f, fill=(240, 236, 226, 255), anchor="mm")
        d.rectangle((x0 - 3, y0 - 3, x0 + w_ + 2, ht + 3), outline=a, width=4)
    if n == "paint":
        import make_decor_decals as DD
        x0, y0, w_, h_ = 86, y + 4, 790, 352; ht = y0 + h_ + 258; q = grade(Image.open(S + "/ins_paint.png").convert("RGB").resize((w_, w_ * 9 // 16), Image.LANCZOS)); q = q[(q.shape[0] - h_) // 2:][:h_]; L.paste(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)), (x0, y0)); d = ImageDraw.Draw(L)
        d.rectangle((x0, y0 + h_, x0 + w_ - 1, ht), fill=(9, 9, 11, 255)); d.rectangle((x0, y0 + h_, x0 + w_ - 1, y0 + h_ + 2), fill=a); Y_ = y0 + h_ + 16
        track(d, x0 + 26, Y_, "10 STICKERS: SOCKET, THIGH OR SHIN", B(25, 700), a, 2)
        for i, nm in enumerate(DD.STICKERS):
            q = DD.sticker(nm).convert("RGBA"); q = q.crop(q.getbbox()); z = min(63 / q.width, 63 / q.height); q = q.resize((round(q.width * z), round(q.height * z)), Image.NEAREST if q.width < 40 else Image.LANCZOS); L.alpha_composite(q, (int(x0 + 58 + i * 74.9 - q.width / 2), int(Y_ + 78 - q.height / 2)))
        Y_ += 128; track(d, x0 + 26, Y_, "10 PAINTS", B(25, 700), a, 2); track(d, x0 + w_ - 26, Y_, "FRIENDS CAN SIGN IT", B(25, 700), a, 2, "r"); Y_ += 42
        for i, c in enumerate(((38, 38, 40), (232, 230, 224), (128, 130, 132), (190, 34, 34), (222, 110, 30), (226, 184, 40), (92, 118, 56), (44, 84, 170), (106, 52, 140), (226, 124, 160))): d.rounded_rectangle((x0 + 27 + i * 74.9, Y_, x0 + 89 + i * 74.9, Y_ + 44), 7, fill=c + (255,), outline=(255, 255, 255, 80), width=2)
        d.rectangle((x0 - 3, y0 - 3, x0 + w_ + 2, ht + 3), outline=a, width=4)
    if n == "noise":                                                      # senales de dolor y peligro
        import math as M_
        cx, cy = NX; rg = np.random.default_rng(3)
        for i in range(13):                                               # rayos del grito
            t = M_.radians(200 + i * 11.5 + rg.uniform(-3, 3)); r0, r1 = 118, rg.uniform(150, 196); p0, p1 = (cx + r0 * M_.cos(t), cy + r0 * M_.sin(t)), (cx + r1 * M_.cos(t), cy + r1 * M_.sin(t)); d.line((*p0, *p1), fill=(255, 226, 120, 255), width=7)
        bx, by = cx + 262, cy - 190; pts = []                             # globo de grito
        for i in range(26): t = i / 26 * 2 * M_.pi; q = 1.0 if i % 2 else rg.uniform(1.26, 1.46); pts.append((bx + 172 * q * M_.cos(t), by + 74 * q * M_.sin(t)))
        d.polygon([(bx - 120, by + 40), (bx - 40, by + 62), (cx + 62, cy - 52)], fill=(250, 244, 230, 255)); d.polygon(pts, fill=(250, 244, 230, 255)); d.text((bx, by + 2), "AAARGH!", font=F(84), fill=(200, 24, 18, 255), anchor="mm")
        q = Image.open("D:/SteamLibrary/steamapps/common/ProjectZomboid/media/ui/Moodles/128/Mood_Pained.png").convert("RGBA").resize((104, 104), Image.LANCZOS); d.rounded_rectangle((cx - 262, cy - 142, cx - 150, cy - 30), 14, fill=(150, 26, 20, 255), outline=(255, 120, 100, 255), width=4); L.alpha_composite(q, (cx - 258, cy - 138)); d = ImageDraw.Draw(L)
        for zx, zy in ZX: d.polygon([(zx - 11, zy - 66), (zx + 11, zy - 66), (zx + 6, zy - 24), (zx - 6, zy - 24)], fill=(255, 208, 40, 255)); d.ellipse((zx - 8, zy - 17, zx + 8, zy - 1), fill=(255, 208, 40, 255))          # zombis alertados
        tx, ty, h_ = 800, 100, 206; d.line([(tx, ty), (tx + h_ * .58, ty + h_), (tx - h_ * .58, ty + h_), (tx, ty), (tx + h_ * .58, ty + h_)], fill=(18, 16, 14, 255), width=40, joint="curve"); d.polygon([(tx, ty), (tx + h_ * .58, ty + h_), (tx - h_ * .58, ty + h_)], fill=(255, 200, 30, 255)); d.line([(tx, ty), (tx + h_ * .58, ty + h_), (tx - h_ * .58, ty + h_), (tx, ty), (tx + h_ * .58, ty + h_)], fill=(255, 200, 30, 255), width=20, joint="curve")
        d.polygon([(tx - 17, ty + 62), (tx + 17, ty + 62), (tx + 9, ty + 142), (tx - 9, ty + 142)], fill=(18, 16, 14, 255)); d.ellipse((tx - 14, ty + 156, tx + 14, ty + 184), fill=(18, 16, 14, 255))
    if n != "hero":
        f = F(30)
        if mode == "T": track(d, W - 118, 46, "THE ONLY CURE", f, (244, 232, 208, 200), 1, "r"); plus(d, W - 92, 67, 25)
        else: lx = 910 if n == "snow" else 86; w_ = track(d, lx, H - 84, "THE ONLY CURE", f, (244, 232, 208, 200), 1); plus(d, lx + w_ + 27, H - 63, 25)
    al = np.asarray(L, float) / 255; s_ = np.asarray(L.split()[3].filter(ImageFilter.GaussianBlur(14)), float)[..., None] / 255; x = x * (1 - .7 * np.clip(s_ * 1.3, 0, 1)); x = x * (1 - al[..., 3:]) + al[..., :3] * al[..., 3:]
    x += np.random.default_rng(1).normal(0, .008, (H, W, 1)); Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save("%s/%02d_%s.jpg" % (D, o, n), quality=92)
