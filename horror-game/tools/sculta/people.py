"""Builds the game's people, and the dummy and bust that share their head, out of Sculta shapes:
python3 people.py [pell] [ines] [mannequin] [marble_bust]
Sculta makes every shape. This file writes the Sculta scripts, presses fine wrinkles into the skin, then
adds the skeleton, the skin weights and the animations, and saves one GLB each."""
import json, math, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
import post
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = os.environ.get("SCULTA", "/home/user/suyashgujar/sculta/target/release/sculta"); TMP = os.environ.get("TMPDIR", "/tmp") + "/sculta_people"; os.makedirs(TMP, exist_ok=True); OUT = f"{HERE}/../../assets/models"
S2G = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1); G2S = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def sculta(name, text):
    p = f"{TMP}/{name}"; open(p + ".sculta", "w").write(open(f"{HERE}/lib.sculta").read() + open(f"{HERE}/head.sculta").read() + text)
    if os.path.exists(p + ".glb"): os.remove(p + ".glb")
    r = subprocess.run([BIN, "eval", "--scene", "--out", p + ".glb", p + ".sculta"], capture_output=True, text=True); o = r.stdout + r.stderr
    if not os.path.exists(p + ".glb") or "ERR" in o: raise SystemExit(name + ": " + "\n".join(l for l in o.splitlines() if "ERR" in l)[:900])
    return [(n, m, G2S(v), G2S(N), f) for n, m, v, N, f in post.read_glb(p + ".glb")]

# ---------------------------------------------------------------- the head: eyes at the origin, face towards -Y
def head_script(k):
    j, br, nose, lip = k["jaw"], k["brow"], k["nose"], k["lip"]
    s = f'''
a = E(0.0735,0.090,0.077,0,0.076,0.038)
a = a | smooth_add(E(0.054,0.066,0.076,0,0.046,-0.030), 0.03, voxel_size=_v)
a = a | smooth_add(E({.036 * j:.4f},0.042,0.024,0,{.012 + (1 - j) * .02:.4f},{-.085 + (1 - j) * .03:.4f}), 0.024, voxel_size=_v)
a = a | smooth_add(E2(0.011,0.030,0.024,{.046 * j:.4f},0.050,-0.062), 0.024, voxel_size=_v)
a = a | smooth_add(sweep(ellipse2d({k["neck"]},{k["neck"] + .001},segs=28),[(0,0.080,-0.05),(0,0.078,-0.12),(0,0.066,-0.225)],scales=[0.9,1,1.12]), 0.018, voxel_size=_v)
a = a | smooth_add(union([E({.018 * j:.4f},0.013,0.013,0,{-.019 + (1 - j) * .03:.4f},{-.102 + (1 - j) * .05:.4f}), E2(0.023,{.011 * br:.4f},{.0085 * br:.4f},0.025,-0.011,0.0195)]), 0.012, voxel_size=_v)
a = a | smooth_add(E2(0.016,{.016 if k['gaunt'] else .019},{.011 if k['gaunt'] else .017},0.046,0.004,{-.022 if k['gaunt'] else -.030}), 0.014, voxel_size=_v)
a = a | smooth_cut(union([E2(0.0165,0.013,0.0135,0.031,-0.0215,-0.001)]), 0.014, voxel_size=_v)
'''
    if k["gaunt"]: s += f'a = a | smooth_cut(union([E2(0.014,{.013 * k["gaunt"]:.4f},0.024,0.055,-0.004,-0.056), E2(0.012,0.022,0.030,0.079,0.026,0.026)]), 0.014, voxel_size=_v)\n'
    s += f'''
a = a | smooth_add(union([sweep(ellipse2d({.0085 * nose:.4f},0.0085,segs=14),[(0,-0.010,0.020),(0,-0.0225,0.004),(0,{-.018 - .018 * nose:.4f},-0.016),(0,{-.018 - .025 * nose:.4f},-0.030)],scales=[1.1,0.75,0.95,0.9]), E({.0105 * nose:.4f},0.0100,{.0085 * nose:.4f},0,{-.018 - .0255 * nose:.4f},-0.0325)]), 0.008, voxel_size=_w)
a = a | smooth_add(union([E2(0.0066,0.0100,0.0070,{.0118 * nose:.4f},-0.0285,-0.0350), E(0.029,0.014,0.021,0,{-.010 + (1 - j) * .02:.4f},-0.064)]), 0.006, voxel_size=_w)
a = a | mat("{k["skin"]}")
_e1 = sweep(ellipse2d(0.0034,0.0044,segs=12),bezier([(0.0705,0.064,-0.006),(0.079,0.056,0.032),(0.093,0.106,0.038),(0.083,0.096,0.000),(0.0785,0.087,-0.022),(0.075,0.073,-0.036),(0.069,0.063,-0.027)],26))
_e2 = union([_e1, E(0.0036,0.0165,0.0255,0.0745,0.080,-0.002), E(0.0048,0.0070,0.0090,0.074,0.070,-0.0275), E(0.0050,0.004,0.0070,0.0735,0.0625,-0.012), sweep(ellipse2d(0.0024,0.0034,segs=10),bezier([(0.078,0.071,0.017),(0.0825,0.088,0.022),(0.082,0.091,-0.004),(0.0775,0.076,-0.018)],14))])
ear = union([_e2, _e2 | scale(-1,1,1)]) | smooth(70) | mat("{k["skin"]}")
'''
    if k["eyes"]: s += f'''
lid = union([sphere(0.0139,segs=48,rings=36) | cut(E(0.0136,0.02,{k["open"]},0.0,-0.0125,{k["look"]})) | cut(sphere(0.0121,segs=28,rings=20)) | rot(0,sd*{k["droop"]},0) | move(sd*0.031,-0.0065,0.0005) for sd in [-1,1]]) | smooth(50) | mat("{k["skin"]}")
eye = union([sphere(0.0121,segs=28,rings=20,at=(sd*0.031,-0.0065,0.0005)) for sd in [-1,1]]) | smooth(80) | mat("eye_white")
iris = union([sphere(0.01235,segs=32,rings=24) | intersect(cyl(0.0057,0.02,segs=28,axis="y",at=(0,-0.02,0))) | move(sd*0.031,-0.0065,0.0005) for sd in [-1,1]]) | smooth(80) | mat("{k["iris"]}")
pupil = union([sphere(0.0125,segs=32,rings=24) | intersect(cyl(0.0023,0.02,segs=16,axis="y",at=(0,-0.02,0))) | move(sd*0.031,-0.0065,0.0005) for sd in [-1,1]]) | smooth(80) | mat("eye_dark")
'''
    return s

# strokes pressed into (or raised out of) the skin: points as (x, z) seen from the front, width, height; both sides unless they cross the middle
OLD = [([(.0165, -.031), (.0245, -.041), (.0300, -.054), (.0315, -.072), (.029, -.082)], .0030, -.0021), ([(.0165, -.0120), (.024, -.0185), (.036, -.0195), (.0455, -.0120)], .0020, -.0012), ([(.0175, -.0155), (.024, -.0235), (.034, -.0255), (.042, -.0205)], .0017, -.0008), ([(.018, -.0135), (.026, -.0185), (.035, -.0195), (.042, -.0145)], .0045, .0011),
       ([(.047, .0035), (.053, .0075), (.060, .0100)], .0013, -.0009), ([(.047, -.001), (.054, -.0015), (.062, -.0005)], .0013, -.0009), ([(.046, -.0045), (.053, -.0085), (.060, -.0115)], .0013, -.0008), ([(.0052, .008), (.0068, .018), (.0062, .030)], .0016, -.0012), ([(.0265, -.078), (.0275, -.088), (.023, -.098)], .0018, -.0011), ([(.0165, .0095), (.024, .0140), (.036, .0135), (.044, .0070)], .0018, -.0012),
       ([(.040, -.045), (.044, -.06), (.043, -.075)], .0022, -.0007), ([(.048, -.040), (.052, -.055), (.050, -.07)], .0020, -.0006), ([(.012, -.120), (.016, -.145), (.014, -.170)], .0040, .0016), ([(.004, -.125), (.008, -.15), (.007, -.175)], .0022, -.0010),
       ([(0, .040), (.022, .042), (.040, .037)], .0019, -.0011), ([(0, .049), (.026, .052), (.046, .046)], .0019, -.0010), ([(0, .059), (.024, .061), (.044, .056)], .0018, -.0007), ([(0, -.1105), (.014, -.108), (.026, -.098)], .0022, -.0008), ([(0, -.0865), (.008, -.0865), (.014, -.0890)], .0022, -.0011)]
def mouth(w, up, lo): return [([(0, -.0660), (.010, -.0657), (w, -.0672)], .0013, -.0024), ([(0, -.0618), (.006, -.0610), (.014, -.0632), (w - .002, -.0665)], .0026, up), ([(0, -.0715), (.010, -.0712), (w - .003, -.0682)], .0032, lo), ([(0, -.052), (0, -.042)], .0022, -.0010), ([(.0035, -.055), (.0032, -.043)], .0014, .0006), ([(.0062, -.0415), (.0072, -.0400)], .0022, -.0032), ([(.0190, -.0290), (.0165, -.0400)], .0014, -.0012)]
YOUNG = [([(.0165, .0085), (.024, .0125), (.036, .0120), (.044, .0055)], .0014, -.0009), ([(.018, -.0140), (.028, -.0175), (.038, -.0150)], .0022, -.0006), ([(.0165, -.032), (.022, -.040), (.026, -.048)], .0030, -.0007), ([(0, -.0865), (.008, -.0865), (.014, -.0885)], .0028, -.0008)]

def relax(v, f, rounds, a=.5, b=-.52):
    w = post.weld(v); n = w.max() + 1; c = np.zeros((n, 3)); np.add.at(c, w, v); c /= np.bincount(w)[:, None]; fw = w[f]; i = np.concatenate([fw[:, 0], fw[:, 1], fw[:, 2]] * 2); j = np.concatenate([fw[:, 1], fw[:, 2], fw[:, 0], fw[:, 2], fw[:, 0], fw[:, 1]])
    M = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); M.data[:] = 1; d = np.asarray(M.sum(1)).clip(1)
    for r in range(rounds): c = c + (a if r % 2 == 0 else b) * (M @ c / d - c)
    return c[w]
def normals(v, f):
    w = post.weld(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros((w.max() + 1, 3)); [np.add.at(n, w[f[:, k]], fn) for k in range(3)]; n = n[w]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def smooth_curve(p, n=24):
    p = np.array(p, float); t = np.linspace(0, len(p) - 1, n); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); o = []
    for x in t: i = min(int(x), len(p) - 2); u = x - i; a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
def engrave(v, f, strokes, amount=1.0, fine=.0021, smooth=14):
    v = relax(v, f, smooth); N = normals(v, f); face = lambda m: np.where((m[..., 1] < .040) & (m[..., 2] > -.12) & (m[..., 2] < .075) & (np.abs(m[..., 0]) < .066), fine, .02)
    v, N, f = post.subdivide(v, N, f, face, 4); v = relax(v, f, 4); N = normals(v, f); d = np.zeros(len(v)); front = np.clip((-N[:, 1] + .25) / .4, 0, 1) * (v[:, 1] < .06)
    for pts, r, h in strokes:
        c = smooth_curve(pts); both = [c] if max(abs(c[:, 0])) < 1e-6 else [c, c * [-1, 1]]; q = np.concatenate(both); seg = np.concatenate([np.linspace(q[i], q[i + 1], 4) for i in range(len(q) - 1) if i != len(c) - 1]); t = cKDTree(seg).query(v[:, [0, 2]])[0]
        d += h * amount * np.exp(-(t / r) ** 2)
    rng = np.random.default_rng(3); d += .00016 * np.sin(v @ rng.normal(size=3) * 900) * np.sin(v @ rng.normal(size=3) * 700); v = v + N * (d * front)[:, None]; return v, normals(v, f), f

def strands(v, N, f, where, n, step, length, segs, r, rng, tip=.25, turn=.7, sides=4):
    """Hair as thin Sculta sweeps that follow the head. Returns script text for a list of them."""
    tri = v[f]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); ok = where(tri.mean(1)); p = ar * ok; pick = rng.choice(len(f), n, p=p / p.sum()); tree = cKDTree(v); out = []
    for t in pick:
        a, b = sorted(rng.random(2)); q = tri[t][0] * a + tri[t][1] * (b - a) + tri[t][2] * (1 - b); L = length(rng, q); pts = [q - N[f[t][0]] * .001]; side = rng.normal(size=3) * .12; was = None
        for k in range(segs): i = tree.query(q)[1]; d = step(q, v[i], N[i], k / segs, side); d = d / np.linalg.norm(d); d = d if was is None else (was + d * turn if was @ d > -.2 else was); was = d / np.linalg.norm(d); q = q + was * L / segs; pts.append(q)
        out.append(f"sweep(regpoly2d({sides},{r * rng.uniform(.75, 1.2):.5f}),[{','.join('(%.4f,%.4f,%.4f)' % tuple(x) for x in pts)}],scales=[1,1,{tip}])")
    return out
def hair_script(name, items, mat): return "".join(f"{name}_{i} = {t} | smooth(80) | mat(\"{mat}\")\n" for i, t in enumerate(items))
def gather(parts):
    """One mesh per kind of hair instead of one per strand."""
    g = {}
    for n, m, v, N, f in parts: g.setdefault((n.split("_")[0], m), []).append((v, N, f))
    return [(n, m, np.concatenate([a[0] for a in L]), np.concatenate([a[1] for a in L]), np.concatenate([a[2] + o for a, o in zip(L, np.cumsum([0] + [len(a[0]) for a in L]))])) for (n, m), L in g.items()]

# ---------------------------------------------------------------- bodies
HAND = '''
_hd = E(0.0135,0.036,0.044,0,0,-0.050) | smooth_add(union([sweep(ellipse2d(0.0205,0.0255,segs=18),[(0,0,0.03),(0,0,-0.005),(0,0,-0.03)],scales=[1.0,0.92,0.9]), E(0.017,0.016,0.028,0.004,-0.024,-0.034)]), 0.012, voxel_size=0.0025)
_fg = [(-0.0285,0.074,0.0084),(-0.0095,0.084,0.0088),(0.0095,0.078,0.0084),(0.0275,0.061,0.0074)]
_hf = _hd | smooth_add(union([union([sweep(circle2d(q[2],segs=12),[(0.002,q[0]*0.9,-0.070),(0.002,q[0],-0.088),(-0.003,q[0]*1.04,-0.088-q[1]*0.42),(-0.012,q[0]*1.05,-0.088-q[1]*0.74),(-0.024,q[0]*1.05,-0.088-q[1]*0.98)],scales=[1.0,1.1,0.94,0.90,0.62]), sphere(q[2]*1.16,segs=12,rings=8,at=(0.003,q[0],-0.089)), sphere(q[2]*1.07,segs=12,rings=8,at=(-0.0025,q[0]*1.04,-0.088-q[1]*0.42))]) for q in _fg] + [sweep(circle2d(0.0098,segs=12),[(0.0,-0.020,-0.022),(-0.004,-0.044,-0.046),(-0.009,-0.060,-0.070),(-0.014,-0.066,-0.094)],scales=[1.2,1.05,0.95,0.66]), sphere(0.0106,segs=12,rings=8,at=(-0.009,-0.0595,-0.069))]), 0.0045, voxel_size=0.0018)
_nl = union([sphere(1,segs=10,rings=8) | scale(0.0026,0.0052,0.0072) | rot(0,48,0) | move(-0.0165+0.0072,q[0]*1.05,-0.088-q[1]*0.93) for q in _fg] + [sphere(1,segs=10,rings=8) | scale(0.0052,0.0026,0.0075) | rot(-10,0,0) | move(-0.012,-0.0735,-0.087)])
'''
def hands(skin): return HAND + f'''
hand_L = _hf | rot(0,-22.6,0) | move(0.392,0.005,0.905) | smooth(80) | mat("{skin}")
hand_R = _hf | scale(-1,1,1) | rot(0,22.6,0) | move(-0.392,0.005,0.905) | smooth(80) | mat("{skin}")
'''
def ring(z, a, b, x, c=None):
    if c is None: x, c = 0, x
    return f"({z},[({x}+{a}*cos(t*pi/26),{c}+{b}*sin(t*pi/26)) for t in range(52)])"
def loft(rows): return "loft([" + ",".join(ring(*r) for r in rows) + "])"
def legs(mat, rows, pelvis, seed): return f'''
_leg = {loft(rows)} | deform("noise",amount=0.016,scale=9,octaves=3,seed={seed},subdivs=2)
_pel = {loft(pelvis)} | deform("noise",amount=0.008,scale=9,octaves=2,seed={seed + 1},subdivs=1)
legs_a = union([_pel, _leg, _leg | scale(-1,1,1)]) | smooth(70) | mat("{mat}")
'''
SHOES = '''
def _ft(z,a,b,c) = (z,[(a*cos(t*pi/20)*(1+0.10*sin(t*pi/20)*-1),c+b*sin(t*pi/20)) for t in range(40)])
_sh = loft([_ft(0.016,0.0440,0.140,-0.060),_ft(0.030,0.0470,0.143,-0.060),_ft(0.048,0.0455,0.136,-0.055),_ft(0.064,0.0420,0.112,-0.034),_ft(0.080,0.0400,0.082,-0.006),_ft(0.098,0.0390,0.060,0.014),_ft(0.122,0.0395,0.052,0.022)]) | smooth(60)
_so = loft([_ft(0.0,0.0465,0.146,-0.061),_ft(0.012,0.0475,0.147,-0.061),_ft(0.018,0.0465,0.145,-0.061)])
_hl = B(-0.036,0.036,0.020,0.082,0.0,0.020,0.004)
_lc = union([tube(bezier([(-0.018,-0.075+i*0.021,0.069+i*0.0062),(-0.008,-0.080+i*0.021,0.081+i*0.0062),(0.008,-0.080+i*0.021,0.081+i*0.0062),(0.018,-0.075+i*0.021,0.069+i*0.0062)],8),r=0.0021,segs=6) for i in range(4)] + [torus(0.0125,0.0019,segs=14,rings=6) | scale(1.5,0.7,1) | rot(35,0,sd*24) | move(sd*0.014,-0.005,0.098) for sd in [-1,1]])
'''
def shoes(x, y, upper, sole, lace): return SHOES + "".join(f'''
shoe_{S}u = _sh | rot(0,0,{s * 6}) | move({s * x},{y},0) | mat("{upper}")
shoe_{S}s = union([_so,_hl]) | rot(0,0,{s * 6}) | move({s * x},{y},0) | mat("{sole}")
shoe_{S}l = _lc | rot(0,0,{s * 6}) | move({s * x},{y},0) | smooth(60) | mat("{lace}")
''' for s, S in ((1, "L"), (-1, "R")))
def sleeve(r, mat, seed, top=1.0, cuff=.6): return f'''
_sl = sweep(circle2d({r},segs=26),[(0.062,0.030,1.372),(0.120,0.026,1.388),(0.163,0.023,1.366),(0.195,0.022,1.312),(0.246,0.024,1.232),(0.286,0.024,1.150),(0.320,0.017,1.070),(0.352,0.011,0.995),(0.382,0.006,0.928)],scales=[{.45 * top:.3f},{.80 * top:.3f},{.99 * top:.3f},1.0,0.92,0.90,0.86,0.80,{cuff}]) | deform("noise",amount=0.017,scale=17,octaves=3,seed={seed},subdivs=2)
_cf = sweep(circle2d({r * cuff + .002:.4f},segs=26),[(0.370,0.008,0.957),(0.374,0.0075,0.948),(0.392,0.004,0.905),(0.394,0.004,0.900)],scales=[0.96,1.05,1.0,0.94])
sleeve_L = union([_sl,_cf]) | smooth(65) | mat("{mat}")
sleeve_R = union([_sl | scale(-1,1,1),_cf | scale(-1,1,1)]) | smooth(65) | mat("{mat}")
'''
PELL = dict(name="pell", eye=1.60, neckz=1.44, jaw=1.0, brow=1.0, nose=1.0, neck=.047, gaunt=1.0, lip=0, eyes=True, open=.0036, look=-.0012, droop=7, skin="skin", iris="eye_iris", strokes=OLD + mouth(.0245, .0012, .0014), body='''
_C = [(0.835,0.196,0.146,0.018,0.10),(0.850,0.192,0.143,0.018,0.075),(0.865,0.189,0.141,0.018,0.05),(0.92,0.187,0.139,0.018,0.015),(0.99,0.182,0.135,0.017,0.012),(1.06,0.176,0.131,0.015,0.012),(1.12,0.174,0.131,0.015,0.03),(1.17,0.176,0.131,0.016,0.075),(1.23,0.180,0.131,0.019,0.135),(1.29,0.184,0.128,0.023,0.205),(1.34,0.183,0.121,0.028,0.275),(1.38,0.172,0.110,0.033,0.345),(1.41,0.147,0.096,0.037,0.42),(1.435,0.113,0.081,0.040,0.52),(1.455,0.088,0.072,0.042,0.62)]
card = sheet([[(q[1]*cos(-pi/2+q[4]+(2*pi-2*q[4])*i/64)*(1+0.010*sin(i*1.3+q[0]*21)+0.006*sin(i*2.9-q[0]*33)), q[3]+q[2]*sin(-pi/2+q[4]+(2*pi-2*q[4])*i/64)*(1+0.014*sin(i*1.1+q[0]*17)), q[0]+0.004*sin(i*0.7)*(1 if q[0]<0.9 else 0)) for i in range(65)] for q in _C], t=0.007) | smooth(75) | mat("wool_brown")
band = union([sweep(ellipse2d(0.0145,0.0052,segs=12),[(sd*q[1]*sin(q[4]+0.02),q[3]-q[2]*cos(q[4]+0.02)-0.0045+(-0.003 if sd>0 and q[4]<0.05 else 0),q[0]) for q in _C]) for sd in [-1,1]]) | smooth(65) | mat("wool_brown")
rib = union([sweep(ellipse2d(0.005,0.030,segs=10),[(q[0],q[1],0.858) for q in [(0.193*cos(-pi/2+0.07+(2*pi-0.14)*i/40),0.018+0.144*sin(-pi/2+0.07+(2*pi-0.14)*i/40)) for i in range(41)]])]) | smooth(65) | mat("wool_brown")
btn = union([cyl(0.0095,0.004,segs=18,axis="y") | bevel(all,0.0012,2) | cut(union([cyl(0.0012,0.02,segs=6,axis="y",at=(dx*0.0028,0,dz*0.0028)) for dx in [-1,1] for dz in [-1,1]])) | rot(-3,0,0) | move(0.002,y,z) for (y,z) in [(-0.1290,0.905),(-0.1255,0.985),(-0.1230,1.065),(-0.1240,1.125)]]) | mat("bakelite")
pock = union([sweep(ellipse2d(0.0125,0.0040,segs=10),[(sd*0.155,-0.066,0.985),(sd*0.125,-0.093,0.985),(sd*0.085,-0.1145,0.985)]) for sd in [-1,1]]) | smooth(60) | mat("wool_brown")
shirt = ''' + loft([(.94, .168, .121, .017), (1.06, .164, .118, .015), (1.17, .165, .118, .016), (1.29, .172, .114, .023), (1.36, .165, .102, .030), (1.41, .135, .084, .038), (1.44, .092, .068, .043), (1.462, .066, .060, .046), (1.475, .0585, .0565, .046)]) + ''' | deform("noise",amount=0.008,scale=16,octaves=3,seed=8,subdivs=2) | smooth(65) | mat("cotton_white")
collar = union([sheet([[(sd*(0.0605+q[0])*sin(0.14+q[2]+i*0.30), 0.046-(0.0585+q[0])*cos(0.14+q[2]+i*0.30)-q[3]*max(0,1-i/3), q[1]-(0.030*max(0,1-i/2.5) if q[4] else 0)+0.012*min(i,6)/6) for i in range(11)] for q in [(0,1.462,0,0,0),(0.001,1.487,0.0,0,0),(0.004,1.492,0.0,0.002,0),(0.009,1.482,0.02,0.007,0),(0.015,1.458,0.06,0.010,1)]], t=0.0028) for sd in [-1,1]]) | smooth(70) | mat("cotton_white")
knot = loft([(0,rect2d(0.018,0.014,r=0.004)),(0.012,rect2d(0.025,0.018,r=0.006)),(0.026,rect2d(0.032,0.019,r=0.006)),(0.031,rect2d(0.029,0.014,r=0.005))]) | rot(-10,0,0) | move(0,-0.019,1.447) | smooth(60) | mat("silk_red")
tie = sheet([[(q[1]*(i-3)/3, q[2]-0.0022*(1-((i-3)/3)*((i-3)/3))-0.0016*sin(i*1.7+q[0]*40), q[0]-(0.018*(1-abs(i-3)/3) if q[0]<1.05 else 0)) for i in range(7)] for q in [(1.452,0.0100,-0.024),(1.43,0.0120,-0.037),(1.40,0.0145,-0.053),(1.36,0.0175,-0.0755),(1.31,0.0205,-0.0915),(1.25,0.0235,-0.1025),(1.18,0.0265,-0.1075),(1.11,0.0290,-0.1085),(1.04,0.0300,-0.1080)]], t=0.0035) | smooth(70) | mat("silk_red")
chain = union([torus(0.0032,0.0008,segs=8,rings=5) | rot(90 if i%2 else 0,0,0) | move(0.018+i*0.0046,-0.127-0.0030*sin(pi*i/17)+0.0009*i,1.062-0.034*sin(pi*i/17)) for i in range(18)]) | mat("brass_old")
''' + sleeve(.060, "wool_brown", 5) + '''
cuffs_L = sweep(circle2d(0.0305,segs=24),[(0.376,0.007,0.940),(0.398,0.003,0.890),(0.3995,0.003,0.886)],scales=[0.95,1,0.9]) | smooth(60) | mat("cotton_white")
cuffs_R = sweep(circle2d(0.0305,segs=24),[(-0.376,0.007,0.940),(-0.398,0.003,0.890),(-0.3995,0.003,0.886)],scales=[0.95,1,0.9]) | smooth(60) | mat("cotton_white")
''' + hands("skin") + legs("wool_grey", [(.052, .058, .076, .105, .012), (.075, .061, .080, .105, .014), (.11, .061, .078, .105, .016), (.20, .061, .074, .105, .014), (.32, .064, .076, .105, .010), (.44, .069, .079, .104, .003), (.50, .072, .082, .103, .0), (.58, .075, .086, .101, .001), (.70, .083, .095, .097, .005), (.80, .090, .105, .092, .012), (.88, .090, .106, .085, .016), (.95, .078, .102, .075, .018)], [(.80, .135, .098, .014), (.84, .168, .106, .016), (.90, .174, .112, .017), (.96, .168, .112, .017), (1.02, .162, .118, .016)], 4) + shoes(.105, -.004, "leather_dark", "rubber", "black"))

INES = dict(name="ines", eye=1.53, neckz=1.38, jaw=.84, brow=.10, nose=.70, neck=.0375, gaunt=0, lip=1, eyes=True, open=.0046, look=-.0003, droop=-4, skin="skin_pale", iris="eye_brown", strokes=YOUNG + mouth(.0220, .0034, .0044), body='''
_C = [(0.805,0.186,0.141,0.022),(0.84,0.192,0.145,0.022),(0.89,0.189,0.141,0.021),(0.96,0.172,0.122,0.018),(1.03,0.160,0.114,0.015),(1.10,0.156,0.114,0.011),(1.17,0.162,0.124,0.004),(1.22,0.165,0.127,0.003),(1.27,0.164,0.118,0.010),(1.315,0.156,0.102,0.022),(1.345,0.133,0.086,0.031),(1.37,0.098,0.070,0.038),(1.390,0.066,0.058,0.043),(1.405,0.056,0.0545,0.045)]
''' + '''jumper = loft([(q[0],[(q[1]*cos(pi*i/26)*(1+0.010*sin(i*1.31+q[0]*21)),q[3]+q[2]*sin(pi*i/26)*(1+0.012*sin(i*1.05+q[0]*17))) for i in range(52)]) for q in _C]) | smooth(75) | mat("knit_moss")
welt = sweep(ellipse2d(0.0065,0.024,segs=10),[(0.188*cos(2*pi*i/48),0.022+0.143*sin(2*pi*i/48),0.812) for i in range(48)],closed=true) | smooth(70) | mat("knit_moss")
neckroll = sweep(ellipse2d(0.0105,0.0165,segs=12),[(0.0545*cos(2*pi*i/36),0.044+0.0525*sin(2*pi*i/36),1.405+0.002*sin(i*1.7)) for i in range(36)],closed=true) | smooth(70) | mat("knit_moss")
''' + sleeve(.054, "knit_moss", 15, top=.93, cuff=.62).replace("1.372", "1.322").replace("1.388", "1.338").replace("1.366", "1.318").replace("1.312", "1.272").replace("1.232", "1.205").replace("1.150", "1.135").replace("0.062,0.030", "0.050,0.030").replace("0.120,0.026", "0.105,0.025").replace("0.163,0.023", "0.148,0.022").replace("0.195,0.022", "0.182,0.022") + hands("skin_pale") + legs("cotton_blue", [(.085, .051, .060, .098, .020), (.11, .052, .061, .098, .020), (.20, .054, .063, .098, .016), (.32, .061, .069, .098, .012), (.44, .064, .070, .097, .003), (.50, .066, .073, .096, .0), (.58, .071, .080, .094, .002), (.70, .082, .093, .090, .007), (.80, .090, .106, .086, .013), (.87, .088, .106, .080, .018), (.93, .076, .100, .070, .020)], [(.78, .130, .098, .014), (.82, .166, .110, .020), (.88, .172, .114, .021), (.94, .165, .114, .019), (1.0, .150, .106, .016)], 24) + shoes(.098, -.004, "wool_grey", "wool_grey", "wool_grey"))
DUMMY = dict(PELL, name="mannequin", jaw=.94, brow=.55, nose=.9, gaunt=.4, neck=.044, eyes=False, skin="plastic_cream", strokes=mouth(.023, .0020, .0022) + [([(.018, .001), (.026, -.0035), (.036, -.0035), (.044, .001)], .0017, -.0013), ([(.018, .011), (.028, .015), (.044, .010)], .0030, .0012)], body='''
_D = [(1.02,0.128,0.094,0.016),(1.05,0.127,0.094,0.016),(1.10,0.134,0.102,0.011),(1.17,0.150,0.117,0.004),(1.22,0.157,0.122,0.003),(1.27,0.156,0.112,0.010),(1.315,0.148,0.096,0.022),(1.345,0.126,0.082,0.031),(1.37,0.094,0.067,0.038),(1.390,0.064,0.056,0.043),(1.402,0.055,0.053,0.045)]
bodice = loft([(q[0],[(q[1]*cos(pi*i/26)*(1+0.006*sin(i*1.31+q[0]*21)),q[3]+q[2]*sin(pi*i/26)*(1+0.008*sin(i*1.05+q[0]*17))) for i in range(52)]) for q in _D]) | smooth(75) | mat("damask_green")
_K = [(0.075,0.330,0.300,0.10),(0.10,0.330,0.300,0.10),(0.30,0.305,0.275,0.088),(0.55,0.265,0.235,0.070),(0.78,0.222,0.188,0.050),(0.92,0.185,0.148,0.032),(1.00,0.148,0.112,0.022),(1.045,0.130,0.097,0.012)]
skirt = loft([(q[0],[((q[1]+q[3]*0.42*sin(t*11*2*pi/132)*(1+0.3*sin(t*0.21)))*cos(2*pi*t/132),0.016+(q[2]+q[3]*0.42*sin(t*11*2*pi/132)*(1+0.3*sin(t*0.21)))*sin(2*pi*t/132)) for t in range(132)]) for q in _K]) | smooth(75) | mat("damask_green")
hem = sheet([[((0.331+0.042*sin(t*11*2*pi/132)*(1+0.3*sin(t*0.21))+0.002)*cos(2*pi*t/132),0.016+(0.301+0.042*sin(t*11*2*pi/132)*(1+0.3*sin(t*0.21))+0.002)*sin(2*pi*t/132),0.030+0.075*i/3+(0.010*abs(sin(t*pi/6)) if i==0 else 0)) for t in range(131)] for i in range(4)], t=0.002) | smooth(75) | mat("lace")
sash = sweep(ellipse2d(0.007,0.026,segs=10),[(0.134*cos(2*pi*i/40),0.016+0.101*sin(2*pi*i/40),1.045) for i in range(40)],closed=true) | smooth(70) | mat("velvet_green")
ruff = sheet([[((0.056+0.050*i/5)*cos(2*pi*t/120),0.044+(0.054+0.040*i/5)*sin(2*pi*t/120),1.412-0.030*(i/5)*(i/5)+0.0065*(i/5)*sin(t*pi/5)) for t in range(119)] for i in range(6)], t=0.0016) | smooth(75) | mat("lace")
buttons = union([sphere(0.0062,segs=12,rings=8,at=(0,y,z)) for (y,z) in [(-0.078,1.345),(-0.102,1.300),(-0.116,1.255),(-0.119,1.21),(-0.114,1.165),(-0.101,1.12)]]) | mat("ivory")
stand = union([turned([(0,0),(0.150,0),(0.152,0.012),(0.120,0.022),(0.030,0.034),(0.018,0.05),(0.018,0.9),(0,0.9)],32), cyl(0.0,0.0) if false else sphere(0.02,segs=8,rings=6,at=(0,0,0.5))]) | move(0,0.016,0) | mat("iron")
seam = union([torus(0.0445,0.0016,segs=32,rings=6) | scale(1,1.05,1) | move(0,0.071,1.428)]) | mat("black")
'''.replace("cyl(0.0,0.0) if false else ", "") + sleeve(.050, "damask_green", 15, top=.93, cuff=.62).replace("1.372", "1.322").replace("1.388", "1.338").replace("1.366", "1.318").replace("1.312", "1.272").replace("1.232", "1.205").replace("1.150", "1.135").replace("0.062,0.030", "0.050,0.030").replace("0.120,0.026", "0.105,0.025").replace("0.163,0.023", "0.148,0.022").replace("0.195,0.022", "0.182,0.022") + hands("plastic_cream"))
DUMMY.update(eye=1.53, neckz=1.38)
BUST = dict(PELL, name="marble_bust", skin="marble", open=.0052)

def build_head(k):
    parts = sculta(k["name"] + "_head", head_script(k)); out = []
    for n, m, v, N, f in parts:
        if n.startswith("a"): v, N, f = engrave(v, f, k["strokes"], smooth=16 if k["gaunt"] else 40); out.insert(0, ("skin", m, v, N, f))
        else: out.append((n, m, v, N, f))
    return out
def at(parts, z, s=1.0): return [(n, m, v * s + [0, 0, z], N, f) for n, m, v, N, f in parts]

def hair(k, H):
    v, N, f = H[0][2:]; rng = np.random.default_rng(4); s = ""
    if k["gaunt"]:
        sc = lambda c: (c[:, 1] > .045) & (c[:, 2] > -.055) & (c[:, 2] < .062 + .035 * (c[:, 1] > .12)) & ((c[:, 1] > .070) | (c[:, 2] > .004)) & ~((np.abs(c[:, 0]) > .066) & (c[:, 1] < .105) & (c[:, 2] < .034))
        def st(q, c, n, t, side): d = np.array([math.copysign(.10, q[0]), .75, -.75]) + side; d -= n * (d @ n); return d / np.linalg.norm(d) + n * (.22 if (q - c) @ n < .003 else -.05)
        s += hair_script("hair", strands(v, N, f, sc, 1500, st, lambda r, q: r.uniform(.018, .040), 4, .00075, rng), "hair_grey")
        top = lambda c: (c[:, 2] > .070) & (c[:, 0] > .030) & (c[:, 1] > .015) & (c[:, 1] < .13)
        def over(q, c, n, t, side): d = np.array([-1, .30, .1]) + side * .5; d -= n * (d @ n); return d / np.linalg.norm(d) - n * (((q - c) @ n) - .0022) * 60
        s += hair_script("comb", strands(v, N, f, top, 170, over, lambda r, q: r.uniform(.07, .12), 9, .0006, rng), "hair_grey"); browr, brown, lift, bl = .00075, 170, .35, (.009, .017)
        stub = lambda c: (c[:, 1] < .05) & (c[:, 2] < -.045) & (c[:, 2] > -.118) & ~((np.abs(c[:, 0]) < .027) & (np.abs(c[:, 2] + .067) < .008))
        s += hair_script("stub", strands(v, N, f, stub, 900, lambda q, c, n, t, side: n + np.array([0, 0, -.7]), lambda r, q: r.uniform(.0025, .0042), 2, .00028, rng), "hair_grey")
    else:
        sc = lambda c: (c[:, 2] > np.where(c[:, 1] < .03, .066, np.where(c[:, 1] < .062, .030, -.050)))
        def st(q, c, n, t, side):
            h = (q - c) @ n; low = np.clip((.050 - q[2]) / .07, 0, 1); d = np.array([.75 * np.sign(q[0] or 1) * (1 - low), .16 * (1 - low) * (q[1] < .12), -.42 - 1.1 * low]) + side * .26
            if q[2] > -.125 and q[2] > -.10 - (q[1] - .06) * .4: d /= np.linalg.norm(d); d -= n * (d @ n); return d / np.linalg.norm(d) + n * np.clip((.0055 + side[0] * .030 - h) * 80, -1.1, .40)
            return np.array([q[0] * -.6, .10 * (q[1] - .07), -1]) + side * .22
        s += hair_script("hair", strands(v, N, f, sc, 2300, st, lambda r, q: r.uniform(.24, .34), 11, .00125, rng, .30, 1.7, 3), "hair_dark"); browr, brown, lift, bl = .00032, 120, .25, (.005, .009)
    b = lambda c: (c[:, 1] < .02) & (np.abs(np.abs(c[:, 0]) - .030) < .019) & (np.abs(c[:, 2] - (.0205 + .0035 * np.sin((np.abs(c[:, 0]) - .012) * 85))) < (.0042 if k["gaunt"] else .0026))
    s += hair_script("brow", strands(v, N, f, b, brown * 2, lambda q, c, n, t, side: np.array([math.copysign(1, q[0]), 0, lift - .5 * t]) + n * .35 + side, lambda r, q: r.uniform(*bl), 3, browr, rng), "hair_grey" if k["gaunt"] else "hair_dark")
    if not k["gaunt"]: s += "_lash = union([tube(bezier([(sd*(0.031+0.0125*cos(a)),-0.0065-0.0125*sin(a)-0.0015,0.0052*sin(a)),(sd*(0.031+0.0145*cos(a)),-0.0065-0.0155*sin(a)-0.004,0.0056*sin(a)+0.001),(sd*(0.031+0.0165*cos(a)),-0.0065-0.0175*sin(a)-0.005,0.0056*sin(a)+0.0045)],4),r=0.00028,segs=4) for sd in [-1,1] for a in [0.25+i*0.13 for i in range(21)]])\nlash0 = _lash | mat(\"hair_dark\")\n"
    if k["name"] == "pell": s += '''glass0 = union([torus(0.0205,0.0009,segs=40,rings=8) | scale(1,0.92,1) | rot(90,0,0) | rot(4,0,0) | move(sd*0.031,-0.0335,-0.0055) for sd in [-1,1]] + [tube(bezier([(-0.0115,-0.0345,-0.001),(-0.005,-0.0385,0.0035),(0.005,-0.0385,0.0035),(0.0115,-0.0345,-0.001)],10),r=0.0009,segs=8)] + [tube([(sd*0.0510,-0.0325,-0.002),(sd*0.0665,-0.018,0.000),(sd*0.0745,0.030,0.002),(sd*0.0765,0.066,0.004),(sd*0.0770,0.082,-0.006),(sd*0.0765,0.090,-0.018)],r=0.0010,segs=8) for sd in [-1,1]]) | smooth(60) | mat("brass_old")
lens0 = union([cyl(0.0202,0.0010,segs=36) | scale(1,0.92,1) | rot(90,0,0) | rot(4,0,0) | move(sd*0.031,-0.0335,-0.0055) for sd in [-1,1]]) | mat("glass")
'''
    under = []
    if not k["gaunt"]: g = sc(v[f].mean(1)) | sc(v[f].mean(1) - [0, 0, .003]); q = f[g]; u, i = np.unique(q, return_inverse=True); under = [("hairunder", "hair_dark", v[u] + N[u] * .0022, N[u], i.reshape(-1, 3))]
    return gather(sculta(k["name"] + "_hair", s)) + under

# ---------------------------------------------------------------- skeleton and skin
def joints(k):
    if k["name"] == "pell": J = dict(hip=(.095, 0, .92), knee=(.103, -.004, .5), ankle=(.105, .03, .095), toe=(.115, -.10, .03), sh=(.165, .022, 1.385), elbow=(.292, .024, 1.139), wrist=(.392, .005, .905), hand=(.430, .0, .815))
    else: J = dict(hip=(.088, .0, .88), knee=(.096, 0, .485), ankle=(.098, .03, .095), toe=(.108, -.10, .03), sh=(.150, .022, 1.335), elbow=(.284, .024, 1.128), wrist=(.392, .005, .905), hand=(.430, 0, .815))
    e, nz = k["eye"], k["neckz"]; B = [("hips", None, (0, .012, J["hip"][2] + .03)), ("spine", "hips", (0, .016, J["hip"][2] + .13)), ("chest", "spine", (0, .026, J["hip"][2] + .28)), ("neck", "chest", (0, .058, nz - .01)), ("head", "neck", (0, .066, e - .085))]
    for s, S in ((1, ".L"), (-1, ".R")):
        P = {a: (b[0] * s, b[1], b[2]) for a, b in J.items()}; B += [("shoulder" + S, "chest", (.035 * s, .03, J["sh"][2] + .012)), ("arm" + S, "shoulder" + S, P["sh"]), ("fore" + S, "arm" + S, P["elbow"]), ("hand" + S, "fore" + S, P["wrist"]), ("fing" + S, "hand" + S, P["hand"]), ("thigh" + S, "hips", P["hip"]), ("shin" + S, "thigh" + S, P["knee"]), ("foot" + S, "shin" + S, P["ankle"])]
    return B, J
def weights(k, part, P, B, J):
    ix = {b[0]: i for i, b in enumerate(B)}; W = np.zeros((len(P), len(B))); x, y, z = P.T; h = J["hip"][2]
    def torso():
        a, b, c = sm(z, h + .06, h + .18), sm(z, h + .20, h + .34), sm(z, k["neckz"] - .035, k["neckz"] + .035) * (np.abs(x) < .1); W[:, ix["hips"]] = 1 - a; W[:, ix["spine"]] = a * (1 - b); W[:, ix["chest"]] = a * b * (1 - c); W[:, ix["neck"]] = a * b * c
        for s, S in ((1, ".L"), (-1, ".R")): q = sm(x * s, .06, .16) * sm(z, J["sh"][2] - .10, J["sh"][2] - .01) * .75; W[:] *= (1 - q)[:, None]; W[:, ix["shoulder" + S]] += q
    def limb(S, names, pts, blend):
        pts = [np.array(p) * [1 if S == ".L" else -1, 1, 1] for p in pts]; w = np.ones(len(P)); out = []
        for i in range(1, len(pts)):
            d = pts[i] - pts[i - 1]; e = (pts[i + 1] - pts[i]) if i + 1 < len(pts) else d; n = d / np.linalg.norm(d) + e / np.linalg.norm(e); n /= np.linalg.norm(n); t = sm((P - pts[i]) @ n, -blend[i - 1], blend[i - 1]); out.append(w * (1 - t)); w = w * t
        for a, b in zip(names, out + [w]): W[:, ix[a + S]] += b
    side = ".L" if "_L" in part else ".R"
    if part.startswith(("sleeve", "cuffs", "hand")):
        limb(side, ["shoulder", "arm", "fore", "hand", "fing"], [(0, .03, J["sh"][2] + .012), J["sh"], J["elbow"], J["wrist"], J["hand"]], [.045, .055, .025, .018])
        if part.startswith("sleeve"): q = 1 - sm(np.abs(x), .07, .12); W *= (1 - q)[:, None]; W[:, ix["chest"]] += q
        if part.startswith(("sleeve", "cuffs")): W[:, ix["fore" + side]] += W[:, ix["hand" + side]] + W[:, ix["fing" + side]]; W[:, ix["hand" + side]] = W[:, ix["fing" + side]] = 0
    elif part.startswith("shoe"): W[:, ix["foot" + (".L" if part[5] == "L" else ".R")]] = 1
    elif part.startswith("legs"):
        up = sm(z, h - .10, h + .02); lx = sm(x, -.018, .018)
        for S, q in ((".L", lx), (".R", 1 - lx)): kn = sm(z, J["knee"][2] - .055, J["knee"][2] + .055); an = sm(z, .06, .11); W[:, ix["thigh" + S]] = q * (1 - up) * kn; W[:, ix["shin" + S]] = q * (1 - up) * (1 - kn) * an; W[:, ix["foot" + S]] = q * (1 - up) * (1 - kn) * (1 - an)
        W[:, ix["hips"]] = up
    elif part in ("skin",): a = sm(z, k["eye"] - .15, k["eye"] - .085); b = sm(z, k["neckz"] - .045, k["neckz"] + .02); W[:, ix["head"]] = a; W[:, ix["neck"]] = (1 - a) * b; W[:, ix["chest"]] = (1 - a) * (1 - b)
    elif part.startswith("hair") and k["name"] == "ines": a = sm(z, k["eye"] - .27, k["eye"] - .10); W[:, ix["head"]] = a; W[:, ix["neck"]] = 1 - a
    elif part.startswith(("ear", "lid", "eye", "iris", "pupil", "hair", "comb", "stub", "brow", "lash", "glass", "lens")): W[:, ix["head"]] = 1
    elif part.startswith(("collar", "knot", "neckroll")): W[:, ix["chest"]] = .45; W[:, ix["neck"]] = .55
    else: torso()
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); return o.astype(np.uint8), w / w.sum(1, keepdims=True)

# ---------------------------------------------------------------- movement: degrees about the body's own axes (x: lean forward or leg back, y: roll, z: turn left)
def rot(x, y, z):
    a, b, c = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def quat(R):
    C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]); R = C @ R @ C.T; w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-4: return [(R[2, 1] - R[1, 2]) / 4 / w, (R[0, 2] - R[2, 0]) / 4 / w, (R[1, 0] - R[0, 1]) / 4 / w, w]
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(R).as_quat().tolist()
def both(**k): return {n.replace("_", ".") if n.endswith(("_L", "_R")) else n: v for k_, v in k.items() for n in ([k_] if k_ in ("hips", "spine", "chest", "neck", "head", "move") or k_.endswith(("_L", "_R")) else [k_ + "_L", k_ + "_R"]) for v in [v if not n.endswith("_R") or k_.endswith("_R") else (v[0], -v[1], -v[2])]}
def add(*ps):
    o = {}
    for p in ps:
        for k, v in p.items(): a = o.get(k, (0, 0, 0)); o[k] = tuple(i + j for i, j in zip(a, v))
    return o
s_ = lambda t, k=1, o=0: math.sin((t * k + o) * math.tau); pos = lambda v: max(0, v); ease = lambda t: t * t * (3 - 2 * t)
def moves(pell):
    st = 5 if pell else 2; BASE = both(spine=(st, 0, 0), chest=(st, 0, 0), neck=(st * .8, 0, 0), head=(-st * 1.6, 0, 0), arm=(2, 20, 0), fore=(-12, 2, 0), hand=(0, 2, 0), fing=(-14, 0, 0), thigh=(0, 1, 0), shoulder=(0, 3, 0))
    def gait(sw, knee, arm_, bob, lean, fore=0):
        def f(t):
            L, R = s_(t), s_(t, 1, .5)
            return add(BASE, both(thigh_L=(-sw * L - 3, 0, 0), thigh_R=(-sw * R - 3, 0, 0), shin_L=(knee * pos(s_(t, 1, .22)) + 5, 0, 0), shin_R=(knee * pos(s_(t, 1, .72)) + 5, 0, 0), foot_L=(-10 * pos(L) + 14 * pos(-L) * .6, 0, 0), foot_R=(-10 * pos(R) + 14 * pos(-R) * .6, 0, 0), arm_L=(arm_ * L, 0, 0), arm_R=(arm_ * R, 0, 0), fore_L=(-fore, 0, 0), fore_R=(-fore, 0, 0), hips=(0, 0, 4 * L), chest=(lean, 0, -6 * L), head=(-lean * .8, 1.5 * L, 2 * L), move=(0, 0, bob * math.cos(t * 2 * math.tau) - bob - .012)))
        return f
    SIT = both(move=(0, .02, -.41), hips=(-6, 0, 0), spine=(4, 0, 0), thigh=(-84, 6, 0), shin=(86, 0, 0), arm=(-22, 6, 0), fore=(-52, 0, 0), hand=(12, 0, 0)); br = lambda t, k=1: both(chest=(-1.4 * s_(t, k), 0, 0), shoulder=(0, 1.2 * s_(t, k), 0), head=(1.0 * s_(t, k, .1), 0, 0))
    A = dict(idle=(4, lambda t: add(BASE, br(t), both(head=(0, 4 * s_(t, 1, .3), 5 * s_(t, 1)), fing=(-14, 0, 0))), 40), walk=(1.24, gait(20, 38, 13, .012, 1), 16), sit=(4, lambda t: add(BASE, SIT, br(t), both(head=(4, 0, 4 * s_(t)))), 40))
    if pell: A |= dict(run=(.66, gait(38, 78, 10, .03, 17, 44), 14), talk=(4, lambda t: add(BASE, br(t, 2), both(head=(4 * s_(t, 2), 5 * s_(t, 1), 3 * s_(t, 3)), arm_R=(-14 - 7 * s_(t, 1, .2), 0, 0), fore_R=(-58 - 14 * s_(t, 2), 0, 22), fore_L=(-46, 0, -18), arm_L=(-10, 0, 0))), 40),
        search=(4, lambda t: add(BASE, br(t, 2), both(spine=(14 + 6 * s_(t, 1, .3), 0, 8 * s_(t)), chest=(4, 0, 16 * s_(t)), neck=(0, 0, 14 * s_(t)), head=(-10, 8 * s_(t, 1, .2), 24 * s_(t)), arm=(-16, 4, 0), fore=(-34, 0, 0), thigh=(-10, 0, 0), shin=(14, 0, 0), move=(0, 0, -.015))), 40),
        grab=(.9, lambda t: add(BASE, {k: tuple(a * ease(min(1, t * 1.7)) for a in v) for k, v in both(spine=(16, 0, 0), chest=(8, 0, 0), head=(-14, 14, 0), arm=(-84, 2, -30), fore=(-14, 0, 0), hand=(-20, 0, 0), fing=(24, 0, 0), thigh_L=(-30, 0, 0), shin_L=(28, 0, 0), thigh_R=(16, 0, 0), move=(0, -.12, -.03)).items()}), 10),
        sleep=(5, lambda t: add(BASE, SIT, br(t), both(head=(34, 10, 0), neck=(14, 4, 0), arm=(12, 0, 0), fore=(18, 0, 0))), 40), drink=(3, lambda t: add(BASE, SIT, both(arm_R=(-24 * pos(s_(t, .5)), 0, 0), fore_R=(-72 * pos(s_(t, .5)), 0, 26 * pos(s_(t, .5))), head=(-8 * pos(s_(t, .5)), 0, 0))), 30))
    else:
        F = both(move=(0, .05, -.77), hips=(8, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), neck=(8, 0, 0), head=(14, 0, 0), thigh=(-138, 5, 0), shin=(97, 0, 0), foot=(30, 0, 0), arm=(-70, 10, 0), fore=(-30, 0, 34))
        A |= dict(floor=(4, lambda t: add(BASE, F, br(t, 2), both(head=(0, 3 * s_(t, 1), 3 * s_(t, 2)))), 40), look_up=(4, lambda t: add(BASE, F, br(t, 2), both(head=(-34, 6, 4 * s_(t)), neck=(-14, 0, 0))), 40))
    return A

def write(k, prims, B, A):
    buf = bytearray(); n = len(B); ix = {b[0]: i for i, b in enumerate(B)}; g = dict(asset=dict(version="2.0", generator="Sculta + people.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], animations=[])
    def acc(a, typ, ct, target=None, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        v = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes)
        if target: v["target"] = target
        g["bufferViews"].append(v); buf.extend(a.tobytes()); d = dict(bufferView=len(g["bufferViews"]) - 1, componentType=ct, count=a.size if typ == "SCALAR" else len(a), type=typ)
        if norm: d["normalized"] = True
        if mm: d["min"], d["max"] = np.atleast_1d(a.min(0)).tolist(), np.atleast_1d(a.max(0)).tolist()
        g["accessors"].append(d); return len(g["accessors"]) - 1
    J = S2G(np.array([b[2] for b in B], float)); g["nodes"] = [dict(name=k["name"], children=[1, 2 + ix["hips"]]), dict(name="body", mesh=0, skin=0)]
    for i, (nm, par, _) in enumerate(B): d = dict(name=nm.replace(".", "_"), translation=(J[i] - (J[ix[par]] if par else 0)).tolist()); c = [2 + j for j, b in enumerate(B) if b[1] == nm]; d |= dict(children=c) if c else {}; g["nodes"].append(d)
    ib = np.tile(np.eye(4, dtype=np.float32), (n, 1, 1)); ib[:, 3, :3] = -J; g["skins"].append(dict(joints=[2 + i for i in range(n)], skeleton=2 + ix["hips"], inverseBindMatrices=acc(ib.reshape(n, 16), "MAT4", 5126))); ps = []
    for m, (P, N, U, C, I, O, W) in prims.items():
        g["materials"].append(dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=.8, metallicFactor=0))); small = len(P) < 65535; w8 = np.round(W * 255).astype(int); w8[:, 0] += 255 - w8.sum(1)
        ps.append(dict(attributes=dict(POSITION=acc(P.astype(np.float32), "VEC3", 5126, 34962, mm=True), NORMAL=acc(N.astype(np.float32), "VEC3", 5126, 34962), TEXCOORD_0=acc(U.astype(np.float32), "VEC2", 5126, 34962), COLOR_0=acc((C * 255).round().astype(np.uint8), "VEC4", 5121, 34962, True), JOINTS_0=acc(O, "VEC4", 5121, 34962), WEIGHTS_0=acc(w8.astype(np.uint8), "VEC4", 5121, 34962, True)), indices=acc(I.reshape(-1).astype(np.uint16 if small else np.uint32), "SCALAR", 5123 if small else 5125, 34963), material=len(g["materials"]) - 1))
    g["meshes"].append(dict(name="body", primitives=ps))
    for nm, (length, fn, fr) in A.items():
        poses = [fn(i / fr) for i in range(fr + 1)]; T = acc(np.linspace(0, length, fr + 1).astype(np.float32), "SCALAR", 5126, mm=True); an = dict(name=nm, channels=[], samplers=[])
        def ch(node, path, a, typ): an["samplers"].append(dict(input=T, output=acc(a.astype(np.float32), typ, 5126), interpolation="LINEAR")); an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=node, path=path)))
        for i, b in enumerate(B):
            q = np.array([quat(rot(*p.get(b[0], (0, 0, 0)))) for p in poses])
            for r in range(1, len(q)):
                if q[r] @ q[r - 1] < 0: q[r] = -q[r]
            ch(2 + i, "rotation", q, "VEC4")
        ch(2 + ix["hips"], "translation", J[ix["hips"]] + S2G(np.array([p.get("move", (0, 0, 0)) for p in poses], float)), "VEC3"); g["animations"].append(an)
    while len(buf) % 4: buf.append(0)
    g["buffers"] = [dict(byteLength=len(buf))]; j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(f"{OUT}/{k['name']}.glb", "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))

def folds(part, v, N):
    """Cloth creases, pressed in where cloth really bunches: elbow, wrist, knee, ankle, crotch, waist."""
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; d = np.zeros(len(v)); w = lambda q, c, r: np.exp(-((q - c) / r) ** 2); rz = lambda f, p, a=1.0: np.abs(np.sin(f + p)) ** a
    if part.startswith("sleeve"):
        a = np.arctan2(y - .02, (x - .29) * .92 + (z - 1.14) * .38); s = (z - 1.14); d += .0065 * w(s, 0, .075) * (rz(s * 95 + a * 1.5, 0, .7) - .6) * (.55 + .45 * np.sin(a * 2 + 1)); d += .0042 * w(z, .955, .055) * (rz(s * 120 + a * 1.1, 1, .8) - .6); d += .0050 * w(z, 1.29, .10) * (rz(s * 42 + a * 2.6, .5, .8) - .6)
    elif part.startswith("legs"):
        a = np.arctan2(y, x - .1); d += .0070 * w(z, .50, .085) * (rz(z * 75 + a * 1.3, 0, .7) - .6) * (.5 + .5 * (y > 0)); d += .0085 * w(z, .13, .07) * (rz(z * 88 + a * 1.2, 1.2, .7) - .6); d += .0060 * w(z, .80, .07) * (rz(z * 50 - x * 65, .4, .8) - .6) * (y < .02); d += .0045 * w(x, .105, .006) * (y < 0) * (z < .75)
    elif part.startswith(("card", "jumper")):
        a = np.arctan2(y - .02, v[:, 0]); d += .0050 * w(z, .99, .10) * (rz(z * 48 + a * 2.2, 0, .8) - .6) * (np.abs(v[:, 0]) > .06); d += .0055 * w(z, 1.27, .10) * (rz(z * 40 - x * 55, .3, .8) - .6) * (x > .09); d += .0045 * w(z, .87, .06) * np.sin(a * 11)
    elif part.startswith("shirt"): d += .0022 * (rz(z * 70 + v[:, 0] * 38, 0, .8) - .6) * (y < 0)
    return d
def dress_folds(parts):
    out = []
    for n, m, v, N, f in parts:
        if n.startswith(("sleeve", "legs", "card", "jumper", "shirt")): v, N, f = post.subdivide(v, N, f, .019, 2); v = v + normals(v, f) * folds(n, v, N)[:, None]; N = normals(v, f)
        out.append((n, m, v, N, f))
    return out

def blush(k, part, P):
    """How much blood shows through the skin: lips, nose, ears, eyelids, cheeks, knuckles."""
    if part.startswith("hand"): return np.clip(.35 * np.exp(-((np.abs(P[:, 0]) - .425) / .012) ** 2) + .45 * (P[:, 2] < .775), 0, 1)
    if part.startswith("ear"): return np.full(len(P), .5)
    if part.startswith("lid"): return np.full(len(P), .55)
    if part != "skin": return np.zeros(len(P))
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2] - k["eye"]; g = lambda a, b, c, r, q=None: np.exp(-((x - a) / r) ** 2 - ((z - c) / (q or r)) ** 2) * (y < b); lips = sm(.0235 - x, 0, .005) * sm(z, -.0765, -.0725) * sm(-z, .0605, .0635) * (y < .03)
    return np.clip(lips * (.60 if k["gaunt"] else .85) + g(0, 0, -.033, .013, .010) * .45 + g(.045, .04, -.030, .017) * .30 + g(.031, .02, -.013, .017, .009) * .55 + g(.031, .02, .010, .017, .005) * .30 + .06 * np.sin(P @ [310, 270, 220]) * np.sin(P @ [-170, 330, 260]), 0, 1)

def person(k):
    H = build_head(k); body = dress_folds(sculta(k["name"] + "_body", k["body"])); parts = at(H, k["eye"]) + at(hair(k, H), k["eye"]) + body; names = sorted({p[0] for p in parts}, key=len)
    out = post.finish([(n, m, S2G(v), S2G(N), f) for n, m, v, N, f in parts], {n: (None, (0, 0, 0)) for n in names}, ao="none" if "--fast" in sys.argv else "ground", limit=1.0, rays=32); B, J = joints(k); prims = {}
    for part, L in out.items():
        for m, P, N, U, C, I in L: O, W = weights(k, part, G2S(P), B, J); C[:, 2] = 1 - blush(k, part, G2S(P)); prims.setdefault(m, []).append((P, N, U, C, I, O, W))
    for m, L in prims.items(): off = np.cumsum([0] + [len(a[0]) for a in L]); prims[m] = [np.concatenate([a[i] + (off[j] if i == 4 else 0) for j, a in enumerate(L)]) for i in range(7)]
    write(k, prims, B, moves(k["name"] == "pell")); print(k["name"], sum(len(p[4]) for p in prims.values()), "triangles", {m: len(p[4]) for m, p in prims.items()})
def bake(k, parts, pose):
    """Moves a finished figure into one pose for good."""
    B, J = joints(k); ix = {b[0]: i for i, b in enumerate(B)}; M = []
    for nm, par, at_ in B:
        L = np.eye(4); L[:3, :3] = rot(*pose.get(nm, (0, 0, 0))); L[:3, 3] = np.array(at_) - (np.array(B[ix[par]][2]) if par else 0); M.append(M[ix[par]] @ L if par else L)
    out = []
    for n, m, v, N, f in parts:
        O, W = weights(k, n, v, B, J); V = np.zeros_like(v); Q = np.zeros_like(N)
        for j in range(4): A = np.stack(M)[O[:, j]]; r = v - np.array([b[2] for b in B])[O[:, j]]; V += W[:, j:j + 1] * (np.einsum("nij,nj->ni", A[:, :3, :3], r) + A[:, :3, 3]); Q += W[:, j:j + 1] * np.einsum("nij,nj->ni", A[:, :3, :3], N)
        out.append((n, m, V, Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9), f))
    return out
def statue(k, parts, scale):
    out = post.finish([("", m, S2G(v * scale), S2G(N), f) for n, m, v, N, f in parts], {}, ao="ground", limit=1.0, rays=32); post.write_glb(f"{OUT}/{k['name']}.glb", k["name"], out, {}); print(k["name"], sum(len(p[5]) for L in out.values() for p in L), "triangles")
def mannequin():
    k = DUMMY; H = [(n, m, v, N, f) for n, m, v, N, f in build_head(k)]; body = dress_folds(sculta("mannequin_body", k["body"]))
    statue(k, bake(k, at(H, k["eye"]) + body, both(arm=(-16, 17, 0), fore=(-52, 0, 14), hand=(-6, 0, 0), fing=(6, 0, 0), head=(4, 5, 7), neck=(2, 0, 4))), 1.09)
def bust():
    k = BUST; H = [(n, "marble", v, N, f) for n, m, v, N, f in build_head(k) if n not in ("iris", "pupil")]
    base = sculta("bust_base", '''
_s = loft([(-0.300,ellipse2d(0.050,0.045,segs=48)),(-0.285,ellipse2d(0.075,0.055,segs=48)),(-0.250,ellipse2d(0.118,0.072,segs=48)),(-0.215,ellipse2d(0.140,0.078,segs=48)),(-0.190,ellipse2d(0.136,0.074,segs=48)),(-0.168,ellipse2d(0.100,0.064,segs=48)),(-0.150,ellipse2d(0.064,0.054,segs=48)),(-0.12,ellipse2d(0.047,0.048,segs=48))]) | move(0,0.070,0) | subsurf(1) | smooth(70) | mat("marble")
s = _s
drape = union([sweep(ellipse2d(0.011,0.008,segs=10),bezier([(-0.115,0.060,-0.185-i*0.012),(-0.070,-0.005-i*0.004,-0.205-i*0.013),(0.020,-0.012-i*0.004,-0.215-i*0.013),(0.095,0.030,-0.165-i*0.018)],18),scales=[0.4,1,1,0.5]) for i in range(5)]) | smooth(70) | mat("marble")
sock = turned([(0,-0.395),(0.080,-0.395),(0.080,-0.378),(0.072,-0.374),(0.066,-0.362),(0.050,-0.350),(0.040,-0.330),(0.042,-0.312),(0.052,-0.302),(0.054,-0.294),(0,-0.294)],40) | move(0,0.070,0) | mat("marble_dark")
plinth = B(-0.088,0.088,-0.018,0.158,-0.412,-0.393,0.003) | mat("marble_dark")
'''); hr = [(n, "marble", v, N, f) for n, m, v, N, f in hair(k, H) if n in ("hair", "comb")]
    statue(k, at(H + base + hr, .412), 1.09)

if __name__ == "__main__":
    w = [a for a in sys.argv[1:] if a[0] != "-"] or ["pell", "ines", "mannequin", "marble_bust"]
    if "mannequin" in w: mannequin()
    if "marble_bust" in w: bust()
    if "pell" in w: person(PELL)
    if "ines" in w: person(INES)
