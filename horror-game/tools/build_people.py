"""Blender: turn Blender Studio's CC0 base bodies into the game's characters (aged, dressed, rigged, animated).
python3 build_people.py pell|ines [--shot]"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise, kdtree
from blib import material, defmat, ASSETS, HERE
WHO = sys.argv[1]; PELL = WHO == "pell"; SEX = "male" if PELL else "female"
OUT = f"{ASSETS}/people"; os.makedirs(OUT, exist_ok=True); rnd = random.Random(5)
defmat("shirt", "rough_linen", .35, (.78, .74, .64), .95); defmat("cardigan", "poly_wool_herringbone", .22, (.30, .29, .17), .98); defmat("trousers", "poly_wool_herringbone", .25, (.17, .16, .16), .95)
defmat("tie", "floral_jacquard", .3, (.5, .12, .1), .7); defmat("shoe", None, 1, (.035, .022, .016), .3); defmat("jumper", "poly_wool_herringbone", .3, (.42, .22, .16), .98); defmat("jeans", "hessian_230", .15, (.13, .17, .26), .95)
defmat("sclera", None, 1, (.62, .56, .48), .08); defmat("iris", None, 1, (.22, .3, .34) if PELL else (.16, .09, .04), .05); defmat("pupil", None, 1, (.005, .005, .005), .04); defmat("hair", None, 1, (.33, .32, .3) if PELL else (.035, .022, .016), .55); defmat("button", None, 1, (.08, .05, .03), .3); defmat("skin_plain", None, 1, (.40, .255, .2) if PELL else (.36, .2, .15), .6); defmat("mouth", None, 1, (.05, .015, .012), .5)

bpy.ops.wm.open_mainfile(filepath=f"{HERE}/_src/human/human_base_meshes_bundle.blend")
src = bpy.data.objects[f"GEO-body_{SEX}_realistic"]; eyes = [bpy.data.objects[f"GEO-body_{SEX}_realistic.eye.{s}"] for s in "LR"]
scn = bpy.data.scenes.new("game"); bpy.context.window.scene = scn; base = src.location.copy()
for o in [src] + eyes:
    scn.collection.objects.link(o)
    if o.parent is None: o.location -= base
bpy.context.view_layer.update()
me = src.data; co = np.array([v.co for v in me.vertices]); H = co[:, 2].max(); K = H / 1.68
ec = [np.mean([(o.matrix_world @ v.co)[:] for v in o.data.vertices], 0) for o in eyes]; EX, EY, EZ = abs(ec[0][0]), ec[0][1], ec[0][2]
# ---- ageing, relative to the eye line so it fits both heads
def bump(c, at, sig, d, mirror=True):
    for s in ((1, -1) if mirror and at[0] else (1,)):
        p = np.array([at[0] * s, EY - .02 + at[1], EZ + at[2]]); w = np.exp(-((c - p) ** 2).sum(1) / (2 * sig ** 2))[:, None]; c += w * np.array([d[0] * s, d[1], d[2]])
def age(c):
    if PELL:
        for a in (((.052, .032, -.052), .019, (-.0095, .004, 0)), ((.066, .05, .03), .02, (-.006, 0, 0)), ((.031, .004, -.019), .009, (0, -.0035, -.001)), ((.034, .008, .014), .009, (0, .004, .001)), ((.036, -.004, .026), .012, (0, -.004, -.003)), ((.041, .01, -.078), .012, (.004, -.002, -.005)),
                  ((.026, .0, -.079), .007, (.001, .001, .004)), ((.05, .02, -.022), .012, (.003, -.003, .002))): bump(c, *a)
        bump(c, (0, -.035, -.036), .012, (0, -.007, -.006), False); bump(c, (0, -.02, -.012), .010, (0, -.004, 0), False); bump(c, (0, 0, -.118), .015, (0, -.005, -.003), False)
        ear = np.exp(-(((abs(c[:, 0]) - .083) / .014) ** 2 + ((c[:, 1] + .035) / .03) ** 2 + ((c[:, 2] - EZ + .025) / .035) ** 2))[:, None]; c += ear * np.stack([np.sign(c[:, 0]) * .006, c[:, 0] * 0 + .002, (c[:, 2] - EZ + .025) * .25], 1)
        nk = np.exp(-((c[:, 2] - (EZ - .16)) / .035) ** 2); c[:, 0] *= 1 - .13 * nk; c[:, 1] = c[:, 1] * (1 - .1 * nk) + .0 * nk
    else:
        for a in (((.05, .032, -.05), .018, (-.005, .002, 0)), ((.03, .004, -.018), .009, (0, -.002, 0))): bump(c, *a)
    return c
co = age(co); me.vertices.foreach_set("co", co.ravel()); me.update()
# ---- limbs
J = dict(hip=(.095, 0, .92), knee=(.158, -.004, .5), ankle=(.2, .05, .09), toe=(.235, -.09, .015), sh=(.165, .02, 1.375), elbow=(.292, .03, 1.1), wrist=(.385, -.055, .86), hand=(.425, -.12, .75)) if PELL else dict(hip=(.09, 0, .9), knee=(.128, .0, .485), ankle=(.165, .05, .085), toe=(.195, -.085, .015), sh=(.145, .02, 1.32), elbow=(.265, .035, 1.06), wrist=(.36, -.05, .83), hand=(.4, -.11, .72))
BONES = [("hips", (0, .01, .95), (0, .01, 1.05), None), ("spine", (0, .01, 1.05), (0, .03, 1.2), "hips"), ("chest", (0, .03, 1.2), (0, .035, 1.4), "spine"), ("neck", (0, .02, 1.42 if PELL else 1.36), (0, -.015, EZ - .06), "chest"), ("head", (0, -.015, EZ - .06), (0, -.02, H), "neck")]
for s, S in ((1, ".L"), (-1, ".R")):
    P = {k: (v[0] * s, v[1], v[2]) for k, v in J.items()}; BONES += [("shoulder" + S, (.03 * s, .02, J["sh"][2] + .01), P["sh"], "chest"), ("arm" + S, P["sh"], P["elbow"], "shoulder" + S), ("fore" + S, P["elbow"], P["wrist"], "arm" + S), ("hand" + S, P["wrist"], tuple(np.array(P["wrist"]) * .45 + np.array(P["hand"]) * .55), "fore" + S), ("fing" + S, tuple(np.array(P["wrist"]) * .45 + np.array(P["hand"]) * .55), P["hand"], "hand" + S), ("thigh" + S, P["hip"], P["knee"], "hips"), ("shin" + S, P["knee"], P["ankle"], "thigh" + S), ("foot" + S, P["ankle"], P["toe"], "shin" + S)]
arm = bpy.data.armatures.new("rig"); rig = bpy.data.objects.new(WHO, arm); scn.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for n, a, b, p in BONES: e = arm.edit_bones.new(n); e.head, e.tail = a, b; e.roll = 0; e.parent = arm.edit_bones.get(p) if p else None
bpy.ops.object.mode_set(mode="OBJECT")
# ---- high mesh for baking skin
def dup(o, levels):
    m = o.modifiers.get("Multires") or o.modifiers[0]; m.levels = m.render_levels = levels; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); n = bpy.data.objects.new("body%d" % levels, nm); scn.collection.objects.link(n); return n
low, high = dup(src, 0), dup(src, 2)
for o in (low, high): o.data.materials.clear(); [setattr(p, "use_smooth", True) for p in o.data.polygons]
hc = np.array([v.co for v in high.data.vertices]); x, y, z = abs(hc[:, 0]), hc[:, 1] - EY + .02, hc[:, 2] - EZ; face = hc[:, 2] > EZ - .14
g = lambda a, b, c, s: np.exp(-((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) / (2 * s * s))
def fbm(sc, oc=4, off=0): return np.array([noise.fractal(Vector(v) * sc + Vector((off, 0, 0)), 1, 2, oc) for v in hc])
n1, n2 = fbm(14), fbm(55, 3, 9)
col = np.tile(np.array([.60, .42, .33] if PELL else [.60, .40, .30]), (len(hc), 1)); red = np.clip(g(0, -.03, -.035, .012) * 1.0 + g(.045, .01, -.035, .02) * .55 + g(.083, .06, -.03, .025) * .7 + np.clip(n1, 0, 1) * .3, 0, 1)[:, None]
col = col * (1 - red * .35) + np.array([.55, .23, .18]) * red * .35 * 1.2; dark = np.clip(g(.031, .0, -.014, .010) * .8 + g(.031, .005, .004, .014) * .55 + g(.05, .03, -.055, .018) * .3, 0, .85)[:, None]
col = col * (1 - dark) + np.array([.20, .11, .12]) * dark; lip = (g(.0, -.012, -.078, .009) + g(.014, -.008, -.078, .008))[:, None].clip(0, 1); col = col * (1 - lip * .55) + np.array([.38, .17, .15]) * lip * .55
if PELL:
    stub = (np.exp(-((z + .09) / .028) ** 2) * (y < .055) * (.7 + .5 * n2)).clip(0, 1)[:, None]; col = col * (1 - .30 * stub) + np.array([.30, .30, .31]) * .30 * stub; spots = np.clip((fbm(30, 3, 30) - .28) * 3, 0, 1)[:, None] * .38; col = col * (1 - spots) + np.array([.30, .17, .10]) * spots
hand = (hc[:, 2] < .9) & (x > .33); col[hand] *= .92; col *= (1 + .10 * n2 + .08 * n1)[:, None]
ca = high.data.color_attributes.new("skin", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.c_[col.clip(0, 1), np.ones(len(col))].ravel())
wr = np.zeros(len(hc))          # wrinkles as height
if PELL:
    wr += np.sin(z * 760 + 3 * n1) * np.exp(-((z - .052) / .017) ** 2) * (x < .05) * (y < .05) * 1.0
    for s in (0, .5, 1.0): wr += np.sin(np.arctan2(z + .004, x - .044) * 9 + s) * g(.057, .022, -.002, .011) * .8
    d = abs((x - .021) * .9 - (-z - .04) * .33) ; wr -= np.exp(-(d / .0022) ** 2) * (z < -.036) * (z > -.085) * (y < .03) * 3.0
    wr += np.sin((z + x * .3) * 900 + n2 * 4) * g(.031, .0, -.02, .009) * .7; wr += np.sin(x * 700 + n1 * 3) * np.exp(-((z + .15) / .03) ** 2) * (y < .1) * .5
wr += n2 * .35 + fbm(170, 2, 5) * .3; hn = np.array([v.normal for v in high.data.vertices]); high.data.vertices.foreach_set("co", (hc + hn * wr[:, None] * .00075).ravel()); high.data.update()
m = bpy.data.materials.new("bake"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "skin"; e = nt.nodes.new("ShaderNodeEmission"); q = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(a.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], q.inputs[0]); high.data.materials.append(m)
skin = bpy.data.materials.new("skin_" + WHO); skin.use_nodes = True; nt = skin.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .55; low.data.materials.append(skin); IM = {}
scn.render.engine = "CYCLES"; scn.cycles.samples = 1; bpy.ops.object.select_all(action="DESELECT"); high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
for kind, typ, cs in (("diff", "EMIT", "sRGB"), ("nor", "NORMAL", "Non-Color")):
    im = bpy.data.images.new(f"{WHO}_{kind}", 2048, 2048); im.colorspace_settings.name = cs; n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; nt.nodes.active = n; IM[kind] = n
    bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.02, margin=8)
    im.filepath_raw = f"{OUT}/{WHO}_{kind}.jpg"; im.file_format = "JPEG"; im.scale(1024, 1024) if kind == "none" else None; im.save(quality=88)
low.data.materials.append(material("skin_plain")); uvl = low.data.uv_layers["UVMap"].data
for p in low.data.polygons:
    u = [uvl[i].uv for i in p.loop_indices]; cx, cy = math.floor(sum(q.x for q in u) / len(u)), math.floor(sum(q.y for q in u) / len(u))
    if p.center.z > EZ - .19 and (cx or cy):
        for i in p.loop_indices: q = uvl[i].uv.copy(); uvl[i].uv = (q.x - cx, q.y - cy)
        u = [uvl[i].uv for i in p.loop_indices]
    p.material_index = 0 if all(-.001 <= q.x <= 1.001 and -.001 <= q.y <= 1.001 for q in u) else 1
nt.links.new(IM["diff"].outputs[0], b.inputs["Base Color"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(IM["nor"].outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
for k in IM: p = f"{OUT}/{WHO}_{k}.jpg"; cs = IM[k].image.colorspace_settings.name; IM[k].image = bpy.data.images.load(p); IM[k].image.colorspace_settings.name = cs
bpy.data.objects.remove(high)
# ---- skin weights
bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.parent_set(type="ARMATURE_AUTO")
gn = {g.index: g.name for g in low.vertex_groups}; W = [{gn[g.group]: g.weight for g in v.groups if g.weight > .01} for v in low.data.vertices]; print("## unweighted", sum(not w for w in W)); kd = kdtree.KDTree(len(W))
for i, v in enumerate(low.data.vertices): kd.insert(v.co, i)
kd.balance()
def bind(o, only=None):
    o.parent = rig; o.modifiers.new("Armature", "ARMATURE").object = rig
    for v in o.data.vertices:
        t = {}
        if only: t = {only: 1}
        else:
            for c, i, d in kd.find_n(v.co, 5):
                for k, w in W[i].items(): t[k] = t.get(k, 0) + w / (d + .004)
        s = sum(t.values())
        for k, w in t.items():
            if w / s > .02: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([v.index], w / s, "REPLACE")
# ---- clothes grown from the body
BODYF = [tuple(p.vertices) for p in low.data.polygons]; allv = [v.co.copy() for v in low.data.vertices]; alln = [v.normal.copy() for v in low.data.vertices]
def cloth(name, mat, keep, off, smooth, fold=.0, shape=None, thick=.004):
    bm = bmesh.new(); bm.from_mesh(low.data); bm.verts.ensure_lookup_table(); bm.verts.layers.deform.verify(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context="FACES"); bm.verts.layers.deform.active and bm.verts.layers.deform.remove(bm.verts.layers.deform.active)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        o = off(v.co) if callable(off) else off; f = noise.fractal(Vector((v.co.x * 9, v.co.y * 9, v.co.z * 5)), 1, 2, 3) + .6 * noise.noise(Vector((v.co.x * 30, v.co.y * 30, v.co.z * 14))); v.co += v.normal * (o + f * fold)
    if shape: [shape(v) for v in bm.verts]
    tile = 1.0; uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap"); from blib import MATS; tile = MATS[mat]["tile"]
    for f in bm.faces:
        f.smooth = True; f.material_index = 0; k = 0 if abs(f.normal.x) > abs(f.normal.y) else 1
        for l in f.loops: c = l.vert.co; l[uv].uv = ((c.y if k == 0 else c.x) / tile, c.z / tile)
    nm = bpy.data.meshes.new(name); bm.to_mesh(nm); bm.free(); nm.materials.clear(); nm.materials.append(material(mat)); o = bpy.data.objects.new(name, nm); scn.collection.objects.link(o)
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = -1; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="s"); bind(o); return o
ax = lambda c: abs(c.x); wr_, sh_ = J["wrist"], J["sh"]; armt = lambda c: c.x if False else ax(c); handy = lambda c: ax(c) > .3 and c.z < wr_[2] + (.035 if PELL else .02); neckz = EZ - (.15 if PELL else .17)
isarm = lambda c: ax(c) > .2 and c.z > .7 and ax(c) > .2 + (sh_[2] - c.z) * .30 or ax(c) > .27 and c.z > .7
if PELL:
    cloth("shirt", "shirt", lambda c: c.z > .93 and c.z < neckz + .02 and not isarm(c) or isarm(c) and not handy(c) and ax(c) > .34, .012, 12, .002)
    vneck = lambda c: c.y < -.02 and ax(c) < max(.018, (c.z - 1.08) * .30) and c.z < neckz + .1
    cloth("cardigan", "cardigan", lambda c: (c.z > .86 and c.z < neckz - .012 and not (isarm(c) and (ax(c) > wr_[0] - .02 or handy(c)))) and not vneck(c) and (isarm(c) or c.z > .86), lambda c: .021 + .006 * max(0, 1.1 - c.z) * 4 * (not isarm(c)), 10, .0045)
    cloth("trousers", "trousers", lambda c: c.z < 1.0 and c.z > .055 and not isarm(c) and not (ax(c) > .3), lambda c: .014 + .012 * max(0, 1 - c.z / .5), 14, .005)
    cloth("shoes", "shoe", lambda c: c.z < .085 and ax(c) < .34, .009, 8)
else:
    cloth("jumper", "jumper", lambda c: c.z > .84 and c.z < neckz and not handy(c), .017, 8, .005); cloth("jeans", "jeans", lambda c: c.z < .95 and c.z > .07 and not isarm(c) and ax(c) < .3, .008, 5, .003)
# hide the body under the clothes
bm = bmesh.new(); bm.from_mesh(low.data); vis = (lambda c: c.z > neckz - .045 or handy(c) and c.z > .6 or (not PELL and c.z < .1))
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not vis(f.calc_center_median())], context="FACES"); bm.to_mesh(low.data); bm.free()
# ---- eyes, hair, details
for o, c in zip(eyes, ec):
    n = bpy.data.objects.new("eye", o.data.copy()); scn.collection.objects.link(n); n.data.transform(o.matrix_world); n.data.materials.clear(); [n.data.materials.append(material(k)) for k in ("sclera", "iris", "pupil")]; R = max((v.co - Vector(c)).length for v in n.data.vertices)
    for p in n.data.polygons: ang = math.degrees((Vector(p.center) - Vector(c)).angle(Vector((0, -1, -.02)))); p.material_index = 2 if ang < 13 else 1 if ang < 31 else 0; p.use_smooth = True
    bind(n, "head")
def strands(pts, step, n, wid, name):
    v, f = [], []
    for p, nr, L in pts:
        q = p.copy(); d = None; ring = []
        for k in range(n + 1): dd = step(q, nr, k); side = dd.cross(nr).normalized() * wid * (1 - .6 * k / n); ring.append((q - side, q + side)); q = q + dd * (L / n)
        b0 = len(v)
        for a, b in ring: v += [a, b]
        f += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(n)]
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f + [t[::-1] for t in f] if False else f); m.materials.append(material("hair")); [setattr(p, "use_smooth", True) for p in m.polygons]; m.uv_layers.new(name="UVMap"); material("hair").use_backface_culling = False; o = bpy.data.objects.new(name, m); scn.collection.objects.link(o); return o
def nearest(q): c, i, d = kd.find(q); return allv[i], alln[i]
def scalp(c):
    yy, zz, xx = c.y - EY + .02, c.z - EZ, abs(c.x)
    if zz < -.05 or yy < .05: return False
    if PELL: return (zz < .058 + .02 * (yy > .13)) and (yy > .07 or zz > .0) and not (xx > .07 and zz < .0 and yy < .1)
    return zz > (.03 if yy < .07 else -.015 if yy < .1 else -.05)
fv = [i for i in range(len(allv)) if allv[i].z > EZ - .06 and (scalp(allv[i]) or (not PELL and allv[i].z - EZ > .058 and allv[i].y - EY > -.0))]
pts = []
for _ in range(1500 if PELL else 2600):
    i = rnd.choice(fv); p = allv[i] + Vector([rnd.uniform(-.005, .005) for _ in range(3)]); c, nr = nearest(p); pts.append((c + nr * .0015, nr, rnd.uniform(.018, .042) if PELL else rnd.uniform(.13, .19)))
if PELL:
    def step(q, nr, k): c, n = nearest(q); d = Vector((0, .55, -.8)) + Vector((math.copysign(.15, q.x), 0, 0)); d -= n * d.dot(n); return (d.normalized() + n * .16).normalized()
    bind(strands(pts, step, 3, .0016, "hair"), "head"); comb = [(allv[i] + alln[i] * .003, alln[i], .10) for i in [rnd.choice([j for j in range(len(allv)) if allv[j].z - EZ > .055 and allv[j].x > .045 and allv[j].y - EY > .02]) for _ in range(130)]]
    def step2(q, nr, k): c, n = nearest(q); d = Vector((-1, .35, .25)); d -= n * d.dot(n); return (d.normalized() - n * ((q - c).dot(n) - .003) * 40).normalized()
    bind(strands(comb, step2, 7, .0009, "combover"), "head"); br = []
    for s in (1, -1):
        for _ in range(110): t = rnd.random(); p = Vector((s * (.014 + .036 * t), EY - .035, EZ + .021 + .007 * math.sin(t * 2.6) + rnd.uniform(-.003, .003))); c, n = nearest(p); br.append((c + n * .001, n, rnd.uniform(.009, .016)))
    bind(strands(br, lambda q, n, k: (Vector((math.copysign(1, q.x), -.4, .35 - .4 * k)) - n * .0).normalized(), 3, .0007, "brows"), "head")
    import blib
    t = blib.Mesh("collar"); cz = neckz - .008
    for s in (1, -1): t.quad("shirt", [(s * .004, -.098, cz - .012), (s * .062, -.055, cz + .02), (s * .072, -.07, cz - .018), (s * .035, -.112, cz - .055)][::s]); t.quad("shirt", [(s * .004, -.098, cz - .012), (s * .062, -.055, cz + .02), (s * .072, -.07, cz - .018), (s * .035, -.112, cz - .055)][::-s])
    t.box("tie", (.026, .014, .03), (0, -.105, cz - .022), bevel=.006); o = t.obj(); scn.collection.objects.get(o.name) or scn.collection.objects.link(o); bind(o, "chest")
    def front(x, z): best = min((v for v in allv if abs(v.x - x) < .03 and abs(v.z - z) < .03 and v.y < 0), key=lambda v: v.y, default=Vector((x, -.1, z))); return best.y
    t = blib.Mesh("tiebody"); zs = [cz - .035 - i * .03 for i in range(9)]; ys = [front(0, zz) - .021 for zz in zs]; [t.quad("tie", [(-w0, ys[i], zs[i]), (-w1, ys[i + 1], zs[i + 1]), (w1, ys[i + 1], zs[i + 1]), (w0, ys[i], zs[i])]) for i in range(8) for w0, w1 in ((.012 + i * .0022, .012 + (i + 1) * .0022),)]; o = t.obj(); bind(o)
    t = blib.Mesh("buttons"); [t.cyl("button", .009, .004, (.004, front(0, zz) - .032, zz), (90, 0, 0), seg=12) for zz in (1.06, .99, .92)]; o = t.obj(); bind(o)
else:
    def step(q, nr, k): c, n = nearest(q); front = max(0, min(1, (EY + .085 - q.y) / .06)); high = max(0, min(1, (q.z - EZ - .0) / .05)); sx = math.copysign(1, q.x); d = Vector((sx * (.5 + 1.2 * front * high) if high else q.x * 2.5, .35 + 1.1 * front, -1.0 + .55 * front * high)); out = (q - c).dot(n); d -= n * min(0, d.dot(n)); return (d.normalized() + n * (.35 if out < .004 else 0)).normalized()
    bind(strands(pts, step, 9, .0028, "hair"), "head"); br = []
    bm = bmesh.new(); [bm.verts.new(allv[i] + alln[i] * .0025) for i in range(len(allv))]; bm.verts.ensure_lookup_table(); fs = set(fv); bm2 = bpy.data.meshes.new("cap"); FF = [tuple(l) for l in BODYF if all(i in fs for i in l)]; bm.free(); bm2.from_pydata([allv[i] + alln[i] * .0025 for i in range(len(allv))], [], FF); bm2.materials.append(material("hair")); bm2.uv_layers.new(name="UVMap"); cap = bpy.data.objects.new("cap", bm2); scn.collection.objects.link(cap); b2 = bmesh.new(); b2.from_mesh(bm2); bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context="VERTS"); b2.to_mesh(bm2); bind(cap, "head")
    for s in (1, -1):
        for _ in range(80): t = rnd.random(); p = Vector((s * (.013 + .034 * t), EY - .03, EZ + .02 + .006 * math.sin(t * 2.4) + rnd.uniform(-.0015, .0015))); c, n = nearest(p); br.append((c + n * .0008, n, .008))
    bind(strands(br, lambda q, n, k: Vector((math.copysign(1, q.x), -.2, .15)).normalized(), 2, .0006, "brows"), "head")
bpy.data.objects.remove(src); [bpy.data.objects.remove(o) for o in eyes]
# ---- join into one skinned mesh
ms = [o for o in scn.objects if o.type == "MESH"]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ms]
for o in ms:
    for l in o.data.uv_layers: l.name = "UVMap"
bpy.context.view_layer.objects.active = low; bpy.ops.object.join(); low.name = low.data.name = WHO + "_mesh"
# ---- animation: rotations in degrees about the body's own axes (x: lean forward / leg back, y: roll, z: turn left)
R = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], "XYZ").to_matrix()
def pose(p):
    for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"; rm = pb.bone.matrix_local.to_3x3(); r = p.get(pb.name, (0, 0, 0)); pb.matrix_basis = (rm.inverted() @ R(*r) @ rm).to_4x4()
    h = rig.pose.bones["hips"]; rm = h.bone.matrix_local.to_3x3(); h.matrix_basis = Matrix.Translation(rm.inverted() @ Vector(p.get("move", (0, 0, 0)))) @ h.matrix_basis
def both(**k): return {n.replace("_", ".") if n.endswith(("_L", "_R")) else n: v for k_, v in k.items() for n in ([k_] if k_ in ("hips", "spine", "chest", "neck", "head", "move") or k_.endswith(("_L", "_R")) else [k_ + "_L", k_ + "_R"]) for v in [v if not n.endswith("_R") or k_.endswith("_R") else (v[0], -v[1], -v[2])]}
STOOP = 5 if PELL else 2; leg_in = 9 if PELL else 7      # the base meshes stand with legs apart
BASE = both(spine=(STOOP, 0, 0), chest=(STOOP, 0, 0), neck=(STOOP * .8, 0, 0), head=(-STOOP * 1.6, 0, 0), arm=(2, 21, 0), fore=(-12, 8, 0), hand=(0, 6, 0), fing=(-18, 0, 0), thigh=(0, leg_in, 0), foot=(0, -leg_in * .4, 0), shoulder=(0, 3, 0))
def add(*ps):
    o = {}
    for p in ps:
        for k, v in p.items(): a = o.get(k, (0, 0, 0)); o[k] = tuple(i + j for i, j in zip(a, v))
    return o
def action(name, length, fn, n=None, loop=True):
    act = bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action = act; n = n or max(4, int(length * 10)); fps = 30
    for i in range(n + 1):
        f = 1 + i / n * length * fps; pose(fn(i / n))
        for pb in rig.pose.bones: pb.keyframe_insert("rotation_quaternion", frame=f)
        rig.pose.bones["hips"].keyframe_insert("location", frame=f)
    tr = rig.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 1, act); tr.mute = True; rig.animation_data.action = None
s_ = lambda t, k=1, o=0: math.sin((t * k + o) * math.tau); pos = lambda v: max(0, v); ease = lambda t: t * t * (3 - 2 * t)
def gait(sw, knee, arm_, bob, lean, fore=0):
    def f(t):
        L, Rr = s_(t), s_(t, 1, .5)
        return add(BASE, both(thigh_L=(-sw * L - 3, 0, 0), thigh_R=(-sw * Rr - 3, 0, 0), shin_L=(knee * pos(s_(t, 1, .22)) + 5, 0, 0), shin_R=(knee * pos(s_(t, 1, .72)) + 5, 0, 0), foot_L=(-10 * pos(L) + 14 * pos(-L) * .6, 0, 0), foot_R=(-10 * pos(Rr) + 14 * pos(-Rr) * .6, 0, 0), arm_L=(arm_ * L, 0, 0), arm_R=(arm_ * Rr, 0, 0), fore_L=(-fore, 0, 0), fore_R=(-fore, 0, 0), hips=(0, 0, 4 * L), chest=(lean, 0, -6 * L), head=(-lean * .8, 1.5 * L, 2 * L), move=(0, 0, bob * math.cos(t * 2 * math.tau) - bob - .012)))
    return f
SIT = both(move=(0, .02, -.44), hips=(-6, 0, 0), spine=(4, 0, 0), thigh=(-84, 6, 0), shin=(86, 0, 0), foot=(0, 0, 0), arm=(-22, 6, 0), fore=(-52, 0, 0), hand=(12, 0, 0))
br = lambda t, k=1: both(chest=(-1.4 * s_(t, k), 0, 0), shoulder=(0, 1.2 * s_(t, k), 0), head=(1.0 * s_(t, k, .1), 0, 0))
action("idle", 4, lambda t: add(BASE, br(t), both(head=(0, 4 * s_(t, 1, .3), 5 * s_(t, 1)), fing=(-14, 0, 0))))
action("walk", 1.24, gait(20, 38, 13, .012, 1), 16)
action("sit", 4, lambda t: add(BASE, SIT, br(t), both(head=(4, 0, 4 * s_(t)))))
if PELL:
    action("run", .66, gait(38, 78, 10, .03, 17, 44), 14)
    action("talk", 4, lambda t: add(BASE, br(t, 2), both(head=(4 * s_(t, 2), 5 * s_(t, 1), 3 * s_(t, 3)), arm_R=(-14 - 7 * s_(t, 1, .2), 0, 0), fore_R=(-58 - 14 * s_(t, 2), 0, 22), fore_L=(-46, 0, -18), arm_L=(-10, 0, 0))))
    action("search", 4, lambda t: add(BASE, br(t, 2), both(spine=(14 + 6 * s_(t, 1, .3), 0, 8 * s_(t)), chest=(4, 0, 16 * s_(t)), neck=(0, 0, 14 * s_(t)), head=(-10, 8 * s_(t, 1, .2), 24 * s_(t)), arm=(-16, 4, 0), fore=(-34, 0, 0), thigh=(-10, 0, 0), shin=(14, 0, 0), move=(0, 0, -.015))))
    action("grab", .9, lambda t: add(BASE, {k: tuple(a * ease(min(1, t * 1.7)) for a in v) for k, v in both(spine=(16, 0, 0), chest=(8, 0, 0), head=(-14, 14, 0), arm=(-82, 4, 16), fore=(-18, 0, 0), hand=(-14, 0, 0), fing=(24, 0, 0), thigh_L=(-30, 0, 0), shin_L=(28, 0, 0), thigh_R=(16, 0, 0), move=(0, -.12, -.03)).items()}), 10)
    action("sleep", 5, lambda t: add(BASE, SIT, br(t), both(head=(34, 10, 0), neck=(14, 4, 0), arm=(12, 0, 0), fore=(18, 0, 0))))
    action("drink", 3, lambda t: add(BASE, SIT, both(arm_R=(-24 * pos(s_(t, .5)), 0, 0), fore_R=(-72 * pos(s_(t, .5)), 0, 26 * pos(s_(t, .5))), head=(-8 * pos(s_(t, .5)), 0, 0))))
else:
    F = both(move=(0, .05, -.80), hips=(8, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), neck=(8, 0, 0), head=(14, 0, 0), thigh=(-122, 4, 0), shin=(118, 0, 0), foot=(18, 0, 0), arm=(-70, 10, 0), fore=(-30, 0, 34)); action("floor", 4, lambda t: add(BASE, F, br(t, 2), both(head=(0, 3 * s_(t, 1), 3 * s_(t, 2)))))
    action("look_up", 4, lambda t: add(BASE, F, br(t, 2), both(head=(-34, 6, 4 * s_(t)), neck=(-14, 0, 0))))
pose(BASE)
if "--shot" in sys.argv:
    P = "/tmp/claude-0/s/827310253378/scratchpad"; w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.22, .22, .25, 1); l = bpy.data.lights.new("l", "SUN"); l.energy = 3.5; lo = bpy.data.objects.new("l", l); lo.rotation_euler = (.9, .2, .7); scn.collection.objects.link(lo); scn.cycles.samples = 10; tiles = []
    def shot(n, loc, rot, sc, w_, h_): c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = sc; o = bpy.data.objects.new("c", c); scn.collection.objects.link(o); scn.camera = o; o.location = loc; o.rotation_euler = rot; scn.render.resolution_x = w_; scn.render.resolution_y = h_; scn.render.filepath = f"{P}/{WHO}_{n}.png"; bpy.ops.render.render(write_still=True, scene=scn.name); tiles.append(f"{P}/{WHO}_{n}.png")
    h = math.pi / 2; shot("p0", (0, -5, .86), (h, 0, 0), 1.85, 380, 620); shot("p1", (.25, -5, EZ - .03), (h, 0, .06), .34, 620, 620); shot("p1b", (-4, -4, EZ - .03), (h, 0, -h / 2), .34, 460, 620)
    for i, (nm, fr) in enumerate((("walk", 8), ("run", 5), ("grab", 27), ("sit", 1), ("search", 20), ("talk", 20)) if PELL else (("walk", 8), ("floor", 1), ("look_up", 1), ("sit", 1))):
        rig.animation_data.action = bpy.data.actions[nm]; scn.frame_set(fr); shot(f"p{i + 2}", (3.4, -3.4, .8), (h, 0, h / 2), 1.95, 330, 420)
    from PIL import Image; im = Image.new("RGB", (2000, 1050)); a = [Image.open(t).convert("RGB") for t in tiles]; X = 0
    for i in a[:3]: im.paste(i, (X, 0)); X += i.width
    X = 0
    for i in a[3:]: im.paste(i, (X, 625)); X += i.width
    im.save(f"{P}/{WHO}.png"); rig.animation_data.action = None; pose(BASE)
for t in rig.animation_data.nla_tracks: t.mute = False
for o in list(scn.objects):
    if o not in (rig, low): bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True); low.select_set(True); print("## tris", sum(len(p.vertices) - 2 for p in low.data.polygons), "mats", len(low.data.materials))
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{WHO}.gltf", export_format="GLTF_SEPARATE", export_keep_originals=True, use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True, export_force_sampling=True, export_frame_step=2, export_def_bones=False)
print("## done", WHO)
