"""Bare trees, thorn bushes, grass and fallen leaves, grown at random and shaped by Sculta: python3 nature.py"""
import concurrent.futures as cf, math, os, random, subprocess, tempfile
import numpy as np
import post
from build import BIN, OUT
V = lambda *a: np.array(a, float); nrm = lambda v: v / np.linalg.norm(v)

def tree(seed, h):
    r = random.Random(seed); L = []
    def limb(q, d, l, rad, depth):
        n = 7 if depth == 0 else 5 if depth == 1 else 4 if depth == 2 else 3; pts, sc = [q], [1.0]; end = .42 if depth == 0 else .25
        for k in range(1, n + 1):
            wob = .13 + .05 * depth; d = nrm(d + V(r.uniform(-wob, wob), r.uniform(-wob, wob), r.uniform(-.04, .13 if depth < 2 else .05))); q = q + d * l / n; pts.append(q); s = 1 - (1 - end) * k / n; sc.append(s)
            if depth < 4 and k >= (3 if depth == 0 else 1):
                for _ in range(r.choice((1, 2)) if depth < 3 else r.choice((0, 1))):
                    a = r.uniform(0, math.tau); side = nrm(np.cross(d, V(math.cos(a), math.sin(a), .3))); limb(q, nrm(d * .55 + side * .85 + V(0, 0, .12)), l * r.uniform(.42, .66), rad * s * r.uniform(.45, .68), depth + 1)
        if depth == 0: sc[0] = 1.55; sc[1] = 1.02; [limb(pts[-1], nrm(d + V(math.cos(a), math.sin(a), .4) * .7), l * .5, rad * end * .85, 1) for a in (seed, seed + 2.1, seed + 4.2)]
        if rad > .0022: L.append((f"sweep(circle2d({rad:.4f},segs={(12, 7, 5, 4, 3)[depth]}),[{','.join('(%.3f,%.3f,%.3f)' % tuple(p) for p in pts)}],scales=[{','.join('%.3f' % s for s in sc)}])", "bark"))
    limb(V(0, 0, -.25), V(r.uniform(-.06, .06), r.uniform(-.06, .06), 1), h * .62, h * .031, 0); return L
def bush(seed):
    r = random.Random(seed); L = []
    for i in range(46):
        a = r.uniform(0, math.tau); q = V(math.cos(a) * .12, math.sin(a) * .12, -.05); d = nrm(V(math.cos(a) * r.uniform(.2, .9), math.sin(a) * r.uniform(.2, .9), 1)); pts = [q]
        for k in range(5): d = nrm(d + V(r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(-.25, .1))); q = q + d * r.uniform(.12, .22); pts.append(q)
        L.append((f"sweep(circle2d({r.uniform(.004, .009):.4f},segs=4),[{','.join('(%.3f,%.3f,%.3f)' % tuple(p) for p in pts)}],scales=[1,0.9,0.75,0.6,0.45,0.25])", "bark"))
        for k in range(1, 6):
            for _ in range(3): p = pts[k]; e = p + V(r.uniform(-.11, .11), r.uniform(-.11, .11), r.uniform(-.02, .12)); L.append((f"extrude2d([(0,-0.018),(0.013,0),(0,0.026),(-0.013,0)],-0.0007,0.0007) | rot({r.uniform(0, 90):.0f},{r.uniform(-60, 60):.0f},{r.uniform(0, 360):.0f}) | move({e[0]:.3f},{e[1]:.3f},{e[2]:.3f})", "foliage" if seed % 2 else "leaves_dead"))
    return L
def grass(seed, n, h, sp, m):
    r = random.Random(seed); L = []
    for i in range(n):
        a = r.uniform(0, math.tau); q = V(math.cos(a), math.sin(a), 0) * r.random() ** .7 * sp; H = h * r.uniform(.45, 1); o = nrm(V(math.cos(a) + r.uniform(-.6, .6), math.sin(a) + r.uniform(-.6, .6), 0)) * H * r.uniform(.15, .75)
        L.append((f"sweep(ellipse2d({r.uniform(.0022, .0038):.4f},0.0007,segs=4),[{','.join('(%.4f,%.4f,%.4f)' % tuple(q + o * t * t + V(0, 0, H * (t - .28 * t * t * t))) for t in (0, .4, .75, 1))}],scales=[1,0.9,0.6,0.12])", m))
    return L
def litter(seed):
    r = random.Random(seed); return [(f"sheet([[({.030 * w:.4f}*(j-1)*sin(pi*(i+0.4)/4.6),{.062 * w:.4f}*(i/4-0.5),0.006+{r.uniform(.003, .014):.4f}*(j-1)*(j-1)+{r.uniform(-.008, .010):.4f}*(i/4-0.5)*(i-2)) for j in range(3)] for i in range(5)],t=0.0008) | rot({r.uniform(-14, 14):.0f},{r.uniform(-14, 14):.0f},{r.uniform(0, 360):.0f}) | move({r.uniform(-.5, .5):.3f},{r.uniform(-.5, .5):.3f},0)", "leaves_dead") for _ in range(22) for w in (r.uniform(.6, 1.3),)]
ALL = {"tree_1": (tree, 3, 6.4), "tree_2": (tree, 11, 7.6), "tree_3": (tree, 27, 5.2), "tree_4": (tree, 45, 8.8), "bush_1": (bush, 1), "bush_2": (bush, 2), "grass_1": (grass, 1, 26, .30, .12, "grass_dead"), "grass_2": (grass, 2, 20, .17, .10, "foliage"), "grass_3": (grass, 3, 30, .48, .14, "grass_dead"), "litter_1": (litter, 1), "litter_2": (litter, 2)}
def build(name):
    fn, *a = ALL[name]; L = fn(*a); parts = []; lib = "" 
    with tempfile.TemporaryDirectory() as t:
        for c in range(0, len(L), 3500):
            f = f"{t}/{c}"; open(f + ".sculta", "w").write("\n".join(f"p_{i} = {e} | smooth(80) | mat(\"{m}\")" for i, (e, m) in enumerate(L[c:c + 3500]))); r = subprocess.run([BIN, "eval", "--scene", "--out", f + ".glb", f + ".sculta"], capture_output=True, text=True); o = r.stdout + r.stderr
            if "ERR" in o or not os.path.exists(f + ".glb"): return name, "FAILED " + "\n".join(x for x in o.splitlines() if "ERR" in x)[:500]
            parts += [("", *p[1:]) for p in post.read_glb(f + ".glb")]
    m = post.finish(parts, {}, ao="ground", limit=60, rays=16); post.write_glb(f"{OUT}/{name}.glb", name, m, {}); return name, f"{sum(len(q[5]) for q in m[None])} triangles from {len(L)} pieces"
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(os.cpu_count()) as x: [print(*r) for r in x.map(build, ALL)]
