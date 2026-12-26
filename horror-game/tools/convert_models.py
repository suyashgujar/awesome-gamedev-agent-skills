"""Blender: clean up the Poly Haven models and write them to ../assets/props as glTF.

Each prop becomes one mesh, origin at the bottom centre, front facing -Y in Blender (+Z in Godot).
Usage: python3 convert_models.py [name ...]
"""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = f"{HERE}/_src/models", f"{HERE}/../assets/props"
BIG = {"ArmChair_01", "GothicBed_01", "GothicCabinet_01", "vintage_grandfather_clock_01", "dining_table", "covered_car",
       "electric_stove", "vintage_cabinet_01", "GothicCommode_01", "Sofa_01", "painted_wooden_cabinet", "old_bed_frame"}
CAP = 9000
SCALE = {"steel_frame_shelves_01": 0.1}
# new prop name -> (pack, which object from left to right)
PICK = {"candlestick": ("brass_candleholders", 0), "candelabra": ("brass_candleholders", 2), "goblet": ("brass_goblets", 0),
        "bottle": ("wine_bottles_01", 0), "bottle_b": ("wine_bottles_01", 2), "suitcase": ("vintage_suitcase", 0),
        "suitcase_b": ("vintage_suitcase", 1), "trash_can": ("metal_trash_can", 0), "shutter": ("rollershutter_door", 0),
        "teapot": ("tea_set_01", 0), "teacup": ("tea_set_01", 1), "crate_closed": ("old_military_crate", 0)}
SKIP = {"brass_candleholders", "brass_goblets", "wine_bottles_01", "vintage_suitcase", "metal_trash_can", "rollershutter_door",
        "tea_set_01", "old_military_crate", "fir_sapling_medium", "tree_small_02", "shrub_01", "weed_plant_02", "cap"}

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def join_all():
    dg = bpy.context.evaluated_depsgraph_get()
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    out = []
    for o in obs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        n = bpy.data.objects.new(o.name + "_j", me)
        out.append(n)
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)
    for n in out:
        bpy.context.scene.collection.objects.link(n)
        n.select_set(True)
    bpy.context.view_layer.objects.active = out[0]
    if len(out) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active

def bounds(o):
    vs = [v.co for v in o.data.vertices]
    lo = Vector([min(v[i] for v in vs) for i in range(3)])
    hi = Vector([max(v[i] for v in vs) for i in range(3)])
    return lo, hi

def convert(name):
    clear()
    pack, idx = PICK.get(name, (name, None))
    bpy.ops.import_scene.gltf(filepath=f"{SRC}/{pack}/{pack}.gltf")
    if idx is not None:
        bpy.context.view_layer.update()
        ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        ctr = lambda o: sum((o.matrix_world @ Vector(c)).x for c in o.bound_box) / 8
        rows = []                              # objects that overlap in x belong to one item
        for m in sorted(ms, key=ctr):
            xs = [(m.matrix_world @ Vector(c)).x for c in m.bound_box]
            if rows and min(xs) < rows[-1][1] - 0.01:
                rows[-1][0].append(m); rows[-1][1] = max(rows[-1][1], max(xs))
            else:
                rows.append([[m], max(xs)])
        print("## parts", name, [[p.name for p in r[0]] for r in rows])
        for m in ms:
            if m not in rows[idx][0]:
                bpy.data.objects.remove(m)
    o = join_all()
    if name in SCALE:
        o.data.transform(Matrix.Scale(SCALE[name], 4))
    o.name = o.data.name = name
    lo, hi = bounds(o)
    o.data.transform(Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
    o.data.calc_loop_triangles()
    tris = len(o.data.loop_triangles)
    if tris > CAP:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = CAP / tris
        bpy.ops.object.modifier_apply(modifier="d")
        o.data.calc_loop_triangles()
    size = 1024 if name in BIG else 512
    for im in bpy.data.images:
        if im.size[0] > size:
            im.scale(size, max(1, int(im.size[1] * size / im.size[0])))
    d = f"{OUT}/{name}"
    os.makedirs(d, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f"{d}/{name}.gltf", export_format="GLTF_SEPARATE", export_image_format="JPEG",
                              export_jpeg_quality=82, export_animations=False, export_yup=True)
    s = hi - lo
    return dict(size=[round(s.x, 3), round(s.z, 3), round(s.y, 3)], tris=len(o.data.loop_triangles), src=tris)

if __name__ == "__main__":
    names = sys.argv[1:] or sorted([n for n in os.listdir(SRC) if n not in SKIP] + list(PICK))
    p = f"{OUT}/props.json"
    info = json.load(open(p)) if os.path.exists(p) else {}
    for n in names:
        try:
            info[n] = convert(n)
            print("##", n, info[n], flush=True)
        except Exception as e:
            print("## FAILED", n, repr(e), flush=True)
    json.dump(info, open(p, "w"), indent=0, sort_keys=True)
