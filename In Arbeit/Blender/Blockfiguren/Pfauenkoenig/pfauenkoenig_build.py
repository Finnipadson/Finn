"""Pfauenkoenig - crowned peacock king (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/pfauenkoenig_konzept.webp (4 views, top view, pedestal, head) and Konzept/pfauenkoenig_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python pfauenkoenig_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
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

NAME = "Pfauenkoenig"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, stands on an octagonal royal shrine. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view, centre 257; back 1047), y = column of the side
# view - 600 (minus = front), z = row (493 = ground).
# PARTS LIST: crown (ring of 8 plates, 8 rods, 7 gold blocks, front crystal, navy goblet with hub and spokes, 2 arms with bead + pendant), head (2 back slabs, brow bars,
#   2 almond eyes, gold line under the eye, forehead diamond, 2 cheek crystals, hooked beak, jaw with tongue), neck 5 rows of shingles, gold collar, chest jewel with frame, 2 open loops,
#   3 pendants, belly shingles, gold-edged tongue with diamond, 2 legs (2 x 9 teal + 8 blue thigh feathers, knee with diamonds, 3 shank blocks, 3 + 1 toes with dark claws),
#   2 wings (6 flight feathers, 5 teal, 5 gold band plates, 5 + 3 purple, bracket with gem, 3 gold plates), fan = funnel: 11 eye feathers (gold edge, rib, eye with star;
#   back: rib + diamond), 10 gaps (4 teal + 1 back teal feather, crystal), 6 inner crystals, 2 x 4 crystals behind the neck, front wheel 9 + back wheel 7 small feathers, gold ring, rump coverts
bk.PRESETS["royal"] = dict(bk.PRESETS["abyss"], bg_top=(0.05, 0.03, 0.12), bg_bottom=(0.4, 0.27, 0.36), bloom=0.25, key=(1.0, 0.95, 0.9), rim=(1.0, 0.8, 0.85))
PLAN = {"category": "boss", "preset": "royal"}
COL = dict(navy="#4C4073", navy2="#3D3362", navyl="#5C4E88", edge="#6F66A0", blue="#2F68B5", blue2="#26559A", bluel="#3D7DCB", indigo="#454AA0", plum="#5A3390", teal="#27917F", teal2="#1D7A6C", teald="#175F58", teall="#36B09C",
           purp="#7E4BBC", purp2="#6238A0", purpl="#9A62CE", purpd="#4C2A78", purpd2="#3E2566", pink="#C25FC0", gold="#DDA03A", gold2="#F2BF5E", dark="#2E2A40", red="#B3323A", star="#24103F")
LIGHT, G, Y0 = 2.0, 493 + 76, 5                              # 76 px = floor height of the plate
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (G - z) / 100))
def part(key, pivot, parent=None, **k):
    """Part + its decal part (eyes, lines: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", pivot if isinstance(pivot, Vector) else p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", q.pivot, q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.3 if "gold" in k else 0.6) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#0E0A14"), studs=False, rough=0.9))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("eye", (1.0, 0.86, 1.0), 2.0, (0.4, 0.2, 0.45)); glow("eyel", (0.6, 0.18, 1.0), 1.0, (0.3, 0.06, 0.4)); glow("glow", (0.36, 0.05, 1.0), 1.0, (0.08, 0.01, 0.2))
    glow("clw", (0.85, 0.72, 1.0), 0.45, (0.8, 0.7, 0.95)); glow("cl", (0.5, 0.3, 0.95), 0.4, (0.45, 0.28, 0.85)); glow("cv", (0.26, 0.1, 0.8), 0.4, (0.24, 0.1, 0.65)); glow("cc", (0.1, 0.72, 0.9), 0.5, (0.1, 0.65, 0.8)); glow("cb", (0.02, 0.33, 0.8), 0.45, (0.03, 0.32, 0.7))
    glow("pl", (0.8, 0.32, 1.0), 0.5, (0.65, 0.28, 0.85)); glow("pm", (0.42, 0.06, 0.95), 0.45, (0.35, 0.06, 0.72))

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
def blade(q, a, b, n, w, mats, th=5.0, fold=1.5, cut=11.0, neck=0.8, split=None):
    """Straight plate feather a -> b: nearly constant width, short pointed tip of full thickness, centre fold; split = (share, mats of the lower part) paints a chevron."""
    L = (b - a).length; u = (b - a) / L; n = (n - u * n.dot(u)).normalized(); s = u.cross(n) * (w / 200); t = n * (th / 100); f = n * (fold / 100); c = min(cut / 100, L * 0.45) / L
    sec = lambda k, x, d=0.0: [a + u * L * k - s * x - t, a + u * L * k + s * x - t, a + u * L * k + s * x, a + u * L * (k + d) + f, a + u * L * k - s * x]
    R = [sec(0, neck)] + ([sec(split[0], neck + (1 - neck) * split[0], c * 0.8)] if split else []) + [sec(1 - c, 1.0), sec(1.0, 0.03)]
    k = [-1]
    def mt(j): k[0] += 1; m = split[1] if split and k[0] >= 5 else mats; return M[m[0] if j in (3, 4, 0) else m[1]]
    bp.loft(q, R, mt)
def skirt(q, T, R, mats, k=1.0):
    """Rows of plates round a body table that stand out like roof tiles: (row, length, count, flare, turn)."""
    for r, (z, L, n, e, o) in enumerate(R):
        for i in range(n):
            A = [360 * (i + o + x) / n for x in (0.015, 0.5, 0.985)]; p = lambda a, z, e: oval(T, z, a, k, e)
            top, bot = [p(a, z, -5) for a in A] + [p(a, z, 0.5) for a in A[::-1]], [p(a, z + L + (2.5 if j == 1 else 0), e - 6) for j, a in enumerate(A)] + [p(a, z + L + (2.5 if j == 1 else 0), e) for j, a in enumerate(A[::-1])]; bp.loft(q, [top, bot], M[mats[(i * 2 + r) % len(mats)]])
CRY = {"p": (("pm", "pl", "cl"), ("pl", "clw", "cl")), "c": (("cb", "cv", "cc"), ("cc", "clw", "cl")), "v": (("cv", "cb", "cl"), ("cl", "clw", "cc"))}
def crystal(q, a, b, r, waist=0.5, turn=0.5, sides=6, kind="c"):
    """Two-tone crystal (world points, r in pixels): cyan and lilac facets, darker foot, light tip."""
    d = b - a; h = d.length; d = d.normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))).normalized(); u = d.cross(s); r /= 100; lo, hi = CRY[kind]
    ring = lambda t, k: [a + d * h * t + (s * math.cos(x) + u * math.sin(x)) * r * k for x in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    bp.loft(q, [ring(-0.06, 0.5), ring(waist, 1.0)], lambda j: M[lo[j % 3]]); bp.loft(q, [ring(waist, 1.0), ring(1.0, 0.03)], lambda j: M[hi[j % 3]])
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
def lerp(t, x):
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]
sg = lambda v, e: math.copysign(abs(v) ** e, v)

# ---------------------------------------------------------------- body
BR = ((240, 30, -52, 8), (258, 44, -66, 34), (280, 51, -72, 60), (305, 52, -73, 70), (328, 48, -71, 72), (348, 39, -65, 66), (366, 28, -54, 54), (382, 16, -38, 38))     # row, half width, front y, back y
NK = ((170, 18, -38, -3), (190, 21, -42, 0), (210, 25, -49, 1), (231, 28, -57, 1), (257, 31, -67, 3))
def oval(T, z, a, k=1.0, e=0.0, pw=0.85):
    """Outline point of a body table: a = 0 its left side, 90 back, 270 front."""
    W, F, B = lerp(T, z); m, h = (F + B) / 2, (B - F) / 2; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return p3(sg(c, pw) * (W * k + e), m + sg(s, pw) * (h * k + e), z)
def shingles(q, T, R, mats, seed=1, arc=(0, 360), shoulder=0.18, fold=1.5, th=6):
    """Overlapping shingles round a body table: rows (row, length, count, width, flare)."""
    rnd = random.Random(seed)
    for r, (z, L, n, w, e) in enumerate(R):
        for i in range(n):
            a = arc[0] + (arc[1] - arc[0]) * (i + 0.5 * (r % 2 if arc == (0, 360) else 1)) / n; A, B = oval(T, z, a, 1, 0.5), oval(T, z + L + rnd.uniform(-1.5, 1.5), a, 1, e); blade(q, A, B, V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.1)), w, mats[(i * 3 + r) % len(mats)], th, fold, 9, 0.95)
NAVY = (("navy", "navy2"), ("navy2", "navy"), ("navy", "navy")); BLUE = (("blue", "blue2"), ("bluel", "blue"), ("blue", "blue"), ("blue2", "blue")); TEAL = (("teall", "teal"), ("teal", "teal2"), ("teall", "teall")); PURP = (("purp", "purp2"), ("purpl", "purp"), ("purp2", "purp"))

def _body():
    q, d = part("Body", (0, 0, 330)); N = 16; zs = [r[0] for r in BR]
    skin(q, [[oval(BR, z, 360 / N * (j + 0.5), 0.97) for j in range(N)] for z in zs], lambda i, j: M["navy"] if (i * 3 + j) % 4 else M["navy2"], 0.8, 0.006, 0.82, seed=3, wide=(1, 2))
    for z, e, dz in ((240, 0.6, 0.05), (382, 0.4, -0.05)): R = [oval(BR, z, 360 / N * (j + 0.5), 0.97) for j in range(N)]; c = sum(R, V()) / N; bp.loft(q, [R, [c + (x - c) * e + V((0, 0, dz)) for x in R]], M["navy2"])
    shingles(q, BR, ((262, 34, 9, 25, 3), (288, 32, 9, 27, 3.5), (313, 32, 9, 26, 4), (336, 30, 8, 24, 4), (354, 26, 7, 20, 3)), NAVY, 4, (190, 350), 0.1)
    # rump plug inside the fan ring
    ring = lambda y, r: [p3(r * math.cos(t), y, 333 - r * math.sin(t)) for t in [2 * math.pi * (j + 0.5) / 12 for j in range(12)]]
    bp.loft(q, [ring(30, 44), ring(84, 38), ring(98, 24)], M["navy2"])

def _rump():
    """Coverts that hang out of the gold ring at the back + dark feathers under the tail."""
    q = part("Rump", (0, 60, 330), "Body")[0]
    def c(A, B, w, m, i=0, f=p3, cut=12, **k): a, b = f(*A), f(*B); blade(q, a, b, V((0, 1, 0.2)), w, m, 6, 3, cut, 0.85, **k)
    def side(s, f):
        for A, B, w, m in (((10, 74, 345), (11, 80, 415), 21, TEAL[1]), ((28, 71, 345), (32, 77, 411), 21, TEAL[0])): c(A, B, w, m, f=f)
        c((38, 76, 318), (62, 83, 385), 25, ("indigo", "blue2"), f=f, split=(0.5, BLUE[0])); c((18, 82, 318), (32, 88, 382), 23, ("plum", "purp2"), f=f, split=(0.5, PURP[1])); c((20, 91, 300), (23, 97, 350), 21, ("indigo", "plum"), f=f); c((18, 98, 296), (20, 104, 328), 20, ("teal2", "teald"), f=f)
        for A, B, w, m in (((12, 44, 372), (26, 40, 436), 24, ("purpd", "purpd2")), ((48, 50, 370), (81, 48, 434), 30, ("plum", "purpd")), ((66, 52, 356), (111, 54, 454), 32, ("purp2", "plum")), ((62, 48, 340), (92, 62, 418), 26, ("plum", "purpd"))): c(A, B, w, m, f=f)
    mir(side); c((0, 40, 372), (0, 34, 456), 32, ("purp2", "plum"), cut=18); c((0, 92, 300), (0, 99, 369), 37, ("pink", "pink"), cut=19); c((0, 95, 300), (0, 102, 361), 34, PURP[0], cut=18); c((0, 100, 290), (0, 107, 332), 27, ("teald", "navy2"), cut=13)

def _jewels():
    g = ("gold2", "gold"); q = part("Jewel", (0, -70, 250), "Body")[0]; n = V((0, -1, 0.12)); up = V((0, -0.12, -1)) * -1; F = lambda x, z, e=0.0: p3(x, -76 - (z - 250) * 0.13 - e, z)
    W, h0, h1 = 30, 250, 331; o = [F(0, h0), F(W, 289), F(0, h1), F(-W, 289)]; i = [F(0, h0 + 14), F(W - 10, 289), F(0, h1 - 14), F(-W + 10, 289)]; t = V((0, -0.065, 0.005)); m = [(a + b) / 2 for a, b in zip(o, i)]
    for k in range(4): j = (k + 1) % 4; bp.loft(q, [[o[k] - t, o[j] - t, i[j] - t, i[k] - t], [o[k] + t * 0.5, o[j] + t * 0.5, i[j] + t * 0.5, i[k] + t * 0.5], [m[k] + (o[k] - m[k]) * 0.35 + t, m[j] + (o[j] - m[j]) * 0.35 + t, m[j] + (i[j] - m[j]) * 0.35 + t, m[k] + (i[k] - m[k]) * 0.35 + t]], M[g[k % 2]])
    r8 = lambda k, e: [F(0, 289 - 27 * k, e), F(10 * k, 289 - 13 * k, e), F(20.5 * k, 289, e), F(10 * k, 289 + 13 * k, e), F(0, 289 + 27 * k, e), F(-10 * k, 289 + 13 * k, e), F(-20.5 * k, 289, e), F(-10 * k, 289 - 13 * k, e)]
    bp.loft(q, [r8(1, 0), r8(0.98, 3)], M["cv"]); bp.loft(q, [r8(0.98, 3), r8(0.5, 12)], lambda j: M[("clw", "cc", "cv", "cb", "cl", "cv", "cb", "clw")[j % 8]]); bp.loft(q, [r8(0.5, 12), r8(0.03, 18)], lambda j: M[("cl", "clw", "cc", "cl", "cb", "cl", "clw", "cc")[j % 8]])
    def side(s, f):
        S = lambda x, z: (f(x, -74 + (max(0, x - 18) / 34) ** 2 * 20, z), V((s * x / 60, -1, 0.1))); beam(q, [S(22, 289), S(32, 273), S(46, 290), S(32, 308), S(22, 291)], 7, 7, g); beam(q, [S(14, 309), S(20, 318)], 7, 7, g)
        # collar: closed band round the neck root
        N = lambda x, y: V((s * x, y, 0.5)); beam(q, [(f(0, -76, 268), N(0, -1)), (f(17, -70, 258), N(0.4, -0.9)), (f(34, -52, 245), N(0.8, -0.5)), (f(39, -24, 239), N(1, -0.1)), (f(34, 2, 236), N(0.8, 0.5)), (f(20, 14, 235), N(0.4, 0.9)), (f(0, 18, 235), N(0, 1))], 13, 9, g)
        pendant(f"DropSide{'L' if s > 0 else 'R'}", f(31, -67, 308), 3.6, 4, 27, 8.5, "Jewel")
    mir(side); pendant("DropMid", p3(0, -87, 327), 5, 6, 41, 13, "Jewel")
    # gold-edged tongue between the legs
    q = part("Tongue", (0, -46, 352), "Body")[0]; T = lambda x, z, e=0.0: p3(x, -56 + (z - 345) * 0.28 - e, z); o = [T(-17, 350), T(17, 350), T(17, 398), T(0, 426), T(-17, 398)]; bp.loft(q, [[x + V((0, 0.05, 0)) for x in o], [x + V((0, -0.02, 0)) for x in o]], M["navy2"])
    for s in (1, -1): beam(q, [(T(s * 16, 352, 1), V((0, -1, 0))), (T(s * 16, 397, 1), V((0, -1, 0))), (T(0, 424, 1), V((0, -1, 0)))], 7, 7, g)
    stud4(q, T(0, 402, 2), V((0, -1, 0)), V((0, 0, 1)), 0.075, 0.11, 0.06, ("cc", "cb", "cb", "cc"))

def pendant(key, top, r, gap, L, w, parent):
    """Gold bead + hanging violet crystal; its own part that can swing round the top."""
    q = part(key, top, parent)[0]; d = V((0, 0, -0.01)); hx = lambda z, k: [top + V((math.cos(t) * k / 100, math.sin(t) * k / 100, -z / 100)) for t in [math.pi * (j + 0.5) / 3 for j in range(6)]]
    bp.loft(q, [hx(-1, r * 0.4), hx(r * 0.5, r), hx(r * 1.4, r), hx(r * 2, r * 0.4)], M["gold"]); z0 = r * 1.8 + gap * 0.3
    bp.loft(q, [hx(z0, w * 0.06), hx(z0 + L * 0.47, w)], lambda j: M[("clw", "pl", "pl")[j % 3]]); bp.loft(q, [hx(z0 + L * 0.47, w), hx(z0 + L, w * 0.04)], lambda j: M[("pm", "pl", "pm")[j % 3]])

# ---------------------------------------------------------------- legs
def _legs():
    g = ("gold2", "gold")
    def side(s, f):
        q = part(f"Leg{'L' if s > 0 else 'R'}", (s * 42, -2, 345), "Body")[0]; X, TH = 45, ((312, 15, -26, 22), (330, 24, -44, 34), (352, 25, -44, 32), (375, 23, -38, 28), (404, 17, -22, 22))
        def pt(z, a, e=0.0): W, F, B = lerp(TH, z); c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return f(X + sg(c, 0.85) * (W + e), (F + B) / 2 + sg(n, 0.85) * ((B - F) / 2 + e), z)
        bp.loft(q, [[pt(z, 30 * j + 15) for j in range(12)] for z in (312, 330, 352, 375, 406)], lambda j: M["navy" if j % 3 else "navy2"])
        O = lambda a: V((s * math.cos(math.radians(a)), math.sin(math.radians(a)), 0.15))
        for z, L, n, w, e, mt, o in ((372, 34, 8, 22, 4, NAVY, 10), (350, 46, 8, 24, 9, TEAL, 32), (322, 48, 8, 24, 14, BLUE, 10)):
            for i in range(n): a = o + 360 / n * i; blade(q, pt(z, a, -2), pt(z + L * (1 if i % 2 else 0.84), a + 2, e), O(a), w, mt[i % len(mt)], 5, 1.5, 13, 0.75)
        B = lambda x0, x1, y0, y1, z0, z1, m, c=4: bp.loft(q, [[f(X + x, y, z) for x, y in ((x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c))] for z in (z1, z0)], m)
        q = part(f"Shank{"L" if s > 0 else "R"}", (s * 42, 5, 415), f"Leg{"L" if s > 0 else "R"}")[0]                              # joints: hip, gold knee (bends back like a bird), ankle
        B(-17, 17, -22, 24, 403, 427, M["gold"]); kn = [(-13, 406), (13, 406), (17, 413), (8, 424), (-8, 424), (-17, 413)]; bp.loft(q, [[f(X + x, -21, z) for x, z in kn], [f(X + x * 0.85, -27, 414 + (z - 414) * 0.85) for x, z in kn]], M["gold2"]); stud4(q, f(X + 1, -26.5, 414), V((0, -1, 0)), V((0, 0, 1)), 0.05, 0.065, 0.04, ("cc", "cb", "cb", "cc"))
        oc = [(-14, 405), (14, 405), (19, 414), (12, 425), (-12, 425), (-19, 414)]; bp.loft(q, [[f(X + 16, 1 + y, z) for y, z in oc], [f(X + 20, 1 + y * 0.8, 414 + (z - 414) * 0.8) for y, z in oc]], M["gold2"]); stud4(q, f(X + 19.8, 1, 414), V((s, 0, 0)), V((0, 0, 1)), 0.055, 0.07, 0.035, ("cc", "cb", "cb", "cc"))
        B(-12.5, 12, -13, 15, 426, 442, M["gold2"]); B(-14, 13.5, -15.5, 17, 442.5, 466, M["gold"])
        q = part(f"Foot{"L" if s > 0 else "R"}", (s * 42, 0, 464), f"Shank{"L" if s > 0 else "R"}")[0]; B(-19, 20, -26, 23, 458, 474, M["gold2"]); B(-17, 20, -20, 25, 472, 484, M["gold"]); B(-20, 24, -20, 26, 483, 493, M["dark"], 3)
        for (tx, ty), w in (((-33, -49), 18), ((3, -70), 19), ((39, -49), 18), ((14, 47), 18)):      # 3 front toes + 1 back toe: knuckle block, drop block, big dark claw
            A, T = V((2 + tx * 0.2, (-10 if ty < 0 else 12), 0)), V((tx, ty, 0)); L = (T - A).length; u = (T - A) / L; n = V((-u.y, u.x, 0)) * w / 2; K = lambda a, z, k=1.0: [f(X + (A + u * (L * a) + n * m * k).x, (A + u * (L * a) + n * m * k).y, z) for m in (-1, 1)]
            bx = lambda R, m: bp.loft(q, [K(a, t, k) + K(a2, b, k)[::-1] for a, t, a2, b, k in R], m)
            bx(((0, 461, 0, 486, 1), (0.5, 463, 0.46, 486, 1)), lambda j: M[("gold2", "gold", "gold", "gold")[j]]); bx(((0.52, 464.5, 0.48, 487, 0.96), (0.7, 467, 0.6, 488, 0.96), (0.9, 479, 0.74, 490, 0.9)), lambda j: M[("gold2", "gold", "gold", "gold")[j]])
            bx(((0.7, 477, 0.6, 493, 0.8), (0.95, 478, 0.9, 493, 0.8), (1.06, 484, 1.04, 493, 0.66), (1.13, 492, 1.12, 493, 0.4)), M["dark"])
    mir(side)

# ---------------------------------------------------------------- neck + head
def _neck():
    q = part("Neck", (0, -22, 250), "Body")[0]; N = 14; bp.loft(q, [[oval(NK, z, 360 / N * (j + 0.5), 0.94) for j in range(N)] for z in (170, 190, 210, 231, 262)], M["blue2"])
    skirt(q, NK, ((168, 22, 8, 4, 0), (186, 23, 8, 5, 0.5), (205, 24, 9, 6, 0), (225, 24, 9, 7, 0.5), (245, 20, 9, 7, 0)), ("blue", "bluel", "blue2"), 0.9)
HD = ((-82, 7, 152, 164), (-68, 16, 143, 170), (-50, 24, 139, 183), (-26, 25, 139, 187), (-6, 20, 142, 182))      # y, half width, top, bottom row
def _head():
    q, d = part("Head", (0, -24, 180), "Neck"); g = ("gold2", "gold")
    R = [[p3(x, y, z) for x, z in ((-w * 0.6, t), (w * 0.6, t), (w, t + (b - t) * 0.3), (w, t + (b - t) * 0.65), (w * 0.7, b), (-w * 0.7, b), (-w, t + (b - t) * 0.65), (-w, t + (b - t) * 0.3))] for y, w, t, b in HD]
    for i, (a, b) in enumerate(zip(R, R[1:])): bp.loft(q, [a, b], lambda j, i=i: M["blue2" if i < 2 and j in (0, 1, 7) else "bluel" if j == 0 else "blue" if (i + j) % 2 else "blue2"])
    bx = lambda w, y0, y1, z0, z1, m: bp.hexa(q, [p3(-w, y0, z1), p3(w, y0, z1), p3(w, y1, z1), p3(-w, y1, z1)], [p3(-w + 1, y0, z0), p3(w - 1, y0, z0), p3(w - 1, y1, z0), p3(-w + 1, y1, z0)], M[m]); bx(23, -42, -1, 141, 152, "blue"); bx(26.5, -31, 8, 153, 167, "bluel"); bx(24, -30, -2, 168, 178, "blue2")
    # beak: upper half is a hooked wedge, lower half hangs open
    S = lambda y, w, t, b, k=0.45: [p3(-w * k, y, t), p3(w * k, y, t), p3(w, y, b), p3(-w, y, b)]
    bp.loft(q, [S(-58, 14, 161, 171, 0.7), S(-76, 10, 162, 172), S(-90, 5.5, 168, 178), S(-99, 3, 177, 186)], lambda j: M[("gold2", "gold", "gold", "gold")[j]]); bp.loft(q, [[p3(-3, -99, 178), p3(3, -99, 178), p3(3, -91, 185), p3(-3, -91, 185)], [p3(-2, -102, 187), p3(2, -102, 187), p3(2, -96, 189), p3(-2, -96, 189)], [p3(-0.5, -101, 196), p3(0.5, -101, 196), p3(0.5, -99.5, 196), p3(-0.5, -99.5, 196)]], M["gold"])
    bp.loft(q, [[p3(-17, -44, 168), p3(17, -44, 168), p3(17, -44, 188), p3(-17, -44, 188)], [p3(-15, -60, 172), p3(15, -60, 172), p3(12, -58, 191), p3(-12, -58, 191)]], M["ink"])
    j = part("Jaw", (0, -46, 182), "Head")[0]; J = lambda y, w, z, t: [p3(-w, y, z), p3(w, y, z), p3(w * 0.75, y + t * 0.5, z + t), p3(-w * 0.75, y + t * 0.5, z + t)]
    bp.loft(j, [J(-46, 15, 185, 7), J(-56, 12, 194, 5), J(-67, 7, 203, 5), J(-77, 1.5, 208, 3)], M["gold"]); bp.loft(j, [[p3(-w, y - 3, z - 4), p3(w, y - 3, z - 4), p3(w, y + 2, z), p3(-w, y + 2, z)] for y, w, z in ((-50, 15.5, 184), (-58, 12.5, 193), (-68, 7, 202), (-76, 1.5, 207))], M["ink"])
    for s in (1, -1): f = lambda x, y, z: p3(s * x, y, z); bp.hexa(j, [f(16, -50, 181), f(20, -50, 181), f(3.5, -77, 211), f(0, -77, 211)], [f(16.5, -54, 176), f(20.5, -54, 174), f(4, -82, 206), f(0, -82, 205)], M["gold2"])
    bp.loft(j, [[p3(-8, -62, 182), p3(8, -62, 182), p3(8, -55, 190), p3(-8, -55, 190)], [p3(-6.5, -71, 190), p3(6.5, -71, 190), p3(6.5, -63, 198), p3(-6.5, -63, 198)], [p3(-1.5, -79, 199), p3(1.5, -79, 199), p3(1.5, -73, 203), p3(-1.5, -73, 203)]], M["red"])
    for s in (1, -1):
        f = lambda x, y, z: p3(s * x, y, z); nn = V((s * 0.66, -0.75, 0.02)).normalized()
        a, b = f(10.5, -78, 169), f(27, -53, 154); u = (b - a).normalized(); v = nn.cross(u) * s; v = v if v.z > 0 else -v; c = (a + b) / 2 + nn * 0.01; E = lambda x, y, e: c + u * (x / 100) + v * (y / 100) + nn * e
        al = lambda k, e, w=1.0: [E(x * k, y * k * w, e) for x, y in ((-17, -2), (-3, 5.5), (9, 6), (17, 3), (9, -4.5), (-5, -6.2))]; bp.loft(d, [al(1.16, -0.06, 1.15), al(1.16, 0.012, 1.15)], M["ink"]); bp.loft(d, [al(1, 0), al(0.97, 0.03)], M["glow"]); bp.loft(d, [al(0.6, 0.02, 0.9), al(0.56, 0.045, 0.9)], M["eye"])
        beam(q, [(f(6.5, -82, 163), nn), (f(17, -68, 149), nn), (f(33, -38, 131), V((s, -0.5, 0.3)))], 10, 11, g, True)                      # brow
        beam(q, [(f(13, -72, 172), nn), (f(24, -53, 168), nn), (f(29, -40, 160), V((s, -0.4, 0))), (f(29, -26, 150), V((s, -0.2, 0)))], 6, 6, ("gold", "gold2"), True)    # gold line under the eye
        crystal(q, f(27, -34, 180), f(40, -32, 149), 7.5, 0.5, 0.5, 6, "v"); bp.bar(d, f(3.2, -84.5, 173.5), f(5.4, -80, 171.5), V((s * 0.5, -0.4, 0.8)), 0.02, 0.02, M["ink"])
    n, up = V((0, -0.78, 0.62)), V((0, 0.62, 0.78)); c = p3(0, -72, 142); stud4(q, c, n, up, 0.135, 0.175, 0.05, ("gold2", "gold", "gold", "gold2"), 0.06); stud4(q, c + n * 0.035, n, up, 0.085, 0.12, 0.07, ("cc", "cb", "cb", "clw"), 0.03)

def _crown():
    q = part("Crown", (0, -29, 140), "Head")[0]; g = ("gold2", "gold"); N = 16; cy = lambda z: -29 + (125 - z) * 0.2
    O = lambda r, z, o=0.0, n=N: [p3(r * math.sin(t), cy(z) - r * math.cos(t), z) for t in [2 * math.pi * (j + o) / n for j in range(n)]]
    for j in range(8): a, b = 2 * math.pi * (j + 0.02) / 8, 2 * math.pi * (j + 0.98) / 8; T = [a, (a + b) / 2, b]; P_ = lambda r, t, z: p3(r * math.sin(t), cy(z) - r * math.cos(t), z); bp.loft(q, [[P_(14, t, z) for t in T] + [P_(r, t, z) for t in T[::-1]] for z, r in ((141, 23.5), (125, 27))], M[g[j % 2]])
    BL = [(0, -70, 92), (36, -58, 66), (57, -15, 75), (42, 22, 72), (0, 38, 82)]; BL += [(-x, y, z) for x, y, z in BL[3:0:-1]]                  # foot of the crystal holder / centre of the 7 blocks: the row drops to the back
    P0 = [p3(20 * math.sin(math.pi / 4 * k), -29 - 20 * math.cos(math.pi / 4 * k), 127) for k in range(8)]; P2 = [p3(*b) for b in BL]; hub = p3(0, -15, 52); up = V((0, 0, 1))
    def C(k, t): a, b = P0[k % 8], P2[k % 8]; m = a + V(((b.x - a.x) * 0.22, (b.y - a.y) * 0.22, (b.z - a.z) * 0.62)); return a * (1 - t) ** 2 + m * 2 * t * (1 - t) + b * t * t
    ax = lambda t: p3(0, -29 + 14 * t, 127 - 50 * t); inn = lambda k, t, m=0.93: ax(t) + (C(k, t) - ax(t)) * m
    bp.loft(q, [[inn(k, t) for k in range(8)] for t in (0, 0.35, 0.7, 1)], lambda j: M["navy" if j % 2 else "navy2"])
    mid = lambda k: (inn(k, 1) + inn(k + 1, 1)) / 2 + up * 0.22
    for k in range(8): bp.loft(q, [[inn(k, 0.97), inn(k + 1, 0.97), mid(k)], [x + (hub - x) * 0.9 for x in (inn(k, 1), inn(k + 1, 1), mid(k))]], M["navy" if k % 2 else "navyl"])
    h8 = lambda r, z: [hub + V((math.cos(x) * r, math.sin(x) * r, z)) for x in [math.pi * (i + 0.5) / 4 for i in range(8)]]; bp.loft(q, [h8(0.11, -0.12), h8(0.12, 0.05), h8(0.08, 0.09)], M["gold2"])
    for k in range(8):
        t = math.pi / 4 * k; s = V((math.cos(t), math.sin(t), 0)); end = 0.94; pts = [C(k, x * end) for x in (0, 0.34, 0.67, 1)]; sec = lambda c, u, r: [c + s * x * r + u.cross(s) * y * r for x, y in ((-1, -0.9), (1, -0.9), (1, 0.9), (-1, 0.9))]; us = [(C(k, x * end + 0.03) - C(k, x * end - 0.03)).normalized() for x in (0, 0.34, 0.67, 1)]
        for i in range(3): bp.loft(q, [sec(pts[i], us[i], 0.034), sec(pts[i + 1], us[i + 1], 0.034 + 0.004 * i)], M[g[i % 2]])
        e = P2[k] - hub; bp.bar(q, hub + e * 0.15, hub + e * 0.92 + up * 0.02, up, 0.045, 0.06, M["gold"])
        if k == 0:
            sq = lambda z, r: [p3(x, BL[0][1] + y, z) for x, y in ((-r, -r), (r, -r), (r, r), (-r, r))]; bp.loft(q, [sq(94, 4.5), sq(91, 7), sq(83, 8)], M["gold2"]); hx = lambda z, r: [p3(r * math.sin(x), BL[0][1] - r * math.cos(x), z) for x in [math.pi * i / 3 for i in range(6)]]
            bp.loft(q, [hx(85, 7), hx(63, 17)], lambda j: M[("cb", "cv", "cc", "cb", "cv", "cc")[j]]); bp.loft(q, [hx(63, 17), hx(36, 0.5)], lambda j: M[("cc", "clw", "cb", "clw", "cb", "cc")[j]]); continue
        u = us[3]; n = u.cross(s); box = lambda h, r: [P2[k] + u * h + s * x * r + n * y * r * 0.9 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.loft(q, [box(-0.13, 0.065), box(-0.06, 0.12), box(0.12, 0.138), box(0.16, 0.11)], lambda j: M[g[j % 2]])
    for s in (1, -1):                                                # side arms + pendants
        f = lambda x, z: p3(s * x, -14 - 15 * max(0, (z - 102) / 27), z); limb(q, lambda x, y, z: f(x, z), ((22, 0, 129, 5), (33, 0, 115, 5), (44, 0, 106, 5), (54, 0, 102, 5)), g); limb(q, lambda x, y, z: f(x, z), ((56, 0, 86, 4), (56, 0, 97, 4)), g)
        k = f"DropCrown{'L' if s > 0 else 'R'}"; pendant(k, f(57, 108), 3.6, 3, 37, 12.5, "Crown"); c = f(57, 102); h = lambda r, y: [c + V((r * math.cos(t) / 100, y / 100, r * math.sin(t) / 100)) for t in [math.pi * (i + 0.5) / 4 for i in range(8)]]
        bp.loft(q, [h(5, -6), h(7.5, -4), h(7.5, 4), h(5, 6)], M["gold"]); bp.loft(q, [h(4.2, -5.5), h(2.6, -7.5)], M["cb"]); bp.loft(q, [h(4.2, 5.5), h(2.6, 7.5)], M["cb"])

# ---------------------------------------------------------------- wings: everything lies on one curved surface x = g(y)
GX = ((-50, 42), (-38, 62), (-18, 80), (0, 93), (32, 115), (65, 130), (100, 145), (135, 167))
def _wings():
    g = ("gold2", "gold")
    def side(s, f):
        k = "L" if s > 0 else "R"; q = part(f"Wing{k}", (s * 48, -30, 268), "Body")[0]; fl = part(f"Flight{k}", (s * 84, 0, 318), f"Wing{k}")[0]
        def W(y, z, e=0.0): x = lerp(GX, y)[0] - max(0.0, 284 - z) * 0.55 - max(0.0, z - 380) * 0.06; d = (lerp(GX, y + 4)[0] - lerp(GX, y - 4)[0]) / 8; n = V((1, -d, 0.0)).normalized(); return f(x + n.x * e, y + n.y * e, z)
        def N(y, z=320): d = (lerp(GX, y + 4)[0] - lerp(GX, y - 4)[0]) / 8; return V((s, -d, 0.2 if z > 284 else 0.6)).normalized()
        def w(q, A, B, wd, mats, e0, e1, **kw): blade(q, W(*A, e0), W(*B, e1), N((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), wd, mats, **kw)
        # dark core between body and feathers
        ys = (-34, -10, 20, 50, 74); bp.loft(q, [[f(34, y, 262 + max(0, y) * 0.3), W(y, 268 + max(0, y) * 0.32, -5), W(y, 312 + max(0, y) * 0.2, -6), f(lerp(GX, y)[0] - 34, y, 330)] for y in ys], M["purpd2"])
        for i, (A, B, wd) in enumerate((((-26, 306), (17, 423), 25), ((-12, 310), (42, 437), 25), ((2, 314), (62, 458), 27), ((20, 318), (82, 456), 27), ((34, 322), (101, 472), 28), ((50, 326), (133, 467), 28))): w(fl, A, B, wd, (("plum", "purpd"), ("indigo", "navy"))[i % 2], -10 - 3 * (i % 2), -1 - 5 * (i % 2), th=5, fold=2, cut=24, neck=0.55, split=(0.62, (PURP[0], ("blue", "blue2"))[i % 2]))
        for i, (A, B, wd) in enumerate((((-28, 300), (-9, 354), 23), ((-12, 308), (18, 371), 25), ((6, 314), (46, 385), 27), ((26, 320), (78, 395), 28), ((46, 324), (109, 400), 29))): w(q, A, B, wd, (("teall", "teal"), ("teal", "teal2"))[i % 2], -2, 6 + 2.5 * (i % 2), th=5, fold=2, cut=20, neck=0.8)
        # gold edge band: 5 slanted plates
        U = ((-25, 296), (-9, 306), (12, 314), (34, 320), (57, 325), (80, 329)); Lo = ((-19, 314), (1, 329), (25, 337), (50, 343), (74, 347), (98, 351))
        for i in range(5): a = [W(*U[i], 6), W(*U[i + 1], 6), W(Lo[i + 1][0] - 1.5, Lo[i + 1][1], 11), W(Lo[i][0], Lo[i][1] - 3, 11)]; n = N(U[i][0]); bp.hexa(q, [x - n * 0.05 for x in a], [x + n * (0.045 + 0.012 * (i % 2)) for x in a], M[g[i % 2]])
        for i, (A, B, wd) in enumerate((((-30, 270), (-8, 308), 20), ((-14, 270), (14, 317), 22), ((4, 270), (37, 323), 24), ((22, 274), (60, 328), 25), ((38, 280), (80, 331), 25))): w(q, A, B, wd, (PURP[0], PURP[2])[i % 2], 3, 12 + 2 * (i % 2), th=5, fold=1.5, cut=14, neck=0.85)
        for i, (A, B, wd) in enumerate((((-16, 258), (8, 294), 22), ((2, 256), (30, 299), 23), ((20, 258), (54, 306), 24))): w(q, A, B, wd, (PURP[1], PURP[0])[i % 2], 9, 17 + 2 * (i % 2), th=5, fold=1.5, cut=13, neck=0.85)
        for i, y in enumerate((-26, -6, 14, 34, 54)):                  # roof of the wing: covers the core between body and wing edge, seen from above
            zt = 258 + max(0, y) * 0.32; xe = lerp(GX, y + 14)[0]; blade(q, f(26, y, zt - 3), f(xe - 4, y + 16, zt + 12), V((s * 0.3, 0, 1)), 25, (PURP[1], PURP[0])[i % 2], 5, 2, 12, 0.9); blade(q, f(20, y - 2, zt - 8), f(34 + (xe - 34) * 0.45, y + 8, zt + 1), V((s * 0.2, 0, 1)), 24, (BLUE[0], BLUE[3])[i % 2], 5, 2, 10, 0.9)
        # gold shoulder: bent bracket with gem plate + 3 long pointed plates lying on the purple rows
        def flat(pts, e0, e1, m, k=0.86): c = (sum(y for y, _ in pts) / len(pts), sum(z for _, z in pts) / len(pts)); bp.loft(q, [[W(y, z, e0) for y, z in pts], [W(y, z, e1 - 2) for y, z in pts], [W(c[0] + (y - c[0]) * k, c[1] + (z - c[1]) * k, e1) for y, z in pts]], M[m])
        flat([(-52, 262), (-44, 256), (-36, 262), (-40, 276), (-42, 286), (-52, 286)], 0, 13, "gold"); flat([(-52, 281), (-39, 273), (-28, 280), (-25, 293), (-36, 305), (-51, 297)], 2, 16, "gold2", 0.8); c, n = W(-39, 289, 15.5), N(-39); stud4(q, c, n, V((0, 0, 1)), 0.065, 0.08, 0.05, ("cc", "cb", "cb", "clw"))
        flat([(-46, 258), (-34, 252), (-12, 262), (6, 279), (-14, 275), (-38, 268)], 5, 18, "gold2"); flat([(-18, 258), (-6, 254), (24, 264), (46, 277), (20, 276), (-6, 270)], 8, 20, "gold"); flat([(-32, 255), (-24, 250), (2, 248), (26, 253), (6, 257), (-18, 260)], 5, 17, "gold")
    mir(side)

# ---------------------------------------------------------------- tail fan: funnel that leans back; every feather has its own frame on the line root -> tip
FC = (0, 62, 325); TIPS = ((0, 190, 21), (88, 198, 50), (167, 200, 103), (225, 197, 197), (234, 184, 306), (199, 138, 405))
def frame(s, root, tip):
    """(P(along, across, front), length): along the feather, across = clockwise seen from the front-left, front = side with the eyes."""
    a, b = p3(*root), p3(*tip); a.x *= s; b.x *= s; d = b - a; L = d.length * 100; u = d.normalized(); r = V((d.x, 0, d.z)).normalized(); t = V((r.z, 0, -r.x)); n = t.cross(u); n = n if n.y < 0 else -n; return (lambda i, j, e=0.0: a + u * (i / 100) + t * (s * j / 100) + n * (e / 100)), L, n, u, t
def feather(q, F, L, w, r0, gold=9.0, drop=26, low=52, th=3.5, mats=("navy", "navy2"), w0=0.3):
    """Wide blade with a cut pointed tip and a gold edge that wraps both faces."""
    prof = [(r0, w * w0), (L * 0.55, w * 0.68), (L - low, w * 0.94), (L - drop, w), (L, 0.8)]; bp.loft(q, [[F(i, -h, -th), F(i, h, -th), F(i, h, th), F(i, 0, th + 1.5), F(i, -h, th)] for i, h in prof], lambda j: M[mats[1] if j == 2 else mats[0]])
    o = [(L - low, w * 0.94 + 1), (L - drop, w + 1), (L + 1.5, 0)]; k = gold; inn = [(L - low - 1, w * 0.94 - k * 0.8), (L - drop - k * 0.3, w - k), (L - k * 1.35, 0)]
    for s in (1, -1):
        for i in (0, 1): Q = [o[i], o[i + 1], inn[i + 1], inn[i]]; c = (sum(x for x, _ in Q) / 4, sum(y for _, y in Q) / 4); B = lambda e, m: [F(c[0] + (x - c[0]) * m, s * (c[1] + (y - c[1]) * m), e) for x, y in Q]; bp.loft(q, [B(-th - 4, 0.8), B(-th - 1.5, 1), B(th + 1.5, 1), B(th + 4, 0.8)], M["gold2" if i else "gold"])
def blade2(q, F, i0, i1, j0, j1, h, e, m, th=3.0, cut=16):
    """Narrow straight feather from (i0, j0) to (i1, j1) in a feather frame."""
    X = lambda t: j0 + (j1 - j0) * t; R = [(0.0, 0.5), (0.5, 0.9), (1 - cut / (i1 - i0), 1.0), (1.0, 0.12)]; bp.loft(q, [[F(i0 + (i1 - i0) * t, X(t) - h * k, e - th), F(i0 + (i1 - i0) * t, X(t) + h * k, e - th), F(i0 + (i1 - i0) * t, X(t) + h * k, e + th * 0.4), F(i0 + (i1 - i0) * t, X(t), e + th), F(i0 + (i1 - i0) * t, X(t) - h * k, e + th * 0.4)] for t, k in R], lambda j: M[m[0] if j in (3, 4) else m[1]])
def eye(q, d, F, c, hl, hw):
    """Gold-framed glowing almond eye with a dark four-pointed star (front face)."""
    al = [(1, 0), (0.45, 0.72), (0, 1), (-0.45, 0.72), (-1, 0), (-0.45, -0.72), (0, -1), (0.45, -0.72)]; A = lambda k, e, o=0.0: [F(c + x * (hl * k + o), y * (hw * k + o), e) for x, y in al]; O, I = A(1, 5), A(0.84, 5); O1, I1 = A(0.98, 8.5), A(0.86, 8.5)
    for i in range(8): j = (i + 1) % 8; bp.hexa(q, [O[i], O[j], I[j], I[i]], [O1[i], O1[j], I1[j], I1[i]], M["gold2"])
    bp.loft(d, [A(0.86, 4), A(0.86, 6.2)], M["glow"]); bp.loft(d, [A(0.62, 6), A(0.6, 7)], M["eyel"]); bp.loft(d, [A(0.34, 7), A(0.32, 7.6)], M["eye"])
    st = [F(c + x * hl * 0.62, y * hw * 0.74, 0) for x, y in [((1, 0.17)[i % 2] * math.cos(i * math.pi / 4) * (1 if i % 2 == 0 else 1.2), (1, 0.17)[i % 2] * math.sin(i * math.pi / 4) * (1 if i % 2 == 0 else 1.5)) for i in range(8)]]; m = F(c, 0, 1) - F(c, 0, 0)
    for i in (1, 3, 5, 7): a, b, e_ = st[i], st[(i + 1) % 8], st[(i + 2) % 8]; o = F(c, 0, 0); bp.hexa(d, [x + m * 6.5 for x in (o, a, b, e_)], [x + m * 9 for x in (o, a, b, e_)], M["star"])

def _fan():
    LN = []
    for k, tip in enumerate(TIPS):
        for s in ((1,) if k == 0 else (1, -1)):
            q, d = part(f"Fan{k}" + ("" if k == 0 else "L" if s > 0 else "R"), FC, "Body"); F, L, n, u, t = frame(s, FC, tip); feather(q, F, L, 33, 42); c = L - (82, 82, 80, 74, 70, 62)[k]
            for a, b, e in ((42, c - 28, 3), (42, L - 70, -3.5)): sg_ = 1 if e > 0 else -1; bp.loft(q, [[F(i, -2.4, e), F(i, 2.4, e), F(i, 1.8, e + 4.5 * sg_), F(i, -1.8, e + 4.5 * sg_)] for i in (a, b)], M["gold"])
            eye(q, d, F, c, 34, 23); stud4(q, F(L - 60, 0, -3), -n, u, 0.135, 0.16, 0.09)
        LN.append(tip)
    for k in range(5):                                               # gaps: teal feathers + crystals
        A, B = TIPS[k], TIPS[k + 1]; tip = tuple((a + b) / 2 for a, b in zip(A, B)); rl = lambda T: math.dist(T, FC); m = (rl(A) + rl(B)) / 2 / rl(tip); tip = tuple(c + (x - c) * m for x, c in zip(tip, FC))
        for s in (1, -1):
            q = part(f"Gap{k + 1}{'L' if s > 0 else 'R'}", FC, "Body")[0]; F, L, n, u, t = frame(s, FC, tip); sp = math.dist(A, B) / 100
            blade2(q, F, 44, L - 26, -3, -15 * sp, 9.5, 4, ("teall", "teal")); blade2(q, F, 44, L - 46, 4, 13 * sp, 9.5, 5.5, ("teal2", "teal")); blade2(q, F, 44, L - 100, -10, -30 * sp, 12, 8, ("teal", "teal2")); blade2(q, F, 44, L - 118, 10, 28 * sp, 12, 10.5, ("teal2", "teald"))
            blade2(q, F, 60, L - 24, 0, 0, 8, -6, ("teal", "teal")); crystal(q, F(L - 62, 0, 5), F(L - 12, 0, 7), 13, 0.45, 0.5, 6, "c")
            if k in (2, 3): crystal(q, F((92, 96, 100)[k - 1], -2, 10), F((138, 138, 134)[k - 1], 0, 20), 11, 0.5, 0.0, 6, "v")
    g = ("gold2", "gold")
    for s in (1, -1):                                                # front tuft: crystals on two steep teal feathers behind the neck
        q = part(f"Tuft{'L' if s > 0 else 'R'}", FC, "Body")[0]
        for tip, c, rr, w in (((46, 136, 60), 36, 12, 14), ((54, 107, 108), 36, 12, 14), ((66, 84, 148), 34, 12, 13), ((78, 63, 186), 32, 12, 12), ((98, 50, 228), 28, 10, 11)):
            a, b = p3(s * 16, 56, 312), p3(*tip); b.x *= s; u = (b - a).normalized(); n = V((s * 0.75, -0.66, 0)); n = (n - u * n.dot(u)).normalized(); back = -n * 0.05
            blade(q, a + back, b - u * 0.1 + back, n, w * 2, ("teal", "teal2"), 4, 2, 24, 0.4); blade(q, a + back * 2, b - u * 0.32 + back * 2 + V((0, 0.1, 0)), n, w * 2.6, ("teal2", "teald"), 4, 2, 24, 0.4); crystal(q, b - u * (c / 100), b + n * 0.02, rr, 0.5, 0.0, 6, "v")
    small = lambda q, s, root, tip, w, r0, st, mt=("navyl", "navy"): (lambda F, L, n, u, t: (feather(q, F, L, w, r0, 6.5, 16, 34, 3, mt, w0=0.45), stud4(q, F(L - 24, 0, 3), n, u, 0.045, 0.055, 0.035, ("cc", "cb", "cb", "cc")) if st else 0))(*frame(s, root, tip))
    q = part("WheelFront", FC, "Body")[0]
    for tip, w in (((0, 84, 200), 15), ((48, 92, 210), 15), ((80, 99, 236), 15), ((95, 101, 272), 15), ((94, 96, 312), 14)):
        for s in ((1,) if tip[0] == 0 else (1, -1)): small(q, s, (0, 50, 325), tip, w, 34, True)
    q = part("WheelBack", (0, 80, 333), "Body")[0]
    for tip, w in (((0, 152, 198), 20), ((49, 140, 219), 19), ((88, 150, 247), 17), ((101, 136, 298), 17)):
        for s in ((1,) if tip[0] == 0 else (1, -1)): small(q, s, (0, 82, 333), tip, w, 40, False, ("navy2", "navy") if tip[0] in (49, 101) else ("navyl", "navy"))
    for j in range(8):                                               # gold ring at the root
        a, b = [math.radians(-100 + 200 * (j + o) / 8) for o in (0.02, 0.98)]; R = lambda r, y: [p3(r * math.sin(a), y, 333 - r * math.cos(a)), p3(r * math.sin(b), y, 333 - r * math.cos(b))]; sec = lambda y, i, o: R(i, y) + R(o, y)[::-1]; bp.loft(q, [sec(54, 39, 50), sec(60, 37, 53), sec(118, 37, 53), sec(124, 40, 49)], M[g[j % 2]])

STEPS = [("materials", _materials), ("body", _body), ("rump", _rump), ("jewels", _jewels), ("legs", _legs), ("neck", _neck), ("head", _head), ("crown", _crown), ("wings", _wings), ("fan", _fan)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["navy"], M["navy2"]), M["edge"], 0.006)
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.royal_shrine(NAME, 1.36))
    return P

FRAMES, HIT = 180, 104
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes, looks round, scratches the floor twice with the left foot; then it bows and half closes the wheel, throws wheel and wings open at HIT with a cry;
    the wheel quivers, its eyes light up from the middle to the edge and the throne answers."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; b = P["Body"].obj; none = [(1, 0), (2, 0)]
    def rot(k, ax, keys, idle=None, ch="rotation_euler"): bk.drive_keys(P[k].obj, ch, ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L) if idle else None)
    # body pitches and ducks; the legs get the opposite move, so the feet stay planted
    T = (H - 52, H - 20, H - 7, H + 2, H + 10, H + 30); th = list(zip(T, (0, 4.0, 4.6, -2.6, -1.0, 0))); lift = list(zip(T, (0, -0.12, -0.145, 0.02, 0.0, 0)))
    rot("Body", 0, th); bk.drive_keys(b, "location", 2, b.location[2], lift, c, idle=(0.012, 2, 0, L)); bk.drive_keys(b, "location", 0, 0.0, none, c, idle=(0.014, 1, 0.5, L))
    sh = [(3, 0), (12, 1), (58, 1), (71, 0)]                        # weight on the right foot while the left one scratches
    bk.drive_keys(b, "delta_location", 0, 0.0, [(f, -0.13 * v) for f, v in sh], c); rot("Body", 1, [(f, -3.0 * v) for f, v in sh]); rot("Neck", 1, [(f + 3, 3.5 * v) for f, v in sh])
    rot("Body", 0, [(12, 0), (21, -1.4), (33, 1.6), (45, -1.2), (57, 1.4), (69, 0)], None, "delta_rotation_euler")
    S = [(5, 0, 0, 0), (13, 0.10, 0.20, 40), (20, -0.20, 0.19, 12), (25, -0.30, 0, -3), (35, 0.10, 0, 14), (41, 0.09, 0.17, 40), (47, -0.19, 0.16, 12), (51, -0.27, 0, -3), (60, 0.05, 0, 10), (65, 0.05, 0.07, 16), (71, 0, 0, 0)]
    fl = PL["floor"]; leg_rig.solve(P["Body"], [dict(hip=P[f"Leg{k}"], knee=P[f"Shank{k}"], foot=P[f"Foot{k}"], sole=[(p3(0, y, 0).y, fl) for y in (-76, 52)], path=S if k == "L" else None) for k in "LR"], L, fl)
    rot("Neck", 0, [(H - 52, 0), (H - 20, 10), (H - 8, 12), (H + 3, -9), (H + 24, -5), (H + 46, 0)], (1.0, 2, 0.6)); rot("Neck", 2, [(6, 0), (18, 7), (42, 7), (54, 0)], (1.3, 1, 1.0))
    rot("Head", 0, [(H - 50, 0), (H - 18, 8), (H - 8, 10), (H + 4, -11), (H + 24, -6), (H + 47, 0)], (1.2, 2, 1.4)); rot("Head", 2, [(6, 0), (17, 11), (28, 8), (42, 13), (55, 0)], (1.8, 1, 1.6)); rot("Head", 1, [(H + 8, 0), (H + 14, 3), (H + 20, -3), (H + 26, 2), (H + 34, 0)], (1.2, 1, 2.4))
    rot("Jaw", 0, [(H - 46, 0), (H - 20, -10), (H - 4, -10), (H + 3, 13), (H + 26, 10), (H + 40, 0)], (1.5, 2, 1.0))
    for i, (k, a) in enumerate((("DropCrownL", 13), ("DropCrownR", 13), ("DropSideL", 9), ("DropSideR", 9), ("DropMid", 10))):       # pendants lag behind
        t = H + 2 + i % 2; rot(k, 0, [(t - 22, 0), (t - 4, -5), (t + 5, a), (t + 14, -0.6 * a), (t + 23, 0.3 * a), (t + 34, 0)], (2.5, 3, 0.7 * i)); rot(k, 1, none, (3.0, 2, 0.9 * i))
    rot("Tongue", 0, [(H - 4, 0), (H + 6, -6), (H + 16, 2), (H + 26, 0)], (1.0, 2, 0.8)); rot("Rump", 0, [(H - 4, 0), (H + 6, 5), (H + 16, 0)], (0.8, 2, 1.2))
    for k, s in (("L", 1), ("R", -1)):
        rot(f"Wing{k}", 1, [(H - 50, 0), (H - 20, 1.5 * s), (H - 7, 2 * s), (H + 4, -24 * s), (H + 13, -15 * s), (H + 28, -15 * s), (H + 54, 0)], (-0.9 * s, 2, 0.4)); rot(f"Flight{k}", 1, [(H - 4, 0), (H + 7, -11 * s), (H + 16, -4 * s), (H + 28, -5 * s), (H + 56, 0)], (-0.8 * s, 2, 1.0))
        rot(f"Wing{k}", 0, [(H - 6, 0), (H + 5, -8), (H + 14, -4), (H + 28, -4), (H + 52, 0)], (0.5, 2, 0.9))
    # wheel: every feather turns round the root; half closed = angles * 0.55, odd ones slide back so that they pass behind their neighbours
    A = [math.degrees(math.atan2(x - FC[0], FC[2] - z)) for x, _, z in TIPS]; W_ = [(f"Fan{i}", i, A[i]) for i in range(6)] + [(f"Gap{i + 1}", i + 0.5, (A[i] + A[i + 1]) / 2) for i in range(5)]
    for key, i, a in W_:
        for s in ((1, -1) if i else (0,)):
            k = key + {1: "L", -1: "R", 0: ""}[s]; t = H + 0.9 * i; f = 0.45 * a * s
            if s: rot(k, 1, [(H - 52, 0), (H - 22 + i, -f), (t - 7, -1.06 * f), (t + 2, 0.13 * f), (t + 9, -0.05 * f), (t + 15, 0)], (0.5 * s, 2, -0.5 * i))
            rot(k, 0, [(H - 52, 0), (H - 20, -5), (t - 7, -6), (t + 3, 6), (t + 11, 2), (t + 34, 0)], (0.5, 2, -0.45 * i))
            n = [(H + 13, 0)] + [(H + 16 + 3 * j, (1.0 if (j + int(2 * i)) % 2 else -1.0) * (1 - j / 11)) for j in range(6)] + [(H + 36, 0)]; rot(k, 1, n, None, "delta_rotation_euler")       # quiver
            if key.startswith("Fan") and i % 2: o = P[k].obj; bk.drive_keys(o, "location", 1, o.location[1], [(H - 52, 0), (H - 30, 0.13), (t - 4, 0.13), (t + 5, 0)], c)
    o = P["WheelBack"].obj; bk.drive_keys(o, "location", 1, o.location[1], [(H - 54, 0), (H - 32, 0.17), (H - 2, 0.17), (H + 8, 0)], c)
    for k, s in (("TuftL", 1), ("TuftR", -1)): rot(k, 1, [(H - 4, 0), (H + 4, 5 * s), (H + 14, 0)], (0.5 * s, 2, 0.6)); rot(k, 0, [(H - 4, 0), (H + 4, 3), (H + 14, 0)], (0.5, 2, 0.2))
    import bpy
    for i in range(6):                                              # own eye materials per ring: the light runs from the middle to the edge
        for n, v, g in (("glow", 1.2, 0.07), ("eyel", 0.8, 0.14)):
            m = M[f"{n}{i}"] = M[n].copy(); m.name = f"{NAME}_{n}{i}"
            for k in ((f"Fan{i}",) if i == 0 else (f"Fan{i}L", f"Fan{i}R")):
                for sl in D[k].obj.material_slots:
                    if sl.material == M[n]: sl.material = m
            t = H + 4 + 4 * i; plates.glow_keys(m, [(t - 3, 0), (t + 3, v), (t + 14, v * 0.5), (t + 40, 0)], c, g, idle=(0.22, 2, -0.8 * i, L))
    for k, v, g, d in (("eye", 0.9, 0.05, -2), ("glow", 1.2, 0.08, -2), ("cl", 0.3, 0.1, 3), ("cv", 0.5, 0.05, 3), ("cc", 0.4, 0.1, 3), ("cb", 0.5, 0.1, 3), ("pl", 0.4, 0.1, 3), ("pm", 0.5, 0.06, 3)): plates.glow_keys(M[k], [(H + d - 5, 0), (H + d + 3, v), (H + d + 18, v * 0.6), (H + d + 48, 0)], c, g, idle=(0.06, 2, 0.5 * d, L))
    return plates.animate_royal_shrine(PL, c, L, H, [(p3(s * 48, -58, 487), V((0.5 * s, -0.8, 0.8))) for s in (1, -1)])

def stage_clip(res=1080):
    """Square clip with room for the open wings and the feather whirl."""
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=30.0, elevation=8.0, lens=85, res=res, margin=0.84)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=30.0, elevation=7.0, lens=85, res=1080, margin=0.86)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.88))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "pfauenkoenig.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
