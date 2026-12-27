"""Finishes a Sculta export for the game: merges parts, lays wood grain along each board, and bakes
contact shadow (red) and worn edges (green) into vertex colour. Used by build.py."""
import json, struct, sys, zlib
import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh

CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

def read_glb(path):
    d = open(path, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]
    def acc(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; t = CT[a["componentType"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        st = v.get("byteStride", 0); w = k * np.dtype(t).itemsize
        if st and st != w: return np.stack([np.frombuffer(b, t, k, o + st * j) for j in range(a["count"])])
        return np.frombuffer(b, t, k * a["count"], o).reshape(-1, k)
    def mat(n):
        if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M[:3, :3] = R * np.array(n.get("scale", [1, 1, 1])); M[:3, 3] = n.get("translation", [0, 0, 0]); return M
    out = []
    def walk(i, P):
        n = g["nodes"][i]; M = P @ mat(n)
        if "mesh" in n:
            for p in g["meshes"][n["mesh"]]["primitives"]:
                v = acc(p["attributes"]["POSITION"]).astype(float); N = acc(p["attributes"]["NORMAL"]).astype(float); f = acc(p["indices"]).reshape(-1, 3).astype(np.int64)
                L = M[:3, :3]; v = v @ L.T + M[:3, 3]; N = N @ np.linalg.inv(L)
                N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                if np.linalg.det(L) < 0: f = f[:, ::-1]
                m = g["materials"][p["material"]]["name"] if "material" in p else "wood_dark"
                out.append((n.get("name", ""), m, v, N, f))
        for c in n.get("children", []): walk(c, M)
    for r in g["scenes"][g.get("scene", 0)]["nodes"]: walk(r, np.eye(4))
    return out

def subdivide(v, N, f, L, rounds=5):
    """Split every edge longer than L, the same way on both sides, so there are no cracks."""
    for _ in range(rounds):
        key = np.round(v * 2e4).astype(np.int64); e = np.stack([f, np.roll(f, -1, 1)], 2); long = np.linalg.norm(v[e[..., 0]] - v[e[..., 1]], axis=2) > (L((v[e[..., 0]] + v[e[..., 1]]) / 2) if callable(L) else L)
        if not long.any(): break
        mids, mv, mn = {}, [], []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in mids:
                a, b = k; mids[k] = len(v) + len(mv); mv.append((v[a] + v[b]) / 2); q = N[a] + N[b]; mn.append(q / max(np.linalg.norm(q), 1e-9))
            return mids[k]
        keep = f[~long.any(1)]; nf = []
        for t, l in zip(f[long.any(1)], long[long.any(1)]):
            a, b, c = t; m = [mid(t[i], t[(i + 1) % 3]) if l[i] else -1 for i in range(3)]; k = l.sum()
            if k == 3: nf += [(a, m[0], m[2]), (m[0], b, m[1]), (m[2], m[1], c), (m[0], m[1], m[2])]
            elif k == 1:
                i = int(np.argmax(l)); p, q, r = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; nf += [(p, m[i], r), (m[i], q, r)]
            else:
                i = int(np.argmin(l)); p, q, r = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; x, y = m[(i + 1) % 3], m[(i + 2) % 3]; nf += [(p, q, x), (p, x, y), (y, x, r)]
        v = np.concatenate([v, mv]); N = np.concatenate([N, mn]); f = np.concatenate([keep, np.array(nf, np.int64)]) if nf else keep
    return v, N, f

def weld(v):
    k = np.round(v * 2e4).astype(np.int64); return np.unique(k, axis=0, return_inverse=True)[1].reshape(-1)

def components(f, nw):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.concatenate([f[:, 0], f[:, 1]]); j = np.concatenate([f[:, 1], f[:, 2]])
    return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (nw, nw)), False)[1]

def hemi(n, seed=3):
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * 2.399963 + seed; return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)

def ambient(v, N, tris, rays, reach):
    sc = rtcs.EmbreeScene(); TriangleMesh(sc, tris.astype(np.float32)); up = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); T = np.cross(up, N); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); Bt = np.cross(N, T); occ = np.zeros(len(v)); H = hemi(rays)
    o = (v + N * .0015).astype(np.float32)
    for h in H:
        d = (T * h[0] + Bt * h[1] + N * h[2]).astype(np.float32); t = sc.run(o, d, query="DISTANCE"); occ += np.where(t < reach, 1 - t / reach, 0)
    return 1 - occ / rays

GRAIN = ("wood", "oak", "walnut", "cherry", "plank", "beam", "bark", "handle")

# surfaces that carry one whole picture rather than a repeating pattern
def flat_pic(m): return m.startswith(("img_", "rug", "runner_m"))

def finish(parts, nodes, ao="ground", fine=None, seed=0, world_uv=False, rays=40, limit=None, extra=None):
    """parts: from read_glb. nodes: {name: (parent, pivot in Sculta axes)}. Returns meshes per node."""
    allv = np.concatenate([p[2] for p in parts]); lo, hi = allv.min(0), allv.max(0); size = float((hi - lo).max()); L = limit or fine or min(max(size / 9, .035), .3)
    groups = {}
    for name, m, v, N, f in parts:
        own = next((k for k in sorted(nodes, key=len, reverse=True) if name == k or name.startswith(k + "_")), None); groups.setdefault((own, m), []).append((v, N, f))
    done = []; soup = []
    for (own, m), L_ in groups.items():
        off = 0; vs, ns, fs = [], [], []
        for v, N, f in L_: vs.append(v); ns.append(N); fs.append(f + off); off += len(v)
        v, N, f = np.concatenate(vs), np.concatenate(ns), np.concatenate(fs)
        a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[a > 1e-10]
        if not flat_pic(m) and L < 50: v, N, f = subdivide(v, N, f, L)
        done.append((own, m, v, N, f)); soup.append(v[f])
    T = np.concatenate(soup + ([extra] if extra is not None else [])); g = 4 * size + 1; cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    if ao == "ground": T = np.concatenate([T, [[[cx - g, lo[1] - .001, cz - g], [cx - g, lo[1] - .001, cz + g], [cx + g, lo[1] - .001, cz + g]], [[cx - g, lo[1] - .001, cz - g], [cx + g, lo[1] - .001, cz + g], [cx + g, lo[1] - .001, cz - g]]]])
    if ao == "wall": T = np.concatenate([T, [[[cx - g, -g, lo[2] - .001], [cx + g, -g, lo[2] - .001], [cx + g, g, lo[2] - .001]], [[cx - g, -g, lo[2] - .001], [cx + g, g, lo[2] - .001], [cx - g, g, lo[2] - .001]]]])
    out = {}
    for own, m, v, N, f in done:
        w = weld(v); fw = w[f]; comp = components(fw, w.max() + 1)[fw[:, 0]]; nc = comp.max() + 1
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1); fn /= np.maximum(ar[:, None], 1e-12)
        # worn edges: thin faces whose neighbours turn away on both sides
        e = np.sort(np.stack([fw, np.roll(fw, -1, 1)], 2).reshape(-1, 2), 1); ek = e[:, 0] * (w.max() + 1) + e[:, 1]; o = np.argsort(ek, kind="stable"); fi = np.repeat(np.arange(len(f)), 3)
        same = ek[o][1:] == ek[o][:-1]; A, Bf = fi[o][:-1][same], fi[o][1:][same]; ang = np.degrees(np.arccos(np.clip((fn[A] * fn[Bf]).sum(1), -1, 1))); cen = v[f].mean(1); conv = ((cen[Bf] - cen[A]) * fn[A]).sum(1) < 0
        turn = np.zeros(len(f)); np.add.at(turn, A, np.where(conv, ang, -ang)); np.add.at(turn, Bf, np.where(conv, ang, -ang))
        q = v[f]; ln = np.linalg.norm(q - np.roll(q, -1, 1), axis=2).max(1); thin = ar / np.maximum(ln, 1e-9)
        edge = np.clip((turn - 25) / 45, 0, 1) * np.clip((.009 - thin) / .004, 0, 1)
        uv = np.zeros((len(f), 3, 2)); rng = np.random.default_rng(zlib.crc32(f"{seed}{own}{m}".encode()))
        grain = any(k in m for k in GRAIN)
        if flat_pic(m):
            for c in range(nc):
                s = comp == c; p = v[f[s]].reshape(-1, 3); n = np.abs((fn[s] * ar[s, None]).sum(0)); n2 = np.abs(fn[s] * ar[s, None]).sum(0); ax = int(np.argmax(n2)); sg = 1  # pictures face the front or the ceiling
                a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; pl, ph = p.min(0), p.max(0); U = (p[:, a] - pl[a]) / max(ph[a] - pl[a], 1e-6); V = (p[:, b] - pl[b]) / max(ph[b] - pl[b], 1e-6)
                if (ax == 0 and sg > 0) or (ax == 2 and sg < 0): U = 1 - U
                if ax != 1: V = 1 - V
                uv[s] = np.stack([U, V], 1).reshape(-1, 3, 2)
        else:
            order = np.argsort(comp, kind="stable"); cut = np.searchsorted(comp[order], np.arange(nc + 1))
            for c in range(nc):
                s = order[cut[c]:cut[c + 1]]; p = v[f[s]].reshape(-1, 3); F = np.eye(3)
                if world_uv: F = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]); offs = np.zeros(2); long = np.argmax(p.max(0) - p.min(0)) if grain else 0
                else:
                    ext = p.max(0) - p.min(0); long = int(np.argmax(ext)) if grain or ext.max() > 3 * np.median(ext) else 0; offs = rng.random(2) * 7 if grain else rng.random(2) * .7
                    if grain and len(s) > 4:
                        q = p - p.mean(0); W, V_ = np.linalg.eigh(q.T @ q)
                        if W[2] > 2.2 * W[1] and np.abs(V_[:, 2]).max() < .995: F = V_.T[::-1]; F[2] = np.cross(F[0], F[1]); long = 0
                        elif W[2] > 2.2 * W[1]: long = int(np.argmax(np.abs(V_[:, 2])))
                p = p @ F.T; n = np.abs(fn[s] @ F.T); ax = np.argmax(n, 1); oth = [(b, c_) if grain is False else ((b, c_) if b == long else (c_, b)) for b, c_ in ((2, 1), (0, 2), (0, 1))]
                if not grain: oth = [(2, 1), (0, 2), (0, 1)]
                P = p.reshape(-1, 3, 3); R = np.zeros((len(s), 3, 2))
                for k in range(3):
                    z = ax == k; R[z, :, 0] = P[z][:, :, oth[k][0]]; R[z, :, 1] = -P[z][:, :, oth[k][1]]
                uv[s] = R + offs
        # corners that share everything become one vertex
        cn = N[f].reshape(-1, 3); cp = v[f].reshape(-1, 3); cu = uv.reshape(-1, 2); ce = np.repeat(edge, 3)
        key = np.concatenate([np.round(cp * 2e4), np.round(cn * 200), np.round(cu * 1e4), np.round(ce[:, None] * 20)], 1).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        P, Nn, U, E = cp[ix], cn[ix], cu[ix], ce[ix]; I = inv.reshape(-1, 3)
        shade = ambient(P, Nn, T, rays, max(min(size * .5, .6), .05)) if ao != "none" else np.ones(len(P))
        out.setdefault(own, []).append((m, P, Nn, U, np.stack([np.clip(shade, 0, 1), E, np.ones(len(P)), np.ones(len(P))], 1), I))
    return out

def write_glb(path, root, meshes, nodes, names_to_mesh=None):
    buf = bytearray(); g = dict(asset=dict(version="2.0", generator="Sculta + post.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root)], meshes=[], accessors=[], bufferViews=[], materials=[])
    mats = {}
    def add(a, target, typ, ct, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        g["bufferViews"].append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target)); buf.extend(a.tobytes()); d = dict(bufferView=len(g["bufferViews"]) - 1, componentType=ct, count=len(a) if a.ndim > 1 else a.size, type=typ)
        if norm: d["normalized"] = True
        if mm: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        g["accessors"].append(d); return len(g["accessors"]) - 1
    def mesh(name, prims, piv):
        ps = []
        for m, P, N, U, C, I in prims:
            if m not in mats: mats[m] = len(mats); g["materials"].append(dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=.8, metallicFactor=0)))
            small = len(P) < 65535; ps.append(dict(attributes=dict(POSITION=add((P - piv).astype(np.float32), 34962, "VEC3", 5126, mm=True), NORMAL=add(N.astype(np.float32), 34962, "VEC3", 5126), TEXCOORD_0=add(U.astype(np.float32), 34962, "VEC2", 5126), COLOR_0=add((C * 255).round().astype(np.uint8), 34962, "VEC4", 5121, True)),
                      indices=add(I.reshape(-1).astype(np.uint16 if small else np.uint32), 34963, "SCALAR", 5123 if small else 5125), material=mats[m]))
        g["meshes"].append(dict(name=name, primitives=ps)); return len(g["meshes"]) - 1
    if None in meshes: g["nodes"].append(dict(name=root, mesh=mesh(root, meshes[None], np.zeros(3)))); g["nodes"][0].setdefault("children", []).append(1)
    piv = {k: np.array([p[0], p[2], -p[1]], float) for k, (_, p) in nodes.items()}; ids = {}
    for k in nodes:
        par = nodes[k][0]; t = piv[k] - (piv[par] if par else 0); n = dict(name=k, translation=t.tolist())
        if k in meshes: n["mesh"] = mesh(k, meshes[k], piv[k])
        g["nodes"].append(n); ids[k] = len(g["nodes"]) - 1; g["nodes"][ids[par] if par else 0].setdefault("children", []).append(ids[k])
    while len(buf) % 4: buf.append(0)
    g["buffers"] = [dict(byteLength=len(buf))]; j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
