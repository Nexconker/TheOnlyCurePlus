"""Tarjetas del Workshop 3.6 en el estilo de la portada. blender -b -P ws_art/render_ws36.py -- salida.png ancho muestras escena=X [clave=valor] [matte=1]"""
import os
T_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s_ = open(os.path.join(T_, "hero_art", "render_hero.py"), encoding="utf-8").read()
s_ = s_[:s_.index('hero, hobs = load("hero"')].replace('"axe": .35}', '"axe": .35, "gun": .42}').replace('os.path.join(T, "out", "hero", "scene")', 'os.path.join(T, "out", "ws36", "scene")').replace('t.interpolation = "Linear"', 't.interpolation = "Closest" if kind == "pros" else "Linear"')
s_ = s_.replace('.75 if "cyber" not in tex else .35', '.45 if any(q in tex for q in ("mechLeg", "normalArm", "hookArm", "knifeArm")) else .0').replace('{"body": .5, "cloth": .85, "leather": .36, "hair": .45, "pros": .3', '{"body": .5, "cloth": .85, "leather": .36, "hair": .45, "pros": .42').replace('p.use_smooth = True', 'p.use_smooth = e["kind"] != "pros"')
s_ = s_.replace("    if key in MATS: return MATS[key]", "    if key in MATS: return MATS[key]\n    if kind == 'eyes':\n        m = bpy.data.materials.new(kind); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.4, 0, 0, 1); b.inputs['Emission Color'].default_value = (1, .035, .015, 1); b.inputs['Emission Strength'].default_value = 26; MATS[key] = m; return m", 1)
exec(compile(s_, os.path.join(T_, "hero_art", "render_hero.py"), "exec"))
E_ = K["escena"]; random.seed(k("seed", 5)); AZ = 0.; zmin = 0.; hobs = []; CAM = dict(az=0., el=2., dist=20., lens=50., tx=0., tz=5.5, f=3.)
HC = bpy.data.collections.new("solo_heroe")
c_ = open(os.path.join(T_, "hero_art", "render_ctx.py"), encoding="utf-8").read()
exec(compile("def cf(" + c_.split("def cf(", 1)[1].split("\nhero, hobs", 1)[0], "ctx1", "exec")); exec(compile("def light(" + c_.split("\ndef light(", 1)[1].split('\nif E_ in ("arm"', 1)[0], "ctx2", "exec"))
def put(name, x=0, y=0, rot=0, z=0, s=1.0, hero=True):
    """personaje en (x, y) girado 'rot' grados; devuelve el objeto padre"""
    e, obs = load(name); e.location = (*cf(x, y)[:2], z); e.rotation_euler[2] = AZ + math.radians(rot); e.scale = (s, s, s)
    if hero:
        for o in obs: HC.objects.link(o); hobs.append(o)
    return e, obs
def cam(**kw):
    global AZ
    CAM.update(kw)
    for q in CAM: CAM[q] = float(K.get(q, CAM[q]))
def look(back, rim_l, rim_r, key, en=20000., bw=20, kd=1., fogd=.02, by=60, bz=8, wc=(.03, .035, .045), kp=(-8, -13, 10), fill=.35):
    """contraluz de color en la niebla + dos contornos + luz principal"""
    world(wc, .5); fog(k("fog", fogd), y0=7); light((0, by, bz), (0, 0, 6), k("back", en), back, bw, vol=True)
    light((-15, 5, 11), (0, 0, 6), 7000, rim_l, 4, solo=True); light((15, 6, 10), (0, 0, 6), 7000, rim_r, 4, solo=True)
    light(kp, (0, 0, 5.5), 2900 * k("kd", kd), key, 5, solo=True); light((9, -13, 5), (0, 0, 5), 2900 * kd * fill, key, 6, solo=True)
exec(compile(open(os.path.join(T_, "ws_art", "sets36.py"), encoding="utf-8").read(), "sets36.py", "exec")); SETS[E_]()
cd = bpy.data.cameras.new("c"); cam_ = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam_); sc.camera = cam_; cd.lens = CAM["lens"]
el, di = math.radians(CAM["el"]), CAM["dist"]; t = Vector((CAM["tx"], 0, CAM["tz"])); a_ = math.radians(CAM["az"]); cam_.location = t + Vector((-di * math.cos(el) * math.sin(-a_), -di * math.cos(el) * math.cos(a_), di * math.sin(el))); cam_.location.z = max(cam_.location.z, .4)
cam_.rotation_euler = (t - cam_.location).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = CAM["f"] > 0; cd.dof.focus_distance = CAM.get("fd", di); cd.dof.aperture_fstop = CAM["f"] or 8
if CAM.get("ortho"): cd.type = "ORTHO"; cd.ortho_scale = CAM["ortho"]
W_ = SIZE; sc.render.resolution_y = int(SIZE * k("h", .5625))
if K.get("matte"):
    for o in sc.objects:
        if o.type in (("MESH",) if K["matte"] == "2" else ("MESH", "LIGHT")) and o not in hobs: o.hide_render = True
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; c.use_denoising = False
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("LISTO", OUT)
