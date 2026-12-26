"""Blender: photograph the Pell family for the parlour portrait, then age and scratch it."""
import bpy, math, random, os
from mathutils import Matrix
from blib import ASSETS
from PIL import Image, ImageDraw, ImageFilter, ImageOps
def render():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    def person(who, x, y, s, yaw, act="idle"):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/people/{who}.gltf"); new = [o for o in bpy.data.objects if o not in b]; rig = next(o for o in new if o.type == "ARMATURE")
        ad = rig.animation_data; ad.action = None
        for t in ad.nla_tracks: t.mute = act not in t.name or (act == "sit" and "sit" not in t.name)
        e = bpy.data.objects.new("e", None); S.collection.objects.link(e); [setattr(o, "parent", e) for o in new if o.parent is None and o is not e]; e.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(s, 4)
    person("pell", -.33, .35, 1.0, 8); person("ines", .33, .3, .98, -8); person("ines", -.32, -.35, .74, 6); person("ines", .27, -.35, .73, -5)
    for m in bpy.data.materials:
        if m.name.startswith("hair"): m.use_backface_culling = False
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.08, .08, .08, 1)
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.2, 1), rotation=(math.pi / 2, 0, 0))
    for loc, e, sz in (((-2, -2.5, 2.4), 130, 1.2), ((2.2, -2, 1.6), 30, 1.5)): l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = sz; o = bpy.data.objects.new("l", l); o.location = loc; S.collection.objects.link(o); c = o.constraints.new("TRACK_TO"); t = bpy.data.objects.new("t", None); t.location = (0, 0, 1.2); S.collection.objects.link(t); c.target = t
    c = bpy.data.cameras.new("c"); c.lens = 58; o = bpy.data.objects.new("c", c); o.location = (0, -3.6, 1.18); o.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(o); S.camera = o; S.frame_set(12)
    S.render.engine = "CYCLES"; S.cycles.samples = 24; S.render.resolution_x, S.render.resolution_y = 1900, 1330; S.render.filepath = P; bpy.ops.render.render(write_still=True)
P = "/tmp/family.png"
if not os.path.exists(P): render()
im = ImageOps.autocontrast(Image.open(P).convert("L").crop((400, 200, 1420, 838)).resize((1000, 700)).filter(ImageFilter.GaussianBlur(1.1)), 1); im = ImageOps.colorize(im, (26, 18, 12), (214, 190, 148), (112, 84, 58)); SX, SY = 790, 585; d = ImageDraw.Draw(im); r = random.Random(3)
for _ in range(120): a = r.uniform(0, 6.28); x, y = SX + r.gauss(0, 24), SY + r.gauss(0, 28); d.line((x - 46 * math.cos(a), y - 54 * math.sin(a), x + 46 * math.cos(a), y + 54 * math.sin(a)), (222, 206, 172), r.choice((1, 2, 2, 3)))
im = im.filter(ImageFilter.GaussianBlur(.6)); im.save(f"{ASSETS}/tex/family_diff.jpg", quality=90)

# Three faces for the birthday film: soft, close and overexposed
import numpy as np
src = Image.open(P).convert("L")
def close(name, cx, cy, w):
    h = int(w * .75); a = src.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize((768, 576)).filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(ImageOps.autocontrast(a, 2), float) / 255; y, x = np.mgrid[-1:1:576j, -1:1:768j]; v = np.clip(1.15 - .85 * (x * x + y * y), 0, 1); a = np.clip(a ** 1.5 * v * 1.1, 0, 1)
    ImageOps.colorize(Image.fromarray((a * 255).astype("uint8")), (20, 11, 6), (236, 188, 120), (120, 72, 36)).save(f"{ASSETS}/tex/film_{name}.jpg", quality=88)
close("edith", 1212, 430, 420); close("clara", 652, 730, 380); close("thomas", 1210, 745, 380)
