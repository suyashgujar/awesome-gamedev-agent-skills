"""Writes ../materials/*.tres (one per name used in the Sculta models) and the textures they need in ../assets/tex.

    python3 materials.py            uses scans already in assets/tex, downloads the missing ones (CC0)"""
import io, json, os, sys, urllib.request, zipfile, concurrent.futures as cf
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(HERE + "/.."); TEX = ROOT + "/assets/tex"; SRC = HERE + "/_src/tex2k"
BIG = set("""herringbone_parquet old_wooden_floor_02 dark_wooden_planks old_stone_wall brick_wall_003 concrete_floor_worn_001 concrete_wall_006 damaged_plaster
 painted_plaster_wall plaster_grey_04 beige_wall_001 exterior_wall_cladding roof_tiles brown_mud_leaves_01 raw_plank_wall long_white_tiles old_linoleum_flooring_01 floor_tiles_06 asphalt_02 lacquered_cherry_wood dark_wood castle_wall_slates monastery_stone_floor""".split())
M = {}
def m(name, tex=None, size=1.0, tint=(1, 1, 1), **k): M[name] = dict(tex=tex, size=size, tint=tint, **k)
PALE = (.42, .30, .19)
# woods: size is metres per tile, along and across the grain
m("walnut", "lacquered_cherry_wood", 1.1, (1.5, 1.22, 1.0), rough_mul=.8, wear=.55, wear_color=(.21, .125, .07), dust=.5, dirt=.5, micro=.10)
m("walnut_figured", "dark_wood", .8, (.62, .5, .42), rough_mul=.55, wear=.3, wear_color=(.21, .125, .07), dust=.4, dirt=.4, micro=.10, sat=.62)
m("wood_dark", "dark_wood", 1.0, (.46, .38, .33), rough_mul=.8, wear=.5, wear_color=(.20, .125, .07), dust=.5, sat=.62)
m("wood_door", "dark_wood", 1.2, (.5, .43, .38), rough_mul=.72, wear=.45, wear_color=(.20, .13, .08), dirt=.6, micro=.10, sat=.62)
m("wood_mid", "fine_grained_wood", .9, (1.15, .98, .82), rough_mul=.85, wear=.5, wear_color=PALE, dust=.5, turn=1)
m("oak", "oak_veneer_01", 1.0, (.62, .5, .38), rough_mul=.9, wear=.4, wear_color=PALE, dust=.45, dirt=.6, turn=1)
m("oak_dark", "oak_veneer_01", 1.0, (.34, .25, .18), rough_mul=.8, wear=.5, wear_color=(.45, .32, .2), dust=.45, dirt=.6, turn=1)
m("wood_old", "fine_grained_wood", .8, (2.6, 2.35, 2.05), sat=.7, wear=.35, wear_color=(.42, .35, .27), dust=.5, dirt=.8, stains=.6, bump=.5, turn=1)
m("wood_rough", "raw_plank_wall", 1.6, (.62, .52, .43), wear=.3, wear_color=PALE, dust=.5, dirt=.8)
m("wood_cream", "painted_plaster_wall", 1.4, (.86, .78, .62), rough_mul=.75, wear=.95, wear_color=(.33, .23, .14), dirt=.75, bump=1.0, micro=.10)
m("wood_white", "painted_plaster_wall", 1.4, (.88, .86, .79), rough_mul=.7, wear=.8, wear_color=(.42, .33, .23), dirt=.7, bump=1.0, micro=.10)
m("wood_green", "painted_plaster_wall", 1.4, (.30, .37, .29), rough_mul=.75, wear=.95, wear_color=(.36, .26, .16), dirt=.7, bump=1.0)
m("wood_blue", "painted_plaster_wall", 1.4, (.34, .42, .47), rough_mul=.75, wear=.95, wear_color=(.40, .30, .20), dirt=.7, bump=1.0)
m("wood_red", "painted_plaster_wall", 1.4, (.42, .12, .09), rough_mul=.7, wear=.9, wear_color=(.40, .28, .18), dirt=.7, bump=.8)
m("beams", "dark_wooden_planks", 1.6, (.55, .45, .38), wear=.4, wear_color=(.36, .27, .19), dirt=.8)
m("planks", "dark_wooden_planks", 2.0, (.95, .82, .7), wear=.3, wear_color=(.42, .33, .24), dirt=.8, stains=.5)
m("handle_wood", "oak_veneer_01", .5, (.60, .44, .30), rough_mul=.7, wear=.4, wear_color=(.7, .56, .4), dirt=.7, turn=1)
# metals
m("brass", "Metal034", .5, (.72, .60, .42), metal=1, rough_mul=.9, rough_add=.08, dirt=.55, dirt_color=(.07, .05, .02), micro=.35, wear=.3, wear_color=(.85, .67, .36), wear_rough=.2, wear_metal=1)
m("brass_old", "Metal034", .5, (.42, .34, .25), metal=1, rough_mul=1, rough_add=.18, dirt=.8, dirt_color=(.045, .035, .02), micro=.35, wear=.75, wear_color=(.75, .57, .30), wear_rough=.25, wear_metal=1)
m("gilt", "Metal034", .4, (.58, .44, .25), metal=1, rough_add=.30, dirt=.42, dirt_color=(.10, .06, .03), wear=.6, wear_color=(.30, .12, .07), wear_rough=.8, bump=.6)
m("copper", "Metal034", .5, (.72, .32, .20), metal=1, rough_add=.15, dirt=.6, dirt_color=(.05, .07, .05), micro=.3)
m("steel", "Metal009", .5, (.62, .62, .64), metal=1, rough_mul=1, dirt=.6, micro=.3, wear=.3, wear_color=(.7, .7, .72), wear_rough=.25, wear_metal=1)
m("chrome", "Metal041A", .5, (.85, .86, .88), metal=1, rough_mul=.35, dirt=.5, micro=.35)
m("silver", "Metal041A", .4, (.78, .74, .66), metal=1, rough_mul=.6, dirt=.65, dirt_color=(.05, .04, .035), micro=.35)
m("iron", "Metal046B", .8, (.62, .60, .60), metal=.75, rough_mul=1.1, dirt=.6, wear=.6, wear_color=(.42, .40, .39), wear_rough=.4, wear_metal=1, bump=1.0)
m("iron_rust", "rusty_metal_04", .9, (.62, .55, .5), metal=.25, dirt=.6, wear=.5, wear_color=(.40, .38, .36), wear_rough=.45, wear_metal=.9, bump=.6)
m("rust", "rust_coarse_01", 1.0, (.75, .62, .55), metal=.1, dirt=.6, bump=.8)
m("metal_green", "green_metal_rust", 1.1, (.95, .98, .88), rough_mul=.9, wear=.85, wear_color=(.26, .15, .09), wear_rough=.8, dirt=.6)
m("metal_blue", "blue_metal_plate", 1.1, (1, 1, 1), wear=.85, wear_color=(.30, .28, .27), wear_rough=.45, wear_metal=.8, dirt=.6)
m("metal_grey", "green_metal_rust", 1.2, (.17, .185, .18), mono=1, mean=.24, wear=.85, wear_color=(.25, .15, .1), wear_rough=.8, dirt=.65)
m("metal_red", "green_metal_rust", 1.2, (.36, .05, .035), mono=1, mean=.24, wear=.85, wear_color=(.32, .30, .29), wear_rough=.4, wear_metal=.9, dirt=.6)
m("enamel", "Porcelain002", .8, (.80, .79, .72), rough_mul=1, rough_add=.12, wear=.75, wear_color=(.06, .045, .04), wear_rough=.8, dirt=.7, micro=.3)
m("enamel_cream", "Porcelain002", .8, (.76, .69, .52), rough_add=.14, wear=.8, wear_color=(.09, .05, .035), wear_rough=.85, dirt=.7, micro=.3)
m("enamel_blue", "Porcelain002", .5, (.035, .06, .13), rough_add=.10, wear=.9, wear_color=(.03, .028, .03), wear_rough=.7, dirt=.5)
# stone, clay and glazed ware
m("ceramic", "Porcelain002", .6, (.84, .82, .76), rough_add=.06, dirt=.55, dirt_color=(.20, .14, .08), micro=.2, wear=.25, wear_color=(.45, .36, .27), wear_rough=.8)
m("ceramic_blue", "Porcelain002", .6, (0.150, 0.190, 0.245), rough_add=.08, dirt=.4, micro=.2, wear=.35, wear_color=(.72, .68, .60))
m("ceramic_brown", "Porcelain002", .6, (.23, .12, .06), rough_add=.12, dirt=.5, micro=.2, wear=.3, wear_color=(.52, .38, .25))
m("terracotta", "concrete_wall_006", .7, (1.25, .62, .42), dirt=.7, wear=.5, wear_color=(.55, .30, .20), bump=1.0)
m("marble", "beige_wall_001", .8, (1.18, 1.2, 1.18), rough_mul=.55, dirt=.8, dirt_color=(.16, .13, .10), wear=.3, wear_color=(.75, .72, .66), micro=.2, bump=.4)
m("marble_dark", "Metal046B", 1.2, (.50, .42, .40), rough_mul=.4, dirt=.5, micro=.25, wear=.3, wear_color=(.4, .37, .35))
m("stone", "plaster_grey_04", 1.2, (.72, .70, .64), normal_strength=1.4, dirt=.8, wear=.5, wear_color=(.52, .50, .45), bump=2.0)
m("stone_grave", "concrete_wall_006", 1.0, (1.1, 1.12, 1.05), normal_strength=1.5, dirt=.9, dirt_color=(.05, .065, .035), wear=.4, wear_color=(.5, .5, .46), bump=2.5)
m("plaster", "beige_wall_001", 1.0, (1.15, 1.15, 1.12), dirt=.8, dirt_color=(.13, .10, .08), wear=.5, wear_color=(.72, .70, .65), bump=1.0)
m("soot", "concrete_wall_006", 1.0, (.16, .14, .13), dirt=.6, normal_strength=1.4)
m("coal", "castle_wall_slates", .5, (.07, .07, .075), rough_mul=.6, dirt=.3, normal_strength=1.5)
m("ash", "beige_wall_001", .3, (.55, .53, .52), dirt=.6, normal_strength=1.5)
# cloth and leather
m("leather", "brown_leather", .5, (.95, .85, .78), rough_mul=.85, wear=.7, wear_color=(.38, .24, .14), wear_rough=.75, dirt=.5, bump=.5, micro=.2)
m("leather_dark", "brown_leather", .5, (.42, .34, .32), rough_mul=.75, wear=.6, wear_color=(.28, .18, .11), dirt=.5, bump=.5, micro=.2)
m("leather_green", "brown_leather", .5, (0.0378, 0.063, 0.042), mono=1, mean=.12, rough_mul=.75, wear=.5, wear_color=(.30, .27, .17), dirt=.4, bump=.4, micro=.2)
m("velvet_red", "velour_velvet", .35, (0.113, 0.0147, 0.0147), mono=1, mean=.18, fuzz=.6, wear=.2, wear_color=(.30, .13, .10), wear_rough=.95, dirt=.4, bump=.35)
m("velvet_green", "velour_velvet", .35, (0.0315, 0.0546, 0.0357), mono=1, mean=.18, fuzz=.6, wear=.45, wear_color=(.27, .28, .2), wear_rough=.95, dirt=.4, bump=.35)
m("damask_red", "floral_jacquard", .42, (0.084, 0.0147, 0.0126), mono=1, mean=.075, fuzz=.35, wear=.2, wear_color=(.34, .17, .12), wear_rough=.95, dirt=.45, bump=.5)
m("damask_green", "floral_jacquard", .42, (0.026, 0.040, 0.030), mono=1, mean=.075, fuzz=.35, wear=.2, wear_color=(.34, .17, .12), wear_rough=.95, dirt=.45, bump=.5)
m("damask_gold", "floral_jacquard", .42, (0.26, 0.192, 0.093), mono=1, mean=.075, fuzz=.3, wear=.4, wear_color=(.48, .4, .27), wear_rough=.95, dirt=.5, bump=.5)
m("curtain_red", "velour_velvet", .5, (0.0882, 0.0126, 0.0126), mono=1, mean=.18, fuzz=.5, dirt=.5, dust=.1, bump=.5)
m("curtain_cream", "rough_linen", .5, (0.341, 0.298, 0.223), mono=1, mean=.38, fuzz=.2, dirt=.6, dirt_color=(.18, .13, .07))
m("lace", "Fabric062", .3, (0.384, 0.353, 0.285), dirt=.5, dirt_color=(.2, .14, .08))
m("linen", "rough_linen", .4, (0.409, 0.378, 0.316), mono=1, mean=.38, dirt=.6, dirt_color=(.24, .17, .09), bump=.7, stains=.5)
m("linen_dirty", "rough_linen", .4, (0.298, 0.254, 0.186), mono=1, mean=.38, dirt=.9, dirt_color=(.13, .085, .045), bump=.9, stains=1)
m("wool_grey", "poly_wool_herringbone", .22, (0.126, 0.122, 0.118), mono=1, mean=.22, fuzz=.35, dirt=.4)
m("wool_brown", "poly_wool_herringbone", .22, (0.084, 0.0609, 0.042), mono=1, mean=.22, fuzz=.35, dirt=.4)
m("wool_black", "poly_wool_herringbone", .22, (.055, .052, .055), mono=1, mean=.22, fuzz=.3, dirt=.3)
m("knit_moss", "Fabric030", .22, (.060, .066, .050), mono=1, mean=.12, fuzz=.4, dirt=.6, bump=1.0, normal_strength=1.4)
m("wool_blanket", "Fabric030", .4, (0.21, 0.0672, 0.0546), mono=1, mean=.12, fuzz=.5, dirt=.5, bump=.8)
m("tweed", "poly_wool_herringbone", .22, (0.0924, 0.084, 0.0588), mono=1, mean=.22, fuzz=.3, dirt=.4)
m("cotton_white", "rough_linen", .3, (0.434, 0.415, 0.372), mono=1, mean=.38, dirt=.5, dirt_color=(.25, .18, .1), bump=.4)
m("cotton_blue", "rough_linen", .3, (0.101, 0.126, 0.155), mono=1, mean=.38, dirt=.5, bump=.4)
m("silk_red", "crepe_satin", .3, (.25, .03, .035), mono=1, mean=.45, rough_mul=.6, dirt=.3)
m("knit", "ribbed_corduroy", .25, (0.126, 0.113, 0.0798), mono=1, mean=.35, fuzz=.4, dirt=.4)
m("sacking", "hessian_230", .5, (.72, .62, .48), dirt=.7, bump=.7)
m("cord_gold", "Metal034", .1, (.38, .26, .11), rough_add=.5, dirt=.6, fuzz=.2)
m("rope", "hessian_230", .15, (.70, .58, .42), dirt=.6)
m("wicker", "Wicker007A", .35, (.72, .58, .42), dirt=.6)
m("cardboard", "Cardboard004", .9, (.50, .44, .37), sat=.75, dirt=.6, wear=.5, wear_color=(.62, .5, .36), wear_rough=.95, bump=.6, stains=.6)
m("paper", "Paper002", .5, (.80, .70, .52), dirt=.4, dirt_color=(.32, .22, .11), stains=.4)
m("paper_dark", "Paper006", .5, (.62, .52, .40), dirt=.5)
m("book_red", "book_pattern", .5, (.27, .05, .04), mono=1, mean=.3, wear=.8, wear_color=(.45, .33, .22), dirt=.5) if False else m("book_red", "brown_leather", .4, (.27, .055, .04), mono=1, mean=.12, wear=.8, wear_color=(.5, .38, .26), dirt=.5)
m("book_green", "brown_leather", .4, (.07, .12, .08), mono=1, mean=.12, wear=.8, wear_color=(.42, .38, .26), dirt=.5)
m("book_blue", "brown_leather", .4, (.055, .08, .14), mono=1, mean=.12, wear=.8, wear_color=(.42, .38, .30), dirt=.5)
m("book_tan", "brown_leather", .4, (.40, .27, .14), mono=1, mean=.12, wear=.8, wear_color=(.60, .48, .32), dirt=.5)
m("rubber", "Metal046B", .5, (.13, .125, .12), rough_mul=1.5, dirt=.6, dirt_color=(.10, .085, .06))
m("black", "Porcelain002", .5, (.022, .021, .022), rough_add=.2, dirt=.4, dirt_color=(.07, .06, .05), micro=.3, wear=.4, wear_color=(.14, .13, .12))
m("bakelite", "Porcelain002", .5, (.045, .022, .014), rough_add=.14, dirt=.4, micro=.3, wear=.4, wear_color=(.18, .10, .06))
m("ivory", "Porcelain002", .5, (.74, .67, .50), rough_add=.2, dirt=.6, dirt_color=(.22, .15, .07), micro=.2)
m("plastic_cream", "Porcelain002", .5, (.68, .62, .48), rough_add=.25, dirt=.6, micro=.2)
m("wax", "Porcelain002", .3, (.72, .62, .43), rough_add=.35, dirt=.35, dirt_color=(.25, .16, .07), specular=.6)
m("soap", "Porcelain002", .3, (.60, .62, .44), rough_add=.35, dirt=.3)
m("red_paint", "Porcelain002", .5, (.38, .04, .03), rough_add=.25, dirt=.5, wear=.8, wear_color=(.40, .28, .18))
m("yellow_paint", "Porcelain002", .5, (.55, .38, .09), rough_add=.25, dirt=.5, wear=.8, wear_color=(.40, .28, .18))
m("blue_paint", "Porcelain002", .5, (.09, .16, .26), rough_add=.25, dirt=.5, wear=.8, wear_color=(.40, .28, .18))
m("ink", "Paper006", .5, (.05, .04, .035), dirt=.2)
m("car_paint", "Metal046B", 2.0, (.045, .10, .115), mono=.55, mean=.06, rough_mul=.30, dirt=.42, dirt_color=(.10, .08, .055), wear=.4, wear_color=(.25, .14, .09), micro=.2, specular=.7)
m("car_cream", "Porcelain002", 2.0, (.62, .57, .45), rough_add=.10, dirt=.75, dirt_color=(.12, .09, .06), wear=.5, wear_color=(.25, .13, .08), micro=.2)
m("bark", "pine_bark", .9, (.42, .38, .34), dirt=.4, normal_strength=1.4)
m("grass_dead", "withered_grass", .5, (.34, .33, .20), dirt=.3)
m("leaves_dead", "brown_mud_leaves_01", .4, (.75, .55, .35), dirt=.3)
m("earth", "brown_mud_leaves_01", 1.2, (.42, .36, .30), dirt=.5)
m("foliage", "withered_grass", .4, (.10, .13, .06), dirt=.4)
m("bread", "Paper006", .2, (.70, .48, .28), dirt=.5, bump=2.0)
m("skin", "leather_white", .12, (.31, .185, .135), mono=1, mean=.28, rough_mul=.75, dirt=.35, dirt_color=(.22, .08, .06), normal_strength=.6, variation=0)
m("skin_pale", "leather_white", .12, (.32, .19, .14), mono=1, mean=.28, rough_mul=.75, dirt=.4, dirt_color=(.24, .10, .08), normal_strength=.5, variation=0)
m("hair_grey", "american_walnut_veneer", .06, (.30, .29, .27), mono=1, mean=.2, rough_mul=1.0, dirt=.6, variation=0, turn=1)
m("hair_dark", "american_walnut_veneer", .06, (.022, .015, .012), mono=1, mean=.2, rough_mul=1.1, dirt=.5, variation=0, turn=1)
# the building
W = dict(world=True)
m("floor_wood", "old_wooden_floor_02", 2.2, (1.05, .95, .86), rough_mul=.85, dirt=.75, stains=.7, micro=.2, variation=0)
m("floor_dark", "dark_wooden_planks", 2.4, (.80, .66, .55), rough_mul=.85, dirt=.75, stains=.7, micro=.2, variation=0)
m("parquet", "herringbone_parquet", 1.9, (.56, .43, .33), rough_mul=.7, dirt=.7, stains=.6, micro=.25, variation=0)
m("tiles_check", "floor_tiles_06", 2.0, (.95, .93, .88), rough_mul=.75, dirt=.8, stains=.6, micro=.25, variation=0)
m("lino", "old_linoleum_flooring_01", 1.8, (.55, .52, .43), rough_mul=.8, dirt=.85, stains=.9, micro=.25, variation=0)
m("tiles_white", "long_white_tiles", 1.5, (.82, .84, .78), rough_mul=.55, dirt=.9, dirt_color=(.15, .11, .07), stains=.7, micro=.2, variation=0)
m("ceiling", "painted_plaster_wall", 2.6, (.80, .76, .68), dirt=.85, dirt_color=(.16, .12, .08), stains=1.0, bump=1.0, variation=0)
m("plaster_old", "plaster_grey_04", 2.4, (1.12, 1.08, .92), dirt=.8, dirt_color=(.12, .10, .07), stains=1.0, variation=0)
m("plaster_dmg", "damaged_plaster", 2.2, (.75, .73, .69), dirt=.8, stains=.6, normal_strength=1.4, variation=0)
m("stone_wall", "old_stone_wall", 2.0, (.72, .69, .64), dirt=.85, dirt_color=(.045, .05, .035), stains=.6, normal_strength=1.7, variation=0)
m("brick_wall", "brick_wall_003", 1.8, (.68, .56, .50), dirt=.85, stains=.5, normal_strength=1.5, variation=0)
m("concrete", "concrete_floor_worn_001", 2.2, (1.15, 1.08, 1.0), dirt=.85, stains=1.0, rough_mul=.85, micro=.3, normal_strength=1.3, variation=0)
m("clad", "exterior_wall_cladding", 2.4, (.80, .82, .78), dirt=.8, stains=.7, variation=0)
m("roof", "roof_tiles", 2.0, (.30, .25, .24), dirt=.7, dirt_color=(.04, .05, .03), normal_strength=1.4, rough_mul=.7, variation=0)
m("ground", "brown_mud_leaves_01", 2.6, (.42, .40, .36), rough_mul=.72, dirt=.4, normal_strength=1.4, micro=.3, variation=0)
m("gravel", "gravel_floor", 1.6, (.42, .39, .36), rough_mul=.7, dirt=.6, normal_strength=1.5, variation=0)
m("asphalt", "asphalt_02", 3.0, (.42, .42, .44), rough_mul=.45, dirt=.4, micro=.4, variation=0)
m("trim", "lacquered_cherry_wood", 1.4, (1.35, 1.1, .9), rough_mul=.8, wear=.4, wear_color=(.34, .21, .12), dust=.6, dirt=.7, variation=0)
m("wood_wainscot", "dark_wood", 1.2, (.42, .35, .30), rough_mul=.75, wear=.35, wear_color=(.32, .21, .13), dirt=.75, variation=0, sat=.62)
m("wood_trimpaint", "painted_plaster_wall", 1.4, (.70, .65, .54), rough_mul=.75, wear=.7, wear_color=(.36, .27, .18), dirt=.85, bump=1.0, variation=0)
m("wood_ext", "painted_plaster_wall", 1.4, (.62, .60, .53), wear=.95, wear_color=(.30, .25, .20), dirt=.8, bump=1.0, variation=0)
for c, t in (("red", (.95, .85, .78)), ("green", (.95, .95, .85)), ("teal", (.95, .95, .9)), ("yellow", (.9, .85, .72)), ("blue", (.9, .92, .92))): m("wp_" + c, "wp_" + c, 1.06, t, dirt=.85, dirt_color=(.10, .075, .045), stains=1.0, bump=.6, rough_mul=.95, variation=0)
m("rug", "rug_persian", 1.0, (1, 1, 1), dirt=.55, fuzz=.2, uv1=True, stains=.5)
m("rug_round", "rug_round", 1.0, (1, 1, 1), dirt=.55, fuzz=.2, uv1=True)
m("runner_m", "rug_runner", 1.0, (1, 1, 1), dirt=.55, fuzz=.2, uv1=True)
# not lit by the surface shader
PLAIN = {"glass": dict(c=(.05, .06, .065, .22), r=.05, tr=1), "glass_green": dict(c=(.02, .07, .03, .72), r=.07, tr=1), "glass_brown": dict(c=(.12, .045, .01, .78), r=.07, tr=1), "glass_dark": dict(c=(.012, .014, .016, 1), r=.06), "mirror": dict(c=(.62, .63, .62, 1), r=.05, me=1),
         "liquid_red": dict(c=(.10, .005, .01, .92), r=.05, tr=1), "liquid_tea": dict(c=(.16, .06, .015, .9), r=.05, tr=1), "water": dict(c=(.02, .025, .028, .8), r=.03, tr=1), "bulb": dict(c=(1, .85, .6, 1), r=.4, em=(1, .70, .36), e=5.0), "flame": dict(c=(1, .7, .3, 1), r=1, em=(1, .55, .18), e=6.0), "ember": dict(c=(.2, .04, .01, 1), r=1, em=(1, .22, .04), e=2.2),
         "shade": dict(c=(.62, .46, .28, 1), r=.95, em=(1, .55, .22), e=.55, t="rough_linen", tile=.3), "shade_glass": dict(c=(.85, .72, .50, 1), r=.25, em=(1, .60, .26), e=1.2), "screen": dict(c=(.02, .02, .025, 1), r=.1, em=(.55, .65, .75), e=.6), "red_glow": dict(c=(.4, .02, .01, 1), r=.3, em=(1, .08, .03), e=1.5), "eye_white": dict(c=(.62, .56, .48, 1), r=.12), "eye_dark": dict(c=(.02, .016, .012, 1), r=.03), "eye_iris": dict(c=(.17, .20, .20, 1), r=.06), "eye_brown": dict(c=(.06, .035, .018, 1), r=.05), "lip": dict(c=(.30, .13, .11, 1), r=.45), "teeth": dict(c=(.52, .44, .28, 1), r=.25)}
IMG = {"img_family": "family", "img_art7": "art_7", "img_art8": "art_8", "img_art9": "art_9", "img_page": "page", "img_newspaper": "newspaper", "img_note": "note", "img_guestbook": "guestbook", "img_face_clock": "clock_dial", "img_scratches": "scratches", "img_art1": "art_1", "img_art2": "art_2", "img_art3": "art_3", "img_art4": "art_4", "img_art5": "art_5", "img_art6": "art_6", "img_sign": "sign", "img_gauge": "gauge", "img_label1": "label1", "img_label2": "label2", "img_label3": "label3", "img_calendar": "calendar", "img_tv": "tv", "img_plate": "plate", "img_sampler": "sampler", "img_map": "map"}

def get(u):
    for _ in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 asset-fetch"}), timeout=120).read()
        except Exception as e: err = e
    raise err
def fetch(t):
    """Put diff, nor and orm images for one scan into SRC."""
    if all(os.path.exists(f"{SRC}/{t}_{k}.jpg") for k in ("diff", "nor", "arm")): return
    if t[0].isupper():
        z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={t}_2K-JPG.zip"))); im = lambda k: next((Image.open(io.BytesIO(z.read(n))) for n in z.namelist() if n.endswith(f"_{k}.jpg")), None)
        c, n, r, a, me = im("Color"), im("NormalGL"), im("Roughness"), im("AmbientOcclusion"), im("Metalness"); L = lambda i, d: i.convert("L") if i else Image.new("L", c.size, d)
        c.convert("RGB").save(f"{SRC}/{t}_diff.jpg", quality=95); n.convert("RGB").save(f"{SRC}/{t}_nor.jpg", quality=95); Image.merge("RGB", (L(a, 255), L(r, 180), L(me, 0))).save(f"{SRC}/{t}_arm.jpg", quality=95)
    else:
        f = json.loads(get(f"https://api.polyhaven.com/files/{t}"))
        for k, o in (("Diffuse", "diff"), ("nor_gl", "nor"), ("arm", "arm")): open(f"{SRC}/{t}_{o}.jpg", "wb").write(get(f[k]["2k"]["jpg"]["url"]))
def shrink(t):
    for k in ("diff", "nor", "arm"):
        s = (2048 if t in BIG else 1024) // (2 if k == "arm" else 1); im = Image.open(f"{SRC}/{t}_{k}.jpg").convert("RGB"); im = im if im.size == (s, s) else im.resize((s, s), Image.LANCZOS); im.save(f"{TEX}/{t}_{k}.jpg", quality=84 if k == "diff" else 80)
def col(c): return "Vector3(%s)" % ", ".join(f"{x:g}" for x in c)

def write():
    out = ROOT + "/materials"; os.makedirs(out, exist_ok=True)
    for n, d in M.items():
        t = d["tex"]; own = t.startswith(("wp_", "rug_")); ext = "png" if os.path.exists(f"{TEX}/{t}_diff.png") else "jpg"; nor = t if os.path.exists(f"{TEX}/{t}_nor.jpg") else {"wp_": "Wallpaper", "rug": "Carpet016"}[t[:3]]
        if nor == "Wallpaper": nor = "Paper002"
        res = [("shader", "Shader", "res://shaders/surface.gdshader"), ("a", "Texture2D", f"res://assets/tex/{t}_diff.{ext}"), ("n", "Texture2D", f"res://assets/tex/{nor}_nor.jpg"), ("o", "Texture2D", f"res://assets/tex/{t if os.path.exists(f'{TEX}/{t}_arm.jpg') else nor}_arm.jpg"), ("g", "Texture2D", "res://assets/tex/grunge.png")]
        s = d["size"]; s = s if isinstance(s, tuple) else (s, s); p = {"albedo_tex": 'ExtResource("a")', "normal_tex": 'ExtResource("n")', "orm_tex": 'ExtResource("o")', "grunge_tex": 'ExtResource("g")', "metres": f"Vector2({s[0]:g}, {s[1]:g})", "tint": "Vector3(%g, %g, %g)" % d["tint"]}
        for k, v in d.items():
            if k in ("tex", "size", "tint", "uv1"): continue
            p[k] = col(v) if isinstance(v, tuple) else f"{float(v)}"
        if d.get("mono"): i = np.asarray(Image.open(f"{TEX}/{t}_diff.{ext}").convert("RGB").resize((64, 64)), float) / 255; p["mean"] = f"{((np.where(i <= .04045, i / 12.92, ((i + .055) / 1.055) ** 2.4)) @ [.3, .59, .11]).mean():.4f}"
        open(f"{out}/{n}.tres", "w").write(f'[gd_resource type="ShaderMaterial" load_steps={len(res) + 1} format=3]\n\n' + "\n".join(f'[ext_resource type="{b}" path="{c}" id="{a}"]' for a, b, c in res) + '\n\n[resource]\nshader = ExtResource("shader")\n' + "\n".join(f"shader_parameter/{k} = {v}" for k, v in p.items()) + "\n")
    for n, d in PLAIN.items():
        ext = f'[ext_resource type="Texture2D" path="res://assets/tex/{d["t"]}_nor.jpg" id="n"]\n\n' if "t" in d else ""
        s = f'[gd_resource type="StandardMaterial3D" format=3]\n\n{ext}[resource]\nalbedo_color = Color({", ".join(f"{x:g}" for x in d["c"])})\nroughness = {d["r"]}\n'
        if d.get("tr"): s += "transparency = 1\ndepth_draw_mode = 0\nmetallic_specular = 0.7\n"
        if d.get("me"): s += "metallic = 1.0\n"
        if "em" in d: s += "emission_enabled = true\nemission = Color(%g, %g, %g, 1)\nemission_energy_multiplier = %g\n" % (*d["em"], d["e"])
        if "t" in d: s += f'normal_enabled = true\nnormal_texture = ExtResource("n")\nuv1_scale = Vector3({1 / d["tile"]:g}, {1 / d["tile"]:g}, 1)\ncull_mode = 2\n'
        open(f"{out}/{n}.tres", "w").write(s)
    for n, t in IMG.items():
        f = next((f"{t}_diff.{e}" for e in ("jpg", "png") if os.path.exists(f"{TEX}/{t}_diff.{e}")), None)
        if not f: print("no picture yet:", t); continue
        rough = .35 if n.startswith(("img_art", "img_family")) else .8
        open(f"{out}/{n}.tres", "w").write(f'[gd_resource type="StandardMaterial3D" load_steps=2 format=3]\n\n[ext_resource type="Texture2D" path="res://assets/tex/{f}" id="t"]\n\n[resource]\nalbedo_texture = ExtResource("t")\nroughness = {rough}\ntexture_filter = 5\n' + ("transparency = 1\n" if t == "scratches" else ""))

if __name__ == "__main__":
    os.makedirs(SRC, exist_ok=True); names = sorted({d["tex"] for d in M.values() if not d["tex"].startswith(("wp_", "rug_"))} | {"Paper002", "Carpet016"})
    todo = [t for t in names if not os.path.exists(f"{TEX}/{t}_arm.jpg") or "--all" in sys.argv]
    with cf.ThreadPoolExecutor(8) as x: list(x.map(fetch, todo))
    with cf.ProcessPoolExecutor() as x: list(x.map(shrink, todo))
    write(); print(len(M) + len(PLAIN) + len(IMG), "materials,", len(names), "scans,", len(todo), "new")
