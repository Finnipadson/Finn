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

BASE_COL = dict(ink="#24100A", rim="#3A1A0E", eye="#1C0A05", iris="#7A4020", shine="#FFFFFF", leaf="#6DB33F", leaf2="#4E9A2E",
                leafl="#8BCB4F", yolk="#FFD23A", yolk2="#F2B51E", petal="#FFFFFF", petal2="#F1ECE8", fpink="#F58BB5", fpink2="#FFB6D0",
                lila="#B27BE0", lila2="#D3A6F2", edge="#FFFFFF")

# ---------------------------------------------------------------- basics
def p3(x, y, z): return V((x / 100, y / 100, z / 100))
def part(key, pivot, parent=None):
    """Part + decal part (lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent))
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]
GLOW = {}
def materials(col):
    """GLOW = {key: strength}: these colours become emissive (crystals, ice, glowing eyes)."""
    c = dict(BASE_COL); c.update(col)
    M.update({k: (bk.glow_mat(f"{NAME}_{k}", bk.hex2lin(v), GLOW[k]) if k in GLOW else
                  bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(v), studs=False, rough=0.25 if k in ("eye", "shine", "nose", "gold", "gold2") else 0.6)) for k, v in c.items()})
sg = lambda v, e: math.copysign(abs(v) ** e, v)
def lerp(t, x):
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]
def mix(main, light, dark):
    """Plate colours: mostly main, every 7th darker, light ones on top (lit=True)."""
    def f(i, j, lit=False):
        k = (i * 3 + j * 5) % 7
        return M[dark] if k == 0 else M[light] if (k == 3 or lit and k in (1, 5)) else M[main]
    return f
def ang(j, n): return 360 / n * (j + 0.5)

# ---------------------------------------------------------------- masses
def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, seed=1, jit=0.026, wide=(1,)):
    """Masonry of separate chunky plates over closed rings of points (world) + dark core. mat(i, j)."""
    rnd = random.Random(seed); c = [sum(r, V()) / len(r) for r in R]; n = len(R[0])
    for i in range(len(R) - 1):
        j = rnd.randint(0, 1) if len(wide) > 1 else 0; end = n + j
        while j < end:
            w = min(rnd.choice(wide), end - j); J = [(j + t) % n for t in range(w + 1)]; o = [R[i][t] for t in J] + [R[i + 1][t] for t in J[::-1]]
            m = sum(o, V()) / len(o); f = 1 + rnd.uniform(-jit, jit); cc = [c[i]] * (w + 1) + [c[i + 1]] * (w + 1)
            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]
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
def flower(q, c, n, r, kind="petal", seed=0.0, centre=("yolk", "yolk2")):
    """5 chunky petal blocks + raised centre, facing n (c, r in px). kind and kind+'2' must be colours."""
    n, u, s = frame(n); C = p3(*c); r /= 100; k2 = kind + "2" if kind + "2" in M else kind
    for i in range(5):
        a = math.pi / 2 + seed + 2 * math.pi * i / 5; pc = C + (s * math.cos(a) + u * math.sin(a)) * r * 0.55; ps, pu = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        bp.loft(q, [oct_pts(pc - n * 0.012, pu, ps, r * 0.36, r * 0.44, 0.4), oct_pts(pc + n * 0.012, pu, ps, r * 0.33, r * 0.41, 0.4)], M[kind if i % 2 else k2])
    bp.loft(q, [oct_pts(C, s, u, r * 0.3, r * 0.3, 0.35), oct_pts(C + n * 0.035, s, u, r * 0.24, r * 0.24, 0.35)], lambda j: M[centre[j % 2]])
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
        m = S[f"{row}_{v}_m"]; sheet[v] = {"rgb": S[f"{row}_{v}_rgb"], "mask": m, "ground": m.shape[0] - 1, "box": tuple(S[f"{row}_{v}_box"])}
    return sheet

def ortho_views(out_dir):
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.location.copy(), cam.rotation_euler.copy(), sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y)
    lo, hi = bk.model_bounds(NAME); c = (lo + hi) / 2; s = max(hi - lo) * 1.08
    cam.data.type = "ORTHO"; cam.data.ortho_scale = s; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 720
    for v, d in (("front", V((0, -1, 0))), ("side", V((1, 0, 0))), ("back", V((0, 1, 0))), ("top", V((0, 0, 1)))):
        cam.location = c + d * 10; cam.rotation_euler = (0, 0, 0) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        bk.render_still(os.path.join(out_dir, f"{NAME}_{v}.png"))
    cam.data.type, cam.location, cam.rotation_euler, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y = old

def build(steps, col, fur):
    bk.begin(NAME); [x.clear() for x in (M, P, D)]; materials(col)
    for label, fn in steps: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], tuple(M[f] for f in fur), M["edge"], 0.006)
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

def main(name, world, row, col, fur, steps, here, light=1.0, glow=None):
    """Headless: blender -b --factory-startup --python <pet>_build.py -- <ABS Renders> [sheet|still|all]
    glow = {colour key: emission strength} for crystals / ice / glowing eyes."""
    global NAME
    NAME = name; GLOW.clear(); GLOW.update(glow or {})
    if "--" not in sys.argv: return
    import bpy
    a = sys.argv[sys.argv.index("--") + 1:]; out, mode = os.path.abspath(a[0]), (a[1] if len(a) > 1 else "sheet"); os.makedirs(out, exist_ok=True)
    build(steps, col, fur); bk.isolate(NAME)
    bk.setup_stage(NAME, "studio", light=light, azimuth=32.0, elevation=12.0, lens=70, res=1080, margin=0.92)
    bpy.context.scene.eevee.taa_render_samples = 128
    print(ct.score_views(NAME, load_sheet(world, row), os.path.join(out, "score.png")))
    print(bk.contact_sheet(NAME, os.path.join(out, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    ortho_views(out)
    open(os.path.join(out, "info.txt"), "w").write(f"{NAME} {world} {row}")
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out, "hero.png"))); face_view(out)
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
def toadstool(q, base, n, h, r, seed=0, cap=("red", "red_d"), dot="dot", stem=("stem", "stem_l"), dots=5):
    """Fly agaric: chunky stem from base (px) along n, height h, dome cap radius r with white dot blocks."""
    n = V(n).normalized(); B = V(base); T = B + n * h; up = (0, 1, 0) if abs(n.y) < 0.8 else (1, 0, 0)
    limb(q, [tuple(B) + (r * 0.32, r * 0.32), tuple(B + n * (h * 0.6)) + (r * 0.36, r * 0.36), tuple(T) + (r * 0.3, r * 0.3)], lambda j: M[stem[j % 2]], up=up)
    nn, u, s = frame(n, up); C = p3(*T); R = r / 100
    rings = [(-0.12, 0.7), (-0.02, 1.0), (0.2, 1.02), (0.42, 0.86), (0.58, 0.58), (0.66, 0.2)]
    rr = lambda k, f: [C + nn * (R * k) + (s * math.cos(t) + u * math.sin(t)) * (R * f) for t in [2 * math.pi * (i + 0.5) / 12 for i in range(12)]]
    bp.loft(q, [rr(k, f) for k, f in rings], lambda j: M[cap[(j // 3) % 2]])
    bp.loft(q, [rr(-0.13, 0.9), rr(-0.1, 0.4)], M[stem[1]])                                # light gills under the cap
    rnd = random.Random(seed)
    for i in range(dots):                                                           # dots on the dome
        t = 2 * math.pi * i / dots + rnd.uniform(-0.3, 0.3); k = 0.35 + 0.1 * (i % 2)
        p = C + nn * (R * (0.5 + 0.08 * (i % 2))) + (s * math.cos(t) + u * math.sin(t)) * R * 0.62; dn = (nn * 0.8 + (s * math.cos(t) + u * math.sin(t))).normalized()
        pillow(q, tuple(p * 100), (r * 0.17, r * 0.06, r * 0.17), M[dot], tuple(dn), tuple(nn), 0.35, 0.9)
    pillow(q, tuple((C + nn * (R * 0.66)) * 100), (r * 0.16, r * 0.05, r * 0.16), M[dot], tuple(nn), tuple(u), 0.35, 0.9)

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
