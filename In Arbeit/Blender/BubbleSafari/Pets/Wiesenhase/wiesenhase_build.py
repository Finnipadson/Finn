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
# (minus = front), z = px above the ground row 287. Voxel look like the sheet: cubes of 6 px with a printed cube edge
# (each cube face = lighter square + thin darker border, like the sheet), flowers 3.5 px, leaves 5.5 px.
# Measured (sheet px, round 2 = 3x close-up of FRONT/SIDE):
#   head x +-50 (cheek fur +-60 at z 86..104), y -54..38, z 72..152; face front flat, muzzle cream x +-30 z 70..104, nose tip y -66
#   eyes 21 wide x 30 high (taller than wide!) at x +-24, z 95..125, almost black, brown lower part, white highlight 6x9 upper-LEFT
#   (image) + 1 small dot lower-right, thick dark brow band 2 cubes directly above, gently arched; side eye y -40..-20
#   ears: 84 long, max 50 wide at 1/2 height, rounded tip, thick brown rim + RECESSED pink inner, seen in FRONT and SIDE -> turned 38 deg
#   body: torso + chest, haunches x +-53, front paws x +-(11..41) y -42..-10 z 0..23 with 3 toes, hind feet along the ground
#   y 0..72, cream bib x +-20 from the wreath down to z 14 (pointed), neck wreath front z 58, back z 78 (hugs the neck)
#   tail centre y 88 z 60 r 26 x 30, fluffy, pinkish white
# PARTS LIST: head (brown cubes, lighter forehead stripe, cheek fur, cream muzzle + upper-lip puffs, nose with highlight, mouth line,
#   2 brows, 2 eyes front + 2 side eyes), 2 ears (rim, pink inner, darker pink root), head wreath (leaves, big white flower
#   front-left on top, 2 pink flowers at the head sides), body (torso, chest, 2 haunches, 2 front paws with toe lines, 2 hind feet
#   with toe lines, cream bib), neck wreath (leaves hugging the neck, 2 white front, 2 pink front-side, 2 white side, 2 white back),
#   fluffy tail (6 puffs), small pink flower + leaf on the LEFT haunch.
PLAN = {"category": "creature", "preset": "studio"}
COL = dict(brown="#E99A57", brown_l="#F2AC6A", brown_d="#D4884A", dark="#844828", nose="#5A2618", eye="#1C0A05", iris="#6E3818",
           shine="#FFFFFF", glint="#9A5640", cream="#F8DCC7", cream2="#F0CFB8", pink="#FF9EB9", pink2="#EE86A6",
           leaf="#6DB33F", leaf2="#4E9A2E", leaf3="#8BCB4F", petal="#FFFFFF", petal2="#F1ECE8", yolk="#FFD23A",
           fpink="#F58BB5", fpink2="#FFC0D6", tail="#FFF9F4", tail2="#F7E1E1", mouth="#8C4436")
M, P, D, VX = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, z / 100))
def part(key, pivot, parent=None):
    """Part + its print part (eyes, brows, mouth, toe lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent))
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    for k, c in COL.items():
        M[k] = bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(c), studs=True, rough=0.62, cell=1.0, stud=0.86, contrast=0.5)   # printed cube edge
        M[k + "_f"] = bk.stud_mat(f"{NAME}_{k}_flat", bk.hex2lin(c), studs=False, rough=0.62)                          # prints, flowers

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
    def paint(s, fn):
        for kk, v in list(s.d.items()):
            n = fn(*s.ctr(*kk), v)
            if n: s.d[kk] = n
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
SHADES = {"brown": (("brown", 0.62), ("brown_l", 0.24), ("brown_d", 0.14)), "cream": (("cream", 0.78), ("cream2", 0.22)),
          "leaf": (("leaf", 0.5), ("leaf2", 0.3), ("leaf3", 0.2)), "tail": (("tail", 0.68), ("tail2", 0.32)),
          "petal": (("petal", 0.85), ("petal2", 0.15)), "fpink": (("fpink", 0.75), ("fpink2", 0.25))}
def shade(key, i, j, k, s=0):
    if key not in SHADES: return key
    r = h01(i, j, k, s + 7); acc = 0
    for name, w in SHADES[key]:
        acc += w
        if r <= acc: return name
    return SHADES[key][0][0]

def emit(q, vx, Mx=None, seed=0, flat=False):
    """Only the outer faces of the voxels go into the part; Mx = local -> sheet px (rotated parts: ears, flowers).
    UV = cube index -> the printed stud grid draws one lighter square with a thin dark border per cube face (sheet look)."""
    C, d = vx.c, vx.d; T = q._m(); suf = "_f" if flat else ""
    for (i, j, k), key in d.items():
        x0, y0, z0 = i * C - C / 2, j * C - C / 2, k * C; mi = q._mi(M[shade(key, i, j, k, seed) + suf])
        for (dx, dy, dz), quad in FACES.items():
            if (i + dx, j + dy, k + dz) in d: continue
            pts = [V((x0 + a * C, y0 + b * C, z0 + c * C)) for a, b, c in quad]
            if Mx is not None: pts = [Mx @ p for p in pts]
            f = q.bm.faces.new([q.bm.verts.new(T @ (p / 100)) for p in pts]); f.material_index = mi
            for l, (a, b, c) in zip(f.loops, quad):
                l[q.uv].uv = (j + b, k + c) if dx else ((i + a, k + c) if dy else (i + a, j + b))

def sticker(q, x, y, z, n, h, key):
    """Flat printed square (half size h px) facing n ('-y', '+x', '-x') - eyes, brows: no protruding cubes."""
    T = q._m()
    if n == "-y": pts = [(x - h, y, z - h), (x + h, y, z - h), (x + h, y, z + h), (x - h, y, z + h)]
    elif n == "+x": pts = [(x, y - h, z - h), (x, y + h, z - h), (x, y + h, z + h), (x, y - h, z + h)]
    else: pts = [(x, y - h, z - h), (x, y - h, z + h), (x, y + h, z + h), (x, y + h, z - h)]
    f = q.bm.faces.new([q.bm.verts.new(T @ (V(p) / 100)) for p in pts]); f.material_index = q._mi(M[key + "_f"])
    for l in f.loops: l[q.uv].uv = (0, 0)

def frame(c, n, up=V((0, 0, 1))):
    """Local -> sheet px: local x = side, local -y = n (outward face), local z = up projected."""
    n = V(n).normalized(); u = V(up) - n * V(up).dot(n)
    if u.length < 1e-4: u = V((0, 1, 0)) - n * n.y
    u.normalize(); s = u.cross(n)       # local x
    return Matrix(((s.x, -n.x, u.x, c[0]), (s.y, -n.y, u.y, c[1]), (s.z, -n.z, u.z, c[2]), (0, 0, 0, 1)))

def inside(c, keys):
    return any((round(c.x / g.c), round(c.y / g.c), int(c.z // g.c)) in g.d for g in (VX[k] for k in keys if k in VX))

def on_surface(c, n, keys, lift=6.0):
    """Point c moved out along n until it leaves the voxels of the parts `keys` (+ lift px)."""
    c, n = V(c), V(n).normalized()
    for _ in range(120):
        if not inside(c, keys): break
        c = c + n * 1.5
    return c + n * lift

def flower(q, c, n, r, kind="petal", seed=0, up=(0, 0, 1), keys=None, lift=5.0):
    """5-petal flower from 3.5 px cubes, yellow centre one cube higher, facing n; keys = parts it must sit on (surface)."""
    if keys: c = on_surface(c, n, keys, lift)
    vx = Vx(3.5); m = frame(c, n, V(up))
    for i in range(-5, 6):
        for k in range(-6, 6):
            x, _, z = vx.ctr(i, 0, k); z -= 1.75; d = math.hypot(x, z)
            if d > r: continue
            a = math.atan2(z, x) + seed
            if d > r * 0.5 and math.cos(5 * a) < -0.55: continue                  # small notches between the 5 petals
            vx.d[(i, 0, k)] = "yolk" if d < r * 0.3 else kind
            if d < r * 0.3: vx.d[(i, -1, k)] = "yolk"
            elif d < r * 0.75: vx.d[(i, 1, k)] = kind                                 # 2 layers: no paper look from the side
    emit(q, vx, m, seed, flat=True)

def leaves(q, pts, seed=0, n=2):
    """Leaf tufts: small cubes (5.5 px) per point, three greens."""
    vx = Vx(5.5); rnd = random.Random(seed)
    for (x, y, z) in pts:
        for _ in range(n):
            i, j, k = round((x + rnd.uniform(-3, 3)) / 5.5), round((y + rnd.uniform(-3, 3)) / 5.5), int((z + rnd.uniform(-3, 3)) // 5.5)
            vx.d[(i, j, k)] = "leaf"
            if rnd.random() < 0.6: vx.d[(i + rnd.choice((-1, 1)), j, k)] = "leaf"
            if rnd.random() < 0.4: vx.d[(i, j, k + rnd.choice((-1, 1)))] = "leaf"
    emit(q, vx, seed=seed)

def surf_pts(centre, dirs, keys, lift=1.0):
    """Points on the surface of `keys`, shot from `centre` along each direction."""
    return [tuple(on_surface(V(centre), V(d), keys, lift)) for d in dirs]

def line(d, pts, key, w=0.022, th=0.012):
    for a, b in zip(pts, pts[1:]): bp.bar(d, p3(*a), p3(*b), V((0, -1, 0)), w, th, M[key + "_f"])

# ---------------------------------------------------------------- body
def _body():
    q, d = part("Body", (0, 10, 40)); vx = Vx(6); VX["Body"] = vx
    vx.ell((0, 12, 44), (38, 44, 38), "brown", 2.2)                                    # torso
    vx.ell((0, -12, 52), (32, 28, 28), "brown", 2.2)                                   # chest
    def bib(x, y, z, v):
        w = 20 if z > 36 else 20 * (z - 12) / 24
        return "cream" if (v == "brown" and y < -20 and abs(x) < w and z < 74) else None
    vx.paint(bib)                                                                       # cream bib, pointed at the bottom
    for s in (1, -1):
        vx.ell((s * 31, 40, 34), (22, 32, 32), "brown", 2.4)                           # haunches
        vx.ell((s * 42, 32, 8), (12, 32, 9), "brown", 2.6)                             # long hind feet along the ground
        vx.ell((s * 24, -16, 30), (13, 14, 20), "brown", 2.2)                          # front legs
        vx.ell((s * 26, -26, 11), (15, 16, 12), "paw", 2.6)                            # front paws
    vx.paint(lambda x, y, z, v: "brown" if v == "paw" else None)
    emit(q, vx, seed=1)
    for s in (1, -1):                                                                   # toe lines (printed)
        for dx in (-5, 5):
            x = s * 26 + dx; y = (vx.front_y(x, 6) or -42) - 0.4; line(d, [(x, y, 1), (x, y, 13)], "dark")
        for dx in (-4, 4):
            x = s * 42 + dx; y = (vx.front_y(x, 5) or 0) - 0.4; line(d, [(x, y, 1), (x, y, 10)], "dark")
    flower(q, (40, 52, 42), (1, 0.15, 0.1), 7.5, "fpink", 0.4, keys=("Body",))                         # little pink flower: LEFT haunch only
    leaves(q, surf_pts((30, 58, 34), [(1, 0.3, -0.2)], ("Body",)), 11, 1)

def _wreath():
    """Neck wreath: leaves hugging the neck (front low, back high), flowers as drawn."""
    q = P["Body"]; keys = ("Body", "Head"); z = lambda t: 66 + 9 * math.sin(t)
    pts = [tuple(on_surface(V((0, -4, z(t))), V((math.cos(t), math.sin(t), 0)), keys, 1.0)) for t in (math.radians(a) for a in range(0, 360, 7))]
    leaves(q, pts, 3, 3)
    leaves(q, [(x, y, zz + 6) for (x, y, zz) in pts[::3]], 8, 1)
    for a, kind, r in ((-106, "petal", 12.5), (-74, "petal", 12.5), (-150, "fpink", 12.5), (-30, "fpink", 12.5), (18, "petal", 9.5),
                       (162, "petal", 9.5), (58, "petal", 9.5), (122, "petal", 9.5)):
        t = math.radians(a); n = V((math.cos(t), math.sin(t), 0.3))
        flower(q, on_surface(V((0, -4, z(t))), V((math.cos(t), math.sin(t), 0)), keys, 7.0), n, r, kind, a * 0.1)

def _tail():
    q, d = part("Tail", (0, 70, 58), "Body"); vx = Vx(6)
    vx.ell((0, 85, 63), (27, 25, 30), "tail", 2.0, noise=0.7, seed=5)
    for (x, y, z) in ((13, 94, 77), (-11, 95, 74), (14, 93, 47), (-12, 94, 50), (3, 92, 89)):
        vx.ell((x, y, z), (12, 11, 12), "tail", 2.0, noise=0.5, seed=6)           # puffs
    emit(q, vx, seed=2)

# ---------------------------------------------------------------- head
EYE_X, EYE_Z, SEYE_Y = 24, 110, -40     # side eye: narrow, close to the face corner, so from 3/4 it reads as the same eye
def _head():
    q, d = part("Head", (0, -8, 80), "Body"); vx = Vx(6); VX["Head"] = vx
    vx.ell((0, -8, 112), (49, 46, 40), "brown", 3.0)                                    # skull: flat face, rounded corners
    for s in (1, -1): vx.ell((s * 40, 0, 92), (20, 30, 13), "brown", 2.6)             # cheek fur (sticks out at the sides)
    vx.ell((0, -44, 89), (28, 18, 14), "cream", 2.4)                                    # muzzle
    for s in (1, -1): vx.ell((s * 10, -52, 86), (12, 12, 10), "cream", 2.2)           # upper-lip puffs
    vx.paint(lambda x, y, z, v: "cream" if (v == "brown" and z < 100 and y < -36 and abs(x) < 32) else None)
    vx.paint(lambda x, y, z, v: "brown_l" if (v == "brown" and abs(x) < 10 and 100 < z < 140 and y < -40) else None)   # lighter forehead
    for x in (-6, 0, 6): vx.d[(x // 6, -11, 16)] = "nose"                              # nose: 3 cubes top row ...
    vx.d[(0, -11, 15)] = "nose"                                                        # ... 1 cube below (inverted trapezoid)
    for s in (1, -1):                                                                  # flat patch under each eye + brow: one clean plane
        cols = {(i, k) for i in range(math.floor((s * EYE_X - 15) / 6 + 0.5), math.floor((s * EYE_X + 15) / 6 + 0.5) + 1) for k in range(int((EYE_Z - 16) // 6), int((EYE_Z + 23) // 6) + 1)}
        front = {c: min((j for (i, j, k) in vx.d if (i, k) == c), default=None) for c in cols}
        j0 = min(v for v in front.values() if v is not None)
        for (i, k), jm in front.items():
            if jm is not None and jm - j0 <= 1:
                for j in range(j0, jm): vx.d[(i, j, k)] = "brown"                  # only fill one small step
    emit(q, vx, seed=3)
    sticker(d, -4.5, -69.4, 100.5, "-y", 1.5, "glint"); sticker(d, -1.5, -69.4, 100.5, "-y", 1.5, "glint")   # nose highlight
    def fy(x, z):
        ys = [vx.front_y(x + a, z + b) for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; ys = [v for v in ys if v is not None]
        return (min(ys) - 0.4) if ys else None
    def sx(y, z, s):
        xs = [vx.side_x(y + a, z + b, s) for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; xs = [v for v in xs if v is not None]
        return ((max(xs) + 0.4) if s > 0 else (min(xs) - 0.4)) if xs else None
    def eye_col(u, w, ru, rw, hl):
        """u = across (image-left negative), w = up; hl = side of the highlight (-1 = image left)."""
        if abs(u / ru) ** 2.6 + abs(w / rw) ** 2.6 > 1: return None
        if u * hl > 0 and abs(u) in (3, 6) and w in (1.5, 4.5, 7.5): return "shine"      # big highlight 6 x 9 px
        if u * hl < 0 and abs(u) == 6 and w == -7.5: return "shine"                     # small dot opposite, low
        if w < -4 and abs(u) <= 6: return "iris"                                           # brown lower part
        return "eye"
    for s in (1, -1):
        for i in range(-4, 5):                                                          # FRONT eye (highlight image-left = -x for both)
            for k in range(-6, 6):
                u, w = i * 3, k * 3 + 1.5; c = eye_col(u, w, 11, 15.5, -1)
                if c is None: continue
                x, z = s * EYE_X + u, EYE_Z + w; y = fy(x, z)
                if y is not None: sticker(d, x, y, z, "-y", 1.5, c)
        for i in range(-5, 6):                                                          # brow: 2 rows right above, gently arched
            u = i * 3; x = s * EYE_X + u; drop = 3 if abs(i) >= 4 else 0
            for w in (16.5, 19.5):
                z = EYE_Z + w - drop; y = fy(x, z)
                if y is not None: sticker(d, x, y, z, "-y", 1.5, "dark")
        for j in range(-3, 4):                                                          # SIDE eye (highlight towards the front)
            for k in range(-5, 5):
                u, w = j * 3, k * 3 + 1.5; c = eye_col(u, w, 8, 14.5, -1)
                if c is None: continue
                y, z = SEYE_Y + u, EYE_Z + w; x = sx(y, z, s)
                if x is not None: sticker(d, x, y, z, "+x" if s > 0 else "-x", 1.5, c)
            for w in (16.5, 19.5):
                y, z = SEYE_Y + j * 3, EYE_Z + w - (3 if abs(j) == 3 else 0); x = sx(y, z, s)
                if x is not None: sticker(d, x, y, z, "+x" if s > 0 else "-x", 1.5, "dark")
    # mouth: line down from the nose, then a soft smile to both sides (printed)
    my = lambda x, z: (vx.front_y(x, z) or -60) - 0.5
    for s in (1, -1):
        pts = [(0, 89), (0, 85), (s * 5, 81), (s * 11, 80.5), (s * 17, 84)]
        line(d, [(x, my(x, z), z) for x, z in pts], "mouth", 0.026, 0.012)
    # head wreath: leaves over the head top between the ears + 3 flowers
    dirs = [(math.cos(math.radians(a)) * 0.9, -0.25 + 0.5 * (b % 2), math.sin(math.radians(a))) for b in range(2) for a in range(15, 170, 11)]
    leaves(q, surf_pts((0, -8, 112), dirs, ("Head",)), 5, 3)
    flower(q, (14, -24, 140), (0.15, -0.7, 0.7), 14, "petal", 0.3, keys=("Head",))        # big white flower, front-left on top
    for s in (1, -1):
        flower(q, (s * 30, 4, 124), (s * 0.75, -0.55, 0.3), 12.5, "fpink", 0.7 * s, keys=("Head",))  # pink flowers at the head sides
        leaves(q, surf_pts((0, 14, 118), [(s, 0.4, 0.1), (s, -0.1, 0.45)], ("Head",)), 12 + s, 2)

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 21, -6, 140), "Head"); vx = Vx(6)
        def hw(z):
            if z < 0: return 11
            if z < 44: return 11 + 16 * math.sin(math.pi / 2 * z / 44)
            return 27 * math.sqrt(max(0.0, 1 - ((z - 44) / 44) ** 2))
        for i in range(-5, 6):
            for k in range(-2, 15):
                x, _, z = vx.ctr(i, 0, k); w = hw(z)
                if abs(x) > w: continue
                inner = abs(x) < w - 5 and 4 < z < 80
                vx.d[(i, 0, k)] = ("pink2" if z < 16 else "pink") if inner else "brown"      # middle layer: recessed pink inner
                if not inner: vx.d[(i, -1, k)] = "brown"                                      # raised brown rim
                if abs(x) < w - 4: vx.d[(i, 1, k)] = "brown"                                  # rounded back
        R = Matrix.Translation(V((s * 21, -6, 140))) @ Matrix.Rotation(math.radians(s * 14), 4, "Y") @ Matrix.Rotation(math.radians(-18), 4, "X") @ Matrix.Rotation(math.radians(s * 42), 4, "Z")
        emit(q, vx, R, seed=4 + s)

STEPS = [("materials", _materials), ("body", _body), ("tail", _tail), ("head", _head), ("wreath", _wreath), ("ears", _ears)]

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
    bpy.context.scene.eevee.taa_render_samples = 128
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
