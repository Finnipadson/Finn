"""Wiesenhase - Bubble-Safari-Pet (Wiese, gewoehnlich), gebaut mit den Blockfiguren-Skills (/blockfigur bau) nach
../../../../BubbleSafari/Konzepte/ansichten-wiese.webp, Zeile 1 (FRONT | SIDE | BACK | TOP). KEINE Plattform (Pets).

Headless: blender -b --factory-startup --python wiesenhase_build.py -- <ABSOLUTER Renders-Ordner> [sheet|still|views|score|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or r"C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/_Skill/blocky-figure-skills/stud-style/scripts"
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import concept_tools as ct; importlib.reload(ct)
bk.WELD = True
from mathutils import Vector, Matrix

NAME = "Wiesenhase"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
SCAN = os.path.join(HERE, "..", "_scan", "wiese.npz"); ROW = 0

# ---------------------------------------------------------------- PLAN
# category creature (pet), sits upright. Model faces -Y, its LEFT = +X, symmetric except one small pink flower on the LEFT haunch.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = px from the centre line of FRONT (column 355.5), y = SIDE column - 650
# (minus = front), z = px above the ground row 287. Voxel look like the sheet: cubes of 6 px (flowers/leaves 4-5 px).
# Measured (sheet px): height 226 (ears 62..140, head 137..215, body 215..287); head x +-52, cheeks +-58; ears 48 wide, lean out
#   + back, pink inner seen in FRONT and SIDE -> plate turned 37 deg; eyes 30 x 30 at x +-25, z 97..127, highlight upper-left;
#   brows above; muzzle cream x +-25, z 72..102, nose tip y -66; tail centre y 86, z 60, r 25; side length nose..tail 178.
# PARTS LIST: head (brown cubes, cream lower face, 2 brows, 2 eyes with highlight + blue glint, nose, mouth line), 2 ears
#   (brown rim, pink inner), head wreath (leaves, 1 big white flower front-left on top, 2 pink flowers at the head sides),
#   body (torso, 2 haunches, 2 front paws with toe lines, 2 long hind feet, cream chest/belly), neck wreath (leaves ring,
#   2 white front, 2 pink front-side, 2 white back-side, 2 white side flowers), white fluffy tail, small pink flower left haunch.
PLAN = {"category": "creature", "preset": "studio"}
COL = dict(brown="#E99A57", brown_l="#F4B272", brown_d="#C97B3E", dark="#8A4C27", nose="#4A1C0E", eye="#140705", iris="#6B3417",
           shine="#FFFFFF", glint="#8A4A26", cream="#F8DCC7", cream2="#EEC8AF", pink="#FF9EB9", pink2="#F07FA2",
           leaf="#6DB33F", leaf2="#4E9A2E", leaf3="#8BCB4F", petal="#FFFFFF", petal2="#EEE9E4", yolk="#FFD23A",
           fpink="#F58BB5", fpink2="#FFC0D6", tail="#FFFBF2", tail2="#F2E2DA", mouth="#7A3A22")
M, P, D, VX = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, z / 100))
def part(key, pivot, parent=None):
    """Part + its print part (mouth line: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent))
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    M.update({k: bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(c), studs=False, rough=0.62) for k, c in COL.items()})

# ---------------------------------------------------------------- voxels
def h01(i, j, k, s=0):
    n = (int(i) * 73856093) ^ (int(j) * 19349663) ^ (int(k) * 83492791) ^ (int(s * 1000) * 2654435761)
    return ((n ^ (n >> 13)) * 1274126177 & 0xFFFF) / 65535.0

class Vx:
    """Voxel grid in sheet pixels: cell (i, j, k) has its centre at (i*c, j*c, k*c + c/2) -> the floor is z 0, x 0 is a cell centre."""
    def __init__(s, c=6): s.c, s.d = c, {}
    def ctr(s, i, j, k): return i * s.c, j * s.c, k * s.c + s.c / 2
    def rng(s, a, b): return range(int(math.floor(a / s.c)) - 1, int(math.ceil(b / s.c)) + 2)
    def ell(s, c, r, key, p=2.0, noise=0.0, seed=0, zmin=0.0):
        (cx, cy, cz), (rx, ry, rz) = c, r
        for i in s.rng(cx - rx, cx + rx):
            for j in s.rng(cy - ry, cy + ry):
                for k in s.rng(cz - rz, cz + rz):
                    x, y, z = s.ctr(i, j, k)
                    if z < zmin: continue
                    e = abs((x - cx) / rx) ** p + abs((y - cy) / ry) ** p + abs((z - cz) / rz) ** p
                    if noise: e -= (h01(i, j, k, seed) - 0.5) * noise
                    if e <= 1: s.d[(i, j, k)] = key
    def box(s, lo, hi, key):
        for i in s.rng(lo[0], hi[0]):
            for j in s.rng(lo[1], hi[1]):
                for k in s.rng(lo[2], hi[2]):
                    x, y, z = s.ctr(i, j, k)
                    if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2]: s.d[(i, j, k)] = key
    def paint(s, fn):
        for kk, v in list(s.d.items()):
            n = fn(*s.ctr(*kk), v)
            if n: s.d[kk] = n
    def front_cells(s, depth=1):
        """Cells seen from the front (-Y): the first `depth` per column (i, k)."""
        f = {}
        for (i, j, k) in s.d: f[(i, k)] = min(j, f.get((i, k), 10 ** 6))
        return {(i, j, k) for (i, j, k) in s.d if j - f[(i, k)] < depth}
    def side_x(s, y, z, sgn):
        """Outer face x of the column (j, k) on the side sgn (+1 = its left)."""
        j, k = math.floor(y / s.c + 0.5), int(z // s.c); xs = [i for (i, b, c) in s.d if b == j and c == k]
        if not xs: return None
        return (max(xs) * s.c + s.c / 2) if sgn > 0 else (min(xs) * s.c - s.c / 2)
    def front_y(s, x, z):
        i, k = math.floor(x / s.c + 0.5), int(z // s.c); js = [j for (a, j, b) in s.d if a == i and b == k]
        return min(js) * s.c - s.c / 2 if js else None

FACES = {(1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (-1, 0, 0): [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
         (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
         (0, 0, 1): [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}
SHADES = {"brown": (("brown", 0.58), ("brown_l", 0.26), ("brown_d", 0.16)), "cream": (("cream", 0.75), ("cream2", 0.25)),
          "leaf": (("leaf", 0.5), ("leaf2", 0.3), ("leaf3", 0.2)), "tail": (("tail", 0.7), ("tail2", 0.3)), "pink": (("pink", 0.8), ("pink2", 0.2)),
          "petal": (("petal", 0.8), ("petal2", 0.2)), "fpink": (("fpink", 0.75), ("fpink2", 0.25))}
def shade(key, i, j, k, s=0):
    if key not in SHADES: return key
    r = h01(i, j, k, s + 7); acc = 0
    for name, w in SHADES[key]:
        acc += w
        if r <= acc: return name
    return SHADES[key][0][0]

def emit(q, vx, Mx=None, seed=0):
    """Only the outer faces of the voxels go into the part; Mx = local -> sheet px (rotated parts: ears, flowers)."""
    C, d = vx.c, vx.d; T = q._m()
    for (i, j, k), key in d.items():
        x0, y0, z0 = i * C - C / 2, j * C - C / 2, k * C; mi = q._mi(M[shade(key, i, j, k, seed)])
        for (dx, dy, dz), quad in FACES.items():
            if (i + dx, j + dy, k + dz) in d: continue
            pts = [V((x0 + a * C, y0 + b * C, z0 + c * C)) for a, b, c in quad]
            if Mx is not None: pts = [Mx @ p for p in pts]
            f = q.bm.faces.new([q.bm.verts.new(T @ (p / 100)) for p in pts]); f.material_index = mi
            for l in f.loops: l[q.uv].uv = (0, 0)

def frame(c, n, up=V((0, 0, 1))):
    """Local -> sheet px: local x = side, local -y = n (outward face), local z = up projected."""
    n = V(n).normalized(); u = V(up) - n * V(up).dot(n)
    if u.length < 1e-4: u = V((0, 1, 0)) - n * n.y
    u.normalize(); s = u.cross(n)       # local x
    return Matrix(((s.x, -n.x, u.x, c[0]), (s.y, -n.y, u.y, c[1]), (s.z, -n.z, u.z, c[2]), (0, 0, 0, 1)))

def on_surface(c, n, keys, lift=6.0):
    """Point c moved out along n until it leaves the voxels of the parts `keys` (+ lift px)."""
    c, n = V(c), V(n).normalized()
    for _ in range(80):
        if not any((round(c.x / g.c), round(c.y / g.c), int(c.z // g.c)) in g.d for g in (VX[k] for k in keys if k in VX)): break
        c = c + n * 1.5
    return c + n * lift

def flower(q, c, n, r, kind="petal", seed=0, up=(0, 0, 1), keys=None):
    """5-petal flower from 3.5 px cubes, yellow centre one cube higher, facing n; keys = parts it must sit on (surface)."""
    if keys: c = on_surface(c, n, keys)
    vx = Vx(3.5); m = frame(c, n, V(up))
    for i in range(-5, 6):
        for k in range(-6, 6):
            x, _, z = vx.ctr(i, 0, k); z -= 1.75; d = math.hypot(x, z)
            if d > r: continue
            a = math.atan2(z, x) + seed
            if d > r * 0.5 and math.cos(5 * a) < -0.55: continue                  # small notches between the 5 petals
            vx.d[(i, 0, k + 0)] = "yolk" if d < r * 0.3 else kind
            if d < r * 0.3: vx.d[(i, -1, k)] = "yolk"
    emit(q, vx, m, seed)

def leaves(q, pts, seed=0):
    """Leaf tufts: 2-3 small cubes (5 px) per point, three greens."""
    vx = Vx(5.5); rnd = random.Random(seed)
    for (x, y, z) in pts:
        for _ in range(2):
            i, j, k = round((x + rnd.uniform(-4, 4)) / 5.5), round((y + rnd.uniform(-4, 4)) / 5.5), int((z + rnd.uniform(-4, 4)) // 5.5)
            vx.d[(i, j, k)] = "leaf"
            if rnd.random() < 0.6: vx.d[(i + rnd.choice((-1, 1)), j, k)] = "leaf"
            if rnd.random() < 0.3: vx.d[(i, j, k + 1)] = "leaf"
    emit(q, vx, seed=seed)

# ---------------------------------------------------------------- body
def _body():
    q, d = part("Body", (0, 10, 40)); vx = Vx(6)
    VX["Body"] = vx; vx.ell((0, 8, 48), (36, 50, 46), "brown", 2.1)                                   # torso
    for s in (1, -1):
        vx.ell((s * 32, 40, 34), (22, 36, 36), "brown", 2.1)                           # haunches
        vx.box((s * 10, -41, 0), (s * 37, 2, 22), "paw") if s > 0 else vx.box((-37, -41, 0), (-10, 2, 22), "paw")      # front paws
        vx.box((min(s * 36, s * 56), 10, 0), (max(s * 36, s * 56), 78, 17), "brown")     # long hind feet
    vx.paint(lambda x, y, z, v: "cream" if (v == "brown" and y < -14 and abs(x) < 22 and 6 < z < 62) else None)     # cream chest / belly
    fr = vx.front_cells(1)
    for kk in fr:                                                                     # toe lines on the front paws
        x, y, z = vx.ctr(*kk)
        if vx.d[kk] == "paw" and z < 22 and kk[0] % 2 == 0: vx.d[kk] = "brown_d"
    vx.paint(lambda x, y, z, v: "brown_l" if v == "paw" else None)                   # paws a shade lighter than the belly fur
    for (i, j, k) in []:
        if vx.d[(i, j, k)] == "brown_l" and k == 3 and (i, j, k + 1) not in vx.d: vx.d[(i, j, k)] = "brown_d"
    for kk in list(vx.d):                                                             # hind feet: two toe lines on the front face only
        x, y, z = vx.ctr(*kk)
        if abs(x) > 36 and y < 16 and z < 17 and abs(x) in (42, 48) and (kk[0], kk[1] - 1, kk[2]) not in vx.d: vx.d[kk] = "brown_d"
    emit(q, vx, seed=1)
    flower(q, (40, 54, 42), (1, 0.1, 0.1), 7.5, "fpink", 0.4, keys=("Body",))                          # little pink flower: LEFT haunch only

def _wreath():
    """Neck wreath: leaf ring, tilted (front low, back high), flowers as drawn."""
    q = P["Body"]; ring = lambda t, e=0.0: ((52 + e) * math.cos(t), -4 + (47 + e) * math.sin(t), 63 + 8 * math.sin(t))
    leaves(q, [ring(math.radians(a), 1) for a in range(0, 360, 10)], 3)
    leaves(q, [ring(math.radians(a + 5), 4) for a in range(0, 360, 20)], 8)
    for a, kind, r in ((-104, "petal", 10.5), (-76, "petal", 10.5), (-24, "fpink", 10.5), (-156, "fpink", 10.5), (22, "petal", 9.5), (158, "petal", 9.5), (56, "petal", 10), (124, "petal", 10)):
        t = math.radians(a); c = ring(t, 6); n = V((math.cos(t), math.sin(t) * 1.1, 0.25)); flower(q, c, n, r, kind, a * 0.1)

def _tail():
    q, d = part("Tail", (0, 70, 58), "Body"); vx = Vx(6)
    vx.ell((0, 86, 60), (25, 26, 30), "tail", 2.0, noise=0.5, seed=5)
    for s, (y, z) in ((1, (96, 74)), (-1, (92, 48)), (1, (100, 50)), (-1, (102, 70))): vx.ell((s * 10, y, z), (11, 10, 11), "tail", 2.0, noise=0.4, seed=6)     # puffs
    emit(q, vx, seed=2)

# ---------------------------------------------------------------- head
EYE_X, EYE_Z = 25, 112
def _head():
    q, d = part("Head", (0, -10, 80), "Body"); vx = Vx(6)
    VX["Head"] = vx; vx.ell((0, -10, 108), (51, 44, 44), "brown", 2.05)               # round head
    for s in (1, -1): vx.ell((s * 37, -28, 92), (20, 22, 18), "brown", 2.2)          # cheeks
    vx.ell((0, -46, 88), (25, 19, 17), "cream", 2.4)                                  # muzzle
    vx.paint(lambda x, y, z, v: "cream" if (z < 104 and y < -30 and abs(x) < 31) else None)        # cream lower face
    vx.box((-9, -64, 90), (9, -56, 100), "nose")
    fr = vx.front_cells(1)
    for kk in fr:
        x, y, z = vx.ctr(*kk)
        for s in (1, -1):
            pass
    emit(q, vx, seed=3)
    ev = Vx(3)                                                                        # eyes: 3 px print cubes, follow the face
    for s in (1, -1):
        for i in range(-6, 7):
            for k in range(-7, 7):
                dx, dz = i * 3, k * 3 + 1.5; r = math.hypot(dx / 15.5, dz / 17)
                if r > 1: continue
                c = "eye"
                if dz < -6 and r > 0.35: c = "iris"                                     # brown lower half-ring
                if -10 <= dx <= -3 and 3 <= dz <= 10: c = "shine"                       # big highlight upper-left
                if 4 <= dx <= 7 and -9 <= dz <= -6: c = "glint"                         # small glint lower-right
                if r > 0.88: c = "dark"                                                 # dark rim
                x, z = s * EYE_X + dx, EYE_Z + dz; ys = [vx.front_y(x + a, z + b) for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; y = min([v for v in ys if v is not None], default=None)   # all 6 px columns under the 3 px cube
                if y is not None: ev.d[(round(x / 3), math.floor((y - 1.0) / 3), int(z // 3))] = c      # cube fully in front of the face
        # side view: the same eye wraps round the head corner (SIDE shows it at y -43..-20, z 97..127)
        for j in range(-8, 2):
            for k in range(-6, 6):
                dy, dz = j * 3, k * 3 + 1.5; r = math.hypot((dy + 1.5) / 12.5, dz / 15)
                if r > 1: continue
                c = "dark" if r > 0.86 else ("iris" if dz < -6 and r > 0.35 else "eye")
                if -8 <= dy <= -2 and 3 <= dz <= 9: c = "shine"
                y, z = -33 + dy, EYE_Z + dz; xs = [vx.side_x(y + a, z + b, s) for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; xs = [v for v in xs if v is not None]
                if xs: x = max(xs) if s > 0 else min(xs); ev.d[(math.floor((x + 1.0) / 3) + 1 if s > 0 else math.floor((x - 1.0) / 3), round(y / 3), int(z // 3))] = c
        for i in range(-4, 5):                                                       # brow: short slanted bar above the eye, outer end higher
            for k in range(0, 2):
                x = s * (27 + i * 3); z = 137 + k * 3 + i * 0.6; ys = [vx.front_y(x + a, z + b) for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; y = min([v for v in ys if v is not None], default=None)
                if y is not None: ev.d[(round(x / 3), math.floor((y - 1.0) / 3), int(z // 3))] = "dark"
    emit(d, ev, seed=9)
    # mouth: dark line from the nose down and out to both sides (printed)
    ys = lambda x, z: (vx.front_y(x, z) or -60) - 0.6
    pts = [(0, 89), (0, 84), (-6, 80), (-13, 81), (-19, 85)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        for s in (1, -1): bp.bar(d, p3(s * x0, ys(s * x0, z0), z0), p3(s * x1, ys(s * x1, z1), z1), V((0, -1, 0)), 0.026, 0.012, M["mouth"])
    # head wreath: leaves over the head top + 3 flowers
    leaves(q, [(-36, -16, 146), (-24, -24, 151), (-8, -26, 153), (34, -18, 148), (-42, -4, 140), (42, -4, 140),
               (-18, 10, 154), (20, 10, 154), (-50, 16, 136), (50, 16, 136), (-52, -2, 116), (52, -2, 116)], 5)
    flower(q, (15, -20, 140), (0.15, -0.75, 0.65), 14, "petal", 0.3, keys=("Head",))      # big white flower, front-left on top
    for s in (1, -1): flower(q, (s * 40, 12, 128), (s, -0.1, 0.15), 11.5, "fpink", 0.7 * s, keys=("Head",))  # pink flowers at the head sides

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 22, -4, 138), "Head"); vx = Vx(6)
        def hw(z):
            if z < 34: return 13 + 12 * z / 34
            if z < 64: return 25
            return 25 * math.sqrt(max(0.0, 1 - ((z - 64) / 28) ** 2))
        for i in range(-5, 6):
            for k in range(0, 16):
                x, _, z = vx.ctr(i, 0, k); w = hw(z)
                if abs(x) > w: continue
                vx.d[(i, 0, k)] = "brown"; vx.d[(i, 1, k)] = "brown"
                vx.d[(i, -1, k)] = "pink" if (abs(x) < w - 5 and 6 < z < 84) else "brown"       # pink inner on the front face
        R = Matrix.Translation(V((s * 22, -4, 138))) @ Matrix.Rotation(math.radians(s * 11), 4, "Y") @ Matrix.Rotation(math.radians(-22), 4, "X") @ Matrix.Rotation(math.radians(s * 40), 4, "Z")
        emit(q, vx, R, seed=4 + s)

STEPS = [("materials", _materials), ("body", _body), ("wreath", _wreath), ("tail", _tail), ("head", _head), ("ears", _ears)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        P[k].finish()
        if len(D[k].bm.faces): D[k].finish()
    return P

# ---------------------------------------------------------------- checks
def load_sheet():
    import numpy as np
    S = dict(np.load(SCAN)); sheet = {"path": SCAN}
    for v in ("front", "side", "back", "top"):
        m = S[f"{ROW}_{v}_m"]; sheet[v] = {"rgb": S[f"{ROW}_{v}_rgb"], "mask": m, "ground": m.shape[0] - 1, "box": tuple(S[f"{ROW}_{v}_box"])}
    return sheet

def ortho_views(out_dir):
    """Orthographic FRONT / SIDE / BACK / TOP renders (transparent) for the concept comparison."""
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.location.copy(), cam.rotation_euler.copy(), sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y)
    lo, hi = bk.model_bounds(NAME); c = (lo + hi) / 2; s = max(hi - lo) * 1.08
    cam.data.type = "ORTHO"; cam.data.ortho_scale = s; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 720
    for v, d in (("front", V((0, -1, 0))), ("side", V((1, 0, 0))), ("back", V((0, 1, 0))), ("top", V((0, 0, 1)))):
        cam.location = c + d * 10; cam.rotation_euler = (0, 0, 0) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        bk.render_still(os.path.join(out_dir, f"{NAME}_{v}.png"))
    cam.data.type, cam.location, cam.rotation_euler, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y = old

def run(out_dir, mode="sheet"):
    import bpy
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=1.0, azimuth=32.0, elevation=12.0, lens=70, res=1080, margin=0.92)
    if mode in ("score", "all", "sheet"):
        print(ct.score_views(NAME, load_sheet(), os.path.join(out_dir, "score.png")))
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    if mode in ("views", "all", "sheet"): ortho_views(out_dir)
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "wiesenhase.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(os.path.abspath(a[0]), a[1] if len(a) > 1 else "sheet")
