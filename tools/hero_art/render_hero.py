"""Cycles. blender -b -P hero_art/render_hero.py -- salida.png tam muestras [clave=valor...]
Coordenadas: (x, z, y)*10 = imagen del juego ya sin espejo (la derecha del personaje queda a la izquierda de la imagen)."""
import bpy, bmesh, sys, os, json, math, random
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SPP = os.path.abspath(a[0]), int(a[1]), int(a[2]); K = dict(x.split("=") for x in a[3:])
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(T, "out", "hero", "scene")
def k(n, d): return type(d)(K.get(n, d))
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
c = sc.cycles; c.device = "GPU"; c.samples = SPP; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.volume_bounces = 1
c.sample_clamp_indirect = 4
try: c.volume_step_rate = 2
except Exception: pass
W_, H_ = SIZE, int(SIZE * k("h", 1.0))
sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except TypeError: print([i.identifier for i in type(sc.view_settings).bl_rna.properties["look"].enum_items])
sc.view_settings.exposure = k("exp", 0.0)
sc.render.image_settings.file_format = "PNG"

def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for q, v in kw.items(): setattr(n, q, v)
    return n
MATS = {}
def material(tex, kind, alpha):
    key = (tex, kind)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L = nt.links.new
    t = node(nt, "ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True); t.interpolation = "Linear"
    L(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = {"body": .5, "cloth": .85, "leather": .36, "hair": .45, "pros": .3, "axe": .35}[kind]
    if kind == "body": b.inputs["Subsurface Weight"].default_value = .04; b.inputs["Subsurface Radius"].default_value = (.12, .05, .03)
    if kind in ("pros", "axe", "leather", "cloth"):
        # micro-relieve y variacion de brillo: la geometria es del juego, el material es de estudio
        co = node(nt, "ShaderNodeTexCoord"); no = node(nt, "ShaderNodeTexNoise"); L(co.outputs["Object"], no.inputs["Vector"])
        no.inputs["Scale"].default_value = {"pros": 9, "axe": 9, "leather": 14, "cloth": 60}[kind]; no.inputs["Detail"].default_value = 8
        mr = node(nt, "ShaderNodeMapRange"); L(no.outputs[0], mr.inputs[0]); r = b.inputs["Roughness"].default_value
        mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = r - .1; mr.inputs[4].default_value = min(1, r + .2)
        L(mr.outputs[0], b.inputs["Roughness"])
        bu = node(nt, "ShaderNodeBump"); bu.inputs["Strength"].default_value = .05 if kind in ("pros", "axe") else .25; bu.inputs["Distance"].default_value = .03
        L(no.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    if kind == "pros": b.inputs["Metallic"].default_value = .75 if "cyber" not in tex else .35; b.inputs["Coat Weight"].default_value = .3
    if kind == "axe": b.inputs["Metallic"].default_value = .4
    if alpha or kind == "hair":
        g = node(nt, "ShaderNodeMath", operation="GREATER_THAN"); g.inputs[1].default_value = .5
        L(t.outputs["Alpha"], g.inputs[0]); L(g.outputs[0], b.inputs["Alpha"])
    MATS[key] = m; return m
def load(name, sub=0):
    obs = []
    for i, e in enumerate(json.load(open(os.path.join(SRC, name + ".json")))):
        me = bpy.data.meshes.new(name); me.from_pydata([(v[0] * 10, v[2] * 10, v[1] * 10) for v in e["verts"]], [], e["faces"]); me.update()
        uv = me.uv_layers.new(name="uv")
        for p in me.polygons:
            for li in p.loop_indices: u = e["uvs"][me.loops[li].vertex_index]; uv.data[li].uv = (u[0], 1 - u[1])
        bm = bmesh.new(); bm.from_mesh(me)
        if e["kind"] != "pros": bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new("%s_%s%d" % (name, e["kind"], i), me); sc.collection.objects.link(o)
        me.materials.append(material(e["tex"], e["kind"], e.get("alpha")))
        if e["kind"] in ("pros", "axe"):
            bm = bmesh.new(); bm.from_mesh(me)
            for ed in bm.edges:
                if len(ed.link_faces) == 2 and ed.calc_face_angle(0) > math.radians(38): ed.smooth = False
            bm.to_mesh(me); bm.free()
        elif sub: s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub; s.boundary_smooth = "PRESERVE_CORNERS"
        obs.append(o)
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    for o in obs: o.parent = e
    return e, obs
hero, hobs = load("hero", k("sub", 0))
hero.rotation_euler[2] = math.radians(k("hrot", 0.0))
bpy.context.view_layer.update()
zmin = min((o.matrix_world @ Vector(cn)).z for o in hobs if "axe" not in o.name for cn in o.bound_box)
print("suelo", zmin)
# --- horda (en el marco de la camara: +y = hacia el fondo de la imagen)
AZ = math.radians(k("az", -14.0))
def cf(x, y, z=0): return (x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) + y * math.cos(AZ), z)
random.seed(k("seed", 5)); zs = [load("zed%d" % i, 1) for i in range(5)]
bpy.context.view_layer.update()
ZM = [min(cn[2] for o in z[1] for cn in o.bound_box) for z in zs]
spots = [(-7.2, 17), (7.0, 16), (-11.5, 21), (10.5, 20), (1.8, 25), (-3.2, 27), (15.5, 27), (-17, 29), (6.8, 31), (-9, 34), (12, 37), (-1, 38), (-22, 38), (21, 38), (3.8, 43), (-14, 44), (17, 46), (-6, 48)]
for j, (x, y) in enumerate(spots):
    e, obs = zs[j % 5]
    if j >= 5:
        e2 = bpy.data.objects.new("z", None); sc.collection.objects.link(e2)
        for o in obs:
            q = o.copy(); q.parent = e2; sc.collection.objects.link(q)
        e = e2
    X, Y, _ = cf(x, y); e.location = (X, Y, zmin - ZM[j % 5]); e.rotation_euler[2] = AZ - math.atan2(x, y) + random.uniform(-.35, .35); s = random.uniform(.95, 1.06); e.scale = (s, s, s)
# --- suelo mojado
bpy.ops.mesh.primitive_plane_add(size=260, location=(0, 40, zmin)); g = bpy.context.object
m = bpy.data.materials.new("asfalto"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L = nt.links.new
co = node(nt, "ShaderNodeTexCoord"); n1 = node(nt, "ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .22; n1.inputs["Detail"].default_value = 6
n2 = node(nt, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 7; n2.inputs["Detail"].default_value = 12
for n in (n1, n2): L(co.outputs["Object"], n.inputs["Vector"])
r1 = node(nt, "ShaderNodeMapRange"); L(n1.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = .46; r1.inputs[2].default_value = .56
r1.inputs[3].default_value = .06; r1.inputs[4].default_value = .62; L(r1.outputs[0], b.inputs["Roughness"])
cr = node(nt, "ShaderNodeMapRange"); L(n2.outputs[0], cr.inputs[0]); cr.inputs[3].default_value = .008; cr.inputs[4].default_value = .05; L(cr.outputs[0], b.inputs["Base Color"])
bu = node(nt, "ShaderNodeBump"); bu.inputs["Distance"].default_value = .12; mu = node(nt, "ShaderNodeMath", operation="MULTIPLY"); L(n2.outputs[0], mu.inputs[0]); L(r1.outputs[0], mu.inputs[1]); L(mu.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
g.data.materials.append(m)
# --- niebla
bpy.ops.mesh.primitive_cube_add(size=1, location=cf(0, 59, 25 + zmin), rotation=(0, 0, AZ)); f = bpy.context.object; f.scale = (170, 106, 50)
m = bpy.data.materials.new("niebla"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
o = node(nt, "ShaderNodeOutputMaterial"); v = node(nt, "ShaderNodeVolumeScatter"); v.inputs["Anisotropy"].default_value = .55
co = node(nt, "ShaderNodeTexCoord"); mp = node(nt, "ShaderNodeMapping"); L(co.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (170, 96, 80)
n = node(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .07; n.inputs["Detail"].default_value = 5; L(mp.outputs[0], n.inputs["Vector"])
r = node(nt, "ShaderNodeMapRange"); L(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .35; r.inputs[2].default_value = .68; fd = k("fog", .022)
r.inputs[3].default_value = fd * .35; r.inputs[4].default_value = fd * 1.9; L(r.outputs[0], v.inputs["Density"]); L(v.outputs[0], o.inputs["Volume"]); f.data.materials.append(m)
# --- luces
def light(kind, loc, target, en, col, size, vol=False, **kw):
    loc = cf(*loc); target = cf(*target)
    d = bpy.data.lights.new("l", kind); d.energy = en; d.color = col
    if kind == "AREA": d.size = size
    if kind == "SPOT": d.shadow_soft_size = size; d.spot_size = math.radians(kw.get("ang", 40)); d.spot_blend = .6
    ob = bpy.data.objects.new("l", d); sc.collection.objects.link(ob); ob.location = loc; ob.visible_volume_scatter = vol; ob.visible_camera = False
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return ob
HC = bpy.data.collections.new("solo_heroe")
for o in hobs: HC.objects.link(o)
def only(l): l.light_linking.receiver_collection = HC; return l
red = (1, .10, .035); cold = (.38, .74, 1.0)
light("AREA", (k("bx", 0.0), 62, k("bz", 9.0)), (0, 0, 7), k("back", 40000.0), red, 22, vol=True)
only(light("AREA", (12, 8, 9), (0, 0, 5), k("rimr", 5200.0), (1, .22, .08), 4))
only(light("AREA", (-12, 3.5, 12), (0, 0, 5), k("riml", 8000.0), cold, 4))
only(light("AREA", (k("kx", -8.0), k("ky", -13.0), k("kz", 11.0)), (0, 0, 6), k("key", 2600.0), (.92, .96, 1.0), 3.5))
only(light("AREA", (10, -14, 3), (0, 0, 4), k("fill", 500.0), (1, .55, .4), 8))
only(light("AREA", (-3.5, -9, 1.6), (.8, 0, 2.6), k("leg", 420.0), (.75, .88, 1), 2))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.02, .022, .03, 1); bg.inputs[1].default_value = .5
# --- pueblo en silueta y postes de la luz
sm = bpy.data.materials.new("silueta"); sm.use_nodes = True; sb = next(n for n in sm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); sb.inputs["Base Color"].default_value = (.01, .01, .012, 1); sb.inputs["Roughness"].default_value = .9
def box(x, y, z, sx, sy, sz, ry=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=cf(x, y, zmin + z), rotation=(0, ry, AZ)); q = bpy.context.object; q.scale = (sx, sy, sz); q.data.materials.append(sm); return q
def house(x, y, w, h, d=10):
    box(x, y, h / 2, w, d, h); r = w * .5 / math.cos(.6)
    for sgn in (-1, 1): box(x + sgn * w * .25, y, h + w * .25 * math.tan(.6), r * 1.12, d + 1, .35, sgn * .6)
    me = bpy.data.meshes.new("t"); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, w / 2 * math.tan(.6))], [], [(0, 1, 2)]); o = bpy.data.objects.new("t", me); sc.collection.objects.link(o); o.location = cf(x, y - d / 2, zmin + h); o.rotation_euler[2] = AZ; me.materials.append(sm)
house(-23, 50, 17, 11); house(25, 48, 16, 12); house(-46, 58, 22, 15); house(46, 60, 20, 14)
for x, y in ((-13.5, 33), (15, 40), (-10, 56)):
    box(x, y, 9, .45, .45, 18); box(x, y, 16.6, 5, .28, .3); box(x, y, 15.2, 3.6, .28, .28)
# --- brasas
em = bpy.data.materials.new("brasa"); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); o = node(nt, "ShaderNodeOutputMaterial"); e = node(nt, "ShaderNodeEmission"); e.inputs[0].default_value = (1, .25, .04, 1); e.inputs[1].default_value = 14; nt.links.new(e.outputs[0], o.inputs[0])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(0, 0, -99)); base = bpy.context.object; base.data.materials.append(em)
for i in range(k("embers", 150)):
    y = random.uniform(-4, 24); ex = random.uniform(-9, 9) * (1 + max(0, y) / 14)
    if y < 4 and abs(ex) < 3.6: continue
    q = base.copy(); sc.collection.objects.link(q); q.location = cf(ex, y, zmin + random.uniform(.3, 15))
    s = random.uniform(.007, .022); q.scale = (s, s, s * random.uniform(1.5, 5)); q.rotation_euler = [random.uniform(-.8, .8) for _ in range(3)]; q.visible_diffuse = False
# --- camara
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = k("lens", 40.0)
az, el, di = math.radians(k("az", -14.0)), math.radians(k("el", -4.0)), k("dist", 14.5); t = Vector((k("tx", 0.0), 0, zmin + k("tz", 5.4)))
cam.location = t + Vector((di * math.sin(az) * math.cos(el), -di * math.cos(az) * math.cos(el), di * math.sin(el)))
if cam.location.z < zmin + .5: cam.location.z = zmin + .5
cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.rotation_euler.rotate_axis("Z", math.radians(k("roll", 0.0)))
cd.dof.use_dof = True; cd.dof.focus_distance = k("fd", di - .6); cd.dof.aperture_fstop = k("f", 3.5)
if K.get("matte"):   # solo el heroe, para meter el titulo detras
    for o in sc.objects:
        if o.type in ("MESH", "LIGHT") and o not in hobs: o.hide_render = True
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; c.use_denoising = False
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("LISTO", OUT)
if K.get("save"): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(K["save"]))
