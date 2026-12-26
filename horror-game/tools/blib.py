"""Small modelling library on top of bmesh. Units are metres. Blender axes: X right, -Y front, Z up."""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(f"{HERE}/../assets")
TEX = f"{ASSETS}/tex"
V = Vector

# material name -> (texture, metres per tile, tint, roughness, metallic, emission)
MATS = {}
def defmat(name, tex=None, tile=2.0, tint=(1, 1, 1), rough=0.7, metal=0.0, emit=None, alpha=1.0, strength=1.0):
    MATS[name] = dict(tex=tex, tile=tile, tint=tint, rough=rough, metal=metal, emit=emit, alpha=alpha, strength=strength)

defmat("wood_dark", "dark_wood", 1.2, (.75, .6, .5))
defmat("wood_mid", "dark_wood", 1.2, (1.0, .8, .62))
defmat("wood_white", "painted_plaster_wall", 1.2, (.92, .86, .7), .5)
defmat("wood_old", "medieval_wood", 1.6, (.8, .75, .7))
defmat("planks", "raw_plank_wall", 2.0, (.7, .62, .55))
defmat("iron", "concrete_wall_006", .8, (.3, .3, .32), .5)
defmat("rust", "concrete_wall_006", 1.4, (1.0, .72, .55), .7)
defmat("brass", None, 1, (.72, .5, .2), .32, .9)
defmat("steel", None, 1, (.55, .56, .58), .35, .9)
defmat("chrome", None, 1, (.75, .76, .78), .12, 1.0)
defmat("black", None, 1, (.02, .02, .022), .45)
defmat("ivory", None, 1, (.82, .77, .64), .35)
defmat("ceramic", None, 1, (.82, .82, .78), .15)
defmat("enamel", "painted_plaster_wall", 1.0, (.85, .86, .8), .3)
defmat("paper", None, 1, (.8, .73, .58), .95)
defmat("paper_ink", None, 1, (.12, .1, .09), .95)
defmat("leather", "brown_leather", .6, (.7, .5, .4))
defmat("cloth_red", "hessian_230", .5, (.5, .1, .09), .95)
defmat("cloth_cream", "rough_linen", .5, (.85, .78, .66), .95)
defmat("cloth_blue", "poly_wool_herringbone", .4, (.35, .42, .55), .95)
defmat("glass", None, 1, (.05, .06, .07), .06, .1)
defmat("mirror", None, 1, (.62, .65, .66), .06, 1.0)
defmat("bulb", None, 1, (1, .85, .6), .5, 0, (1, .72, .38), 1, 4)
defmat("shade", "rough_linen", .5, (.9, .75, .5), .9, 0, (1, .62, .28), 1, .9)
defmat("red_plastic", None, 1, (.45, .03, .02), .4)
defmat("stone", "old_stone_wall", 1.6, (.75, .75, .72))
defmat("marble", "painted_plaster_wall", 1.2, (.8, .78, .72), .3)
defmat("brick", "brick_wall_003", 1.6, (.75, .68, .65))
defmat("concrete", "concrete_floor_worn_001", 2.0, (.7, .7, .68))
defmat("bark", "pine_bark", 1.0, (.4, .36, .33))
defmat("car_paint", None, 1, (.09, .13, .16), .25, .5)
defmat("rubber", None, 1, (.03, .03, .03), .9)
defmat("water", None, 1, (.02, .025, .03), .04, .2)
defmat("rug", "floral_jacquard", 1.0, (.55, .22, .17), .98)
defmat("rug_b", "floral_jacquard", 1.0, (.25, .3, .36), .98)
defmat("grass", None, 1, (.06, .075, .035), .95)
defmat("amber", None, 1, (.35, .14, .02), .1, 0)
defmat("screen", None, 1, (.02, .02, .025), .1, 0, (.55, .65, .75), 1, 1.0)

def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    d = MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    if d["alpha"] < 1:
        m.surface_render_method = "BLENDED"
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = d["rough"]
    b.inputs["Metallic"].default_value = d["metal"]
    b.inputs["Base Color"].default_value = (*d["tint"], 1)
    b.inputs["Alpha"].default_value = d["alpha"]
    if d["emit"]:
        b.inputs["Emission Color"].default_value = (*d["emit"], 1)
        b.inputs["Emission Strength"].default_value = d["strength"]
    if d["tex"]:
        def img(kind, colour):
            n = nt.nodes.new("ShaderNodeTexImage")
            p = f"{TEX}/{d['tex']}_{kind}.jpg"
            n.image = bpy.data.images.load(p, check_existing=True)
            n.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
            return n
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1
        ins = [i for i in mul.inputs if i.type == "RGBA"]
        nt.links.new(img("diff", True).outputs[0], ins[0]); ins[1].default_value = (*d["tint"], 1)
        nt.links.new([o for o in mul.outputs if o.type == "RGBA"][0], b.inputs["Base Color"])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("nor", False).outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], b.inputs["Normal"])
        sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("arm", False).outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs[1], b.inputs["Roughness"])
        if d["metal"] == 0:
            nt.links.new(sep.outputs[2], b.inputs["Metallic"])
    return m

class Mesh:
    """Collects primitives into one mesh with box-projected UVs."""
    def __init__(self, name):
        self.name, self.bm, self.mats = name, bmesh.new(), []
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.M = Matrix.Identity(4)
    def slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)
    def _add(self, tmp, mat, M=None, smooth=False, keep_uv=False):
        s, tile = self.slot(mat), MATS[mat]["tile"]
        M = self.M @ (M or Matrix.Identity(4))
        flip = M.determinant() < 0
        tmp.normal_update()
        tuv = tmp.loops.layers.uv.active
        vm = {v: self.bm.verts.new(M @ v.co) for v in tmp.verts}
        for f in tmp.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            data = []
            for l in f.loops:
                c = l.vert.co
                if keep_uv and tuv:
                    u = l[tuv].uv.copy()
                else:
                    u = (V((c.y, c.z)) if ax == 0 else V((c.x, c.z)) if ax == 1 else V((c.x, c.y))) / tile
                data.append((vm[l.vert], u))
            if flip:
                data.reverse()
            try:
                nf = self.bm.faces.new([d[0] for d in data])
            except ValueError:
                continue
            nf.material_index, nf.smooth = s, smooth
            for l, d in zip(nf.loops, data):
                l[self.uv].uv = d[1]
        tmp.free()
    def box(self, mat, size, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=1):
        """Box centred on `at`."""
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        for v in t.verts:
            v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel:
            bmesh.ops.bevel(t, geom=t.edges[:], offset=min(bevel, min(size) * .45), segments=seg, affect="EDGES", profile=.7)
        self._add(t, mat, xf(at, rot))
    def cyl(self, mat, r, h, at=(0, 0, 0), rot=(0, 0, 0), r2=None, seg=20, caps=True, smooth=True):
        """Cylinder along local Z, centred on `at`."""
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        self._add(t, mat, xf(at, rot), smooth)
    def sphere(self, mat, r, at=(0, 0, 0), scale=(1, 1, 1), seg=16):
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
        self._add(t, mat, xf(at) @ Matrix.Diagonal((*scale, 1)), True)
    def lathe(self, mat, prof, at=(0, 0, 0), rot=(0, 0, 0), seg=24, scale=(1, 1, 1)):
        """Spin a list of (radius, height) around Z."""
        t = bmesh.new(); rings = []
        for r, z in prof:
            rings.append([t.verts.new((max(r, 1e-4) * math.cos(a * math.tau / seg), max(r, 1e-4) * math.sin(a * math.tau / seg), z)) for a in range(seg)])
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                t.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        self._add(t, mat, xf(at, rot) @ Matrix.Diagonal((*scale, 1)), True)
    def tube(self, mat, pts, r, seg=10, closed=False):
        t = bmesh.new(); pts = [V(p) for p in pts]; rings = []; n = len(pts)
        up = V((0, 0, 1))
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i else p
            b = pts[(i + 1) % n] if closed or i < n - 1 else p
            d = (b - a).normalized()
            s = d.cross(up)
            if s.length < .05:
                s = d.cross(V((0, 1, 0)))
            s.normalize(); u = s.cross(d)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([t.verts.new(p + (s * math.cos(k * math.tau / seg) + u * math.sin(k * math.tau / seg)) * rr) for k in range(seg)])
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(seg):
                t.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
        if not closed:
            t.faces.new(rings[0][::-1]); t.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._add(t, mat, None, True)
    def ring(self, mat, R, r, at=(0, 0, 0), rot=(0, 0, 0), seg=28, arc=math.tau):
        M = xf(at, rot); full = arc >= math.tau - 1e-3
        n = seg if full else seg + 1
        self.tube(mat, [M @ V((R * math.cos(i * arc / seg), R * math.sin(i * arc / seg), 0)) for i in range(n)], r, 8, full)
    def quad(self, mat, pts, uvs=None):
        t = bmesh.new(); uv = t.loops.layers.uv.new("u")
        f = t.faces.new([t.verts.new(p) for p in pts])
        if uvs:
            for l, u in zip(f.loops, uvs):
                l[uv].uv = u
        self._add(t, mat, None, False, bool(uvs))
    def grid(self, mat, fn, nu, nv, smooth=True, keep_uv=True):
        """Surface from fn(u, v) -> (x, y, z)."""
        t = bmesh.new(); uv = t.loops.layers.uv.new("u")
        vs = [[t.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                f = t.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    l[uv].uv = (a / nu, b / nv)
        self._add(t, mat, None, smooth, keep_uv)
    def obj(self, origin=(0, 0, 0), parent=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = origin
        if parent:
            o.parent = parent
        return o

def xf(at=(0, 0, 0), rot=(0, 0, 0)):
    return Matrix.Translation(at) @ Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, anim=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)

    bpy.ops.export_scene.gltf(filepath=path, export_format="GLTF_SEPARATE", export_keep_originals=True, export_yup=True, export_animations=anim, export_vertex_color="ACTIVE", export_tangents=False)
