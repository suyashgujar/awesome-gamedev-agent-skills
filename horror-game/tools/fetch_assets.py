"""Download the CC0 source assets into tools/_src (not committed).

Models and materials: polyhaven.com (CC0). Wallpaper: ambientcg.com (CC0).
Human base meshes: Blender Studio (CC0).
"""
import concurrent.futures as cf, json, os, sys, urllib.request, zipfile

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_src")
MODELS = """ArmChair_01 Sofa_01 GothicBed_01 GothicCabinet_01 GothicCommode_01 ClassicNightstand_01 old_bed_frame
painted_wooden_nightstand painted_wooden_cabinet painted_wooden_cabinet_02 dining_chair_02 dining_table vintage_grandfather_clock_01
vintage_cabinet_01 vintage_wooden_drawer_01 wooden_bookshelf_worn CoffeeTable_01 side_table_01 round_wooden_table_01 tea_set_01
electric_stove metal_office_desk WoodenChair_01 Shelf_01 steel_frame_shelves_01 crowbar_01 bolt_cutters_01 metal_jerrycan
metal_toolbox power_box_01 covered_car vintage_suitcase filmstrip_projector_8mm projector_screen Rockingchair_01 wheelchair_01
hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 fancy_picture_frame_01 fancy_picture_frame_02
ornate_mirror_01 lantern_chandelier_01 industrial_wall_sconce caged_hanging_light desk_lamp_arm_01 vintage_oil_lamp
brass_candleholders book_encyclopedia_set_01 cardboard_box_01 wine_barrel_01 wooden_crate_01 wooden_crate_02
wine_bottles_01 wooden_bucket_01 wooden_ladder rollershutter_door old_tyre wooden_broom ceramic_vase_01 brass_pot_01 pot_enamel_01
mantel_clock_01 vintage_pocket_watch vintage_flashlight jug_01 brass_vase_01 dead_tree_trunk large_iron_gate street_lamp_01
vintage_day_bed metal_trash_can painted_wooden_chair_01 wooden_stool_01 treasure_chest vintage_crutches_01 weed_plant_02 shrub_01
wall_clock Television_01 brass_goblets carved_wooden_plate standing_picture_frame_01 old_military_crate Ottoman_01
tree_small_02 fir_sapling_medium wooden_lantern_01 vintage_electric_kettle handsaw_wood wooden_axe rusted_spade_01 side_table_tall_01""".split()
TEX = """decrepit_wallpaper old_wood_floor old_wooden_floor_02 herringbone_parquet dark_wood dark_wooden_planks beige_wall_001 grey_plaster
old_linoleum_flooring_01 floor_tiles_06 long_white_tiles dirty_carpet brick_wall_003 concrete_floor_worn_001 concrete_wall_006 medieval_wood
brown_mud_leaves_01 gravel_floor roof_tiles exterior_wall_cladding rusty_metal brown_leather hessian_230 raw_plank_wall
old_stone_wall ceiling_interior plaster_grey_04 floral_jacquard rough_linen poly_wool_herringbone pine_bark damaged_plaster
painted_plaster_wall leaf_scattered_gravel metal_plate marble_01""".split()
ACG = ["Wallpaper001A", "Wallpaper002A", "Wallpaper001C", "Wallpaper002C", "Wallpaper002B"]
HUMAN = "https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip"

def get(url, path):
    if os.path.exists(path) and os.path.getsize(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 asset-fetch"})
            data = urllib.request.urlopen(req, timeout=120).read()
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
            return
        except Exception as e:
            err = e
    raise RuntimeError(f"{url}: {err}")

def files(asset):
    p = f"{SRC}/_api/{asset}.json"
    get(f"https://api.polyhaven.com/files/{asset}", p)
    return json.load(open(p))

def safe(base, rel):
    p = os.path.realpath(os.path.join(base, rel))
    assert p.startswith(os.path.realpath(base) + os.sep), rel
    return p

def model(a):
    g = files(a)["gltf"]["1k"]["gltf"]
    base = f"{SRC}/models/{a}"
    get(g["url"], f"{base}/{a}.gltf")
    for rel, inc in g["include"].items():
        get(inc["url"], safe(base, rel))

def tex(a):
    f = files(a)
    for k, out in (("Diffuse", "diff"), ("nor_gl", "nor"), ("arm", "arm")):
        if k in f:
            get(f[k]["1k"]["jpg"]["url"], f"{SRC}/tex/{a}_{out}.jpg")
        else:
            print("  missing", a, k)

def acg(a):
    p = f"{SRC}/tex/{a}.zip"
    get(f"https://ambientcg.com/get?file={a}_1K-JPG.zip", p)
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            for k, out in (("_Color.", "diff"), ("_NormalGL.", "nor"), ("_Roughness.", "rough")):
                if k in n:
                    open(f"{SRC}/tex/{a}_{out}.jpg", "wb").write(z.read(n))

def human(_):
    get(HUMAN, f"{SRC}/human/bundle.zip")
    with zipfile.ZipFile(f"{SRC}/human/bundle.zip") as z:
        for n in z.namelist():
            if n.endswith(".blend"):
                open(f"{SRC}/human/" + os.path.basename(n), "wb").write(z.read(n))

if __name__ == "__main__":
    jobs = [(model, a) for a in MODELS] + [(tex, a) for a in TEX] + [(acg, a) for a in ACG] + [(human, None)]
    bad = 0
    with cf.ThreadPoolExecutor(12) as ex:
        fs = {ex.submit(f, a): (f.__name__, a) for f, a in jobs}
        for fu in cf.as_completed(fs):
            if fu.exception():
                bad += 1
                print("FAILED", fs[fu], fu.exception())
    print("done,", bad, "failed")
    sys.exit(bool(bad))
