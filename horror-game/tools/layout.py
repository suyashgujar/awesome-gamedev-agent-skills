"""The house as data. Game axes: x east, z south, y up, metres. Rotation 0 faces +z (south), 90 faces +x (east).
Run directly to write ../level/layout.json for the Godot scene builder."""
import json, os
C, G, U, A = -3.0, 0.0, 3.2, 6.1          # floor heights: cellar, ground, upper, attic
STAIR_Z0, STAIR_Z1 = 1.2, 5.7
LV = {"C": C, "G": G, "U": U, "A": A}

def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
HALL = [(6, 0), (8.8, 0), (8.8, 5.7), (10, 5.7), (10, 12), (6, 12)]
# id: (level, polygon, height, wall, dado material or None, floor, ceiling, surface for footsteps)
ROOMS = {
    "parlour": ("G", rect(0, 6.5, 6, 12), 2.8, "wp_red", "wood_dark", "parquet", "ceiling", "wood"),
    "dining": ("G", rect(0, 0, 6, 6.5), 2.8, "wp_teal", "wood_dark", "parquet", "ceiling", "wood"),
    "hall": ("G", HALL, 2.8, "wp_green", "wood_dark", "floor_wood", "ceiling", "wood"),
    "kitchen": ("G", rect(10, 0, 16, 5.7), 2.8, "plaster_old", "tiles_white", "tiles_check", "ceiling", "tile"),
    "utility": ("G", rect(10, 5.7, 16, 8.5), 2.8, "plaster_old", None, "lino", "ceiling", "tile"),
    "office": ("G", rect(10, 8.5, 16, 12), 2.8, "wp_teal", "wood_dark", "floor_dark", "ceiling", "wood"),
    "room1": ("U", rect(0, 0, 6, 4), 2.7, "wp_yellow", None, "floor_wood", "ceiling", "wood"),
    "room2": ("U", rect(0, 4, 6, 8), 2.7, "wp_yellow", None, "floor_wood", "ceiling", "wood"),
    "room3": ("U", rect(0, 8, 6, 12), 2.7, "wp_green", "wood_dark", "floor_wood", "ceiling", "wood"),
    "room4": ("U", rect(10, 8.3, 16, 12), 2.7, "wp_yellow", None, "floor_wood", "ceiling", "wood"),
    "bath": ("U", rect(10, 5.7, 16, 8.3), 2.7, "plaster_old", "tiles_white", "tiles_check", "ceiling", "tile"),
    "nursery": ("U", rect(10, 0, 16, 5.7), 2.7, "wp_blue", "wood_paint", "floor_wood", "ceiling", "wood"),
    "landing": ("U", HALL, 2.7, "wp_green", "wood_dark", "floor_wood", "ceiling", "wood"),
    "cellar": ("C", rect(5, 5.7, 11, 12), 2.6, "stone_wall", None, "concrete", "beams", "stone"),
    "boiler": ("C", rect(11, 5.7, 16, 12), 2.6, "brick_wall", None, "concrete", "beams", "stone"),
    "luggage": ("C", rect(0, 0, 8.8, 5.7), 2.6, "stone_wall", None, "concrete", "beams", "stone"),
    "passage": ("C", rect(0, 5.7, 5, 8.6), 2.6, "brick_wall", None, "concrete", "beams", "stone"),
    "cell": ("C", rect(0, 8.6, 5, 12), 2.6, "plaster_dmg", None, "concrete", "beams", "stone"),
    "garage": ("G", rect(16, 5.5, 21, 12), 2.8, "brick_wall", None, "concrete", "beams", "stone"),
    "shed": ("G", rect(19, -12, 23, -8.5), 2.3, "planks_in", None, "planks_in", "beams", "wood"),
}
# id, kind, level, x, z, width, height, sill, extra
D = lambda *a, **k: (a, k)
DOORS = [  # id, level, x, z, width, model, lock flag or None, label
    ("front", "G", 8, 12, 1.1, "door_front", "FRONT", "Front door"),
    ("parlour", "G", 6, 9.2, .95, "door", None, "Parlour"),
    ("dining", "G", 6, 3, .95, "door", None, "Dining room"),
    ("parlour_dining", "G", 4.6, 6.5, .95, "door", None, "Parlour"),
    ("office", "G", 10, 10.2, .95, "door", "office_key", "Private"),
    ("office_back", "G", 14.5, 8.5, .95, "door", "office_key", "Private"),
    ("utility", "G", 10, 7.1, .95, "door", None, "Utility room"),
    ("kitchen", "G", 12.5, 5.7, .95, "door", None, "Kitchen"),
    ("back", "G", 13.2, 0, .95, "door_plank", "back_key", "Back door"),
    ("cellar", "G", 8.8, .6, .9, "door_plank", "cellar_key", "Cellar"),
    ("room1", "U", 6, 2, .95, "door", None, "Room 1"),
    ("room2", "U", 6, 6, .95, "door", "room2_key", "Room 2"),
    ("room3", "U", 6, 10, .95, "door", "room3_key", "Room 3"),
    ("room4", "U", 10, 10, .95, "door", "room4_key", "Room 4"),
    ("room1_2", "U", 2.2, 4, .95, "door", "room2_key", "Connecting door"),
    ("bath", "U", 10, 7, .95, "door", None, "Bathroom"),
    ("bath_room4", "U", 14, 8.3, .95, "door", "room4_key", "Connecting door"),
    ("nursery", "U", 10, .6, .9, "door", "INSIDE", "No number"),
    ("boiler", "C", 11, 8.5, .95, "door_plank", None, "Boiler room"),
    ("luggage", "C", 6.5, 5.7, .95, "door_plank", None, "Storeroom"),
    ("passage", "C", 5, 7.2, .95, "door_plank", None, "Passage"),
    ("cell", "C", 2.5, 8.6, .95, "door_iron", "cell_key", "Iron door"),
    ("garage", "G", 17.2, 5.5, .95, "door_plank", None, "Garage"),
    ("shed", "G", 21, -8.5, .95, "door_plank", "SHED", "Shed"),
]
DOOR_H = 2.08
ARCHES = [("G", 9.4, 5.7, 1.0, 2.2), ("U", 8.8, .6, 1.0, 2.2), ("C", 9.4, 5.7, 1.0, 2.1)]
SHUTTER = ("G", 18.6, 12, 2.7, 2.3)
WINDOWS = [  # level, x, z, width, height, sill
    ("G", 3, 12, 1.6, 1.4, .85), ("G", 0, 3.2, 1.6, 1.4, .85), ("G", 16, 3.0, 1.4, 1.1, 1.15), ("G", 13, 12, 1.4, 1.4, .85),
    ("G", 0, 7.6, .8, 1.3, .95),
    ("U", 0, 2, 1.2, 1.3, .85), ("U", 0, 6, 1.2, 1.3, .85), ("U", 3, 12, 1.4, 1.3, .85), ("U", 13, 12, 1.4, 1.3, .85),
    ("U", 16, 10.2, 1.2, 1.3, .85), ("U", 16, 6.9, .8, .7, 1.5), ("U", 13.4, 0, 1.4, 1.3, .85), ("U", 7.4, 12, 1.2, 1.3, .85),
    ("U", 16, 2.8, 1.2, 1.3, .85), ("A", 3, 6, .7, .7, .9), ("A", 13, 6, .7, .7, .9),
]
PROPS, LIGHTS, ACT, SPOTS = [], [], [], []
def P(lv, name, x, z, rot=0, y=0, s=1, col=None, tag=None):
    """col: None = automatic box when large, False = no collision."""
    PROPS.append(dict(n=name, p=[x, round(LV[lv] + y, 3), z], r=rot, s=s, col=col, tag=tag))
def L(lv, id, x, z, y, kind="lamp", e=1.0, rng=5.0, col=(1, .72, .42), shadow=True):
    LIGHTS.append(dict(id=id, p=[x, round(LV[lv] + y, 3), z], k=kind, e=e, r=rng, c=col, sh=shadow))
def T(lv, kind, id, x, z, rot=0, y=0, **k):
    """Something the player can use."""
    ACT.append(dict(t=kind, id=id, p=[x, round(LV[lv] + y, 3), z], r=rot, **k))
def S(region, lv, x, z, y, bulky=False):
    """A place a loose item can lie."""
    SPOTS.append(dict(id=f"s{len(SPOTS)}", region=region, p=[x, round(LV[lv] + y, 3), z], bulky=bulky))
def BOX(region, lv, id, name, x, z, rot, label, s=1, size=None):
    """Furniture that can be searched."""
    T(lv, "container", id, x, z, rot, region=region, model=name, label=label, s=s)
def HIDE(lv, id, name, x, z, rot, style="wardrobe", label="wardrobe", s=1, half=.5):
    """half: from the middle of a bed to its open edge."""
    T(lv, "hide", id, x, z, rot, model=name, style=style, label=label, s=s, half=half)

# ---- Parlour
P("G", "fireplace", .3, 9.2, 90); L("G", "fire", .75, 9.2, .45, "fire", 1.6, 5.5, (1, .45, .16))
P("G", "Sofa_01", 3.5, 9.3, -90); P("G", "CoffeeTable_01", 2.05, 8.85, 90); P("G", "rug", 2.4, 9.3, 90, .012, col=False)
T("G", "piano", "piano", 1.9, 6.98, 0); P("G", "wooden_stool_01", 1.95, 7.75)
HIDE("G", "h_parlour", "GothicCabinet_01", 5.0, 11.25, 180)
P("G", "ArmChair_01", 1.55, 10.75, -150, tag="pell_chair")
P("G", "side_table_01", .55, 11.4, 0, s=.95); P("G", "Television_01", .5, 11.42, 140, .525)
T("G", "look", "portrait", .13, 9.2, 90, 1.55, model="portrait", note="portrait")
T("G", "note", "newspaper", 2.05, 9.3, 70, .528, model="newspaper")
P("G", "candelabra", 2.0, 8.4, 0, .523, col=False); P("G", "mantel_clock_01", .28, 9.6, 90, 1.215, col=False)
P("G", "fancy_picture_frame_01", 5.86, 7.6, -90, 1.4, col=False); P("G", "brass_vase_01", .28, 8.65, 0, 1.215, .6, False)
P("G", "lamp_floor", 5.45, 7.0, 0); L("G", "parlour", 5.45, 7.0, 1.5, "lamp", .8, 4.5)
S("MAIN", "G", 2.05, 8.6, .53); S("MAIN", "G", 3.45, 9.8, .44); S("MAIN", "G", .75, 11.3, .53)
# ---- Dining room
P("G", "dining_table", 2.8, 3.1, 90)
T("G", "seating", "seating", 2.8, 3.1, 90, .82)
for i, (x, z, r) in enumerate([(2.8, 1.45, 0), (1.55, 3.1, 90), (4.05, 3.1, -90), (2.8, 4.75, 180)]):
    P("G", "dining_chair_02", x, z, r, tag=f"seat{i}", col=False)
T("G", "sideboard", "sideboard", 3.0, .46, 0, model="vintage_cabinet_01")
BOX("MAIN", "G", "c_dining", "GothicCommode_01", 5.58, 5.35, -90, "Search the drawers")
P("G", "candlestick", 2.8, 3.1, 0, .82, col=False); L("G", "dining", 2.8, 3.1, 2.0, "ceiling", .75, 5, (1, .66, .36))
P("G", "lantern_chandelier_01", 2.8, 3.1, 0, 1.92, col=False)
P("G", "fancy_picture_frame_02", .13, 5.3, 90, 1.25, col=False); P("G", "ceramic_vase_01", 5.6, 5.1, 0, 1.212, col=False)
HIDE("G", "h_table", "", 2.8, 3.1, 90, "table", "tablecloth")
S("MAIN", "G", 2.4, .5, .96); S("MAIN", "G", 5.55, 5.6, 1.22); S("MAIN", "G", .5, 5.8, .01)
# ---- Hall
T("G", "clock", "clock", 6.32, 7.0, 90, model="vintage_grandfather_clock_01")
P("G", "reception", 8.65, 8.65, -90); T("G", "guestbook", "guestbook", 8.62, 8.95, -90, 1.08)
T("G", "bell", "bell", 8.6, 8.2, -90, 1.08)
P("G", "keyboard", 9.9, 8.65, -90, 1.35, col=False); T("G", "note", "house_rules", 8.55, 8.55, -80, 1.085, model="note")
P("G", "side_table_tall_01", 6.35, 11.6); P("G", "brass_vase_01", 6.35, 11.6, 0, .762, .7, False)
BOX("MAIN", "G", "c_hall", "GothicCommode_01", 6.41, 4.75, 90, "Search the drawers")
P("G", "ornate_mirror_01", 8.68, 3.0, -90, 1.2, 1.3, False); P("G", "runner", 7.4, 7.6, 0, .012, col=False)
P("G", "runner", 7.4, 3.0, 0, .013, col=False)
P("G", "lantern_chandelier_01", 7.4, 9.2, 0, 1.92, col=False); L("G", "hall", 7.4, 9.2, 1.95, "ceiling", .9, 6)
P("G", "sconce", 8.7, 4.6, -90, 1.6, col=False); L("G", "hall_back", 8.45, 4.6, 1.75, "sconce", .45, 4)
HIDE("G", "h_hall", "GothicCabinet_01", 7.05, .68, 0)
P("G", "potted_dead", 9.6, 11.6, 0); P("G", "fancy_picture_frame_01", 6.13, 1.7, 90, 1.4, col=False)
T("G", "frontdoor", "frontdoor", 8, 11.9, 180)
S("MAIN", "G", 6.4, 4.55, 1.22); S("MAIN", "G", 8.75, 9.25, 1.09); S("MAIN", "G", 9.6, 11.0, .01)
# ---- Kitchen
P("G", "electric_stove", 15.62, 1.55, -90); P("G", "counter_sink", 15.66, 3.0, -90); P("G", "counter", 11.35, .42, 0)
P("G", "wall_cupboard", 11.35, .28, 0, 1.55, col=False); P("G", "fridge", 10.48, 1.65, 90)
BOX("MAIN", "G", "c_dresser", "painted_wooden_cabinet_02", 10.5, 3.6, 90, "Search the dresser")
P("G", "round_wooden_table_01", 13.1, 3.15, 0, s=.86); P("G", "painted_wooden_chair_01", 12.15, 3.3, 80); P("G", "painted_wooden_chair_01", 13.4, 4.15, 190)
T("G", "dumbwaiter", "lift_g", 15.45, 5.15, -90, dest="U")
T("G", "tea", "tea", 11.65, .42, 0, .92); P("G", "teapot", 11.2, .4, 90, .92, col=False); P("G", "vintage_electric_kettle", 10.85, .4, 20, .92, col=False)
P("G", "pot_enamel_01", 15.6, 1.4, 60, .86, col=False); P("G", "bottle_b", 13.3, 3.0, 0, .865, col=False)
P("G", "pendant", 13.1, 3.15, 0, 2.0, col=False); L("G", "kitchen", 13.1, 3.15, 1.95, "ceiling", .8, 5.5, (1, .8, .55))
T("G", "drawer", "c_counter", 11.35, .42, 0, region="MAIN", label="Search the kitchen drawers")
S("MAIN", "G", 13.25, 3.4, .87); S("MAIN", "G", 15.6, 2.45, .92); S("MAIN", "G", 10.5, 1.65, 1.5)
P("G", "wall_clock", 15.88, 4.2, -90, 1.9, col=False)
# ---- Utility
P("G", "steel_frame_shelves_01", 15.6, 7.1, -90); BOX("MAIN", "G", "c_utility", "painted_wooden_cabinet", 11.3, 8.1, 180, "Search the cabinet")
HIDE("G", "h_utility", "linen_press", 12.95, 8.08, 180, label="linen press")
P("G", "wooden_broom", 10.3, 6.0, 20, col=False); P("G", "wooden_crate_01", 14.6, 6.1, 10); P("G", "cardboard_box_01", 15.55, 7.3, -80, .48, .85, False)
P("G", "cardboard_box_01", 15.55, 6.8, -100, .92, .8, False); P("G", "metal_toolbox", 15.55, 7.2, -90, 1.36, col=False)
P("G", "wooden_bucket_01", 13.6, 6.05, 40, col=False); P("G", "bulb", 12.8, 7.1, 0, 2.25, col=False)
L("G", "utility", 12.8, 7.1, 2.2, "bulb", .6, 4.5); S("MAIN", "G", 14.6, 6.1, .36); S("MAIN", "G", 11.1, 8.05, 1.19); S("MAIN", "G", 15.55, 6.9, .49)
# ---- Office
P("G", "metal_office_desk", 13.0, 11.0, 0, s=.9); P("G", "desk_lamp_arm_01", 12.35, 11.1, 30, .71, .7, False); L("G", "office", 12.5, 11.0, 1.2, "desk", .7, 4)
P("G", "WoodenChair_01", 13.0, 10.05, 0, s=.62); P("G", "vintage_day_bed", 12.3, 9.05, 0); P("G", "wooden_bookshelf_worn", 15.6, 9.9, -90)
P("G", "book_encyclopedia_set_01", 15.55, 9.7, -90, 1.12, col=False); P("G", "book_encyclopedia_set_01", 15.55, 10.05, -90, .48, col=False)
T("G", "safe", "safe", 15.5, 11.35, -90); T("G", "note", "ledger", 13.25, 10.95, 10, .712, model="book_open")
T("G", "pickup", "room4_key", 10.13, 11.4, 90, 1.5, item="room4_key", hook=True); P("G", "keyboard", 10.1, 11.4, 90, 1.35, col=False, s=.8)
P("G", "wine_barrel_01", 10.6, 9.0, 0, s=.6); P("G", "marble_bust", 10.6, 9.0, 60, .53, col=False)
# ---- Landing
P("U", "runner", 7.4, 8.4, 0, .012, col=False); P("U", "runner", 7.4, 3.4, 0, .013, col=False)
BOX("MAIN", "U", "c_landing", "GothicCommode_01", 6.41, 8.0, 90, "Search the drawers")
P("U", "vintage_oil_lamp", 6.4, 8.3, 0, 1.212, .7, False); L("U", "landing", 6.6, 8.3, 1.62, "lamp", .55, 5)
P("U", "sconce", 6.1, 3.9, 90, 1.6, col=False); L("U", "landing_back", 6.4, 3.9, 1.75, "sconce", .4, 4)
T("U", "ladder", "ladder_up", 9.3, 11.2, 0, dest="A"); P("U", "side_table_tall_01", 6.4, 11.6); P("U", "ceramic_vase_01", 6.4, 11.6, 0, .762, col=False)
P("U", "hanging_picture_frame_03", 8.68, 3.5, -90, 1.3, 1.2, False); P("U", "fancy_picture_frame_01", 9.88, 8.6, -90, 1.4, col=False)
S("MAIN", "U", 6.4, 7.75, 1.22); S("MAIN", "U", 7.2, .4, .01)
# ---- Room 1
P("U", "old_bed_frame", .68, 1.25, 0, tag="bed"); P("U", "mattress", .68, 1.25, 0, .46, col=False); HIDE("U", "h_bed1", "", .68, 1.25, 0, "bed", "bed")
BOX("MAIN", "U", "c_room1", "GothicCommode_01", 3.5, .42, 0, "Search the drawers"); P("U", "side_table_01", 5.4, .5, 0)
T("U", "musicbox", "musicbox", 5.4, .5, -20, .552); P("U", "Rockingchair_01", 3.0, 2.0, -110)
HIDE("U", "h_room1", "GothicCabinet_01", 4.7, 3.3, 180); BOX("MAIN", "U", "c_chest", "treasure_chest", .45, 3.2, 90, "Search the chest")
P("U", "rug_round", 2.8, 2.1, 0, .012, col=False); T("U", "note", "room1_note", 3.7, .42, 15, 1.214, model="note")
P("U", "vintage_oil_lamp", 3.15, .4, 0, 1.212, .7, False); L("U", "room1", 3.15, .55, 1.6, "lamp", .5, 4.5)
S("MAIN", "U", .7, .9, .62); S("MAIN", "U", 5.7, 2.85, .01)
# ---- Room 2 (Ruth and Sam, 1998)
P("U", "GothicBed_01", 1.15, 6.2, 90, tag="bed"); HIDE("U", "h_bed2", "", 1.15, 6.2, 90, "bed", "bed", half=.8)
P("U", "ClassicNightstand_01", .4, 5.0, 90); BOX("ROOM2", "U", "c_room2", "GothicCommode_01", 3.0, 7.58, 180, "Search the drawers")
P("U", "ArmChair_01", 5.1, 4.75, -40); HIDE("U", "h_room2", "GothicCabinet_01", 4.75, 7.3, 180)
T("U", "pickup", "card_edith", 2.9, 7.55, 200, 1.216, item="card_edith"); T("U", "note", "ruth_wall", .75, 7.55, 180, 1.0, model="note", pinned=True)
P("U", "horse", 2.6, 4.5, 60, col=False); P("U", "bulb", 3.2, 6, 0, 2.15, col=False); L("U", "room2", 3.2, 6, 2.1, "bulb", .35, 4.5)
S("ROOM2", "U", .4, 5.0, .705, True); S("ROOM2", "U", 5.1, 4.75, .5, True)
# ---- Room 3 (Sam)
P("U", "GothicBed_01", 1.15, 9.3, 90, tag="bed"); HIDE("U", "h_bed3", "", 1.15, 9.3, 90, "bed", "bed", half=.8)
T("U", "bed", "bed", 1.3, 9.3, 90, .55)
P("U", "ClassicNightstand_01", .4, 10.55, 90); P("U", "vintage_oil_lamp", .4, 10.6, 0, .702, .7, False); L("U", "room3", .55, 10.6, 1.1, "lamp", .7, 5)
P("U", "GothicCommode_01", 3.0, 8.42, 0); HIDE("U", "h_room3", "GothicCabinet_01", 4.9, 8.68, 0)
T("U", "floorboard", "floorboard", 4.3, 11.1, 0); P("U", "rug", 2.9, 10.4, 0, .012, col=False, s=.8)
T("U", "suitcase_mine", "suitcase_mine", 2.8, 11.5, 0); T("U", "pickup", "card_thomas", 2.9, 8.42, 10, 1.216, item="card_thomas")
P("U", "side_table_01", .5, 11.5, 0); P("U", "hanging_picture_frame_02", 2.99, 8.12, 0, 1.6, col=False)
T("U", "note", "scratches", 5.87, 11.2, -90, .5, model="scratches", pinned=True)
# ---- Room 4 (Ines)
P("U", "old_bed_frame", 15.35, 10.8, 180, tag="bed"); P("U", "mattress", 15.35, 10.8, 180, .46, col=False); HIDE("U", "h_bed4", "", 15.35, 10.8, 180, "bed", "bed")
P("U", "painted_wooden_nightstand", 14.5, 11.6, 180); BOX("ROOM4", "U", "c_room4", "GothicCommode_01", 11.2, 11.58, 180, "Search the drawers")
HIDE("U", "h_room4", "GothicCabinet_01", 12.3, 8.98, 0); T("U", "note", "ines_note", 14.5, 11.6, 170, .62, model="note")
P("U", "suitcase", 13.0, 11.5, 170); P("U", "vintage_oil_lamp", 14.35, 11.65, 0, .617, .6, False); L("U", "room4", 14.35, 11.5, .95, "lamp", .4, 4)
# ---- Bathroom
P("U", "bath", 15.5, 7.0, 90); HIDE("U", "h_bath", "", 15.5, 7.0, -90, "bath", "shower curtain")
P("U", "sink", 12.6, 5.98, 0); P("U", "toilet", 14.1, 6.1, 0); T("U", "medcab", "medcab", 12.6, 5.8, 0, 1.45)
P("U", "bulb", 12.8, 7, 0, 2.15, col=False); L("U", "bath", 12.8, 7, 2.1, "bulb", .5, 4.5, (.85, .95, .85)); P("U", "wooden_stool_01", 11.0, 8.0)
S("MAIN", "U", 11.0, 8.0, .45); S("MAIN", "U", 14.1, 5.95, .86)
# ---- Nursery
P("U", "old_bed_frame", 12.3, 1.0, 0, s=.82, tag="bed"); P("U", "mattress", 12.3, 1.0, 0, .38, .82, False); HIDE("U", "h_bed5", "", 12.3, 1.0, 0, "bed", "bed", .82)
P("U", "old_bed_frame", 14.5, 1.0, 0, s=.82, tag="bed"); P("U", "mattress", 14.5, 1.0, 0, .38, .82, False)
P("U", "side_table_01", 12.9, 5.25, 180, s=1.1); T("U", "dollhouse", "dollhouse", 12.9, 5.25, 180, .606)
P("U", "horse", 11.2, 3.9, 120); P("U", "wheelchair_01", 15.2, 3.0, -70); P("U", "rug_round", 13.2, 3.2, 0, .012, col=False)
T("U", "dumbwaiter", "lift_u", 15.45, 5.15, -90, dest="G"); T("U", "pickup", "card_clara", 14.5, 1.2, 25, .56, item="card_clara")
T("U", "note", "nursery_note", 12.3, 1.25, -15, .56, model="note"); P("U", "vintage_oil_lamp", 13.4, .4, 0, .86, .6, False)
P("U", "painted_wooden_nightstand", 13.4, .38, 0); L("U", "nursery", 13.4, .6, 1.25, "lamp", .45, 5, (1, .6, .4))
S("NURSERY", "U", 10.6, 5.2, .01, True)
# ---- Attic
T("A", "ladder", "ladder_down", 9.3, 8.4, 0, dest="U"); T("A", "projector", "projector", 6.6, 6, -90, .466)
P("A", "wooden_crate_02", 6.6, 6, 0); P("A", "projector_screen", 3.9, 6, 90); T("A", "suitcase_ruth", "suitcase_ruth", 11.6, 4.6, -90)
P("A", "vintage_day_bed", 11.4, 7.9, -90); P("A", "cardboard_box_01", 8.0, 3.3, 20); P("A", "cardboard_box_01", 8.6, 3.2, -30); P("A", "cardboard_box_01", 8.2, 3.2, 50, .345, .8, False)
P("A", "Rockingchair_01", 5.2, 8.0, 120); P("A", "marble_bust", 10.2, 3.2, 10); P("A", "old_bed_frame", 4.6, 3.6, 90); P("A", "mannequin", 7.0, 8.6, 160, tag="mannequin")
P("A", "crate_closed", 12.0, 6.2, -80); P("A", "wooden_lantern_01", 10.9, 5.3, 0, col=False); L("A", "attic", 10.9, 5.3, .5, "lamp", .45, 5)
S("ATTIC", "A", 8.6, 3.2, .36); S("ATTIC", "A", 12.0, 6.2, .32, True); S("ATTIC", "A", 5.2, 4.6, .01, True)
# ---- Cellar
T("C", "fusebox", "fusebox", 7.6, 11.78, 180, 1.15, model="power_box_01"); P("C", "wine_barrel_01", 5.6, 11.4); P("C", "wine_barrel_01", 5.55, 10.55, 30)
HIDE("C", "h_cellar", "locker", 9.0, 11.6, 180, label="locker"); P("C", "Shelf_01", 10.75, 11.0, -90); T("C", "pickup", "battery", 10.3, 9.9, 20, .31, item="battery")
P("C", "crate_closed", 10.35, 9.9, 90); P("C", "bulb", 8.0, 8.8, 0, 2.05, col=False); L("C", "cellar", 8.0, 8.8, 2.0, "bulb", .5, 5.5)
P("C", "bottle", 10.75, 10.8, 0, .93, col=False); P("C", "bottle_b", 10.75, 11.05, 0, .93, col=False); P("C", "bottle", 10.75, 11.25, 0, 1.27, col=False)
BOX("CELLAR", "C", "c_cellar", "vintage_wooden_drawer_01", 5.65, 9.0, 90, "Search the drawers", .8)
S("CELLAR", "C", 10.75, 10.6, .925); S("CELLAR", "C", 5.6, 11.4, .88); S("CELLAR", "C", 6.2, 6.2, .01, True)
# ---- Boiler room
P("C", "boiler_tank", 14.6, 8.4, -90); T("C", "valves", "valves", 13.2, 11.85, 180, 0); L("C", "boiler", 13.6, 8.4, .55, "fire", 1.0, 4.5, (1, .4, .12))
P("C", "wooden_crate_01", 11.7, 6.2, 0); P("C", "trash_can", 15.4, 11.4, 30, s=.8); BOX("CELLAR", "C", "c_boiler", "treasure_chest", 11.6, 11.3, 90, "Search the chest", .9)
T("C", "note", "boiler_note", 11.95, 6.2, 10, .356, model="note"); P("C", "rusted_spade_01", 15.8, 6.0, -60, col=False)
S("CELLAR", "C", 11.6, 6.2, .36, True); S("CELLAR", "C", 15.2, 11.2, .01)
# ---- Luggage store
for i, (x, z, r, y) in enumerate([(1.0, .5, 5, 0), (1.8, .45, -4, 0), (2.7, .5, 8, 0), (3.6, .45, 0, 0), (1.3, .5, 3, .57), (2.3, .47, -6, .57), (3.2, .45, 4, .57), (1.9, .47, 0, 1.14), (.45, 2.0, 88, 0), (.45, 2.9, 94, 0), (.45, 2.4, 90, .57)]):
    P("C", "suitcase_b" if i % 3 else "suitcase", x, z, r, y, col=None if y == 0 else False)
P("C", "round_wooden_table_01", 4.4, 3.2, 0, s=.8); T("C", "note", "belongings", 4.4, 3.2, 30, .806, model="note"); P("C", "vintage_pocket_watch", 4.6, 3.0, 40, .806, col=False)
P("C", "mannequin", 7.9, 1.0, -45, tag="mannequin"); P("C", "mannequin", 7.2, .7, -20, tag="mannequin"); P("C", "vintage_crutches_01", .4, 4.9, 80, col=False)
HIDE("C", "h_luggage", "GothicCabinet_01", 2.9, 5.0, 180); P("C", "bulb", 4.4, 3.2, 0, 2.05, col=False); L("C", "luggage", 4.4, 3.2, 2.0, "bulb", .35, 5)
S("CELLAR", "C", 4.2, 3.4, .81); S("CELLAR", "C", 6.0, 4.9, .01, True)
# ---- Passage and cell
T("C", "steam", "steam", 4.2, 7.2, 90); T("C", "pickup", "crowbar", .6, 6.4, 40, .02, item="crowbar"); P("C", "wooden_crate_02", .5, 7.8, 0); P("C", "bulb", 2.5, 7.2, 0, 2.05, col=False)
L("C", "passage", 2.5, 7.2, 2.0, "bulb", .35, 4.5, (1, .6, .4)); T("C", "ines", "ines", 1.1, 11.2, 60); P("C", "old_bed_frame", 4.35, 10.9, 180); P("C", "mattress", 4.35, 10.9, 180, .46, col=False)
P("C", "wooden_bucket_01", 3.3, 11.5, 0); L("C", "cell", 2.5, 10.3, 2.0, "bulb", .25, 4.5, (.8, .9, 1)); P("C", "bulb", 2.5, 10.3, 0, 2.05, col=False)
T("C", "note", "ines_cell", 2.2, 11.86, 180, 1.2, model="scratches", pinned=True)
# ---- Garage
T("G", "car", "car", 18.7, 8.9, 0, model="covered_car"); P("G", "steel_frame_shelves_01", 16.45, 9.5, 90); P("G", "old_tyre", 20.6, 6.2, -60, col=False)
P("G", "old_tyre", 20.4, 6.0, 20, col=False); P("G", "metal_toolbox", 16.45, 9.4, 90, .92, col=False); P("G", "wooden_ladder", 20.4, 11.0, -90); P("G", "bulb", 18.6, 7.0, 0, 2.25, col=False)
L("G", "garage", 18.6, 7.0, 2.2, "bulb", .5, 5.5); T("G", "shutter", "shutter", 18.6, 12, 0); T("G", "note", "car_note", 16.45, 9.75, 100, .925, model="note")
P("G", "cardboard_box_01", 16.45, 9.9, 90, .48, .8, False); S("YARD", "G", 16.4, 7.8, .01, True)
# ---- Shed
P("G", "steel_frame_shelves_01", 22.6, -10.2, -90, s=.95); T("G", "pickup", "bolt_cutters", 22.55, -10.0, 0, .88, item="bolt_cutters"); T("G", "pickup", "petrol", 19.8, -11.3, 30, .0, item="petrol")
P("G", "wooden_axe", 19.2, -9.4, 90, col=False); P("G", "handsaw_wood", 22.55, -10.45, 80, 1.3, col=False); L("G", "shed", 21, -10.2, 1.9, "bulb", .4, 4.5); P("G", "bulb", 21, -10.2, 0, 1.95, col=False)
P("G", "wine_barrel_01", 19.6, -9.2, 0)
# ---- Yard
T("G", "padlock", "shed_lock", 20.62, -8.29, 0, 1.0); T("G", "well", "well", 3, -8); P("G", "rusted_spade_01", -1.0, -10.4, 30, -.2, col=False)
for i, (x, n) in enumerate([(-2.6, "EDITH"), (-1.7, "CLARA"), (-.8, "THOMAS")]): P("G", "grave", x, -11.4, [3, -4, 2][i], -.05, tag="grave_" + n)
T("G", "note", "graves", -1.7, -11.3, 0, .55, model="", invisible=True); P("G", "wooden_crate_01", 6.3, -1.1, 15); P("G", "wine_barrel_01", 10.3, -.9, 0); P("G", "trash_can", 15.2, -1.0, 0)
P("G", "wooden_bucket_01", 4.4, -7.2, 0, -.02); L("G", "yard", 13.2, -.4, 2.3, "yard", .7, 8, (1, .75, .45)); P("G", "sconce", 13.9, -.2, 180, 1.9, col=False)
S("YARD", "G", 6.3, -1.1, .33, True); S("YARD", "G", 15.6, -6.0, -.02, True); S("YARD", "G", -3.6, -5.0, -.02, True)
# ---- Front
P("G", "sconce", 9.0, 12.2, 0, 1.75, col=False); L("G", "porch", 9.0, 12.6, 1.95, "yard", 1.2, 9, (1, .72, .42)); P("G", "sign", 5.4, 26.6, 0, -.03)
P("G", "car_player", 12.8, 32.4, 78, -.03); L("G", "carlight", 14.9, 31.9, .75, "car", .0, 14, (1, .85, .6)); L("G", "sign", 5.4, 27.3, .5, "lamp", .5, 4)
P("G", "large_iron_gate", 8, 28.0, 0, -.03, col=False, tag="gate"); P("G", "street_lamp_01", 10.6, 27.2, 0, -.03); L("G", "gate", 10.6, 27.2, 3.4, "yard", 1.2, 10, (1, .8, .55))

RAMPS = [  # stairs collision: x0, x1, z_top, y_top, z_bottom, y_bottom
    (8.8, 10, STAIR_Z0, U, STAIR_Z1, G), (8.8, 10, STAIR_Z0, G, STAIR_Z1, C)]
# Pell's walk: name, level, x, z, weight. He may only use a point when its door is open to him.
PATROL = [("hall", "G", 7.4, 10.4, 2), ("hall_back", "G", 7.6, 2.4, 2), ("parlour", "G", 4.4, 10.2, 2), ("parlour2", "G", 3.0, 7.7, 1), ("dining", "G", 4.9, 2.4, 2),
    ("dining2", "G", 1.0, 5.2, 1), ("kitchen", "G", 11.8, 2.2, 2), ("kitchen2", "G", 14.4, 3.8, 1), ("utility", "G", 11.6, 6.9, 1), ("office", "G", 11.4, 10.4, 1), ("office2", "G", 14.2, 9.6, 1),
    ("landing", "U", 7.5, 9.4, 2), ("landing2", "U", 7.4, 3.0, 2), ("room1", "U", 4.4, 1.7, 2), ("room2", "U", 3.6, 5.8, 1), ("room3", "U", 4.0, 10.3, 2), ("room4", "U", 11.8, 10.4, 1),
    ("bath", "U", 12.4, 7.2, 1), ("nursery", "U", 11.6, 2.6, 1), ("cellar", "C", 7.6, 8.0, 1), ("boiler", "C", 12.6, 9.8, 1), ("luggage", "C", 5.8, 3.8, 1), ("passage", "C", 2.4, 7.2, 1),
    ("yard", "G", 11.0, -3.0, 1), ("well", "G", 5.2, -6.6, 1), ("yard2", "G", 18.5, -4.0, 1), ("garage", "G", 17.2, 7.0, 1)]
# Creaking boards and the bell wires laid from night two
CREAKS = [("G", 7.4, 5.4), ("G", 7.0, 8.2), ("G", 4.8, 8.0), ("G", 4.9, 1.2), ("G", 9.4, 4.6), ("U", 7.5, 6.9), ("U", 7.4, 1.6), ("U", 4.6, 10.0), ("U", 5.0, 5.6), ("U", 12.0, 3.4), ("U", 8.3, 10.2), ("U", 4.9, 2.4)]
WIRES = [("G", 7.4, 6.2, 0, 2), ("U", 7.4, 4.6, 0, 2), ("G", 11.4, 7.1, 90, 2), ("G", 5.0, 3.0, 90, 3), ("U", 7.4, 8.9, 0, 3), ("C", 8.0, 7.4, 0, 3), ("G", 12.5, 4.6, 0, 4), ("G", 5.2, 9.2, 90, 4), ("U", 9.3, 7.0, 90, 4)]
BUILDINGS = {"house": (0, 0, 16, 12), "garage": (16, 5.5, 21, 12), "shed": (19, -12, 23, -8.5)}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../level/layout.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rooms = {k: dict(y=LV[r[0]], poly=r[1], h=r[2], surface=r[7]) for k, r in ROOMS.items()}
    def axis(lv, x, z):      # 0: the wall runs along x
        for r in ROOMS.values():
            for (a, b), (c, d) in zip(r[1], r[1][1:] + r[1][:1]):
                if r[0] == lv and abs(b - d) < .01 and abs(z - b) < .02 and min(a, c) <= x <= max(a, c): return 0
        return 1
    doors = [dict(ax=axis(d[1], d[2], d[3]), id=d[0], y=LV[d[1]], x=d[2], z=d[3], w=d[4], model=d[5], lock=d[6], label=d[7]) for d in DOORS]
    json.dump(dict(levels=LV, rooms=rooms, doors=doors, door_h=DOOR_H, props=PROPS, lights=LIGHTS, act=ACT, spots=SPOTS, ramps=RAMPS,
                   patrol=[dict(n=p[0], p=[p[2], LV[p[1]], p[3]], w=p[4]) for p in PATROL], creaks=[[c[1], LV[c[0]], c[2]] for c in CREAKS],
                   wires=[dict(p=[w[1], LV[w[0]], w[2]], r=w[3], night=w[4]) for w in WIRES]), open(out, "w"), indent=1)
    used = sorted({p["n"] for p in PROPS} | {a.get("model") or "" for a in ACT} | {d[5] for d in DOORS} - {""})
    have = os.path.join(os.path.dirname(out), "../assets/props")
    print("props", len(PROPS), "acts", len(ACT), "spots", len(SPOTS)); print("to model:", [u for u in used if u and not os.path.isdir(f"{have}/{u}")])
