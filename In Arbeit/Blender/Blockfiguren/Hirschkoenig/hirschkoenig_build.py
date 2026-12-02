"""Hirschkoenig - crowned forest stag king (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/hirschkoenig_konzept.webp (4 views, top view, pedestal, head) and Konzept/hirschkoenig_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python hirschkoenig_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
import leg_rig; importlib.reload(leg_rig)
bk.WELD = True
from mathutils import Vector

NAME = "Hirschkoenig"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, stands on a square forest shrine. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view, centre 233), y = column of the side
# view - 645 (minus = front), z = row (488 = ground). Hoof centre y = -4 = plate centre.
# PARTS LIST: crown (diamond frame + gem, 2 arms with 2 prongs each, leaves, tall crystal on a stump, 2 + 2 small crystals), head (wedge muzzle, nose, mouth line,
#   2 brows, 2 almond eyes, 2 ears with light inside, cheek shingles), 2 antlers (beam, fork, 4 tines, twigs, 14 crystals, 3 moss patches each),
#   neck + chest of bark shingles, leaf mane, leaf strip to the rump, 3 gold back spikes, brooch (antler frame, gem, drop, 2 gold scales, 3 leaves per side),
#   2 shoulders (shell, gold band, 4 spikes, crystal, 5 leaves, shingles), barrel with gold belly band, dark belly plate, haunch emblems with gem,
#   4 legs (bark, gold Y guards with spikes, green V + dark plate, cuff of 8 leaves, stone shin, gold ring, split hoof), cape of 9 blades with gold tips
bk.PRESETS["forest"] = dict(bk.PRESETS["abyss"], bg_top=(0.02, 0.055, 0.075), bg_bottom=(0.2, 0.34, 0.3), bloom=0.25, key=(1.0, 0.96, 0.9))
PLAN = {"category": "boss", "preset": "forest"}
COL = dict(bark="#75534A", bark2="#644539", bark3="#4F362F", edge="#9A7569", wood="#5B3E35", wood2="#4B322B", skin="#A8705C", leaf="#6C8634", leaf2="#587028", leafl="#83A03E", leafd="#4C7636", muz="#8A675B",
           gold="#DF9F35", gold2="#F3BC58", cloth="#8F43A8", cloth2="#783794", clothd="#5C2A74", stone="#57525C", stone2="#45414B", dark="#26222B")
LIGHT, G, Y0 = 2.0, 488 + 82, -4                              # 82 px = floor height of the plate
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (G - z) / 100))
def part(key, pivot, parent=None, **k):
    """Part + its decal part (eyes, lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", pivot if isinstance(pivot, Vector) else p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", q.pivot, q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.32 if "gold" in k else 0.6) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#120C0E"), studs=False, rough=0.9))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("eye", (0.95, 0.55, 1.0), 1.6, (0.3, 0.1, 0.4)); glow("glow", (0.5, 0.06, 1.0), 1.0, (0.08, 0.005, 0.12))
    glow("cl", (0.56, 0.12, 1.0), 0.62, (0.5, 0.12, 0.8)); glow("cm", (0.32, 0.03, 0.85), 0.42, (0.3, 0.04, 0.62)); glow("cd", (0.16, 0.01, 0.5), 0.34, (0.16, 0.015, 0.36))

# ---------------------------------------------------------------- shared shapes
def mir(fn):
    for s in (1, -1): fn(s, lambda x, y, z: p3(s * x, y, z))
def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, closed=True, seed=1, jit=0.012, centre=None, wide=(1,)):
    """Masonry of separate chunky plates over rings of points (world) + dark core. mat(i, j); wide = plate widths in columns, picked at random."""
    rnd = random.Random(seed); c = centre or [sum(r, V()) / len(r) for r in R]; n = len(R[0])
    for i in range(len(R) - 1):
        j, end = 0, n if closed else n - 1
        if closed and len(wide) > 1: j = rnd.randint(0, 1); end += j
        while j < end:
            w = min(rnd.choice(wide), end - j); J = [(j + t) % n for t in range(w + 1)]; o = [R[i][t] for t in J] + [R[i + 1][t] for t in J[::-1]]; m = sum(o, V()) / len(o); f = 1 + rnd.uniform(-jit, jit); cc = [c[i]] * (w + 1) + [c[i + 1]] * (w + 1)
            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]
            if w == 1: bp.hexa(q, lo, hi, mat(i, j))
            else: bp.loft(q, [lo, hi], mat(i, j))
            j += w
    if core and closed: bp.loft(q, [[x + (a - x) * core for a in r] for r, x in zip(R, c)], M["ink"])
def leaf(q, a, b, n, w, mats, th=6.0, fold=4.0, wide=0.42, neck=0.45, shoulder=0.0):
    """Thick pointed leaf / shingle a -> b (world) with a straight centre fold; n = side the fold faces; w, th, fold in pixels; mats = (left, right)."""
    u = b - a; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n * (th / 100); r = n * (fold / 100); S = [(0.0, neck, 0.6), (wide * 0.55, 0.9, 1.0), (wide, 1.0, 1.0), (wide + (1 - wide) * 0.55, 0.55 + shoulder, 0.8), (1.0, 0.03, 0.1)]
    R = [[a + u * k - s * x - t, a + u * k + s * x - t, a + u * k + s * x, a + u * k + r * f, a + u * k - s * x] for k, x, f in S]
    bp.loft(q, R, lambda j: M[mats[0] if j in (3, 4, 0) else mats[1]])
LF = (("leaf", "leaf2"), ("leafl", "leaf"), ("leaf2", "leaf"), ("leaf", "leafl"))
BK = (("bark", "bark2"), ("bark2", "bark"), ("bark", "bark"), ("bark2", "bark3"))
def lf(q, f, A, B, w, C, i=0, mats=None, **k):
    """Leaf between sheet points; C = sheet point inside the body (the leaf faces away from it)."""
    a, b = f(*A), f(*B); leaf(q, a, b, (a + b) / 2 - f(*C), w, mats or LF[i % 4], **k)
def crystal(q, a, b, r, waist=0.5, turn=0.5, sides=6):
    """Violet crystal (world points, r in pixels): narrow foot, dark body, light tip facets."""
    d = b - a; h = d.length; d = d.normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))).normalized(); u = d.cross(s); r /= 100
    ring = lambda t, k: [a + d * h * t + (s * math.cos(x) + u * math.sin(x)) * r * k for x in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    bp.loft(q, [ring(-0.08, 0.62), ring(waist, 1.0)], lambda j: M[("cd", "cm", "cm")[j % 3]]); bp.loft(q, [ring(waist, 1.0), ring(1.0, 0.03)], lambda j: M[("cm", "cl", "cl")[j % 3]])
def stud4(q, c, n, up, rx, rz, h, mats=("gold2", "gold"), base=0.03):
    """Flat diamond / pyramid on a surface: half width, half height, rise (BU)."""
    n = n.normalized(); up = (up - n * up.dot(n)).normalized(); s = up.cross(n); o = [c + up * rz, c + s * rx, c - up * rz, c - s * rx]
    bp.loft(q, [[x - n * base for x in o], [x + n * h * 0.2 for x in o], [c + (x - c) * 0.06 + n * h for x in o]], lambda j: M[mats[j % len(mats)]])
GEM = ("cl", "cm", "cd", "cm")
def spike(q, a, b, r, waist=0.28, mats=("gold2", "gold")): bp.gem(q, a, b - a, r / 100, (b - a).length, [M[m] for m in mats], sides=4, turn=0.5, waist=waist)
def beam(q, pts, w, h, mats=("gold2", "gold"), tip=False):
    """Faceted gold trim through [(world point, normal)]; w = width on the surface, h = height, pixels; tip = pointed end."""
    R = []; N = len(pts)
    for i, (c, n) in enumerate(pts):
        u = (pts[min(i + 1, N - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); n = (n - u * n.dot(u)).normalized(); s = u.cross(n); k = 0.12 if tip and i == N - 1 else 1.0
        a = (pts[i][0] - pts[i - 1][0]).normalized() if 0 < i else u; m = k / max(0.62, abs(a.dot(u))); R.append([c + s * (x * w * m / 200) + n * (y * h * k / 100) for x, y in ((-1, -0.6), (1, -0.6), (1, 0.35), (0.55, 0.62), (-0.55, 0.62), (-1, 0.35))])
    for i, (a, b) in enumerate(zip(R, R[1:])): bp.loft(q, [a, b], M[mats[i % len(mats)]])
def limb(q, f, pts, mats=("wood", "wood2"), sides=6, e=0.0):
    """Branch with clear kinks: hexagonal sections through (x, y, z, width)."""
    C = [f(*p[:3]) for p in pts]; s = None; R = []
    for i, c in enumerate(C):
        u = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s = u.cross(V((0, 0, 1)) if abs(u.z) < 0.85 else V((0, 1, 0))) if s is None else s - u * s.dot(u); s = s.normalized(); v = s.cross(u)
        a = (c - C[i - 1]).normalized() if i else u; m = 1 / max(0.75, abs(a.dot(u))); R.append([c + (s * math.cos(t) * m + v * math.sin(t)) * ((pts[i][3] + e) / 200) for t in [2 * math.pi * (j + 0.5) / sides for j in range(sides)]])
    for i, (a, b) in enumerate(zip(R, R[1:])): bp.loft(q, [a, b], lambda j, i=i: M[mats[(i + (j in (0, 1, 2))) % 2]])
def moss(q, f, a, b, w, seed=1, drips=3, out=(0, 0, 0)):
    """Moss cap lying on a branch a -> b (sheet points, w = branch width) with blocky drips on both sides."""
    rnd = random.Random(seed); A, B = f(*a), f(*b); u = (B - A).normalized(); s = u.cross(V((0, 0, 1))).normalized(); v = s.cross(u); k = w / 200
    sec = lambda c, e=1.0: [c + s * x * k * e + v * y * k * e for x, y in ((-1.1, -0.15), (1.1, -0.15), (1.08, 0.5), (0.55, 1.12), (-0.55, 1.12), (-1.08, 0.5))]
    bp.loft(q, [sec(A, 0.97), sec(A + (B - A) * 0.5, 1.06), sec(B, 0.98)], lambda j: M[("leaf2", "leaf", "leafl", "leafl", "leaf", "leaf2")[j]])
    for sg in (1, -1):
        for i in range(drips):
            c = A + (B - A) * ((i + 0.5) / drips) + s * sg * k * 1.04 + v * k * 0.1; L = k * (0.5, 2.0, 0.9, 1.5, 0.3)[(i * 2 + seed + (sg > 0)) % 5]; W = (B - A).length / drips * 0.52; o = s * sg * 0.02; dn = V((0, 0, -1))
            bp.hexa(q, [c - u * W - o, c + u * W - o, c + u * W * 0.5 + dn * L - o, c - u * W * 0.5 + dn * L - o], [c - u * W + o, c + u * W + o, c + u * W * 0.5 + dn * L + o * 0.6, c - u * W * 0.5 + dn * L + o * 0.6], M["leaf" if i % 2 else "leafl"])
def lerp(t, x):
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]
sg = lambda v, e: math.copysign(abs(v) ** e, v)

# ---------------------------------------------------------------- body
BODY = ((-52, 244, 44, 326), (-20, 246, 46, 326), (20, 247, 45, 322), (60, 246, 43, 322), (95, 249, 37, 318), (116, 258, 26, 306))        # y: top row, half width, bottom row
CH = ((150, 20, -117, -90), (170, 25, -124, -80), (190, 31, -127, -68), (210, 41, -134, -54), (230, 49, -143, -38), (255, 52, -148, -26), (285, 49, -146, -24), (312, 39, -138, -30), (338, 22, -126, -44))      # neck + chest: row, half width, front y, back y
def bring(y, a, k=1.0, e=0.0):
    T, W, B = lerp(BODY, y); m, h = (T + B) / 2, (B - T) / 2; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p3(sg(c, 0.7) * (W * k + e), y, m - sg(s, 0.7) * (h * k + e))
def cring(z, a, k=1.0, e=0.0):
    """Neck / chest outline: a = 0 its left side, 90 back, 270 front."""
    W, F, B = lerp(CH, z); m, h = (F + B) / 2, (B - F) / 2; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p3(sg(c, 0.85) * (W * k + e), m + sg(s, 0.85) * (h * k + e), z)

def _body():
    q, d = part("Body", (0, 10, 285)); g = ("gold2", "gold"); N = 16
    ys = [-52, -32, -12, 8, 28, 48, 68, 92, 116]; skin(q, [[bring(y, 360 / N * (j + 0.5)) for j in range(N)] for y in ys], lambda i, j: M["bark"] if (i * 3 + j) % 4 else M["bark2"], 0.8, 0.006, 0.84, seed=3, wide=(1, 2, 2))
    bp.loft(q, [[bring(116, 22.5 * (j + 0.5), 0.96) for j in range(N)], [bring(122, 22.5 * (j + 0.5), 0.7) for j in range(N)]], M["bark2"])
    for a, b in ((-18, 6), (7, 31)): z = 334 if a < 0 else 333; bp.hexa(q, [p3(-26, a, 316), p3(26, a, 316), p3(26, b, 316), p3(-26, b, 316)], [p3(-20, a + 2, z), p3(20, a + 2, z), p3(20, b, z), p3(-20, b, z)], M["stone2"])      # dark belly plates
    bp.gem(q, p3(0, -8, 330), p3(0, -8, 345) - p3(0, -8, 330), 0.13, 0.15, [M["stone2"], M["stone"]], sides=4, waist=0.3)
    zs = [215, 232, 250, 268, 286, 304, 322, 338]; skin(q, [[cring(z, 360 / N * (j + 0.5), 0.97) for j in range(N)] for z in zs], lambda i, j: M["bark2"] if (i + j) % 3 else M["bark3"], 0.8, 0.006, 0.82, seed=5, wide=(1, 2))
    bp.loft(q, [[cring(338, 22.5 * (j + 0.5), 0.97) for j in range(N)], [cring(345, 22.5 * (j + 0.5), 0.5) + V((0, 0, -0.07)) for j in range(N)]], M["bark3"])
    rows(q, ((228, 34, 9, 33, 7), (249, 37, 10, 32, 8), (272, 37, 9, 33, 8), (295, 36, 8, 31, 7), (314, 34, 7, 27, 5)), 8)
    def side(s, f):
        S = lambda y, z: (lambda T, W, B: (f(W * max(0.0, 1 - abs((z - (T + B) / 2) / ((B - T) / 2)) ** 2.86) ** 0.35 + 2.0, y, z), V((s, 0, -0.25))))(*lerp(BODY, y)); beam(q, [S(-44, 320), S(-22, 316), S(4, 308), S(36, 307)], 11, 7, g)      # belly band
        lf(q, f, (36, -30, 312), (35, -30, 347), 16, (0, -30, 312), 3); lf(q, f, (47, 4, 268), (48, 27, 291), 17, (0, 15, 285), 0); lf(q, f, (46, -8, 262), (47, 8, 274), 13, (0, 0, 285), 1)
        # haunch emblem: gold V with two prongs + gem
        E = lambda y, z, e=0.0: (f(71.5 - ((y - 75) / 36) ** 2 * 9 - abs(z - 298) * 0.05 + e, y, z), V((s, (y - 75) / 90, 0)))
        for m in (-1, 1): beam(q, [E(80, 322 - 2, 1), E(80 + m * 20, 304, 1), E(80 + m * (33 if m < 0 else 27), 296, 1), E(80 + m * (39 if m < 0 else 28), 277, 1)], 8.5, 8, g); spike(q, E(80 + m * 13, 304, 2)[0], E(80 + m * 15, 289, 3)[0], 4)
        c, n = E(79, 292, 4); stud4(q, c, n, V((0, 0, 1)), 0.1, 0.185, 0.12, GEM, 0.08)
        for (y, z), (y2, z2), w in (((66, 262), (60, 276), 13), ((82, 260), (86, 282), 15)): lf(q, f, (62, y, z), (70, y2, z2), w, (30, 75, 275), 3)
    mir(side)

def rows(q, R, seed, arc=(183, 357), flare0=1.0):
    """Overlapping bark shingles on the neck / chest front: (row, length, count, width, flare)."""
    rnd = random.Random(seed)
    for r, (z, L, n, w, e) in enumerate(R):
        for i in range(n):
            t = (i + 0.5) / n; a = arc[0] + (arc[1] - arc[0]) * t; m = 1 - 0.18 * abs(2 * t - 1); A, B = cring(z, a, 1, flare0), cring(z + L * m + rnd.uniform(-2, 2), a, 1, e); o = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.1))
            leaf(q, A, B, o, w, (("bark", "bark2"), ("bark2", "bark3"), ("bark", "bark"), ("bark2", "bark2"))[(i * 3 + r * 2) % 4], 6, 3.5, 0.45, 0.95, -0.08)

def _strip():
    """Leaf strip over the back, rump leaves, gold spikes."""
    q = P["Body"]; f0 = p3
    for i, (y, z) in enumerate(((-36, 238), (-8, 243), (18, 244), (44, 243), (70, 244))): lf(q, f0, (0, y, z + 2), (0, y + 44, z - 5), 30, (0, y + 20, z + 80), i + 1)
    lf(q, f0, (0, 94, 246), (0, 138, 268), 32, (0, 100, 300), 1); lf(q, f0, (0, 116, 258), (0, 162, 344), 36, (0, 90, 310), 3)
    def side(s, f):
        for i, (A, B, w) in enumerate((((18, -44, 232), (30, 18, 236), 26), ((12, -20, 242), (28, 24, 248), 26), ((28, -24, 244), (44, 20, 257), 27), ((12, 6, 244), (30, 50, 248), 26), ((30, 8, 249), (46, 46, 260), 24), ((12, 32, 244), (32, 76, 250), 28), ((30, 38, 249), (49, 84, 264), 28),
            ((12, 58, 244), (33, 104, 254), 28), ((30, 66, 250), (50, 114, 273), 30), ((12, 82, 246), (32, 122, 252), 28), ((26, 92, 253), (46, 140, 282), 30), ((10, 100, 249), (22, 160, 289), 30), ((24, 104, 258), (66, 144, 302), 33), ((28, 32, 245), (58, 62, 266), 30), ((30, 52, 242), (64, 88, 271), 34), ((32, 76, 244), (68, 118, 288), 36), ((15, 112, 262), (39, 160, 326), 32))): k = A[1] < 90; lf(q, f, (A[0], A[1], A[2] + 2 * k), (B[0], B[1], B[2] - 7 * k), w, (0, (A[1] + B[1]) / 2 - (30 if A[1] > 95 else 0), 300), i)
    mir(side)
    for a, b in (((0, 44, 247), (0, 62, 213)), ((0, 90, 249), (0, 115, 215)), ((0, 130, 268), (0, 158, 249))): A, B = p3(*a), p3(*b); spike(q, A, B, 9.5, 0.3)

def _brooch():
    q = P["Body"]; g = ("gold2", "gold"); n0 = V((0, -1, 0.12)); F = lambda x, z, e=0.0: p3(x, -153 + (x / 30) ** 2 * 5 + abs(z - 262) * 0.05 - e, z)
    for z0, z1, w, m, e in ((322, 355, 21, ("gold", "gold2"), 2), (302, 331, 21, ("gold2", "gold"), 5)): leaf(q, p3(0, -144 - e, z0), p3(0, -143 - e * 1.4, z1), V((0, -1, -0.1)), w, m, 6, 4, 0.45, 0.9)
    def side(s, f):
        S = lambda x, z, e=0.0: (F(s * x, z, e), V((s * x / 60, -1, 0.1)))
        for A, B, w, i in (((30, -139, 232), (51, -134, 263), 22, 1), ((20, -150, 246), (41, -149, 291), 27, 0), ((15, -149, 286), (21, -146, 319), 20, 2), ((32, -138, 284), (37, -134, 334), 19, 0)): lf(q, f, A, B, w, (0, -100, 265), i)
        beam(q, [S(7, 254, 3), S(19, 243, 2), S(28, 239, 2), S(30, 224, 3)], 8, 8, g, True); beam(q, [S(16, 247, 3), S(20, 258, 2), S(34, 256, 1), S(40, 244, 2)], 6.5, 7, g, True); spike(q, S(9, 279, 2)[0], S(28, 275, 3)[0], 4.5)
    mir(side); c = F(0, 266, 3); stud4(q, p3(0, -153, 238), n0, V((0, 0, 1)), 0.07, 0.13, 0.08); leaf(q, F(0, 280, 2), F(0, 309, 1), n0, 20, g, 6, 5, 0.3, 0.9)
    stud4(q, c, n0, V((0, 0, 1)), 0.175, 0.27, 0.06, ("gold2", "gold", "gold", "gold2"), 0.08); stud4(q, c - V((0, 0.035, 0)), n0, V((0, 0, 1)), 0.13, 0.215, 0.15, GEM, 0.05)

# ---------------------------------------------------------------- legs
LG = {"F": ((282, 50, -74, 25, 33), (300, 51, -75, 26, 34), (322, 51, -76, 25, 32), (344, 51, -78, 22.5, 28), (364, 50, -80, 20, 25), (386, 50, -80, 18.5, 23), (412, 50, -81, 18, 22.5), (450, 50, -82, 19, 23)),
      "B": ((256, 38, 72, 15, 26), (268, 40, 70, 25, 38), (286, 43, 70, 27, 40), (308, 44, 70, 26.5, 40), (330, 46, 70, 24, 37), (350, 48, 74, 21.5, 32), (368, 50, 82, 19.5, 26), (386, 50, 86, 18.5, 22.5), (412, 50, 84, 18, 22.5), (450, 50, 83, 19, 23))}
def _legs():
    g = ("gold2", "gold"); N = 12
    def side(s, f):
        for k, T in LG.items():
            q, d = part(f"Leg{k}{'L' if s > 0 else 'R'}", (s * 50, (-74, 70)[k == "B"], (272, 270)[k == "B"]), "Body"); T2 = [(r[0],) + r[1:] for r in T]
            def pt(a, z, m=1.0, e=0.0): cx, cy, hx, hy = lerp(T2, z); c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return f(cx + sg(c, 0.72) * (hx * m + e), cy + sg(n, 0.72) * (hy * m + e), z)
            zk, yk = ((344, -82), (368, 88))[k == "B"]; zs = [r[0] for r in T if r[0] <= 412]; Z1, Z2 = [z for z in zs if z <= zk], [z for z in zs if z >= zk]; bark = lambda i, j: M["bark"] if (i * 5 + j * 3) % 4 else M["bark2"]
            R = [[pt(30 * (j + 0.5), z) for j in range(N)] for z in Z1]; skin(q, R, bark, 0.75, 0.005, 0.8, seed=11, wide=(1, 2, 2)); up = q
            if k == "B": bp.loft(q, [R[0], [sum(R[0], V()) / N + (x - sum(R[0], V()) / N) * 0.6 + V((0, 0, 0.05)) for x in R[0]]], M["bark2"])
            cx, cy, hx, hy = lerp(T2, zk); J = lambda x, m: [f(cx + x, cy + math.cos(t) * hy * m, zk + math.sin(t) * hy * m) for t in [math.pi * (j + 0.5) / 5 for j in range(10)]]; bp.loft(q, [J(-hx * 0.9, 0.7), J(-hx * 0.8, 0.9), J(hx * 0.8, 0.9), J(hx * 0.9, 0.7)], lambda j: M["bark2" if j % 2 else "bark"])      # knee roll closes the gap when the leg bends
            q = part(f"Shank{k}{'L' if s > 0 else 'R'}", (s * 50, yk, zk), f"Leg{k}{'L' if s > 0 else 'R'}")[0]; skin(q, [[pt(30 * (j + 0.5), z) for j in range(N)] for z in Z2], bark, 0.75, 0.005, 0.8, seed=11, wide=(1, 2, 2))
            skin(q, [[pt(30 * (j + 0.5), z) for j in range(N)] for z in (412, 431, 450)], lambda i, j: M["stone"] if (i + j) % 3 else M["stone2"], 0.75, 0.004, 0.8, seed=12, wide=(1, 2))
            cx, cy = 50, (-82, 81)[k == "B"]; oc = lambda hx, hy, z, y=0.0: [f(cx + sg(math.cos(t), 0.6) * hx, cy + y + sg(math.sin(t), 0.6) * hy, z) for t in [math.pi * (j + 0.5) / 6 for j in range(12)]]
            sk = q; q = part(f"Foot{k}{'L' if s > 0 else 'R'}", (s * 50, cy, 452), f"Shank{k}{'L' if s > 0 else 'R'}")[0]; bp.loft(q, [oc(17, 20, 440), oc(19, 22, 452)], M["stone2"])
            bp.loft(q, [oc(22, 24.5, 449), oc(22.8, 25.5, 464)], lambda j: M[g[(j // 2) % 2]]); bp.loft(q, [oc(19, 22, 463), oc(19.5, 23, 467)], M["dark"])
            for m in (-1, 1):                                   # split hoof: two front toes + heel block
                X = lambda x, y, z: f(cx + m * x, cy + y, z); bp.loft(q, [[X(1, -26, 466), X(14, -25, 466), X(22, -17, 466), X(22, -3, 466), X(1, -3, 466)], [X(1.5, -38, 488), X(17, -36, 488), X(27, -25, 488), X(26, -2, 488), X(1.5, -2, 488)]], M["stone2"])
                bp.loft(q, [[X(1, -2, 466), X(22, -2, 466), X(22, 15, 466), X(15, 23, 466), X(1, 23, 466)], [X(1.5, -1, 488), X(26, -1, 488), X(26, 18, 488), X(18, 27, 488), X(1.5, 27, 488)]], M["stone2"])
            q = sk
            # guards on the front (front legs) and on the outer side: u = pixels across the face (+ = outward / backward)
            def guard(a0, um):
                K = lambda u, z, e=1.5: (lambda c, hx, hy: (pt(c, z, 1.0, e), V((s * math.cos(math.radians(c)), math.sin(math.radians(c)), 0.05))))(a0 + um * u * 1.78, 0, 0)
                beam(q, [K(27, 360, 5), K(13, 373), K(0, 382), K(-2, 407), K(-12, 421), K(-22, 437, 3)], 8, 7, g, True); beam(q, [K(-1, 383), K(-13, 368), K(-23, 353, 5)], 7.5, 6.5, g, True)
                spike(q, K(14, 357, 1)[0], K(23, 341, 5)[0], 5, 0.35); spike(q, K(0, 347, 1)[0], K(0, 333, 3)[0], 4.8, 0.35); spike(q, K(-15, 357, 1)[0], K(-24, 343, 4)[0], 4.2, 0.35)
                c, n = K(0, 359, 1.5); stud4(q, c, n, V((0, 0, 1)), 0.075, 0.115, 0.07, ("leafl", "leaf", "leaf2", "leaf"))
                a = [K(-13, 357, 1)[0], K(0, 360, 1)[0], K(13, 357, 1)[0], K(0, 381, 1)[0]]; bp.hexa(q, [x - n * 0.05 for x in a], [x + n * 0.015 for x in a], M["stone"])
            if k == "F": guard(270, 1); guard(4, 1)
            else: guard(-8, 1); guard(90, -1)
            for i in range(8): a = 45 * i + (270 if k == "F" else 0); z1 = (437, 431, 439)[i % 3]; leaf(q, pt(a, 400 + 2 * (i % 2), 1, -0.5), pt(a + 4, z1, 1, 7 + 2 * (i % 2)), V((s * math.cos(math.radians(a)), math.sin(math.radians(a)), 0.2)), 23, (LF[i % 4], ("bark", "bark2"), ("leafd", "leaf"))[0], 5, 4, 0.4, 0.5, -0.1)
    mir(side)

# ---------------------------------------------------------------- neck + mane
def _neck():
    q, d = part("Neck", (0, -90, 222), "Body"); N = 14; zs = [152, 168, 186, 204, 222]
    skin(q, [[cring(z, 360 / N * (j + 0.5), 0.97) for j in range(N)] for z in zs], lambda i, j: M["bark2"] if (i + j) % 3 else M["bark3"], 0.78, 0.006, 0.82, seed=6, wide=(1, 2)); rows(q, ((176, 30, 7, 23, 5), (192, 33, 8, 26, 7), (209, 38, 9, 30, 8)), 9)
    C = (0, -100, 215)
    for y, z in ((-52, 167), (-27, 196)): stud4(q, p3(0, y, z), V((0, 0.72, 0.7)), V((0, -0.5, 0.6)), 0.095, 0.135, 0.1, base=0.09)
    for A, B, w, i in (((0, -90, 150), (0, -46, 164), 28, 1), ((0, -78, 168), (0, -21, 193), 33, 0), ((0, -64, 192), (0, -15, 217), 34, 2)): lf(q, p3, A, B, w, C, i)
    def side(s, f):
        for i, (A, B, w) in enumerate((((10, -92, 148), (18, -64, 154), 20), ((17, -94, 152), (39, -58, 170), 26), ((22, -100, 157), (51, -76, 184), 25), ((12, -80, 162), (34, -38, 187), 29), ((26, -98, 172), (59, -74, 210), 29), ((24, -84, 172), (46, -46, 200), 28), ((17, -68, 186), (42, -22, 222), 32),
            ((25, -108, 168), (30, -114, 206), 17), ((30, -102, 178), (41, -108, 218), 23), ((31, -92, 182), (46, -88, 216), 22), ((30, -80, 198), (53, -44, 240), 28))): lf(q, f, A, B, w, C, i)
        for i, (A, B, w) in enumerate((((20, -114, 157), (44, -104, 171), 17), ((22, -114, 165), (53, -101, 185), 20), ((20, -120, 176), (41, -117, 199), 19), ((27, -110, 183), (61, -96, 210), 24), ((25, -120, 197), (45, -120, 225), 22))): lf(q, f, A, B, w, (14, -40, 170), (1, 0, 3, 2, 1)[i], fold=5)
        lf(q, f, (24, -62, 206), (37, 0, 226), 28, C, 1); lf(q, f, (34, -66, 214), (55, -20, 246), 28, C, 2)
        for i, (A, B, w) in enumerate((((36, -92, 208), (60, -78, 238), 26), ((34, -106, 210), (49, -112, 246), 24), ((40, -70, 218), (62, -44, 250), 26))): lf(q, f, A, B, w, C, i, BK[i % 4], fold=3)
    mir(side)

# ---------------------------------------------------------------- head
HD = ((-98, 12, 149, 20, 163, 11, 181), (-118, 14, 145, 24, 160, 13, 184), (-139, 11, 150, 23, 160, 12, 185), (-150, 8.5, 158, 13.5, 167, 10, 187), (-163, 7.5, 168, 10.5, 177, 9, 190), (-169, 7, 173, 9.5, 180, 8, 188))      # y, top half width, row, side half width, row, bottom half width, row
def _head():
    q, d = part("Head", (0, -100, 170), "Neck"); R = [[p3(x, y, z) for x, z in ((-t, zt), (t, zt), (w, zw), (b + (w - b) * 0.55, zb - 5), (b, zb), (-b, zb), (-b - (w - b) * 0.55, zb - 5), (-w, zw))] for y, t, zt, w, zw, b, zb in HD]
    for i, (a, b) in enumerate(zip(R, R[1:])): bp.loft(q, [a, b], lambda j, i=i: M["muz"] if i > 2 and j in (0, 1, 7) else M["bark"] if j in (0, 1, 7) else M["bark2"] if (i + j) % 2 else M["bark"])
    nz = lambda y, k: [p3(x * k, y, z) for x, z in ((-7, 170.5), (7, 170.5), (7.6, 174), (3.4, 179), (-3.4, 179), (-7.6, 174))]; bp.loft(q, [nz(-162, 0.9), nz(-171, 1.0), nz(-173, 0.8)], M["dark"])
    for s in (1, -1):
        f = lambda x, y, z: p3(s * x, y, z); L = [f(0, -170.2, 182.5), f(6.5, -169.8, 184), f(10.4, -164, 184), f(11.6, -156, 183.5), f(12.6, -150, 184.2)]
        for a, b, n in zip(L, L[1:], ((0, -1, 0), (s, -1, 0), (s, -0.2, 0), (s, -0.4, 0))): bp.bar(d, a, b, V(n), 0.012, 0.03, M["ink"])
        bp.bar(d, f(0, -171.5, 179), f(0, -170.5, 183), V((0, -1, 0)), 0.014, 0.03, M["ink"])
        # eye on the corner between face and cheek
        c, t, n = f(18, -144.6, 159), V((s * 0.7, 0.7, 0.2)).normalized(), V((s * 0.72, -0.69, 0.08)).normalized(); up = n.cross(t) * -s; up = up if up.z > 0 else -up; E = lambda a, b, e: c + t * (a / 100) + up * (b / 100) + n * e
        al = lambda k, e: [E(a * k, b * k, e) for a, b in ((-10, -2.5), (-2, 2.6), (6, 4.4), (11, 3.4), (5, -3.2), (-3, -4.6))]; bp.loft(d, [al(1.15, -0.05), al(1.15, 0.008)], M["ink"]); bp.loft(d, [al(1.0, 0), al(0.97, 0.022)], M["glow"]); bp.loft(d, [al(0.6, 0.02), al(0.56, 0.034)], M["eye"])
        # brow: inner end low
        b0 = [E(-13, 3, -0.06), E(0, 7, -0.06), E(14, 9, -0.1), E(16, 16, -0.1), E(0, 15, -0.08), E(-13, 10, -0.06)]; b1 = [E(-14, 0, 0.06), E(0, 4.2, 0.08), E(14, 7.2, 0.035), E(14, 12, 0.0), E(0, 10.5, 0.02), E(-13, 6, 0.02)]
        bp.hexa(q, [b0[0], b0[1], b0[4], b0[5]], [b1[0], b1[1], b1[4], b1[5]], M["bark"]); bp.hexa(q, [b0[1], b0[2], b0[3], b0[4]], [b1[1], b1[2], b1[3], b1[4]], M["bark2"])
        # ear
        e = part(f"Ear{'L' if s > 0 else 'R'}", (s * 20, -109, 152), "Head")[0]; A, B = f(18, -114, 155), f(56, -76, 139); n = V((s * 0.74, -0.66, -0.12)); leaf(e, A, B, n, 30, ("bark2", "bark"), 7, 2, 0.42, 0.5)
        u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); leaf(e, A + u * 0.2 + n * 0.03, A + u * 0.84 + n * 0.025, n, 18, ("skin", "skin"), 4, 1, 0.42, 0.5)
        for a, b, w in (((22, -122, 156), (41, -103, 171), 16), ((23, -126, 164), (36, -109, 184), 17), ((20, -129, 172), (28, -114, 196), 16)): lf(q, f, a, b, w, (0, -112, 165), 0, ("muz", "bark"), fold=3)      # cheek shingles

def _crown():
    q = P["Head"]; g = ("gold2", "gold"); n = V((0, -0.94, 0.34)); c = p3(0, -147, 135)
    stud4(q, c, n, V((0, 0, 1)), 0.115, 0.2, 0.055, ("gold2", "gold", "gold", "gold2"), 0.07); stud4(q, c + n * 0.03, n, V((0, 0, 1)), 0.072, 0.13, 0.1, GEM, 0.03)
    limb(q, p3, ((0, -108, 150, 24), (0, -101, 133, 20), (0, -99, 118, 17))); crystal(q, p3(0, -97, 124), p3(0, -92, 51), 14, 0.62, 0.0)
    for x, y, h in ((0, -134, 102), ): leaf(q, p3(x, y, 130), p3(x, y + 4, h), V((0, -1, 0.2)), 14, ("leafd", "leaf2"), 5, 3)
    def side(s, f):
        N = lambda x, y: V((s * x, y, 0.45)); beam(q, [(f(6, -150, 147), N(0.2, -1)), (f(17, -140, 134), N(0.5, -0.9)), (f(28, -126, 126), N(0.7, -0.7)), (f(37, -113, 119), N(0.8, -0.5)), (f(45, -101, 98), N(0.8, -0.5))], 11, 9, g, True)
        beam(q, [(f(17, -139, 133), N(0.5, -0.9)), (f(23, -134, 121), N(0.5, -0.9)), (f(23, -130, 107), N(0.5, -0.9))], 8.5, 7, g, True);
        leaf(q, f(11, -134, 130), f(14, -128, 108), V((s * 0.3, -1, 0.3)), 13, ("leafd", "leaf2"), 5, 3); leaf(q, f(20, -126, 126), f(25, -118, 108), V((s * 0.6, -0.8, 0.3)), 12, ("leaf2", "leafd"), 5, 3)
        crystal(q, f(17, -122, 122), f(19, -120, 94), 5.5); crystal(q, f(34, -110, 112), f(37, -106, 82), 7)
    mir(side)

def _antlers():
    def side(s, f):
        q, d = part(f"Antler{'L' if s > 0 else 'R'}", (s * 16, -110, 138), "Head"); C = lambda a, b, r, w=0.5: crystal(q, f(*a), f(*b), r, w)
        limb(q, f, ((12, -114, 141, 22), (32, -95, 126, 21), (62, -56, 119, 20), (98, 0, 114, 21)), ("wood", "wood2")); limb(q, f, ((92, -8, 115, 20), (108, 12, 105, 20), (134, 46, 84, 20), (137, 52, 76, 19), (136, 52, 58, 18)))
        limb(q, f, ((94, -4, 115, 18), (116, 18, 127, 18), (148, 58, 122, 17), (166, 82, 114, 16), (177, 104, 99, 14)))
        limb(q, f, ((133, 50, 68, 15), (127, 38, 56, 13), (119, 26, 50, 10))); limb(q, f, ((60, -58, 121, 15), (80, -28, 145, 14), (91, -18, 148, 10)))                                             # upper twig, hanging tine
        limb(q, f, ((80, -34, 116, 16), (82, -42, 92, 15), (68, -38, 71, 12), (58, -30, 66, 9))); limb(q, f, ((60, -50, 116, 11), (66, -36, 98, 8))); limb(q, f, ((157, 74, 118, 11), (158, 75, 102, 10))); limb(q, f, ((168, 90, 112, 11), (169, 90, 97, 9))); limb(q, f, ((88, -38, 92, 9), (90, -50, 80, 8)))
        C((136, 54, 66), (135, 58, 17), 10.5, 0.55); C((178, 106, 104), (179, 107, 51), 10, 0.6); C((135, 35, 131), (135, 34, 163), 8.2, 0.35)                                                          # three large ones
        C((121, 30, 51), (109, 0, 28), 6.5); C((124, 34, 52), (122, 22, 33), 4.5); C((119, 24, 53), (112, 6, 47), 4.5); C((88, -20, 148), (115, 12, 139), 6); C((84, -24, 149), (90, -12, 158), 5)
        C((66, -36, 70), (46, -20, 36), 7.5); C((73, -41, 70), (69, -39, 47), 5.2); C((59, -30, 66), (38, -12, 58), 5); C((90, -50, 81), (98, -59, 63), 5.8); C((158, 75, 104), (158, 75, 81), 5.5); C((169, 91, 100), (168, 90, 82), 5.5)
        C((66, -38, 99), (79, -12, 84), 5.5); C((68, -56, 114), (87, -28, 101), 8, 0.45); C((42, -88, 119), (47, -64, 94), 6)
        moss(q, f, (102, 5, 109), (127, 38, 90), 20, 2 + s, 4); moss(q, f, (127, 32, 125.5), (143, 52, 122.5), 17.5, 4, 3); moss(q, f, (66, -50, 118.6), (79, -31, 116.8), 20, 5, 2)
    mir(side)

# ---------------------------------------------------------------- shoulders
def _shoulders():
    g = ("gold2", "gold"); N = 14; S0 = (74, -66); LV = ((224, 12, 24), (232, 21, 36), (246, 26, 43), (268, 28, 44), (292, 28, 43))
    def side(s, f):
        q, d = part(f"Shoulder{'L' if s > 0 else 'R'}", (s * 60, -64, 245), "Body")
        def pt(a, z, e=0.0): hx, hy = lerp(LV, z); c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return f(S0[0] + sg(c, 0.8) * (hx + e), S0[1] + sg(n, 0.8) * (hy + e), z)
        R = [[pt(360 / N * (j + 0.5), z) for j in range(N)] for z, *_ in LV]; skin(q, R, lambda i, j: M["bark"] if (i * 5 + j * 3) % 4 else M["bark2"], 0.72, 0.005, 0.8, seed=7, wide=(1, 2)); T = sum(R[0], V()) / N; bp.loft(q, [[x - V((0, 0, 0.03)) for x in R[0]], R[0], [T + (x - T) * 0.5 + V((0, 0, 0.03)) for x in R[0]]], M["bark"])
        O = lambda a: V((s * math.cos(math.radians(a)), math.sin(math.radians(a)), 0.12))
        for r, (z, n, w) in enumerate(((258, 13, 24), (280, 12, 26))):                  # shingles: longest at the outer side
            for i in range(n): a = -150 + 250 * i / (n - 1) + 8 * r; k = 0.5 + 0.5 * math.cos(math.radians(a + 12)); L = (24 + 14 * k, 20 + 28 * k)[r]; leaf(q, pt(a, z, 0.5 + r), pt(a, min(z + L, 331), 3 + 3 * k + r), O(a), w, BK[(i * 3 + r) % 4], 6, 2.2, 0.45, 0.95, 0.1)
        BA = ((-122, 276), (-104, 268), (-84, 259), (-62, 251), (-36, 245), (-8, 242), (20, 242), (46, 245), (66, 250)); beam(q, [(pt(a, z, 3), O(a) + V((0, 0, 0.35))) for a, z in BA], 13, 9, g)
        for a, L, r in ((-104, 24, 6.5), (-74, 25, 7), (-42, 25, 7.5), (-6, 26, 8), (28, 25, 7), (54, 24, 6.5)): z = lerp(BA, a)[0]; A = pt(a, z - 2, 2); spike(q, A, A + (O(a) * 0.45 + V((0, 0, 0.85))).normalized() * L / 100, r, 0.3)
        crystal(q, f(72, -60, 230), f(72, -57, 193), 8.2, 0.5); C = (70, -62, 250)
        for i, (A, B, w) in enumerate((((100, -26, 250), (118, 14, 276), 24), ((103, -52, 245), (129, -32, 264), 22))): lf(q, f, A, B, w, C, i, th=7, fold=5)
        for i, (a, a1, z1, e, w) in enumerate(((-112, -116, 296, 9, 22), (-88, -90, 291, 11, 25), (-62, -62, 293, 13, 28), (-34, -33, 301, 16, 31), (-2, -2, 305, 17, 34), (30, 32, 296, 16, 31), (56, 62, 284, 15, 27))): leaf(q, pt(a, lerp(BA, a)[0] + 2, 0), pt(a1, z1, e), O(a), w, (("leaf", "leaf2"), ("leafl", "leaf"), ("leaf", "leafd"), ("leafl", "leaf"))[i % 4], 7, 5, 0.42, 0.6)
    mir(side)

# ---------------------------------------------------------------- cape: blade = polygon across two edges (root left/right, bottom left/right, tip)
CAPE = (("A", (34, 112, 268), (40, 126, 272), (74, 130, 354), (112, 176, 374), (113, 181, 421)), ("B", (30, 114, 270), (38, 122, 272), (74, 119, 404), (103, 158, 424), (99, 140, 457)), ("C", (20, 114, 270), (33, 118, 270), (44, 146, 418), (78, 154, 416), (74, 160, 460)), ("D", (8, 117, 268), (22, 116, 268), (17, 148, 424), (49, 146, 414), (31, 153, 457)))
def _cape():
    def blade(key, f, pts, m, piv, s):
        q, d = part(f"Cape{key}", piv, "Body"); a, b, c, e, t = [f(*x) for x in pts]; n = ((e - a).cross(c - b)).normalized(); n = n if n.y > 0 else -n; o = n * 0.035; mid0, mid1 = (a + b) / 2 + n * 0.03, (c + e) / 2 + n * 0.045
        bp.loft(q, [[a - o, b - o, b + o, mid0 + o, a + o], [a + (c - a) * 0.55 - o, b + (e - b) * 0.55 - o, b + (e - b) * 0.55 + o, (mid0 + mid1) / 2 + o, a + (c - a) * 0.55 + o], [c - o, e - o, e + o, mid1 + o, c + o], [t + (c - t) * 0.04 - o, t + (e - t) * 0.04 - o, t + (e - t) * 0.04 + o * 0.6, t + o * 0.7, t + (c - t) * 0.04 + o * 0.6]], lambda j: M[m[0] if j == 2 else m[1] if j == 3 else "clothd"]); return q, n, (a, b, c, e, t)
    for i, (k, *pts) in enumerate(CAPE):
        for s in (1, -1):
            f = lambda x, y, z: p3(s * x, y, z); q, n, (a, b, c, e, t) = blade(f"{k}{'L' if s > 0 else 'R'}", f, pts, (("cloth2", "cloth"), ("cloth2", "cloth2"), ("cloth", "cloth2"), ("cloth", "cloth"))[i], (s * pts[0][0], pts[0][1], pts[0][2]), s)
            if k == "A":                                       # gold edge on both faces + spike
                x = c + (t - c) * 0.46
                for p0, p1, w0, w1 in ((c, x, 0.10, 0.11), (x, t, 0.11, 0.03)):
                    u = (e - t).normalized(); bp.hexa(q, [p0 - n * 0.075, p1 - n * 0.075, p1 + u * w1 * 2.1 - n * 0.075, p0 + u * w0 * 2.1 - n * 0.075], [p0 + n * 0.085, p1 + n * 0.085, p1 + u * w1 * 2.1 + n * 0.085, p0 + u * w0 * 2.1 + n * 0.085], M["gold2" if p0 is c else "gold"])
                spike(q, e + (b - e) * 0.05, e + V((s * 0.13, 0.02, 0.05)), 6, 0.3)
    blade("0", p3, ((-12, 117, 268), (12, 117, 268), (-19.5, 146, 444), (19.5, 146, 444), (0, 149, 473)), ("cloth", "cloth"), (0, 117, 268), 1)

STEPS = [("materials", _materials), ("body", _body), ("strip", _strip), ("brooch", _brooch), ("legs", _legs), ("neck", _neck), ("head", _head), ("crown", _crown), ("antlers", _antlers), ("shoulders", _shoulders), ("cape", _cape)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["bark"], M["bark2"]), M["edge"], 0.006)
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.forest_shrine(NAME, 1.64))
    return P

FRAMES, HIT = 180, 104
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes, looks round, ears flick, the cape sways; the left front hoof paws the ground, the stag bows with raised hoof and stamps at HIT while it throws the antlers up - the forest answers."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; b = P["Body"].obj; none = [(1, 0), (2, 0)]
    rot = lambda k, ax, keys, idle=None: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L) if idle else None)
    # body pitches a little; the legs get the opposite move, so the feet stay planted
    K = (H - 50, H - 22, H - 9, H, H + 8, H + 30); th = list(zip(K, (0, -2.4, -2.6, 1.2, -0.8, 0))); lift = list(zip(K, (0, -0.03, -0.035, -0.07, 0.0, 0)))
    rot("Body", 0, th); bk.drive_keys(b, "location", 2, b.location[2], lift, c, idle=(0.014, 2, 0, L)); bk.drive_keys(b, "location", 0, 0.0, none, c, idle=(0.016, 1, 0.5, L))
    sh = [(2, 0), (13, 1), (H - 8, 1), (H + 14, 0)]                 # weight on the right side while the left hoof works
    bk.drive_keys(b, "delta_location", 0, 0.0, [(f, -0.10 * v) for f, v in sh], c); bk.drive_keys(b, "rotation_euler", 1, 0.0, [(f, r(-1.8 * v)) for f, v in sh], c); rot("Neck", 1, [(f + 3, 2.2 * v) for f, v in sh])
    bk.drive_keys(b, "delta_rotation_euler", 0, 0.0, [(f, r(v)) for f, v in ((13, 0), (25, -0.8), (38, 1.0), (54, -0.7), (66, 0.8), (76, 0))], c)
    S = [(4, 0, 0, 0), (13, 0.08, 0.27, 48), (21, -0.32, 0.23, 16), (27, -0.42, 0, -5), (39, 0.12, 0, 16), (46, 0.09, 0.24, 46), (53, -0.30, 0.2, 14), (58, -0.37, 0, -5), (69, 0.04, 0, 8), (76, 0, 0.06, 20), (89, -0.12, 0.40, 54), (H - 6, -0.16, 0.46, 56), (H - 3, -0.13, 0.30, 36), (H - 1, -0.06, 0.10, 12), (H, 0, 0, 0)]
    fl = PL["floor"]; leg_rig.solve(P["Body"], [dict(hip=P[f"Leg{k}"], knee=P[f"Shank{k}"], foot=P[f"Foot{k}"], sole=[(P[f"Foot{k}"].pivot.y + y, fl) for y in (-0.37, 0.27)], path=S if k == "FL" else None) for k in ("FL", "FR", "BL", "BR")], L, fl)
    rot("Neck", 0, [(H - 52, 0), (H - 22, 12), (H - 9, 13), (H + 2, -6), (H + 14, -3), (H + 36, 0)], (0.8, 2, 0.6)); rot("Neck", 2, [(8, 0), (20, 6), (40, 6), (54, 0)], (1.2, 1, 1.0))
    rot("Head", 0, [(H - 50, 0), (H - 20, 13), (H - 8, 15), (H + 3, -9), (H + 15, -3), (H + 38, 0)], (1.0, 2, 1.4)); rot("Head", 2, [(8, 0), (21, 8), (40, 8), (55, 0)], (1.6, 1, 1.6)); rot("Head", 1, none, (1.1, 1, 2.4))
    for k, s in (("L", 1), ("R", -1)):
        rot(f"Antler{k}", 0, [(H - 6, 0), (H + 4, 1.4), (H + 11, -1.0), (H + 20, 0)], (0.25, 2, 1.0)); t = 34 if s > 0 else 60
        rot(f"Ear{k}", 2, [(t, 0), (t + 4, 13 * s), (t + 8, -3 * s), (t + 12, 9 * s), (t + 17, 0)], (2.0 * s, 2, 0.4)); rot(f"Ear{k}", 1, [(H - 46, 0), (H - 20, 13 * s), (H - 6, 13 * s), (H + 4, -5 * s), (H + 30, 0)])
        rot(f"Shoulder{k}", 1, [(H - 4, 0), (H + 4, -4.5 * s), (H + 12, 1.0 * s), (H + 24, 0)], (0.5 * s, 2, 0.3))
        rot(f"Shoulder{k}", 0, [(H - 48, 0), (H - 20, -5 if s > 0 else 0), (H - 9, -5 if s > 0 else 0), (H + 1, 0)])
    for k, e, s in [("Cape0", 0, 0)] + [(f"Cape{n}{q}", i, s) for i, n in ((1, "D"), (2, "C"), (3, "B"), (4, "A")) for q, s in (("L", 1), ("R", -1))]:      # the wave runs from the middle blade outwards
        t = H + 2 * e; rot(k, 0, [(t - 4, 0), (t + 8, 17 - 1.5 * e), (t + 20, 5), (t + 30, 8 - e), (t + 54 - 2 * e, 0)], (1.5, 2, -0.45 * e))
        if s: rot(k, 1, [(t - 4, 0), (t + 8, -(1.5 + 2.0 * e) * s), (t + 22, -0.6 * e * s), (t + 48 - 2 * e, 0)], (-0.35 * e * s, 1, 0.6 - 0.3 * e))
    for k, v, g, d in (("eye", 0.8, 0.1, -12), ("glow", 1.0, 0.05, -10), ("cl", 0.3, 0.1, 2), ("cm", 0.4, 0.1, 2), ("cd", 0.4, 0.05, 2)): plates.glow_keys(M[k], [(H + d - 8, 0), (H + d + 3, v), (H + d + 18, v * 0.6), (H + d + 48, 0)], c, g, idle=(0.08, 2, 0.5 * d, L))
    return plates.animate_forest_shrine(PL, c, L, H, [(p3(50 + x, y, 486), V((x / 60, (y + 82) / 50, 0.8))) for x, y in ((0, -122), (32, -90), (-30, -90))])

def stage_clip(res=1080):
    """Square clip with room for the raised antlers and the leaf whirl."""
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=30.0, elevation=8.0, lens=85, res=res, margin=0.90)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=30.0, elevation=8.0, lens=85, res=1080, margin=0.88)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hirschkoenig.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
