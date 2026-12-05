"""Wiesenhase - Bubble-Safari-Pet (Wiese, gewoehnlich), gebaut mit den Blockfiguren-Skills (/blockfigur bau) nach
../../../../BubbleSafari/Konzepte/ansichten-wiese.webp, Zeile 1 (FRONT | SIDE | BACK | TOP). KEINE Plattform (Pets).
Bauweise wie die Blockfiguren (Hirschkoenig): Platten-Mauerwerk, Kissen-Bloecke, 3D-Augen, dicke Blaetter.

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
# Built like the Blockfiguren (Hirschkoenig): masonry of separate chunky plates around a dark core, own ink outline + light
# bevel edge per plate, chunky pillow blocks, 3D eyes (rim, dark ball, brown iris, raised highlights), thick folded leaves.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = px from the centre line of FRONT, y = SIDE column - 650 (minus = front),
# z = px above the ground row 287.
# Measured (sheet px): head x +-50 (cheek fur +-60 at z 86..104), y -54..38, z 72..152; muzzle cream x +-30 z 70..104, nose tip y -66;
#   eyes 21 x 30 (taller than wide) at x +-24..30, z 95..125, highlight upper image-left + small dot lower-right, dark brow above;
#   ears 84 long, 50 wide, rounded tip, base (+-20, -4, 142), tip (+-36, 22, 222), pink inner seen in FRONT and SIDE -> face turned ~40 deg;
#   body x +-41, y -40..60, z 0..80; haunches x +-53; front paws x +-(11..41) y -42..-12 z 0..21 (3 toes); hind feet y 2..66;
#   cream bib x +-22 from the wreath down to z 14; neck wreath front z 58, back z 76; tail centre (0, 86, 63) r 26 x 30.
# PARTS LIST: head (plates, lighter forehead, cream lower face, 3 cheek-fur shingles per side, muzzle block + 2 lip puffs + chin,
#   nose, mouth line, 2 brows, 2 eyes), 2 ears (rim body + raised pink inner), head wreath (leaves, big white flower front-left on top,
#   2 pink flowers at the head sides), body (plates, cream bib, 2 haunches, 2 front legs, 2 paws with 2 toe lines, 2 hind feet with
#   2 toe lines), neck wreath (leaves, 2 white front, 2 pink front-side, 2 white side, 2 white back), tail (8 puffs), pink flower LEFT haunch.
PLAN = {"category": "creature", "preset": "studio"}
COL = dict(brown="#E99A57", brown_l="#F2AE6C", brown_d="#D2843F", edge="#FAC690", ink="#24100A", cream="#F8DCC7", cream2="#EFCDB4",
           dark="#7A4224", rim="#3A1A0E", eye="#1C0A05", iris="#7A4020", shine="#FFFFFF", nose="#5A2618", nose_l="#8C4A36",
           pink="#FF9EB9", pink2="#EE86A6", leaf="#6DB33F", leaf2="#4E9A2E", leafl="#8BCB4F", petal="#FFFFFF", petal2="#F1ECE8",
           yolk="#FFD23A", yolk2="#F2B51E", fpink="#F58BB5", fpink2="#FFB6D0", tail="#FFF9F4", tail2="#F5DDDD")
M, P, D = {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, z / 100))
def part(key, pivot, parent=None):
    """Part + its decal part (mouth line, toe lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent))
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    M.update({k: bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(c), studs=False, rough=0.25 if k in ("eye", "shine", "nose") else 0.6) for k, c in COL.items()})

# ---------------------------------------------------------------- shared shapes (as in the Blockfiguren)
sg = lambda v, e: math.copysign(abs(v) ** e, v)
def lerp(t, x):
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]
def mixb(i, j, light=False):
    """Fur plates: mostly the main brown, every 4th darker, light rows on top."""
    k = (i * 3 + j * 5) % 7
    return M["brown_d"] if k == 0 else M["brown_l"] if (k == 3 or light and k in (1, 5)) else M["brown"]

def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, seed=1, jit=0.012, wide=(1,)):
    """Masonry of separate chunky plates over closed rings of points (world) + dark core. mat(i, j); wide = plate widths in columns."""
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

def leaf(q, a, b, n, w, mats, th=5.0, fold=3.0, wide=0.42, neck=0.45, shoulder=0.0):
    """Thick pointed leaf a -> b (world) with a centre fold; n = side the fold faces; w, th, fold in pixels; mats = (left, right)."""
    u = b - a; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n * (th / 100); r = n * (fold / 100)
    S = [(0.0, neck, 0.6), (wide * 0.55, 0.9, 1.0), (wide, 1.0, 1.0), (wide + (1 - wide) * 0.55, 0.55 + shoulder, 0.8), (1.0, 0.03, 0.1)]
    R = [[a + u * k - s * x - t, a + u * k + s * x - t, a + u * k + s * x, a + u * k + r * f, a + u * k - s * x] for k, x, f in S]
    bp.loft(q, R, lambda j: M[mats[0] if j in (3, 4, 0) else mats[1]])
LF = (("leaf", "leaf2"), ("leafl", "leaf"), ("leaf2", "leaf"), ("leaf", "leafl"))

def frame(n, up=V((0, 0, 1))):
    n = V(n).normalized(); u = V(up) - n * V(up).dot(n)
    if u.length < 1e-4: u = V((0, 1, 0)) - n * n.y
    u.normalize(); return n, u, u.cross(n)          # normal, up, side (side = image right when n faces the viewer)

def oct_pts(c, s, u, rx, ru, ch=0.32):
    """Octagon (chamfered rectangle) in the plane (s, u) around c - world vectors, radii in BU."""
    return [c + s * (x * rx) + u * (z * ru) for x, z in ((-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch), (-1, -1 + ch))]

def pillow(q, c, r, mat, n=(0, -1, 0), up=(0, 0, 1), ch=0.32, taper=0.78):
    """Chunky rounded block: centre c (px), radii r = (side, depth along n, up) px; the face towards n is a little smaller."""
    n, u, s = frame(n, up); C = p3(*c); rx, ry, rz = (v / 100 for v in r)
    R = [oct_pts(C + n * (ry * k), s, u, rx * f, rz * f, ch) for k, f in ((-1, taper), (-0.55, 1.0), (0.55, 1.0), (1, taper))]
    bp.loft(q, R, mat)

def flower(q, c, n, r, kind="petal", seed=0.0):
    """5 chunky petal blocks + raised yellow centre, facing n (c, r in px)."""
    n, u, s = frame(n); C = p3(*c); r /= 100; k2 = kind + "2"
    for i in range(5):
        a = math.pi / 2 + seed + 2 * math.pi * i / 5; pc = C + (s * math.cos(a) + u * math.sin(a)) * r * 0.55; ps, pu = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        bp.loft(q, [oct_pts(pc - n * 0.012, pu, ps, r * 0.36, r * 0.44, 0.4), oct_pts(pc + n * 0.012, pu, ps, r * 0.33, r * 0.41, 0.4)], M[kind if i % 2 else k2])
    bp.loft(q, [oct_pts(C, s, u, r * 0.3, r * 0.3, 0.35), oct_pts(C + n * 0.035, s, u, r * 0.24, r * 0.24, 0.35)], lambda j: M["yolk" if j % 2 else "yolk2"])

def tuft(q, pts, n0, seed=1, w=11.0, L=17.0):
    """Leaf tufts: at every point 2 thick leaves fanning out along the path, folds facing out."""
    rnd = random.Random(seed)
    for i, (p, d, out) in enumerate(pts):
        for k in (-1, 1):
            a = p3(*p); dv = (V(d) * k + V(out) * 0.35 + V((0, 0, rnd.uniform(-0.3, 0.3)))).normalized()
            leaf(q, a - dv * 0.02, a + dv * (L + rnd.uniform(-3, 3)) / 100, V(out), w + rnd.uniform(-2, 2), LF[(i * 2 + (k > 0)) % 4], 4.5, 2.5)

# ---------------------------------------------------------------- body
BD = ((0, -28, 50, 30), (6, -33, 58, 37), (18, -37, 66, 41), (32, -39, 71, 41), (46, -39, 68, 38), (58, -37, 58, 34), (68, -34, 44, 30), (78, -30, 28, 26))   # z, front y, back y, half width
def bring(z, a, e=0.0):
    yf, yb, rx = lerp(BD, z); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p3(sg(c, 0.72) * (rx + e), (yf + yb) / 2 + sg(s, 0.72) * ((yb - yf) / 2 + e), z)

def _body():
    q, d = part("Body", (0, 10, 40)); N = 20; zs = [z for z, *_ in BD]
    def mat(i, j):
        a = 360 / N * (j + 0.5); z = (zs[i] + zs[i + 1]) / 2
        if math.sin(math.radians(a)) < -0.86 and 10 < z < 74: return M["cream" if (i + j) % 3 else "cream2"]      # cream bib
        return mixb(i, j, z > 50)
    skin(q, [[bring(z, 360 / N * (j + 0.5)) for j in range(N)] for z in zs], mat, seed=3, wide=(1, 2, 2))
    bp.loft(q, [[bring(0, 18 * (j + 0.5), -1) for j in range(N)], [bring(0, 18 * (j + 0.5), -1) + V((0, 0, 0.04)) for j in range(N)]], M["brown_d"])   # sole
    for s in (1, -1):
        HA = ((3, 11, 21), (10, 16, 28), (22, 18, 31), (36, 18, 31), (50, 15, 27), (60, 10, 19), (66, 5, 10))      # haunch: courses like the body
        R = [[p3(s * 36 + sg(math.cos(math.radians(a)), 0.75) * rx, 40 + sg(math.sin(math.radians(a)), 0.75) * ry, z) for a in [360 / 14 * (j + 0.5) for j in range(14)]] for z, rx, ry in HA]
        skin(q, R, lambda i, j: mixb(i + 2, j, i > 3), seed=4 + s, wide=(1, 2)); c = sum(R[-1], V()) / 14
        bp.loft(q, [R[-1], [c + (x - c) * 0.5 + V((0, 0, 0.02)) for x in R[-1]]], M["brown_l"])                     # closed top
        pillow(q, (s * 43, 34, 8), (11, 32, 8), lambda j: M["brown_l" if j in (3, 4, 5) else "brown"])               # long hind foot
        pillow(q, (s * 23, -19, 32), (12, 12, 20), lambda j: M["brown"])                                              # front leg
        pillow(q, (s * 26, -26, 10.5), (15, 15, 10.5), lambda j: M["brown_l" if j in (4, 5) else "brown"])            # front paw
        for dx in (-5, 5): bp.bar(d, p3(s * 26 + dx, -41.6, 1.5), p3(s * 26 + dx, -40.6, 12), V((0, -1, 0)), 0.018, 0.012, M["ink"])   # toes
        for dx in (-4, 4): bp.bar(d, p3(s * 43 + dx, 1.6, 1.5), p3(s * 43 + dx, 2.0, 10), V((0, -1, 0)), 0.016, 0.012, M["ink"])
    flower(q, (56, 52, 40), (1, 0.1, 0.15), 7.5, "fpink", 0.3)                                  # little pink flower: LEFT haunch only
    leaf(q, p3(55, 58, 36), p3(57, 68, 28), V((1, 0, 0)), 8, LF[0], 4, 2)

def _wreath():
    """Neck wreath: thick leaves hugging the neck (front low, back high), flowers as drawn."""
    q = P["Body"]; Z = lambda t: 66 + 9 * math.sin(t)
    def W(t, e=4.0):
        z = Z(t); yf, yb, rx = lerp(BD, z); c, s = math.cos(t), math.sin(t); return (sg(c, 0.72) * (rx + e), (yf + yb) / 2 + sg(s, 0.72) * ((yb - yf) / 2 + e), z)
    pts = []
    for a in range(0, 360, 15):
        t = math.radians(a); p = W(t); p2 = W(t + 0.1); dv = V(p2) - V(p); out = V((math.cos(t), math.sin(t), 0.25))
        pts.append((p, tuple(dv.normalized()), tuple(out)))
    tuft(q, pts, None, 3, 12, 18)
    for a, kind, r in ((-106, "petal", 12), (-74, "petal", 12), (-150, "fpink", 12), (-30, "fpink", 12), (16, "petal", 11),
                       (164, "petal", 11), (60, "petal", 11), (120, "petal", 11)):
        t = math.radians(a); flower(q, W(t, 9), (math.cos(t), math.sin(t), 0.3), r, kind, a * 0.05)

def _tail():
    q, d = part("Tail", (0, 70, 58), "Body"); rnd = random.Random(5)
    pillow(q, (0, 79, 66), (20, 19, 23), M["tail"], (0, 1, 0), ch=0.4)
    for i, (x, y, z, r) in enumerate(((13, 90, 78, 10), (-12, 91, 76, 10), (14, 90, 49, 10), (-13, 90, 51, 10), (0, 101, 64, 11), (2, 86, 88, 10), (0, 92, 41, 9),
                                      (-18, 92, 63, 8.5), (18, 91, 64, 8.5), (8, 100, 74, 8), (-8, 100, 54, 8), (9, 99, 52, 7.5), (-9, 99, 75, 7.5))):
        n = V((x, y - 76, z - 63)).normalized(); pillow(q, (x, y - 5, z + 3), (r * 1.05, r * 0.9, r), M["tail2" if i % 3 == 1 else "tail"], tuple(n), (0, 0, 1) if abs(n.z) < 0.9 else (0, 1, 0), ch=0.4)

# ---------------------------------------------------------------- head
HD = ((72, -10, 36, 34), (80, -9, 44, 41), (90, -8, 52, 46), (100, -8, 52, 46), (110, -8, 51, 46), (120, -8, 49, 45), (130, -8, 47, 43),
      (139, -8, 43, 40), (146, -8, 37, 35), (151, -8, 29, 28))
HE = 0.58                                                      # superellipse exponent: flat face, rounded corners
def hring(z, a, e=0.0):
    cy, rx, ry = lerp(HD, z); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p3(sg(c, HE) * (rx + e), cy + sg(s, HE) * (ry + e), z)
def head_front(x, z):
    """y of the head surface in front of (x, z) (sheet px)."""
    cy, rx, ry = lerp(HD, z); k = max(0.0, 1 - abs(x / rx) ** (2 / HE)) ** (HE / 2); return cy - ry * k

EYE_X, EYE_Z = 28, 110
def _head():
    q, d = part("Head", (0, -8, 80), "Body"); N = 20; zs = [z for z, *_ in HD]
    def mat(i, j):
        a = 360 / N * (j + 0.5); z = (zs[i] + zs[i + 1]) / 2; x = math.cos(math.radians(a)); front = math.sin(math.radians(a)) < -0.7
        if front and z < 100 and abs(x) < 0.5: return M["cream" if (i + j) % 3 else "cream2"]                     # cream lower face
        if front and z > 100 and abs(x) < 0.12: return M["brown_l"]                                               # lighter forehead stripe
        return mixb(i, j, z > 125)
    skin(q, [[hring(z, 360 / N * (j + 0.5)) for j in range(N)] for z in zs], mat, seed=6, wide=(1, 2, 2))
    top = [hring(151, 18 * (j + 0.5)) for j in range(N)]; c = sum(top, V()) / N
    bp.loft(q, [top, [c + (x - c) * 0.62 + V((0, 0, 0.035)) for x in top]], M["brown_l"])                      # top cap
    # muzzle: block + 2 lip puffs + chin, nose, mouth
    pillow(q, (0, -45, 92), (25, 13, 12), lambda j: M["cream"])
    for s in (1, -1): pillow(q, (s * 9.5, -55, 85), (10.5, 8, 8.5), lambda j: M["cream" if j in (4, 5, 6) else "cream2"])
    pillow(q, (0, -46, 76), (12, 9, 5), M["cream2"])
    pillow(q, (0, -60, 95), (8.5, 5, 5.5), lambda j: M["nose_l" if j in (4, 5) else "nose"], ch=0.45, taper=0.7)
    for s in (1, -1):
        L = [(0, 89.5), (0, 84), (s * 4, 80.5), (s * 9, 79), (s * 14, 79.6), (s * 18, 82.5)]
        for (x0, z0), (x1, z1) in zip(L, L[1:]):
            y0, y1 = -63.4 + abs(x0) * 0.12 - (2.5 if abs(x0) < 1 else 0), -63.4 + abs(x1) * 0.12 - (2.5 if abs(x1) < 1 else 0)
            bp.bar(d, p3(x0, y0, z0), p3(x1, y1, z1), V((0, -1, 0)), 0.02, 0.014, M["ink"])
    # eyes: 3D blocks on the face (rim, dark ball, brown iris below, raised highlights), turned a little outwards
    for s in (1, -1):
        y0 = min(head_front(s * EYE_X + dx, EYE_Z + dz) for dx in (-12, 0, 12) for dz in (-15, 0, 15))
        c = V((s * EYE_X / 100, y0 / 100, EYE_Z / 100)); n, u, sd = frame((s * 0.42, -1, 0)); E = lambda a, b, e: c + sd * (a / 100) + u * (b / 100) + n * e
        ring = lambda rx, rz, e, dx=0.0, dz=0.0, k=12: [E(dx + sg(math.cos(t), 0.62) * rx, dz + sg(math.sin(t), 0.62) * rz, e) for t in [2 * math.pi * (i + 0.5) / k for i in range(k)]]
        bp.loft(q, [ring(12.5, 17, -0.08), ring(12.5, 17, 0.012)], M["rim"])
        bp.loft(q, [ring(10.5, 15, 0.0), ring(10, 14.5, 0.024)], M["eye"])
        bp.loft(q, [ring(7.5, 5, 0.0, 0, -8.5), ring(7, 4.5, 0.027, 0, -8.5)], M["iris"])
        bp.loft(q, [ring(3.6, 4.8, 0.02, -4.5, 5.5, 8), ring(3.2, 4.3, 0.036, -4.5, 5.5, 8)], M["shine"])      # big highlight upper image-left
        bp.loft(q, [ring(1.7, 1.7, 0.02, 5, -6, 8), ring(1.5, 1.5, 0.034, 5, -6, 8)], M["shine"])              # small dot lower-right
        b0 = [E(-14, 19, -0.03), E(0, 21.5, -0.03), E(13, 20, -0.03), E(14, 25, -0.03), E(0, 27, -0.03), E(-14, 24, -0.03)]        # brow: gentle arch, outer end lower
        b0 = [x - n * 0.04 for x in b0]; b1 = [x + n * 0.075 for x in b0]
        bp.hexa(q, [b0[0], b0[1], b0[4], b0[5]], [b1[0], b1[1], b1[4], b1[5]], M["dark"]); bp.hexa(q, [b0[1], b0[2], b0[3], b0[4]], [b1[1], b1[2], b1[3], b1[4]], M["dark"])
    # head wreath: leaves across the head top, big white flower front-left on top, pink flowers at the sides
    pts = []
    for a in range(160, 390, 16):
        p = hring(146, a, 3); p2 = hring(146, a + 6, 3); t = math.radians(a); pts.append((tuple(p * 100), tuple((p2 - p).normalized()), (math.cos(t), math.sin(t), 0.8)))
    tuft(q, pts, None, 5, 12, 17)
    flower(q, (14, -40, 151), (0.15, -0.7, 0.7), 14, "petal", 0.3)
    for s in (1, -1):
        flower(q, (s * 52, 4, 127), (s * 0.85, -0.4, 0.25), 12.5, "fpink", 0.6 * s)
        for A, B in (((48, 14, 134), (54, 28, 142)), ((48, 14, 120), (54, 26, 110)), ((48, -8, 136), (52, -18, 146))):
            leaf(q, p3(s * A[0], A[1], A[2]), p3(s * B[0], B[1], B[2]), V((s, 0, 0.2)), 11, LF[(A[2] > 125) + (s > 0)], 4.5, 2.5)

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 20, -4, 140), "Head")
        A, B = p3(s * 20, -4, 136), p3(s * 42, 26, 226); n = V((s * 0.66, -0.74, 0.08)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.31, 0.07
        prof = ((0.0, 0.46), (0.12, 0.7), (0.3, 0.93), (0.5, 1.0), (0.68, 0.95), (0.82, 0.8), (0.92, 0.56), (0.98, 0.26))
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in prof], lambda j: M["brown_l" if j in (3, 4) else "brown" if j != 0 else "brown_d"])
        pi = ((0.12, 0.42), (0.3, 0.6), (0.5, 0.64), (0.68, 0.58), (0.8, 0.44), (0.88, 0.22))
        bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.018) for k, f in pi], lambda j: M["pink" if j in (3, 4) else "pink2"])

STEPS = [("materials", _materials), ("body", _body), ("tail", _tail), ("head", _head), ("wreath", _wreath), ("ears", _ears)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["brown"], M["brown_l"], M["brown_d"]), M["edge"], 0.006)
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
