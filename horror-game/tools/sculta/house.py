"""Builds the house, stairs, attic, outside and grounds from ../layout.py with Sculta:
python3 house.py [part ...]     parts are room names, stairs, attic, outside, grounds
Writes assets/house/<part>.glb (seen), collision.json (felt) and occluders.json (hides what is behind walls).
Every wall is drawn in its own frame: u along it, v up, and -Y towards whoever stands in the room."""
import concurrent.futures as cf, json, math, os, pickle, random, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/.."]
import post
from build import BIN
from layout import *
OUT = os.path.normpath(HERE + "/../../assets/house"); TMP = os.environ.get("TMPDIR", "/tmp") + "/sculta_house"; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
HT, EXT, EH = .08, .16, 6.1
WALL = {"wood_dark": "wood_wainscot", "wood_paint": "wood_cream", "planks_in": "planks"}; MAT = lambda m: WALL.get(m, m)

LIB = open(HERE + "/lib.sculta").read() + '''
def run(p,a,b) = extrude2d(p,a,b,plane="yz") | smooth(28)
SKIRT = [(0,0),(-0.036,0),(-0.035,0.008),(-0.030,0.015),(-0.024,0.018),(-0.024,0.150),(-0.020,0.158),(-0.020,0.166),(-0.013,0.174),(-0.010,0.190),(-0.005,0.200),(0,0.202)]
SKIRTS = [(0,0),(-0.018,0),(-0.018,0.100),(-0.014,0.110),(-0.007,0.116),(0,0.118)]
DADO = [(0,-0.036),(-0.010,-0.036),(-0.014,-0.026),(-0.024,-0.018),(-0.034,-0.012),(-0.040,0),(-0.036,0.010),(-0.022,0.015),(-0.016,0.024),(-0.006,0.030),(0,0.032)]
PRAIL = [(0,-0.022),(-0.007,-0.022),(-0.010,-0.012),(-0.020,-0.006),(-0.024,0.004),(-0.022,0.014),(-0.014,0.016),(-0.012,0.010),(0,0.010)]
CORN = [(0,-0.185),(-0.012,-0.185),(-0.017,-0.176),(-0.017,-0.160),(-0.026,-0.154),(-0.026,-0.112),(-0.034,-0.106),(-0.040,-0.090),(-0.056,-0.064),(-0.082,-0.045),(-0.108,-0.038),(-0.112,-0.030),(-0.128,-0.030),(-0.128,-0.018),(-0.140,-0.012),(-0.142,0),(0,0)]
CORNS = [(0,-0.090),(-0.009,-0.090),(-0.013,-0.080),(-0.020,-0.060),(-0.036,-0.038),(-0.058,-0.024),(-0.064,-0.014),(-0.072,-0.012),(-0.072,0),(0,0)]
CAP = [(0,0),(-0.030,0),(-0.034,0.012),(-0.048,0.022),(-0.066,0.028),(-0.070,0.038),(-0.070,0.050),(0,0.056)]
ARCHI = [(0,0),(0.013,0),(0.016,0.006),(0.013,0.012),(0.018,0.016),(0.018,0.066),(0.023,0.070),(0.032,0.080),(0.035,0.092),(0.032,0.104),(0,0.104)]
ARCHS = [(0,0),(0.016,0),(0.020,0.006),(0.020,0.066),(0.014,0.074),(0,0.074)]
PMOLD = [(0,0),(0,-0.012),(0.005,-0.012),(0.010,-0.007),(0.016,-0.003),(0.017,0.003),(0.013,0.009),(0.006,0.012),(0,0.012)]
def panel(x0,x1,z0,z1) = field(x1-x0-0.03,z1-z0-0.03,0.013,0.032) | move((x0+x1)/2,0,z0+0.015)
def pmold(x0,x1,z0,z1) = frame(x1-x0-0.024,z1-z0-0.024,PMOLD,z0+0.012) | move((x0+x1)/2,-0.001,0)
def cloth(w,h,s,tie,seed) = sheet([[(s*w*(1-j/66*(1 if tie<0.5 else 1-0.50*(1/(1+((i/18-0.60)*5.2)*((i/18-0.60)*5.2)))-0.08*(i/18))), -0.112+min(0.030,w*0.075)*(1-0.68*tie*(1/(1+((i/18-0.60)*5.2)*((i/18-0.60)*5.2))))*sin(j*0.6+seed+0.12*sin(i*0.5))+0.008*sin(j*0.2+i*0.17+seed), h-h*i/18+0.008*sin(j*0.3+seed)*(1 if i==18 else 0)) for j in range(67)] for i in range(19)], t=0.0018) | smooth(75)
'''

class Part:
    """Collects Sculta statements. c: solid and in the scene, t: seen only, k: solid only, g: glass."""
    def __init__(s, name): s.name, s.lines, s.n, s.occ = name, [], 0, []
    def add(s, kind, expr, mat): s.lines.append(f"{kind}_{s.n} = {expr} | mat(\"{mat}\")"); s.n += 1
    def box(s, kind, mat, lo, hi, b=0):
        """Corners in game axes."""
        x0, x1 = sorted((lo[0], hi[0])); y0, y1 = sorted((lo[1], hi[1])); z0, z1 = sorted((lo[2], hi[2])); a = f"{x0:.4f},{x1:.4f},{-z1:.4f},{-z0:.4f},{y0:.4f},{y1:.4f}"; s.add(kind, f"B({a},{b})" if b else f"Bh({a})", mat)

class Wall:
    def __init__(s, part, a, b, n, y=0):
        """a, b: ends in game (x, z), n: the way it faces."""
        s.p, s.th, s.y = part, round(math.degrees(math.atan2(n[0], n[1]))) % 360, y; r = math.radians(s.th); s.d = (math.cos(r), -math.sin(r)); f = lambda q: q[0] * s.d[0] + q[1] * s.d[1]; s.o, e = sorted((a, b), key=f); s.L = f(e) - f(s.o); s.n = n
    def u(s, x, z): return (x - s.o[0]) * s.d[0] + (z - s.o[1]) * s.d[1]
    def put(s, kind, expr, mat): s.p.add(kind, f"{expr} | rot(0,0,{s.th}) | move({s.o[0]:.4f},{-s.o[1]:.4f},{s.y:.4f})", mat)
    def slab(s, kind, mat, v0, v1, holes, t=.05, pts=None, u0=0, u1=None):
        u1 = s.L if u1 is None else u1; e = f"extrude2d([{','.join(f'({u:.4f},{v:.4f})' for u, v in pts)}],0,{t},plane=\"xz\")" if pts else f"Bh({u0:.4f},{u1:.4f},0,{t},{v0:.4f},{v1:.4f})"
        c = [h for h in holes if h["b"] > u0 and h["a"] < u1 and h["v1"] > v0 and h["v0"] < v1]
        if c: e += " | cut(union([" + ",".join(f"Bh({h['a'] - .003:.4f},{h['b'] + .003:.4f},-1,1,{h['v0'] - (.003 if h['v0'] > .01 else .5):.4f},{h['v1'] + .003:.4f})" for h in c) + "]))"
        s.put(kind, e, mat)
    def occlude(s, v0, v1, holes):
        us = sorted({0, s.L} | {x for h in holes for x in (h["a"], h["b"]) if 0 < x < s.L}); vs = sorted({v0, v1} | {x for h in holes for x in (h["v0"], h["v1"]) if v0 < x < v1})
        for a, b in zip(us, us[1:]):
            for c, d in zip(vs, vs[1:]):
                if b - a > .12 and d - c > .12 and not any(h["a"] < (a + b) / 2 < h["b"] and h["v0"] < (c + d) / 2 < h["v1"] for h in holes): s.p.occ.append([[round(s.o[0] + s.d[0] * u - s.n[0] * .03, 3), round(s.y + v, 3), round(s.o[1] + s.d[1] * u - s.n[1] * .03, 3)] for u, v in ((a, c), (b, c), (b, d), (a, d))])
    def gaps(s, holes, v0, v1, m=.104):
        """The stretches of wall no opening interrupts between heights v0 and v1."""
        cur, out = 0, []
        for a, b in sorted((h["a"] - m, h["b"] + m) for h in holes if h["v0"] - m * .5 < v1 and h["v1"] + m > v0):
            if a > cur + .02: out.append((cur, a))
            cur = max(cur, b)
        return out + ([(cur, s.L)] if s.L > cur + .02 else [])
    def trim(s, prof, v, mat, holes, ends=0, y=0, m=.104, h=.05):
        for a, b in s.gaps(holes, v - h, v + h, m): s.put("t", f"run({prof},{a - (ends if a < .001 else 0):.4f},{b + (ends if b > s.L - .001 else 0):.4f}) | move(0,{y},{v:.4f})", mat)

HOLES = [dict(y=LV[d[1]], x=d[2], z=d[3], w=d[4], v0=0, v1=DOOR_H, k="door", m=d[5], id=d[0]) for d in DOORS] + [dict(y=LV[a[0]], x=a[1], z=a[2], w=a[3], v0=0, v1=a[4], k="arch", m="", id=f"arch{i}") for i, a in enumerate(ARCHES)] + [dict(y=0, x=SHUTTER[1], z=SHUTTER[2], w=SHUTTER[3], v0=0, v1=SHUTTER[4], k="shutter", m="", id="shutter")] + [dict(y=LV[w[0]], x=w[1], z=w[2], w=w[3], v0=w[5], v1=w[5] + w[4], k="window", m="", id=f"win{i}") for i, w in enumerate(WINDOWS)]
def holes_on(w, ylo, yhi, depth=.2):
    out = []
    for h in HOLES:
        d = abs((h["x"] - w.o[0]) * w.n[0] + (h["z"] - w.o[1]) * w.n[1]); u = w.u(h["x"], h["z"])
        if d < depth and -.01 < u < w.L + .01 and h["y"] + h["v1"] > ylo and h["y"] + h["v0"] < yhi: out.append(dict(h, a=u - h["w"] / 2, b=u + h["w"] / 2, v0=h["y"] + h["v0"] - w.y, v1=h["y"] + h["v1"] - w.y))
    return out

def edges(poly):
    """Room outline as (end, end, normal), pulled HT into the room."""
    n = len(poly); sg = 1 if sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) > 0 else -1; E = []
    for i in range(n): (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]; l = math.hypot(x1 - x0, z1 - z0); E.append(((x0, z0), (x1, z1), (-(z1 - z0) / l * sg, (x1 - x0) / l * sg)))
    for i, (a, b, m) in enumerate(E):
        p, q = E[i - 1][2], E[(i + 1) % n][2]; yield (a[0] + (m[0] + p[0]) * HT, a[1] + (m[1] + p[1]) * HT), (b[0] + (m[0] + q[0]) * HT, b[1] + (m[1] + q[1]) * HT), m
def rects_of(poly): return [(6, 0, 8.8, 12), (8.8, 5.7, 10, 12)] if poly is HALL else [(min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly))]

FANCY = {"parlour", "dining", "hall", "office", "landing", "room3"}
def doorway(w, h, mat, fancy, plain):
    c = (h["a"] + h["b"]) / 2; W = h["b"] - h["a"]; H = h["v1"]
    if plain:
        for a, b, lo, hi in ((h["a"] - .10, h["a"], 0, H + .10), (h["b"], h["b"] + .10, 0, H + .10), (h["a"] - .14, h["b"] + .14, H, H + .15)): w.put("t", f"box({b - a:.4f},0.05,{hi - lo:.4f}) | bevel(all,0.005,1) | deform(\"noise\",amount=0.006,scale=4,octaves=2,seed={int(a * 9 + 50)},subdivs=2) | move({(a + b) / 2:.4f},-0.01,{(lo + hi) / 2:.4f})", "beams")
        return
    w.put("t", f"frame({W:.4f},{H + .3:.4f},{'ARCHI' if fancy else 'ARCHS'},-0.3) | move({c:.4f},0,0)", mat); k = .108 if fancy else .078
    w.put("t", "union([" + ",".join(f"B({x:.4f},{x + k:.4f},-0.042,0,0,{.235 if fancy else .14},0.003)" for x in (h["a"] - k + .002, h["b"] - .002)) + "])", mat)
    if fancy: w.put("t", f"union([Bh({h['a'] - .10:.4f},{h['b'] + .10:.4f},-0.020,0,{H + .10:.4f},{H + .19:.4f}), run(CAP,{h['a'] - .125:.4f},{h['b'] + .125:.4f}) | move(0,0,{H + .185:.4f})])", mat)
def lining(w, h, mat, deep, stop=True):
    a, b, v0, v1 = h["a"], h["b"], h["v0"], h["v1"]; bs = [f"Bh({a - .02:.4f},{a:.4f},-0.001,{deep},{v0:.4f},{v1 + .02:.4f})", f"Bh({b:.4f},{b + .02:.4f},-0.001,{deep},{v0:.4f},{v1 + .02:.4f})", f"Bh({a:.4f},{b:.4f},-0.001,{deep},{v1:.4f},{v1 + .02:.4f})"]
    if h["k"] == "window": bs.append(f"Bh({a - .02:.4f},{b + .02:.4f},-0.001,{deep},{v0 - .02:.4f},{v0:.4f})")
    w.put("t", "union([" + ",".join(bs) + "])", mat)
    if h["k"] == "door": w.put("t", f"B({a:.4f},{b:.4f},0.010,{deep - .01:.3f},{v0 - .02:.4f},{v0 + .004:.4f},0.002)", mat)
def sash(w, h, mat, small=False):
    a, b, v0, v1 = h["a"], h["b"], h["v0"], h["v1"]; W, m = b - a, (v0 + v1) / 2; c = (a + b) / 2
    def leaf(lo, hi, y, low):
        r = .075 if low else .045; bars = [f"B({a + .012:.4f},{a + .060:.4f},{y},{y + .036},{lo:.4f},{hi:.4f},0.003)", f"B({b - .060:.4f},{b - .012:.4f},{y},{y + .036},{lo:.4f},{hi:.4f},0.003)", f"B({a + .058:.4f},{b - .058:.4f},{y},{y + .036},{lo:.4f},{lo + r:.4f},0.003)", f"B({a + .058:.4f},{b - .058:.4f},{y},{y + .036},{hi - .042:.4f},{hi:.4f},0.003)"]
        n = 1 if W < 1 else 2
        for i in range(1, n + 1): u = a + .06 + (W - .12) * i / (n + 1); bars.append(f"B({u - .010:.4f},{u + .010:.4f},{y + .004},{y + .032},{lo + r - .002:.4f},{hi - .04:.4f},0.004)")
        if not small: z = (lo + r + hi - .042) / 2; bars.append(f"B({a + .058:.4f},{b - .058:.4f},{y + .004},{y + .032},{z - .010:.4f},{z + .010:.4f},0.004)")
        w.put("t", "union([" + ",".join(bars) + "])", mat); w.put("g", f"Bh({a + .055:.4f},{b - .055:.4f},{y + .0165},{y + .0195},{lo + .035:.4f},{hi - .035:.4f})", "glass_window")
    leaf(v0 + .004, m + .02, .088, True); leaf(m - .02, v1 - .004, .128, False)
    w.put("t", "union([" + ",".join(f"B({x:.4f},{x + .013:.4f},0.070,0.200,{v0:.4f},{v1:.4f},0.003)" for x in (a, b - .013)) + "])", mat)
    w.put("t", f"union([B({c - .03:.4f},{c + .03:.4f},0.078,0.100,{m + .02:.4f},{m + .027:.4f},0.002), cyl(0.011,0.014,segs=14,at=({c:.4f},0.092,{m + .033:.4f})), tube([({c:.4f},0.092,{m + .037:.4f}),({c + .035:.4f},0.086,{m + .037:.4f})],r=0.004), sphere(0.007,segs=10,rings=8,at=({c + .037:.4f},0.086,{m + .037:.4f}))] + [union([rosette(0.012), tube(bezier([(-0.02,-0.004,0),(-0.02,-0.028,0.002),(0.02,-0.028,0.002),(0.02,-0.004,0)],8),r=0.0035,segs=6)]) | move(q,0.086,{v0 + .045:.4f}) for q in [{a + W * .28:.4f},{b - W * .28:.4f}]]) | smooth(50)", "brass_old")
def window(w, h, mat, fancy, plain, curtain, name):
    a, b, v0, v1 = h["a"], h["b"], h["v0"], h["v1"]; c, W, H = (a + b) / 2, b - a, v1 - v0
    w.put("t", f"frame({W:.4f},{H:.4f},{'ARCHI' if fancy else 'ARCHS'},{v0:.4f}) | move({c:.4f},0,0)", mat)
    w.put("t", f"union([B({a - .15:.4f},{b + .15:.4f},-0.085,0.085,{v0 - .028:.4f},{v0 + .004:.4f},0.009), run([(0,-0.022),(-0.030,-0.022),(-0.044,-0.010),(-0.050,0),(0,0)],{a - .12:.4f},{b + .12:.4f}) | move(0,0,{v0 - .026:.4f}), B({a - .10:.4f},{b + .10:.4f},-0.020,0,{v0 - .145:.4f},{v0 - .045:.4f},0.004)])", mat)
    if plain: return
    seed = int(h["x"] * 7 + h["z"] * 3 + h["y"]) % 17; small = name in ("kitchen", "bath"); tie = 0 if small else 1; top = v1 + .15; cl = "curtain_red" if name in FANCY else "curtain_cream"; bot = v0 - .06 if small else .035 if name in ("parlour", "dining", "room3", "landing", "office") else v0 - .45; cw = min(.30 if small else .50, W * .42)
    for sd, x in ((1, a - .16), (-1, b + .16)):
        w.put("t", f"cloth({cw:.3f},{top - .03 - bot:.4f},{sd},{tie},{seed + sd}) | move({x:.4f},0,{bot:.4f})", cl)
        if tie: zt = bot + (top - .03 - bot) * .40; w.put("t", f"union([sweep(circle2d(0.008,segs=8),[({x + sd * cw * .20:.4f}+{cw * .30:.4f}*cos(2*pi*i/22),-0.115+0.050*sin(2*pi*i/22),{zt:.4f}-0.02*cos(2*pi*i/22)*{sd}) for i in range(22)],closed=true), turned([(0,0.0),(0.017,0.0),(0.014,0.07),(0.008,0.085),(0.013,0.10),(0.008,0.115),(0,0.12)],14) | move({x + sd * cw * .30:.4f},-0.170,{zt - .15:.4f})]) | smooth(60)", "cord_gold")
    if fancy:
        n = max(3, round((W + .5) / .22)); x0, x1 = a - .24, b + .24
        w.put("t", f"union([B({x0:.4f},{x1:.4f},-0.19,0,{top - .02:.4f},{top + .10:.4f},0.004), run(CAP,{x0 - .03:.4f},{x1 + .03:.4f}) | scale(1,1,0.8) | move(0,-0.17,{top + .095:.4f}), B({x0 - .03:.4f},{x1 + .03:.4f},-0.17,0,{top + .095:.4f},{top + .135:.4f},0.003)])", mat)
        w.put("t", f"sheet([[({x0:.4f}+{x1 - x0:.4f}*j/{n * 8}, -0.178+0.006*sin(j*0.8)*(i/5), {top:.4f}-i/5*(0.13+0.085*abs(sin(j*pi/8)))) for j in range({n * 8 + 1})] for i in range(6)],t=0.004) | smooth(70)", cl)
        w.put("t", f"sweep(circle2d(0.006,segs=7),[({x0:.4f}+{x1 - x0:.4f}*j/{n * 8}, -0.180+0.006*sin(j*0.8), {top:.4f}-0.13-0.085*abs(sin(j*pi/8))) for j in range({n * 8 + 1})]) | smooth(60)", "cord_gold")
    else:
        w.put("t", f"union([cyl(0.0125,{W + .52:.4f},segs=14,axis=\"x\",at=({c:.4f},-0.115,{top:.4f}))] + [turned([(0,0),(0.014,0),(0.016,0.012),(0.011,0.02),(0.024,0.045),(0.020,0.066),(0.006,0.078),(0,0.08)],14) | rot(0,sd*90,0) | move({c:.4f}+sd*{W / 2 + .26:.4f},-0.115,{top:.4f}) for sd in [-1,1]] + [B({c:.4f}+sd*{W / 2 + .20:.4f}-0.010,{c:.4f}+sd*{W / 2 + .20:.4f}+0.010,-0.125,0,{top - .012:.4f},{top + .012:.4f},0.002) for sd in [-1,1]]) | smooth(50)", "brass_old")
        w.put("t", f"union([torus(0.0185,0.0026,segs=16,rings=6) | rot(0,90,0) | rot(0,0,9*(i%3-1)) | move({c:.4f}+sd*({W / 2 + .15:.4f}-i*{cw / 7:.4f}),-0.115,{top - .003:.4f}) for sd in [-1,1] for i in range(7)]) | smooth(60)", "brass_old")

DONE = set()
def owner(h):
    """The one wall whose room makes this opening's lining: the first room listed that touches it."""
    for nm, r in ROOMS.items():
        if LV[r[0]] == h["y"]:
            for a, b, n in edges(r[1]):
                w = Wall(None, a, b, n)
                if abs((h["x"] - a[0]) * n[0] + (h["z"] - a[1]) * n[1]) < .2 and 0 < w.u(h["x"], h["z"]) < w.L: return nm
def outer(h): return h["y"] >= 0 and h["y"] < A and any((abs(h["z"] - z) < .02 and x0 - .1 < h["x"] < x1 + .1 for x0, z0, x1, z1 in BUILDINGS.values() for z in (z0, z1)).__next__() if False else (abs(h["z"] - z0) < .02 or abs(h["z"] - z1) < .02) and x0 - .1 < h["x"] < x1 + .1 or (abs(h["x"] - x0) < .02 or abs(h["x"] - x1) < .02) and z0 - .1 < h["z"] < z1 + .1 for x0, z0, x1, z1 in BUILDINGS.values())

def room(name):
    lv, poly, h, wm, dado, fl, ce, _ = ROOMS[name]; y = LV[lv]; p = Part(name); rnd = random.Random(name); fancy = name in FANCY or name == "nursery"; plain = lv == "C" or name in ("garage", "shed"); tm = "wood_trimpaint" if dado in ("wood_paint", "tiles_white") or name in ("utility", "room1", "room2", "room4") else "trim"; pm = MAT(dado) if dado and "tiles" not in dado else None; dh = 1.45 if dado == "tiles_white" else .95; cm = "wood_trimpaint"
    for a, b, n in edges(poly):
        w = Wall(p, a, b, n, y); hs = holes_on(w, y, y + h); w.occlude(0, h, hs)
        if dado: w.slab("c", MAT(dado), 0, dh, hs); w.slab("c", MAT(wm), dh, h, hs)
        else: w.slab("c", MAT(wm), 0, h, hs)
        if not plain:
            sk = "SKIRT" if fancy else "SKIRTS"
            if dado != "tiles_white": w.trim(sk, 0, pm if pm else tm, hs, m=.106 if fancy else .076, h=.02, y=-.012 if pm else 0)
            w.trim("CORN" if fancy else "CORNS", h, cm, [])
            if fancy: k = int(w.L / .058); w.put("t", f"union([Bh(0.02+i*0.058,0.052+i*0.058,-0.046,-0.020,{h - .150:.4f},{h - .116:.4f}) for i in range({k})])", cm)
            if dado != "tiles_white": w.trim("PRAIL", h - .44, tm if fancy else cm, hs)
            if dado: w.trim("DADO" if dado != "tiles_white" else "PRAIL", dh, pm or "ceramic_blue", hs, y=-.012 if pm else 0)
            if pm:                                  # raised and fielded panelling, lower under the windows
                segs = [(u0, u1, dh) for u0, u1 in w.gaps(hs, .2, dh)] + [(q["a"] - .104, q["b"] + .104, q["v0"] - .15) for q in hs if q["k"] == "window" and q["v0"] < dh + .1]
                for u0, u1, top in segs:
                    if top < .35: continue
                    k = max(1, round((u1 - u0) / .62)); s = (u1 - u0) / k; bz = .29; tz = top - (.12 if top == dh else .075)
                    if u1 - u0 < .22: w.put("t", f"Bh({u0:.4f},{u1:.4f},-0.012,0,0,{top:.4f})", pm); continue
                    w.put("t", f"union([B({u0:.4f},{u1:.4f},-0.013,0.002,0.18,{bz:.4f},0.002), B({u0:.4f},{u1:.4f},-0.013,0.002,{tz:.4f},{top:.4f},0.002)] + [B(max({u0:.4f},{u0:.4f}+i*{s:.4f}-0.045),min({u1:.4f},{u0:.4f}+i*{s:.4f}+0.045),-0.0125,0.002,{bz - .01:.4f},{tz + .01:.4f},0.002) for i in range({k + 1})])", pm)
                    for i in range(k): x0, x1 = u0 + i * s + .045, u0 + (i + 1) * s - .045; w.put("t", f"panel({x0:.4f},{x1:.4f},{bz:.4f},{tz:.4f})", pm); w.put("t", f"pmold({x0:.4f},{x1:.4f},{bz:.4f},{tz:.4f}) | move(0,-0.004,0)", pm)
        for q in hs:
            if q["k"] == "window": window(w, q, tm, fancy, plain, True, name)
            elif q["k"] != "shutter": doorway(w, q, tm, fancy, plain)
            if owner(q) == name:
                deep = .24 if outer(q) else .16; lining(w, q, "beams" if plain else tm, deep)
                if q["k"] == "window": sash(w, q, "wood_trimpaint", q["v1"] - q["v0"] < .8)
    for x0, z0, x1, z1 in rects_of(poly):
        p.box("c", MAT(fl), (x0, y - .05, z0), (x1, y, z1)); p.box("c", MAT(ce), (x0, y + h, z0), (x1, y + h + .05, z1)); p.occ += [[[x0, y - .02, z0], [x1, y - .02, z0], [x1, y - .02, z1], [x0, y - .02, z1]], [[x0, y + h + .02, z0], [x1, y + h + .02, z0], [x1, y + h + .02, z1], [x0, y + h + .02, z1]]]
        if ce == "beams":
            for i in range(int((x1 - x0) / .62)): p.add("t", f"box(0.105,{z1 - z0 - .16:.3f},0.17) | bevel(all,0.012,2) | deform(\"noise\",amount=0.014,scale=3.2,octaves=3,seed={i + len(name)},subdivs=2) | smooth(40) | move({x0 + .36 + i * .62:.4f},{-(z0 + z1) / 2:.4f},{y + h - .085:.4f})", "beams")
    for l in LIGHTS:
        if l["k"] == "ceiling" and abs(l["p"][1] - y) < h and not plain and any(x0 < l["p"][0] < x1 and z0 < l["p"][2] < z1 for x0, z0, x1, z1 in rects_of(poly)) and fancy:
            x, z = l["p"][0], -l["p"][2]; p.add("t", f"turned([(0,-0.050),(0.040,-0.050),(0.055,-0.040),(0.075,-0.034),(0.085,-0.020),(0.200,-0.016),(0.215,-0.030),(0.235,-0.032),(0.250,-0.018),(0.300,-0.012),(0.320,-0.024),(0.350,-0.022),(0.365,0.002),(0,0.002)],64) | move({x},{z},{y + h})", cm)
            p.add("t", f"union([sphere(1,segs=10,rings=8) | scale(0.050,0.018,0.012) | move(0.145,0,-0.020) | rot(0,0,i*30) for i in range(12)] + [sphere(1,segs=10,rings=8) | scale(0.018,0.030,0.010) | move(0.275,0,-0.017) | rot(0,0,i*15) for i in range(24)]) | smooth(60) | move({x},{z},{y + h})", cm)
    return p

def stairs(_):
    p = Part("stairs"); Z0, Z1 = STAIR_Z0, STAIR_Z1
    for a, b, n in edges(rect(8.8, 0, 10, 5.7)):
        w = Wall(p, a, b, n, 0); side = abs(n[0]) > .5
        if side:
            zs = lambda z: w.u(a[0], z); P = lambda L: sorted({(round(zs(z), 4), v) for z, v in L}); lo, hi = HT, 5.7 - HT
            up = [(lo, U), (Z0, U), (hi, G), (hi, U + 2.7), (lo, U + 2.7)]; dn = [(lo, G), (Z0, G), (hi, C), (hi, G - .15), (Z0, U - .15), (lo, U - .15)]
            w.slab("c", "wp_green", U, U + 2.7, [q for q in holes_on(w, U, U + 2.7) if q["y"] == U], pts=[(zs(z), v) for z, v in up]); w.slab("c", "stone_wall", G, U - .15, [q for q in holes_on(w, G, U - .2) if q["y"] == G and q["v0"] >= 0], pts=[(zs(z), v) for z, v in dn])
            for prof, f, m, dz in (("SKIRT", U, "trim", .10), ("DADO", U, "wood_wainscot", 1.0), ("CORNS", None, "wood_trimpaint", 0)):
                if f is None: w.put("t", f"run(CORNS,0,{w.L:.4f}) | move(0,0,{U + 2.7})", m); continue
                q0, q1 = (zs(Z0 + .1), zs(hi)); l = math.hypot(q1 - q0, U); an = math.degrees(math.atan2(U, abs(q1 - q0))); s = 1 if q1 > q0 else -1; w.put("t", f"run({prof},{-.1 if s > 0 else -l},{l if s > 0 else .1:.4f}) | rot(0,{an * s:.4f},0) | move({q0:.4f},0,{U + dz:.4f})", m)
            q0, q1 = zs(Z0 - .25), zs(hi - .1); s = 1 if q1 > q0 else -1; sl = U / (Z1 - Z0); pt = lambda q, v: f"({q0 + s * q:.4f},-0.075,{v:.4f})"; L = abs(q1 - q0)
            for top, m in ((U, "walnut"), (G, "wood_rough")): w.put("t", f"union([sweep(ellipse2d(0.024,0.030,segs=16),[{pt(0, top + .90)},{pt(.25, top + .90)},{pt(L, top + .90 - (L - .25) * sl * (U if top else 3.0) / U)}])] + [tube(bezier([(0,-0.075,-0.03),(0,-0.075,-0.075),(0,-0.03,-0.085),(0,0,-0.085)],8),r=0.007,segs=8) | move({q0:.4f}+{s}*q,0,{top + .90}-max(0,q-0.25)*{sl * (U if top else 3.0) / U:.4f}) for q in [0.15,1.3,2.5,3.7]]) | smooth(50)", m)
        else:
            first = a[1] < 1; 
            if first: w.slab("c", "wp_green", U, U + 2.7, []); w.slab("c", "stone_wall", G, U - .15, [])
            else: w.slab("c", "wp_green", G, U + 2.7, [q for q in holes_on(w, .1, U)]); w.slab("c", "stone_wall", C, G - .15, [q for q in holes_on(w, C + .1, G - .2)])
            w.put("t", f"run(CORNS,0,{w.L:.4f}) | move(0,0,{U + 2.7})", "wood_trimpaint")
        for q in holes_on(w, C, U + 2.7):
            doorway(Wall(p, a, b, n, q["y"]), dict(q, v0=0, v1=q["v1"] - q["y"]), "beams" if q["y"] == C else "trim", False, q["y"] == C)
    for top, bot, st in ((U, G, 0), (G, C, 1)):
        x0, x1, N = 8.88, 9.92, 18; dz, dy = (Z1 - Z0) / N, (top - bot) / N; cx = 9.4; sm_ = "stone" if st else "floor_dark"
        p.box("c", "stone" if st else "floor_wood", (8.8, top - .14, 0), (10, top, Z0))
        if st: p.add("t", f"union([box({x1 - x0:.3f},{dz + .02:.4f},0.30) | bevel(\"on:top\",0.014,2) | deform(\"noise\",amount=0.010,scale=5,octaves=2,seed=i,subdivs=2) | move({cx},-({Z0 + dz / 2:.4f}+i*{dz:.4f}),{top - .15:.4f}-(i+1)*{dy:.5f}) for i in range({N})]) | smooth(35)", "stone")
        else:
            p.add("t", f"union([box({x1 - x0:.3f},{dz + .035:.4f},0.030) | bevel(\"on:front\",0.013,4) | move({cx},-({Z0 + dz / 2 + .0:.4f}+i*{dz:.4f})+0.0,{top - .015:.4f}-(i+1)*{dy:.5f}) for i in range({N})]) | smooth(40)", "floor_dark".replace("floor_dark", "oak_dark")); p.add("t", f"union([Bh({x0},{x1},-({Z0:.4f}+i*{dz:.4f}),-({Z0 - .02:.4f}+i*{dz:.4f}),{top:.4f}-(i+1)*{dy:.5f},{top - .002:.4f}-i*{dy:.5f}) for i in range({N})])", "oak_dark")
            path = [f"({cx},{-(Z0 - .30):.4f},{top + .004:.4f})"]
            for i in range(N): zz = Z0 + i * dz; path += [f"({cx},{-(zz + .018):.4f},{top + .004 - i * dy:.4f})", f"({cx},{-(zz + .024):.4f},{top - .012 - i * dy:.4f})", f"({cx},{-(zz + .006):.4f},{top - .040 - i * dy:.4f})", f"({cx},{-(zz + .008):.4f},{top + .008 - (i + 1) * dy:.4f})"]
            pts = ",".join(path); p.add("t", f"sheet([[(q[0]+(j-1)*0.36,q[1],q[2]) for j in range(3)] for q in [{pts}]],t=0.006) | smooth(40)", "damask_red"); p.add("t", f"union([cyl(0.006,0.82,segs=10,axis=\"x\",at=({cx},-({Z0 + .016:.4f}+i*{dz:.4f}),{top + .016:.4f}-(i+1)*{dy:.5f})) for i in range({N})] + [sphere(0.011,segs=10,rings=8,at=({cx}+sd*0.41,-({Z0 + .016:.4f}+i*{dz:.4f}),{top + .016:.4f}-(i+1)*{dy:.5f})) for i in range({N}) for sd in [-1,1]]) | smooth(60)", "brass_old")
    an = math.degrees(math.atan2(U, Z1 - Z0)); l = math.hypot(U, Z1 - Z0); p.add("c", f"box(1.2,{l:.4f},0.03) | rot({an:.4f},0,0) | move(9.4,{-(Z0 + Z1) / 2:.4f},{U / 2 - .15:.4f})", "planks"); p.box("c", "planks", (8.8, U - .18, 0), (10, U - .15, Z0)); p.box("c", "ceiling", (8.8, U + 2.7, 0), (10, U + 2.75, 5.7))
    return p

def attic(_):
    p = Part("attic"); K, R = 1.0, 2.9; roof = lambda z: A + K + (R - K) * (1 - abs(z - 6) / 4); s = (R - K) / 4; an = math.degrees(math.atan(s)); sl = math.hypot(4, R - K)
    for a, b, n in edges(rect(3, 2, 13, 10)):
        w = Wall(p, a, b, n, A); hs = holes_on(w, A, A + 4)
        if abs(n[0]) > .5: zs = lambda z: w.u(a[0], z); w.slab("c", "planks", 0, 4, hs, pts=[(zs(2.08), 0), (zs(9.92), 0), (zs(9.92), roof(9.92) - A), (zs(6), R), (zs(2.08), roof(2.08) - A)])
        else: w.slab("c", "planks", 0, K + .1, [])
        for q in hs: w.put("t", f"frame({q['b'] - q['a']:.3f},{q['v1'] - q['v0']:.3f},ARCHS,{q['v0']:.3f}) | move({(q['a'] + q['b']) / 2:.3f},0,0)", "beams"); lining(w, q, "beams", 3.24 if False else .24); sash(w, q, "wood_trimpaint", True)
    p.box("c", "floor_dark", (3, A - .05, 2), (13, A, 10))
    for sd in (-1, 1): p.add("c", f"box(10,{sl:.4f},0.03) | rot({an * sd:.4f},0,0) | move(8,{-(6 + sd * 2)},{A + (K + R) / 2 + .015:.4f})", "planks")
    for i in range(13):
        x = 3.4 + i * .77
        for sd in (-1, 1): p.add("t", f"box(0.07,{sl:.4f},0.13) | bevel(all,0.007,1) | deform(\"noise\",amount=0.010,scale=3,octaves=2,seed={i * 2 + sd + 3},subdivs=2) | rot({an * sd:.4f},0,0) | move({x:.3f},{-(6 + sd * 2)},{A + (K + R) / 2 - .065:.4f})", "beams")
        if i % 3 == 1: p.add("t", f"box(0.08,4.6,0.15) | bevel(all,0.008,1) | deform(\"noise\",amount=0.012,scale=3,octaves=2,seed={i + 40},subdivs=2) | move({x + .075:.3f},-6,{A + 1.86:.4f})", "beams"); p.add("t", f"box(0.075,0.12,0.90) | bevel(all,0.006,1) | move({x + .075:.3f},-6,{A + 2.35:.3f})", "beams")
    p.add("t", f"union([B(3.08,12.92,-6.03,-5.97,{A + R - .24:.3f},{A + R - .02:.3f},0.005)] + [box(9.84,0.10,0.16) | bevel(all,0.01,1) | move(8,-6+sd*2.2,{roof(3.8) - .16:.3f}) for sd in [-1,1]])", "beams"); p.add("t", f"union([B(8.8+i*0.2,8.985+i*0.2,-8.7,-7.7,{A},{A + .028},0.003) for i in range(5)] + [B(8.86,9.74,-8.62,-8.54,{A + .026},{A + .05},0.003), B(8.86,9.74,-7.86,-7.78,{A + .026},{A + .05},0.003)])", "wood_rough")
    p.occ += [[[3, A - .02, 2], [13, A - .02, 2], [13, A - .02, 10], [3, A - .02, 10]]]; return p

def outside(_):
    p = Part("outside"); rnd = random.Random(8); rf = lambda z: EH + 3.4 * (1 - abs(z - 6) / 6)
    for nme, (x0, z0, x1, z1) in BUILDINGS.items():
        top = {"house": EH, "garage": 3.0, "shed": 2.45}[nme]
        for a, b, n in (((x0 - EXT, z0 - EXT), (x1 + EXT, z0 - EXT), (0, -1)), ((x0 - EXT, z1 + EXT), (x1 + EXT, z1 + EXT), (0, 1)), ((x0 - EXT, z0 - EXT), (x0 - EXT, z1 + EXT), (-1, 0)), ((x1 + EXT, z0 - EXT), (x1 + EXT, z1 + EXT), (1, 0))):
            w = Wall(p, a, b, n, 0); hs = [q for q in holes_on(w, 0, 6.1, .25) if q["y"] >= 0]; w.occlude(0, top, hs)
            if nme == "garage" and n[0] < 0: continue
            gable = nme == "house" and abs(n[0]) > .5; zs = lambda z: w.u(a[0], z); pts = [(0, -.4), (w.L, -.4), (w.L, EH), (zs(6), EH + 3.4), (0, EH)] if gable else None
            w.slab("c", {"house": "wood_ext", "garage": "brick_wall", "shed": "planks"}[nme], -.4, top, hs, pts=pts, t=.04)
            if nme == "house":
                w.put("t", f"union([box({w.L + .06:.4f},0.05,0.86) | bevel(all,0.01,1) | move({w.L / 2:.4f},-0.012,0.03)" + "]" + (" ) | cut(union([" + ",".join(f"Bh({q['a']:.4f},{q['b']:.4f},-1,1,-0.03,3)" for q in hs if q["y"] == 0 and q["k"] != "window") + "]))" if any(q["y"] == 0 and q["k"] != "window" for q in hs) else ")"), "stone_wall")
                board = "[(0,0),(-0.026,0),(-0.026,0.012),(-0.008,0.172),(0,0.172)]"; rows = int((EH - .47) / .155); W0 = f"union([run({board},0,{w.L:.4f}) | move(0,0,0.47+i*0.155) for i in range({rows})])"; c = [q for q in hs if q["v1"] > .47]
                if c: W0 += " | cut(union([" + ",".join(f"Bh({q['a'] - .11:.4f},{q['b'] + .11:.4f},-1,1,{q['v0'] - .10 if q['k'] == 'window' else -1:.4f},{q['v1'] + .11:.4f})" for q in c) + "]))"
                w.put("t", W0, "wood_ext")
                if gable: w.put("t", f"union([run({board},max(0,{zs(6):.4f}-({w.L / 2:.4f})*(1-i*0.155/3.4)),min({w.L:.4f},{zs(6):.4f}+({w.L / 2:.4f})*(1-i*0.155/3.4))) | move(0,0,{EH - .02}+i*0.155) for i in range(21)])", "wood_ext")
                w.put("t", f"union([B({u:.4f},{u + .13:.4f},-0.040,0,0.46,{EH},0.004) for u in (0,)] ".replace("for u in (0,)", "") + f", B({w.L - .13:.4f},{w.L:.4f},-0.040,0,0.46,{EH},0.004)])".replace(", B", " + [B") if False else f"union([B(0,0.13,-0.040,0,0.46,{EH},0.004), B({w.L - .13:.4f},{w.L:.4f},-0.040,0,0.46,{EH},0.004), run(CAP,0,{w.L:.4f}) | scale(1,0.8,1) | move(0,0,0.455)])", "wood_trimpaint")
            for q in hs:
                if q["k"] == "shutter" or (q["y"] >= A): continue
                c, W, H = (q["a"] + q["b"]) / 2, q["b"] - q["a"], q["v1"] - q["v0"]; v0 = q["v0"] if q["k"] == "window" else q["v0"] - .3; w.put("t", f"frame({W:.4f},{q['v1'] - v0:.4f},ARCHI,{v0:.4f}) | move({c:.4f},-0.004,0)", "wood_trimpaint"); w.put("t", f"run(CAP,{q['a'] - .15:.4f},{q['b'] + .15:.4f}) | move(0,0,{q['v1'] + .10:.4f})", "wood_trimpaint")
                if q["k"] != "window": continue
                w.put("t", f"box({W + .30:.4f},0.16,0.07) | bevel(all,0.012,2) | rot(6,0,0) | move({c:.4f},-0.055,{q['v0'] - .04:.4f})", "stone")
                sw = min(W / 2 - .01, .55)
                if nme == "house" and q["a"] - .13 - sw > 0 and q["b"] + .13 + sw < w.L and H > .8:
                    for sd in (-1, 1):
                        cu = (q["a"] - .125 - sw / 2) if sd < 0 else (q["b"] + .125 + sw / 2); tilt = rnd.choice((0, 0, 0, 2.5, -4)); ns = int((H - .2) / .048)
                        w.put("t", f"union([B({-sw / 2:.4f},{-sw / 2 + .055:.4f},-0.036,0,0,{H:.4f},0.003), B({sw / 2 - .055:.4f},{sw / 2:.4f},-0.036,0,0,{H:.4f},0.003)] + [B({-sw / 2 + .053:.4f},{sw / 2 - .053:.4f},-0.034,-0.002,z,z+0.075,0.003) for z in [0,{H / 2 - .04:.4f},{H - .075:.4f}]] + [box({sw - .10:.4f},0.007,0.046) | rot(-38,0,0) | move(0,-0.018,0.085+i*0.048) for i in range({ns}) if abs(0.085+i*0.048-{H / 2:.4f})>0.05]) | rot(0,{tilt},0) | move({cu:.4f},-0.034,{q['v0']:.4f})", "wood_green")
    # the main roof, slate by slate
    an = math.degrees(math.atan(3.4 / 6)); L = 6.75 / math.cos(math.radians(an)); rows = int(L / .235)
    for sd in (-1, 1):
        p.add("t", f"box(17.24,{L:.4f},0.05) | rot({an * sd:.4f},0,0) | move(8,{-(6 + sd * 3.36):.4f},{(rf(6) + EH + 3.4 - 3.4 * 6.72 / 6) / 2 + .10:.4f})", "beams"); at_, rt = [], []
        for r in range(rows):
            d = (r + .5) * .235; z = 6 + sd * d * math.cos(math.radians(an)); y = EH + 3.4 - d * math.sin(math.radians(an)) + .155
            for i in range(57):
                if rnd.random() < .012: continue
                at_.append(f"({-.58 + (i + (r % 2) * .5) * .302 + rnd.uniform(-.004, .004):.3f},{-z:.3f},{y + rnd.uniform(0, .006):.3f})"); rt.append(f"({(an + 2.2) * sd + (rnd.uniform(-1, 1) if rnd.random() < .9 else rnd.uniform(-5, 5)):.2f},{rnd.uniform(-1, 1):.2f},{rnd.uniform(-1.5, 1.5) if rnd.random() < .95 else rnd.uniform(-9, 9):.2f})")
        p.lines.append(f"_sl{sd + 1} = B(-0.147,0.147,-0.19,0.19,-0.006,0.006,0.003) | mat(\"roof\")")
        for k in range(0, len(at_), 500): p.lines.append(f"t_{p.n} = inst(_sl{sd + 1}, at=[{','.join(at_[k:k + 500])}], rot=[{','.join(rt[k:k + 500])}], name=\"t_{p.n}_\")"); p.n += 1
    y6 = EH + 3.4 + .16; p.add("t", f"union([revolve([(0.10,0),(0.118,0),(0.118,0.42),(0.10,0.42),(0.10,0)],16) | rot(0,90,0) | move(-0.6+i*0.40,-6,{y6 - .055:.3f}) for i in range(43)])", "terracotta")
    for x in (-.62, 16.62):
        for sd in (-1, 1): p.add("t", f"union([box(0.045,{L:.4f},0.24) | bevel(all,0.004,1), box(0.075,{L:.4f},0.04) | move(0,0,0.13)]) | rot({an * sd:.4f},0,0) | move({x},{-(6 + sd * 3.36):.4f},{EH + 3.4 - 3.4 * 3.36 / 6 + .02:.4f})", "wood_trimpaint")
        p.add("t", f"union([turned([(0,-0.45),(0.02,-0.44),(0.04,-0.38),(0.02,-0.32),(0.045,-0.26),(0.045,0.05),(0.02,0.10),(0.05,0.2),(0.012,0.34),(0,0.5)],16)]) | move({x},-6,{y6 - .05:.3f})", "wood_trimpaint")
    ye = EH + 3.4 - 3.4 * 6.72 / 6 + .02
    for sd, z in ((1, 12.76), (-1, -.76)):
        p.add("t", f"extrude2d([(0.062*cos(pi+pi*i/12),0.062*sin(pi+pi*i/12)) for i in range(13)]+[(0.056*cos(-pi*i/12),0.056*sin(-pi*i/12)) for i in range(13)],-0.66,16.66,plane=\"yz\") | smooth(40) | move(0,{-z:.3f},{ye:.3f})", "iron"); p.add("t", f"union([B(-0.6,16.6,{-z + sd * .06 - .012:.3f},{-z + sd * .06 + .012:.3f},{ye - .14:.3f},{ye + .10:.3f},0.004), Bh(-0.6,16.6,{min(-z + sd * .06, -(12.16 if sd > 0 else -.16)):.3f},{max(-z + sd * .06, -(12.16 if sd > 0 else -.16)):.3f},{ye - .10:.3f},{ye - .08:.3f})] + [extrude2d([(0,0),(0.40,0),(0.38,-0.06),(0.22,-0.12),(0.10,-0.26),(0,-0.36)],-0.03,0.03,plane=\"yz\") | rot(0,0,{180 if sd > 0 else 0}) | move(0.4+i*0.95,{-(12.17 if sd > 0 else -.17):.3f},{ye - .10:.3f}) for i in range(17)])".replace("rot(0,0,0)", "scale(1,1,1)"), "wood_trimpaint")
        for x in (-.05, 16.05): d = -(12.16 + .10 if sd > 0 else -.26); p.add("t", f"union([tube([({x},{-z:.3f},{ye - .05:.3f}),({x},{-z:.3f},{ye - .16:.3f}),({x},{d:.3f},{ye - .45:.3f}),({x},{d:.3f},0.16),({x},{d - .09 * sd:.3f},0.05)],r=0.038,segs=12)] + [cyl(0.048,0.05,segs=14,at=({x},{d:.3f},h)) for h in [0.6,2.4,4.2]] + [B({x - .07},{x + .07},{d - .02:.3f},{d + .02:.3f},h-0.012,h+0.012,0.002) for h in [0.66,2.46,4.26]]) | smooth(45)", "iron")
    p.add("t", "union([B(-0.42,0.42,-9.72,-8.68,6.0,10.55,0.006), B(-0.47,0.47,-9.77,-8.63,10.35,10.43,0.006), B(-0.52,0.52,-9.82,-8.58,10.43,10.55,0.006), B(-0.46,0.46,-9.76,-8.64,10.55,10.66,0.006)])", "brick_wall"); p.add("t", "union([turned([(0.09,0),(0.15,0),(0.15,0.06),(0.115,0.09),(0.10,0.42),(0.13,0.45),(0.13,0.50),(0.09,0.50),(0.09,0)],24) | move(0,-9.2+sd*0.26,10.62) for sd in [-1,1]])", "terracotta")
    # porch
    p.add("t", "union([box(2.5,1.7,0.10) | bevel(all,0.012,2) | move(8,-13.0,2.62), run(CAP,-1.25,1.25) | scale(1,1.4,1.6) | move(8,-13.84,2.64), run(CAP,-0.85,0.85) | scale(1,1.4,1.6) | rot(0,0,-90) | move(6.76,-13.0,2.64), run(CAP,-0.85,0.85) | scale(1,1.4,1.6) | rot(0,0,90) | move(9.24,-13.0,2.64), B(6.80,9.20,-13.76,-13.62,2.42,2.58,0.004), B(6.80,6.94,-13.7,-12.2,2.42,2.58,0.004), B(9.06,9.20,-13.7,-12.2,2.42,2.58,0.004)])", "wood_trimpaint"); p.add("t", "loft([(2.70,rect2d(2.62,1.86)),(3.02,rect2d(1.9,1.0))]) | move(8,-13.02,0)", "roof")
    p.add("t", "union([turned([(0,0),(0.10,0),(0.10,0.05),(0.085,0.07),(0.085,0.30),(0.095,0.32),(0.06,0.36),(0.075,0.44),(0.070,1.2),(0.055,1.95),(0.07,1.98),(0.07,2.02),(0.055,2.06),(0.085,2.18),(0.085,2.42),(0,2.42)],24) | move(q[0],-13.68,0) for q in [(6.87,0),(9.13,0)]] + [B(q-0.10,q+0.10,-13.78,-13.58,-0.02,0.06,0.004) for q in [6.87,9.13]] + [tube(bezier([(sx*(1.06),0,2.08),(sx*0.98,0,2.30),(sx*0.80,0,2.40),(sx*0.56,0,2.42)],10),r=0.018,segs=8) | move(8,-13.68,0) for sx in [-1,1]]) | smooth(45)", "wood_trimpaint")
    p.add("c", "union([box(2.6,1.72,0.20) | bevel(\"on:top\",0.02,2) | move(8,-13.02,-0.12), box(3.0,0.36,0.10) | bevel(\"on:top\",0.015,2) | move(8,-14.0,-0.10)]) | deform(\"noise\",amount=0.006,scale=5,octaves=2,seed=3,subdivs=2)", "stone"); p.box("c", "stone", (12.4, -.2, -1.1), (14.0, -.02, -.16), .012); p.add("t", "union([box(0.92,0.52,0.018) | bevel(all,0.004,1) | move(8,-12.52,-0.012)] + [Bh(7.56+i*0.011,7.565+i*0.011,-12.76,-12.28,-0.005,0.004) for i in range(80)])", "rope")
    # lean-to roofs
    p.add("t", "extrude2d([(15.98+5.5*i/160,3.13+0.016*sin(i*0.98)) for i in range(161)]+[(15.98+5.5*(160-i)/160,3.124+0.016*sin((160-i)*0.98)) for i in range(161)],-12.45,-5.15,plane=\"xz\") | smooth(60)", "iron_rust"); p.add("t", "union([B(16.0,21.4,-12.44,-12.36,2.95,3.12,0.004), B(21.30,21.38,-12.4,-5.2,2.95,3.12,0.004), B(18.62,23.38,-8.08,-8.0,2.38,2.52,0.004), B(18.62,18.70,12.4 - 20.4,12.4,2.38,2.52,0.004), B(23.30,23.38,-8+16,12.4,2.38,2.52,0.004)])".replace("12.4 - 20.4", "8.0").replace("-8+16", "8.0"), "wood_ext")
    p.add("t", "extrude2d([(18.6+4.8*i/140,2.53+0.016*sin(i*0.98)) for i in range(141)]+[(18.6+4.8*(140-i)/140,2.524+0.016*sin((140-i)*0.98)) for i in range(141)],7.95,12.45,plane=\"xz\") | smooth(60)", "iron_rust"); p.box("k", "roof", (15.9, 3.0, 5.2), (21.4, 3.1, 12.4)); p.box("k", "roof", (18.7, 2.45, -12.4), (23.3, 2.5, -8.0))
    # ivy up the front wall and the garage corner
    for k, (x, n, h, sp) in enumerate(((.8, 330, 4.6, 1.3), (15.3, 420, 5.2, 1.6), (10.6, 160, 1.9, .8))):
        at_, rt = [], []
        for _i in range(n): t = rnd.random() ** 1.3; at_.append(f"({x + rnd.gauss(0, sp * (1 - t * .55) * .5):.3f},{-12.2 - rnd.uniform(.0, .07):.3f},{t * h:.3f})"); rt.append(f"({rnd.uniform(35, 80):.0f},{rnd.uniform(-40, 40):.0f},{rnd.uniform(-60, 60):.0f})")
        p.lines.append(f"_iv{k} = extrude2d([(0,-0.045),(0.022,-0.052),(0.055,-0.018),(0.030,0.002),(0.034,0.030),(0.0,0.062),(-0.034,0.030),(-0.030,0.002),(-0.055,-0.018),(-0.022,-0.052)],-0.0008,0.0008) | mat(\"foliage\")"); p.lines.append(f"t_{p.n} = inst(_iv{k}, at=[{','.join(at_)}], rot=[{','.join(rt)}], name=\"t_{p.n}_\")"); p.n += 1
        p.add("t", "union([" + ",".join("tube([" + ",".join(f"({x + (j - 2) * .12 * sp + math.sin(q * 1.7 + j) * .08 * sp + (j - 2) * .11 * q * sp * .3:.3f},{-12.215},{q * h / 7:.3f})" for q in range(7)) + f"],r={.014 - j * .001:.4f},segs=6)" for j in range(5)) + "])", "bark")
    return p

def grounds(_):
    p = Part("grounds"); gy = -.05; k = [0]
    def patch(x0, z0, x1, z1, step, amp):
        nx, nz = max(2, round((x1 - x0) / step)), max(2, round((z1 - z0) / step))
        for i in range(0, nx, 24):
            for j in range(0, nz, 24):
                a, b, c, d = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * min(i + 24, nx) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * min(j + 24, nz) / nz; m, n = min(24, nx - i), min(24, nz - j)
                p.add("t", f"sheet([[({a:.3f}+{b - a:.3f}*i/{m},-({c:.3f}+{d - c:.3f}*j/{n}),{gy}+{amp}*(noise(({a:.3f}+{b - a:.3f}*i/{m})*0.8,({c:.3f}+{d - c:.3f}*j/{n})*0.8,0,2)-0.35)) for j in range({n + 1})] for i in range({m + 1})],t=0.02) | smooth(80)", "ground")
    for q in ((-40, -30, 60, 0), (-40, 0, 0, 12), (16, 0, 60, 5.5), (21, 5.5, 60, 12), (-40, 12, 60, 62)): p.box("k", "ground", (q[0], gy - .1, q[1]), (q[2], gy, q[3]))
    patch(-5, -13.6, 24, -.1, .45, .05); patch(-6, 12.1, 28, 31, .45, .05)
    for q in ((-40, -30, 60, -13.6), (-40, -13.6, -5, 12.1), (24, -13.6, 60, 5.5), (16, -.1, 24, 5.5), (21, 5.5, 60, 12.1), (-40, 12.1, -6, 31), (28, 12.1, 60, 31), (-40, 37, 60, 62), (-5, -.1, 0, 12.1)): patch(*q, 2.6, .05)
    p.add("t", f"sheet([[(8+0.5*sin(j*0.35)*(1-j/40)+(i-6)/6*(1.55+0.18*sin(j*0.9+i)),-(13.9+17.3*j/40),{gy}+0.030+0.012*noise(i*1.3,j*0.9,0,4)-0.030*(1 if abs(abs(i-6)-3)<1 else 0)-0.03*(1 if i==0 or i==12 else 0)) for j in range(41)] for i in range(13)],t=0.03) | smooth(80)", "gravel"); p.add("t", f"sheet([[(9.3+11.2*i/22,-(13.0+4.6*j/10+0.3*sin(i*0.7)),{gy}+0.026+0.012*noise(i*1.1,j*1.3,0,5)-0.03*(1 if j==0 or j==10 else 0)) for j in range(11)] for i in range(23)],t=0.03) | smooth(80)", "gravel")
    p.add("t", f"sheet([[(-40+100*i/50,-(31+6*j/8),{gy}+0.02+0.05*sin(pi*j/8)+0.006*noise(i,j,0,6)) for j in range(9)] for i in range(51)],t=0.03) | smooth(80)", "asphalt"); p.add("t", f"union([box(1.95,0.10,0.004) | move(-39+i*4,-34,{gy}+0.074) for i in range(25)])", "wood_white"); p.add("t", f"union([box(0.96,0.15,0.16) | bevel(all,0.014,1) | rot(0,0,0.8*sin(i*3)) | move(-39.5+i,-30.92,{gy}+0.03) for i in range(100) if i<44 or i>49])", "stone")
    rnd = random.Random(4)
    def gwall(a, b, h, spikes=False):
        x0, z0 = a; x1, z1 = b; al = x1 - x0 > z1 - z0; L = (x1 - x0) if al else (z1 - z0); T_ = (z1 - z0) if al else (x1 - x0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; R_ = "" if al else " | rot(0,0,90)"; p.box("k", "stone_wall", (x0, -.3, z0), (x1, h, z1)); n = max(1, round(L / .52)); m = max(1, round(L / 6))
        for i in range(m): p.add("t", f"box({L / m:.4f},{T_:.3f},{h + .3:.3f}) | deform(\"noise\",amount=0.05,scale=2.2,octaves=3,seed={rnd.randrange(99)},subdivs=4) | smooth(60) | move({-L / 2 + (i + .5) * L / m:.4f},0,{(h - .3) / 2:.3f}){R_} | move({cx:.3f},{-cz:.3f},0)", "stone_wall")
        for i in range(0, n, 60): p.add("t", f"union([box({L / n - .008:.4f},{T_ + .12:.3f},0.10) | bevel(\"on:top\",0.024,2) | rot(0.8*sin(i*5),0.9*sin(i*2.3),1.2*sin(i*3.7)) | move({-L / 2 + L / n / 2:.4f}+i*{L / n:.4f},0,{h + .05:.3f}+0.006*sin(i*7)) for i in range({i},{min(n, i + 60)})]){R_} | move({cx:.3f},{-cz:.3f},0)", "stone")
        if spikes:
            c = int(L / .145)
            for i in range(0, c, 60): p.add("t", f"union([union([box(0.020,0.020,0.94) | move(0,0,0.47), loft([(0.92,rect2d(0.022,0.022)),(0.955,rect2d(0.046,0.026)),(1.06,rect2d(0.004,0.004))])]) | move({-L / 2 + .08:.4f}+i*0.145,0,{h + .08:.3f}) for i in range({i},{min(c, i + 60)})]) | move({cx:.3f},{-cz:.3f},0)", "iron")
            p.add("t", f"union([box({L:.3f},0.030,0.012) | move({cx:.3f},{-cz:.3f},q) for q in [{h + .22:.3f},{h + .86:.3f}]])", "iron")
    for a, b in (((-5, -14), (24, -13.6)), ((-5.4, -14), (-5, .4)), ((24, -14), (24.4, 5.9)), ((-5.4, 0), (-EXT, .4)), ((21.1, 5.5), (24.4, 5.9))): gwall(a, b, 2.5)
    for x0, x1 in ((-14, 5.94), (10.06, 30)): gwall((x0, 27.8), (x1, 28.2), 1.1, True)
    for a, b in (((-14.4, 5), (-14, 28.2)), ((30, 5), (30.4, 28.2)), ((-14, 4.8), (-5, 5.2)), ((24.4, 4.8), (30.4, 5.2))): gwall(a, b, 2.0)
    for x in (6.25, 9.75): p.box("k", "stone_wall", (x - .3, -.3, 27.7), (x + .3, 3.4, 28.3)); p.add("t", f"union([box(0.60,0.60,0.27) | bevel(all,0.018,2) | rot(0,0,0.8*sin(i*4)) | move({x},-28,-0.10+i*0.275) for i in range(11)])", "stone"); p.add("t", f"union([mold(0.6,0.6,[(0,0.0),(0.03,0.05),(0.06,0.08),(0.12,0.08),(0.15,0.03),(0.20,-0.16),(0.24,-0.20)]), lathe([(0,0.22),(0.10,0.22),(0.07,0.28),(0.09,0.33),(0.19,0.44),(0.21,0.55),(0.17,0.68),(0.06,0.76),(0.03,0.82),(0,0.84)],28)]) | move({x},-28,2.80)", "stone")
    return p

def build(a):
    fn, name = a; p = globals()[fn](name); src = LIB + "\n" + "\n".join(p.lines); f = f"{TMP}/{name}"; open(f + ".sculta", "w").write(src); off = LIB.count("\n") + 1
    if os.path.exists(f + ".glb"): os.remove(f + ".glb")
    r = subprocess.run([BIN, "eval", "--scene", "--out", f + ".glb", f + ".sculta"], capture_output=True, text=True); o = r.stdout + r.stderr
    if not os.path.exists(f + ".glb") or "ERR" in o:
        import re
        e = "\n".join(l for l in o.splitlines() if "ERR" in l)[:700]; m = re.search(r"line (\d+)", e); return name, None, None, None, e + ("\n   " + src.split("\n")[int(m[1]) - 1][:400] if m else o[-500:])
    parts = post.read_glb(f + ".glb"); kind = lambda n: n[0]; soup = lambda ks: np.concatenate([v[f_] for n, m, v, N, f_ in parts if n[0] in ks] or [np.zeros((0, 3, 3))]); seen = {}; big = name in ("outside", "grounds"); rays = 12 if "--fast" in sys.argv else 28
    for ks, wuv, node, lim in (("c", True, "walls", .33 if not big else 1.1), ("t", False, "trim", .55 if not big else 1.3), ("g", True, "glass", 50)):
        q = [(node, m, v, N, f_) for n, m, v, N, f_ in parts if n[0] == ks]
        if big and ks == "t": gm = ("ground", "gravel", "asphalt", "stone_wall", "brick_wall", "wood_ext"); w = [x for x in q if x[1] in gm]; q = [x for x in q if x[1] not in gm]; seen[f"{name}_mass"] = post.finish(w, {}, ao="soup", limit=lim, world_uv=True, extra=soup("ct"), rays=rays)[None]
        if name == "outside" and ks == "t":      # slates and ivy, which nobody indoors can see
            high = [("", *x[1:]) for x in q if x[1] in ("roof", "foliage")]; q = [x for x in q if x[1] not in ("roof", "foliage")]; seen["outside_high"] = post.finish(high, {}, ao="soup", limit=99, extra=soup("ct"), rays=12, seed=name)[None]
        if q: seen[f"{name}_{node}"] = post.finish([("", *x[1:]) for x in q], {}, ao="none" if ks == "g" else "soup", limit=lim, world_uv=wuv, extra=soup("ct"), rays=rays, seed=name)[None]
    hard = [(v, f_) for n, m, v, N, f_ in parts if n[0] in "ck"]; return name, seen, (np.concatenate([v[f_] for v, f_ in hard]).reshape(-1, 3) if hard else None), p.occ, ""

ALL = [("room", r) for r in ROOMS] + [(x, x) for x in ("stairs", "attic", "outside", "grounds")]
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a[0] != "-"]; bad = 0
    with cf.ProcessPoolExecutor(os.cpu_count()) as ex:
        for name, seen, hard, occ, err in ex.map(build, sorted([a for a in ALL if not want or a[1] in want], key=lambda a: a[1] not in ("outside", "grounds", "parlour", "hall"))):
            if seen is None: print("FAILED", name, err); bad += 1; continue
            pickle.dump((seen, hard, occ), open(f"{TMP}/{name}.pkl", "wb")); print(f"{name:12s}{sum(len(q[5]) for m in seen.values() for q in m):8d} triangles", " ".join(sorted({q[0] for m in seen.values() for q in m})))
    if bad: sys.exit(1)
    got = {n: pickle.load(open(f"{TMP}/{n}.pkl", "rb")) for _, n in ALL if os.path.exists(f"{TMP}/{n}.pkl")}
    for n, (m, _, _) in got.items():
        if not want or n in want: post.write_glb(f"{OUT}/{n}.glb", n, m, {k: (None, (0, 0, 0)) for k in m})
    json.dump({n: np.round(h, 4).reshape(-1).tolist() for n, (_, h, _) in got.items() if h is not None}, open(f"{OUT}/collision.json", "w")); json.dump([q for _, _, o in got.values() for q in o], open(f"{OUT}/occluders.json", "w")); print("house:", len(got), "parts", sum(len(q[5]) for s_, _, _ in got.values() for m in s_.values() for q in m), "triangles")
