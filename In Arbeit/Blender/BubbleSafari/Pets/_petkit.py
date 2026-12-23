"""Gemeinsame Bausteine der Bubble-Safari-Pets - Bauweise wie die Blockfiguren (Hirschkoenig) und der Wiesenhase:
Platten-Mauerwerk um einen dunklen Kern, Kissen-Bloecke, 3D-Augen, dicke gefaltete Blaetter, Bluetenbloecke. KEINE Plattform.

Ein Pet-Skript:  import _petkit as pk ... pk.main(NAME, WELT, ZEILE, COL, FUR, STEPS, here)
Koordinaten = Pixel des Ansichten-Blatts (100 px = 1 BU): x = Spalte - Mitte der FRONT-Box (+x = linke Seite des Tiers),
y = Spalte - Mitte der SIDE-Box (minus = vorne), z = Boden - Zeile. Das Tier schaut nach -Y.
Masse holen: python ../../_Skripte/pet_mass.py <welt> <zeile> [bild.png]
"""
import sys, os, math, random, importlib
KIT_DIR = r"C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/_Skill/blocky-figure-skills/stud-style/scripts"
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import concept_tools as ct; importlib.reload(ct)
bk.WELD = True
from mathutils import Vector, Matrix
V = Vector
PETS = os.path.dirname(os.path.abspath(__file__))
NAME = "Pet"; M, P, D = {}, {}, {}

BASE_COL = dict(ink="#24100A", rim="#3A1A0E", eye="#1C0A05", iris="#7A4020", shine="#FFFFFF", leaf="#62A534", leaf2="#43861F",
                leafl="#7DBD45", yolk="#FFD23A", yolk2="#F2B51E", petal="#FFFFFF", petal2="#F1ECE8", fpink="#F58BB5", fpink2="#FFB6D0",
                lila="#B27BE0", lila2="#D3A6F2", edge="#FFFFFF")

# ---------------------------------------------------------------- basics
def p3(x, y, z): return V((x / 100, y / 100, z / 100))
def part(key, pivot, parent=None):
    """Part + decal part (lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent))
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]
GLOW = {}
LIGHT_GLOW = 0.5          # light crystal facet ("cy_l") glows half as strong - keeps the facets readable
EXPOSURE = 0.45           # renders were ~25 % darker than the concept sheets (pet_farben.py)
EDGE_MIX = 0.5            # edge highlight = halfway between the main fur colour and "edge" (no white grout lines)
def materials(col):
    """GLOW = {key: strength}: these colours become emissive (crystals, ice, glowing eyes)."""
    c = dict(BASE_COL); c.update(col)
    for k, v in c.items():
        if k in GLOW: M[k] = bk.glow_mat(f"{NAME}_{k}", bk.hex2lin(v), GLOW[k] * (LIGHT_GLOW if k.endswith("_l") else 1.0)); continue
        white = min(int(v[i:i + 2], 16) for i in (1, 3, 5)) > 205 and k not in ("shine", "edge")
        M[k] = bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(v), studs=False, rough=0.25 if k in ("eye", "shine", "nose", "gold", "gold2") else 0.9 if white else 0.6)
        if white:                                              # matte whites: no grey sheen (wool, snow, bellies)
            bs = next(n for n in M[k].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            try: bs.inputs["Specular IOR Level"].default_value = 0.08
            except KeyError: pass
sg = lambda v, e: math.copysign(abs(v) ** e, v)
def lerp(t, x):
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]
def mix(main, light, dark, extra=None):
    """Plate colours: mostly main, ~14 % darker, ~18 % lighter (more on top with lit=True), optional 4th tone `extra` ~8 %.
    Random per plate (hash of i, j) - no diagonal or checkerboard pattern."""
    def f(i, j, lit=False):
        r = random.Random(i * 7919 + j * 104729 + 17).random()
        if r < 0.14: return M[dark]
        if extra and r > 0.92: return M[extra]
        return M[light] if r < (0.46 if lit else 0.32) else M[main]
    return f
def ang(j, n): return 360 / n * (j + 0.5)

# ---------------------------------------------------------------- masses
RELIEF, TILT = 1.6, 0.07   # px outward offset per plate (random 0..RELIEF), tilt (tan, ~4 deg) - concept blocks are not one smooth shell
def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, seed=1, jit=0.026, wide=(1,), relief=None):
    """Masonry of separate chunky plates over closed rings of points (world) + dark core. mat(i, j).
    relief: px each plate sticks out (random) + small tilt; None = RELIEF."""
    rnd = random.Random(seed); c = [sum(r, V()) / len(r) for r in R]; n = len(R[0]); rl = (RELIEF if relief is None else relief) / 100
    for i in range(len(R) - 1):
        j = rnd.randint(0, 1) if len(wide) > 1 else 0; end = n + j
        while j < end:
            w = min(rnd.choice(wide), end - j); J = [(j + t) % n for t in range(w + 1)]; o = [R[i][t] for t in J] + [R[i + 1][t] for t in J[::-1]]
            m = sum(o, V()) / len(o); f = 1 + rnd.uniform(-jit, jit); cc = [c[i]] * (w + 1) + [c[i + 1]] * (w + 1)
            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]
            if rl:
                mc = sum(cc, V()) / len(cc); nn = (m - mc).normalized(); h = rnd.uniform(0, rl); tv = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * TILT
                hi = [a + nn * max(0.0, h + (a - m).dot(tv)) for a in hi]
            if w == 1: bp.hexa(q, lo, hi, mat(i, j % n))
            else: bp.loft(q, [lo, hi], mat(i, j % n))
            j += w
    if core: bp.loft(q, [[x + (a - x) * core for a in r] for r, x in zip(R, c)], M["ink"])

def cap(q, ring, d, mat, k=0.55):
    """Closing plate on the end of a skin: ring -> smaller ring moved by d (px vector)."""
    c = sum(ring, V()) / len(ring); bp.loft(q, [ring, [c + (x - c) * k + p3(*d) for x in ring]], mat)

def zbody(q, T, mat, n=20, ex=0.72, seed=1, wide=(1, 2, 2), top=None, bottom=None):
    """Upright mass from horizontal rings. T = ((z, y_front, y_back, half_width[, centre_x]), ...); top/bottom = cap material key."""
    def pt(row, a):
        z, yf, yb, rx = row[:4]; cx = row[4] if len(row) > 4 else 0; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return p3(cx + sg(c, ex) * rx, (yf + yb) / 2 + sg(s, ex) * (yb - yf) / 2, z)
    R = [[pt(r, ang(j, n)) for j in range(n)] for r in T]
    skin(q, R, mat, seed=seed, wide=wide)
    if top: cap(q, R[-1], (0, 0, 3), M[top])
    if bottom: cap(q, R[0], (0, 0, -2), M[bottom], 0.8)
    return R

def ybody(q, T, mat, n=18, ex=0.72, seed=1, wide=(1, 2, 2), front=None, back=None):
    """Lying / four-legged mass from rings along y. T = ((y, z_bottom, z_top, half_width[, centre_x]), ...) from front to back.
    Ring angle 0 = its left side, 90 = top, 270 = belly."""
    def pt(row, a):
        y, zb, zt, rx = row[:4]; cx = row[4] if len(row) > 4 else 0; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return p3(cx + sg(c, ex) * rx, y, (zb + zt) / 2 + sg(s, ex) * (zt - zb) / 2)
    R = [[pt(r, ang(j, n)) for j in range(n)] for r in T]
    skin(q, R, mat, seed=seed, wide=wide)
    if front: cap(q, R[0], (0, -3, 0), M[front])
    if back: cap(q, R[-1], (0, 3, 0), M[back])
    return R

def frame(n, up=V((0, 0, 1))):
    n = V(n).normalized(); u = V(up) - n * V(up).dot(n)
    if u.length < 1e-4: u = V((0, 1, 0)) - n * n.y
    u.normalize(); return n, u, u.cross(n)          # normal, up, side (= image right when n faces the viewer)
def oct_pts(c, s, u, rx, ru, ch=0.32):
    return [c + s * (x * rx) + u * (z * ru) for x, z in ((-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch), (-1, -1 + ch))]
def pillow(q, c, r, mat, n=(0, -1, 0), up=(0, 0, 1), ch=0.32, taper=0.78):
    """Chunky rounded block: centre c (px), radii r = (side, depth along n, up) px; the faces at both ends are a little smaller."""
    n, u, s = frame(n, up); C = p3(*c); rx, ry, rz = (v / 100 for v in r)
    bp.loft(q, [oct_pts(C + n * (ry * k), s, u, rx * f, rz * f, ch) for k, f in ((-1, taper), (-0.55, 1.0), (0.55, 1.0), (1, taper))], mat)
def limb(q, pts, mat, ch=0.3, up=(0, 1, 0)):
    """Chunky leg / neck / tail: octagon sections through (x, y, z, half_width[, half_depth]) px."""
    C = [p3(*p[:3]) for p in pts]; R = []
    for i, c in enumerate(C):
        u = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); n, uu, s = frame(u, V(up) if abs(u.dot(V(up))) < 0.9 else V((1, 0, 0)))
        rx = pts[i][3] / 100; rz = (pts[i][4] if len(pts[i]) > 4 else pts[i][3]) / 100; R.append(oct_pts(c, s, uu, rx, rz, ch))
    bp.loft(q, R, mat)
def line(d, pts, w=2.0, th=1.4, n=(0, -1, 0), key="ink"):
    for a, b in zip(pts, pts[1:]): bp.bar(d, p3(*a), p3(*b), V(n), w / 100, th / 100, M[key])
def toes(d, x, y, z0, z1, gaps=(-5, 5), n=(0, -1, 0)):
    for dx in gaps: line(d, [(x + dx, y, z0), (x + dx, y + 0.6 * n[1], z1)], 1.8, 1.2, n)

# ---------------------------------------------------------------- face
def eye(q, c, n, rx=10.5, rz=15.0, cols=("rim", "eye", "iris", "shine"), shine=True, iris=True, e0=-0.08):
    """3D eye on a face: rim, dark ball, brown lower iris, raised highlight (image-left) + small dot. c px, n outward."""
    n, u, sd = frame(n); C = p3(*c); E = lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + n * e
    ring = lambda ax, az, e, dx=0.0, dz=0.0, k=12: [E(dx + sg(math.cos(t), 0.62) * ax, dz + sg(math.sin(t), 0.62) * az, e) for t in [2 * math.pi * (i + 0.5) / k for i in range(k)]]
    rim, ball, ir, sh = cols
    bp.loft(q, [ring(rx + 2, rz + 2, e0), ring(rx + 2, rz + 2, 0.012)], M[rim])
    bp.loft(q, [ring(rx, rz, 0.0), ring(rx - 0.5, rz - 0.5, 0.024)], M[ball])
    if iris: bp.loft(q, [ring(rx * 0.7, rz * 0.33, 0.0, 0, -rz * 0.56), ring(rx * 0.66, rz * 0.3, 0.027, 0, -rz * 0.56)], M[ir])
    if shine:
        bp.loft(q, [ring(rx * 0.34, rz * 0.32, 0.02, -rx * 0.43, rz * 0.37, 8), ring(rx * 0.3, rz * 0.29, 0.036, -rx * 0.43, rz * 0.37, 8)], M[sh])
        bp.loft(q, [ring(rx * 0.16, rx * 0.16, 0.02, rx * 0.48, -rz * 0.4, 8), ring(rx * 0.14, rx * 0.14, 0.034, rx * 0.48, -rz * 0.4, 8)], M[sh])
    return E
def brow(q, E, rz, key="dark", w=14, th=5, lift=4):
    """Gentle arched brow block above an eye (E from eye())."""
    b0 = [E(-w, rz + lift, -0.06), E(0, rz + lift + 2.5, -0.06), E(w - 1, rz + lift + 1, -0.06), E(w, rz + lift + 1 + th, -0.06), E(0, rz + lift + 2.5 + th, -0.06), E(-w, rz + lift + th, -0.06)]
    nn = (E(0, 0, 1) - E(0, 0, 0)).normalized(); b1 = [x + nn * 0.075 for x in b0]
    bp.hexa(q, [b0[0], b0[1], b0[4], b0[5]], [b1[0], b1[1], b1[4], b1[5]], M[key]); bp.hexa(q, [b0[1], b0[2], b0[3], b0[4]], [b1[1], b1[2], b1[3], b1[4]], M[key])

# ---------------------------------------------------------------- plants
def leaf(q, a, b, n, w, mats, th=5.0, fold=3.0, wide=0.42, neck=0.45, shoulder=0.0):
    """Thick pointed leaf a -> b (world) with a centre fold; n = side the fold faces; w, th, fold in px; mats = (left, right) keys."""
    u = b - a; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n * (th / 100); r = n * (fold / 100)
    S = [(0.0, neck, 0.6), (wide * 0.55, 0.9, 1.0), (wide, 1.0, 1.0), (wide + (1 - wide) * 0.55, 0.55 + shoulder, 0.8), (1.0, 0.03, 0.1)]
    R = [[a + u * k - s * x - t, a + u * k + s * x - t, a + u * k + s * x, a + u * k + r * f, a + u * k - s * x] for k, x, f in S]
    bp.loft(q, R, lambda j: M[mats[0] if j in (3, 4, 0) else mats[1]])
LF = (("leaf", "leaf2"), ("leafl", "leaf"), ("leaf2", "leaf"), ("leaf", "leafl"))
def lf(q, A, B, n, w, i=0, mats=None, **k):
    """Leaf between two px points."""
    leaf(q, p3(*A), p3(*B), V(n), w, mats or LF[i % 4], **k)
def flower(q, c, n, r, kind="petal", seed=0.0, centre=("yolk", "yolk2"), th=None, leaves=False):
    """5 chunky petal blocks (thickness th px, default r * 0.3, min 3) + raised centre block, facing n (c, r in px).
    kind and kind+'2' must be colours; each petal is two-tone (light tip, darker base). leaves=True: 2 green leaves under it."""
    n, u, s = frame(n); C = p3(*c); r /= 100; k2 = kind + "2" if kind + "2" in M else kind; T = max(3.0, r * 30 if th is None else th) / 200
    for i in range(5):
        a = math.pi / 2 + seed + 2 * math.pi * i / 5; ps, pu = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        pc = C + ps * r * 0.58; pb = C + ps * r * 0.3
        bp.loft(q, [oct_pts(pc - n * T, pu, ps, r * 0.36, r * 0.42, 0.4), oct_pts(pc + n * T, pu, ps, r * 0.33, r * 0.39, 0.4)], M[kind])
        bp.loft(q, [oct_pts(pb - n * T * 0.6, pu, ps, r * 0.26, r * 0.2, 0.35), oct_pts(pb + n * T * 1.25, pu, ps, r * 0.24, r * 0.18, 0.35)], M[k2])
    bp.loft(q, [oct_pts(C, s, u, r * 0.28, r * 0.28, 0.3), oct_pts(C + n * (T * 2.6), s, u, r * 0.22, r * 0.22, 0.3)], lambda j: M[centre[j % 2]])
    if leaves:
        for k in (-1, 1):
            d = (s * k * 0.9 - u * 0.5).normalized(); leaf(q, C - n * T + d * r * 0.3, C - n * T + d * r * 1.45, n, r * 55, LF[(k > 0) + int(seed * 3) % 2], 3.5, 2.0)
def tuft(q, pts, seed=1, w=11.0, L=17.0):
    """Leaves along a path: pts = [(p px, direction, outward)], 2 leaves per point fanning out."""
    rnd = random.Random(seed)
    for i, (p, d, out) in enumerate(pts):
        for k in (-1, 1):
            a = p3(*p); dv = (V(d) * k + V(out) * 0.35 + V((0, 0, rnd.uniform(-0.3, 0.3)))).normalized()
            leaf(q, a - dv * 0.02, a + dv * (L + rnd.uniform(-3, 3)) / 100, V(out), w + rnd.uniform(-2, 2), LF[(i * 2 + (k > 0)) % 4], 4.5, 2.5)
def wreath(q, centre, rx, ry, z, tilt=0.0, step=15, w=12, L=18, flowers=(), seed=3, a0=0, a1=360):
    """Leaf garland on an ellipse (px) around centre (x, y); z(t) = z + tilt * sin t (back higher for tilt > 0).
    flowers = [(angle_deg, kind, r)]; angle 0 = its left, 270 = front."""
    P_ = lambda t, e=0.0: (centre[0] + math.cos(t) * (rx + e), centre[1] + math.sin(t) * (ry + e), z + tilt * math.sin(t))
    pts = []
    for a in range(a0, a1, step):
        t = math.radians(a); p, p2 = V(P_(t)), V(P_(t + 0.1)); pts.append((tuple(p), tuple((p2 - p).normalized()), (math.cos(t), math.sin(t), 0.25)))
    tuft(q, pts, seed, w, L)
    for a, kind, r in flowers:
        t = math.radians(a); flower(q, P_(t, 5), (math.cos(t), math.sin(t), 0.3), r, kind, a * 0.05)

# ---------------------------------------------------------------- build / check / run
def load_sheet(world, row):
    import numpy as np
    S = dict(np.load(os.path.join(PETS, "_scan", f"{world}.npz"))); sheet = {"path": world}
    for v in ("front", "side", "back", "top"):
        if f"{row}_{v}_m" not in S: continue                         # sheets with only FRONT | SIDE
        m = S[f"{row}_{v}_m"]; sheet[v] = {"rgb": S[f"{row}_{v}_rgb"], "mask": m, "ground": m.shape[0] - 1, "box": tuple(S[f"{row}_{v}_box"])}
    return sheet

TOP_SUN = 6.0
def score_side(sheet, out, az=90, views=("side",), basis=90):
    """Side score at the angle the concept sheet shows: az 90 = true side (its LEFT), smaller = turned towards the viewer
    (most SIDE boxes in ansichten-*.webp are drawn a little 3/4). The model roots are rotated about z for the mask only."""
    import bpy
    roots = [o for o in bpy.data.collections[f"BK_{NAME}"].all_objects if o.parent is None]
    import mathutils; ang = math.radians(basis - az); R = mathutils.Matrix.Rotation(ang, 4, "Z"); Ri = R.inverted()
    for o in roots: o.matrix_world = R @ o.matrix_world
    try: r = ct.score_views(NAME, sheet, os.path.join(out, "score_side.png" if views == ("side",) else "score.png"), views=views)
    finally:
        for o in roots: o.matrix_world = Ri @ o.matrix_world
    if az != 90 and basis == 90: print(f"SIDE measured at azimuth {az} (sheet SIDE box drawn turned towards the viewer)")
    return r

def ortho_views(out_dir, faz=0, saz=90):
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.location.copy(), cam.rotation_euler.copy(), sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y)
    lo, hi = bk.model_bounds(NAME); c = (lo + hi) / 2; s = max(hi - lo) * 1.08
    cam.data.type = "ORTHO"; cam.data.ortho_scale = s; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 720
    for v, d in (("front", _az(faz)), ("side", _az(saz)), ("back", _az(180 + faz)), ("top", V((0, 0, 1)))):
        cam.location = c + d * 10; cam.rotation_euler = (0, 0, 0) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        sun = None
        if v == "top":                                         # light from above, else heads look like hollow bowls
            ld = bpy.data.lights.new(f"{NAME}_TopSun", "SUN"); ld.energy = TOP_SUN; ld.angle = 0.6
            sun = bpy.data.objects.new(ld.name, ld); sc.collection.objects.link(sun); sun.rotation_euler = (0.25, -0.15, 0)
        bk.render_still(os.path.join(out_dir, f"{NAME}_{v}.png"))
        if sun: bpy.data.objects.remove(sun); bpy.data.lights.remove(ld)
    cam.data.type, cam.location, cam.rotation_euler, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y = old

def _az(a): return V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
def build(steps, col, fur):
    bk.begin(NAME); [x.clear() for x in (M, P, D)]; materials(col)
    cc = dict(BASE_COL); cc.update(col); a, b = cc[fur[0]], cc["edge"]
    e = "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - EDGE_MIX) + int(b[i:i + 2], 16) * EDGE_MIX) for i in (1, 3, 5))
    M["_edge"] = bk.stud_mat(f"{NAME}__edge", bk.hex2lin(e), studs=False, rough=0.6)
    for label, fn in steps: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], tuple(M[f] for f in fur), M["_edge"], 0.0045)
        if len(D[k].bm.faces): D[k].finish()
    return P

def face_view(out_dir, key="Head", pad=1.5):
    """Front close-up of the head part (orthographic) -> face.png, for the FACE box of the detail sheet."""
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.location.copy(), cam.rotation_euler.copy(), sc.render.resolution_x, sc.render.resolution_y)
    ob = bpy.data.objects.get(f"{NAME}_{key}")
    if ob is not None:
        pts = [ob.matrix_world @ V(c) for c in ob.bound_box]
        for ch in ob.children_recursive:
            if ch.type == 'MESH' and not ch.name.endswith("_Print"): pts += [ch.matrix_world @ V(c) for c in ch.bound_box]
        lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    else:
        lo, hi = bk.model_bounds(NAME); lo = V((lo.x, lo.y, lo.z + (hi.z - lo.z) * 0.5))
    c = (lo + hi) / 2; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(hi.x - lo.x, hi.z - lo.z) * pad
    sc.render.resolution_x = sc.render.resolution_y = 480; cam.location = c + V((0, -10, 0)); cam.rotation_euler = V((0, 1, 0)).to_track_quat("-Z", "Y").to_euler()
    bk.render_still(os.path.join(out_dir, "face.png"))
    cam.data.type, cam.location, cam.rotation_euler, sc.render.resolution_x, sc.render.resolution_y = old

def detail_views(out_dir, shots):
    """Close-ups for the DETAIL A / DETAIL B boxes: shots = [(target px (x, y, z), azimuth, elevation, size px), ...].
    azimuth 0 = from the front, 90 = its left side, 180 = from behind; elevation 90 = from above (front at the image bottom).
    Orthographic, size = visible width in px. -> detA.png, detB.png"""
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.data.ortho_scale, cam.location.copy(), cam.rotation_euler.copy(), sc.render.resolution_x, sc.render.resolution_y)
    sc.render.resolution_x = sc.render.resolution_y = 480; cam.data.type = "ORTHO"
    for tag, sh in zip("ABCDEFGH", shots or ()):
        if sh is None: continue
        t, az, el, size = sh; T = p3(*t); a, e = math.radians(az), math.radians(el)
        d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.data.ortho_scale = size / 100; cam.location = T + d * 10
        cam.rotation_euler = V((0, 0, math.radians(az))) if el > 89 else (-d).to_track_quat("-Z", "Y").to_euler()
        bk.render_still(os.path.join(out_dir, f"det{tag}.png"))
    cam.data.type, cam.data.ortho_scale, cam.location, cam.rotation_euler, sc.render.resolution_x, sc.render.resolution_y = old

def main(name, world, row, col, fur, steps, here, light=1.0, glow=None, side_az=90, shots=None, moves=None, gaps=False, passform=None, front_az=0):
    """Headless: blender -b --factory-startup --python <pet>_build.py -- <ABS Renders> [sheet|still|all]
    glow = {colour key: emission strength} for crystals / ice / glowing eyes.
    shots = 2 close-ups for DETAIL A / B of the detail sheet, see detail_views()."""
    global NAME
    NAME = name; GLOW.clear(); GLOW.update(glow or {})
    if "--" not in sys.argv: return
    import bpy
    a = sys.argv[sys.argv.index("--") + 1:]; out, mode = os.path.abspath(a[0]), (a[1] if len(a) > 1 else "sheet"); os.makedirs(out, exist_ok=True)
    build(steps, col, fur)
    for k, dv in (moves or {}).items():                        # fine-tuning: shift a whole part (with its children) by dv px
        ob = bpy.data.objects[f"{NAME}_{k}"]; ob.location = ob.location + V(dv) / 100
    bk.isolate(NAME)
    bk.setup_stage(NAME, "studio", light=light, azimuth=32.0, elevation=12.0, lens=70, res=1080, margin=0.92)
    bpy.context.scene.eevee.taa_render_samples = 128; bpy.context.scene.view_settings.exposure = EXPOSURE
    sheet = load_sheet(world, row)
    if gaps:                                                                      # daylight between the legs is not figure (only for pets without white fur)
        import numpy as np; keep = {v: sheet[v]["mask"].copy() for v in ("front", "side", "back") if v in sheet}
        ct.open_gaps(sheet)
        if gaps is not True:                                                      # float: only the lowest <gaps> of the figure height (keeps white jaws/teeth)
            for v, m0 in keep.items():
                h = m0.shape[0]; cut = int(h * (1 - gaps)); sheet[v]["mask"][:cut] = m0[:cut]
    if passform is not None and passform is not False and os.environ.get("PASSFORM", "1") != "0":     # pull the proportions softly onto the measured outlines
        import _passform as pf; importlib.reload(pf); pf.fit(NAME, sheet, side_az, front_az=front_az, **(passform if isinstance(passform, dict) else {}))
    if mode == "scan":                                         # which side angle does the sheet show? (90 = true side)
        for az in (-20, -10, 0, 10, 20, 30, 40): print("FSCAN", az, score_side(sheet, out, az, ("front",), 0)["front"]["iou"])
        for az in (90, 80, 70, 60, 50, 40, 30): print("SCAN", az, score_side(sheet, out, az)["side"]["iou"])
        return
    print(score_side(sheet, out, front_az, tuple(v for v in ("front", "back") if v in sheet), 0))
    print(score_side(sheet, out, side_az))
    if mode == "score": return
    print(bk.contact_sheet(NAME, os.path.join(out, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    ortho_views(out, front_az, side_az)
    open(os.path.join(out, "info.txt"), "w").write(f"{NAME} {world} {row}")
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out, "hero.png"))); face_view(out); detail_views(out, shots)
    if mode == "all":
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(here, f"{name.lower()}.blend")); print("BLEND saved")

# ---------------------------------------------------------------- fluff (wool, fur tufts) on top of a mass
def ysurf(T, y, a, e=0.0, ex=0.72):
    """Point (px) + outward normal on a ybody surface at y, ring angle a (0 = its left, 90 = top)."""
    row = lerp(T, y); zb, zt, rx = row[:3]; cx = row[3] if len(row) > 3 else 0; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (cx + sg(c, ex) * (rx + e), y, (zb + zt) / 2 + sg(s, ex) * ((zt - zb) / 2 + e)), (c, 0, s)
def zsurf(T, z, a, e=0.0, ex=0.72):
    """Point (px) + outward normal on a zbody surface at height z, angle a (0 = its left, 90 = back, 270 = front)."""
    row = lerp(T, z); yf, yb, rx = row[:3]; cx = row[3] if len(row) > 3 else 0; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (cx + sg(c, ex) * (rx + e), (yf + yb) / 2 + sg(s, ex) * ((yb - yf) / 2 + e), z), (c, s, 0)
def puffs(q, pts, r=(8, 12), keys=("wool", "wool_l"), seed=1, flat=0.7):
    """Chunky fluff blocks on surface points [(p px, normal)]."""
    rnd = random.Random(seed)
    for p, n in pts:
        rr = rnd.uniform(*r); k = keys[rnd.randrange(len(keys))]; pillow(q, p, (rr, rr * flat, rr), M[k], n, (0, 0, 1) if abs(n[2]) < 0.85 else (0, 1, 0), 0.36)
def yfront(T, x, z, ex=0.72, step=0.5):
    """First y (px, from the front) where a ybody table T covers the point (x, z) - for eyes and faces."""
    y = T[0][0]
    while y <= T[-1][0]:
        row = lerp(T, y); zb, zt, rx = row[:3]; cx = row[3] if len(row) > 3 else 0
        if rx > 0 and (abs(x - cx) / rx) ** (2 / ex) + (abs(z - (zb + zt) / 2) / max((zt - zb) / 2, 1e-3)) ** (2 / ex) <= 1: return y
        y += step
    return None
def zfront(T, x, z, ex=0.72):
    """Front y (px) of a zbody table T at (x, z)."""
    row = lerp(T, z); yf, yb, rx = row[:3]; cx = row[3] if len(row) > 3 else 0
    k = max(0.0, 1 - (abs(x - cx) / rx) ** (2 / ex)) ** (ex / 2); return (yf + yb) / 2 - (yb - yf) / 2 * k
def toadstool(q, base, n, h, r, seed=0, cap=("red", "red_d"), dot="dot", stem=("stem", "stem_l"), dots=7):
    """Fly agaric: chunky stem from base (px) along n, height h, dome cap radius r with white dot blocks."""
    n = V(n).normalized(); B = V(base); T = B + n * h; up = (0, 1, 0) if abs(n.y) < 0.8 else (1, 0, 0)
    limb(q, [tuple(B) + (r * 0.32, r * 0.32), tuple(B + n * (h * 0.6)) + (r * 0.36, r * 0.36), tuple(T) + (r * 0.3, r * 0.3)], lambda j: M[stem[j % 2]], up=up)
    nn, u, s = frame(n, up); C = p3(*T); R = r / 100
    rings = [(-0.12, 0.72), (-0.02, 1.0), (0.16, 1.02), (0.34, 0.88), (0.48, 0.6), (0.55, 0.2)]
    rr = lambda k, f: [C + nn * (R * k) + (s * math.cos(t) + u * math.sin(t)) * (R * f) for t in [2 * math.pi * (i + 0.5) / 12 for i in range(12)]]
    bp.loft(q, [rr(k, f) for k, f in rings], lambda j: M[cap[(j // 3) % 2]])
    bp.loft(q, [rr(-0.13, 0.9), rr(-0.1, 0.4)], M[stem[1]])                                # light gills under the cap
    rnd = random.Random(seed)
    for i in range(dots):                                                           # raised dot blocks, 2 sizes, on the dome side
        t = 2 * math.pi * i / dots + rnd.uniform(-0.3, 0.3); big = i % 2 == 0; rad = R * (0.74 if big else 0.6)
        p = C + nn * (R * (0.3 if big else 0.42)) + (s * math.cos(t) + u * math.sin(t)) * rad; dn = (nn * 0.9 + (s * math.cos(t) + u * math.sin(t))).normalized()
        pillow(q, tuple(p * 100), (r * (0.17 if big else 0.12), r * 0.09, r * (0.17 if big else 0.12)), M[dot], tuple(dn), tuple(nn), 0.3, 0.88)
    pillow(q, tuple((C + nn * (R * 0.55)) * 100), (r * 0.17, r * 0.08, r * 0.17), M[dot], tuple(nn), tuple(u), 0.3, 0.88)

def fur(q, pts, keys, L=(14, 20), w=(9, 12), seed=1, th=4.0):
    """Pointed fur / feather blades lying on a surface: pts = [(p px, normal, flow)], flow = direction the fur points
    (e.g. backwards and down). Thick folded blades, layered like the Hirsch fur - NOT cube puffs."""
    rnd = random.Random(seed)
    for i, (p, n, fl) in enumerate(pts):
        n = V(n).normalized(); fl = V(fl); fl = (fl - n * fl.dot(n)).normalized() if (fl - n * fl.dot(n)).length > 1e-3 else V((0, 0, -1))
        a = p3(*p) - n * 0.01; Lb = rnd.uniform(*L) / 100
        b = a + (fl * 0.9 + n * 0.35 + V((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0))).normalized() * Lb
        k = keys[rnd.randrange(len(keys))]; k2 = keys[(keys.index(k) + 1) % len(keys)]
        leaf(q, a, b, n, rnd.uniform(*w), (k, k2), th, 2.0, 0.35, 0.7)
def surf_pts(T, kind, rows, angles, flow, e=-1.0, ex=0.72, skip=None, seed=2, jit=6):
    """Surface points for fur(): kind 'y' (ybody) or 'z' (zbody); rows = y or z values; angles in degrees;
    flow(p, n) -> direction; skip(p, n) -> True to leave out (face, belly)."""
    rnd = random.Random(seed); out = []
    for i, r in enumerate(rows):
        for a in angles:
            aa = a + rnd.uniform(-jit, jit) + (jit if i % 2 else 0)
            p, n = (ysurf if kind == "y" else zsurf)(T, r, aa, e, ex)
            if skip and skip(p, n): continue
            out.append((p, n, flow(p, n)))
    return out

def garland(q, T, zf, step=15, e=3.0, ex=0.72, w=10, L=14, flowers=(), seed=3, a0=0, a1=360, out=0.35):
    """Leaf garland lying ON a zbody surface (collar, head band): zf(a) = height at ring angle a (0 = its left, 270 = front).
    flowers = [(angle, kind, r)]. Follows the real surface, so it is never buried or floating like an ellipse wreath."""
    P_ = lambda a, ee=e: zsurf(T, zf(a), a, ee, ex)
    pts = []
    for a in range(a0, a1, step):
        p, n = P_(a); p2, _ = P_(a + 4)
        pts.append((p, tuple((V(p2) - V(p)).normalized()), (n[0], n[1], out)))
    tuft(q, pts, seed, w, L)
    for a, kind, r in flowers:
        p, n = P_(a, e + 4); flower(q, p, (n[0], n[1], 0.35), r, kind, a * 0.05)

def _tframe(C, k):
    """Centre (px), side, up, tangent of a tube centreline C at fractional index k."""
    i = max(0, min(int(k), len(C) - 2)); f = k - i; a, b = V(C[i][:3]), V(C[i + 1][:3])
    c = a.lerp(b, f); r = [x + (y - x) * f for x, y in zip(C[i][3:5], C[i + 1][3:5])]
    t = (b - a).normalized(); X = V((1, 0, 0)) if abs(t.x) < 0.9 else V((0, 1, 0))
    up = X.cross(t).normalized(); side = t.cross(up).normalized(); return c, side, up, t, r

def tube_surf(C, k, a, e=0.0, ex=0.75):
    """Point (px) + outward normal on a tube at fractional index k, ring angle a (0 = side +x, 90 = 'up')."""
    c, sd, up, t, (rs, ru) = _tframe(C, k); co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
    p = c + sd * (sg(co, ex) * (rs + e)) + up * (sg(si, ex) * (ru + e)); n = (sd * co + up * si).normalized(); return tuple(p), tuple(n)

def tube(q, C, mat, n=16, ex=0.75, seed=1, wide=(1, 2, 2), cap0=None, cap1=None, sub=2):
    """Curved plated tube (tails, necks, trunks) along a centreline C = [(x, y, z, r_side, r_up)] px. Rings stand square to the
    curve, so a curling tail stays round and thick - not a stack of discs and not an upright egg. mat(i, j); sub = rings per segment."""
    K = [i / sub for i in range((len(C) - 1) * sub + 1)]
    R = [[p3(*tube_surf(C, k, ang(j, n), 0, ex)[0]) for j in range(n)] for k in K]
    skin(q, R, mat, seed=seed, wide=wide)
    if cap0: cap(q, R[0], tuple(-V(_tframe(C, 0)[3]) * 3), M[cap0])
    if cap1: cap(q, R[-1], tuple(V(_tframe(C, len(C) - 1.001)[3]) * 3), M[cap1])
    return R

def disc(q, c, n, r, th, mat, up=(0, 0, 1), k=16, sq=1.0, ch=0.25):
    """Thick round disc (ears, lily pads, shields): centre c px, facing n, radius r px (sq = up/side ratio), thickness th px,
    chamfered rim. Round from every side - never a flat card seen edge-on."""
    n, u, s = frame(n, up); C = p3(*c); R = r / 100; T = th / 200
    ring = lambda f, e: [C + n * e + (s * math.cos(t) + u * math.sin(t) * sq) * (R * f) for t in [2 * math.pi * (i + 0.5) / k for i in range(k)]]
    bp.loft(q, [ring(1 - ch, -T), ring(1, -T * 0.4), ring(1, T * 0.4), ring(1 - ch, T)], mat)

def moss(q, pts, seed=1, size=(7, 11), keys=("moss", "moss_l", "moss_d"), stack=0.45):
    """Blocky moss cushions: small stepped cubes on surface points [(p px, normal)], some stacked - like the concept moss,
    not a carpet of leaves."""
    rnd = random.Random(seed)
    for p, n in pts:
        n = V(n).normalized(); r = rnd.uniform(*size); k = keys[rnd.randrange(len(keys))]; up = (0, 0, 1) if abs(n.z) < 0.85 else (0, 1, 0)
        pillow(q, tuple(V(p) + n * (r * 0.3)), (r, r * 0.8, r), M[k], tuple(n), up, 0.22, 0.92)
        if rnd.random() < stack:
            o = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))); o -= n * o.dot(n)
            pillow(q, tuple(V(p) + n * (r * 1.2) + o * r * 0.4), (r * 0.6, r * 0.55, r * 0.6), M[keys[(keys.index(k) + 1) % len(keys)]], tuple(n), up, 0.22, 0.92)

def plates(q, T, rings, mat, e=1.0, ex=0.72, th=7.0, seed=1, tilt=0.35, top=None):
    """Shell scutes: separate raised slabs on a zbody (turtles). rings = [(z, count, offset_deg, r_side, r_up)];
    mat(ring, k) -> material. Each slab has its own edge + relief - no checkerboard, no stripes. Returns [(p, n, up, r)]."""
    rnd = random.Random(seed); out = []
    for ri, (z, cnt, off, rs, ru) in enumerate(rings):
        for k in range(cnt):
            a = off + 360 * k / cnt + rnd.uniform(-3, 3); p, n = zsurf(T, z, a, e + th * 0.4, ex)
            nn = V((n[0], n[1], tilt + ri * 0.25)).normalized(); up = V((0, 0, 1)) - nn * nn.z; up = up.normalized() if up.length > 1e-3 else V((0, 1, 0))
            pillow(q, p, (rs, th, ru), mat(ri, k), tuple(nn), tuple(up), 0.3, 0.86); out.append((p, tuple(nn), tuple(up), rs))
    if top:
        z = T[-1][0]; row = lerp(T, z); c = (row[3] if len(row) > 3 else 0, (row[0] + row[1]) / 2, z + th * 0.3)
        pillow(q, c, (top, th, top), mat(len(rings), 0), (0, 0, 1), (0, 1, 0), 0.3, 0.86); out.append((c, (0, 0, 1), (0, 1, 0), top))
    return out


# ================================================================ Runde 3 (DETAILPLAN.md Phase 1): neue Bausteine
def box(q, c, s, u, n, hs, hu, hn, mat, taper=1.0):
    """Block centred at c (world) with half sizes along side s, up u, normal n (BU); taper < 1 shrinks the +n face."""
    lo = [c - n * hn + s * (x * hs) + u * (z * hu) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [c + n * hn + s * (x * hs * taper) + u * (z * hu * taper) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bp.hexa(q, lo, hi, mat)

EAR_SHAPE = ((0.0, 0.62), (0.15, 0.9), (0.35, 1.0), (0.55, 0.97), (0.72, 0.84), (0.86, 0.62), (0.95, 0.38), (1.0, 0.18))
def ohr(q, base, tip, n, w, th, rim, inner=None, rows=9, shape=EAR_SHAPE, step=3.0, tip_key=None, tip_from=0.8, tufts=None, seed=1, rimw=0.22):
    """Ear from stacked block rows with a stepped outline (concept pixel edges, NOT a smooth card):
    base/tip px, n = direction the inner side faces, w = max width px, th = thickness px (>= 8: never a stick in 3/4).
    rim = (key, key2) outer colours; inner = (dark edge, mid, light centre) keys of the inner side (gradient, light in the middle);
    tip_key = dark tip colour from tip_from (0..1); tufts = key: cream fur tufts along the inner edge (fennec)."""
    rnd = random.Random(seed); A, B = p3(*base), p3(*tip); L = (B - A).length; ua = (B - A) / L; nn = V(n) - ua * V(n).dot(ua); nn.normalize(); sd = ua.cross(nn)
    wf = lambda t: next((a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(shape, shape[1:]) if t <= b[0]), shape[-1][1])
    hl = L / rows / 2; T = th / 200
    for i in range(rows):
        t = (i + 0.5) / rows; hw = round(w * wf(t) / 2 / step) * step / 100 + rnd.choice((0, 0, step / 200)); c = A + ua * (L * t) + sd * rnd.uniform(-0.004, 0.004)
        rk = tip_key if tip_key and t >= tip_from else rim[i % len(rim)]
        ks = max(1, round(hw * 200 / 11)) if DICHTE else 1
        for kk in range(ks): box(q, c + sd * (hw * (2 * (kk + 0.5) / ks - 1)) + nn * (rnd.uniform(0, 0.012) if ks > 1 else 0), sd, ua, nn, hw / ks * (0.97 if ks > 1 else 1), hl * (0.97 if ks > 1 else 1.02), T, nuance(M[rk], rnd.random()))
        if inner and t < 0.9 and not (tip_key and t >= tip_from):
            iw = hw * (1 - rimw * 2) * (0.9 if t > 0.75 else 1.0)
            if iw > 0.01:
                box(q, c + nn * (T + 0.006), sd, ua, nn, iw, hl * 0.98, 0.008, M[inner[0]])                              # dark inner edge
                box(q, c + nn * (T + 0.014), sd, ua, nn, iw * 0.8, hl * 0.98, 0.006, M[inner[1]])                         # mid
                lc = math.sin(math.pi * min(1.0, max(0.0, (t - 0.05) / 0.75)))                                           # light centre, widest low-mid
                if lc > 0.25: box(q, c + nn * (T + 0.02), sd, ua, nn, iw * 0.62 * lc, hl * 0.98, 0.005, M[inner[2]])
        if tufts and 0.1 < t < 0.72 and i % 2 == 0:                              # cream fur blades from the inner edge, pointing up-inward
            for k in (-1, 1):
                a0 = c + nn * (T + 0.012) + sd * (k * hw * (1 - rimw * 1.6)); leaf(q, a0, a0 - sd * (k * hw * 0.35) + ua * (hl * 3.4), nn, hw * 38, (tufts, tufts), 2.5, 1.0, 0.3, 0.6)

def pfote(q, c, w, d, h, keys, toes=3, toe=None, claw=None, claw_len=0.0, fwd=(0, -1, 0)):
    """Paw: chunky pad block (c px, half sizes w, d, h px) + `toes` separate toe blocks in front (lighter `keys[1]`) +
    optional claws (key) sticking out claw_len px. keys = (paw, toe)."""
    f = V(fwd).normalized(); up = V((0, 0, 1)); sd = f.cross(up).normalized(); C = p3(*c)
    pillow(q, c, (w, d, h), lambda j: M[keys[0]], tuple(f), (0, 0, 1), 0.3)
    tw = toe or (w * 2 / toes * 0.4)
    for k in range(toes):
        x = (k - (toes - 1) / 2) * (w * 2 / toes) * 0.98 / 100; p = C + sd * x + f * (d / 100) - up * (h * 0.25 / 100)
        box(q, p + f * (tw * 0.5 / 100), sd, up, f, tw * 0.92 / 100, h * 0.7 / 100, tw * 0.8 / 100, M[keys[1]], 0.85)
        if claw:                                                                 # stubby tapering claw block, not a stick
            a, b = p + f * (tw * 1.1 / 100) - up * (h * 0.2 / 100), p + f * ((tw * 1.1 + claw_len) / 100) - up * (h * 0.62 / 100)
            bp.chunk(q, a, b, up, tw * 1.3 / 100, tw * 0.9 / 100, tw * 0.75 / 100, tw * 0.4 / 100, M[claw], 0.3)

def auge_gelb(q, c, n, rx=10.0, rz=10.0, cols=("ink", "yel", "eye", "shine"), pupil=(0.3, 0.48), e0=-0.06):
    """Concept 'yellow eye' (toads, frogs, ducks, owls, desert): THIN dark rim, yellow iris, black square pupil, one white
    highlight top image-left. Not a thick goggle ring. Returns E like eye()."""
    n, u, sd = frame(n); C = p3(*c); E = lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + n * e
    sq = lambda ax, az, e, dx=0.0, dz=0.0, ch=0.28: [E(dx + x * ax, dz + z * az, e) for x, z in ((-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch), (-1, -1 + ch))]
    rim, iris, pup, sh = cols
    bp.loft(q, [sq(rx + 1.2, rz + 1.2, e0), sq(rx + 1.2, rz + 1.2, 0.01)], M[rim])
    bp.loft(q, [sq(rx, rz, 0.0), sq(rx - 0.4, rz - 0.4, 0.02)], M[iris])
    bp.loft(q, [sq(rx * pupil[0], rz * pupil[1], 0.0, 0, -rz * 0.05, 0.15), sq(rx * pupil[0] * 0.95, rz * pupil[1] * 0.95, 0.03, 0, -rz * 0.05, 0.15)], M[pup])
    bp.loft(q, [sq(rx * 0.24, rz * 0.24, 0.02, -rx * 0.42, rz * 0.4, 0.3), sq(rx * 0.21, rz * 0.21, 0.04, -rx * 0.42, rz * 0.4, 0.3)], M[sh])
    return E

def braue(q, E, rx, rz, key, s, w=None, th=4.5, lift=3.0, drop=7.0, depth=0.06):
    """Stern wedge brow above an eye (E from eye()/auge_gelb()): high and thin outside, low and thick at the nose.
    s = +1 for its LEFT eye, -1 for its right eye. Colour = dark tone of the fur (owl / arctic fox: light!)."""
    w = w or rx * 1.25; i = -s; z0 = rz + lift
    pts = [(i * w, z0 - drop * 0.35), (-i * w, z0 + drop * 0.65), (-i * w, z0 + drop * 0.65 + th * 0.6), (i * w, z0 - drop * 0.35 + th * 1.35)]
    lo = [E(a, b, -0.03) for a, b in pts]; nn = (E(0, 0, 1) - E(0, 0, 0)).normalized(); hi = [x + nn * depth for x in lo]
    bp.hexa(q, lo, hi, M[key])

def kristall(q, p, d, r, h, keys, sides=6, turn=0.5):
    """Long hexagonal crystal prism with a point (concept crystals): p px base, d direction, r/h px. keys = (light, mid, dark)
    facets alternate - only `mid` should glow (see LIGHT_GLOW), so the facets stay readable."""
    b, dd = p3(*p), V(d).normalized(); sd = dd.cross(V((0, 1, 0)) if abs(dd.y) < 0.9 else V((1, 0, 0))).normalized(); u = dd.cross(sd)
    ring = lambda t, k: [b + dd * (h / 100 * t) + (sd * math.cos(a) + u * math.sin(a)) * (r / 100 * k) for a in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    bp.loft(q, [ring(-0.05, 0.8), ring(0.15, 1.0), ring(0.62, 1.0), ring(0.78, 0.72), ring(1.0, 0.04)], lambda j: M[keys[j % len(keys)]])
def kristalle(q, p, n, count, r, h, keys_list, spread=0.45, seed=1, ring=8.0):
    """Cluster: count crystals around p (px) leaning out from n; keys_list = [(light, mid, dark), ...] used in turn."""
    rnd = random.Random(seed); nn = V(n).normalized(); _, u, sd = frame(nn)
    for i in range(count):
        a = 2 * math.pi * i / max(count, 1) + rnd.uniform(-0.3, 0.3); o = (sd * math.cos(a) + u * math.sin(a)) * (0 if i == 0 else 1)
        f = 1.0 if i == 0 else rnd.uniform(0.55, 0.8)
        kristall(q, tuple(V(p) + o * ring), tuple(nn + o * spread), r * f, h * f, keys_list[i % len(keys_list)])

def moos2(q, pts, seed=1, size=(6, 10), keys=("moss_l", "moss", "moss_d"), height=(1, 3), sprouts=0, sprout_key=("leafl", "leaf")):
    """Moss cushions (concept: irregular block heaps in 3 greens, NOT a regular carpet or key caps).
    pts = [(p px, normal)]; per point a heap of 2-4 blocks of different size, stacked 1-3 high, random tone.
    sprouts = share of points that get a two-leaf sprout."""
    rnd = random.Random(seed)
    for p, n in pts:
        n = V(n).normalized(); _, u, sd = frame(n); up = (0, 0, 1) if abs(n.z) < 0.85 else (0, 1, 0); P = V(p)
        for k in range(rnd.randint(2, 4)):
            r = rnd.uniform(*size) * (1 - 0.18 * k); o = (sd * rnd.uniform(-1, 1) + u * rnd.uniform(-1, 1)) * r * 0.7
            lift = r * (0.35 + 0.55 * min(k, rnd.randint(*height) - 1))
            pillow(q, tuple(P + o + n * lift), (r, r * rnd.uniform(0.55, 0.8), r * rnd.uniform(0.8, 1.1)), M[keys[rnd.randrange(len(keys))]], tuple(n), up, 0.18, 0.9)
        if rnd.random() < sprouts: sprout(q, tuple(P + n * (size[1] * 1.1)), tuple(n), rnd.uniform(9, 13), sprout_key, rnd.random())
def moss_drip(q, top, down, n, length, w=6.0, keys=("moss", "moss_d", "moss_l"), seed=1):
    """Moss strand dripping down a side: top px, down = direction along the surface, n = outward normal; blocks shrink downward."""
    rnd = random.Random(seed); d, n = V(down).normalized(), V(n).normalized(); k = 0.0
    while k < length:
        r = w * (1 - 0.5 * k / length); pillow(q, tuple(V(top) + d * k + n * (r * 0.4)), (r, r * 0.6, r * 0.9), M[keys[rnd.randrange(len(keys))]], tuple(n), tuple(-d), 0.2, 0.9); k += r * 1.5
def sprout(q, p, n, h, keys=("leafl", "leaf"), seed=0.0):
    """Two-leaf sprout: short stem + 2 small leaves (moss turtle, otter)."""
    n = V(n).normalized(); _, u, sd = frame(n); P = p3(*p); T = P + n * (h * 0.55 / 100)
    bp.chunk(q, P, T, u, h * 0.16 / 100, h * 0.16 / 100, h * 0.13 / 100, h * 0.13 / 100, M[keys[1]], 0.3)
    a = seed * math.pi
    for k in (-1, 1):
        d = ((sd * math.cos(a) + u * math.sin(a)) * k + n * 0.45).normalized(); leaf(q, T - d * 0.01, T + d * (h * 0.85 / 100), V(n), h * 0.75, (keys[0], keys[1]), 3.5, 1.8, 0.5, 0.5)


# ================================================================ Runde 5 (22.12.2026): feines Mauerwerk, Details per Strahl auf die Oberflaeche
def fein(relief=3.0, outline=0.011, edge=0.22):
    """Stil der neuen Blaetter: viele kleine Bloecke mit Relief, duenner Umriss, kaum helle Fugen. Am Anfang des Bauskripts aufrufen."""
    global RELIEF, EDGE_MIX; RELIEF, EDGE_MIX = relief, edge; bk.OUTLINE = outline
def dicht(T, d=12):
    """Ring-Tabelle auf Reihen im Abstand ~d px verfeinern (kleinere Bloecke, gleiche Form)."""
    out = []
    for a, b in zip(T, T[1:]):
        n = max(1, round(abs(b[0] - a[0]) / d)); m = max(len(a), len(b)); A, B = [tuple(t) + (0,) * (m - len(t)) for t in (a, b)]
        out += [tuple(p + (q - p) * k / n for p, q in zip(A, B)) for k in range(n)]
    return out + [tuple(T[-1])]
def ton(*kw):
    """Zufaelliger Ton je Block: ton(('fur', 6), ('fur_d', 2), ('fur_l', 2)) -> f(i, j)."""
    K = [k for k, w in kw for _ in range(w)]
    return lambda i, j=0, lit=False: M[K[random.Random(i * 7919 + j * 104729 + 31).randrange(len(K))]]
_BVH = {}
def hit(q, p, d):
    """Strahl (px) auf den schon gebauten Teil q -> (Punkt px, Normale) oder None."""
    from mathutils.bvhtree import BVHTree
    k = (id(q), len(q.bm.faces))
    if k not in _BVH: _BVH.clear(); q.bm.normal_update(); _BVH[k] = BVHTree.FromBMesh(q.bm)
    d = V(d).normalized(); r = _BVH[k].ray_cast(p3(*p) - q.pivot, d)
    if r[0] is None: return None
    n = r[1] if r[1].dot(d) < 0 else -r[1]; return tuple((r[0] + q.pivot) * 100), tuple(n)
VIEW = {"front": lambda u, z: ((u, -500, z), (0, 1, 0)), "back": lambda u, z: ((u, 500, z), (0, -1, 0)), "left": lambda u, z: ((500, u, z), (-1, 0, 0)),
        "right": lambda u, z: ((-500, u, z), (1, 0, 0)), "top": lambda u, z: ((u, z, 600), (0, 0, -1))}
def auf(q, view, u, z): return hit(q, *VIEW[view](u, z))
def fleck(q, view, u, z, w, h, key, th=2.5, turn=0.0, tgt=None, ch=0.16):
    """Block (w x h px) flach auf der Oberflaeche; view front/back/left/right/top, u = x bzw. y."""
    r = auf(q, view, u, z)
    if r is None: return None
    p, n = r; dv = V(VIEW[view](0, 0)[1]) * -1; n = (V(n) * 0.6 + dv * 0.6).normalized(); up = V((0, 0, 1)) if view != "top" else V((0, 1, 0))
    up = Matrix.Rotation(turn, 3, dv) @ up; pillow(tgt or q, p, (w / 2, th, h / 2), M[key], tuple(n), tuple(up), ch, 0.9); return p, tuple(n)
def ader(q, view, pts, key="ader", w=3.4, th=2.2, step=7, tgt=None):
    """Leuchtader: Linienzug [(u, z)] wird auf die Oberflaeche gelegt (kurze, ueberlappende Leisten)."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    H = [auf(q, view, *p) for p in out + [pts[-1]]]
    for a, b in zip(H, H[1:]):
        if a and b and math.dist(a[0], b[0]) < step * 3:
            n = (V(a[1]) + V(b[1])).normalized(); bp.bar(tgt or q, p3(*a[0]) + n * 0.006, p3(*b[0]) + n * 0.006, n, w / 100, th / 100 * 2, M[key])
def feder(q, a, b, n, w, cols, th=5.0, tip=0.42, bow=0.0):
    """Block-Feder a -> b (px): gleich breit, kurze stumpfe Spitze; cols = Farben vom Kiel zur Spitze."""
    A, B = p3(*a), p3(*b); u = B - A; n = V(n); n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n * (th / 200); k = len(cols)
    ts = [i / k for i in range(k)] + [1.0]; wf = lambda t_: 0.72 + 0.28 * min(1, t_ * 4) if t_ < 0.8 else 1.0 if t_ < 0.86 else tip
    if k == 1: ts, cols = [0, 0.78, 1.0], (cols[0], cols[0])
    else: ts = ts[:-1] + [1 - 0.22 / 1, 1.0] if ts[-2] < 0.7 else ts; cols = tuple(cols) + (cols[-1],) if len(ts) - 1 > len(cols) else cols
    R = [[A + u * x + n * (bow / 100 * math.sin(math.pi * x)) + s * (e * wf(x)) + t * f for e, f in ((-1, -1), (1, -1), (0.86, 1), (-0.86, 1))] for x in ts]
    for r0, r1, c in zip(R, R[1:], cols): bp.hexa(q, r0, r1, M[c])
def schuppen(q, view, rows, keys, L=17, w=15, seed=1, th=4.5, flow=(0, 0, -1), tgt=None):
    """Reihen ueberlappender Feder-/Fell-Schindeln auf einer Flaeche: rows = [(z, u_von, u_bis, anzahl)], unterste Reihe zuerst."""
    rnd = random.Random(seed); P_ = []
    for ri, (z, a, b, c) in enumerate(rows):
        for k in range(c):
            r = auf(q, view, a + (b - a) * ((k + 0.5) / c), z + rnd.uniform(-2, 2))
            if r: P_.append((ri, r))
    for ri, (p, n) in P_:
        n = V(n); f = V(flow) - n * V(flow).dot(n); f.normalize(); Lb = L * rnd.uniform(0.85, 1.15); a = V(p) + n * 0.5; b = V(p) + f * Lb + n * (th * 0.9)
        feder(tgt or q, a, b, n, w * rnd.uniform(0.9, 1.1), (keys[rnd.randrange(len(keys))],), th, 0.5)
def laub(q, pts, L=(15, 21), w=(9, 12), seed=1, mats=None, th=4.5, up=0.35):
    """Blaetter einzeln: pts = [(p, normale, richtung)]; dick, gefaltet, 3 Gruentoene, leicht abstehend."""
    rnd = random.Random(seed); mm = mats or LF
    for p, n, d in pts:
        n, d = V(n).normalized(), V(d).normalized(); d = (d - n * d.dot(n)); d = d.normalized() if d.length > 1e-3 else V((0, 0, -1)); d = (d + n * rnd.uniform(up * 0.4, up * 1.3) + V([rnd.uniform(-.22, .22) for _ in range(3)])).normalized()
        a = V(p) - d * 2; leaf(q, p3(*a), p3(*(a + d * rnd.uniform(*L))), n, rnd.uniform(*w), mm[rnd.randrange(len(mm))], th, 2.5, 0.45, 0.55)
def laubfeld(q, view, us, zs, flow, seed=1, jit=4, tgt=None, skip=None, **k):
    """Blaetterteppich auf der Oberflaeche: Raster us x zs (px), flow(p, n) = Wuchsrichtung."""
    rnd = random.Random(seed); P_ = []
    for i, z in enumerate(zs):
        for u in us:
            r = auf(q, view, u + rnd.uniform(-jit, jit) + (jit if i % 2 else 0), z + rnd.uniform(-jit, jit))
            if r and not (skip and skip(*r)): P_.append((*r, flow(*r)))
    laub(tgt or q, P_, seed=seed, **k)
def ast(q, pts, keys=("wood", "wood_l", "wood_d"), seed=1, gap=0.5):
    """Knorriger Ast aus einzelnen kantigen Bloecken entlang [(x, y, z, r)]; jedes Stueck eigener Holzton."""
    rnd = random.Random(seed)
    for a, b in zip(pts, pts[1:]):
        A, B = V(a[:3]), V(b[:3]); n = max(1, round((B - A).length / 14)); d = (B - A).normalized()
        for k in range(n):
            p, e = A.lerp(B, k / n), A.lerp(B, (k + 1) / n); r0, r1 = [a[3] + (b[3] - a[3]) * t for t in (k / n, (k + 1) / n)]; f = rnd.uniform(0.94, 1.08)
            bp.chunk(q, p3(*(p - d * (r0 * 0.35))), p3(*(e + d * (r1 * 0.35 - gap))), V((0, -1, 0.2)) if abs(d.y) < 0.9 else V((0, 0, 1)), r0 * 2 * f / 100, r0 * 2 * f / 100, r1 * 2 * f / 100, r1 * 2 * f / 100, M[keys[rnd.randrange(len(keys))]], 0.2)
def zahn(q, a, b, r, key="tooth", n=(0, -1, 0)):
    """Eckzahn/Kralle: dicker Vierkant-Kegel a -> b (px)."""
    limb(q, [tuple(a) + (r,), tuple(V(a).lerp(V(b), 0.45)) + (r * 0.82,), tuple(b) + (r * 0.18,)], M[key], 0.25, n)
def seerose(q, c, r, keys=("lot", "lot_l", "lot_d"), core="yolk", up=(0, 0, 1), squash=1.0):
    """Seerose: 3 Kraenze spitzer, gewoelbter Bluetenblaetter + gelbe Mitte."""
    C = V(c)
    for k, (cnt, el, L, w, off) in enumerate(((8, 12, 1.0, 0.42, 0), (8, 38, 0.92, 0.42, 22.5), (6, 64, 0.8, 0.4, 10))):
        for i in range(cnt):
            a = math.radians(360 * i / cnt + off); e = math.radians(el); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) * squash)); n = V((-math.cos(a) * math.sin(e), -math.sin(a) * math.sin(e), math.cos(e)))
            leaf(q, p3(*(C + d * r * 0.12)), p3(*(C + d * r)), n, r * w, (keys[(k + i) % 2], keys[(k + i + 1) % 2]) if k < 2 else (keys[1], keys[0]), r * 0.09, r * 0.09, 0.5, 0.5)
    pillow(q, tuple(C + V((0, 0, r * 0.3))), (r * 0.2, r * 0.18, r * 0.2), M[core], (0, 0, 1), (0, 1, 0), 0.3)
def seeblatt(q, c, r, th, n=11, keys=("pad", "pad_l", "pad_d"), notch=None, tilt=0.0):
    """Seerosenblatt aus n Segmenten mit Fugen (Blattadern), leicht gewoelbt; notch = Winkel der Kerbe (Grad)."""
    C = p3(*c); R, T = r / 100, th / 100
    for i in range(n):
        a0, a1 = [2 * math.pi * (i + e) / n + 0.2 for e in (0.03, 0.97)]
        if notch is not None and abs((math.degrees((a0 + a1) / 2) - notch + 180) % 360 - 180) < 180 / n: continue
        P_ = lambda rr, a, z: C + V((math.cos(a) * rr, math.sin(a) * rr, z)); am = (a0 + a1) / 2; o = lambda z, f: [P_(R * 0.06, am, z), P_(R * f, a0, z), P_(R * 1.05 * f, am, z), P_(R * f, a1, z)]
        bp.loft(q, [o(-T, 0.93), o(0, 1.0), [p + V((0, 0, T * 0.5 * (1 if k == 0 else 0))) for k, p in enumerate(o(0.004, 0.96))]], M[keys[(i * 7 % 5) % 2]])
def auge_rund(q, c, n, r=15, s=1, cols=("lid", "yel_d", "yel", "eye", "dot"), pupil=0.5, squash=0.92, lid=0.35, roll=None, pup_up=0.12, hl=1):
    """Rundes Auge der neuen Blaetter: dunkle Hoehle, dunkler Irisrand, Iris, grosse runde Pupille, kleiner Glanzpunkt; `lid` = wie weit
    ein dunkles, nach innen abfallendes Lid die Iris oben verdeckt (0 = freundlich). s = +1 linkes Auge, -1 rechtes."""
    nn, u, sd = frame(n); C = p3(*c); E = lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + nn * (e / 100); g = 1 if sd.x * s > 0 else -1
    ring = lambda ax, az, e, dx=0.0, dz=0.0, k=12: [E(dx + math.cos(t) * ax, dz + math.sin(t) * az, e) for t in [2 * math.pi * (i + 0.5) / k for i in range(k)]]
    so, rim, iris, pup, sh = cols; rz = r * squash
    bp.loft(q, [ring(r * 1.14, rz * 1.16, -7), ring(r * 1.14, rz * 1.16, 0.8)], M[so]); bp.loft(q, [ring(r, rz, 0), ring(r * 0.97, rz * 0.97, 1.8)], M[rim])
    bp.loft(q, [ring(r * 0.86, rz * 0.86, 1, 0, rz * 0.04), ring(r * 0.82, rz * 0.82, 2.6, 0, rz * 0.04)], M[iris])
    if pup: bp.loft(q, [ring(r * pupil, rz * pupil, 2, 0, rz * pup_up), ring(r * pupil * 0.95, rz * pupil * 0.95, 3.6, 0, rz * pup_up)], M[pup])
    if sh: bp.loft(q, [ring(r * 0.17, r * 0.17, 3, -r * 0.18 * hl, rz * (pup_up + 0.2), 8), ring(r * 0.15, r * 0.15, 4.6, -r * 0.18 * hl, rz * (pup_up + 0.2), 8)], M[sh])
    if lid:                                                                    # Keil: aussen duenn, innen (Nase) tief
        o, i_ = r * 1.2 * g, -r * 1.2 * g; zo, zi = rz * (1.02 - lid * 0.35), rz * (1.0 - lid * 2.0); P_ = [(i_, zi), (o, zo), (o, rz * 1.35), (i_, rz * 1.3)]
        lo, hi = [[E(a, b, e) for a, b in P_] for e in (-3, 5)]; bp.hexa(q, lo, hi, M[so])
    return E
def schale(q, f, ni, nj, th, mat, seed=1, jit=1.6, gap=0.5, ref=(0, 0, 90)):
    """Tuch/Panzer aus einzelnen Bloecken: f(u, v) -> Punkt px (u = oben->unten, v = links->rechts), nach aussen th px dick, mit Relief.
    Jede 2. Reihe um einen halben Block versetzt."""
    rnd = random.Random(seed); r_ = V(ref)
    for i in range(ni):
        js = [0] + [j + (0.5 if i % 2 else 0) for j in range(1, nj)] + [nj]
        if i % 2: js = [0] + [j + 0.5 for j in range(nj)] + [nj]
        for a, b in zip(js, js[1:]):
            Q = [V(f(x / ni, y / nj)) for x, y in ((i, a), (i, b), (i + 1, b), (i + 1, a))]; c = sum(Q, V()) / 4; n = (Q[2] - Q[0]).cross(Q[3] - Q[1])
            if n.length < 1e-3: continue
            n.normalize(); n = n if n.dot(c - r_) > 0 else -n; Q = [p + (c - p).normalized() * gap for p in Q]; h = th + rnd.uniform(0, jit)
            bp.hexa(q, [p3(*(p - n * th * 0.5)) for p in Q], [p3(*(p + n * h * 0.5 + (p - c) * -0.04)) for p in Q], mat(i, int(a * 2)))
def kette(q, pts, r, keys, seed=1, sq=1.0, L=11):
    """Saum/Pelzrand aus leicht versetzten Bloecken entlang [(x, y, z)]."""
    f = bp.polyline(pts); n = max(2, round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) / L)); rnd = random.Random(seed)
    for k in range(n):
        a, b = f(k / n), f((k + 1) / n); d = (b - a) * 0.12; o = V([rnd.uniform(-1, 1) for _ in range(3)]) * r * 0.16; w = r * rnd.uniform(0.88, 1.14) * 2 / 100
        bp.chunk(q, p3(*(a - d + o)), p3(*(b + d + o)), V((0, -0.3, 1)), w, w * sq, w, w * sq, M[keys[rnd.randrange(len(keys))]], 0.2)
def dunkel(key, f=0.42):
    """Dunkle Fugenfarbe passend zur Kit-Farbe (statt Schwarz)."""
    k = key + "_fuge"
    if k not in M:
        a = HEX.get(key, "#40302A"); M[k] = bk.stud_mat(f"{NAME}_{k}", bk.hex2lin("#" + "".join(f"{int(int(a[x:x + 2], 16) * f):02X}" for x in (1, 3, 5))), studs=False, rough=.8)
    return M[k]
def zehen(q, x, y, z, n, w, L, h, keys, claw=None, cl=8, fan=0.12, back=0):
    """n Zehen nebeneinander (Bloecke mit Fuge) ab y nach vorne (L px), Mitte x; claw = Krallenfarbe."""
    for k in range(n):
        t = k - (n - 1) / 2; X = x + t * w * 1.12; e = L * (1 - 0.12 * abs(t)); dx = t * L * fan; U_ = (0, 0, 1)
        limb(q, [(X, y + 6, z, w * 0.46, h * 0.5), (X + dx * 0.6, y - e * 0.6, z, w * 0.47, h * 0.5), (X + dx, y - e, z - h * 0.08, w * 0.43, h * 0.4)], M[keys[k % len(keys)]], 0.22, U_)
        if claw: limb(q, [(X + dx, y - e + 5, z - h * 0.1, w * 0.36, h * 0.38), (X + dx * 1.1, y - e - cl * 0.6, z - h * 0.14, w * 0.33, h * 0.33), (X + dx * 1.2, y - e - cl, z - h * 0.32, w * 0.2, h * 0.16)], M[claw], 0.22, U_)
    pillow(q, (x, y - L * 0.36, z - h * 0.06), (w * 1.12 * n / 2 - w * 0.2, L * 0.36, h * 0.4), dunkel(keys[0]), ch=0.1)                    # dunkle Fugen
def quader(q, x0, x1, y0, y1, z0, z1, key, taper=0.94, n=(0, -1, 0)):
    """Achsparalleler Block mit kleiner Fase (px)."""
    pillow(q, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2), M[key] if isinstance(key, str) else key, n, (0, 0, 1), 0.12, taper)
def kurve(pts, k=5):
    """Catmull-Rom durch [(x, y, z, r)] -> dichte Punktliste (Locken, Zopfe, Schnoerkel)."""
    P_ = [V(p) if len(p) == 3 else Vector(p) for p in pts]; P_ = [P_[0]] + P_ + [P_[-1]]; out = []
    for a, b, c, d in zip(P_, P_[1:], P_[2:], P_[3:]):
        for i in range(k): t = i / k; out.append(tuple(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P_[-1])]
def locke(q, pts, keys, seed=1, flat=0.75, k=3, up=(1, 0, 0.2)):
    """Haarstraehne aus vielen kurzen Bloecken entlang einer weichen Kurve [(x, y, z, r)]; Ende kann sich einrollen."""
    C = kurve(pts, k); rnd = random.Random(seed)
    for i, (a, b) in enumerate(zip(C, C[1:])):
        A, B = V(a[:3]), V(b[:3]); d = B - A
        if d.length < 0.3: continue
        r0, r1 = a[3] * rnd.uniform(0.97, 1.05), b[3]; bp.chunk(q, p3(*(A - d * 0.2)), p3(*(B + d * 0.2)), V(up), r0 * 2 / 100, r0 * 2 * flat / 100, r1 * 2 / 100, r1 * 2 * flat / 100, M[keys[rnd.randrange(len(keys))]], 0.24)
def kringel(end, d, side, r, turns=1.1, w0=5.0, w1=3.0, n=9):
    """Punkte einer Einrollung ab `end` in Richtung d, dreht sich zu `side`."""
    E_, d, s = V(end), V(d).normalized(), V(side); s = (s - d * s.dot(d)).normalized(); c = E_ + s * r; out = []
    for i in range(1, n + 1): t = i / n; a = turns * 2 * math.pi * t; rr = r * (1 - 0.72 * t); p = c - s * (rr * math.cos(a)) + d * (rr * math.sin(a)); out.append((*p, w0 + (w1 - w0) * t))
    return out
def _als_haut(f):
    """Markiert alles, was f baut, als zusammenhaengende Haut (Punkt-Attribut "haut"): _passform verformt sie weich, Einzelteile bleiben starr."""
    import itertools, functools
    @functools.wraps(f)
    def g(q, *a, **k):
        L = q.bm.verts.layers.int.get("haut") or q.bm.verts.layers.int.new("haut"); n = len(q.bm.verts); r = f(q, *a, **k); L = q.bm.verts.layers.int.get("haut")
        for v in itertools.islice(q.bm.verts, n, None): v[L] = 1
        return r
    return g
for _n in ("skin", "ybody", "zbody", "tube", "schale", "kette"): globals()[_n] = _als_haut(globals()[_n])

# ---------------------------------------------------------------- Feinbau: alte Bauskripte automatisch in kleine Bloecke mit Farbnuancen aufloesen
DICHTE = 0                 # px Blockhoehe; 0 = aus. Einschalten mit pk.fein(dichte=12)
NUANCE = 0.09              # Helligkeits-Spielraum der Farbvarianten
def fein(relief=3.0, outline=0.011, edge=0.22, dichte=0):
    global RELIEF, EDGE_MIX, DICHTE; RELIEF, EDGE_MIX, DICHTE = relief, edge, dichte; bk.OUTLINE = outline
_VAR = {}
def nuance(mat, r):
    """Zufaellige hellere/dunklere Variante einer Kit-Farbe (kein Leuchten, keine Tinte)."""
    if not DICHTE or r < 0.55: return mat
    k = next((k for k, v in M.items() if v is mat), None)
    if k is None or k in GLOW or k in ("ink", "eye", "shine", "nose") or k[-3:] in ("_vh", "_vd"): return mat
    h = "vh" if r > 0.8 else "vd"; kk = f"{k}_{h}"
    if kk not in M:
        c = HEX.get(k)
        if c is None: return mat
        f = 1 + NUANCE * (1 if h == "vh" else -1.15); v = [min(255, round(int(c[i:i + 2], 16) * f)) for i in (1, 3, 5)]; M[kk] = bk.stud_mat(f"{NAME}_{kk}", bk.hex2lin("#%02X%02X%02X" % tuple(v)), studs=False, rough=0.6)
    return M[kk]
HEX = {}
_mat0 = materials
def materials(col):
    HEX.clear(); HEX.update(BASE_COL); HEX.update(col); return _mat0(col)
def _umfang(R): return max(sum((a - b).length for a, b in zip(r, r[1:] + r[:1])) for r in R) * 100
def _mauer(q, t, sgn, idx, mat, rnd):
    g = DICHTE * 1.12; c = (t[1] + t[2]) / 2; H, W = (t[2] - t[1]) / 2, t[3]; cx = t[4] if len(t) > 4 else 0; nz = max(2, round(2 * H / g)); nx = max(2, round(2 * W / g)); A, B = W / nx, H / nz
    for i in range(nz):
        for k in range(-1, nx + 1):
            x, z = (2 * (k + .5 + (i % 2) * .5) / nx - 1) * W, (2 * (i + .5) / nz - 1) * H
            if (abs(x) / W) ** 2.6 + (abs(z) / H) ** 2.6 > .92: continue
            o = rnd.uniform(1.2, 3.2); C = p3(cx + x, t[0] + sgn * o, c + z) if idx == 0 else p3(cx + x, c + z, t[0] + sgn * o); n = V((0, sgn, 0)) if idx == 0 else V((0, 0, sgn)); u = V((0, 0, 1)) if idx == 0 else V((0, 1, 0))
            box(q, C, V((1, 0, 0)), u, n, A * .97 / 100, B * .97 / 100, 3 / 100, nuance(mat, rnd.random()), .95)
def _dicht_haut(fn, idx):
    """ybody/zbody: Reihen und Ring verfeinern, Farben ueber die alten Indizes holen."""
    def g(q, T, mat, n=18, *a, **k):
        if not DICHTE: return fn(q, T, mat, n, *a, **k)
        T = [tuple(t) for t in T]; T2, I = [], []
        for i, (A, B) in enumerate(zip(T, T[1:])):
            m = max(1, round(abs(B[0] - A[0]) / DICHTE)); w = max(len(A), len(B)); A, B = [t + (0,) * (w - len(t)) for t in (A, B)]
            T2 += [tuple(p + (q_ - p) * s / m for p, q_ in zip(A, B)) for s in range(m)]; I += [i] * m
        T2.append(T[-1]); I.append(len(T) - 1)
        u = max(2 * (abs(t[2] - t[1]) + 2 * t[3]) * 0.86 for t in T); n2 = max(n, min(44, round(u / (DICHTE * 0.8)))); rnd = random.Random(len(T2) * 7 + n2)
        mm = mat if callable(mat) else (lambda i, j: mat); r_ = fn(q, T2, lambda i, j: nuance(mm(I[i], int((j + .5) * n / n2) % n), rnd.random()), n2, *a, **k)
        for nm, t, sgn in (("front", T[0], -1), ("back", T[-1], 1)) if idx == 0 else (("top", T[-1], 1), ("bottom", T[0], -1)):                     # Stirnflaechen als Blockmauer statt glatter Scheibe
            key = k.get(nm)
            if key and min(t[2] - t[1], 2 * t[3]) > 26: _als_haut(_mauer)(q, t, sgn, idx, M[key] if isinstance(key, str) else key, rnd)
        return r_
    return g
ybody, zbody = _dicht_haut(ybody, 0), _dicht_haut(zbody, 0)
_tube0 = tube
def tube(q, C, mat, n=16, ex=0.75, seed=1, wide=(1, 2, 2), cap0=None, cap1=None, sub=2):
    if not DICHTE: return _tube0(q, C, mat, n, ex, seed, wide, cap0, cap1, sub)
    L = sum(math.dist(a[:3], b[:3]) for a, b in zip(C, C[1:])) / (len(C) - 1); m = max(1, round(L / sub / DICHTE)); n2 = max(n, min(40, round(max(4 * (c[3] + c[4]) * 0.86 for c in C) / (DICHTE * 0.8)))); rnd = random.Random(n2 * 3 + len(C))
    mm = mat if callable(mat) else (lambda i, j: mat); return _tube0(q, C, lambda i, j: nuance(mm(i // m, int(j * n / n2) % n), rnd.random()), n2, ex, seed, wide, cap0, cap1, sub * m)
_limb0, _pillow0, _toes0 = limb, pillow, toes
def _ist_glanz(mat): return any(M.get(k) is mat for k in ("ink", "eye", "nose", "shine", "gold", "gold2", "mouth", *GLOW))
def limb(q, pts, mat, ch=0.3, up=(0, 1, 0)):
    r = [(p[3], p[4] if len(p) > 4 else p[3]) for p in pts]; L = sum(math.dist(a[:3], b[:3]) for a, b in zip(pts, pts[1:]))
    if not DICHTE or max(min(a) for a in r) < 9 or L < 16 or (not callable(mat) and _ist_glanz(mat)): return _limb0(q, pts, mat, ch, up)
    C = [p3(*p[:3]) for p in pts]; F = []
    for i, c in enumerate(C):
        u = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); F.append(frame(u, V(up) if abs(u.dot(V(up))) < 0.9 else V((1, 0, 0))))
    n = max(10, min(32, round(max(4 * (a + b) * 0.86 for a, b in r) / (DICHTE * 0.8)))); R = []
    for i in range(len(C) - 1):
        m = max(1, round((C[i + 1] - C[i]).length * 100 / DICHTE))
        for s in range(m + (i == len(C) - 2)):
            t = s / m; c = C[i].lerp(C[i + 1], t); uu = F[i][1].lerp(F[i + 1][1], t).normalized(); sd = F[i][2].lerp(F[i + 1][2], t).normalized(); rx = r[i][0] + (r[i + 1][0] - r[i][0]) * t; rz = r[i][1] + (r[i + 1][1] - r[i][1]) * t
            R.append([c + sd * (sg(math.cos(a), 0.62) * rx / 100) + uu * (sg(math.sin(a), 0.62) * rz / 100) for a in [math.radians(ang(j, n)) for j in range(n)]])
    rnd = random.Random(n + len(R)); mm = (lambda j: mat(int(j * 8 / n))) if callable(mat) else (lambda j: mat); skin(q, R, lambda i, j: nuance(mm(j), rnd.random()), seed=n + len(R), wide=(1, 2, 2))
    _als_haut(cap)(q, R[0], tuple(-F[0][0] * 2), mm(0)); _als_haut(cap)(q, R[-1], tuple(F[-1][0] * 2), mm(0))
def pillow(q, c, r, mat, n=(0, -1, 0), up=(0, 0, 1), ch=0.32, taper=0.78):
    if not DICHTE or min(r[0], r[2]) < 13 or r[1] < 9 or (callable(mat) and mat(0) is not mat(3)) or _ist_glanz(mat(0) if callable(mat) else mat): return _pillow0(q, c, r, mat, n, up, ch, taper)
    if callable(mat): mat = mat(0)
    nn, u, s = frame(n, up); C = p3(*c); rx, ry, rz = r; ax = max(((rz, u, rx, s, ry, nn), (rx, s, rz, u, ry, nn), (ry, nn, rx, s, rz, u)), key=lambda t: (abs(t[1].z), t[0])); H, a_, A, b_, B, c_ = ax
    m = max(3, round(2 * H / DICHTE)); k = max(12, min(36, round(4 * (A + B) * 0.86 / (DICHTE * 0.8)))); R = []
    for i in range(m + 1):
        h = -1 + 2 * i / m; f = (1 - abs(h * 0.93) ** 4) ** 0.25 * (0.8 if i in (0, m) else 1); R.append([C + a_ * (h * H / 100) + b_ * (sg(math.cos(a), 0.62) * A * f / 100) + c_ * (sg(math.sin(a), 0.62) * B * f / 100) for a in [math.radians(ang(j, k)) for j in range(k)]])
    rnd = random.Random(m * 31 + k); skin(q, R, lambda i, j: nuance(mat, rnd.random()), seed=m + k, wide=(1, 2, 2)); g = _als_haut(cap); g(q, R[0], tuple(-a_ * 1.5), mat); g(q, R[-1], tuple(a_ * 1.5), mat)
def toes(d, x, y, z0, z1, gaps=(-5, 5), n=(0, -1, 0)):
    """Mit DICHTE: echte Zehenbloecke in der Farbe des zuletzt gebauten Fusses statt aufgemalter Striche."""
    q = next((P[k] for k in P if D.get(k) is d), None)
    if not DICHTE or q is None or not len(q.bm.faces): return _toes0(d, x, y, z0, z1, gaps, n)
    f = None
    for f in q.bm.faces: pass
    m = q.mats[f.material_index] if hasattr(q, "mats") else M["ink"]; g = sorted(gaps); w = (g[1] - g[0]) if len(g) > 1 else 12; E = [g[0] - w] + list(g) + [g[-1] + w]; h = max(5.0, (z1 - z0) / 2 + 1.5); N = V(n).normalized()
    for a, b in zip(E, E[1:]): _pillow0(q, (x + (a + b) / 2, y + 1.5 * -N.y * -1 + 1.0, max(h + 0.5, (z0 + z1) / 2)), ((b - a) * 0.45, 7.5, h), nuance(m, random.random() * 0.45 + 0.55), n, (0, 0, 1), 0.2, 0.86)
    _pillow0(q, (x, y + 5, max(h, (z0 + z1) / 2) - 0.5), ((E[-1] - E[0]) / 2 * 0.86, 6, h * 0.82), M["ink"], n, (0, 0, 1), 0.1, 0.95)

# ---------------------------------------------------------------- Messung: Auflage fein suchen (grob: 5 % Groesse / 3 % Versatz), alter Wert wird mit ausgegeben
_reg0 = ct._register
def _reg_fein(a, mm):
    import numpy as np
    g = _reg0(a, mm); H, W = a.shape; x0, y0, x1, y1 = ct._bbox(mm); m = mm[y0:y1, x0:x1]; ca = np.argwhere(a).mean(0); best = g; dx0, dy0 = g[3][0] * W, g[3][1] * H; n = a.sum()
    for sc in g[2] + np.arange(-4, 5) * .0125:
        h = max(1, round(H * sc)); w = max(1, round(h * m.shape[1] / m.shape[0])); r = ct._resize(m, h, w); cm = np.argwhere(r).mean(0); tot = r.sum()
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                oy = int(round(ca[0] - cm[0] + dy0 + dy)); ox = int(round(ca[1] - cm[1] + dx0 + dx)); ys, xs = max(oy, 0), max(ox, 0); ye, xe = min(oy + h, H), min(ox + w, W)
                if ye <= ys or xe <= xs: continue
                i = (a[ys:ye, xs:xe] & r[ys - oy:ye - oy, xs - ox:xe - ox]).sum(); v = i / (n + tot - i)
                if v > best[0]: b = np.zeros_like(a); b[ys:ye, xs:xe] = r[ys - oy:ye - oy, xs - ox:xe - ox]; best = (v, b, sc, ((dx0 + dx) / W, (dy0 + dy) / H))
    print(f"SCORE grob {g[0]:.1%} -> fein {best[0]:.1%}"); return best
ct._register = _reg_fein
