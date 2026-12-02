"""blocky_parts.py - free-form building blocks on top of blocky_kit (proven on the Hydra).

Use these when a concept shows CHAMFERED blocks, overlapping plates or wedge-shaped heads instead of plain boxes:
    FPart       Part with a local frame: build a head once in its own coordinates, place it 5 times (yaw/pitch/scale)
    hexa        wedge / plate from 8 corner points        slab    symmetric wedge along Y (snouts, jaws, skulls)
    chunk       limb segment with chamfered corners        barrel  body mass made of courses of plates (not a random cloud)
    horn        curved horn/claw from points               spike_dir / bar   spike along a direction / flat strip on a surface
    resample    smooth path -> n equal segments            polyline   curve(0..1) through points by arc length
Face winding is corrected automatically (the ink outline needs outward normals).
"""
import math, random
from mathutils import Vector, Matrix, Euler
from blocky_kit import Part, _rot_to

V = Vector
STUD = 0.2            # stud cell of the materials used with these shapes (stud_mat(cell=STUD, stud=0.4, contrast=0.5))

class FPart(Part):
    """base = fixed offset (e.g. the plate floor), applied to pivot and geometry; frame = local coordinate system."""
    def __init__(self, name, pivot=(0, 0, 0), parent=None, base=None, **k):
        self.base = base or Matrix.Identity(4); self.frame = Matrix.Identity(4)
        super().__init__(name, self.base @ Vector(pivot), parent, **k)
    def _m(self): return Matrix.Translation(-self.pivot) @ self.base @ self.frame
    def _xf(self, loc, rot): return self._m() @ Matrix.Translation(Vector(loc)) @ Euler([math.radians(r) for r in rot], 'XYZ').to_matrix().to_4x4()

def _face(part, co, mat, centre):
    """Face from world-ish points with outward winding and a UV that starts in the corner (studs sit like on a box)."""
    n = Vector()
    for i in range(1, len(co) - 1): n += (co[i] - co[0]).cross(co[i + 1] - co[0])
    if n.length < 1e-10: return
    if n.dot(sum(co, Vector()) / len(co) - centre) < 0: co = co[::-1]; n = -n
    n.normalize(); u = co[1] - co[0]
    if u.length < 1e-5: u = co[2] - co[1]
    u.normalize(); v = n.cross(u); uv = [(p.dot(u), p.dot(v)) for p in co]; a, b = min(x for x, _ in uv), min(y for _, y in uv)
    w = max(x for x, _ in uv) - a; h = max(y for _, y in uv) - b                                # centre whole studs on the face
    small = min(w, h) < STUD * 0.55                                     # too small for a whole stud: plain colour
    ou, ov = [(STUD * max(1, round(s / STUD)) - s) / 2 for s in (w, h)]
    f = part.bm.faces.new([part.bm.verts.new(p) for p in co]); f.material_index = part._mi(mat)
    for l, (x, y) in zip(f.loops, uv): l[part.uv].uv = (0, 0) if small else (x - a + ou, y - b + ov)

def _tf(part, pts):
    m = part._m() if isinstance(part, FPart) else Matrix.Translation(-part.pivot)
    return [m @ Vector(p) for p in pts]

def hexa(part, bottom, top, mat):
    """Convex block from two quads (same corner order)."""
    b, t = _tf(part, bottom), _tf(part, top); c = sum(b + t, Vector()) / 8
    _face(part, b, mat, c); _face(part, t, mat, c)
    for i in range(4): j = (i + 1) % 4; _face(part, [b[i], b[j], t[j], t[i]], mat, c)

def slab(part, a, b, mat, x0=0.0, x1=0.0):
    """Wedge along Y between two cross-sections (y, width, z_bottom, z_top); x0/x1 = sideways centre of each."""
    q = lambda s, x: [(x - s[1] / 2, s[0], s[2]), (x + s[1] / 2, s[0], s[2]), (x + s[1] / 2, s[0], s[3]), (x - s[1] / 2, s[0], s[3])]
    hexa(part, q(a, x0), q(b, x1), mat)

def chunk(part, a, b, front, w0, t0, w1, t1, mat, ch=0.24):
    """Block segment a -> b with chamfered long edges. front = direction the flat front faces; w = width, t = depth (start, end)."""
    a, b = Vector(a), Vector(b); u = (b - a).normalized(); f = Vector(front); f = f - u * f.dot(u)
    if f.length < 1e-3: f = Vector((0, 0, 1)) - u * u.z
    f.normalize(); s = u.cross(f)
    def ring(c, w, t):
        x, y, k = w / 2, t / 2, min(w, t) * ch
        return _tf(part, [c + s * p + f * q for p, q in ((-x + k, -y), (x - k, -y), (x, -y + k), (x, y - k), (x - k, y), (-x + k, y), (-x, y - k), (-x, -y + k))])
    r0, r1 = ring(a, w0, t0), ring(b, w1, t1); c = sum(r0 + r1, Vector()) / 16
    _face(part, r0, mat, c); _face(part, r1, mat, c)
    for i in range(8): j = (i + 1) % 8; _face(part, [r0[i], r0[j], r1[j], r1[i]], mat, c)

def barrel(part, rings, n, mat_fn, core_mat, phase=0.0, flare=0.0, gap=0.012, thick=0.16, seed=1, jitter=0.012, cap=None):
    """Body mass from courses of plates (like masonry) around a dark core. rings = [(centre, axis_u, axis_v, ru, rv), ...];
    mat_fn(course, angle_deg) -> material (belly plates!). flare > 0: start of every course stands out over the previous one."""
    rnd = random.Random(seed)
    P = lambda r, a, k: r[0] + r[1] * (r[3] * k * math.cos(a)) + r[2] * (r[4] * k * math.sin(a))
    for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
        ax = (r1[0] - r0[0]); L = max(ax.length, 1e-4); off = phase + (180.0 / n if i % 2 else 0)
        for j in range(n):
            a0, a1 = math.radians(off + 360.0 * j / n), math.radians(off + 360.0 * (j + 1) / n); g = gap / max(r0[3], r1[3], 0.05) / 2
            a0 += g; a1 -= g; mid = (math.degrees((a0 + a1) / 2) + 180) % 360 - 180; k = 1 + rnd.uniform(-jitter, jitter); e = ax * (gap / L / 2)
            f0, f1 = k * (1 + max(flare, 0)), k * (1 + max(-flare, 0)); th = 1 - thick
            hexa(part, [P(r0, a0, th) + e, P(r0, a1, th) + e, P(r1, a1, th) - e, P(r1, a0, th) - e],
                 [P(r0, a0, f0) + e, P(r0, a1, f0) + e, P(r1, a1, f1) - e, P(r1, a0, f1) - e], mat_fn(i, mid))
        ring = [_tf(part, [P(r, math.radians(360.0 * j / n), 0.93) for j in range(n)]) for r in (r0, r1)]; c = sum(ring[0] + ring[1], Vector()) / (2 * n)
        _face(part, ring[0], core_mat, c); _face(part, ring[1], core_mat, c)
        for j in range(n): q = (j + 1) % n; _face(part, [ring[0][j], ring[0][q], ring[1][q], ring[1][j]], core_mat, c)
    if cap is not None:                                                   # closing plate at the end of the last course
        r = rings[-1]; ax = (r[0] - rings[-2][0]).normalized() * thick * max(r[3], r[4]) * 0.5; q = [P(r, math.radians(phase + 360.0 * j / n), 0.96) for j in range(n)]
        lo, hi = _tf(part, q), _tf(part, [r[0] + (x - r[0]) * 0.72 + ax for x in q]); c = sum(lo + hi, Vector()) / (2 * n)
        _face(part, hi, cap, c); _face(part, lo, cap, c)
        for j in range(n): k = (j + 1) % n; _face(part, [lo[j], lo[k], hi[k], hi[j]], cap, c)

def spike_dir(part, base, d, r, h, mat, sides=4):
    part.spike(r, h, Vector(base), mat, _rot_to(d), sides=sides)

def horn(part, pts, r0, mat, sides=6, step=1.17):
    """Curved horn / claw through the points: one faceted piece per section (each starts a little wider = visible joints), pointed end."""
    pts = [Vector(p) for p in pts]; n = len(pts) - 1; R = lambda i: r0 * (1 - 0.85 * (i / n) ** 1.15)
    for i in range(n):
        a, b = pts[i], pts[i + 1]; d = b - a; rot = _rot_to(d)
        if i < n - 1: part.prism(sides, R(i) * step, d.length * 1.08, a - d * 0.04, mat, rot, top_radius=R(i + 1))
        else: part.spike(R(i) * step, d.length, a - d * 0.04, mat, rot, sides=sides, phase=0.0)

def bar(part, p, q, n, w, th, mat):
    """Flat strip p -> q lying on a surface with normal n (cracks, veins, trims); ends overlap so corners close."""
    p, q, n = Vector(p), Vector(q), Vector(n).normalized(); d = q - p
    if d.length < 1e-4: return
    u = d.normalized(); s = n.cross(u).normalized() * (w / 2); e = u * (w * 0.35); t = n * (th / 2)
    quad = [p - e - s, q + e - s, q + e + s, p - e + s]
    hexa(part, [x - t for x in quad], [x + t for x in quad], mat)

def polyline(pts):
    """Function v (0..1) -> point on the polyline by arc length."""
    pts = [Vector(p) for p in pts]; L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    def f(v):
        s = max(0.0, min(1.0, v)) * L[-1]
        for i in range(len(pts) - 1):
            if s <= L[i + 1] + 1e-9: return pts[i] + (pts[i + 1] - pts[i]) * ((s - L[i]) / max(L[i + 1] - L[i], 1e-9))
        return pts[-1].copy()
    return f

def resample(pts, n, fine=24):
    """Smooth (Catmull-Rom) path through pts -> n + 1 points with equal spacing."""
    p = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(fine):
            t = k / fine; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    f = polyline(out + [pts[-1]]); return [f(i / n) for i in range(n + 1)]

# ---- added with the Walhai
def loft(q, rings, mat, caps=True):
    """Closed shell through rings of points with the same count."""
    r = [_tf(q, x) for x in rings]; n = len(r[0]); mid = [sum(x, Vector()) / n for x in r]
    for i in range(len(r) - 1):
        c = (mid[i] + mid[i + 1]) / 2
        for j in range(n): k = (j + 1) % n; _face(q, [r[i][j], r[i][k], r[i + 1][k], r[i + 1][j]], mat(j) if callable(mat) else mat, c)
    if caps:
        c = sum(mid, Vector()) / len(mid); m = mat(0) if callable(mat) else mat
        _face(q, r[0], m, c); _face(q, r[-1], m, c)

def gem(q, base, d, r, h, mats, flat=1.0, sides=6, turn=0.5, waist=0.34):
    """Big clean crystal: narrow foot, widest at `waist`, long point; facets alternate through `mats` (light, mid, dark)."""
    b, d = Vector(base), Vector(d).normalized(); s = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized(); u = d.cross(s)
    ring = lambda t, k: [b + d * h * t + (s * math.cos(a) * flat + u * math.sin(a)) * r * k for a in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    loft(q, [ring(-0.06, 0.62), ring(waist, 1.0), ring(1.0, 0.03)], lambda j: mats[j % len(mats)])

def trident(q, c, u, v, n, s, mat):
    """Glowing trident on a plane (centre c, right u, up v, normal n), s = height."""
    c, u, v, n = Vector(c), Vector(u).normalized(), Vector(v).normalized(), Vector(n).normalized(); f = lambda a, b: c + (u * a + v * b) * s
    line = lambda pts, w=0.085: [bar(q, f(*a), f(*b), n, w * s, 0.016, mat) for a, b in zip(pts, pts[1:])]
    line([(0, -0.5), (0, 0.3)]); line([(0, -0.22), (-0.2, -0.17), (-0.31, -0.04), (-0.31, 0.16)]); line([(0, -0.22), (0.2, -0.17), (0.31, -0.04), (0.31, 0.16)])
    for x, y, k in ((0, 0.3, 1.0), (-0.31, 0.14, 0.85), (0.31, 0.14, 0.85)):
        t = [f(x - 0.11 * k, y), f(x + 0.11 * k, y), f(x + 0.008, y + 0.2 * k), f(x - 0.008, y + 0.2 * k)]
        hexa(q, [p - n * 0.008 for p in t], [p + n * 0.008 for p in t], mat)

def snowflake(q, c, u, v, n, r, mat, th=0.03, w=0.1):
    """Six-armed snowflake on a plane (centre c, right u, up v, normal n), r = radius; two pairs of branches per arm."""
    c, v, n = Vector(c), Vector(v).normalized(), Vector(n).normalized(); u = v.cross(n)
    f = lambda a, d, s=0.0: c + (u * math.cos(a) + v * math.sin(a)) * d * r + (v * math.cos(a) - u * math.sin(a)) * s * r
    for k in range(6):
        a = math.pi * (k / 3 + 0.5); bar(q, f(a, 0.0), f(a, 0.97), n, w * r, th, mat)
        for d, e in ((0.42, 0.24), (0.7, 0.3)):
            for s in (1, -1): bar(q, f(a, d), f(a, d + e * 0.85, s * e), n, w * r * 0.88, th * 0.96, mat)

def finish_edges(part, mats, edge_mat, width=0.012):
    """finish() + light edge highlights: blocks made of `mats` (e.g. the main colour) stay in the part, their bevel faces get
    `edge_mat`; all other blocks move to a child object <name>_Trim with the normal bevel. Dark figures read much better."""
    import bmesh
    idx = {i for i, m in enumerate(part.mats) if m in mats}; rest = [f for f in part.bm.faces if f.material_index not in idx]
    if not idx or len(rest) == len(part.bm.faces): return part.finish()
    t = None
    if rest:
        t = Part(part.name + "_Trim", part.pivot, part, outline=part.outline, bevel=part.bevel); t.bm.free(); t.bm = part.bm.copy(); t.mats = list(part.mats)
        bmesh.ops.delete(part.bm, geom=rest, context='FACES'); bmesh.ops.delete(t.bm, geom=[f for f in t.bm.faces if f.material_index in idx], context='FACES')
    part.mats.append(edge_mat); e = len(part.mats) - 1; ob = part.finish(); b = ob.modifiers.get("BK_Bevel")        # edge slot BEFORE the outline slot (material_offset points to the last slot)
    if b: b.width = width; b.material = e
    if t: t.finish()
    return ob

# ---- added with the Kristallhai
def leaf(q, base, tip, w, n, th, mats, bend=0.0, rim=0.15, root=0.62, pale=False):
    """Cut crystal blade (fin ray, dorsal fin, crest): bright rim, two-tone facets inside, raised ridge on both faces.
    w = width, th = half thickness at the ridge, n = direction the broad face looks, bend = sideways bow (part of the length),
    mats = dict(rim, deep, deep2, mid, mid2, pale) from dark to light; pale=True: bright point. Closed solid, so the outline stays clean."""
    b, t = Vector(base), Vector(tip); L = (t - b).length; u = (t - b) / L; n = Vector(n); n = (n - u * n.dot(u)).normalized(); v = n.cross(u)
    T, K = (0.0, 0.2, 0.48, 0.76), (root, 1.0, 0.86, 0.48); c = lambda x: b + u * (L * x) + v * (bend * L * 4 * x * (1 - x)); r = rim * w
    P = lambda i, s, off, h: c(T[i]) + v * (s * (w / 2 * K[i] - off)) + n * h
    e, m = th * 0.16, th * 0.66; zi = [m * x for x in (1.0, 1.0, 0.86, 0.6)]; zs = [th * x for x in (1.0, 1.0, 0.8, 0.5)]; ti = 0.76 + 0.24 * max(0.15, 1 - 2 * r / (w * 0.48))
    f = lambda co, k, o: _face(q, _tf(q, co), mats[k], _tf(q, [o])[0])
    for s in (1, -1):
        for g in (1, -1):
            for i in range(3):
                o = c((T[i] + T[i + 1]) / 2); f([P(i, s, 0, g * e), P(i + 1, s, 0, g * e), P(i + 1, s, r, g * zi[i + 1]), P(i, s, r, g * zi[i])], "pale" if pale and i == 2 else "rim", o)
                a, d = P(i, s, r, g * zi[i]), P(i + 1, s, r, g * zi[i + 1]); C0, C1 = c(T[i]) + n * g * zs[i], c(T[i + 1]) + n * g * zs[i + 1]; k = i + (s > 0); lv = ("deep", "deep2", "mid", "mid2")
                f([a, d, C1], lv[k], o); f([a, C1, C0], lv[max(k - 1, 0)], o)
            o = c(0.84); it = c(ti) + n * g * th * 0.3; f([P(3, s, 0, g * e), t + n * g * e * 0.3, it, P(3, s, r, g * zi[3])], "pale" if pale else "rim", o); f([P(3, s, r, g * zi[3]), it, c(T[3]) + n * g * zs[3]], "pale" if pale else "mid2", o)
        for i in range(3): f([P(i, s, 0, e), P(i + 1, s, 0, e), P(i + 1, s, 0, -e), P(i, s, 0, -e)], "rim", c((T[i] + T[i + 1]) / 2))
        f([P(3, s, 0, e), t + n * e * 0.3, t - n * e * 0.3, P(3, s, 0, -e)], "rim", c(0.84))
        f([P(0, s, 0, e), P(0, s, r, zi[0]), c(0) + n * zs[0], c(0) - n * zs[0], P(0, s, r, -zi[0]), P(0, s, 0, -e)], "deep", c(0.3))

# ---- added with the Kristallskorpion (version 3)
def shell(q, rings, mats, key, caps=("deep", "deep")):
    """Closed solid through rings of points; key(i, j) = material key (in mats) of the face in section i, side j."""
    r = [_tf(q, x) for x in rings]; n = len(r[0]); c = [sum(x, Vector()) / n for x in r]
    for i in range(len(r) - 1):
        for j in range(n): k = (j + 1) % n; _face(q, [r[i][j], r[i][k], r[i + 1][k], r[i + 1][j]], mats[key(i, j)], (c[i] + c[i + 1]) / 2)
    for e, i in ((0, 0), (1, -1)): _face(q, r[i], mats[caps[e]], sum(c, Vector()) / len(c))

GEM = (("mid2", "deep2", "deep", "deep", "mid", "mid2"), ("mid", "deep2", "deep2", "mid", "rim", "pale"))      # (foot, point): six facets, starting at the ridge
def cut(q, base, tip, w, n, mats, cols=GEM, waist=0.42, foot=0.66, th=0.8):
    """Cut crystal like in the concept sheets: narrow foot, widest at `waist`, long point, a ridge looks to n, light side on image left.
    Give the part light edges afterwards: bevel modifier width 0.01, angle 13 deg, material = a light glow (see kristallskorpion_build.build)."""
    b, t = Vector(base), Vector(tip); u = (t - b).normalized(); n = Vector(n); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + v.y * 0.5 > 0 else -v; r = w / 2 / 0.866
    ring = lambda x, k: [b + (t - b) * x + (n * math.cos(a) * th + v * math.sin(a)) * r * k for a in [math.pi / 3 * j for j in range(6)]]
    shell(q, [ring(0, foot), ring(waist, 1.0), ring(1.0, 0.015)], mats, lambda i, j: cols[i][j], (cols[0][2], cols[1][0]))

BLADE = (("rim", "pale", "fine"), ("mid", "mag", "hot"), ("deep", "deep2", "mag"), ("deep", "deep2", "mid"), ("deep2", "mid", "mag"), ("mid2", "rim", "pale"))
def claw(q, pts, w, th, n, mats, cols=BLADE, prof=(0.84, 1.0, 0.66, 0.015), sec=((1, 0), (0.55, 0.8), (-0.4, 1.0), (-1, 0), (-0.4, -0.9), (0.55, -0.8))):
    """Curved crystal claw / stinger / pincer along pts: light strip on the outer edge, colour steps from root to tip. The broad face lies in the plane of the
    curve (n only picks the side). Few sections (3) = clear facets, many = a boring smooth banana."""
    c = resample([Vector(p) for p in pts], len(prof) - 1); R = []; o = c[len(c) // 2] - (c[0] + c[-1]) / 2; N = (c[-1] - c[0]).cross(o); n = Vector(n); n = n if N.length < 1e-4 else N if N.dot(n) > 0 else -N
    for i, p in enumerate(c):
        u = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); f = (n - u * n.dot(u)).normalized(); v = u.cross(f); v = v if v.dot(o) > 0 else -v
        R.append([p + (v * a * w + f * b * th) / 2 * prof[i] for a, b in sec])
    shell(q, R, mats, lambda i, j: cols[j][min(i, len(cols[j]) - 1)], (cols[2][0], cols[0][-1])); return c
