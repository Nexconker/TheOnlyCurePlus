"""Contextos. blender -b -P hero_art/render_ctx.py -- salida.png tam muestras escena=amp|mil|saw|snow [clave=valor]"""
import os
T_ = os.path.dirname(os.path.abspath(__file__)); s_ = open(os.path.join(T_, "render_hero.py"), encoding="utf-8").read()
s_ = s_[:s_.index('hero, hobs = load("hero"')].replace('"axe": .35}', '"axe": .35, "gun": .42}').replace('.75 if "cyber" not in tex', '.75 if "cyber" not in tex and "chainsaw" not in tex')
exec(compile(s_, os.path.join(T_, "render_hero.py"), "exec"))
E_ = K["escena"]; random.seed(k("seed", 5))
CAM = dict(amp=dict(az=-16., el=2., dist=10.2, lens=46., tx=.3, tz=6.55), mil=dict(az=-24., el=-7., dist=11.8, lens=38., tx=.3, tz=6.7),
           saw=dict(az=-14., el=-9., dist=14.6, lens=36., tx=-1.5, tz=6.9), snow=dict(az=-24., el=-2., dist=13., lens=40., tx=.2, tz=6.2),
           arm=dict(az=0., el=-9., dist=6.9, lens=50., tx=.12, tz=9.1))['arm']
for q, v in CAM.items(): CAM[q] = k(q, v)
AZ = math.radians(CAM["az"])
def cf(x, y, z=0): return (x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) + y * math.cos(AZ), z)
import numpy as np
from mathutils import Matrix
Z = json.load(open(os.path.join(SRC, "armlow%s.json" % K.get("mod", "")))); ROLL = math.radians(k("roll2", 24.)); ORG = Vector((0, 0, 10.9)); B = {"Bip01_R_Hand": [0, 0, 10.25]}; PX = k("px", 2.0)
srgb = lambda c: tuple(((x / 255 + .055) / 1.055) ** 2.4 for x in c)
# tonos sacados de la textura cyberArm.png del mod: 4 tonos planos por material, repartidos en pixeles
TONE = dict(white=[(186, 184, 177), (203, 202, 195), (212, 211, 204), (222, 221, 214)], white2=[(160, 161, 160), (174, 175, 173), (182, 183, 181), (192, 193, 190)], black=[(20, 20, 22), (27, 27, 30), (33, 33, 36), (42, 42, 46)], dark=[(50, 52, 57), (60, 62, 67), (68, 70, 76), (82, 85, 92)], gold=[(160, 116, 38), (188, 142, 48), (200, 154, 58), (222, 180, 84)], wooda=[(168, 124, 78), (186, 142, 92), (198, 154, 102), (212, 170, 118)], woodb=[(140, 98, 60), (158, 113, 70), (170, 124, 78), (186, 140, 92)], woodc=[(112, 76, 46), (130, 90, 55), (142, 100, 62), (158, 114, 74)], tape=[(140, 144, 148), (156, 160, 164), (168, 172, 176), (190, 194, 198)], rope=[(168, 140, 92), (188, 160, 108), (202, 174, 122), (218, 192, 142)], rope2=[(150, 122, 78), (170, 142, 94), (184, 156, 106), (200, 174, 124)], burn=[(48, 30, 20), (54, 34, 22), (58, 38, 25), (64, 42, 28)], hose=[(176, 124, 20), (204, 146, 26), (220, 162, 34), (238, 186, 60)], steel=[(146, 149, 154), (164, 167, 172), (176, 179, 184), (196, 199, 204)], iron=[(44, 45, 49), (55, 57, 61), (64, 66, 71), (80, 82, 88)], brass=[(128, 92, 40), (152, 112, 52), (168, 126, 62), (192, 150, 80)], chrome=[(186, 190, 196), (200, 204, 210), (212, 216, 220), (226, 230, 234)], red=[(112, 22, 18), (138, 28, 22), (152, 34, 27), (176, 48, 38)], leather=[(66, 42, 29), (84, 54, 37), (97, 63, 43), (116, 78, 54)], olive=[(66, 74, 38), (78, 88, 46), (90, 100, 54), (104, 114, 66)])
def pix(kind):
    m = bpy.data.materials.new("p_" + kind); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = dict(gold=.45, steel=.46, iron=.5, brass=.42, chrome=.22).get(kind, .62); b.inputs["Metallic"].default_value = dict(gold=.35, steel=.18, iron=.3, brass=.4, chrome=.75).get(kind, 0); b.inputs["Specular IOR Level"].default_value = .35
    uv = node(nt, "ShaderNodeUVMap"); sn = node(nt, "ShaderNodeVectorMath", operation="SNAP"); L(uv.outputs[0], sn.inputs[0]); sn.inputs[1].default_value = (PX, PX, PX); mp = node(nt, "ShaderNodeMapping"); L(sn.outputs[0], mp.inputs[0]); mp.inputs["Scale"].default_value = (.028, .34, 1) if kind.startswith("wood") else (.4, .12, 1) if kind.startswith("rope") else (.045, .10, 1)
    n = node(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 3; L(mp.outputs[0], n.inputs["Vector"]); r = node(nt, "ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; el = r.color_ramp.elements; T_ = TONE[kind]
    el[0].position = 0; el[0].color = (*srgb(T_[0]), 1); el[1].position = .40; el[1].color = (*srgb(T_[1]), 1)
    for p_, c_ in ((.52, T_[2]), (.64, T_[3])): q_ = el.new(p_); q_.color = (*srgb(c_), 1)
    L(n.outputs[0], r.inputs[0]); col = r.outputs[0]
    if kind in ("white", "white2", "gold", "dark", "steel", "iron", "brass", "leather", "wooda", "woodb", "woodc"):     # rayones y desconchones de pixel
        mp2 = node(nt, "ShaderNodeMapping"); L(sn.outputs[0], mp2.inputs[0]); mp2.inputs["Scale"].default_value = (.06, .5, 1); mp2.inputs["Location"].default_value = (31, 7, 0); n2 = node(nt, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1; n2.inputs["Detail"].default_value = 2; L(mp2.outputs[0], n2.inputs["Vector"])
        g = node(nt, "ShaderNodeMath", operation="GREATER_THAN"); L(n2.outputs[0], g.inputs[0]); g.inputs[1].default_value = k("wear", .69) if kind != "steel" else .655; mx = node(nt, "ShaderNodeMix", data_type="RGBA"); L(g.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(dict(white=(128, 127, 124), white2=(110, 110, 110), gold=(96, 72, 34), dark=(112, 115, 122), steel=(126, 82, 54), iron=(104, 68, 46), brass=(96, 72, 36), leather=(110, 80, 60), wooda=(122, 82, 48), woodb=(98, 64, 38), woodc=(80, 52, 32))[kind]), 1); col = mx.outputs[2]
    L(col, b.inputs["Base Color"]); bv = node(nt, "ShaderNodeBevel"); bv.inputs["Radius"].default_value = .006; bv.samples = 6; L(bv.outputs[0], b.inputs["Normal"]); return m
def axemat(tex):
    m = bpy.data.materials.new("hacha"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t = node(nt, "ShaderNodeTexImage"); t.image = bpy.data.images.load(tex); t.interpolation = "Closest"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; b.inputs["Specular IOR Level"].default_value = .4
    bv = node(nt, "ShaderNodeBevel"); bv.inputs["Radius"].default_value = .006; bv.samples = 6; nt.links.new(bv.outputs[0], b.inputs["Normal"]); return m
MQ = {}; hobs = []; base_ = Matrix.Translation(ORG) @ Matrix.Rotation(-ROLL, 4, "Y")
def mat_of(grp):
    if grp == "hand": return base_
    F_, o_ = (Z["Ff"], Z["WC"]) if grp == "fore" else (Z["Fa"], Z["HO"]); F_ = np.array(F_); return base_ @ Matrix([[*F_.T[i], o_[i] / 100] for i in range(3)] + [[0, 0, 0, 1]])
for j_, e in enumerate(Z["parts"]):
    v = np.array(e["v"]); me = bpy.data.meshes.new(e["name"]); me.from_pydata((v / 100).tolist(), [], e["f"]); me.update(); uv = me.uv_layers.new(name="uv")
    if e["uv"]:
        for p in me.polygons:
            for li in p.loop_indices: u = e["uv"][me.loops[li].vertex_index]; uv.data[li].uv = (u[0], 1 - u[1])
    bm = bmesh.new(); bm.from_mesh(me)
    if e["mat"] == "axe": bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if not e["uv"]:                                      # uv por cara en mm: pixeles alineados con el canto mas largo
        uv = me.uv_layers[0]
        for p in me.polygons:
            P_ = [me.vertices[i].co * 100 for i in p.vertices]; ed = max(((P_[(i + 1) % len(P_)] - P_[i]) for i in range(len(P_))), key=lambda q: q.length).normalized(); w_ = p.normal.cross(ed); ox, oy = (p.index * 37 + j_ * 113) % 400, (p.index * 91 + j_ * 57) % 400
            for li, q in zip(p.loop_indices, P_): uv.data[li].uv = ((q - P_[0]).dot(ed) + ox, (q - P_[0]).dot(w_) + oy)
    o = bpy.data.objects.new("lo_" + e["name"], me); sc.collection.objects.link(o); o.matrix_world = mat_of(e["grp"])
    if e["mat"] not in MQ: MQ[e["mat"]] = axemat(e["tex"]) if e["mat"] == "axe" else pix(e["mat"])
    me.materials.append(MQ[e["mat"]]); hobs.append(o)
HC = bpy.data.collections.new("solo_heroe")
for o in hobs: HC.objects.link(o)
def light(loc, target, en, col, size, solo=False, vol=False, kind="AREA", ang=40, world=False):
    if not world: loc, target = cf(*loc), cf(*target)
    d = bpy.data.lights.new("l", kind); d.energy = en; d.color = col
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    if kind == "SPOT": d.spot_size = math.radians(ang); d.spot_blend = .35
    o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = loc; o.visible_volume_scatter = vol; o.visible_camera = False
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if solo: o.light_linking.receiver_collection = HC
    return o
def flat(name, col, rough=.9, emit=0, noise=0, scale=2.0, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if noise:
        co = node(nt, "ShaderNodeTexCoord"); n = node(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10; nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        r = node(nt, "ShaderNodeMix", data_type="RGBA"); r.inputs[6].default_value = (*[c * (1 - noise) for c in col], 1); r.inputs[7].default_value = (*[min(1, c * (1 + noise)) for c in col], 1)
        nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[2], b.inputs["Base Color"]); bu = node(nt, "ShaderNodeBump"); bu.inputs["Distance"].default_value = .06; nt.links.new(n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
    return m
DARK = flat("silueta", (.01, .01, .012))
def box(x, y, z, sx, sy, sz, m=None, ry=0, rz=0, rx=0, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=cf(x, y, zmin + z), rotation=(rx, ry, AZ + rz)); q = bpy.context.object; q.scale = (sx, sy, sz); q.data.materials.append(m or DARK)
    if bev: bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = q.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    return q
def cyl(a, b, r, m=None, v=16):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=v); q = bpy.context.object; q.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); q.data.materials.append(m or DARK); return q
def fog(dens, y0=6, col=(1, 1, 1), depth=106, noise=True, h=50, w=170):
    bpy.ops.mesh.primitive_cube_add(size=1, location=cf(0, y0 + depth / 2, h / 2 + zmin), rotation=(0, 0, AZ)); f = bpy.context.object; f.scale = (w, depth, h)
    m = bpy.data.materials.new("niebla"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = node(nt, "ShaderNodeOutputMaterial"); v = node(nt, "ShaderNodeVolumeScatter"); v.inputs["Anisotropy"].default_value = .5; v.inputs["Color"].default_value = (*col, 1); v.inputs["Density"].default_value = dens
    if noise:
        co = node(nt, "ShaderNodeTexCoord"); mp = node(nt, "ShaderNodeMapping"); L(co.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (w, depth, h * 1.6)
        n = node(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .07; n.inputs["Detail"].default_value = 5; L(mp.outputs[0], n.inputs["Vector"])
        r = node(nt, "ShaderNodeMapRange"); L(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .35; r.inputs[2].default_value = .68; r.inputs[3].default_value = dens * .35; r.inputs[4].default_value = dens * 1.9; L(r.outputs[0], v.inputs["Density"])
    L(v.outputs[0], o.inputs["Volume"]); f.data.materials.append(m)
def world(col, st):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
def ground(col, wet, lo=.46, hi=.56):
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 40, zmin)); g = bpy.context.object; m = flat("suelo", col, .8, noise=.7, scale=5); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if wet:
        co = node(nt, "ShaderNodeTexCoord"); n = node(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .22; nt.links.new(co.outputs["Object"], n.inputs["Vector"]); r = node(nt, "ShaderNodeMapRange"); nt.links.new(n.outputs[0], r.inputs[0])
        r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; r.inputs[3].default_value = .07; r.inputs[4].default_value = .7; nt.links.new(r.outputs[0], b.inputs["Roughness"])
    g.data.materials.append(m); return g
def horde(spots, names=("zed0", "zed1", "zed2", "zed3", "zed4"), face=True):
    zs = [load(n) for n in names]; bpy.context.view_layer.update(); zm = [min(cn[2] for o in z[1] for cn in o.bound_box) for z in zs]
    for j, sp in enumerate(spots):
        i = sp[2] if len(sp) > 2 else j % len(zs); e = bpy.data.objects.new("z", None); sc.collection.objects.link(e)
        for o in zs[i][1]: q = o.copy(); q.parent = e; sc.collection.objects.link(q)
        x, y = sp[:2]; X, Y, _ = cf(x, y); e.location = (X, Y, zmin - zm[i]); e.rotation_euler[2] = AZ - math.atan2(x, y + 2) + (sp[3] if len(sp) > 3 else random.uniform(-.35, .35))
    for z in zs:
        for o in z[1]: o.hide_render = True
def bits(n, col, emit, xr, yr, zr, smin, smax, stretch=(1, 1), avoid=3.6, tilt=.8):
    m = bpy.data.materials.new("p"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = node(nt, "ShaderNodeOutputMaterial"); e = node(nt, "ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = emit; nt.links.new(e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(0, 0, -99)); base = bpy.context.object; base.data.materials.append(m)
    for i in range(n):
        y = random.uniform(*yr); x = random.uniform(-xr, xr) * (1 + max(0, y) / 14)
        if y < 4 and abs(x) < avoid: continue
        q = base.copy(); sc.collection.objects.link(q); q.location = cf(x, y, zmin + random.uniform(*zr)); s = random.uniform(smin, smax); q.scale = (s, s, s * random.uniform(*stretch)); q.rotation_euler = [random.uniform(-tilt, tilt) for _ in range(3)]; q.visible_diffuse = False
def poles(l):
    for x, y in l: box(x, y, 9, .45, .45, 18); box(x, y, 16.6, 5, .28, .3); box(x, y, 15.2, 3.6, .28, .28)

if E_ in ("armg",):   # solo el brazo: contraluz rojo, humo y brasas
    zmin = B["Bip01_R_Hand"][2] - 9.6; COLD = K.get("bg") == "frio"; RD_ = (.045, .36, .40) if COLD else (1, .10, .035); world((.02, .022, .03), .5); fog(k("fog", .022), y0=4.5, h=70)
    tc = Vector(B["Bip01_R_Hand"]); tx_, ty_ = tc.x * math.cos(AZ) + tc.y * math.sin(AZ), -tc.x * math.sin(AZ) + tc.y * math.cos(AZ); CAM["tx"] += tx_; H_ = tc.z
    light((tx_, 55, H_ + k("bz", -1.5)), (tx_, 0, H_), k("back", 17000.), RD_, 16, vol=True)
    light((tx_ - 9, 3.5, H_ + 4), (tx_, 0, H_ - 1), k("riml", 5200.), (.38, .74, 1), 3.5, solo=True); light((tx_ + 9, 5, H_ + 2), (tx_, 0, H_ - 1), k("rimr", 5200.), (1, .50, .20) if COLD else (1, .20, .07), 3.5, solo=True)
    light((tx_ - 5, -11, H_ + 3), (tx_, 0, H_ - .5), k("key", 1500.), (1, .93, .82) if COLD else (.92, .96, 1), 3, solo=True); light((tx_ + 6, -9, H_ - 4), (tx_, 0, H_ - 1), k("fill", 260.), (1, .72, .5) if COLD else (1, .5, .35), 4, solo=True)
    horde([(tx_ + a, b) for a, b in ((-7, 21), (6.4, 20), (-12, 27), (11.5, 26), (2.6, 31), (-4.4, 33), (16, 33), (-17, 35), (8, 38), (-9, 41))] if k("horde", 1) else [])
    bits(k("embers", 200), (1, .25, .04), 14, 7, (-3, 22), (2, 16), .005, .018, (1.5, 5), avoid=1.2)
    CAM["tz"] = CAM["tz"] - 9 + H_ - zmin
elif E_ == "amp":      # sotano: serrucho, lampara colgante, sombras en la ventana
    world((.05, .08, .09), .5); WALL = flat("pared", (.10, .115, .10), .85, noise=.45, scale=.7); WOOD = flat("madera", (.17, .085, .04), .55, noise=.5, scale=2.2); MET = flat("metal", (.3, .3, .32), .35, metal=.9); CLOTH = flat("trapo", (.62, .58, .5), .95, noise=.06, scale=2)
    wy, wx, wz, ww, wh = 9.0, k("wx", 4.0), 8.7, 8.4, 5.2
    box(wx - ww / 2 - 15, wy, 9, 30, .5, 18, WALL); box(wx + ww / 2 + 15, wy, 9, 30, .5, 18, WALL); box(wx, wy, (wz - wh / 2) / 2, ww, .5, wz - wh / 2, WALL); box(wx, wy, wz + wh / 2 + 5, ww, .5, 10, WALL)
    for z in (wz - wh / 2, wz + wh / 2): box(wx, wy - .3, z, ww + .5, .5, .35, WOOD)
    for x in (wx - ww / 2, wx + ww / 2): box(x, wy - .3, wz, .35, .5, wh, WOOD)
    box(wx - .2, wy - .5, wz + .75, ww + 1.4, .22, .75, WOOD, ry=.10); box(wx + .1, wy - .55, wz - 1.05, ww + 1.4, .22, .75, WOOD, ry=-.07)
    ground((.05, .05, .05), False); fog(.03, y0=9.6, depth=30, noise=False, h=26, w=40)
    horde([(wx - 1.6, 12.2, 0, .1), (wx + 1.5, 12.8, 1, -.2), (wx + .1, 15.5, 2, .1), (wx + 3.6, 15, 4, 0), (wx - 3.8, 15.5, 3, 0), (wx - 3.2, 12.6, 4, .1), (wx + 3.3, 12.4, 2, -.1)])
    light((wx, 34, 12), (wx, 9, 8), k("back", 14000.), (1, .13, .04), 12, vol=True)
    tz = 5.72; box(.9, -1.95, tz - .14, 8.6, 3.0, .28, WOOD, bev=.04); [box(x, y, tz / 2, .35, .35, tz, WOOD) for x in (-3, 4.8) for y in (-3, -.7)]
    lamp = (k("lx", .5), k("ly", -2.6), k("lz", 11.2)); SHADE = flat("pantalla", (.05, .07, .06), .4, metal=.6)
    bpy.ops.mesh.primitive_cone_add(radius1=1.05, radius2=.22, depth=.75, location=cf(lamp[0], lamp[1], zmin + lamp[2]), vertices=40, end_fill_type="NOTHING"); bpy.context.object.data.materials.append(SHADE); cyl(cf(lamp[0], lamp[1], zmin + lamp[2] + .3), cf(lamp[0], lamp[1], zmin + 20), .03)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.24, location=cf(lamp[0], lamp[1], zmin + lamp[2] - .2)); bpy.context.object.data.materials.append(flat("bombilla", (1, .86, .62), emit=30))
    light((lamp[0], lamp[1], lamp[2] - .5), (lamp[0], lamp[1], 0), k("key", 1500.), (1, .84, .62), .35, kind="SPOT", ang=128)
    light((-7, -8, 6), (0, 0, 6), k("fill", 520.), (.45, .75, .85), 4); light((6, 5, 10), (0, 0, 7), k("rim", 900.), (1, .2, .07), 2.5, solo=True)
    # torniquete en el brazo, botella, vendas, cinturon
    u, f = Vector(B["Bip01_L_UpperArm"]), Vector(B["Bip01_L_Forearm"]); p = u.lerp(f, .62); d = (f - u).normalized(); STRAP = flat("correa", (.45, .05, .03), .6)
    cyl(p - d * .13, p + d * .13, k("strap", .37), STRAP, 28); cyl(p + Vector((-.3, -.42, -.05)), p + Vector((.3, -.42, .05)), .035, MET)
    g = flat("vidrio", (.18, .08, .02), .08); x0, y0 = 3.0, -1.5; cyl(cf(x0, y0, zmin + tz), cf(x0, y0, zmin + tz + 1.15), .3, g, 24); cyl(cf(x0, y0, zmin + tz + 1.1), cf(x0, y0, zmin + tz + 1.6), .1, g, 16); cyl(cf(x0, y0, zmin + tz + .3), cf(x0, y0, zmin + tz + .8), .31, CLOTH, 24)
    for x, y, r in ((-2.3, -1.6, .36), (-1.75, -2.3, .30), (3.9, -2.2, .34)): cyl(cf(x, y, zmin + tz), cf(x, y, zmin + tz + .42), r, CLOTH, 28)
elif E_ == "mil":    # puesto militar al amanecer: helicoptero con foco, sacos, alambre
    world((.05, .07, .05), .35); ground((.06, .055, .04), True, .42, .5); fog(k("fog", .02), y0=5, col=(.95, 1, .85)); OL = k("back", 42000.); GR = (.72, .85, .30)
    light((0, 60, 10), (0, 0, 7), OL, (1, .72, .28), 22, vol=True); light((-12, 5, 12), (0, 0, 6), 6500, (.55, 1, .75), 4, solo=True); light((12, 8, 9), (0, 0, 5), 4200, (1, .6, .2), 4, solo=True)
    light((-8, -13, 11), (0, 0, 6), k("key", 1700.), (1, .97, .88), 3.5, solo=True); light((-3.5, -9, 1.6), (.8, 0, 2.6), 420, (.85, .95, 1), 2, solo=True)
    hx, hy, hz = k("hx", 7.6), 30, 19                       # helicoptero (silueta) con foco
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=cf(hx, hy, zmin + hz)); q = bpy.context.object; q.scale = (3.4, 1.5, 1.45); q.rotation_euler = (0, .10, AZ); q.data.materials.append(DARK)
    box(hx + 5.2, hy, hz + .3, 7, .5, .55, ry=-.06); box(hx + 8.6, hy, hz + 1.4, .9, .2, 2.4, ry=.3); box(hx, hy, hz + 1.8, .35, .35, 1.1); box(hx, hy, hz + 2.35, 15, .4, .07, ry=.03, rz=.12); box(hx, hy, hz + 2.35, .4, 9, .07); box(hx - .3, hy - 1.2, hz - 1.9, 4.6, .16, .16)
    for dx in (-1.3, 1): box(hx + dx, hy - 1.1, hz - 1.4, .12, .12, 1.1)
    light((hx - 2.2, hy - 1, hz - 1.3), (-6.5, 21, 0), k("spot", 90000.), (.9, 1, .85), .25, kind="SPOT", ang=17, vol=True)
    SACK = flat("saco", (.16, .13, .085), .95, noise=.35, scale=3)
    for sx, y in ((-1, 7.5), (1, 8.5)):
        for r in range(3):
            for i in range(6 - r): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12, location=cf(sx * (4.6 + i * 1.75 + r * .85), y + random.uniform(-.1, .1), zmin + .42 + r * .7)); q = bpy.context.object; q.scale = (1.0, .62, .44); q.rotation_euler = (0, 0, AZ + random.uniform(-.1, .1)); q.data.materials.append(SACK)
    s2 = load("ctx_mil2")
    for x, y, rz in ((-7.6, 13, .5), (9.4, 14.5, -.35), (-13.5, 19, .3)):
        e = bpy.data.objects.new("s", None); sc.collection.objects.link(e); X, Y, _ = cf(x, y); e.location = (X, Y, 0); e.rotation_euler[2] = AZ + math.pi + rz
        for o in s2[1]: q = o.copy(); q.parent = e; sc.collection.objects.link(q)
    for o in s2[1]: o.hide_render = True
    horde([(-4, 36), (3, 38), (-10, 40), (9, 42), (-17, 44), (15, 45), (0, 47), (-6, 50), (6, 52), (21, 50)]); box(-19, 30, 6, .8, .8, 12); box(-19, 30, 12.6, 4.5, 4.5, 2.6); box(-19, 30, 15, 5.4, 5.4, .4)
    bits(110, (1, .75, .35), 5, 9, (-4, 24), (.3, 15), .006, .018, (1, 2))
elif E_ == "saw":    # bosque de noche, luna, brazo motosierra
    world((.02, .035, .07), .5); ground((.018, .022, .02), True); fog(k("fog", .018), y0=6, col=(.8, .92, 1)); BL = (.22, .50, 1.0)
    light((k("mx", 3.5), 62, 15), (0, 0, 7), k("back", 52000.), BL, 18, vol=True); light((-12, 4, 11), (0, 0, 6), 7500, (.35, .65, 1), 4, solo=True); light((11, 8, 9), (0, 0, 6), 5200, (.35, .6, 1), 4, solo=True)
    light((-7, -12, 9), (-.5, 0, 6.5), k("key", 1900.), (1, .86, .7), 3.5, solo=True); light((-3.5, -9, 1.6), (0, 0, 3), 300, (.6, .8, 1), 2, solo=True)
    bpy.ops.mesh.primitive_circle_add(radius=k("mr", 13.), fill_type="NGON", vertices=96, location=cf(k("mx", 3.5) * 7, 108, zmin + k("mz", 46.)), rotation=(math.pi / 2, 0, AZ)); bpy.context.object.data.materials.append(flat("luna", (.62, .82, 1), emit=k("me", 40.)))
    for x, y, r in ((-8.5, 13, .55), (9.6, 15, .7), (-14, 20, .7), (14, 22, .6), (-5.5, 27, .5), (6.5, 30, .6), (-19, 28, .8), (20, 30, .8), (-10.5, 36, .6), (11.5, 38, .7), (-25, 38, .9), (27, 40, .9), (0.5, 42, .6), (-16, 45, .7), (17, 47, .8)):
        a0 = Vector(cf(x, y, zmin - .5)); tl = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 26)); cyl(a0, a0 + tl, r, None, 10)
        for h in range(7):
            q = a0 + tl * (.22 + h * .1); an = random.uniform(0, 6.28); L_ = random.uniform(1.8, 4.2); e_ = q + Vector((math.cos(an) * L_, math.sin(an) * L_, L_ * .55)); cyl(q, e_, r * .16, None, 6); cyl(e_, e_ + Vector((math.cos(an + .7) * L_ * .5, math.sin(an + .7) * L_ * .5, L_ * .4)), r * .08, None, 5)
    horde([(-6.8, 11, 5, .1), (6.4, 10.5, 6, .0), (-11, 17), (11.5, 18), (3.2, 20), (-3.6, 22), (15, 26), (-16, 25), (7, 29), (-8, 31), (1, 34), (19, 34), (-13, 38)], ("zed0", "zed1", "zed2", "zed3", "zed4", "ctx_lunge0", "ctx_lunge1"))
    bits(70, (.6, .8, 1), 2, 9, (-3, 24), (.3, 15), .005, .014, (1, 1))
elif E_ == "snow":   # carretera nevada: muleta, luz de tarde fria
    world((.13, .22, .40), k("sky", .5)); g = ground((.62, .68, .78), False); fog(k("fog", .02), y0=9, col=(.9, .95, 1), noise=False)
    light((-6, 60, 10), (0, 0, 6), k("back", 26000.), (1, .42, .17), 16, vol=True); light((-12, 6, 9), (0, 0, 6), 5200, (1, .55, .30), 3.5, solo=True); light((8, -11, 11), (0, 0, 6), k("key", 1100.), (.75, .87, 1), 5, solo=True); light((-9, -12, 7), (0, 0, 6), k("fill", 900.), (.85, .92, 1), 5, solo=True)
    poles([(-9.5, 20), (-12.5, 38), (-15.5, 58), (-18.5, 80)])
    for a_, b_ in (((-9.5, 20), (-12.5, 38)), ((-12.5, 38), (-15.5, 58)), ((-9.5, 20), (-6.5, 2))):
        for dx in (-2.3, 2.3):
            pr = Vector(cf(a_[0] + dx, a_[1], zmin + 16.8))
            for i in range(1, 13): t_ = i / 12; q = Vector(cf(a_[0] + (b_[0] - a_[0]) * t_ + dx, a_[1] + (b_[1] - a_[1]) * t_, zmin + 16.8 - 3.2 * t_ * (1 - t_) * 1.6)); cyl(pr, q, .035, None, 5); pr = q
    for x, y, h in ((13, 40, 13), (18, 44, 16), (24, 40, 12), (-24, 48, 15), (-30, 44, 13), (9, 58, 13), (30, 50, 17), (-9, 74, 12), (20, 66, 16)):
        for l_ in range(4): bpy.ops.mesh.primitive_cone_add(radius1=h * .26 * (1 - l_ * .2), radius2=0, depth=h * .42, location=cf(x, y, zmin + h * (.28 + l_ * .19)), vertices=14); bpy.context.object.data.materials.append(DARK)
    horde([(8.5, 34), (11.5, 39), (4.8, 44), (15, 47), (-5, 50), (8, 54)])
    RD = flat("rodada", (.20, .26, .38), .8, noise=.3)
    for i in range(30):
        y = 1.8 + i * 1.25; x = 1.2 + .004 * y * y; bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=cf(x + (.55 if i % 2 else 0), y, zmin + .01), segments=20, ring_count=10); q = bpy.context.object; q.scale = (.22, .42, .03) if i % 2 else (.10, .10, .03); q.rotation_euler[2] = AZ; q.data.materials.append(RD)
    bits(k("flakes", 620), (.95, .97, 1), 1.6, 9, (-6, 34), (.2, 18), .014, .045, (1, 1.5), avoid=2.2)
if E_ in ("saw",):
    tip = [o for o in hobs if "pros" in o.name][-1]; pt = max((tip.matrix_world @ v.co for v in tip.data.vertices), key=lambda p: (p - Vector(B["Bip01_R_Forearm"])).length)
    SP = flat("chispa", (1, .32, .05), emit=26); random.seed(3)
    for i in range(k("sparks", 170)):
        d = Vector((random.gauss(-.25, .55), random.gauss(-.1, .5), random.gauss(.35, .55))).normalized(); r0 = random.uniform(.05, 1.6) ** 1.2; p0 = pt + d * r0 + Vector((0, 0, -.12 * r0 * r0)); cyl(p0, p0 + (d + Vector((0, 0, -.25 * r0))) * random.uniform(.05, .34), random.uniform(.003, .008), SP, 5)
    light(tuple(pt + Vector((0, -.6, 0))), tuple(pt), 60, (1, .5, .15), .3, kind="POINT", world=True)
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = CAM["lens"]
el, di = math.radians(CAM["el"]), CAM["dist"]; t = Vector(cf(CAM["tx"], 0, zmin + CAM["tz"])); cam.location = t + Vector(cf(0, -di * math.cos(el), di * math.sin(el))); cam.location.z = max(cam.location.z, zmin + .5)
cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = di - .7; cd.dof.aperture_fstop = k("f", 3.0)
if K.get("matte"):
    for o in sc.objects:
        if o.type in ("MESH", "LIGHT") and o not in hobs: o.hide_render = True
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; c.use_denoising = False
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("LISTO", OUT)
