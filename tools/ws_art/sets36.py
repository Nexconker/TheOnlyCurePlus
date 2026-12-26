from mathutils import Matrix
Z5 = ("zed_0", "zed_1", "zed_2", "zed_3", "zed_4"); RED = (1, .10, .035); TEAL = (.05, .55, .62); GOLD = (1, .55, .16); BLUE = (.22, .50, 1.); VIO = (.45, .22, 1.); GREEN = (.35, .8, .35)
COLD, WARM, WHITE = (.38, .74, 1), (1, .55, .25), (1, .97, .92)
def crowd(n=16, x=17, y=(19, 44), names=Z5, skip=None):
    p = []
    while len(p) < n:
        q = (random.uniform(-x, x) * (1 + p.__len__() * .02), random.uniform(*y))
        if all((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2 > 6 for r in p) and not (skip and skip(*q)): p.append(q)
    horde(p, names)
def embers(col=(1, .25, .04), n=170, em=14): bits(n, col, em, 11, (-4, 22), (.5, 14), .006, .02, (1.5, 5), avoid=5)
def S_hero():
    cam(tx=-2.0, tz=5.6, dist=23.4, lens=42, el=-3, f=4); ground((.045, .04, .04), True); look(RED, COLD, (1, .2, .07), (.95, .97, 1), en=30000, bw=24)
    put("hero_axe", 3.4, -1.2, 6); put("hero_gun", 6.2, .8, -10); put("hero_" + K.get("hs", "saw"), k("hx", -.3), .3, k("hr", 6.)); crowd(20, 19, (18, 46)); embers(); poles([(-13, 26), (15, 34)])
def S_arms():
    cam(tz=9.35, dist=12.6, lens=50, el=0, f=5); look(RED, COLD, (1, .2, .07), WHITE, en=15000, bz=7, bw=14, kp=(-6, -13, 13)); horde([(x, y, None or int(abs(x)) % 5, 0) for x, y in ((-8, 24), (-4.5, 28), (5.5, 26), (9, 22), (0.5, 31), (-12, 30), (13, 31))], Z5)
    for i, t in enumerate(("wood", "scrap", "mech", "med", "cyber")): put("arms_" + t, -3.5 + i * 1.75 + 1.0, 0, (18, 8, 0, -8, -18)[i], z=(-.5, .1, .45, .1, -.5)[i] - 1.2)
    embers()
def S_legs():
    cam(tz=3.3, dist=17, lens=50, el=-3, f=5); ground((.05, .05, .055), True); look(TEAL, (.4, .9, 1), WARM, WHITE, en=26000, bz=6, kp=(-7, -14, 7))
    for i, t in enumerate(("peg", "mech", "med", "cyber")): put("legs_" + t, -4.15 + i * 2.9 + (0, 0, .15, .3)[i], (0, .5, 0, .5)[i], 38)
    crowd(14, 18); embers((.5, .9, 1), 90, 6)
def S_saw():
    cam(tx=-2.6, tz=6.5, dist=20, lens=40, el=-6, f=4); ground((.018, .022, .02), True); look(BLUE, (.35, .65, 1), (.35, .6, 1), (1, .86, .7), en=42000, bz=14, wc=(.02, .035, .07)); put("saw" if not K.get("mv") else K["mv"], 1.6, 0, 10)
    bpy.ops.mesh.primitive_circle_add(radius=12, fill_type="NGON", vertices=96, location=(30, 108, 44), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(flat("luna", (.62, .82, 1), emit=40))
    for x, y, r in ((-14, 14, .6), (15, 15, .7), (-19, 21, .7), (19, 24, .6), (-9.5, 27, .5), (10.5, 30, .6), (-25, 28, .8), (26, 31, .8), (-14.5, 38, .6), (17, 40, .7), (-32, 40, .9), (34, 42, .9), (-3, 44, .6), (4, 47, .6)):
        a0 = Vector((x, y, -.5)); tl = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 26)); cyl(a0, a0 + tl, r, None, 10)
        for h in range(7): q = a0 + tl * (.22 + h * .1); an = random.uniform(0, 6.28); L_ = random.uniform(1.8, 4.2); e_ = q + Vector((math.cos(an) * L_, math.sin(an) * L_, L_ * .55)); cyl(q, e_, r * .16, None, 6); cyl(e_, e_ + Vector((math.cos(an + .7) * L_ * .5, math.sin(an + .7) * L_ * .5, L_ * .4)), r * .08, None, 5)
    horde([(-9, 12, 5, 0.), (8.4, 11, 6, .0), (-13, 18), (13.5, 19), (4.4, 21), (-5.6, 23), (18, 27), (-19, 26), (9, 30), (-11, 32), (1, 35), (22, 35), (-16, 39)], tuple("zed_r%d" % i for i in range(5)) + ("saw_z0", "saw_z1")); sparks("saw")
def sparks(n):
    P_ = [o for o in hobs if "pros" in o.name][-1]; bpy.context.view_layer.update(); w = [P_.matrix_world @ v.co for v in P_.data.vertices]; cn = sum(w, Vector()) / len(w); pt = max(w, key=lambda p: p.z + abs(p.x - cn.x) * .3); SP = flat("chispa", (1, .32, .05), emit=26)
    for i in range(190):
        d = Vector((random.gauss(-.25, .55), random.gauss(-.1, .5), random.gauss(.35, .55))).normalized(); r0 = random.uniform(.05, 1.7) ** 1.2; p0 = pt + d * r0 + Vector((0, 0, -.12 * r0 * r0)); cyl(p0, p0 + (d + Vector((0, 0, -.25 * r0))) * random.uniform(.05, .36), random.uniform(.004, .010), SP, 5)
    light(tuple(pt + Vector((0, -.6, 0))), tuple(pt), 80, (1, .5, .15), .3, kind="POINT", world=True)
def S_merle():
    cam(tx=-2.2, tz=6.4, dist=15.5, lens=42, el=-4, f=4); ground((.07, .055, .035), False); look(GOLD, WARM, (1, .4, .12), WHITE, en=30000, bz=9, wc=(.05, .04, .03)); put("merle" + K.get("mv", ""), k("mx_", 2.0), 0, k("mr_", -8.))
    crowd(16, 18, (13, 42)); poles([(-15, 30), (-19, 50), (14, 24)]); embers((1, .7, .3), 110, 6)
def S_cyber():
    cam(tx=-1.6, tz=6.2, dist=15.5, lens=44, el=-3, f=3.2); look((.10, .62, .95), (.3, .8, 1), (1, .3, .75), WHITE, en=26000, bz=9, kd=.8); ground((.02, .025, .03), True); put("cyber" + K.get("mv", ""), k("mx_", 2.2), 0, k("mr_", -30.))
    NE = flat("neon", (.15, .8, 1), emit=9); NP = flat("neon2", (1, .12, .5), emit=9)
    for x, y, h, m in ((14, 24, 11, NP), (19, 36, 14, NE)): box(x, y + 1, 8, 7, 1, 16); box(x, y, h, 4.6, .15, .22, m); box(x, y, h - 1, 3.2, .15, .16, m)
    crowd(12, 17, (17, 40)); embers((.4, .85, 1), 90, 6)
def S_paint():
    cam(tz=4.9, dist=22.5, lens=44, el=0, f=6, tx=-2.2); ground((.05, .04, .06), True); look(VIO, (1, .3, .7), (.3, .6, 1), WHITE, en=30000, kd=1.15); put("paint_red", -1.2, .3, -30); put("paint_blue", 1.7, -.6, -32); put("paint_yellow", 4.7, .3, -30)
    crowd(12, 18, (22, 44)); embers((1, .5, .9), 90, 6)
def S_crawl():
    cam(tx=-1.2, tz=2.35, dist=15, lens=34, el=6, f=3.2); ground((.05, .045, .045), True); look(RED, COLD, (1, .2, .07), WHITE, en=30000, kp=(-7, -12, 9)); put("crawl", 2.4, .3, -30)
    horde([(-7, 10), (-2.4, 13), (7, 11), (11, 15), (-12, 16), (3, 19), (-6, 21), (14, 22), (-16, 25), (8, 27), (0, 30), (-10, 33), (17, 33)], Z5); poles([(-16, 30), (18, 40)]); embers()
def S_snow():
    cam(tx=-2.6, tz=5.8, dist=18, lens=42, el=-1, f=3.4); world((.13, .22, .40), .5); ground((.62, .68, .78), False); fog(.02, y0=9, col=(.9, .95, 1), noise=False)
    light((-6, 60, 10), (0, 0, 6), 26000, (1, .42, .17), 16, vol=True); light((-12, 6, 9), (0, 0, 6), 5200, (1, .55, .30), 3.5, solo=True); light((8, -11, 11), (0, 0, 6), 1300, (.75, .87, 1), 5, solo=True); light((-9, -12, 7), (0, 0, 6), 1100, (.85, .92, 1), 5, solo=True)
    put("snow", 2.35, 0, 14); poles([(-9.5, 20), (-12.5, 38), (-15.5, 58)])
    for x, y, h in ((13, 40, 13), (18, 44, 16), (24, 40, 12), (-24, 48, 15), (-30, 44, 13), (9, 58, 13), (30, 50, 17), (20, 66, 16)):
        for l_ in range(4): bpy.ops.mesh.primitive_cone_add(radius1=h * .26 * (1 - l_ * .2), radius2=0, depth=h * .42, location=(x, y, h * (.28 + l_ * .19)), vertices=14); bpy.context.object.data.materials.append(DARK)
    cabin(k("cx_", .3), k("cy_", 25.), .80, k("cr_", 16.)); SN = flat("pisada", (.30, .36, .50), .9)
    for i in range(15):                                                          # rastro: un pie y la punta de la muleta
        y = 2.2 + i * 1.25; x = 2.4 - (y / 23) ** 1.3 * 2.4; bpy.ops.mesh.primitive_uv_sphere_add(radius=.30, location=(x + .28, y, 0)); o = bpy.context.object; o.scale = (.62, 1.25, .10); o.data.materials.append(SN); bpy.ops.mesh.primitive_uv_sphere_add(radius=.15, location=(x - .75, y + .5, 0)); o = bpy.context.object; o.scale = (1, 1, .2); o.data.materials.append(SN)
    for x, y, h in ((7.6, 13, 8.5), (10.5, 19, 12), (-9.5, 27, 13), (4.2, 33, 12), (-5.8, 36, 14)): pine(x, y, h)
    horde([(9.2, 30), (12.5, 37), (6.2, 42), (15, 47), (-7, 46), (8, 54)], Z5); bits(620, (.95, .97, 1), 1.6, 12, (-6, 34), (.2, 18), .014, .045, (1, 1.5), avoid=3)
def table(w=30, d=30, col=(.10, .055, .03)):
    box(0, 0, -.4, 80, 80, .2, flat("junta", (.008, .005, .004)))
    WOOD = flat("madera", col, .55, noise=.5, scale=1.4)
    for i in range(int(d / 2.4) + 1): box(random.uniform(-3, 3), -d / 2 + i * 2.4, -.1, w + 8, 2.36, .2, WOOD, bev=.03)
def S_items():
    order = "headKnob headHook headMechHand headMedHand headCyberHand headBayonet headChainsaw|baseWood baseScrap baseMech baseMed baseCyber BoneSaw TourniquetLeg|pegLeg mechLeg medicalLeg cyberLeg Crutch CrutchBranch".split("|")
    CAM.update(ortho=18.6); cam(tx=0, tz=0, dist=30, el=89.9, f=0); table(34, 26); world((.5, .55, .6), .22); light((-7, 7, 10), (0, 0, 0), 4200, (1, .86, .68), 2.2); light((9, -7, 10), (0, 0, 0), 1500, (.45, .75, 1), 4)
    LEN = lambda n: max(np_[1] for m in json.load(open(os.path.join(SRC, "items_%s.json" % n))) for np_ in [(0, max(v[2] for v in m["verts"]) * 20)])
    for j, l in enumerate(order):
        l = l.split()
        for i, n in enumerate(l):
            s = min(2.45 / LEN(n), 2.3); put("items_" + n, (i - (len(l) - 1) / 2) * (2.36 if len(l) == 7 else 2.7), (1.85, -1.0, -3.85)[j], 0, z=.45 * s + .02, s=s)
def S_mod():
    PL = json.load(open(os.path.join(T, "ws_art", "plan.json"))); cam(tx=0, tz=.85, dist=28, lens=50, el=k("el", 76.), f=0); world((.45, .55, .7), .16)
    table(40, 30, (.085, .05, .028)); bpy.ops.mesh.primitive_plane_add(size=1, location=(PL["cx"], PL["cy"], .035)); o = bpy.context.object; o.scale = (PL["w"], PL["h"], 1)
    m = bpy.data.materials.new("plano"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, "out", "ws36", "blueprint.png")); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .8; o.data.materials.append(m)
    for n, x, y, r_, s, z, fl in PL["items"]:
        e, _ = put(n, x, y, r_, z=z, s=s)
        if fl: e.rotation_mode = "XYZ"; e.rotation_euler = (Matrix.Rotation(math.radians(r_), 3, "Z") @ Matrix.Rotation(math.pi, 3, "Y")).to_euler()
    light((-11, 2.5, 14), (0, 0, 0), 7400, (1, .88, .72), 2.6); light((11, -8, 11), (0, 0, 0), 1700, (.45, .72, 1), 4)
def S_wear():
    cam(tz=2.95, dist=17, lens=50, el=-2, f=5); ground((.05, .05, .055), True); look(GOLD, (1, .8, .5), COLD, WHITE, en=24000, bz=6, wc=(.05, .04, .03), kp=(-7, -14, 7))
    for i, t in enumerate("abcd"): put("wear_" + t, -4.3 + i * 2.87, (0, .4, 0, .4)[i], -30)
    crowd(12, 18); embers((1, .8, .5), 80, 6)
def ring(r, col, em, w=.05):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=w, major_segments=160, minor_segments=8, location=(CX_, 2, .06)); bpy.context.object.data.materials.append(flat("aro", col, emit=em))
def S_noise():
    global CX_
    CX_ = 6.0; cam(tx=0, tz=4.0, dist=53, lens=42, el=32, f=0); ground((.035, .035, .045), False); world((.06, .08, .13), .55)
    put("noise", CX_, 2, 20); light((CX_, 1, 14), (CX_, 2, 0), 5200, (1, .75, .5), 1.2, kind="SPOT", ang=74); light((-14, -16, 18), (CX_, 2, 0), 16000, (.45, .65, 1), 8); light((24, 16, 16), (CX_, 2, 0), 12000, (1, .25, .12), 8); light((-10, 24, 14), (CX_, 2, 0), 9000, (1, .3, .15), 8)
    for r_, c_, e_ in ((3.6, (.8, .85, 1), 3), (6.2, (1, .75, .1), 4), (9.0, (1, .35, .04), 5), (13.6, (1, .04, .02), 7)): ring(r_, c_, e_, .05 + r_ * .004)
    for i, (x, y) in enumerate(((4.4, 18.4), (15.4, 15.4), (-5.4, -9.2), (17.5, -9.6), (25.0, 13.5), (10.4, 19.4))): put("zed_%d" % (i % 5), x, y, math.degrees(math.atan2(CX_ - x, y - 2)) )
def S_bench():
    cam(tx=-5.0, tz=5.9, dist=23.5, lens=42, el=5, f=6); world((.05, .08, .09), .5); WALL = flat("pared", (.10, .115, .10), .85, noise=.45, scale=.7); box(0, 8, 9, 60, .5, 18, WALL); ground((.06, .055, .05), False)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(T, "out", "ws36", "media", "models_X", "Furniture", "TOCWorkbench.glb")); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    ms = [o for o in new if o.type == "MESH"]; pts = [o.matrix_world @ Vector(c_) for o in ms for c_ in o.bound_box]; lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); print("BANCO line 0", lo, hi)
    s = 8.6 / (hi.z - lo.z); e = bpy.data.objects.new("banco", None); sc.collection.objects.link(e); im = bpy.data.images.load(os.path.join(T, "out", "ws36", "media", "textures", "Furniture", "TOCWorkbench.png"))
    for o in ms:
        M = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Rotation(math.radians(k("brot", 180.)), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))) @ M; o.matrix_world = Matrix.Translation((k("bx", 4.4), 2.6, 0)) @ o.matrix_world
        m = flat("banco", (1, 1, 1), .7); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t_ = node(nt, "ShaderNodeTexImage"); t_.image = im; t_.interpolation = "Closest"; nt.links.new(t_.outputs[0], b.inputs["Base Color"]); o.data.materials.clear(); o.data.materials.append(m)
    put("bench", k("hx", -.6), .4, k("hr", 62.)); light((3.0, -4, 13), (3, 1, 3), 6500, (1, .82, .58), .6, kind="SPOT", ang=95); light((-9, -9, 8), (0, 0, 5), 4200, (.4, .7, .95), 5); light((11, -3, 9), (3, 1, 5), 900, (1, .25, .1), 3)
def S_tomb():
    cam(tx=-2.3, tz=5.0, dist=22, lens=42, el=0, f=6); ground((.05, .05, .055), True); look((.75, .18, .22), COLD, (1, .3, .15), WHITE, en=26000); put("tomb_m", 1.7, -.4, -24); put("tomb_f", -1.3, .3, 30); put("tomb_f2", 4.7, .3, -4); crowd(12, 18, (22, 44)); embers()
def S_ins():
    n = K["pieza"]; col = {"saw": (.022, .038, .08), "merle": (.075, .046, .016), "cyber": (.008, .05, .08)}[n]; rim = {"saw": BLUE, "merle": GOLD, "cyber": (.3, .8, 1)}[n]
    CAM.update(ortho=7.2); cam(tx=0, tz=0, dist=20, el=0, f=0); CAM["tz"] = 6.; world((.5, .55, .6), .12); box(0, 6, 6, 30, .2, 20, flat("fondo", col, .9, noise=.5, scale=.5))
    e, o = put("ins_" + n, 0, 0, 0, z=6.); e.rotation_euler = (math.radians(k("rx", -14.)), math.radians(k("ry", 9.)), math.radians(k("rz", 10.)))
    light((-6, -9, 12), (0, 0, 6), 1500, WHITE, 3); light((7, -7, 4), (0, 0, 6), 500, WHITE, 4); light((5, 4, 11), (0, 0, 6), 1600, rim, 3); light((-7, 4, 3), (0, 0, 6), 900, rim, 3)
def S_icon():
    CAM.update(ortho=1.25); cam(tx=0, tz=0, dist=20, el=0, f=0); CAM["tz"] = 6.; world((.6, .62, .66), .5); n = K["pieza"]; m = json.load(open(os.path.join(SRC, "items_%s.json" % n))); L_ = max(max(abs(v[2]) for v in q["verts"]) for q in m) * 20
    e, o = put("items_" + n, 0, 0, 0, z=6., s=1.1 / L_); e.rotation_euler = (math.radians(90), 0, 0) ; e.rotation_euler = (math.radians(90), 0, 0); light((-6, -9, 12), (0, 0, 6), 900, WHITE, 3); light((7, -7, 4), (0, 0, 6), 400, WHITE, 4)
def S_avatar():
    CAM.update(ortho=11.0); cam(tx=0, tz=4.85, dist=30, el=8, f=0); world((.6, .62, .66), .55); put("avatar", 0, 0, k("mr_", -32.)); light((-8, -14, 14), (0, 0, 5), 3600, WHITE, 5); light((10, -9, 5), (0, 0, 5), 1500, WHITE, 6)
def S_insp():
    CAM.update(ortho=k("or", 6.6)); cam(tx=0, tz=2.35, dist=20, el=0, f=0); world((.5, .5, .6), .16); box(0, 6, 6, 30, .2, 30, flat("fondo", (.05, .028, .10), .9, noise=.5, scale=.5))
    for i, z in enumerate((-1.25, .15, .05, .35)): put("insp_%d" % i, -2.4 + i * 1.6, 0, k("lr", -38.), z=z)
    light((-6, -10, 9), (0, 0, 3), 2300, WHITE, 3.5); light((7, -8, 3), (0, 0, 3), 700, WHITE, 4); light((5, 4, 8), (0, 0, 3), 1700, VIO, 3); light((-7, 4, 3), (0, 0, 3), 1000, (1, .3, .7), 3)
def fire(x, y, s=1.):
    WD = flat("lena", (.05, .028, .014), .9, noise=.5, scale=3); ST = flat("piedra", (.16, .15, .145), .95, noise=.4, scale=2); FL = [flat("fl%d" % i, c, emit=e) for i, (c, e) in enumerate((((1, .13, .0), 1.5), ((1, .30, .004), 2.6), ((1, .62, .05), 4.2)))]
    for i in range(9):
        a = i / 9 * 6.283 + random.uniform(-.1, .1); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.36 * s * random.uniform(.8, 1.15), location=(x + math.cos(a) * 1.45 * s, y + math.sin(a) * 1.45 * s, .12), rotation=[random.uniform(0, 3) for _ in range(3)]); o = bpy.context.object; o.scale[2] = .75; o.data.materials.append(ST)
    for i in range(6): a = i / 6 * 6.283 + .3; cyl(Vector((x + math.cos(a) * 1.1 * s, y + math.sin(a) * 1.1 * s, .1)), Vector((x - math.cos(a) * .12, y - math.sin(a) * .12, 1.15 * s)), .13 * s, WD, 7)
    for i in range(15):
        k_ = min(2, i // 5); a = random.uniform(0, 6.28); r = random.uniform(0, (.62, .42, .22)[k_]) * s; h = random.uniform(*((1.5, 2.5), (1.1, 1.9), (.7, 1.2))[k_]) * s
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=(.34, .26, .17)[k_] * s, radius2=0, depth=h, location=(x + math.cos(a) * r, y + math.sin(a) * r - .12 * k_, .25 + h / 2), rotation=(random.uniform(-.16, .16), random.uniform(-.16, .16), a)); bpy.context.object.data.materials.append(FL[k_])
    for z, e in ((1.3, 900), (2.6, 420)): d = bpy.data.lights.new("fuego", "POINT"); d.energy = e * k("fe", 1.) * s; d.color = (1, .42, .12); d.shadow_soft_size = .7; o = bpy.data.objects.new("fuego", d); o.location = (x, y - .3, z); sc.collection.objects.link(o)
def S_eat():
    cam(tx=-2.3, tz=2.85, dist=16.6, lens=42, el=6, f=4); ground((.035, .035, .03), False); look((.10, .22, .60), (.25, .5, 1), (1, .45, .15), (1, .72, .45), en=17000, bz=8, kd=.35, wc=(.015, .025, .06)); put("eat_man", k("mx_", 1.55), .2, k("mr_", -46.)); put("eat_m16", k("gx", .75), k("gy", -2.9), k("gr", 10.), z=.06, s=k("gs", 1.)); fire(-1.35 + k("fx", 0.), .6, .92)
    for x, y, r in ((-13, 16, .6), (9.5, 17, .6), (13, 23, .7), (-8, 26, .55), (5.5, 28, .5), (-18, 30, .8), (19, 32, .8), (-2, 36, .6)):
        a0 = Vector((x, y, -.5)); tl = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 24)); cyl(a0, a0 + tl, r, None, 10)
        for h in range(5): q = a0 + tl * (.24 + h * .12); an = random.uniform(0, 6.28); L_ = random.uniform(1.6, 3.6); cyl(q, q + Vector((math.cos(an) * L_, math.sin(an) * L_, L_ * .5)), r * .16, None, 6)
    horde([(-6, 24), (3, 25), (8, 30), (-11, 32), (13, 36)], Z5); light((7, -5, 5), (1.8, .8, 3.2), k("lm", 420.), (.45, .62, 1), 2.5); embers((1, .35, .06), 150, 14)
def S_inse():
    cam(tx=0, tz=.1, dist=13.6, lens=50, el=k("el", 52.), f=0); table(30, 26, (.09, .05, .027)); world((.5, .5, .55), .16)
    PL = flat("plato", (.62, .60, .55), .35); PB = flat("borde", (.10, .16, .30), .4)
    for r, z0, z1, m in ((2.75, .0, .10, PL), (2.62, .10, .112, PB), (2.52, .10, .124, PL), (1.95, .10, .13, flat("fondo_plato", (.50, .48, .44), .4))): cyl(Vector((0, 0, z0)), Vector((0, 0, z1)), r, m, 40)
    for n, x, y, r_, s, z in (("eat_SeveredForeArm", 0, 0, 62, 1.5, .66),): put(n, x, y, r_, z=z, s=s)
    for n, x, r_, s in (("fork", -3.75, 0, 1.75), ("knife", 3.75, 0, 1.15)): e, obs = put("eat_" + n, x, -.1, 0, z=.12, s=s); e.rotation_euler = (math.radians(-90), 0, 0)
    light((-7, 5, 9), (0, 0, 0), 2600, (1, .78, .52), 1.6); light((8, -6, 7), (0, 0, 0), 600, (.5, .7, 1), 4)
def pine(x, y, h):
    PG, PS = flat("pino", (.018, .035, .030), .95), flat("nieve_pino", (.72, .80, .92), .8); cyl(Vector((x, y, 0)), Vector((x, y, h * .3)), h * .03, DARK, 7)
    for l_ in range(4):
        for m, dz, f in ((PG, 0, 1.), (PS, h * .022, .93)): bpy.ops.mesh.primitive_cone_add(radius1=h * .27 * (1 - l_ * .2) * f, radius2=0, depth=h * .40 * f, location=(x, y, h * (.30 + l_ * .19) + dz + h * .04 * (1 - f)), vertices=9, rotation=(0, 0, l_ * .5)); bpy.context.object.data.materials.append(m)
def cabin(x, y, s, r):
    WD, RF, SW, LT, FR = flat("tronco", (.055, .032, .020), .9, noise=.5, scale=2), flat("techo", (.03, .022, .02), .9), flat("nieve_t", (.74, .82, .93), .8), flat("vent", (1, .50, .14), emit=7), flat("marco", (.025, .015, .01), .9); e = bpy.data.objects.new("cabana", None); sc.collection.objects.link(e); before = set(bpy.data.objects)
    def bx(cx, cy, cz, sx, sy, sz, m, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz), rotation=rot); q = bpy.context.object; q.scale = (sx, sy, sz); q.data.materials.append(m)
    for i in range(9): cyl(Vector((-5.3, -3.5, .35 + i * .66)), Vector((5.3, -3.5, .35 + i * .66)), .36, WD, 8); cyl(Vector((-5, -3.8, .35 + i * .66)), Vector((-5, 3.8, .35 + i * .66)), .36, WD, 8); cyl(Vector((5, -3.8, .35 + i * .66)), Vector((5, 3.8, .35 + i * .66)), .36, WD, 8)
    bx(0, .1, 3, 9.6, 6.6, 6, WD)
    for sg in (-1, 1): bx(0, sg * 2.35, 7.35, 12, 5.9, .28, RF, (sg * -.60, 0, 0)); bx(0, sg * 2.4, 7.66, 12.1, 5.8, .38, SW, (sg * -.60, 0, 0))
    for i in range(7): bx(sg * 0, 0, 6.2 + i * .42, 9.9, 6.6 - i * 1.0, .44, WD)
    for wx in (-3.1, 3.1): bx(wx, -3.86, 3.4, 1.9, .10, 1.9, LT); bx(wx, -3.95, 3.4, .14, .14, 2.0, FR); bx(wx, -3.95, 3.4, 2.0, .14, .14, FR); bx(wx, -3.95, 2.38, 2.4, .4, .16, SW)
    bx(0, -3.88, 2.1, 1.9, .16, 4.2, FR); bx(2.9, 1.2, 9.4, 1.2, 1.2, 3.4, flat("chimenea", (.10, .09, .09), .95)); bx(2.9, 1.2, 11.2, 1.4, 1.4, .3, SW)
    for o in set(bpy.data.objects) - before: o.parent = e
    e.location = (x, y, 0); e.scale = (s,) * 3; e.rotation_euler = (0, 0, math.radians(r)); d = bpy.data.lights.new("cab", "POINT"); d.energy = 900; d.color = (1, .55, .2); d.shadow_soft_size = 1; o = bpy.data.objects.new("cab", d); o.location = (x, y - 7, 2.6); sc.collection.objects.link(o)
def S_inss():
    cam(tx=0, tz=.1, dist=13, lens=50, el=89.9, f=0); table(30, 26, (.10, .066, .038)); world((.5, .55, .65), .22)
    LEN = lambda n: max(v[2] for m in json.load(open(os.path.join(SRC, "items_%s.json" % n)))for v in m["verts"]) * 20
    for n, x, y, r_, L_ in (("Crutch", -1.55, .85, -97, 5.4), ("CrutchBranch", -1.55, -.75, -84, 5.3), ("medicalLeg", 2.9, .05, 14, 3.2)): s_ = L_ / LEN(n); put("items_" + n, x, y, r_, z=.4, s=s_)
    light((-7, 6, 9), (0, 0, 0), 2600, (1, .80, .58), 1.8); light((8, -6, 8), (0, 0, 0), 900, (.55, .75, 1), 4)
def S_surgeon():
    cam(tx=-4.0, tz=7.55, dist=25, lens=42, el=0, f=5.6); world((.30, .45, .46), .30); TL, GR, ST, WH, CL_ = flat("azulejo", (.10, .23, .23), .35), flat("junta", (.05, .10, .10), .8), flat("acero", (.42, .45, .47), .30, metal=.9), flat("blanco", (.72, .76, .76), .5), flat("campo", (.05, .24, .22), .9, noise=.3, scale=1.5)
    box(0, 9.3, 9, 70, .2, 20, GR)
    for i in range(-14, 9):
        for j in range(8): box(i * 2.05, 9.1, 1 + j * 2.05, 1.96, .2, 1.96, TL, bev=.05)
    box(0, 0, -.1, 80, 60, .2, flat("piso", (.10, .15, .15), .22)); put("surgeon", k("sx", 1.4), 0, k("sr", -10.))
    box(-6.6, 3.0, 3.9, 9.4, 3.0, .5, CL_, bev=.15); box(-6.6, 1.55, 2.4, 9.4, .14, 2.3, CL_, bev=.05); box(-6.6, 3.0, 1.4, 1.4, 1.4, 2.8, ST); box(-10.2, 3.0, 4.4, 1.9, 2.2, .6, WH, bev=.25)             # mesa con el campo quirurgico
    e, o = put("items_baseMech", -6.8, 2.6, 0, z=4.6, s=1.25); e.rotation_euler = (0, 0, math.radians(-90)); e, o = put("items_headMechHand", -4.35, 2.6, 0, z=4.6, s=1.25); e.rotation_euler = (0, 0, math.radians(-90))
    cyl(Vector((-1.9, 4.5, 16)), Vector((-1.9, 4.5, 11.4)), .16, ST); a = Vector((-1.9, 4.4, 11.3)); n = Vector((.10, -.75, -1)).normalized(); cyl(a, a + n * .55, 2.5, WH, 40); cyl(a + n * .55, a + n * .62, 2.3, flat("aro", (.25, .28, .29), .4), 40)      # lampara cialitica
    LP = flat("foco", (1, .97, .88), emit=16); u = n.cross(Vector((1, 0, 0))).normalized(); w = n.cross(u)
    for i in range(7): r_ = 0 if i == 6 else 1.45; q = a + n * .6 + (u * math.cos(i * 1.047) + w * math.sin(i * 1.047)) * r_; cyl(q, q + n * .10, .52, LP, 20)
    cyl(Vector((5.9, 5.4, 0)), Vector((5.9, 5.4, 6.4)), .14, ST); box(5.9, 5.2, 8.1, 4.0, .8, 3.2, WH, bev=.15); box(5.9, 4.78, 8.2, 3.4, .08, 2.4, flat("pantalla", (.004, .02, .02), .3)); EC = flat("ecg", (.10, 1, .35), emit=9); pt = [(-1.6, 0), (-.9, 0), (-.7, .18), (-.5, 0), (-.3, 0), (-.18, -.2), (0, .95), (.18, -.45), (.32, 0), (.6, 0), (.85, .26), (1.05, 0), (1.6, 0)]
    for (x0, z0), (x1, z1) in zip(pt, pt[1:]): cyl(Vector((5.9 + x0, 4.7, zmin + 8.4 + z0)), Vector((5.9 + x1, 4.7, zmin + 8.4 + z1)), .045, EC, 6)
    cyl(Vector((-1.7, 6.6, 0)), Vector((-1.7, 6.6, 8.6)), .08, ST); cyl(Vector((-2.4, 6.6, 8.5)), Vector((-1.0, 6.6, 8.5)), .06, ST); box(-2.3, 6.6, 7.5, .95, .35, 1.5, flat("sangre", (.35, .015, .015), .25), bev=.15); box(-1.1, 6.6, 7.5, .95, .35, 1.5, flat("suero", (.65, .75, .78), .25), bev=.15)
    light((-5, -2, 13), (-3, 1, 5), 5200, (.92, 1, .98), 2.4); light((-7, -10, 9), (1.4, 0, 7), 2600, (1, .95, .88), 4); light((9, 3, 11), (1.4, 0, 7), 3400, (.35, .95, .85), 3); light((-8, -3, 13), (-6, 9, 7), 2600, (.7, 1, .95), 5)
def S_reader():
    cam(tx=-2.5, tz=7.5, dist=18.4, lens=42, el=0, f=5.6); world((.10, .07, .06), .35); WL = flat("pared_r", (.13, .085, .060), .9, noise=.4, scale=.8); box(0, 8.4, 9, 60, .3, 20, WL); SH_ = flat("estante", (.10, .052, .026), .7, noise=.4, scale=1.5); random.seed(5)
    for sx in (-7.6, 7.9): box(sx, 7.0, 7.5, .3, 2.2, 15, SH_)
    for j in range(6):
        z = 1.6 + j * 2.35; box(.15, 7.0, z, 15.6, 2.2, .22, SH_); x = -7.2
        while x < 7.3:
            w_, h_ = random.uniform(.24, .52), random.uniform(1.15, 1.75)
            if random.random() < .10: x += random.uniform(.5, 1.3); continue
            box(x + w_ / 2, 6.6 + random.uniform(0, .25), z + .11 + h_ / 2, w_ * .94, 1.3, h_, flat("lomo", random.choice(((.25, .03, .025), (.04, .10, .20), (.05, .15, .08), (.30, .20, .06), (.12, .05, .14), (.34, .30, .24), (.05, .05, .06), (.28, .11, .03))), .7), ry=random.choice((0, 0, 0, .09))); x += w_
    put("reader", k("sx", 1.3), 0, k("sr", -10.)); light((5.5, -3.5, 11), (1.3, 0, 7), 2400, (1, .74, .42), 1.4); light((-7, -9, 8), (1.3, 0, 6.6), 1300, (.75, .82, 1), 4); light((-6, 3.5, 13), (-2, 7, 6), 1500, (1, .62, .30), 2.5); light((-3, 5, 12), (1.3, 0, 8), 1500, (1, .55, .2), 2); bits(60, (1, .8, .5), 2, 9, (-4, 5), (1, 13), .008, .02, (1, 1.5), avoid=3)
def sheet(name, path, x, y, z, w, h, rough=.6, emit=0):
    """lamina vertical con imagen, mirando a la camara"""
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    m = flat(name, (1, 1, 1), rough); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t_ = node(nt, "ShaderNodeTexImage"); t_.image = bpy.data.images.load(os.path.join(T, path)); nt.links.new(t_.outputs[0], b.inputs["Base Color"]); o = bpy.data.objects.new(name, me); me.materials.append(m); o.location = (x, y, z); sc.collection.objects.link(o); return o
def S_traits():
    cam(tx=-2.75, tz=5.05, dist=22.5, lens=42, el=0, f=8); world((.30, .42, .38), .28); sheet("lineup", "out/ws36/lineup.png", 0, 3.2, 7, 44, 14, .8); box(0, 0, -.1, 80, 40, .2, flat("piso", (.07, .085, .08), .28)); box(0, 3.1, .3, 44, .2, .6, flat("zocalo", (.02, .03, .028), .5))
    for i, t in enumerate("abc"): put("traits_" + t, -.95 + i * 2.95, (0, -.3, 0)[i], (14, 4, -14)[i])
    light((2, -9, 13), (2, 0, 5), 3600, (1, .97, .90), 3); light((-8, -9, 7), (2, 0, 5), 1500, (.55, 1, .82), 4); light((11, -3, 11), (3, 0, 6), 1700, (1, .72, .42), 2.5); light((2, .2, 13.5), (2, 3.2, 5), 1500, (.85, 1, .93), 2)
def S_rules():
    cam(tx=-4.3, tz=6.0, dist=22, lens=42, el=0, f=8); world((.32, .36, .50), .22); WL = flat("muro", (.045, .05, .075), .85, noise=.4, scale=.6); box(0, 4.2, 7, 70, .3, 24, WL); P = json.load(open(os.path.join(T, "out/ws36/rules_panel.json"))); w, h, X, Z = P["w"], P["h"], k("px", .15), 6.1
    ST, DK = flat("acero", (.10, .11, .13), .35, metal=.7), flat("negro", (.012, .012, .014), .4); box(X, 2.0, Z, w + .5, 1.5, h + .5, ST, bev=.18); sheet("panel", "out/ws36/rules_panel.png", X, 1.235, zmin + Z, w, h, .42); at = lambda u, v: (X - w / 2 + u * w, zmin + Z + h / 2 - v * h)
    for sx in (-1, 1):
        for sz in (-1, 1): x, z = X + sx * (w / 2 + .1), zmin + Z + sz * (h / 2 + .1); cyl(Vector((x, 1.3, z)), Vector((x, 1.12, z)), .13, flat("tornillo", (.4, .4, .42), .3, metal=.9), 6)
    ON, OFF, LV, CH = flat("si", (.10, 1, .30), emit=9), flat("no", (1, .06, .03), emit=7), flat("palanca", (.62, .63, .66), .22, metal=.95), flat("bola", (.55, .03, .02), .3)
    for u, v, on in P["toggles"]:
        x, z = at(u, v); cyl(Vector((x, 1.24, z)), Vector((x, 1.08, z)), .30, DK, 24); cyl(Vector((x, 1.12, z)), Vector((x, .98, z)), .19, LV, 6); e = Vector((x, .45, z + (.44 if on else -.44))); cyl(Vector((x, 1.05, z)), e, .085, LV, 14); bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=e); bpy.context.object.data.materials.append(CH); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, location=(x + .58, 1.2, z)); bpy.context.object.data.materials.append(ON if on else OFF)
    for u, v, f_ in P["knobs"]:
        x, z = at(u, v); cyl(Vector((x, 1.24, z)), Vector((x, .72, z)), .52, DK, 28); cyl(Vector((x, .74, z)), Vector((x, .68, z)), .46, LV, 28); a = math.radians(225 - 270 * f_); cyl(Vector((x + math.cos(a) * .12, .66, z + math.sin(a) * .12)), Vector((x + math.cos(a) * .42, .66, z + math.sin(a) * .42)), .045, flat("marca", (1, .85, .3), emit=3), 8)
    e, o = put("arms_cyber", 0, 0, 0); e.rotation_euler = (math.radians(k("ax", 0.)), math.radians(k("ay", -12.)), math.radians(k("az", 0.))); e.location = (k("hx", 5.95), k("hy", -1.6), k("hz", -10.45)); e.scale = (k("hs", 1.3),) * 3
    light((-6, -8, 13), (X, 1, 6), 3600, (1, .95, .88), 2.5); light((10, -7, 10), (X + 2, 0, 5), 2400, (.55, .62, 1), 3); light((X, 2, 14), (X, 1, 5), 1200, (1, .75, .4), 3); light((-9, 1, 4), (X, 2, 6), 900, (.5, .45, 1), 3)
def S_one():
    """una pieza o personaje solos, fondo transparente (guia PDF): pieza=nombre [top=1 rz= tz= ortho=]"""
    n, top = K["pieza"], k("top", 0.); CAM.update(ortho=k("ortho", 11.)); cam(tx=0, tz=0 if top else k("tz", 5.), dist=30, el=89.9 if top else k("el", 6.), f=0); CAM["tz"] = 0 if top else k("tz", 5.); world((.6, .64, .7), .45); put(n, 0, 0, k("rz", -25.) , z=0)
    light((-7, -9, 13), (0, 0, 5), 3200, WHITE, 3); light((9, -6, 9) if not top else (8, 6, 12), (0, 0, 4), 1900, (.75, .87, 1), 4); light((3, 8, 13), (0, 0, 6), 1800, (1, .85, .65), 3)
SETS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("S_")}
