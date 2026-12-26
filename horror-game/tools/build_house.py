"""Blender: build the house, yard and road from layout.py into ../assets/house/house.gltf.
Object names tell Godot what to do: col_* gets collision, trim_* is only drawn."""
import bpy, math, random
from mathutils import Vector
from blib import defmat, material, reset, export, ASSETS, MATS
from layout import *

defmat("wp_green", "wp_green", 2.2); defmat("wp_red", "wp_red", 2.2); defmat("wp_yellow", "wp_yellow", 2.2); defmat("wp_blue", "wp_blue", 2.0); defmat("wp_teal", "wp_teal", 2.2)
defmat("parquet", "herringbone_parquet", 2.2, (.62, .5, .42)); defmat("floor_wood", "old_wooden_floor_02", 2.4, (.95, .85, .8)); defmat("floor_dark", "dark_wooden_planks", 2.0, (.9, .8, .75))
defmat("ceiling", "plaster_grey_04", 3, (.72, .68, .6)); defmat("plaster_old", "plaster_grey_04", 2.6, (.9, .92, .82)); defmat("plaster_dmg", "damaged_plaster", 2.4, (.62, .6, .58))
defmat("tiles_white", "long_white_tiles", 1.5, (.8, .82, .76)); defmat("tiles_check", "floor_tiles_06", 2.0, (.85, .83, .8)); defmat("lino", "old_linoleum_flooring_01", 1.6, (.5, .5, .45))
defmat("stone_wall", "old_stone_wall", 2.0, (.6, .6, .58)); defmat("brick_wall", "brick_wall_003", 1.8, (.5, .42, .4)); defmat("beams", "dark_wooden_planks", 2.0, (.55, .48, .42)); defmat("planks_in", "raw_plank_wall", 2.0, (.45, .4, .36))
defmat("wood_paint", "painted_plaster_wall", 1.6, (.6, .68, .7)); defmat("clad", "exterior_wall_cladding", 2.2, (.62, .62, .6)); defmat("roof", "roof_tiles", 2.4, (.35, .3, .3)); defmat("ground", "brown_mud_leaves_01", 3.0, (.42, .44, .36))
defmat("gravel", "gravel_floor", 2.0, (.4, .38, .36)); defmat("leaves", "leaf_scattered_gravel", 2.6, (.5, .47, .44)); defmat("asphalt", "concrete_floor_worn_001", 3.0, (.3, .3, .32)); defmat("glass_win", None, 1, (.10, .13, .17), .05, 0, None, .35)
defmat("trim", "dark_wood", 1.4, (.5, .4, .34)); defmat("trim_paint", "painted_plaster_wall", 1.4, (.78, .74, .62)); defmat("curtain", "hessian_230", .6, (.42, .13, .11)); defmat("curtain_b", "rough_linen", .6, (.5, .47, .36))

HT = .08; EXT = .16
class Soup:
    def __init__(s, name): s.name, s.v, s.f, s.uv, s.c, s.mi, s.mats = name, [], [], [], [], [], []
    def quad(s, mat, pts, uvs, cols=None):
        if mat not in s.mats: s.mats.append(mat)
        b = len(s.v); s.v += [(p[0], -p[2], p[1]) for p in pts]; s.f.append(tuple(range(b, b + len(pts)))); s.uv += uvs; s.c += cols or [1.0] * len(pts); s.mi.append(s.mats.index(mat))
    def facing(s, mat, pts, uvs, n, cols=None):
        """Quad whose visible side looks along n."""
        a, b, c = (Vector(p) for p in pts[:3]); cr = (b - a).cross(c - b)
        if cr.length < 1e-9: cr = (Vector(pts[2]) - a).cross(Vector(pts[-1]) - Vector(pts[2]))
        if cr.dot(Vector(n)) < 0: pts, uvs, cols = pts[::-1], uvs[::-1], cols[::-1] if cols else None
        s.quad(mat, pts, uvs, cols)
    def box(s, mat, lo, hi, shade=1.0):
        t = MATS[mat]["tile"]; x0, y0, z0 = lo; x1, y1, z1 = hi; x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        long_x = (x1 - x0) >= (z1 - z0)
        for n, pts in (((0, 1, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]), ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
                       ((1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]), ((-1, 0, 0), [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)]),
                       ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), ((0, 0, -1), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])):
            k = [i for i in range(3) if not n[i]]
            tall = (y1 - y0) > max(x1 - x0, z1 - z0)
            uv = [(p[k[0]] / t, p[k[1]] / t) for p in pts]
            if tall or (n[1] and not long_x): uv = [(b, a) for a, b in uv]        # grain follows the long side
            s.facing(mat, pts, uv, n, [shade] * 4)
    def obj(s):
        if not s.f: return
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(material(m))
        me.polygons.foreach_set("material_index", s.mi)
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [x for u in s.uv for x in u])
        col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); col.data.foreach_set("color", [x for c in s.c for x in (c, c, c, 1)])
        me.update(); o = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(o); return o

HOLES = []   # level y, x, z, w, y0, y1, kind
for d in DOORS: HOLES.append((LV[d[1]], d[2], d[3], d[4], 0, DOOR_H, d[5]))
for a in ARCHES: HOLES.append((LV[a[0]], a[1], a[2], a[3], 0, a[4], "arch"))
HOLES.append((LV[SHUTTER[0]], SHUTTER[1], SHUTTER[2], SHUTTER[3], 0, SHUTTER[4], "shutter"))
for w in WINDOWS: HOLES.append((LV[w[0]], w[1], w[2], w[3], w[5], w[5] + w[4], "window"))

def holes_on(ax, line, a, b, ylo, yhi):
    """Openings on a wall. ax 0: the wall runs along x at z=line; ax 1: runs along z at x=line."""
    out = []
    for y, x, z, w, h0, h1, k in HOLES:
        u, l = (x, z) if ax == 0 else (z, x)
        if abs(l - line) < .02 and min(a, b) - .01 <= u <= max(a, b) + .01 and y + h1 > ylo and y + h0 < yhi:
            out.append((u - w / 2, u + w / 2, y + h0, y + h1, k))
    return out

def ao(d, r=.42, k=.42): return 1 - k * math.exp(-max(d, 0) / r)

def wall(s, ax, line, off, u0, u1, n, lo, hi, bands, corner=True, step=.5):
    """bands: [(material, y0, y1)]; lo/hi: functions of u giving the wall's bottom and top."""
    ylo, yhi = min(lo(u0), lo(u1)), max(hi(u0), hi(u1)); hs = holes_on(ax, line, u0, u1, ylo, yhi)
    a, b = sorted((u0, u1)); us = {a, b} | {x for h in hs for x in h[:2] if a < x < b} | {t for t in (STAIR_Z0,) if a < t < b and ax == 1 and hi(a) != hi(b) or a < t < b and lo(a) != lo(b)}
    us |= {a + .15, a + .45, b - .15, b - .45} & {x for x in (a + .15, a + .45, b - .15, b - .45) if a < x < b}
    n0 = max(1, int((b - a) / step)); us |= {a + (b - a) * i / n0 for i in range(n0 + 1)}; us = sorted(us)
    for mat, y0, y1 in bands:
        y0, y1 = max(y0, ylo), min(y1, yhi)
        if y1 <= y0: continue
        vs = {y0, y1} | {y for h in hs for y in h[2:4] if y0 < y < y1} | {y for y in (ylo + .12, ylo + .4, yhi - .12, yhi - .4) if y0 < y < y1}
        n1 = max(1, int((y1 - y0) / .7)); vs = sorted(vs | {y0 + (y1 - y0) * i / n1 for i in range(n1 + 1)}); t = MATS[mat]["tile"]
        for p, q in zip(us, us[1:]):
            if q - p < 1e-5: continue
            for r, w in zip(vs, vs[1:]):
                if w - r < 1e-5: continue
                mu, mv = (p + q) / 2, (r + w) / 2
                if any(h[0] < mu < h[1] and h[2] < mv < h[3] for h in hs): continue
                c = [(p, min(max(r, lo(p)), hi(p))), (q, min(max(r, lo(q)), hi(q))), (q, min(max(w, lo(q)), hi(q))), (p, min(max(w, lo(p)), hi(p)))]
                if c[3][1] - c[0][1] < 1e-5 and c[2][1] - c[1][1] < 1e-5: continue
                pt = [(u, v, line + off) if ax == 0 else (line + off, v, u) for u, v in c]
                col = [min(ao(u - a) if corner else 1, ao(b - u) if corner else 1) * ao(v - lo(u), .3, .5) * ao(hi(u) - v) for u, v in c]
                s.facing(mat, pt, [(u / t, v / t) for u, v in c], n, col)
    return hs

def reveal(s, y, x, z, w, h0, h1, k, inner, outer, ax, mat):
    a, b = (x if ax == 0 else z) - w / 2, (x if ax == 0 else z) + w / 2; line = z if ax == 0 else x; p0, p1 = line - inner, line + outer; t = MATS[mat]["tile"]
    P_ = (lambda u, v, d: (u, v, d)) if ax == 0 else (lambda u, v, d: (d, v, u)); N = (lambda u, v: (u, v, 0)) if ax == 0 else (lambda u, v: (0, v, u))
    lo, hi = y + h0, y + h1
    for u, n in ((a, N(1, 0)), (b, N(-1, 0))): s.facing(mat, [P_(u, lo, p0), P_(u, hi, p0), P_(u, hi, p1), P_(u, lo, p1)], [(0, lo / t), (0, hi / t), ((p1 - p0) / t, hi / t), ((p1 - p0) / t, lo / t)], n, [.8] * 4)
    for v, n in ((hi, N(0, -1)), (lo, N(0, 1))): s.facing(mat, [P_(a, v, p0), P_(b, v, p0), P_(b, v, p1), P_(a, v, p1)], [(a / t, 0), (b / t, 0), (b / t, (p1 - p0) / t), (a / t, (p1 - p0) / t)], n, [.8] * 4)

def edges(poly):
    """Yield (ax, line, off, u0, u1, normal) with the wall pulled HT into the room."""
    n = len(poly); area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)); sg = 1 if area > 0 else -1; E = []
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]; dx, dz = x1 - x0, z1 - z0; l = math.hypot(dx, dz); E.append((x0, z0, x1, z1, -dz / l * sg, dx / l * sg))
    for i, (x0, z0, x1, z1, nx, nz) in enumerate(E):
        pn, nn = E[i - 1][4:], E[(i + 1) % n][4:]
        if abs(nz) > .5: yield 0, z0, nz * HT, x0 + pn[0] * HT, x1 + nn[0] * HT, (0, 0, nz)
        else: yield 1, x0, nx * HT, z0 + pn[1] * HT, z1 + nn[1] * HT, (nx, 0, 0)

def rects_of(poly):
    return [(6, 0, 8.8, 12), (8.8, 5.7, 10, 12)] if poly is HALL else [(min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly))]

def slab(s, mat, poly, y, up, dark=.75):
    t = MATS[mat]["tile"]; xs = [p[0] for p in poly]; zs = [p[1] for p in poly]
    es = list(edges(poly))
    def dist(x, z): return min(abs((z if ax == 0 else x) - (l + o)) if min(a, b) - .3 <= (x if ax == 0 else z) <= max(a, b) + .3 else 9 for ax, l, o, a, b, n in es)
    for x0, z0, x1, z1 in rects_of(poly):
        nx, nz = max(2, int((x1 - x0) / .5)), max(2, int((z1 - z0) / .5))
        X = sorted({x0 + (x1 - x0) * i / nx for i in range(nx + 1)}); Z = sorted({z0 + (z1 - z0) * i / nz for i in range(nz + 1)})
        for a, b in zip(X, X[1:]):
            for c, d in zip(Z, Z[1:]):
                pts = [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
                s.facing(mat, pts, [(p[0] / t, p[2] / t) for p in pts], (0, 1 if up else -1, 0), [ao(dist(p[0], p[2]), .4, .45) for p in pts])

def strip(s, mat, ax, line, off, u0, u1, n, y0, y1, d, hs):
    """Moulding along a wall, broken at openings."""
    a, b = sorted((u0, u1)); cuts = sorted((max(a, h[0] - .09), min(b, h[1] + .09)) for h in hs if h[2] - .09 < y1 and h[3] + .09 > y0); cur = a; segs = []
    for c0, c1 in cuts:
        if c0 > cur: segs.append((cur, c0))
        cur = max(cur, c1)
    if cur < b: segs.append((cur, b))
    sd = n[2] if ax == 0 else n[0]; p = line + off
    for c0, c1 in segs: s.box(mat, *(((c0, y0, p), (c1, y1, p + sd * d)) if ax == 0 else ((p, y0, c0), (p + sd * d, y1, c1))), .85)

def frame(s, ax, p, sd, u0, u1, y0, y1, mat, w=.09, d=.03, sill=False):
    B = lambda a, b, c, e, dd=d: s.box(mat, *(((a, c, p), (b, e, p + sd * dd)) if ax == 0 else ((p, c, a), (p + sd * dd, e, b))), .9)
    B(u0 - w, u0, y0, y1 + w); B(u1, u1 + w, y0, y1 + w); B(u0 - w - .02, u1 + w + .02, y1, y1 + w, d + .012)
    if sill: B(u0 - w - .03, u1 + w + .03, y0 - .05, y0, .1)

def build_rooms():
    for name, (lv, poly, h, wm, dado, fl, ce, _) in ROOMS.items():
        y = LV[lv]; s, t = Soup("col_" + name), Soup("trim_" + name); fancy = dado in ("wood_dark", "wood_paint"); tm = "trim_paint" if dado in ("wood_paint", "tiles_white") else "trim"
        plain = lv == "C" or name in ("garage", "shed"); dh = 1.45 if dado == "tiles_white" else .95
        for ax, line, off, u0, u1, n in edges(poly):
            bands = [(dado, y, y + dh), (wm, y + dh, y + h)] if dado else [(wm, y, y + h)]
            hs = wall(s, ax, line, off, u0, u1, n, lambda u: y, lambda u: y + h, bands); sd = n[2] if ax == 0 else n[0]
            if not plain:
                if dado != "tiles_white": strip(t, tm, ax, line, off, u0, u1, n, y, y + .15, .022, hs)
                strip(t, tm if fancy else "trim_paint", ax, line, off, u0, u1, n, y + h - .09, y + h, .05, hs)
                if dado: strip(t, tm, ax, line, off, u0, u1, n, y + dh - .025, y + dh + .025, .03, hs)
                if fancy:
                    a, b = sorted((u0, u1)); k = max(1, round((b - a) / .7))
                    for i in range(k + 1):
                        c = a + (b - a) * i / k
                        if not any(q[0] - .13 < c < q[1] + .13 and q[2] < y + dh for q in hs): strip(t, tm, ax, line, off, c - .035, c + .035, n, y + .15, y + dh, .012, [])
            for q in hs:
                if q[4] != "shutter": frame(t, ax, line + off, sd, q[0], q[1], q[2], q[3], tm if not plain else "trim", sill=q[4] == "window")
                if q[4] == "window" and not plain:
                    cm = "curtain" if wm in ("wp_red", "wp_green", "wp_teal") else "curtain_b"; p = line + off + sd * .09
                    for side in (-1, 1):
                        e = q[0] - .22 if side < 0 else q[1] + .22; wd = .42 if name not in ("kitchen", "bath") else .3
                        for i in range(10):
                            f = lambda j: (e - side * wd * j / 10, p + .028 * math.sin(j * 2.3 + q[0]))
                            (a, pa), (b, pb) = f(i), f(i + 1); lo, hi = max(q[2] - .75, y + .05), q[3] + .14
                            pt = [(a, lo, pa), (b, lo, pb), (b, hi, pb), (a, hi, pa)] if ax == 0 else [(pa, lo, a), (pb, lo, b), (pb, hi, b), (pa, hi, a)]
                            sh = .62 + .38 * (.5 + .5 * math.sin(i * 2.3 + q[0]))
                            for nn in (n, tuple(-c for c in n)): t.facing(cm, pt, [(i * .07, 0), (i * .07 + .07, 0), (i * .07 + .07, 3), (i * .07, 3)], nn, [sh * .7, sh * .7, sh, sh])
                    r0, r1 = q[0] - .3, q[1] + .3; t.box("trim", *(((r0, q[3] + .13, p - .015), (r1, q[3] + .16, p + .015)) if ax == 0 else ((p - .015, q[3] + .13, r0), (p + .015, q[3] + .16, r1))))
        slab(s, fl, poly, y, True); slab(s, ce, poly, y + h, False)
        if ce == "beams":
            x0, z0, x1, z1 = rects_of(poly)[0]
            for i in range(int((x1 - x0) / .9) + 1): t.box("beams", (x0 + .4 + i * .9 - .06, y + h - .16, z0 + HT), (x0 + .4 + i * .9 + .06, y + h, z1 - HT), .8)
        s.obj(); t.obj()

def build_stairs():
    slope = lambda z, a, b: a if z <= STAIR_Z0 else a + (b - a) * (z - STAIR_Z0) / (STAIR_Z1 - STAIR_Z0)
    poly = rect(8.8, 0, 10, 5.7); s, t = Soup("col_stairs"), Soup("trim_stairs"); v = Soup("trim_steps")
    for ax, line, off, u0, u1, n in edges(poly):
        up_lo = (lambda z: slope(z, U, G)) if ax == 1 else (lambda x, l=line: U if l < 1 else G)
        dn_hi = (lambda z: slope(z, U - .15, G - .15)) if ax == 1 else (lambda x, l=line: U - .15 if l < 1 else G - .15)
        dn_lo = (lambda z: slope(z, G, C)) if ax == 1 else (lambda x, l=line: G if l < 1 else C)
        h1 = wall(s, ax, line, off, u0, u1, n, up_lo, lambda u: U + 2.7, [("wp_green", -1, 9)]); h2 = wall(s, ax, line, off, u0, u1, n, dn_lo, dn_hi, [("stone_wall", -4, 4)])
        for q in h1 + h2: frame(t, ax, line + off, n[2] if ax == 0 else n[0], q[0], q[1], q[2], q[3], "trim")
    for y0, y1, m, lo in ((U, G, "floor_wood", -.15), (G, C, "stone", 0)):
        x0, x1 = 8.8 + HT, 10 - HT; N = 18; dz = (STAIR_Z1 - STAIR_Z0) / N; dy = (y0 - y1) / N
        s.box(m, (8.8, y0 - .14, 0), (10, y0, STAIR_Z0), .9)
        for i in range(N): v.box(m, (x0, y0 - dy * (i + 1) - .18, STAIR_Z0 + dz * i), (x1, y0 - dy * i - (dy if i or True else 0) * 1 + 0, STAIR_Z0 + dz * (i + 1)), .55 + .3 * (i % 2)) ; v.box(m, (x0, y0 - dy * (i + 1) - .04, STAIR_Z0 + dz * i - .02), (x1, y0 - dy * (i + 1), STAIR_Z0 + dz * (i + 1)), .95)
        if m == "floor_wood": v.box("runner_m", (x0 + .2, y0 + .001, .1), (x1 - .2, y0 + .006, STAIR_Z0)); [v.box("runner_m", (x0 + .2, y0 - dy * (i + 1), STAIR_Z0 + dz * i - .022), (x1 - .2, y0 - dy * (i + 1) + .008, STAIR_Z0 + dz * (i + 1)), .8) for i in range(N)]
    pt = [(8.8, U - .15, STAIR_Z0), (10, U - .15, STAIR_Z0), (10, G - .15, STAIR_Z1), (8.8, G - .15, STAIR_Z1)]; s.facing("beams", pt, [(0, 0), (.6, 0), (.6, 2.7), (0, 2.7)], (0, -1, 0), [.7] * 4)
    pt = [(8.8, U - .15, 0), (10, U - .15, 0), (10, U - .15, STAIR_Z0), (8.8, U - .15, STAIR_Z0)]; s.facing("beams", pt, [(0, 0), (.6, 0), (.6, .6), (0, .6)], (0, -1, 0), [.7] * 4)
    pt = [(8.8, U + 2.7, 0), (10, U + 2.7, 0), (10, U + 2.7, 5.7), (8.8, U + 2.7, 5.7)]; s.facing("ceiling", pt, [(0, 0), (.4, 0), (.4, 2), (0, 2)], (0, -1, 0), [.8] * 4)
    for x in (8.8 + HT + .04, 10 - HT - .04):       # handrails
        for i in range(18): v.box("trim", (x - .025, U + .85 - i * .1778, STAIR_Z0 + i * .25), (x + .025, U + .9 - i * .1778, STAIR_Z0 + i * .25 + .26), .9)
    s.obj(); t.obj(); v.obj()

def build_attic():
    s, t = Soup("col_attic"), Soup("trim_attic"); K, R = 1.0, 2.9; roof = lambda z: A + K + (R - K) * (1 - abs(z - 6) / 4)
    for ax, line, off, u0, u1, n in edges(rect(3, 2, 13, 10)):
        hi = roof if ax == 1 else (lambda x: A + K)
        for q in wall(s, ax, line, off, u0, u1, n, lambda u: A, hi, [("planks_in", A, A + 4)], step=.4): frame(t, ax, line + off, n[0], q[0], q[1], q[2], q[3], "trim", sill=True)
    slab(s, "floor_dark", rect(3, 2, 13, 10), A, True)
    for z0, z1 in ((2, 6), (6, 10)):
        for i in range(10):
            pt = [(3 + i, roof(z0), z0), (4 + i, roof(z0), z0), (4 + i, roof(z1), z1), (3 + i, roof(z1), z1)]; s.facing("planks_in", pt, [(p[2] / 2, p[0] / 2) for p in pt], (0, -1, 0), [.6 if (z == 6 or abs(z - 6) == 4) else .9 for _, _, z in pt])
    for x in range(4, 13, 2):
        for z0, z1 in ((2, 6), (6, 10)):
            for k in range(8):
                a, b = z0 + (z1 - z0) * k / 8, z0 + (z1 - z0) * (k + 1) / 8; t.box("beams", (x - .06, min(roof(a), roof(b)) - .14, a), (x + .06, max(roof(a), roof(b)) - .02, b), .8)
        t.box("beams", (x - .05, roof(3.6) - .1, 3.6), (x + .05, roof(3.6), 8.4), .8)
    s.box("trim", (8.8, A + .001, 7.7), (9.8, A + .03, 8.7), .8); s.obj(); t.obj()

def build_exterior():
    s, t = Soup("col_ext"), Soup("trim_ext")
    for nme, (x0, z0, x1, z1) in BUILDINGS.items():
        top = {"house": 6.1, "garage": 3.0, "shed": 2.45}[nme]; mat = {"house": "clad", "garage": "brick_wall", "shed": "planks_in"}[nme]; mid = 6.0; rf = lambda z: 6.1 + 3.4 * (1 - abs(z - 6) / 6.0)
        for ax, line, o, u0, u1, n in ((0, z0, -EXT, x0 - EXT, x1 + EXT, (0, 0, -1)), (0, z1, EXT, x0 - EXT, x1 + EXT, (0, 0, 1)), (1, x0, -EXT, z0 - EXT, z1 + EXT, (-1, 0, 0)), (1, x1, EXT, z0 - EXT, z1 + EXT, (1, 0, 0))):
            hi = (lambda z: max(6.1, rf(z))) if nme == "house" and ax == 1 else (lambda u: top)
            hs = wall(s, ax, line, o, u0, u1, n, lambda u: -.4, hi, [("stone_wall", -.4, .45), (mat, .45, 12)] if nme == "house" else [(mat, -.4, 9)], corner=False, step=1.0)
            for q in hs:
                frame(t, ax, line + o, n[2] if ax == 0 else n[0], q[0], q[1], q[2], q[3], "trim_paint", .1, .04, q[4] == "window")
                if q[4] == "window":
                    B = lambda a, b, c, d, m="trim_paint", w=.02: t.box(m, *(((a, c, line - w), (b, d, line + w)) if ax == 0 else ((line - w, c, a), (line + w, d, b))))
                    um, vm = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; B(um - .02, um + .02, q[2], q[3]); B(q[0], q[1], vm - .02, vm + .02); [B(*z) for z in ((q[0], q[0] + .05, q[2], q[3]), (q[1] - .05, q[1], q[2], q[3]), (q[0], q[1], q[2], q[2] + .05), (q[0], q[1], q[3] - .05, q[3]))]
                    g = Soup("glass"); G_ = [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])]; GL.append((ax, line, G_))
    for z0, z1 in ((-.7, 6), (6, 12.7)):          # main roof
        f = lambda z: 6.1 + 3.4 * (1 - abs(z - 6) / 6.0) + .12
        for i in range(18):
            pt = [(-.6 + i * .956, f(z0), z0), (-.6 + (i + 1) * .956, f(z0), z0), (-.6 + (i + 1) * .956, f(z1), z1), (-.6 + i * .956, f(z1), z1)]; uv = [(p[0] / 2.4, p[2] / 2.0) for p in pt]
            t.facing("roof", pt, uv, (0, 1, 0)); t.facing("beams", [(p[0], p[1] - .1, p[2]) for p in pt], uv, (0, -1, 0))
    t.box("roof", (15.9, 3.0, 5.2), (21.4, 3.14, 12.4)); t.box("roof", (18.7, 2.45, -12.4), (23.3, 2.56, -8.0)); t.box("brick_wall", (-.45, 6, 8.6), (.45, 11, 9.8)); t.box("trim_paint", (-.6, 5.85, 12.55), (16.6, 6.05, 12.72)); t.box("trim_paint", (-.6, 5.85, -.72), (16.6, 6.05, -.55))
    s.box("stone", (6.9, -.2, 12.16), (9.1, -.02, 13.6)); t.box("trim_paint", (6.7, 2.6, 12.16), (9.3, 2.72, 13.7)); [t.box("trim_paint", (x - .06, -.05, 13.45), (x + .06, 2.6, 13.57)) for x in (6.85, 9.15)]; s.box("stone", (12.4, -.2, -1.1), (14.0, -.02, -.16))
    # reveals: between rooms, and through outside walls
    r = Soup("trim_reveals")
    for y, x, z, w, h0, h1, k in HOLES:
        on = [(ax, sg) for (x0, z0, x1, z1) in BUILDINGS.values() for ax, l, sg in ((0, z0, -1), (0, z1, 1), (1, x0, -1), (1, x1, 1)) if abs((z if ax == 0 else x) - l) < .02 and y >= G and (x0 - .1 < x < x1 + .1) and (z0 - .1 < z < z1 + .1)]
        ax = on[0][0] if on else next((a for rm in ROOMS.values() if LV[rm[0]] == y for a, l, *_r in [(e[0], e[1], e[3], e[4]) for e in edges(rm[1])] if abs((z if a == 0 else x) - l) < .02 and min(_r) < (x if a == 0 else z) < max(_r)), 1)
        if y == A: ax, on = 1, []
        i, o = (EXT, HT) if on and on[0][1] < 0 else (HT, EXT) if on else (HT, HT); reveal(r, y, x, z, w, h0, h1, k, i, o, ax, "stone" if y == C else "trim")
    s.obj(); t.obj(); r.obj()
    g = Soup("trim_glass")
    for ax, line, q in GL:
        pt = [(a, b, line) if ax == 0 else (line, b, a) for a, b in q]
        for n in ((0, 0, 1), (0, 0, -1)) if ax == 0 else ((1, 0, 0), (-1, 0, 0)): g.facing("glass_win", pt, [(0, 0), (1, 0), (1, 1), (0, 1)], n)
    g.obj()

def build_ground():
    s, t = Soup("col_ground"), Soup("trim_yard"); rnd = random.Random(4); gy = -.05
    def patch(x0, z0, x1, z1, step=2.0):
        nx, nz = max(1, round((x1 - x0) / step)), max(1, round((z1 - z0) / step))
        sh = lambda x, z: .55 + .45 * (.5 + .5 * math.sin(x * .7 + math.cos(z * .5) * 2) * math.cos(z * .6 + math.sin(x * .3)))
        for i in range(nx):
            for j in range(nz):
                a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; pt = [(a, gy, c), (b, gy, c), (b, gy, d), (a, gy, d)]
                s.facing("ground", pt, [(p[0] / 3, p[2] / 3) for p in pt], (0, 1, 0), [sh(p[0], p[2]) for p in pt])
    patch(-40, -30, 60, 0); patch(-40, 0, 0, 12); patch(16, 0, 60, 5.5); patch(21, 5.5, 60, 12); patch(-40, 12, 60, 62)
    def road(mat, x0, z0, x1, z1, y): t.facing(mat, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(x0 / 2, z0 / 2), (x1 / 2, z0 / 2), (x1 / 2, z1 / 2), (x0 / 2, z1 / 2)], (0, 1, 0))
    for i in range(16): road("gravel", 6.4 + .3 * math.sin(i), 12.3 + i * 1.2, 9.6 + .3 * math.cos(i * 1.3), 13.5 + i * 1.2, gy + .015)
    road("gravel", 9.0, 13, 20.4, 17.5, gy + .012); road("asphalt", -40, 31, 60, 37, gy + .02)
    for x in range(-40, 60, 5): road("trim_paint", x, 33.93, x + 2, 34.07, gy + .028)
    for a, b in (((-5, -14), (24, -13.6)), ((-5.4, -14), (-5, .4)), ((24, -14), (24.4, 5.9)), ((-5.4, 0), (-EXT, .4)), ((21.1, 5.5), (24.4, 5.9))): s.box("stone_wall", (a[0], -.3, a[1]), (b[0], 2.5, b[1]), .75); s.box("stone", (a[0] - .06, 2.5, a[1] - .06), (b[0] + .06, 2.62, b[1] + .06), .7)
    for x0, x1 in ((-14, 6.4), (9.6, 30)): s.box("stone_wall", (x0, -.3, 27.8), (x1, 1.1, 28.2), .75); [t.box("iron", (x0 + .1 + i * .2 - .01, 1.1, 27.99), (x0 + .1 + i * .2 + .01, 2.0, 28.01)) for i in range(int((x1 - x0) / .2))]; t.box("iron", (x0, 1.85, 27.98), (x1, 1.89, 28.02))
    for x in (6.25, 9.75): s.box("stone_wall", (x - .3, -.3, 27.7), (x + .3, 2.9, 28.3), .8); s.box("stone", (x - .38, 2.9, 27.62), (x + .38, 3.02, 28.38), .8)
    for a, b in (((-14.4, 5), (-14, 28.2)), ((30, 5), (30.4, 28.2))): s.box("stone_wall", (a[0], -.3, a[1]), (b[0], 2.0, b[1]), .75)
    s.box("stone_wall", (-14, -.3, 4.8), (-5, 2.0, 5.2), .7); s.box("stone_wall", (24.4, -.3, 4.8), (30.4, 2.0, 5.2), .7)
    s.obj(); t.obj()
    # bare trees and hedges
    def tree(tr, x, z, h, seed):
        r = random.Random(seed)
        def limb(p, d, l, rad, depth):
            n = 4 if depth else 6; q = Vector(p); ring0 = None; d = Vector(d)
            for k in range(n + 1):
                rr = rad * (1 - .55 * k / n); side = d.cross(Vector((0, 1, .01))); side = (side if side.length > .05 else Vector((1, 0, 0))).normalized(); up = side.cross(d).normalized(); m = 6 if depth < 2 else 4
                ring = [q + (side * math.cos(a * math.tau / m) + up * math.sin(a * math.tau / m)) * rr for a in range(m)]
                if ring0:
                    for a in range(m):
                        pt = [tuple(ring0[a]), tuple(ring0[(a + 1) % m]), tuple(ring[(a + 1) % m]), tuple(ring[a])]; c = sum((Vector(e) for e in pt), Vector()) / 4; tr.facing("bark", pt, [(a / m, k * l / n), ((a + 1) / m, k * l / n), ((a + 1) / m, (k + 1) * l / n), (a / m, (k + 1) * l / n)], tuple(c - (q - d * (l / n / 2))), [.6] * 4)
                ring0 = ring
                if depth < 3 and k > (2 if depth else 1) and k <= n:
                    for _ in range(1):
                        a = r.uniform(0, math.tau); nd = (d * .55 + Vector((math.cos(a), r.uniform(-.05, .55), math.sin(a))) * .8).normalized(); limb(q, nd, l * r.uniform(.45, .65), rr * .6, depth + 1)
                if k < n: q = q + d * (l / n); d = (d + Vector((r.uniform(-.16, .16), r.uniform(-.02, .1), r.uniform(-.16, .16)))).normalized()
        limb((x, gy - .2, z), (r.uniform(-.08, .08), 1, r.uniform(-.08, .08)), h, h * .035, 0)
    spots = [(-3, 16), (2, 20.5), (13.5, 21), (18, 24.5), (24, 18), (-9, 24), (4.0, 25.6), (11.8, 25), (-3.8, -2.6), (7.6, -11.6), (16.5, -10.5), (22.6, -3), (-9, 9), (-10, 17), (27, 10)] + [(rnd.uniform(-38, 58), rnd.choice((rnd.uniform(39, 60), rnd.uniform(-28, -16)))) for _ in range(26)]
    for c in range(4):
        tr = Soup(f"trim_trees{c}"); [tree(tr, x, z, rnd.uniform(4.2, 6.5), i * 7 + 3) for i, (x, z) in enumerate(spots) if i % 4 == c]; tr.obj()

if __name__ == "__main__":
    defmat("runner_m", "floral_jacquard", 1.0, (.55, .2, .15)); GL = []
    reset(); build_rooms(); build_stairs(); build_attic(); build_exterior(); build_ground()
    big = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), o.name) for o in bpy.data.objects), reverse=True); print("tris", sum(b[0] for b in big), big[:8])
    export(f"{ASSETS}/house/house.gltf")
