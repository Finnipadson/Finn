"""blocky_kit.py - shared building blocks for the blocky-figure skill pack.

Reconstructed re-implementation (not the original code). Targets Blender 4.2+ / 5.x, EEVEE.

Load inside Blender (MCP execute_blender_code or `blender -b --python`):
    import sys; sys.path.insert(0, r"<pack>/stud-style/scripts")
    import importlib, blocky_kit as bk; importlib.reload(bk)

Conventions
- 1 Blender unit (BU) = model unit. A figure is ~2-4 BU tall. Ground = z 0. Model faces -Y (camera side).
- All angles in DEGREES in this API.
- Everything the kit creates lives in collections named "BK_<name>" / "BK_<name>_Stage".
  begin() only clears those collections - other user data is never touched.
"""
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix, Euler

CELL = 0.10            # size of one printed stud cell in BU
BEVEL = 0.008          # crisp-edge bevel width in BU
OUTLINE = 0.02         # ink outline thickness in BU (inverted hull) - ~1% of figure height
OUTLINE_COLOR = (0.012, 0.012, 0.02)
WELD = False           # True (set it in the build script): blocks from blocky_parts become closed solids -> real bevels, unbroken ink corners

# ----------------------------------------------------------------------------- presets
# Colours are linear RGB. Stage presets drive background, glow colour, floor and lights.
PRESETS = {
    "sunset": dict(bg_top=(0.16, 0.05, 0.05), bg_bottom=(0.75, 0.26, 0.07), glow=(0.15, 0.9, 0.85),
                   accent=(1.0, 0.62, 0.02), floor=(0.33, 0.33, 0.30), base=(0.22, 0.22, 0.24),
                   key=(1.0, 0.92, 0.82), rim=(1.0, 0.6, 0.3), bloom=0.45),
    "abyss":  dict(bg_top=(0.004, 0.02, 0.035), bg_bottom=(0.02, 0.10, 0.16), glow=(0.1, 0.85, 1.0),
                   accent=(1.0, 0.62, 0.02), floor=(0.03, 0.12, 0.30), base=(0.06, 0.07, 0.12),
                   key=(0.75, 0.88, 1.0), rim=(0.2, 0.8, 1.0), bloom=0.8),
    "void":   dict(bg_top=(0.02, 0.01, 0.05), bg_bottom=(0.10, 0.04, 0.20), glow=(1.0, 0.25, 0.85),
                   accent=(1.0, 0.62, 0.02), floor=(0.08, 0.05, 0.12), base=(0.05, 0.04, 0.08),
                   key=(0.9, 0.85, 1.0), rim=(0.9, 0.3, 1.0), bloom=0.7),
    "lava":   dict(bg_top=(0.03, 0.01, 0.05), bg_bottom=(0.16, 0.05, 0.18), glow=(1.0, 0.38, 0.02),
                   accent=(1.0, 0.62, 0.02), floor=(0.9, 0.22, 0.02), base=(0.05, 0.05, 0.06),
                   key=(1.0, 0.85, 0.75), rim=(1.0, 0.35, 0.05), bloom=0.7),
    "studio": dict(bg_top=(0.85, 0.86, 0.9), bg_bottom=(0.95, 0.95, 0.97), glow=(0.2, 0.85, 1.0),
                   accent=(1.0, 0.62, 0.02), floor=(0.75, 0.6, 0.35), base=(0.35, 0.2, 0.08),
                   key=(1.0, 1.0, 1.0), rim=(1.0, 1.0, 1.0), bloom=0.3),
}

def hex2lin(h):
    """'#E0442A' -> linear RGB tuple (use for palette colours picked in sRGB)."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def _lin2srgb(x):
    x = max(0.0, min(1.0, x))
    return x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055

# ----------------------------------------------------------------------------- collections
def _coll(name, clear=False):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    if clear:
        for ob in list(c.all_objects):
            data = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if data is not None and data.users == 0:
                if isinstance(data, bpy.types.Mesh): bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Light): bpy.data.lights.remove(data)
                elif isinstance(data, bpy.types.Camera): bpy.data.cameras.remove(data)
    return c

def begin(name):
    """Start a (re)build: empties only BK_<name> and BK_<name>_Stage. Returns the model collection."""
    global _MODEL
    _MODEL = _coll(f"BK_{name}", clear=True)
    _coll(f"BK_{name}_Stage", clear=True)
    for m in [m for m in bpy.data.meshes if m.users == 0 and m.name.startswith(name)]:
        bpy.data.meshes.remove(m)
    return _MODEL

_MODEL = None

def isolate(name):
    """Exclude every other top-level collection from the view layer (render shows only this model)."""
    keep = {f"BK_{name}", f"BK_{name}_Stage"}
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = lc.name not in keep
    for ob in bpy.context.scene.collection.objects:
        ob.hide_render = True

# ----------------------------------------------------------------------------- materials
def _principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m

def stud_mat(name, color, studs=True, rough=0.55, cell=CELL, stud=0.72, contrast=1.0):
    """Main 'stud-style' material: flat colour + printed square stud grid from the UV map.
    No geometry, no bump (rule: studs printed on, no 3D bumps).
    cell = grid size, stud = square size relative to the cell, contrast = strength of the print. Many small plates need
    a CALM print (cell 0.2, stud 0.4, contrast 0.5) - the default grid on small faces reads as noise."""
    m = _new_mat(name); nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): nt.nodes.remove(n)
    bs = _principled(m); bs.inputs['Roughness'].default_value = rough
    try: bs.inputs['Specular IOR Level'].default_value = 0.3
    except KeyError: pass
    c = tuple(color[:3])
    m.diffuse_color = (*c, 1)
    if not studs:
        bs.inputs['Base Color'].default_value = (*c, 1); m["bk_studs"] = 0; m["bk_color"] = c
        return m
    N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / cell, 1 / cell, 1)
    L(tc.outputs['UV'], mp.inputs['Vector']); sep = N('ShaderNodeSeparateXYZ'); L(mp.outputs[0], sep.inputs[0])
    axes = []
    for comp in ('X', 'Y'):
        f = N('ShaderNodeMath'); f.operation = 'FRACT'; L(sep.outputs[comp], f.inputs[0])
        s = N('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = 0.5; L(f.outputs[0], s.inputs[0])
        a = N('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L(s.outputs[0], a.inputs[0]); axes.append(a)
    d = N('ShaderNodeMath'); d.operation = 'MAXIMUM'; L(axes[0].outputs[0], d.inputs[0]); L(axes[1].outputs[0], d.inputs[1])
    ring = N('ShaderNodeMath'); ring.operation = 'LESS_THAN'; ring.inputs[1].default_value = stud / 2; L(d.outputs[0], ring.inputs[0])
    inner = N('ShaderNodeMath'); inner.operation = 'LESS_THAN'; inner.inputs[1].default_value = stud / 2 - 0.06 * CELL / cell; L(d.outputs[0], inner.inputs[0])
    dark = tuple(x * (1 - 0.28 * contrast) for x in c); light = tuple(min(1, x * (1 + 0.18 * contrast) + 0.01 * contrast) for x in c)
    m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; L(ring.outputs[0], m1.inputs['Factor'])
    m1.inputs[6].default_value = (*c, 1); m1.inputs[7].default_value = (*dark, 1)
    m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; L(inner.outputs[0], m2.inputs['Factor'])
    L(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*light, 1)
    L(m2.outputs[2], bs.inputs['Base Color'])
    m["bk_studs"] = 1; m["bk_color"] = c; m["bk_cell"], m["bk_stud"], m["bk_contrast"] = cell, stud, contrast
    return m

def glow_mat(name, color, strength=6.0):
    """Emissive accent (rune lines, gems, dashes, eyes). Bloom in the compositor makes it glow."""
    m = _new_mat(name); bs = _principled(m)
    bs.inputs['Base Color'].default_value = (*color[:3], 1)
    bs.inputs['Emission Color'].default_value = (*color[:3], 1)
    bs.inputs['Emission Strength'].default_value = strength
    m.diffuse_color = (*color[:3], 1); m["bk_glow"] = 1; m["bk_color"] = tuple(color[:3]); m["bk_studs"] = 0
    return m

def outline_mat():
    """Ink outline for the inverted hull. Back-face culling is REQUIRED (EEVEE)."""
    m = _new_mat("BK_Outline"); bs = _principled(m)
    bs.inputs['Base Color'].default_value = (*OUTLINE_COLOR, 1)
    bs.inputs['Roughness'].default_value = 1.0
    bs.inputs['Emission Color'].default_value = (*OUTLINE_COLOR, 1)
    bs.inputs['Emission Strength'].default_value = 1.0
    m.use_backface_culling = True
    m.diffuse_color = (*OUTLINE_COLOR, 1)
    return m

def palette(main, second, accent, glow, extra=None, prefix="BK"):
    """Colour rule 60/30/10: returns dict of materials. main/second/accent/extra are hex or RGB."""
    cv = lambda c: hex2lin(c) if isinstance(c, str) else c
    p = {"main": stud_mat(f"{prefix}_Main", cv(main)), "second": stud_mat(f"{prefix}_Second", cv(second)),
         "accent": stud_mat(f"{prefix}_Accent", cv(accent), rough=0.35),
         "glow": glow_mat(f"{prefix}_Glow", cv(glow)),
         "plain_second": stud_mat(f"{prefix}_SecondPlain", cv(second), studs=False),
         "white": stud_mat(f"{prefix}_White", (0.9, 0.9, 0.88), studs=False),
         "black": stud_mat(f"{prefix}_Black", (0.015, 0.015, 0.02), studs=False, rough=0.3)}
    if extra is not None:
        p["extra"] = stud_mat(f"{prefix}_Extra", cv(extra))
    return p

# ----------------------------------------------------------------------------- mesh builder
_FACES = [(a, s) for a in range(3) for s in (1, -1)]

class Part:
    """One animatable object built from many blocks. Coordinates you pass are WORLD coordinates;
    vertices are stored relative to `pivot`, so the object rotates around the pivot."""

    def __init__(self, name, pivot=(0, 0, 0), parent=None, outline=True, bevel=True):
        self.name, self.pivot, self.parent = name, Vector(pivot), parent
        self.outline, self.bevel = outline, bevel
        self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats, self.obj = [], None

    def _mi(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)

    def _xf(self, loc, rot):
        return Matrix.Translation(Vector(loc) - self.pivot) @ Euler([math.radians(r) for r in rot], 'XYZ').to_matrix().to_4x4()

    def box(self, size, loc, mat, rot=(0, 0, 0), taper=1.0):
        """Axis box of `size` (x,y,z) centred at `loc`, rotated by `rot` degrees. taper scales the +Z face."""
        sx, sy, sz = size; M = self._xf(loc, rot); mi = self._mi(mat); half = (sx / 2, sy / 2, sz / 2)
        for a, s in _FACES:
            u, v = (a + 1) % 3, (a + 2) % 3
            quad = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            if s < 0: quad = quad[::-1]
            verts, uvs = [], []
            for cu, cv in quad:
                p = [0, 0, 0]; p[a] = s * half[a]; p[u] = cu * half[u]; p[v] = cv * half[v]
                if p[2] > 0 and taper != 1.0: p[0] *= taper; p[1] *= taper
                verts.append(self.bm.verts.new(M @ Vector(p)))
                uvs.append((p[u] + half[u], p[v] + half[v]))
            f = self.bm.faces.new(verts); f.material_index = mi
            for loop, uv in zip(f.loops, uvs): loop[self.uv].uv = uv
        return self

    def prism(self, sides, radius, height, loc, mat, rot=(0, 0, 0), top_radius=None, phase=0.0):
        """Vertical n-gon prism (pedestals, columns, 'round' = 24+ sides). loc = centre of the bottom."""
        M = self._xf(loc, rot); mi = self._mi(mat); tr = radius if top_radius is None else top_radius
        ang = [phase + 2 * math.pi * i / sides for i in range(sides)]
        bot = [self.bm.verts.new(M @ Vector((radius * math.cos(t), radius * math.sin(t), 0))) for t in ang]
        top = [self.bm.verts.new(M @ Vector((tr * math.cos(t), tr * math.sin(t), height))) for t in ang]
        seg = 2 * radius * math.sin(math.pi / sides)
        for i in range(sides):
            j = (i + 1) % sides
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i])); f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (seg, 0), (seg, height), (0, height)]): loop[self.uv].uv = uv
        for ring, z, rr, rev in ((top, height, tr, False), (bot, 0, radius, True)):
            f = self.bm.faces.new(ring[::-1] if rev else ring); f.material_index = mi
            for loop in f.loops:
                p = M.inverted() @ loop.vert.co
                loop[self.uv].uv = (p.x + rr, p.y + rr)
        return self

    def spike(self, radius, height, loc, mat, rot=(0, 0, 0), sides=4, phase=45.0):
        """Pyramid/cone spike pointing +Z in local space (crystals, horns, shoulder cones, teeth)."""
        M = self._xf(loc, rot); mi = self._mi(mat)
        base = [self.bm.verts.new(M @ Vector((radius * math.cos(math.radians(phase) + 2 * math.pi * i / sides),
                                              radius * math.sin(math.radians(phase) + 2 * math.pi * i / sides), 0)))
                for i in range(sides)]
        tip = self.bm.verts.new(M @ Vector((0, 0, height)))
        for i in range(sides):
            f = self.bm.faces.new((base[i], base[(i + 1) % sides], tip)); f.material_index = mi
        f = self.bm.faces.new(base[::-1]); f.material_index = mi
        return self

    def finish(self, collection=None):
        """Create the object: flat shading, crisp bevel, inverted-hull ink outline."""
        me = bpy.data.meshes.new(self.name)
        if WELD: bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        self.bm.to_mesh(me); self.bm.free()
        ob = bpy.data.objects.new(self.name, me)
        (collection or _MODEL or bpy.context.scene.collection).objects.link(ob)
        for m in self.mats: me.materials.append(m)
        if self.bevel:
            bv = ob.modifiers.new("BK_Bevel", 'BEVEL'); bv.width = BEVEL; bv.segments = 1
            bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
        if self.outline:
            me.materials.append(outline_mat())
            so = ob.modifiers.new("BK_Outline", 'SOLIDIFY'); so.thickness = OUTLINE; so.offset = 1.0
            so.use_flip_normals = True; so.use_rim = False; so.material_offset = len(me.materials) - 1
        if self.parent is not None:
            ob.parent = self.parent.obj; ob.location = self.pivot - self.parent.pivot
        else:
            ob.location = self.pivot
        self.obj = ob
        return ob

# ----------------------------------------------------------------------------- shape helpers
def block_cloud(part, center, radii, mat, cell=0.16, tilt=7.0, jitter=0.12, seed=1, shell=0.55, alt_mat=None, alt_ratio=0.0, avoid=None):
    """'Many small tilted blocks, never a smooth blob': fills an ellipsoid with slightly rotated,
    slightly size-jittered cubes. A solid core box closes the gaps between shell blocks.
    avoid: list of (centre, radius) spheres kept free of blocks - sockets for eyes, mouths, gems, so face parts
    are never buried by randomly protruding tilted blocks. The rest of the cloud stays identical (same seed)."""
    rnd = random.Random(seed); c = Vector(center); rx, ry, rz = radii
    part.box((rx * 1.5, ry * 1.5, rz * 1.5), c, mat)   # core
    nx, ny, nz = [max(1, int(r / cell)) for r in radii]
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            for k in range(-nz, nz + 1):
                p = Vector((i * cell, j * cell, k * cell))
                e = (p.x / rx) ** 2 + (p.y / ry) ** 2 + (p.z / rz) ** 2
                if e > 1.0 or e < shell: continue
                s = cell * (1.0 + rnd.uniform(-jitter, jitter))
                rot = [rnd.uniform(-tilt, tilt) for _ in range(3)]
                m = alt_mat if (alt_mat is not None and rnd.random() < alt_ratio) else mat
                if avoid and any((c + p - Vector(ac)).length < ar + s * 0.5 for ac, ar in avoid): continue
                part.box((s, s, s), c + p, m, rot)
    return part

# ----------------------------------------------------------------------------- crystal / segment helpers
# (proven on Kristallhai + Kristallskorpion v2 - use these instead of re-writing them per figure)
def crystal_mats(prefix, accent, facet, glow, eye_strength=16.0):
    """Crystal materials: accent + facet WITHOUT studs (crystals never get studs), light facet for the two-tone look,
    and a stronger 'eyeglow' so scary eyes glow out of their dark socket. Merge into the palette dict."""
    return {"accent": stud_mat(f"{prefix}_Accent", hex2lin(accent), studs=False, rough=0.25),
            "facet": stud_mat(f"{prefix}_Facet", hex2lin(facet), studs=False, rough=0.2),
            "eyeglow": glow_mat(f"{prefix}_EyeGlow", hex2lin(glow), eye_strength)}

def _rot_to(d):
    return [math.degrees(x) for x in Vector(d).normalized().to_track_quat('Z', 'Y').to_euler()]

def seg(part, a, b, t, mat, w=None, taper=1.0):
    """Box from point a to point b (thickness t, width w) - limb segments, tail segments, bones."""
    a, b = Vector(a), Vector(b)
    part.box((w or t, t, (b - a).length), (a + b) / 2, mat, _rot_to(b - a), taper=taper)

def blade(part, base, d, length, width, mat, n=(1, 0, 0), thick=0.05, taper=0.06, facet=None):
    """Flat crystal blade (fins, claws, teeth, wing membranes): length along d, flat side facing n, tapering to a point.
    facet = material for a light facet strip on both faces (two-tone crystal look)."""
    u = Vector(d).normalized(); nv = Vector(n); v = nv.cross(u)
    if v.length < 1e-4: v = Vector((0, 0, 1)).cross(u)
    if v.length < 1e-4: v = Vector((1, 0, 0)).cross(u)
    v.normalize(); nv = u.cross(v)
    rot = [math.degrees(x) for x in Matrix((v, nv, u)).transposed().to_euler('XYZ')]
    part.box((width, thick, length), Vector(base) + u * (length / 2), mat, rot, taper=taper)
    if facet is not None:
        for sgn in (1, -1):
            part.box((width * 0.42, thick * 0.35, length * 0.82), Vector(base) + u * (length * 0.41) + v * (width * 0.12)
                     + nv * (sgn * thick * 0.55), facet, rot, taper=taper)
    return Vector(base) + u * length

def crystal(part, base, direction, r, h, mat, tip_mat=None, facet=None, sides=4):
    """Faceted crystal spike: body in `mat`, optional glowing tip and a light facet pyramid on one side."""
    base, dv = Vector(base), Vector(direction).normalized(); rot = _rot_to(dv)
    part.spike(r, h * 0.8, base, mat, rot, sides=sides)
    if facet is not None:
        side = dv.cross(Vector((0, 0, 1)) if abs(dv.z) < 0.9 else Vector((1, 0, 0))).normalized()
        part.spike(r * 0.45, h * 0.62, base + side * r * 0.42, facet, rot, sides=sides)
    if tip_mat is not None:
        part.spike(r * 0.38, h * 0.32, base + dv * (h * 0.66), tip_mat, rot, sides=sides)

def crystal_chain(part, root, dirs, length, r0, mat, facet=None, vein=None, side=(0, 0, 1), sides=6, taper=0.72):
    """Big curved crystal (stinger, pincer blade, horn, tusk): chain of faceted n-gon frustums following `dirs`,
    each one thinner, ending in a pointed tip. facet = light strip on the `side` face (two-tone look),
    vein = thin glowing line on top of it. Returns the tip position. Reads as ONE solid crystal from every view,
    unlike a flat blade (edge-on in one view) or a chain of boxes (reads as bricks)."""
    p = Vector(root); n = len(dirs); L = length / n; r = r0; sd = Vector(side).normalized()
    for i, d in enumerate(dirs):
        d = Vector(d).normalized(); rot = _rot_to(d)
        off = (sd - d * sd.dot(d)); off = off.normalized() if off.length > 1e-4 else Vector((0, 0, 1))
        if i < n - 1:
            r1 = r * taper
            part.prism(sides, r, L * 1.06, p - d * L * 0.03, mat, rot, top_radius=r1)
            if facet is not None:
                seg(part, p + off * r * 0.78, p + d * L + off * r1 * 0.78, r * 0.25, facet, w=r * 0.8)
            if vein is not None:
                seg(part, p + off * r * 0.92, p + d * L + off * r1 * 0.92, r * 0.1, vein, w=r * 0.16)
            r = r1
        else:
            part.spike(r, L * 1.5, p, mat, rot, sides=sides, phase=0.0)
            if facet is not None:
                part.spike(r * 0.45, L * 1.1, p + off * r * 0.55, facet, rot, sides=4)
            p = p + d * L * 1.5; break
        p = p + d * L
    return p

def dash_ring(part, center, radius, count, mats, size=(0.12, 0.04, 0.04), fill=0.6, tilt=(0, 0, 0), jitter=0.0, seed=3):
    """Ring of dashes (orbit rings, glow halos, dashed rim marks). mats cycles (e.g. [glow, accent])."""
    rnd = random.Random(seed); c = Vector(center)
    R = Euler([math.radians(t) for t in tilt], 'XYZ').to_matrix()
    for i in range(count):
        if rnd.random() > fill + 0.4: continue
        t = 2 * math.pi * i / count
        p = c + R @ Vector((radius * math.cos(t), radius * math.sin(t), rnd.uniform(-jitter, jitter)))
        yaw = math.degrees(t) + 90
        part.box(size, p, mats[i % len(mats)], (tilt[0], tilt[1], yaw + tilt[2]))
    return part

def eyes(part, center, spacing, size, mats, pupil=0.45, look=(0.0, 0.0), brow=None):
    """Big block eyes: white block + black square pupil printed slightly in front (+ optional brow block)."""
    c = Vector(center)
    for sgn in (-1, 1):
        e = c + Vector((sgn * spacing / 2, 0, 0))
        part.box((size, size * 0.5, size), e, mats["white"])
        ps = size * pupil
        part.box((ps, 0.02, ps), e + Vector((look[0] * size * 0.2, -size * 0.26, look[1] * size * 0.2)), mats["black"])
        part.box((ps * 0.3, 0.01, ps * 0.3), e + Vector((look[0] * size * 0.2 + ps * 0.2, -size * 0.27, look[1] * size * 0.2 + ps * 0.2)), mats["white"])
        if brow is not None:
            part.box((size * 1.1, size * 0.3, size * 0.22), e + Vector((0, -size * 0.05, size * 0.62)), brow, (0, sgn * -12, 0))
    return part

def mouth(part, center, width, height, mats, teeth=4, tooth_color="white", depth=0.04):
    """Printed mouth: dark slab with square teeth along the top edge (cute or angry by count/size)."""
    c = Vector(center)
    part.box((width, depth, height), c, mats["black"])
    if teeth:
        tw = width / (teeth * 1.4)
        for i in range(teeth):
            x = -width / 2 + width * (i + 0.5) / teeth
            part.box((tw, depth * 0.6, height * 0.35), c + Vector((x, -depth * 0.4, height * 0.32)), mats[tooth_color])
    return part

def sparkles(part, count, radius, z_range, mats, size=0.05, seed=7):
    """Loose floating gems/dots around the figure (rotated cubes)."""
    rnd = random.Random(seed)
    for i in range(count):
        t = rnd.uniform(0, 2 * math.pi); r = radius * rnd.uniform(0.7, 1.1)
        s = size * rnd.uniform(0.6, 1.4)
        part.box((s, s, s * 1.6), (r * math.cos(t), r * math.sin(t), rnd.uniform(*z_range)), mats[i % len(mats)], (45, 45, rnd.uniform(0, 90)))
    return part

# ----------------------------------------------------------------------------- pedestal
def pedestal(name, preset="sunset", style="octagon", radius=1.6, deco=True, seed=11, floor_mat=None, height_radius=None):
    """Collector-figure display base: dark plinth, gold band, studded floor, (round) segmented outer
    ring with glowing marks, scattered floor tiles. Top surface at z = 0.32 * (height_radius or radius)/1.6.
    height_radius keeps the plinth height of another radius (fit_pedestal resizes without moving the figure).
    Returns (part, top_z)."""
    P = PRESETS[preset]; k = radius / 1.6; kh = (height_radius or radius) / 1.6
    base = stud_mat(f"{name}_PedBase", P["base"]); gold = stud_mat(f"{name}_PedGold", P["accent"], studs=False, rough=0.3)
    floor = floor_mat or stud_mat(f"{name}_PedFloor", P["floor"]); glow = glow_mat(f"{name}_PedGlow", P["glow"], 5.0)
    sides = 8 if style == "octagon" else 32; ph = math.pi / 8 if style == "octagon" else 0
    pt = Part(f"{name}_Pedestal")
    pt.prism(sides, radius, 0.16 * kh, (0, 0, 0), base, phase=ph)
    pt.prism(sides, radius * 1.015, 0.06 * kh, (0, 0, 0.16 * kh), gold, phase=ph)
    pt.prism(sides, radius * 0.97, 0.10 * kh, (0, 0, 0.22 * kh), floor, phase=ph)
    top = 0.32 * kh
    rnd = random.Random(seed)
    if style != "octagon":   # segmented outer ring ("gear") with T-shaped glow marks
        n = 28
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n; r = radius * 1.04
            pt.box((0.30 * k, 0.12 * k, 0.12 * kh), (r * math.cos(t), r * math.sin(t), 0.06 * kh), base, (0, 0, math.degrees(t) + 90))
            if i % 3 == 0:
                gp = Vector(((r + 0.065 * k) * math.cos(t), (r + 0.065 * k) * math.sin(t), 0.08 * kh))
                pt.box((0.14 * k, 0.01, 0.025 * k), gp, glow, (0, 0, math.degrees(t) + 90))
                pt.box((0.025 * k, 0.01, 0.07 * k), gp + Vector((0, 0, -0.03 * k)), glow, (0, 0, math.degrees(t) + 90))
    if deco:   # flat floor tiles in the accent-ish second floor colour + dashed glow marks on the rim
        moss = stud_mat(f"{name}_PedTile", tuple(x * 0.7 for x in P["floor"]))
        for i in range(9):
            t = rnd.uniform(0, 2 * math.pi); r = radius * rnd.uniform(0.35, 0.85)
            pt.box((rnd.choice([0.2, 0.3, 0.4]) * k, 0.2 * k, 0.025 * k), (r * math.cos(t), r * math.sin(t), top + 0.012 * k), moss, (0, 0, rnd.choice([0, 15, 30, 90])))
        dash_ring(pt, (0, 0, top + 0.01 * k), radius * 0.9, 24, [glow], size=(0.12 * k, 0.03 * k, 0.015 * k), fill=0.5, seed=seed)
    pt.finish()
    return pt, top

def footprint(name, top, ground=0.45, pad=0.15, overhang=0.85, min_radius=0.8):
    """Plate radius the FINISHED figure needs (see fit_pedestal); top = height of the floor."""
    bpy.context.view_layer.update(); low = full = 0.0
    for ob in bpy.data.collections[f"BK_{name}"].all_objects:
        if ob.type != 'MESH' or ob.name.endswith(("_Pedestal", "_Props")): continue
        for v in ob.data.vertices:
            w = ob.matrix_world @ v.co; r = math.hypot(w.x, w.y); full = max(full, r)
            if w.z < top + ground: low = max(low, r)
    new_r = max(min_radius, low + pad, overhang * full)
    print(f"[footprint] feet reach {low:.2f}, total reach {full:.2f} -> radius {new_r:.2f}")
    return new_r

def fit_pedestal(name, preset="sunset", style="octagon", radius=1.6, seed=11, floor_mat=None, deco=True,
                 ground=0.45, pad=0.15, overhang=0.85, min_radius=0.8):
    """Resize the pedestal to the finished figure (call AFTER the figure is built, BEFORE the props).
    Footprint = horizontal reach of all figure parts (pedestal/props ignored):
      - everything within `ground` BU above the floor (feet, low tail, low claws) must stand ON the floor: r >= reach + pad
      - upper parts may overhang a little: r >= overhang * total reach
    The plinth keeps the height of `radius` (the figure is not moved). Returns the new radius - place props with it."""
    old = bpy.data.objects.get(f"{name}_Pedestal")
    new_r = footprint(name, 0.32 * radius / 1.6, ground, pad, overhang, min_radius)
    if old is not None:
        me = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me)
    pedestal(name, preset, style, new_r, deco, seed, floor_mat, height_radius=radius)
    return new_r

# ----------------------------------------------------------------------------- stage / render
def _engine(sc):
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = e; return e
        except TypeError: continue
    return sc.render.engine

def _bloom(sc, strength):
    ng = bpy.data.node_groups.get("BK_Bloom") or bpy.data.node_groups.new("BK_Bloom", 'CompositorNodeTree')
    for n in list(ng.nodes): ng.nodes.remove(n)
    if not ng.interface.items_tree:
        ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    go = ng.nodes.new('NodeGroupOutput'); rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Strength'].default_value = strength
    gl.inputs['Size'].default_value = 0.7
    ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs['Image'], go.inputs[0])
    sc.compositing_node_group = ng

def _world(P, light=1.0):
    w = bpy.data.worlds.get("BK_World") or bpy.data.worlds.new("BK_World")
    w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputWorld'); tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Window'], sep.inputs[0])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*P["bg_bottom"], 1); ramp.color_ramp.elements[1].color = (*P["bg_top"], 1)
    L(sep.outputs['Y'], ramp.inputs['Fac'])
    bg_cam = N('ShaderNodeBackground'); L(ramp.outputs['Color'], bg_cam.inputs['Color'])
    bg_amb = N('ShaderNodeBackground'); bg_amb.inputs['Color'].default_value = (0.55, 0.55, 0.6, 1); bg_amb.inputs['Strength'].default_value = 0.6 * light
    lp = N('ShaderNodeLightPath'); mix = N('ShaderNodeMixShader')
    L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(bg_amb.outputs[0], mix.inputs[1]); L(bg_cam.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs['Surface'])
    bpy.context.scene.world = w

def _aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

def model_bounds(name):
    bpy.context.view_layer.update()   # new objects/parents: matrix_world is stale until updated
    pts = []
    for ob in bpy.data.collections[f"BK_{name}"].all_objects:
        if ob.type == 'MESH':
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

def setup_stage(name, preset="sunset", aspect="square", res=1080, azimuth=-32.0, elevation=16.0, lens=50.0, margin=0.85, light=1.0):
    """World gradient, 3-light rig, auto-framed 3/4 camera, EEVEE + bloom + colour management.
    light: multiplies all light + ambient energy - use 2-3 for very dark main colours (value < 15%)."""
    P = PRESETS[preset]; sc = bpy.context.scene; st = _coll(f"BK_{name}_Stage", clear=True)
    _world(P, light)
    lo, hi = model_bounds(name); ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
    def _lamp(n, kind, energy, color, loc, size=3.0):
        ld = bpy.data.lights.new(f"{name}_{n}", kind); ld.energy = energy * light; ld.color = color
        if kind == 'AREA': ld.size = size
        ob = bpy.data.objects.new(f"{name}_{n}", ld); st.objects.link(ob); ob.location = Vector(loc) * max(rad, 1.0); _aim(ob, ctr); return ob
    _lamp("Key", 'AREA', 900, P["key"], (-1.6, -2.2, 2.6), 4.0)
    _lamp("Fill", 'AREA', 250, (0.85, 0.9, 1.0), (2.4, -1.4, 1.0), 4.0)
    _lamp("Rim", 'AREA', 700, P["rim"], (0.6, 2.6, 2.2), 3.0)
    cd = bpy.data.cameras.new(f"{name}_Cam"); cd.lens = lens; cam = bpy.data.objects.new(f"{name}_Cam", cd); st.objects.link(cam)
    if aspect == "portrait": sc.render.resolution_x, sc.render.resolution_y = int(res * 9 / 16), res
    elif aspect == "landscape": sc.render.resolution_x, sc.render.resolution_y = res, int(res * 9 / 16)
    else: sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    ar = sc.render.resolution_x / sc.render.resolution_y
    fov_big = 2 * math.atan(18 / lens); fov_small = 2 * math.atan(math.tan(fov_big / 2) * min(ar, 1 / ar))
    dist = rad / math.sin(fov_small / 2) * margin
    az, el = math.radians(azimuth), math.radians(elevation)
    cam.location = ctr + dist * Vector((math.sin(az), -math.cos(az), math.sin(el)))
    _aim(cam, ctr); sc.camera = cam
    _engine(sc)
    try: sc.eevee.taa_render_samples = 64
    except Exception: pass
    viewport_quality(sc)
    try: sc.view_settings.view_transform = 'Khronos PBR Neutral'
    except TypeError: sc.view_settings.view_transform = 'AgX'
    _bloom(sc, P["bloom"])
    sc.render.film_transparent = False
    return cam

def viewport_quality(sc=None):
    """Soft shadows of the big area lights are traced with 1 ray by default -> dark speckles in the viewport
    (Material Preview, 16 samples). 4 rays / 12 steps + 32 viewport samples make it clean."""
    sc = sc or bpy.context.scene; e = sc.eevee
    for k, v in (("shadow_ray_count", 4), ("shadow_step_count", 12), ("taa_samples", 32)):
        try: setattr(e, k, v)
        except (AttributeError, TypeError): pass

def orbit_camera(name, azimuth, elevation=16.0, margin=0.85):
    """Re-place the stage camera around the model (for multi-view checks)."""
    sc = bpy.context.scene; cam = sc.camera; lo, hi = model_bounds(name); ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
    ar = sc.render.resolution_x / sc.render.resolution_y
    fov_big = 2 * math.atan(18 / cam.data.lens); fov_small = 2 * math.atan(math.tan(fov_big / 2) * min(ar, 1 / ar))
    dist = rad / math.sin(fov_small / 2) * margin; az, el = math.radians(azimuth), math.radians(elevation)
    cam.location = ctr + dist * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); _aim(cam, ctr)

def render_still(path):
    sc = bpy.context.scene; sc.render.filepath = path
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); return path

def contact_sheet(name, path, views=((-32, 16), (60, 12), (180, 14), (0, 89)), size=480, margin=0.85):
    """Last default view = TOP (elevation 89): limb spacing is only visible from above - always look at it."""
    """The 'look' step: renders several views small and stitches them into ONE png (cheap to inspect)."""
    import numpy as np
    sc = bpy.context.scene; old = (sc.render.resolution_x, sc.render.resolution_y, sc.camera.location.copy(), sc.camera.rotation_euler.copy())
    sc.render.resolution_x = sc.render.resolution_y = size
    tiles = []
    for i, (az, el) in enumerate(views):
        orbit_camera(name, az, el, margin); tmp = os.path.join(os.path.dirname(path), f"_bk_view{i}.png")
        render_still(tmp); img = bpy.data.images.load(tmp, check_existing=False)
        a = np.empty(size * size * 4, dtype=np.float32); img.pixels.foreach_get(a); tiles.append(a.reshape(size, size, 4))
        bpy.data.images.remove(img); os.remove(tmp)
    sheet = np.concatenate(tiles, axis=1); h, w = sheet.shape[:2]
    out = bpy.data.images.new("BK_Sheet", w, h); out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw = path; out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
    sc.render.resolution_x, sc.render.resolution_y = old[0], old[1]; sc.camera.location, sc.camera.rotation_euler = old[2], old[3]
    return path

def prepare_viewport(shading='MATERIAL'):
    """Call before saving a .blend for the user: every 3D view opens in Material Preview (RENDERED is not restored
    on load!) using scene lights + world + compositor = looks like the EEVEE render (shaders, studs,
    glow, outline culling) with scene lights/world, compositor (bloom) on and looking through the camera.
    Without this, Blender opens in Solid mode: no studs, no glow, outline hulls drawn as black shells."""
    n = 0
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != 'VIEW_3D': continue
            sp = area.spaces.active; sh = sp.shading
            try: sh.type = shading
            except TypeError: sh.type = 'MATERIAL'
            sh.use_scene_lights = True; sh.use_scene_world = True
            sh.use_scene_lights_render = True; sh.use_scene_world_render = True
            try: sh.use_compositor = 'ALWAYS'
            except (TypeError, AttributeError): pass
            sh.show_backface_culling = True               # also hides outline hulls in Solid mode
            if sp.region_3d is not None and bpy.context.scene.camera is not None:
                sp.region_3d.view_perspective = 'CAMERA'
            sp.overlay.show_relationship_lines = False; sp.overlay.show_extras = False
            n += 1
    return n

# ----------------------------------------------------------------------------- showcase animation
def controller(name, wild=0.5):
    """Empty holding the calm<->wild knob (0..1). All drivers read ['wild']."""
    st = _coll(f"BK_{name}", clear=False)
    ob = bpy.data.objects.get(f"{name}_Ctrl") or bpy.data.objects.new(f"{name}_Ctrl", None)
    if ob.name not in st.objects: st.objects.link(ob)
    if "wild" in ob: del ob["wild"]
    ob["wild"] = float(wild); ob.update_tag()
    return ob

def _drv(id_, path, idx, expr, ctrl):
    fc = id_.driver_add(path, idx) if idx is not None else id_.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    for v in list(d.variables): d.variables.remove(v)
    v = d.variables.new(); v.name = 'w'; v.type = 'SINGLE_PROP'
    v.targets[0].id = ctrl; v.targets[0].data_path = '["wild"]'
    d.expression = expr
    return fc

def drive_keys(id_, path, idx, rest, keys, ctrl, idle=None):
    """One-shot beats (strike, jump, flash) as a DRIVER: rest + smooth steps between keys [(frame, offset), ...] + optional
    idle sine (amp, cycles, phase, frames). First and last offset must be equal, so the loop stays perfect.
    Blender drivers allow 255 characters - about 6 keys per channel."""
    assert abs(keys[0][1] - keys[-1][1]) < 1e-9, "first and last offset must be equal (perfect loop)"
    g = lambda v: f"{v:.4g}"
    e = g(rest + keys[0][1])
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if v1 != v0: e += f"{v1 - v0:+.3g}*smoothstep({g(f0)},{g(f1)},frame)"
    if idle: e += f"{idle[0]:+.3g}*sin(2*pi*{idle[1]}*frame/{idle[3]}{idle[2]:+.3g})"
    assert len(e) < 256, f"driver expression too long ({len(e)})"
    return _drv(id_, path, idx, e, ctrl)

def animate(ob, role, ctrl, frames=120, amp=1.0, phase=0.0, sign=1, turns=1):
    """Perfect-loop motion roles. Every term is periodic in `frames`, so frame frames+1 == frame 1.
    roles: breathe | look | flap | sway | bob | spin | nod"""
    L = frames; s = f"sin(2*pi*frame/{L}+{phase:.3f})"; s2 = f"sin(4*pi*frame/{L}+{phase:.3f})"
    r, l, sc_ = ob.rotation_euler, ob.location, ob.scale
    if role == "breathe":
        for i, k in ((0, 0.6), (1, 0.6), (2, 1.0)):
            _drv(ob, "scale", i, f"{sc_[i]:.4f}*(1+{0.025*amp*k:.4f}*(0.5+w)*{s})", ctrl)
    elif role == "look":
        _drv(ob, "rotation_euler", 2, f"{r[2]:.4f}+{0.35*amp:.4f}*(0.4+w)*{s}", ctrl)
        _drv(ob, "rotation_euler", 0, f"{r[0]:.4f}+{0.08*amp:.4f}*(0.4+w)*{s2}", ctrl)
    elif role == "nod":
        _drv(ob, "rotation_euler", 0, f"{r[0]:.4f}+{0.12*amp:.4f}*(0.4+w)*{s2}", ctrl)
    elif role == "flap":
        _drv(ob, "rotation_euler", 1, f"{r[1]:.4f}+{sign*0.45*amp:.4f}*(0.3+w)*{s2}", ctrl)
    elif role == "sway":
        _drv(ob, "rotation_euler", 2, f"{r[2]:.4f}+{0.3*amp:.4f}*(0.4+w)*{s}", ctrl)
    elif role == "bob":
        _drv(ob, "location", 2, f"{l[2]:.4f}+{0.06*amp:.4f}*(0.4+w)*{s}", ctrl)
    elif role == "spin":
        _drv(ob, "rotation_euler", 2, f"{r[2]:.4f}+{sign}*2*pi*{int(turns)}*frame/{L}", ctrl)
    else:
        raise ValueError(f"unknown role {role}")

def pulse(mat, ctrl, frames=120, base=5.0, amp=3.0):
    """Glow breathing: emission strength oscillates (loop-safe)."""
    bs = _principled(mat)
    _drv(bs.inputs['Emission Strength'], "default_value", None, f"{base}+{amp}*(0.4+w)*(0.5+0.5*sin(4*pi*frame/{frames}))", ctrl)

def render_clip(path, frames=120, fps=30):
    """Render the loop 1..frames as MP4 (H.264); falls back to a PNG sequence if FFMPEG is unavailable."""
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = fps
    ims = sc.render.image_settings
    try:
        if hasattr(ims, "media_type"): ims.media_type = 'VIDEO'
        ims.file_format = 'FFMPEG'
        sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
        sc.render.ffmpeg.constant_rate_factor = 'HIGH'
        sc.render.filepath = path
    except (TypeError, AttributeError):
        if hasattr(ims, "media_type"): ims.media_type = 'IMAGE'
        ims.file_format = 'PNG'; sc.render.filepath = os.path.splitext(path)[0] + "_####"
    bpy.ops.render.render(animation=True)
    return sc.render.filepath

# ----------------------------------------------------------------------------- roblox export
def _stud_tile(path, color, studs, px=256, cell=CELL, stud=0.72, contrast=1.0):
    """Bakes the printed stud of one cell into a tileable PNG (sRGB). 256 px: Roblox downscales tiny
    textures by graphics quality and then the colours smear - keep tiles >= 256 px."""
    import numpy as np
    c = np.array(color[:3], dtype=np.float32); dark = c * (1 - 0.28 * contrast); light = np.minimum(1, c * (1 + 0.18 * contrast) + 0.01 * contrast)
    u = (np.arange(px) + 0.5) / px - 0.5; d = np.maximum(np.abs(u)[None, :], np.abs(u)[:, None])
    col = np.empty((px, px, 3), np.float32); col[:] = c
    if studs:
        col[(d < stud / 2)] = dark; col[(d < stud / 2 - 0.06 * CELL / cell)] = light
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 0, 1), 1 / 2.4) - 0.055)
    a = np.concatenate([srgb, np.ones((px, px, 1), np.float32)], axis=2)
    img = bpy.data.images.new(os.path.basename(path), px, px); img.pixels.foreach_set(a.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    return img

def export_roblox(name, out_dir, height_studs=8.0, include=None, cell=CELL, max_tris=20000, with_pedestal=False, groups=None):
    """Bakes the figure to Roblox-ready meshes: modifiers applied (outline dropped), split by material,
    scaled so the figure is `height_studs` tall (1 BU = 1 stud in the FBX), bottom at 0,
    one stud-tile texture per colour (UVs tile 1 cell = 1 texture repeat), FBX + manifest.json.
    include: list of objects (default: every mesh in BK_<name>; pedestal only with with_pedestal=True).
    height_studs = total height of everything exported (with pedestal: figure + base).
    groups: optional {group: [object names]} to split by BODY PART as well (for per-limb animation in Roblox).
      Meshes are then named <name>_<group>_<colour>; objects in no group go to group "Static".
      For every group a tiny marker mesh <name>_Pivot_<group> is exported at the pivot (origin) of the
      group's FIRST object (its joint) - in Roblox read the marker's Position, then hide it."""
    os.makedirs(out_dir, exist_ok=True); tex_dir = os.path.join(out_dir, "textures"); os.makedirs(tex_dir, exist_ok=True)
    src = include or [o for o in bpy.data.collections[f"BK_{name}"].all_objects if o.type == 'MESH' and (with_pedestal or not o.name.endswith("_Pedestal"))]
    group_of, pivots = {}, {}
    if groups:
        for g, names in groups.items():
            for n in names: group_of[n] = g
    for o in src:
        for md in o.modifiers:
            if md.type == 'SOLIDIFY' and md.name.startswith("BK_Outline"): md.show_viewport = False
    bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    if groups:
        for g, names in groups.items():
            ob0 = bpy.data.objects.get(names[0])
            if ob0 is not None: pivots[g] = ob0.matrix_world.translation.copy()
    per_key = {}
    for o in src:
        g = group_of.get(o.name, "Static") if groups else None
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(o.matrix_world)
        bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
        for f in bm.faces:
            mat = me.materials[f.material_index] if f.material_index < len(me.materials) else None
            if mat is None or mat.name == "BK_Outline": continue
            per_key.setdefault((g, mat.name), []).append(
                [(l.vert.co.copy(), tuple(l[uvl].uv) if uvl else (0, 0)) for l in f.loops])
        bm.free(); bpy.data.meshes.remove(me)
    for o in src:
        for md in o.modifiers:
            if md.type == 'SOLIDIFY' and md.name.startswith("BK_Outline"): md.show_viewport = True
    allp = [p for faces in per_key.values() for f in faces for p, _ in f]
    lo = Vector([min(p[i] for p in allp) for i in range(3)]); hi = Vector([max(p[i] for p in allp) for i in range(3)])
    k = height_studs / max(hi.z - lo.z, 1e-6); off = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    tmp_coll = _coll(f"BK_{name}_Export", clear=True); objs = []
    manifest = {"name": name, "height_studs": height_studs, "parts": [], "pivots": {}}
    mats = {}
    for (g, mname), faces in per_key.items():
        src_mat = bpy.data.materials[mname]; color = tuple(src_mat.get("bk_color", (0.5, 0.5, 0.5)))
        studs = bool(src_mat.get("bk_studs", 0)); glow = bool(src_mat.get("bk_glow", 0)); mcell = src_mat.get("bk_cell", cell)
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); tris = 0
        for f in faces:
            vs = [bm.verts.new((p - off) * k) for p, _ in f]
            try: nf = bm.faces.new(vs)
            except ValueError: continue
            tris += len(vs) - 2
            for l, (_, uv) in zip(nf.loops, f): l[uvl].uv = (uv[0] / mcell, uv[1] / mcell)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        short = mname[len(name) + 1:] if mname.startswith(name + "_") else mname
        mesh_name = f"{name}_{g}_{short}" if g else f"{name}_{short}"
        me = bpy.data.meshes.new(mesh_name); bm.to_mesh(me); bm.free()
        if short not in mats:   # one texture + export material per colour, shared by all groups
            tex = os.path.join(tex_dir, f"{name}_{short}.png"); img = _stud_tile(tex, color, studs, cell=mcell, stud=src_mat.get('bk_stud', 0.72), contrast=src_mat.get('bk_contrast', 1.0))
            em = bpy.data.materials.new(f"RBX_{name}_{short}"); em.use_nodes = True; bs = _principled(em)
            it = em.node_tree.nodes.new('ShaderNodeTexImage'); it.image = img; em.node_tree.links.new(it.outputs['Color'], bs.inputs['Base Color'])
            mats[short] = (em, tex)
        em, tex = mats[short]
        me.materials.append(em); ob = bpy.data.objects.new(mesh_name, me); tmp_coll.objects.link(ob); objs.append(ob)
        hexcol = '#%02X%02X%02X' % tuple(int(round(_lin2srgb(v) * 255)) for v in color)
        manifest["parts"].append({"mesh": ob.name, "group": g, "color": hexcol, "neon": glow, "studs": studs, "tris": tris,
                                  "texture": os.path.relpath(tex, out_dir), "over_limit": tris > max_tris})
    for g, pv in pivots.items():   # joint markers (tiny cubes) - Roblox keeps their world position
        pm = bpy.data.meshes.new(f"{name}_Pivot_{g}"); bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.05); bmesh.ops.translate(bm, verts=bm.verts, vec=(pv - off) * k)
        bm.to_mesh(pm); bm.free(); ob = bpy.data.objects.new(pm.name, pm); tmp_coll.objects.link(ob); objs.append(ob)
        manifest["pivots"][g] = ob.name
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs: ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    fbx = os.path.join(out_dir, f"{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True, use_mesh_modifiers=False)
    with open(os.path.join(out_dir, f"{name}_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    for ob in objs:
        me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    for em, _ in mats.values(): bpy.data.materials.remove(em)
    bpy.data.collections.remove(tmp_coll)
    return fbx, manifest
