"""Render a labelled contact sheet: python3 contact_sheet.py out.png dir name name ..."""
import bpy, sys, math
from mathutils import Vector, Matrix
out, d, names = sys.argv[1], sys.argv[2], sys.argv[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
cols = 9
for i, n in enumerate(names):
    before = set(bpy.data.objects)
    import os
    p = f"{d}/{n}/{n}.gltf"
    bpy.ops.import_scene.gltf(filepath=p if os.path.exists(p) else f"{d}/{n}.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    s = 0.85 / max(hi - lo)
    c = (hi + lo) / 2
    M = Matrix.Translation(((i % cols) * 1.0, 0, -(i // cols) * 1.15)) @ Matrix.Rotation(math.radians(18), 4, "X") @ Matrix.Rotation(math.radians(-25), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-c)
    for o in new:
        if o.parent is None: o.matrix_world = M @ o.matrix_world
    t = bpy.data.curves.new("t", "FONT"); t.body = n[:22]; t.size = 0.075; t.align_x = "CENTER"
    to = bpy.data.objects.new("t", t); S.collection.objects.link(to)
    to.location = ((i % cols), -0.8, -(i // cols) * 1.15 - 0.55); to.rotation_euler = (math.pi / 2, 0, 0)
rows = (len(names) - 1) // cols + 1
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = max(cols, rows * 1.15) + 0.1
co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
co.location = ((cols - 1) / 2, -10, -(rows - 1) * 1.15 / 2 - 0.05); co.rotation_euler = (math.pi / 2, 0, 0)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .55, .58, 1)
l = bpy.data.lights.new("l", "SUN"); l.energy = 3; lo_ = bpy.data.objects.new("l", l); lo_.rotation_euler = (.8, .3, .4); S.collection.objects.link(lo_)
S.render.engine = "CYCLES"; S.cycles.samples = 6; S.cycles.max_bounces = 2
S.render.resolution_x = 1500; S.render.resolution_y = int(1500 * rows * 1.15 / cols) + 20
S.view_settings.view_transform = "Standard"
S.render.filepath = out; bpy.ops.render.render(write_still=True)
