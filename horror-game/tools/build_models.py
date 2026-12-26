"""Blender: the props made for this game. Origin at the bottom centre, front towards -Y. Named child objects move in game."""
import bpy, math, sys
from blib import *
from mathutils import Vector
defmat("newsprint", "newspaper", 1); defmat("notepaper", "note", 1); defmat("bookpages", "guestbook", 1); defmat("portrait", "family", 1); defmat("tile_blue", "long_white_tiles", .8, (.55, .68, .72), .3)
defmat("wall_paint", "painted_plaster_wall", 1, (.78, .8, .74), .5); defmat("skin_wood", "dark_wood", .8, (1, .85, .7)); defmat("pink", None, 1, (.6, .25, .25), .6); defmat("green_paint", "painted_plaster_wall", 1, (.2, .3, .24), .5)
S = math.sin; Co = math.cos
M = {}
def model(f): M[f.__name__] = f; return f
def knob(m, at, mat="brass", r=.018): m.sphere(mat, r, at); m.cyl(mat, r * .5, .03, (at[0], at[1] + .015, at[2]), (90, 0, 0), seg=8)

def panel_door(mat, w, h=2.06, t=.045, rows=((.12, .82), (.98, 1.94)), cols=2, handle="brass"):
    m = Mesh("door"); m.box(mat, (w, t * .55, h), (w / 2, 0, h / 2)); st = .11
    for x in [st / 2, w - st / 2] + ([w / 2] if cols == 2 else []): m.box(mat, (st if x != w / 2 else .09, t, h), (x, 0, h / 2), bevel=.004)
    for z0, z1 in ((0, rows[0][0]), (rows[0][1], rows[1][0]), (rows[1][1], h)): m.box(mat, (w - .01, t, z1 - z0), (w / 2, 0, (z0 + z1) / 2), bevel=.004)
    for z0, z1 in rows:
        for c in range(cols):
            a = st + c * (w - 2 * st + .09) / cols if cols == 2 else st; b = a + ((w - 2 * st - .09) / 2 if cols == 2 else w - 2 * st); m.box(mat, (b - a - .06, t * .8, z1 - z0 - .06), ((a + b) / 2, 0, (z0 + z1) / 2), bevel=.012)
    for s in (-1, 1):
        m.box(handle, (.045, .008, .19), (w - .06, s * (t / 2 + .003), .98), bevel=.003); m.sphere(handle, .028, (w - .06, s * (t / 2 + .05), 1.02)); m.cyl(handle, .01, .05, (w - .06, s * (t / 2 + .025), 1.02), (90, 0, 0), seg=10); m.cyl("black", .006, .004, (w - .06, s * (t / 2 + .008), .93), (90, 0, 0), seg=8)
    for z in (.25, 1.8): m.cyl(handle, .009, .1, (0, t / 2, z), seg=8)
    return m
@model
def door(): panel_door("wood_dark", .93).obj()
@model
def door_front():
    m = panel_door("wood_dark", 1.08, t=.06, rows=((.14, .8), (.95, 1.5))); m.box("glass", (.7, .05, .34), (.54, 0, 1.73)); [m.box("wood_dark", (.02, .062, .34), (x, 0, 1.73)) for x in (.36, .54, .72)]; m.box("brass", (.24, .07, .05), (.54, 0, .9), bevel=.01); m.obj()
@model
def door_plank():
    m = Mesh("door"); w = .93
    for i in range(6): m.box("wood_old", (w / 6 - .006, .035, 2.06), ((i + .5) * w / 6, 0, 1.03), bevel=.004)
    for z in (.3, 1.05, 1.8): m.box("wood_old", (w - .06, .03, .13), (w / 2, .03, z), bevel=.004); m.box("iron", (w * .75, .008, .04), (w * .38, -.021, z)); [m.sphere("iron", .009, (w * .1 * k, -.026, z), seg=6) for k in range(1, 8, 2)]
    for s in (-1, 1): m.box("iron", (.05, .008, .2), (w - .07, s * .03, 1.0)); m.tube("iron", [(w - .07, s * .035, 1.06), (w - .07, s * .08, 1.05), (w - .07, s * .08, .94), (w - .07, s * .035, .93)], .008)
    m.obj()
@model
def door_iron():
    m = Mesh("door"); w = .93; m.box("rust", (w, .05, 2.06), (w / 2, 0, 1.03)); [m.box("iron", (.05, .062, 2.06), (x, 0, 1.03)) for x in (.03, w - .03)]; [m.box("iron", (w, .062, .06), (w / 2, 0, z)) for z in (.03, .7, 1.35, 2.03)]
    m.box("black", (.3, .064, .16), (w / 2, 0, 1.6)); [m.cyl("iron", .008, .16, (w / 2 - .12 + i * .06, -.03, 1.6), seg=8) for i in range(5)]
    for s in (-1, 1): m.box("iron", (.16, .03, .1), (w - .1, s * .04, 1.0), bevel=.006); m.ring("iron", .05, .008, (w - .1, s * .075, .93), (90, 0, 0))
    m.obj()
@model
def fireplace():
    m = Mesh("fireplace"); m.box("stone", (.28, .32, 1.08), (-.6, 0, .54), bevel=.012); m.box("stone", (.28, .32, 1.08), (.6, 0, .54), bevel=.012); m.box("stone", (1.48, .32, .24), (0, 0, 1.0), bevel=.01); m.box("wood_dark", (1.72, .42, .06), (0, -.03, 1.18), bevel=.012); m.box("black", (.94, .02, .9), (0, .15, .45)); m.box("brick", (.02, .3, .9), (-.45, .01, .45)); m.box("brick", (.02, .3, .9), (.45, .01, .45)); m.box("stone", (1.6, .55, .05), (0, -.3, .025), bevel=.01)
    for i in range(7): m.cyl("iron", .008, .5, (-.24 + i * .08, -.05, .12), (90, 0, 0), seg=6)
    for a, x, z in ((8, -.05, .2), (-14, .07, .21), (24, 0, .29)): m.cyl("bark", .05, .5, (x, .02, z), (0, 90, a), seg=9)
    e = MATS.setdefault("ember", dict(tex=None, tile=1, tint=(.3, .05, .01), rough=.9, metal=0, emit=(1, .28, .05), alpha=1, strength=5)); [m.sphere("ember", .035, (-.2 + i * .05, .0 + .03 * S(i * 3), .13), (1, 1, .6), 7) for i in range(9)]; m.obj()
@model
def reception():
    m = Mesh("reception"); m.box("wood_dark", (1.5, .06, 1.0), (0, -.24, .5)); m.box("wood_dark", (.05, .5, 1.0), (-.725, 0, .5)); m.box("wood_dark", (.05, .5, 1.0), (.725, 0, .5)); m.box("wood_mid", (1.62, .64, .045), (0, 0, 1.05), bevel=.012); m.box("wood_dark", (1.4, .46, .03), (0, 0, .6)); m.box("wood_dark", (1.54, .1, .12), (0, -.24, .06), bevel=.01)
    for i in range(4): m.box("wood_dark", (.29, .03, .66), (-.54 + i * .36, -.28, .55), bevel=.014)
    m.obj()
@model
def keyboard():
    m = Mesh("keyboard"); m.box("wood_mid", (.72, .025, .42), (0, 0, .21), bevel=.004); [m.box("wood_dark", s, a, bevel=.004) for s, a in (((.78, .04, .035), (0, 0, .43)), ((.78, .04, .035), (0, 0, -.01)), ((.035, .04, .46), (-.375, 0, .21)), ((.035, .04, .46), (.375, 0, .21)))]
    for r in range(2):
        for c in range(4): x, z = -.27 + c * .18, .32 - r * .2; m.tube("brass", [(x, -.01, z), (x, -.035, z), (x, -.04, z + .015)], .003, 6); m.cyl("brass", .017, .003, (x, -.015, z + .045), (90, 0, 0), seg=12)
    m.obj()
@model
def guestbook():
    m = Mesh("guestbook"); m.box("leather", (.52, .36, .018), (0, 0, .009), bevel=.004)
    f = lambda u, v: ((u - .5) * .49, (v - .5) * .34, .02 + .022 * abs(S((u - .5) * 6.2)) * (1 - abs(u - .5))); m.grid("bookpages", f, 24, 1); m.cyl("brass", .004, .13, (.16, -.02, .05), (0, 80, 20), seg=8); m.obj()
@model
def book_open(): M["guestbook"]()
@model
def bell():
    m = Mesh("bell"); m.cyl("black", .042, .012, (0, 0, .006)); m.lathe("brass", [(.038, .015), (.037, .03), (.028, .044), (.012, .05), (0, .051)]); m.cyl("brass", .006, .012, (0, 0, .056), seg=10); m.obj()
@model
def bell_wire():
    m = Mesh("bell_wire"); m.lathe("brass", [(.028, 0), (.024, .012), (.017, .034), (.006, .042), (0, .043)], (0, 0, -.045)); m.sphere("brass", .006, (0, 0, -.045), seg=8); m.obj()
@model
def newspaper():
    m = Mesh("newspaper"); m.grid("newsprint", lambda u, v: ((u - .5) * .3, (v - .5) * .4, .004 + .004 * S(u * 7) * S(v * 5)), 8, 8); m.obj()
@model
def note():
    m = Mesh("note"); f = lambda u, v: ((u - .5) * .15, (v - .5) * .2, .003 + .006 * (u - .5) ** 2 * S(v * 4)); m.grid("notepaper", f, 6, 6); m.obj()
@model
def portrait():
    m = Mesh("portrait"); m.quad("portrait", [(-.5, -.012, .04), (.5, -.012, .04), (.5, -.012, .74), (-.5, -.012, .74)], [(0, 0), (1, 0), (1, 1), (0, 1)]); m.box("wood_dark", (1.0, .01, .7), (0, 0, .39))
    for s, a in (((1.14, .05, .08), (0, 0, .02)), ((1.14, .05, .08), (0, 0, .76)), ((.08, .05, .8), (-.53, 0, .39)), ((.08, .05, .8), (.53, 0, .39))): m.box("brass", s, a, bevel=.018, seg=2)
    m.obj()
@model
def rug(): r = Mesh("rug"); r.box("rug", (2.6, 1.9, .012)); r.box("cloth_cream", (2.68, 1.98, .008)); r.box("rug_b", (2.2, 1.5, .0135)); r.box("rug", (2.1, 1.4, .0145)); r.obj()
@model
def runner(): r = Mesh("runner"); r.box("rug", (1.0, 3.2, .012)); r.box("cloth_cream", (1.04, 3.26, .008)); r.box("rug_b", (.78, 2.96, .0135)); r.box("rug", (.7, 2.86, .0145)); r.obj()
@model
def rug_round(): r = Mesh("rug_round"); [r.cyl(m, q, h, seg=40, smooth=False) for m, q, h in (("cloth_cream", 1.15, .008), ("rug_b", 1.08, .011), ("cloth_cream", .7, .0125), ("rug", .64, .014))]; r.obj()
@model
def lamp_floor():
    m = Mesh("lamp_floor"); m.lathe("brass", [(.15, 0), (.15, .02), (.05, .05), (.014, .08), (.014, 1.35), (.03, 1.38), (.012, 1.42)]); m.lathe("shade", [(.23, 1.36), (.13, 1.66)], seg=28); m.sphere("bulb", .035, (0, 0, 1.48)); m.obj()
@model
def bulb():
    m = Mesh("bulb"); m.cyl("black", .004, .5, (0, 0, .4), seg=6); m.cyl("black", .02, .07, (0, 0, .13), seg=10); m.sphere("bulb", .035, (0, 0, .055), (1, 1, 1.2)); m.obj()
@model
def pendant():
    m = Mesh("pendant"); m.cyl("black", .005, .6, (0, 0, .5), seg=6); m.lathe("enamel", [(.2, .05), (.19, .07), (.07, .17), (.03, .2), (.02, .24)], seg=28); m.lathe("enamel", [(.195, .05), (.06, .16)], seg=28); m.sphere("bulb", .04, (0, 0, .07)); m.obj()
@model
def sconce():
    m = Mesh("sconce"); m.box("brass", (.07, .02, .16), (0, 0, .02), bevel=.008); m.tube("brass", [(0, -.01, 0), (0, -.08, -.02), (0, -.12, .02), (0, -.12, .06)], .007); m.lathe("shade", [(.075, .08), (.045, .2)], (0, -.12, 0), seg=20); m.sphere("bulb", .02, (0, -.12, .13)); m.obj()
@model
def potted_dead():
    m = Mesh("potted_dead"); m.lathe("ceramic", [(.1, 0), (.15, .04), (.17, .25), (.18, .27), (.16, .27), (.15, .22), (0, .22)]); import random; r = random.Random(1)
    for i in range(9):
        a = i * .7; b = r.uniform(.12, .3); m.tube("bark", [(0, 0, .2), (b * .3 * Co(a), b * .3 * S(a), .5), (b * Co(a), b * S(a), .75 + r.uniform(0, .25)), (b * 1.7 * Co(a), b * 1.7 * S(a), .7 + r.uniform(-.1, .2))], [.008, .006, .004, .002], 5)
    m.obj()
@model
def counter():
    m = Mesh("counter"); m.box("wood_white", (1.8, .58, .8), (0, 0, .48)); m.box("black", (1.76, .5, .1), (0, .02, .05)); m.box("wood_mid", (1.86, .64, .04), (0, -.01, .9), bevel=.006)
    for i in range(3): m.box("wood_white", (.56, .02, .16), (-.6 + i * .6, -.295, .78), bevel=.006); knob(m, (-.6 + i * .6, -.33, .78)); m.box("wood_white", (.56, .02, .5), (-.6 + i * .6, -.295, .42), bevel=.006); knob(m, (-.38 + i * .6, -.33, .58))
    m.obj()
@model
def counter_sink():
    m = Mesh("counter_sink"); m.box("wood_white", (1.8, .58, .62), (0, 0, .4)); m.box("wood_mid", (.58, .64, .04), (-.62, -.01, .9), bevel=.006); m.box("wood_white", (.56, .58, .2), (-.62, 0, .79)); m.box("ceramic", (1.2, .62, .03), (.3, 0, .72)); [m.box("ceramic", s, a, bevel=.012) for s, a in (((1.24, .05, .26), (.3, -.3, .8)), ((1.24, .05, .26), (.3, .28, .8)), ((.05, .6, .26), (-.3, 0, .8)), ((.05, .6, .26), (.9, 0, .8)))]
    for i in range(3): m.box("wood_white", (.56, .02, .5), (-.6 + i * .6, -.295, .42), bevel=.006); knob(m, (-.38 + i * .6, -.33, .58))
    m.tube("chrome", [(.3, .27, .92), (.3, .27, 1.18), (.3, .16, 1.24), (.3, .06, 1.18), (.3, .05, 1.12)], .013); [m.ring("chrome", .025, .006, (x, .27, .98)) for x in (.18, .42)]; m.obj()
@model
def wall_cupboard():
    m = Mesh("wall_cupboard"); m.box("wood_white", (1.8, .32, .7), (0, 0, .35), bevel=.004); [(m.box("wood_white", (.56, .02, .64), (-.6 + i * .6, -.17, .35), bevel=.008), m.box("wood_white", (.4, .02, .46), (-.6 + i * .6, -.176, .35), bevel=.012), knob(m, (-.38 + i * .6, -.2, .12))) for i in range(3)]; m.obj()
@model
def fridge():
    m = Mesh("fridge"); m.box("enamel", (.64, .6, 1.42), (0, .02, .76), bevel=.05, seg=3); m.box("enamel", (.62, .05, 1.3), (0, -.3, .8), bevel=.022, seg=2); m.tube("chrome", [(-.25, -.33, 1.0), (-.25, -.38, 1.02), (-.25, -.38, 1.24), (-.25, -.33, 1.26)], .011); m.box("chrome", (.16, .01, .03), (.1, -.327, 1.32)); m.box("black", (.56, .5, .06), (0, .02, .03)); m.obj()
@model
def linen_press():
    m = Mesh("linen_press"); m.box("wood_paint2", (1.24, .6, 2.0), (0, 0, 1.03), bevel=.006); m.box("wood_paint2", (1.34, .68, .07), (0, 0, 2.07), bevel=.015); m.box("wood_paint2", (1.3, .64, .1), (0, 0, .05), bevel=.01)
    for x in (-.31, .31):
        m.box("wood_paint2", (.58, .025, 1.86), (x, -.305, 1.05), bevel=.006); [m.box("wood_paint2", (.42, .02, h), (x, -.318, z), bevel=.012) for z, h in ((.55, .7), (1.45, .9))]; knob(m, (x * .22, -.345, 1.05))
    m.obj()
@model
def locker():
    m = Mesh("locker"); m.box("green_paint", (.62, .56, 1.9), (0, 0, .97), bevel=.006); m.box("green_paint", (.56, .02, 1.8), (0, -.285, .98), bevel=.004); [m.box("black", (.3, .012, .016), (0, -.294, z)) for z in (1.6, 1.65, 1.7, .3, .35)]; m.box("iron", (.03, .03, .14), (.2, -.3, 1.02), bevel=.004); m.obj()
@model
def mattress():
    m = Mesh("mattress"); m.box("cloth_cream", (.84, 1.86, .14), (0, 0, .07), bevel=.05, seg=3); m.box("cloth_blue", (.88, 1.2, .035), (0, -.32, .145), bevel=.012, seg=2); m.box("cloth_cream", (.6, .36, .1), (0, .7, .18), (6, 0, 4), bevel=.045, seg=3); m.obj()
@model
def marble_bust():
    m = Mesh("marble_bust"); m.lathe("marble", [(.1, 0), (.1, .02), (.06, .05), (.05, .1), (.09, .13)]); m.sphere("marble", .16, (0, 0, .2), (1.15, .65, .6)); m.cyl("marble", .05, .14, (0, 0, .32), r2=.045); m.sphere("marble", .085, (0, -.01, .46), (.82, 1, 1.22)); m.sphere("marble", .018, (0, -.095, .45), (.7, 1, 1.5), 8); m.sphere("marble", .088, (0, .012, .485), (.86, 1, 1.05)); m.obj()
@model
def horse():
    m = Mesh("horse"); w = "skin_wood"; m.sphere(w, .15, (0, 0, .46), (.75, 1.7, .85)); m.tube(w, [(0, -.17, .5), (0, -.27, .66), (0, -.32, .78)], [.1, .075, .06]); m.sphere(w, .07, (0, -.38, .78), (.75, 1.7, .8)); [m.tube(w, [(x, y, .42), (x * 1.5, y * 1.25, .2), (x * 1.6, y * 1.35, .07)], [.04, .028, .022]) for x in (-.07, .07) for y in (-.18, .18)]
    for x in (-.115, .115): m.tube("cloth_red", [(x, -.55 + i * .11, .035 + .11 * ((i - 5) / 5) ** 2) for i in range(11)], .018)
    m.box("cloth_red", (.2, .22, .03), (0, .02, .6), bevel=.01); m.tube("black", [(0, .25, .5), (0, .33, .45), (0, .36, .3)], [.03, .025, .008]); m.sphere("black", .009, (.05, -.38, .8), seg=6); m.sphere("black", .009, (-.05, -.38, .8), seg=6); m.box("black", (.012, .14, .1), (0, -.24, .77), (-30, 0, 0)); m.obj()
@model
def mannequin():
    m = Mesh("mannequin"); m.lathe("iron", [(.2, 0), (.19, .025), (.03, .05), (.022, .8)])
    m.lathe("cloth_blue", [(0, .76), (.15, .77), (.185, .86), (.17, .98), (.145, 1.10), (.165, 1.24), (.19, 1.36), (.185, 1.42), (.13, 1.475), (.075, 1.50)], scale=(1, .70, 1))
    for s in (-1, 1): m.sphere("cloth_blue", .075, (s * .175, 0, 1.40), (1, .85, .95)); m.cyl("cloth_blue", .055, .30, (s * .215, 0, 1.24), (0, -s * 9, 0), seg=14)
    m.lathe("cloth_cream", [(.07, 1.47), (.056, 1.51), (.052, 1.56), (0, 1.60)]); m.sphere("cloth_cream", .1, (0, 0, 1.68), (.80, .95, 1.25)); m.obj()
@model
def bath():
    m = Mesh("bath"); sc = lambda k, z: [((.8 * k) * abs(Co(a)) ** .6 * (1 if Co(a) > 0 else -1), (.37 * k) * abs(S(a)) ** .6 * (1 if S(a) > 0 else -1), z) for a in [i * math.tau / 32 for i in range(32)]]
    prof = [(.7, .12), (.86, .25), (.97, .5), (1.02, .56), (1.03, .58), (.98, .58), (.93, .54), (.84, .3), (.68, .19), (.01, .18)]
    for (k0, z0), (k1, z1) in zip(prof, prof[1:]):
        a, b = sc(k0, z0), sc(k1, z1)
        for i in range(32): j = (i + 1) % 32; m.quad("ceramic", [a[i], a[j], b[j], b[i]])
    [m.sphere("iron", .045, (x, y, .06), (1, 1, 1.5), 8) for x in (-.55, .55) for y in (-.2, .2)]; m.tube("chrome", [(.74, 0, .4), (.86, 0, .6), (.86, 0, .74), (.74, 0, .74), (.72, 0, .7)], .014); m.ring("chrome", .44, .012, (0, 0, 2.05)); m.obj()
    c = Mesh("curtain")
    for x0, x1 in ((-.86, -.5), (.5, .86)): pass
    c.grid("cloth_cream", lambda u, v: (-.84 + u * .5, -.42 + .03 * S(u * 40), .15 + v * 1.88), 40, 1); c.grid("cloth_cream", lambda u, v: (-.84 + u * .5, -.415 + .03 * S(u * 40), 2.03 - v * 1.88), 40, 1); c.obj()
@model
def sink():
    m = Mesh("sink"); m.lathe("ceramic", [(.13, 0), (.08, .1), (.075, .6), (.13, .68)]); m.box("ceramic", (.56, .42, .16), (0, 0, .76), bevel=.05, seg=3); m.sphere("black", .16, (0, -.03, .845), (1.2, .85, .06)); m.tube("chrome", [(0, .14, .84), (0, .14, .94), (0, .06, .95), (0, .03, .92)], .012); [m.ring("chrome", .02, .006, (x, .14, .88)) for x in (-.1, .1)]; m.obj()
@model
def toilet():
    m = Mesh("toilet"); m.lathe("ceramic", [(.12, 0), (.1, .15), (.17, .34), (.2, .4), (.15, .4), (.1, .3), (0, .25)], (0, -.06, 0), scale=(1, 1.25, 1)); m.box("ceramic", (.42, .18, .36), (0, .24, .66), bevel=.03, seg=2); m.box("wood_mid", (.38, .46, .025), (0, -.06, .42), bevel=.01); m.box("wood_mid", (.38, .03, .44), (0, .13, .64), (-8, 0, 0), bevel=.012); m.obj()
@model
def medcab():
    m = Mesh("medcab"); m.box("enamel", (.46, .02, .6), (0, .055, .3)); [m.box("enamel", s, a) for s, a in (((.46, .12, .02), (0, 0, .01)), ((.46, .12, .02), (0, 0, .59)), ((.46, .11, .012), (0, 0, .3)), ((.02, .12, .6), (-.22, 0, .3)), ((.02, .12, .6), (.22, 0, .3)))]
    for x, z, h, c in ((-.14, .02, .1, "amber"), (-.05, .02, .08, "ceramic"), (.12, .31, .11, "amber"), (-.1, .31, .07, "ceramic")): m.cyl(c, .022, h, (x, 0, z + h / 2), seg=12); m.cyl("black", .014, .02, (x, 0, z + h + .01), seg=10)
    m.obj(); d = Mesh("door"); d.box("enamel", (.46, .018, .6), (.23, 0, .3), bevel=.004); d.box("mirror", (.4, .004, .54), (.23, -.011, .3)); d.sphere("chrome", .01, (.42, -.02, .3), seg=8); d.obj((-.23, -.07, 0))
@model
def sedative():
    m = Mesh("sedative"); m.lathe("amber", [(0, 0), (.022, 0), (.023, .055), (.012, .068), (.012, .078)], seg=16); m.cyl("black", .013, .022, (0, 0, .088), seg=12); m.cyl("paper", .0236, .032, (0, 0, .03), seg=16, caps=False); m.obj()
@model
def tea():
    m = Mesh("tray"); m.box("wood_mid", (.42, .28, .014), (0, 0, .007), bevel=.004); [m.box("wood_mid", s, a, bevel=.004) for s, a in (((.42, .014, .035), (0, -.133, .02)), ((.42, .014, .035), (0, .133, .02)))]; m.lathe("ceramic", [(0, .016), (.05, .018), (.072, .028)], (-.05, 0, 0)); m.lathe("ceramic", [(.022, .024), (.026, .03), (.042, .075), (.044, .082), (.04, .08), (.024, .034)], (-.05, 0, 0)); m.cyl("amber", .038, .002, (-.05, 0, .072), seg=20); m.ring("ceramic", .018, .004, (-.005, 0, .055), (90, 0, 0), 14); m.lathe("ceramic", [(0, .015), (.03, .016), (.035, .05), (.02, .07), (0, .078)], (.1, .03, 0)); m.obj()
@model
def piano():
    m = Mesh("piano"); w = "wood_dark"; m.box(w, (1.48, .3, 1.2), (0, .12, .6), bevel=.008); m.box(w, (1.54, .36, .035), (0, .1, 1.21), bevel=.008); m.box(w, (1.48, .34, .05), (0, -.16, .66), bevel=.006); [m.box(w, (.06, .36, .2), (x, -.17, .76), bevel=.01) for x in (-.71, .71)]; [m.box(w, (.07, .07, .64), (x, -.28, .32), bevel=.012) for x in (-.69, .69)]; m.box(w, (1.34, .03, .34), (0, -.045, 1.0), bevel=.012); m.box(w, (1.48, .4, .06), (0, -.13, .03), bevel=.008); m.box(w, (1.2, .05, .02), (0, -.075, .92)); m.box("paper", (.2, .006, .27), (-.02, -.085, 1.07), (-8, 0, 0)); [m.box("brass", (.03, .06, .015), (x, -.35, .06)) for x in (-.06, .06)]; [m.box("wood_dark", (.45, .01, .4), (x, -.034, .38), bevel=.01) for x in (-.4, .4)]; m.obj()
    n = 36; ww = 1.3 / n; k = Mesh("keys"); [k.box("ivory", (ww - .0015, .15, .02), (-.65 + (i + .5) * ww, -.215, .705)) for i in range(n)]; [k.box("black", (ww * .55, .095, .018), (-.65 + (i + 1) * ww, -.188, .722), bevel=.002) for i in range(n - 1) if i % 7 not in (2, 6)]; k.obj()
    p = Mesh("panel"); p.box(w, (.3, .02, .3), (0, 0, 0), bevel=.01); p.obj((.45, -.065, 1.0))
@model
def musicbox():
    m = Mesh("musicbox"); w = "wood_mid"; m.box(w, (.24, .16, .012), (0, 0, .006)); [m.box(w, s, a, bevel=.003) for s, a in (((.24, .012, .09), (0, -.074, .05)), ((.24, .012, .09), (0, .074, .05)), ((.012, .16, .09), (-.114, 0, .05)), ((.012, .16, .09), (.114, 0, .05)))]; m.box("cloth_red", (.215, .135, .02), (0, 0, .02)); m.cyl("brass", .022, .14, (-.02, .02, .055), (0, 90, 0), seg=18); [m.box("steel", (.007, .05, .002), (-.08 + i * .01, -.02, .078)) for i in range(13)]; m.obj()
    d = Mesh("dancer"); d.lathe("ceramic", [(.004, 0), (.004, .03), (.022, .035), (.006, .055), (.007, .07), (.003, .075)], seg=12); d.sphere("ceramic", .0075, (0, 0, .083), seg=8); d.tube("ceramic", [(-.02, 0, .085), (-.008, 0, .068), (.008, 0, .068), (.02, 0, .085)], .002, 6); d.obj((.085, .03, .06))
    l = Mesh("lid"); l.box(w, (.246, .166, .016), (0, -.083, .008), bevel=.004); l.box("mirror", (.19, .11, .002), (0, -.083, -.001)); l.obj((0, .08, .096)); c = Mesh("crank"); crank_geo(c); c.obj((.12, 0, .05))
def crank_geo(c): c.cyl("brass", .004, .03, (.015, 0, 0), (0, 90, 0), seg=8); c.box("brass", (.005, .01, .045), (.03, 0, .02)); c.cyl("wood_dark", .006, .025, (.043, 0, .04), (0, 90, 0), seg=10)
@model
def crank(): m = Mesh("crank"); m.M = xf((0, 0, .01), (0, 0, 40)); crank_geo(m); m.obj()
@model
def clock_face():
    m = Mesh("face"); m.cyl("paper", .125, .004, (0, 0, 0), (90, 0, 0), seg=40, smooth=False); m.ring("brass", .127, .008, (0, -.002, 0), (90, 0, 0), 40)
    for i in range(60): a = i * math.tau / 60; q = .012 if i % 5 else .03; m.box("paper_ink", (.0022 if i % 5 else .005, .002, q), ((.118 - q / 2) * S(a), -.003, (.118 - q / 2) * Co(a)), (0, math.degrees(a), 0))
    m.obj()
    for n, l, w in (("hour", .062, .009), ("minute", .1, .006)): h = Mesh(n); h.box("black", (w, .002, l), (0, 0, l / 2 - .012), bevel=.0005); h.sphere("black", w * .9, (0, 0, l * .62), (1, .2, 1.5), 8); h.obj((0, -.006 if n == "hour" else -.009, 0))
    p = Mesh("pin"); p.cyl("brass", .007, .012, (0, -.008, 0), (90, 0, 0), seg=10); p.obj()
@model
def minute_hand(): m = Mesh("minute_hand"); m.box("brass", (.014, .16, .004), (0, 0, .004), bevel=.001); m.sphere("brass", .013, (0, .02, .004), (1, 1.6, .25), 10); m.ring("brass", .011, .003, (0, -.085, .004)); m.obj()
def key_geo(m, mat, teeth, bow): m.cyl(mat, .0038, .062, (0, 0, .005), (90, 0, 0), seg=10); [m.box(mat, (.013 - .003 * (i % 2), .005, .003), (.008, .018 + i * .0085, .005)) for i in range(teeth)]; (m.ring(mat, .015, .0035, (0, -.044, .005)) if bow == 0 else [m.ring(mat, .0095, .003, (x, -.042 - y, .005), seg=14) for x, y in ((-.008, 0), (.008, 0), (0, .012))] if bow == 1 else m.box(mat, (.026, .024, .005), (0, -.042, .005), bevel=.004)); m.ring(mat, .006, .002, (0, -.025, .005), (90, 0, 0), 12)
@model
def key_brass(): m = Mesh("key"); key_geo(m, "brass", 2, 0); m.obj()
@model
def key_iron(): m = Mesh("key"); key_geo(m, "iron", 3, 1); m.obj()
@model
def key_small(): m = Mesh("key"); key_geo(m, "steel", 2, 2); m.obj()
@model
def key_tag(): m = Mesh("key"); key_geo(m, "brass", 2, 0); m.box("cloth_red", (.028, .052, .005), (.012, -.088, .004), (0, 0, 18), bevel=.002); m.ring("steel", .011, .0015, (0, -.062, .005)); m.obj()
@model
def fuse(): m = Mesh("fuse"); m.cyl("ceramic", .014, .05, (0, 0, .014), (90, 0, 0), seg=16); [m.cyl("brass", .0155, .013, (0, y, .014), (90, 0, 0), seg=16) for y in (-.03, .03)]; m.obj()
@model
def place_card(): m = Mesh("card"); m.quad("paper", [(-.045, -.022, 0), (.045, -.022, 0), (.045, 0, .05), (-.045, 0, .05)]); m.quad("paper", [(.045, .022, 0), (-.045, .022, 0), (-.045, 0, .05), (.045, 0, .05)]); m.quad("paper", [(.045, -.0215, 0), (-.045, -.0215, 0), (-.045, 0, .0495), (.045, 0, .0495)]); m.obj()
@model
def place_setting(): m = Mesh("setting"); m.lathe("ceramic", [(0, .004), (.07, .005), (.105, .018), (.108, .02), (.07, .01)], seg=30); m.box("steel", (.018, .17, .002), (.14, 0, .002)); m.box("steel", (.02, .17, .002), (-.14, 0, .002)); m.box("cloth_cream", (.07, .15, .006), (-.19, 0, .003)); m.obj()
@model
def winch_handle(): m = Mesh("winch"); m.M = xf((0, 0, .03)); m.box("iron", (.32, .03, .018), (0, 0, 0), bevel=.003); m.cyl("wood_mid", .019, .13, (.145, 0, .07), seg=12); m.cyl("iron", .02, .07, (-.145, 0, -.0), seg=10); m.obj()
@model
def valve_wheel(): m = Mesh("wheel"); wheel_geo(m, (0, 0, .02), (0, 0, 0)); m.obj()
def wheel_geo(m, at, rot): M_ = xf(at, rot); m.M = m.M @ M_; m.ring("red_plastic", .1, .012); [m.box("red_plastic", (.19, .018, .012), (0, 0, 0), (0, 0, a)) for a in (0, 60, 120)]; m.cyl("iron", .022, .03, seg=12)
@model
def battery(): m = Mesh("battery"); m.box("black", (.26, .17, .17), (0, 0, .085), bevel=.008); m.box("red_plastic", (.262, .172, .02), (0, 0, .15)); [m.cyl("steel", .01, .02, (x, -.05, .18), seg=10) for x in (-.09, .09)]; m.tube("black", [(-.1, .03, .17), (-.08, .03, .22), (.08, .03, .22), (.1, .03, .17)], .008); m.obj()
@model
def safe():
    m = Mesh("safe"); [m.box("green_paint", s, a, bevel=.01) for s, a in (((.6, .04, .74), (0, .24, .4)), ((.05, .52, .74), (-.275, 0, .4)), ((.05, .52, .74), (.275, 0, .4)), ((.6, .52, .05), (0, 0, .055)), ((.6, .52, .05), (0, 0, .745)))]; m.box("black", (.5, .42, .012), (0, 0, .4)); m.box("iron", (.64, .56, .03), (0, 0, .015)); m.obj()
    d = Mesh("door"); d.box("green_paint", (.49, .06, .63), (.245, 0, 0), bevel=.012, seg=2); d.box("brass", (.14, .006, .035), (.245, -.032, .22), bevel=.002); d.cyl("steel", .012, .05, (.40, -.045, -.1), (90, 0, 0)); d.box("steel", (.12, .014, .018), (.40, -.07, -.1), bevel=.004); d.obj((-.245, -.235, .4))
    k = Mesh("dial"); k.cyl("black", .055, .02, (0, 0, 0), (90, 0, 0), seg=32); k.cyl("steel", .022, .035, (0, -.015, 0), (90, 0, 0)); [k.box("ivory", (.002, .001, .009 if i % 5 else .015), (.045 * S(i * math.tau / 40), -.0105, .045 * Co(i * math.tau / 40)), (0, i * 9, 0)) for i in range(40)]; o = k.obj((.2, -.042, .06)); o.parent = bpy.data.objects["door"]
@model
def dumbwaiter():
    m = Mesh("shaft"); w = "wood_dark"; [m.box(w, s, a) for s, a in (((.05, .9, 2.68), (-.475, 0, 1.34)), ((.05, .9, 2.68), (.475, 0, 1.34)), ((1.0, .05, .7), (0, -.43, .35)), ((1.0, .05, 1.0), (0, -.43, 2.18)), ((1.0, .05, 2.68), (0, .43, 1.34)))]; [m.box(w, s, a, bevel=.006) for s, a in (((1.06, .09, .08), (0, -.44, .7)), ((1.06, .09, .08), (0, -.44, 1.7)), ((.08, .09, 1.05), (-.48, -.44, 1.2)), ((.08, .09, 1.05), (.48, -.44, 1.2)))]; m.box("black", (.9, .82, .02), (0, 0, .7)); m.box("brass", (.07, .012, .12), (.42, -.462, 1.95), bevel=.003); m.cyl("red_plastic", .014, .012, (.42, -.472, 1.97), (90, 0, 0), seg=12); m.obj()
    d = Mesh("hatch"); d.box(w, (.9, .03, .48), (0, 0, .24), bevel=.006); d.box("wood_mid", (.7, .034, .3), (0, 0, .24), bevel=.008); d.box("brass", (.12, .03, .015), (0, -.025, .06)); d.obj((0, -.42, .73)); c = Mesh("car"); c.box("wood_old", (.86, .76, .03), (0, 0, .73)); c.box("wood_old", (.86, .02, .9), (0, .38, 1.18)); c.obj()
@model
def dollhouse():
    m = Mesh("dollhouse"); w = "wood_white"; m.box(w, (.7, .34, .02), (0, 0, .01)); [m.box(w, (.014, .32, .44), (x, 0, .23)) for x in (-.34, 0, .34)]; [m.box(w, (.69, .32, .012), (0, 0, z)) for z in (.02, .23, .45)]; m.box("tile_blue", (.69, .01, .44), (0, .155, .23)); [m.box("cloth_red", (.44, .38, .014), (x, 0, .56), (0, a, 0)) for x, a in ((-.175, -34), (.175, 34))]; m.box("wood_dark", (.12, .07, .03), (-.18, .04, .04)); m.box("wood_dark", (.09, .06, .05), (.17, .05, .05)); [m.box("cloth_cream", (.07, .12, .03), (x, .05, .25)) for x in (-.24, -.1, .18)]
    for x, y, z, c in ((-.2, -.05, .025, "cloth_blue"), (-.13, -.04, .025, "pink"), (.12, -.05, .235, "cloth_cream")): m.cyl(c, .014, .05, (x, y, z + .025), r2=.006, seg=10); m.sphere("ivory", .012, (x, y, z + .06), seg=8)
    m.obj(); f = Mesh("front"); f.box(w, (.7, .014, .44), (.35, 0, .23)); [f.box("black", (.09, .017, .1), (.35 + x, 0, z)) for x in (-.23, 0, .23) for z in (.34,)]; [f.box("black", (.09, .017, .1), (.35 + x, 0, .12)) for x in (-.23, .23)]; f.box("cloth_red", (.09, .017, .16), (.35, 0, .1)); f.obj((-.35, -.168, 0))
@model
def floorboard(): defmat("board_wood", "dark_wooden_planks", 1.0, (.42, .36, .3)); m = Mesh("board"); m.box("board_wood", (.86, .14, .022), (.43, 0, .008), bevel=.003); [m.cyl("iron", .005, .004, (x, y, .02), seg=6) for x in (.04, .82) for y in (-.04, .04)]; m.obj((-.43, 0, 0)); h = Mesh("hole"); h.box("black", (.84, .13, .004), (0, 0, .001)); h.obj()
@model
def boiler_tank():
    m = Mesh("boiler"); m.cyl("rust", .62, 1.5, (0, 0, .95), seg=28); m.sphere("rust", .62, (0, 0, 1.7), (1, 1, .35), 24); m.cyl("iron", .68, .22, (0, 0, .11), seg=28); [m.ring("iron", .63, .02, (0, 0, z)) for z in (.4, 1.0, 1.55)]; [m.sphere("iron", .018, (.63 * Co(a), .63 * S(a), z), seg=6) for z in (.46, 1.49) for a in [i * math.tau / 20 for i in range(20)]]; m.box("iron", (.46, .1, .4), (0, -.6, .55), bevel=.02); m.tube("rust", [(0, .1, 1.8), (0, .1, 2.3), (0, .7, 2.4), (0, 1.3, 2.4)], .13, 14); m.tube("rust", [(-.5, 0, 1.6), (-.8, 0, 1.9), (-.8, 0, 2.6)], .05); m.tube("rust", [(.55, 0, .5), (.95, 0, .5), (.95, 0, 2.6)], .05); m.tube("brass", [(.3, -.55, 1.3), (.3, -.75, 1.3)], .015); m.cyl("ivory", .07, .03, (.3, -.76, 1.3), (90, 0, 0)); [m.box("ember2", (.05, .02, .22), (-.12 + i * .08, -.66, .55)) for i in range(4)]; m.obj()
@model
def valves():
    m = Mesh("pipes"); [m.tube("rust", [(x, .0, 0), (x, .0, 2.6)], .055, 12) for x in (-.6, 0, .6)]; m.tube("rust", [(-1.1, .02, .7), (1.1, .02, .7)], .045, 12); m.tube("rust", [(-1.1, .02, 1.9), (1.1, .02, 1.9)], .045, 12); [m.cyl("iron", .085, .06, (x, 0, z), seg=14) for x in (-.6, 0, .6) for z in (.6, .8, 1.8, 2.0)]; [m.cyl("iron", .03, .14, (x, -.1, 1.05), (90, 0, 0), seg=10) for x in (-.6, 0, .6)]
    for x in (-.6, 0, .6): m.cyl("brass", .1, .05, (x, -.08, 1.5), (90, 0, 0), seg=28); m.cyl("paper", .088, .004, (x, -.107, 1.5), (90, 0, 0), seg=28)
    m.obj()
    for i, x in enumerate((-.6, 0, .6)): w = Mesh(f"wheel{i}"); wheel_geo(w, (0, 0, 0), (90, 0, 0)); w.obj((x, -.17, 1.05)); n = Mesh(f"needle{i}"); n.box("red_plastic", (.006, .002, .08), (0, 0, .03)); n.obj((x, -.112, 1.5)); g = Mesh(f"mark{i}"); g.box("green_paint", (.014, .002, .022), (0, 0, .074)); g.obj((x, -.1105, 1.5))
@model
def well():
    m = Mesh("well"); n = 22
    for r in range(4):
        for i in range(n): a = (i + .5 * (r % 2)) * math.tau / n; m.box("stone", (.27, .24, .2), (.82 * Co(a), .82 * S(a), .1 + r * .2), (0, 0, math.degrees(a) + 90), bevel=.025)
    m.cyl("black", .74, .02, (0, 0, .25), seg=24); [m.box("wood_old", (.12, .12, 2.1), (x, 0, 1.05), bevel=.01) for x in (-.98, .98)]; m.box("wood_old", (2.2, .1, .1), (0, 0, 2.05)); [m.box("wood_old", (2.4, .9, .04), (0, y, 2.2), (a, 0, 0)) for y, a in ((-.36, 32), (.36, -32))]; m.obj()
    d = Mesh("drum"); d.cyl("wood_old", .09, 1.8, (0, 0, 0), (0, 90, 0), seg=14); [d.ring("cloth_cream", .1, .014, (-.1 + i * .028, 0, 0), (0, 90, 0), 16) for i in range(8)]; d.cyl("iron", .02, .3, (1.08, 0, 0), (0, 90, 0), seg=8); d.obj((0, 0, 1.45)); h = Mesh("handle"); h.box("iron", (.03, .03, .34), (1.2, 0, .16)); h.cyl("wood_mid", .02, .16, (1.3, 0, .31), (0, 90, 0), seg=10); h.obj((0, 0, 1.45))
@model
def grave(): m = Mesh("grave"); m.box("stone", (.5, .1, .75), (0, 0, .36), (3, 0, 0), bevel=.03, seg=2); m.cyl("stone", .25, .1, (0, -.02, .72), (93, 0, 0), seg=24); m.box("ground_", (.6, 1.3, .1), (0, -.75, .02), bevel=.045, seg=2); m.obj()
@model
def sign(): m = Mesh("sign"); [m.box("wood_old", (.09, .09, 1.7), (x, 0, .85), bevel=.008) for x in (-.62, .62)]; m.box("wood_dark", (1.4, .05, .72), (0, -.05, 1.2), bevel=.012); m.obj()
@model
def padlock(): m = Mesh("padlock"); m.box("brass", (.06, .024, .055), (0, 0, .0275), bevel=.005); m.ring("steel", .02, .005, (0, 0, .055), (90, 0, 0), 16, math.pi); [m.cyl("black", .007, .026, (-.018 + i * .012, 0, .02), (90, 0, 0), seg=10) for i in range(4)]; m.box("iron", (.12, .008, .035), (0, .02, .1)); m.obj()
@model
def chain():
    m = Mesh("chain")
    for i in range(17): x = -.48 + i * .06; z = -.09 * (1 - (x / .48) ** 2); m.M = xf((x, 0, z), (90 * (i % 2), 0, 0)) @ Matrix.Diagonal((1.6, 1, 1, 1)); m.ring("iron", .02, .0055, seg=12)
    m.M = Matrix.Identity(4); m.box("brass", (.07, .03, .06), (0, -.02, -.14), bevel=.005); m.ring("steel", .022, .006, (0, -.02, -.11), (90, 0, 0), 16, math.pi); m.obj()
@model
def board(): defmat("board_wood", "dark_wooden_planks", 1.0, (.42, .36, .3)); m = Mesh("board"); m.box("board_wood", (1.42, .028, .16), (0, 0, 0), bevel=.004); [m.cyl("iron", .009, .008, (x, -.016, y), (90, 0, 0), seg=8) for x in (-.62, .62) for y in (-.04, .04)]; m.obj()
@model
def garage_shutter(): m = Mesh("shutter"); [m.box("rust", (2.7, .03, .11), (0, 0, .06 + i * .115), bevel=.012) for i in range(20)]; m.box("iron", (.3, .03, .03), (0, .035, .1)); m.obj()
@model
def ladder():
    m = Mesh("ladder"); [m.box("wood_old", (.045, .08, 2.95), (x, 0, 1.45), (-9, 0, 0)) for x in (-.24, .24)]; [m.cyl("wood_old", .016, .5, (0, .2 - .042 * i * 1.02, .2 + i * .27), (0, 90, 0), seg=8) for i in range(10)]; m.box("trim_h", (.9, .9, .03), (0, -.1, 2.69)); m.obj()
@model
def hatch(): m = Mesh("hatch"); m.box("wood_old", (.9, .9, .03), (0, 0, .03), bevel=.004); m.ring("iron", .05, .007, (0, -.34, .055)); m.obj()
@model
def glass_bottle(): m = Mesh("glass_bottle"); m.lathe("amber", [(0, 0), (.034, 0), (.036, .01), (.036, .15), (.014, .2), (.013, .25), (.016, .255)], seg=16); m.obj()
@model
def phone(): m = Mesh("phone"); m.box("black", (.072, .009, .15), (0, 0, 0), bevel=.004, seg=2); m.box("screen", (.064, .001, .132), (0, -.005, 0)); m.obj()
@model
def torch(): m = Mesh("torch"); m.cyl("black", .016, .13, (0, 0, 0), (90, 0, 0)); m.cyl("steel", .024, .04, (0, -.08, 0), (90, 0, 0), r2=.018); m.cyl("bulb", .02, .002, (0, -.101, 0), (90, 0, 0)); m.obj()
@model
def car_player():
    m = Mesh("car"); prof = [(-2.1, .36, .78), (-2.05, .30, .84), (-1.1, .26, .92), (-.55, .26, .95), (1.2, .26, .97), (2.0, .30, .95), (2.12, .38, .86)]; w = lambda x: .84 - .06 * max(0, abs(x) - 1.6) / .5
    for (x0, a0, b0), (x1, a1, b1) in zip(prof, prof[1:]):
        for s in (-1, 1): m.quad("car_paint", [(x0, s * w(x0), a0), (x1, s * w(x1), a1), (x1, s * w(x1), b1), (x0, s * w(x0), b0)][::1 if s < 0 else -1])
        m.quad("car_paint", [(x0, -w(x0), b0), (x1, -w(x1), b1), (x1, w(x1), b1), (x0, w(x0), b0)]); m.quad("black", [(x0, w(x0), a0), (x1, w(x1), a1), (x1, -w(x1), a1), (x0, -w(x0), a0)])
    for x, a, b, f in ((-2.1, .36, .78, 1), (2.12, .38, .86, -1)): m.quad("car_paint", [(x, w(x), a), (x, -w(x), a), (x, -w(x), b), (x, w(x), b)][::f])
    base = [(-.75, .78), (1.55, .78)]; top = [(-.15, .62), (1.0, .62)]; zb, zt = .94, 1.38; P0 = [(-.75, -.78, zb), (1.55, -.78, zb), (1.55, .78, zb), (-.75, .78, zb)]; P1 = [(-.15, -.6, zt), (1.0, -.6, zt), (1.0, .6, zt), (-.15, .6, zt)]
    for i in range(4): j = (i + 1) % 4; m.quad("glass", [P0[i], P0[j], P1[j], P1[i]]); m.tube("car_paint", [P0[i], P1[i]], .03, 6)
    m.quad("car_paint", P1); m.box("car_paint", (1.18, 1.24, .03), (.42, 0, zt), bevel=.012); m.box("car_paint", (.06, 1.42, .4), (.45, 0, 1.12))
    for x in (-1.35, 1.35):
        for s in (-1, 1): m.cyl("rubber", .31, .2, (x, s * .76, .31), (90, 0, 0), seg=24); m.cyl("steel", .17, .21, (x, s * .76, .31), (90, 0, 0), seg=16)
    m.box("chrome", (.08, 1.62, .12), (-2.12, 0, .45), bevel=.02); m.box("chrome", (.08, 1.62, .12), (2.14, 0, .48), bevel=.02); [m.box("headlight", (.05, .26, .13), (-2.1, s * .6, .66), bevel=.012) for s in (-1, 1)]; [m.box("red_plastic", (.04, .3, .1), (2.11, s * .58, .72)) for s in (-1, 1)]; m.box("black", (.04, .8, .12), (-2.1, 0, .66)); m.obj()
defmat("wood_paint2", "painted_plaster_wall", 1.2, (.55, .64, .58), .5); defmat("ember2", None, 1, (.3, .05, .01), .9, 0, (1, .3, .06), 1, 4); defmat("headlight", None, 1, (1, .95, .8), .2, 0, (1, .9, .7), 1, 6); defmat("ground_", "leaf_scattered_gravel", 1.5, (.4, .34, .3)); defmat("trim_h", "dark_wooden_planks", 1.2, (.6, .5, .45))
if __name__ == "__main__":
    for n in (sys.argv[1:] or M):
        reset(); M[n](); export(f"{ASSETS}/own/{n}.gltf"); print("##", n)
