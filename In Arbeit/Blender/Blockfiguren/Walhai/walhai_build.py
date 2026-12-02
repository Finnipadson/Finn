"""Walhai - armoured whale shark leviathan (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/walhai_konzept.webp (4 views, top view, 5 boxes) and Konzept/walhai_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python walhai_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
bk.WELD = True
from mathutils import Vector

NAME = "Walhai"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, floats over a round ocean plate. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU), read from a pixel grid over the concept:
#   x = pixels from the centre line (front view), y = column of the SIDE view (598 = plate centre), z = row (380 = ground).
# PARTS LIST: skull of tiles, 2 brows, 2 eyes, 2 cheek blades, crest (hexagon + trident + 3 gold blocks), 7 + 7 teeth,
#   upper lip 11 blocks, lower lip 15 blocks, 2 cheek blocks with 2 squares, 2 gold fangs, tongue 8 blocks, 3 gill slits per side,
#   10 armour rings, 4 glowing rings, dashes on the flanks, 2 rows of back spikes, dorsal fins (large, medium, small),
#   crystals 4 + 1 huge + 3, pectoral fins (shoulder plates, squares, gold zigzag, cyan edge, serrated rear edge, 2 crystals),
#   2 pelvic fins, 1 anal fin, tail fin with 2 lobes; plate: 8 posts, 9 wave panels, medallion, 4 x 2 corals, stepped pool, 7 crystals
bk.PRESETS["deep"] = dict(bk.PRESETS["abyss"], bg_top=(0.008, 0.05, 0.1), bg_bottom=(0.05, 0.36, 0.46), bloom=0.35, key=(0.95, 0.97, 1.0))
PLAN = {"category": "boss", "preset": "deep"}
COL = dict(main="#38347F", edge="#6561BC", dark="#1B1D4E", light="#CFCBE2", white="#F2F2FA", gold="#E3A233", violet="#8F1FA3", throat="#3A0B47", green="#136B58", glow="#22C7FF")
LIGHT = 2.1
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - 598) / 100, (380 - z) / 100))

def part(key, pivot, parent=None, **k):
    """Part + its decal part (white squares, glow lines: no ink outline, no bevel), both turn around the same joint."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin; s = lambda k, r=0.5: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=r)
    M.update({k: s(k) for k in ("main", "edge", "dark", "white", "violet", "throat", "green")}, gold=s("gold", 0.3), ink=bk.stud_mat(f"{NAME}_Core", h("#0B0B22"), studs=False, rough=0.9),
             lip=s("light"), light=bk.stud_mat(f"{NAME}_belly", h(COL["light"]), studs=True, rough=0.5, cell=bp.STUD, stud=0.45, contrast=0.25))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("glow", (0.02, 0.8, 1.0), 1.15, (0.0, 0.03, 0.05)); glow("eye", (0.03, 0.8, 1.0), 1.4, (0.0, 0.03, 0.05))
    for i in range(4): glow(f"ring{i}", (0.02, 0.8, 1.0), 1.15, (0.0, 0.03, 0.05))          # one per body ring: light runs from head to tail
    glow("cry", (0.0, 0.62, 0.95), 0.6, (0.005, 0.35, 0.5)); glow("cry2", (0.12, 0.95, 1.0), 0.85, (0.05, 0.5, 0.6)); glow("cry3", (0.0, 0.36, 0.8), 0.55, (0.0, 0.2, 0.38))

# ---------------------------------------------------------------- shared shapes
loft, trident = bp.loft, bp.trident
def gem(q, base, d, r, h, flat=1.0, **k): bp.gem(q, p3(*base), d, r / 100, h / 100, [M[c] for c in ("cry2", "cry", "cry3", "cry", "cry2", "cry")], flat, **k)

def flat(q, pts, x0, th, mat):
    """Thin vertical plate (fins): 4 side-view points (y, z), centre x0, thickness th."""
    bp.hexa(q, [p3(x0 - th / 2, *a) for a in pts], [p3(x0 + th / 2, *a) for a in pts], mat)

def square(q, c, u, v, n, size, mat, lift=0.004):
    """Printed square: centre c, axes u/v on the surface, normal n."""
    n = V(n).normalized(); u = V(u); u = (u - n * u.dot(n)).normalized(); w = n.cross(u); k = size / 200; c = V(c) + n * lift
    quad = [c + u * a * k + w * b * k for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bp.hexa(q, [x - n * 0.01 for x in quad], [x + n * 0.004 for x in quad], mat)

# ---------------------------------------------------------------- body
E = 2.15                                                      # cross-section between circle (2) and box
BODY = ((440, 108, 266, 88), (480, 110, 266, 92), (530, 112, 263, 94), (587, 114, 254, 93), (633, 117, 240, 90), (672, 121, 231, 84), (712, 127, 222, 73),
        (745, 134, 213, 60), (772, 139, 206, 48), (803, 146, 197, 33), (830, 154, 187, 20), (862, 163, 173, 8))      # y, top row, bottom row, half width
def prof(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: t = max(0.0, (y - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return BODY[-1][1:]
def sup(a, rx, rz):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return rx * math.copysign(abs(c) ** (2 / E), c), rz * math.copysign(abs(s) ** (2 / E), s)
def ring(y, a, k=1.0, e=0.0):
    """Body surface: y = column, a = angle (0 = dragon's left side, 90 = top), k = scale, e = extra pixels."""
    t, b, w = prof(y); x, z = sup(a, w * k + e, (b - t) / 2 * k + e); return p3(x, y + 7 * (w / 90) * abs(math.cos(math.radians(a))), (t + b) / 2 - z)
ANG = [-30, 0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300]
def course(key, y0, y1, squares=(0, 1), size=13, flare=2.2, extra=()):
    """One armour ring: 8 navy + 4 pale plates, rear edge stands out over the next ring (detail box 4)."""
    q, d = P[key], D[key]
    for j, a in enumerate(ANG):
        b = a + 30; pale = j >= 8; g = 0.35; A, B = a + g, b - g; m = M["light"] if pale else M["main"]; Y0, Y1 = y0 + 0.4, y1 - 0.4
        bp.hexa(q, [ring(Y0, A, 0.84), ring(Y0, B, 0.84), ring(Y1, B, 0.84), ring(Y1, A, 0.84)],
                [ring(Y0, A, 1.0), ring(Y0, B, 1.0), ring(Y1, B, 1.0, flare), ring(Y1, A, 1.0, flare)], m)
        row = min(j, 7 - j)                                       # 0 = side row ... 3 = beside the centre line
        if not pale and row in squares:
            f = [ring(Y0, A), ring(Y0, B), ring(Y1, B, 1, flare), ring(Y1, A, 1, flare)]; c = sum(f, V()) / 4; n = (f[2] - f[0]).cross(f[3] - f[1]); n = n if n.dot(c - ring((Y0 + Y1) / 2, 0, 0)) > 0 else -n
            square(d, c, f[3] - f[0] + f[2] - f[1], None, n, size * (1 if row < 2 else 0.9), M["white"])
def glowring(key, y0, y1):
    loft(D[key], [[ring(y, a, 1.0, 0.6) for a in ANG] for y in (y0, y1)], M[f"ring{int(y0 > 600) + int(y0 > 700) + int(y0 > 790)}"])
def core(key, ys): loft(P[key], [[ring(y, a, 0.9) for a in ANG] for y in ys], M["ink"])
def surf(y, z, s, e=0.0):
    """Point on the flank at side-view (y, z), facets included; s = side, e = pixels above the surface."""
    t, b, w = prof(y); zc, h = (t + b) / 2, (b - t) / 2; v = [sup(a, w, h) for a in (-60, -30, 0, 30, 60, 90)]; q = zc - z
    for (x0, z0), (x1, z1) in zip(v, v[1:]):
        if z0 <= q <= z1: x = x0 + (x1 - x0) * (q - z0) / max(z1 - z0, 1e-6); break
    else: x = 0
    return p3(s * (x + e), y, z)
def strip(d, pts, s, w, mat, e=2.6):
    """Glow line on the flank through side-view points."""
    for a, b in zip(pts, pts[1:]): bp.bar(d, surf(*a, s, e), surf(*b, s, e), (s, 0, 0.15), w / 100, 0.016, mat)

def _body():
    part("Body", (0, 560, 185)); part("Body2", (0, 590, 180), "Body"); part("Tail1", (0, 672, 176), "Body2"); part("Tail2", (0, 743, 173), "Tail1"); part("Tail3", (0, 812, 170), "Tail2")
    course("Body", 440, 477, (2,), 12); course("Body", 477, 528, (2,), 12); glowring("Body", 528, 538); course("Body", 538, 587, (1, 2))
    course("Body2", 587, 628, (1, 2)); glowring("Body2", 628, 635); course("Body2", 635, 672, (1, 2))
    course("Tail1", 672, 708, (1, 2)); glowring("Tail1", 708, 716); course("Tail1", 716, 743, (1, 2), 11)
    course("Tail2", 743, 772, (1, 2), 10); course("Tail2", 772, 800, (1,), 10, 1.5); glowring("Tail2", 800, 810)
    course("Tail3", 810, 836, (1,), 8, 1.0); course("Tail3", 836, 862, (), 7, 0)
    core("Body", (438, 480, 530, 587)); core("Body2", (585, 633, 672)); core("Tail1", (670, 712, 743)); core("Tail2", (741, 772, 810)); core("Tail3", (808, 830, 861))
    for s in (1, -1):
        for y in (477, 495, 513): strip(D["Body"], [(y, 146), (y + 12, 172), (y + 12.5, 188), (y + 12, 204), (y + 4, 222)], s, 5.5, M["glow"], 3.4)     # gill slits
        for key, y0, y1, z0, z1 in (("Body2", 646, 660, 187, 187), ("Tail1", 676, 699, 184, 183), ("Tail1", 725, 738, 183, 182), ("Tail2", 748, 766, 181.5, 180.5)):
            strip(D[key], [(y0, z0), (y1, z1)], s, 4, M["glow"], 3.2)
        # back spikes: inner row (seen in the side view), outer rows fan out over the shoulders
        for key, y, a, r, h in (("Body", 455, 68, 13, 27), ("Body", 487, 70, 13, 27), ("Body", 520, 66, 10, 20), ("Body", 548, 64, 11, 24), ("Body", 574, 66, 11, 24), ("Body2", 606, 70, 10, 23),
                                ("Body2", 653, 70, 11, 22), ("Tail1", 718, 72, 8, 17)):
            b = ring(y, a if s > 0 else 180 - a, 0.97); t, bt, w = prof(y); n = (b - p3(0, y, (t + bt) / 2 + 12)).normalized()
            bp.spike_dir(P[key], b, n + V((0, 0.42, 0.25)), r * 0.0125, h / 100 * 1.12, M["main"])
        for key, x, z, y, r in (("Body", 64, 94, 480, 13), ("Body", 89, 106, 479, 14), ("Body", 78, 112, 537, 11), ("Body", 54, 99, 588, 11), ("Body", 111, 168, 455, 8)):       # fan over the shoulders: tip given in front-view pixels
            b, t = p3(s * x * 0.76, y - 8, 187 + (z - 187) * 0.78), p3(s * x, y + 4, z); bp.spike_dir(P[key], b, t - b, r * 0.0125, (t - b).length, M["main"])                                  # side spike over the cheek block

# ---------------------------------------------------------------- head
SK = ((356, 30, 152, 158), (366, 50, 139, 160), (382, 66, 127, 162), (402, 78, 117, 164), (424, 85, 111, 168), (446, 88, 107, 174))      # y, half width, top row, base row
def sk(y, a, k=1.0, e=0.0):
    """Skull surface: a = 0 (left edge over the lip) ... 90 (centre line) ... 180."""
    for p, q in zip(SK, SK[1:]):
        if y <= q[0]: t = max(0.0, (y - p[0]) / (q[0] - p[0])); w, top, base = [p[i] + (q[i] - p[i]) * t for i in (1, 2, 3)]; break
    else: _, w, top, base = SK[-1]
    x, z = sup(a, w * k + e, (base - top) * k + e); return p3(x, y, base - z)
UP = ((0, 358, 162), (30, 361, 163), (55, 374, 166), (73, 396, 171), (82, 414, 176), (86, 432, 181))                                # upper lip: centre line of the blocks
LO = ((0, 381, 258), (30, 383, 256), (54, 393, 247), (70, 408, 234), (79, 421, 217), (83, 431, 198))                                # lower lip
def arc(pts, n):
    full = [V((-x, y, z)) for x, y, z in pts[:0:-1]] + [V(p) for p in pts]; return bp.resample(full, n)
def along(path, x):
    """Point of a lip path at sideways position x + direction along the lip."""
    for a, b in zip(path, path[1:]):
        if a.x <= x <= b.x: return a + (b - a) * ((x - a.x) / max(b.x - a.x, 1e-6)), (b - a).normalized()
    return path[-1].copy(), (path[-1] - path[-2]).normalized()

def _head():
    part("Head", (0, 440, 175), "Body"); h, d = P["Head"], D["Head"]
    cols = [0, 24, 48, 70, 110, 132, 156, 180]
    for i, (a, b) in enumerate(zip(SK, SK[1:])):
        for j, (A, B) in enumerate(zip(cols, cols[1:])):
            y0, y1 = a[0] + 0.4, b[0] - 0.4; f = 1.6
            q = [sk(y0, A + 0.4), sk(y0, B - 0.4), sk(y1, B - 0.4, 1, f), sk(y1, A + 0.4, 1, f)]
            bp.hexa(h, [sk(y0, A + 0.4, 0.82), sk(y0, B - 0.4, 0.82), sk(y1, B - 0.4, 0.82), sk(y1, A + 0.4, 0.82)], q, M["main"])
            jj = min(j, 6 - j)
            if (i, jj) in ((2, 2), (3, 2), (4, 2), (4, 1)):
                c = sum(q, V()) / 4; n = (q[2] - q[0]).cross(q[3] - q[1]); n = n if n.z > 0 else -n; square(d, c, q[3] - q[0] + q[2] - q[1], None, n, 11, M["white"])
    arch = [180 * i / 10 for i in range(11)]
    loft(h, [[sk(y, a, 0.9) for a in arch] for y in (357, 382, 402, 424, 446)], M["ink"])
    bp.hexa(h, [p3(-32, 352, 160), p3(32, 352, 160), p3(40, 372, 160), p3(-40, 372, 160)], [p3(-24, 355, 149), p3(24, 355, 149), p3(30, 370, 141), p3(-30, 370, 141)], M["main"])     # nose block under the crest
    # upper lip + teeth
    up = arc(UP, 11)
    for a, b in zip(up, up[1:]):
        o = V(((a.x + b.x) / 2, (a.y + b.y) / 2 - 445, 0)); n = V((b - a).y and (-(b - a).y, (b - a).x, 0) or (0, 1, 0)).normalized(); n = n if n.dot(o) > 0 else -n; t = (b - a) * -0.013
        bp.chunk(h, p3(*(a - t)), p3(*(b + t)), V((n.x, n.y, 0)), 0.17, 0.21, 0.17, 0.21, M["lip"], ch=0.1)
    for x, r, l in ((0, 10, 21), (26, 9.5, 20), (48, 9.5, 20), (66, 8.5, 18)):
        for s in ((1, -1) if x else (1,)):
            c, u = along(up, s * x); n = V((s * 0.75 * x / 66, -1, 0)).normalized(); tooth(h, p3(c.x, c.y + 3, c.z + 7), V((u.x, u.y, 0)), V((-n.x * 0.08, -n.y * 0.06, -1)), r, l)
    for a, b in zip(up, up[1:]): bp.chunk(h, p3(*a), p3(*b), (0, 0, 1), 0.13, 0.12, 0.13, 0.12, M["ink"])
    # roof and throat
    bp.hexa(h, [p3(-72, 440, 183), p3(72, 440, 183), p3(40, 372, 172), p3(-40, 372, 172)], [p3(-72, 440, 168), p3(72, 440, 168), p3(40, 372, 160), p3(-40, 372, 160)], M["throat"])
    h.box((1.36, 0.1, 0.66), p3(0, 439, 206), M["throat"])
    for s in (1, -1):
        a = [(405, 176), (433, 178), (433, 224), (414, 220)]; bp.hexa(h, [p3(s * 65, *q) for q in a], [p3(s * 80, *q) for q in a], M["throat"])
        # brow: one heavy folded plate from the nose to a point over the cheek
        m3 = lambda *p: p3(s * p[0], p[1], p[2])
        A = [m3(44, 357, 147), m3(30, 378, 150), m3(28, 384, 138), m3(40, 366, 140)]; B = [m3(90, 407, 138), m3(72, 422, 143), m3(62, 430, 114), m3(80, 416, 119)]
        C = [m3(95, 449, 133), m3(82, 448, 136), m3(78, 456, 112), m3(86, 459, 113)]
        bp.hexa(h, A, B, M["main"]); bp.hexa(h, B, C, M["main"])
        # eye: dark socket, glowing wedge (outer corner high, inner corner low)
        n = V((s * 0.74, -0.67, 0.06)).normalized(); quad = [(47, 366, 154), (74, 394, 141), (82, 404, 145), (70, 388, 157)]; c = sum((m3(*q) for q in quad), V()) / 4
        for mat, g, o in ((M["ink"], 1.35, 0.03), (M["eye"], 0.95, 0.055)):
            q = [c + (m3(*x) - c) * g + n * o for x in quad]; bp.hexa(d if mat is M["eye"] else h, [x - n * 0.08 for x in q], q, mat)
        # cheek blade with a white square, small plate behind it
        bp.hexa(h, [m3(82, 414, 168), m3(80, 432, 144), m3(84, 450, 152), m3(84, 440, 172)], [m3(92, 424, 163), m3(92, 434, 151), m3(108, 458, 150), m3(96, 441, 163)], M["main"])
        f = [m3(92, 424, 163), m3(92, 434, 151), m3(108, 458, 150), m3(96, 441, 163)]; n = (f[2] - f[0]).cross(f[3] - f[1]).normalized(); n = n if n.x * s > 0 else -n
        square(d, f[0] * 0.3 + f[1] * 0.25 + f[2] * 0.2 + f[3] * 0.25, f[2] - f[0], None, n, 7, M["white"], 0.02)
        # pale cheek block with 2 dark squares, gold fang under it
        bp.hexa(h, [m3(74, 432, 209), m3(74, 432, 173), m3(78, 481, 173), m3(78, 481, 209)], [m3(96, 434, 207), m3(96, 434, 175), m3(101, 479, 175), m3(101, 479, 207)], M["light"])
        for y in (448, 466): square(d, m3(98.7 + (y - 457) * 0.11, y, 189), (0, 1, 0), None, (s, -0.11, 0), 10.5, M["main"])
        for a, b, c_, e in (((447, 208, 98), (462, 206, 108), (459, 228, 103), (441, 243, 88)), ((462, 206, 108), (481, 204, 99), (471, 226, 97), (459, 228, 103)), ((459, 228, 103), (471, 226, 97), (460, 235, 93), (441, 243, 88))):     # fang: 3 facets, ridge in the middle
            bp.hexa(h, [m3(82, *v_[:2]) for v_ in (a, b, c_, e)], [m3(v_[2], v_[0], v_[1]) for v_ in (a, b, c_, e)], M["gold"])
    # crest: gold hexagon with the trident, 3 gold blocks run back over the skull
    u, v = V((1, 0, 0)), (p3(0, 399, 108) - p3(0, 352, 157)).normalized(); n = u.cross(v); n = n if n.y < 0 else -n; c = p3(0, 375, 131) + n * 0.055
    f = lambda x, y, o=0.0: c + (u * x + v * y) / 100 + n * o
    HEX = ((0, 41), (30, 22), (20, -14), (0, -36), (-20, -14), (-30, 22)); inn = [(x * 0.66, y * 0.68 + 0.6) for x, y in HEX]
    for i in range(6):
        j = (i + 1) % 6; bp.hexa(h, [f(*HEX[i], -0.09), f(*HEX[j], -0.09), f(*inn[j], -0.09), f(*inn[i], -0.09)], [f(*[k * 0.95 for k in HEX[i]], 0.035), f(*[k * 0.95 for k in HEX[j]], 0.035), f(*inn[j], 0.05), f(*inn[i], 0.05)], M["gold"])
    for tri in ((0, 1, 2, 3), (3, 4, 5, 0)): bp.hexa(h, [f(*inn[k], -0.09) for k in tri], [f(*inn[k], 0.012) for k in tri], M["dark"])
    trident(d, f(0, 2, 0.024), u, v, n, 0.4, M["glow"])
    pts = [(392, 115, 12, 8), (407, 108, 10.5, 9), (422, 102, 9, 10), (441, 94, 6, 8)]
    for (y0, z0, w0, t0), (y1, z1, w1, t1) in zip(pts, pts[1:]):
        bp.hexa(h, [p3(-w0, y0, z0 + t0), p3(w0, y0, z0 + t0), p3(w1 * 1.05, y1, z1 + t1 + 3), p3(-w1 * 1.05, y1, z1 + t1 + 3)], [p3(-w0 * 0.8, y0 + 1, z0 - 1), p3(w0 * 0.8, y0 + 1, z0 - 1), p3(w1 * 0.85, y1 + 1, z1 - 2), p3(-w1 * 0.85, y1 + 1, z1 - 2)], M["gold"])

def tooth(q, c, u, d, r, l):
    """Pyramid tooth: wide along the lip (u), flatter in depth, 4 facets. u, d in world axes; c = base centre."""
    u, d = V((u.x, u.y, 0)).normalized(), V(d).normalized(); w = u.cross(d).normalized(); r, l = r / 100, l / 100
    b = [c + u * r, c + w * r * 0.95, c - u * r, c - w * r * 0.95]; loft(q, [b, [c + d * l + (x - c) * 0.04 for x in b]], M["white"])

def _jaw():
    part("Jaw", (0, 436, 194), "Head"); j = P["Jaw"]; lo = arc(LO, 15)
    for a, b in zip(lo, lo[1:]):
        m = (a + b) / 2; t = b - a; n = V((m.x * 0.9, (m.y - 440) * 0.9, (m.z - 205) * 0.75)); n = n - t * (n.dot(t) / t.dot(t)); e = t * -0.013
        bp.chunk(j, p3(*(a - e)), p3(*(b + e)), V((n.x, n.y, -n.z)), 0.2, 0.2, 0.2, 0.2, M["lip"], ch=0.1)
    for a, b in zip(lo, lo[1:]): bp.chunk(j, p3(*a), p3(*b), (0, 0, 1), 0.12, 0.12, 0.12, 0.12, M["ink"])
    for x, r, l in ((0, 10, 23), (22, 10, 24), (43, 10, 27), (60, 10, 29)):
        for s in ((1, -1) if x else (1,)):
            c, u = along(lo, s * x); tooth(j, p3(c.x * 0.96, c.y + 3, c.z - 6), V((u.x, u.y, 0)), V((-s * 0.1 * x / 60, 0.05, 1)), r, l)
    # chin: 3 courses of pale plates behind the lip, reach into the first body ring
    CH = ((388, 46, 244, 263), (408, 70, 232, 266), (428, 82, 212, 266), (450, 88, 200, 264))
    def ch(i, a, k=1.0): y, w, t, b = CH[i]; x, z = sup(a, w * k, (b - t) * k); return p3(x, y, t + z)
    cols = [0, 36, 72, 108, 144, 180]
    for i in range(3):
        for A, B in zip(cols, cols[1:]): bp.hexa(j, [ch(i, A, 0.8), ch(i, B, 0.8), ch(i + 1, B, 0.8), ch(i + 1, A, 0.8)], [ch(i, A + 0.5), ch(i, B - 0.5), ch(i + 1, B - 0.5, 0.985), ch(i + 1, A + 0.5, 0.985)], M["light"])
    loft(j, [[ch(i, 180 * k / 8, 0.85) for k in range(9)] for i in range(4)], M["lip"])
    # tongue: 8 long blocks side by side, arched
    for i in range(8):
        x0, x1 = -64 + 16 * i + 0.4, -64 + 16 * (i + 1) - 0.4; up = lambda x: 15 * (1 - (x / 70) ** 2)
        f = lambda x, y, z, k: p3(x * k, y, z - up(x))
        bp.hexa(j, [p3(x0, 437, 235), p3(x1, 437, 235), p3(x1 * 0.8, 396, 252), p3(x0 * 0.8, 396, 252)], [f(x0, 435, 213, 1), f(x1, 435, 213, 1), f(x1, 412, 222, 0.92), f(x0, 412, 222, 0.92)], M["violet"])
        bp.hexa(j, [p3(x0 * 0.92, 414, 240), p3(x1 * 0.92, 414, 240), p3(x1 * 0.7, 391, 255), p3(x0 * 0.7, 391, 255)], [f(x0, 414, 221, 0.92), f(x1, 414, 221, 0.92), f(x1, 394, 243, 0.76), f(x0, 394, 243, 0.76)], M["violet"])

# ---------------------------------------------------------------- fins
def _dorsal():
    q, d = P["Body2"], D["Body2"]; T = 10                                                  # main dorsal fin (box 5 / 6)
    for g in (((560, 116), (574, 116), (591, 84), (577, 84)), ((585, 86), (598, 86), (608, 61), (595, 61)), ((602, 63), (615, 63), (622, 50), (609, 50)), ((616, 52), (630, 52), (639, 38), (624, 38)), ((636, 40), (652, 42), (686, 28), (645, 31))): flat(q, g, 0, 13, M["gold"])
    for g in (((572, 118), (614, 118), (622, 84), (589, 84)), ((614, 118), (655, 118), (655, 84), (622, 84)), ((596, 84), (632, 84), (637, 61), (606, 61)), ((632, 84), (662, 84), (669, 61), (637, 61)), ((613, 61), (671, 61), (677, 50), (620, 50)),
              ((628, 50), (680, 50), (683, 39), (637, 39)), ((648, 41), (682, 39), (685, 31), (676, 33))): flat(q, g, 0, T * (0.85 if g[0][1] < 60 else 1), M["main"])
    for y, z in ((605, 97), (637, 98), (631, 77), (652, 60)):
        for s in (1, -1): square(d, p3(s * T / 2, y, z), (0, 1, 0), None, (s, 0, 0), 12.5, M["white"])
    q, d = P["Tail1"], D["Tail1"]                                                           # medium fin
    flat(q, ((722, 134), (729, 136), (743, 108), (730, 112)), 0, 9, M["gold"]); flat(q, ((730, 112), (742, 111), (760, 98), (741, 104)), 0, 9, M["gold"])
    flat(q, ((727, 137), (750, 138), (752, 112), (741, 110)), 0, 7, M["main"]); flat(q, ((739, 111), (752, 112), (758, 101), (750, 102)), 0, 7, M["main"]); flat(d, ((748, 134), (754, 133), (754, 117), (749, 116)), 0, 8, M["glow"])
    for s in (1, -1): square(d, p3(s * 3.5, 741, 125), (0, 1, 0), None, (s, 0, 0), 8, M["white"])
    q, d = P["Tail2"], D["Tail2"]; flat(q, ((783, 146), (806, 149), (810, 102), (805, 103)), 0, 7, M["main"])     # small fin
    for s in (1, -1): square(d, p3(s * 3.5, 799, 133), (0, 1, 0), None, (s, 0, 0), 6, M["white"])
    for s in (1, -1):
        gem(P["Body"], (s * 11, 550, 116), (s * 0.06, 0.2, 1), 18, 59, 0.85); gem(P["Body"], (s * 24, 520, 118), (s * 0.1, 0.16, 1), 15, 42, 0.85); gem(P["Tail2"], (s * 9, 772, 141), (s * 0.3, 0.2, 1), 5, 22)
    gem(P["Tail1"], (0, 680, 125), (0, 0.72, 1), 19, 58, 0.85); gem(P["Tail2"], (0, 768, 142), (0, 0.4, 1), 14, 50, 0.85)

def _tail():
    q, d = P["Tail3"], D["Tail3"]; T = 10
    for g in (((833, 134), (846, 134), (852, 111), (840, 111)), ((849, 113), (861, 113), (864, 96), (852, 96)), ((858, 98), (871, 98), (877, 82), (863, 82)), ((871, 84), (886, 85), (921, 65), (879, 74)),                       # gold, upper lobe
              ((829, 187), (843, 187), (850, 207), (836, 207)), ((840, 205), (853, 205), (861, 226), (846, 226)), ((851, 224), (866, 224), (876, 240), (861, 240)), ((864, 238), (879, 238), (889, 251), (872, 246))): flat(q, ((g[0][0] - 2.5, g[0][1]), g[1], g[2], (g[3][0] - 2.5, g[3][1])), 0, 13, M["gold"])
    for g in (((845, 168), (882, 168), (889, 144), (838, 134)), ((845, 137), (889, 146), (895, 121), (850, 111)), ((860, 113), (901, 119), (907, 100), (863, 96)), ((870, 98), (909, 100), (914, 84), (876, 82)), ((885, 84), (914, 85), (919, 69), (909, 72)),    # navy
              ((845, 166), (882, 166), (892, 187), (828, 187)), ((842, 187), (889, 187), (893, 207), (849, 207)), ((852, 206), (892, 206), (891, 226), (860, 226)), ((865, 225), (891, 225), (889, 240), (875, 240)), ((878, 239), (889, 239), (888, 249), (882, 247)),
              ((817, 178), (846, 170), (842, 190), (826, 208)), ((822, 150), (834, 152), (843, 136), (828, 132))): flat(q, g, 0, T, M["main"])
    for g in (((903, 93), (917, 84), (909, 108), (894, 119)), ((881, 191), (893, 205), (890, 236), (879, 218))):
        for s in (1, -1): flat(d, g, s * 5, 2.4, M["glow"])
    for y, z, w in ((869, 130, 12), (864, 155, 11), (864, 184, 11), (866, 205, 8)):
        for s in (1, -1): square(d, p3(s * T / 2, y, z), (0, 1, 0), None, (s, 0, 0), w, M["white"])
    for s in (1, -1):
        gem(q, (s * 6, 836, 146), (s * 0.35, 0.15, 1), 5, 17)
        # pelvic fins (in front) - blades that point down, outwards and back, cyan rear edge
        q2, d2 = P["Tail1"], D["Tail1"]; m3 = lambda x, y, z: p3(s * x, y, z); o = V((s * 0.05, 0, 0.02))
        for pts, mat, k in (([(44, 657, 230), (46, 706, 218), (55, 710, 246), (50, 682, 252)], "main", 1), ([(50, 680, 250), (55, 709, 243), (64, 717, 267), (60, 702, 262)], "main", 0.8)):
            a = [m3(*p) for p in pts]; bp.hexa(q2, [p - o * k for p in a], [p + o * k for p in a], M[mat])
        a = [m3(*p) for p in ((49, 698, 236), (49.5, 705, 238), (61, 714, 261), (54, 699, 247))]; bp.hexa(d2, [p - o * 1.12 for p in a], [p + o * 1.12 for p in a], M["glow"])
        square(d2, m3(54.6, 688, 239), (0, 1, 0.2), None, (s, 0, 0.5), 8, M["white"])
    q, d = P["Tail2"], D["Tail2"]; flat(q, ((738, 212), (768, 204), (769, 226), (750, 229)), 0, 9, M["main"]); flat(q, ((750, 228), (769, 222), (771, 251), (761, 244)), 0, 7, M["main"]); [flat(d, ((759, 212), (766, 209), (768, 244), (761, 228)), s * 4.3, 2, M["glow"]) for s in (1, -1)]

LEAD = bp.polyline([(0, 520, 226), (0, 545, 259), (0, 590, 277), (0, 632, 285), (0, 657, 288)])
TRAIL = bp.polyline([(0, 612, 206), (0, 629, 220), (0, 640, 240), (0, 648, 262), (0, 657, 287)])
XS = bp.polyline([(0, 80, 0), (0.25, 116, 0), (0.5, 138, 0), (0.75, 153, 0), (1, 164, 0)])
def _pectoral():
    for s, side in ((1, "L"), (-1, "R")):
        part(f"Fin{side}", (s * 82, 566, 218), "Body"); q, d = P[f"Fin{side}"], D[f"Fin{side}"]
        def F(t, w, o=0.0):
            """Fin surface: t = root..tip, w = leading edge..trailing edge, o = pixels along the normal (+ = upper side)."""
            def S(t, w):
                a, b = LEAD(t), TRAIL(t); p = a + (b - a) * w; x = 80 + (164 - 80) * (1 - (1 - min(t, 1)) ** 1.75); return p3(s * x, p.y, p.z - 7 * math.sin(math.pi * w) * (1 - t))
            c = S(t, w); n = (S(min(t + 0.02, 1), w) - S(max(t - 0.02, 0), w)).cross(S(min(t, 0.96), min(w + 0.05, 1)) - S(min(t, 0.96), max(w - 0.05, 0))).normalized(); n = n if n.z > 0 else -n
            return c + n * (o / 100)
        def cell(t0, t1, w0, w1, hi, lo, mat, dst=q, w0b=None, w1b=None):
            A = [(t0, w0), (t0, w1), (t1, w1 if w1b is None else w1b), (t1, w0 if w0b is None else w0b)]
            bp.hexa(dst, [F(t, w, -lo) for t, w in A], [F(t, w, hi) for t, w in A], mat); return [F(t, w, hi) for t, w in A]
        T = (0.0, 0.2, 0.4, 0.6, 0.78, 0.97)
        for i, (t0, t1) in enumerate(zip(T, T[1:])):
            th = 6.5 - 1.0 * i; g = 0.004
            for k, (w0, w1) in enumerate(((0.0, 0.2), (0.2, 0.6), (0.6, 1.0)) if i < 4 else ((0.0, 0.4), (0.4, 1.0))):
                f = cell(t0 + g, t1 - g, w0 + 0.008, w1 - 0.008, th, th, M["main"] if k else M["dark"])
                if k and i and (i, k) in ((1, 1), (1, 2), (2, 2), (2, 1), (3, 2), (3, 1)):
                    c = sum(f, V()) / 4; n = (f[2] - f[0]).cross(f[3] - f[1]); n = n if n.z > 0 else -n; c = F((t0 + t1) / 2, 0.49 if k == 1 else 0.8, th); square(d, c, f[2] - f[1] + f[3] - f[0], None, n, (12, 12, 10.5, 8)[i] * (0.9 if k == 1 else 1), M["white"], 0.008)
        # gold zigzag band near the leading edge, cyan inlay along the edge, dark point
        zz = [(0.13, 0.17), (0.2, 0.11), (0.26, 0.21), (0.39, 0.1), (0.46, 0.22), (0.6, 0.13), (0.66, 0.26), (0.79, 0.2), (0.95, 0.44)]
        for (t0, w0), (t1, w1) in zip(zz, zz[1:]): cell(t0 - 0.006, t1 + 0.006, w0, w0 + 0.17, 8.6 - 5 * t0, 0, M["gold"], w0b=w1, w1b=w1 + (0.17 if t1 < 0.9 else 0.06))
        for t0, t1 in ((0.2, 0.42), (0.44, 0.7)): cell(t0, t1, -0.06, 0.07, 3.4, 5.0, M["glow"], d)
        bp.hexa(q, [F(0.9, 0, -4), F(0.9, 1, -4), F(1, 1, -1), F(1, 0, -1)], [F(0.9, 0, 4), F(0.9, 1, 4), F(1, 1, 1), F(1, 0, 1)], M["main"])
        for t, l in ((0.4, 0.2), (0.58, 0.26), (0.74, 0.42)):                                        # serrated rear edge: 3 chunky blades
            g4 = ((t - 0.17, 0.84, 4), (t + 0.02, 0.84, 4), (t + 0.075, 1.0 + l, 1.2), (t - 0.03, 1.0 + l * 0.35, 2.5)); bp.hexa(q, [F(a, b, -o) for a, b, o in g4], [F(a, b, o) for a, b, o in g4], M["main"])
        # shoulder: two thick plates over the root
        cell(-0.02, 0.1, -0.02, 0.5, 11, 9, M["main"]); cell(-0.02, 0.12, 0.5, 1.03, 12, 9, M["main"]); cell(0.08, 0.2, 0.36, 1.06, 9.5, 5, M["main"], w0b=0.55, w1b=0.98)
        q.box((0.3, 0.6, 0.3), p3(s * 78, 566, 214), M["dark"], (-18, 0, 0))
        gem(q, (s * 93, 585, 211), (s * 0.12, 0.28, 1), 14, 35, 0.8); gem(q, (s * 101, 603, 217), (s * 0.2, 0.45, 1), 12, 29, 0.8)

STEPS = [("materials", _materials), ("body", _body), ("head", _head), ("jaw", _jaw), ("dorsal fins + crystals", _dorsal), ("tail", _tail), ("pectoral fins", _pectoral)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["dark"]), M["edge"])
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.ocean_shrine(NAME, 1.74))
    return P

FRAMES, HIT = 180, 104
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: swims calmly (body wave head -> tail), rears up with an open mouth, snaps shut at HIT - the sea breaks out of the pool and lifts it."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians
    rot = lambda k, ax, keys, idle: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L))
    none = [(1, 0), (2, 0)]; b = P["Body"].obj                                                        # + around X = nose down / jaw open / tail up
    bk.drive_keys(b, "location", 2, b.location[2], [(H - 44, 0), (H - 12, 0.2), (H - 6, 0.2), (H + 1, 0.04), (H + 18, 0.26), (H + 62, 0)], c, idle=(0.045, 1, 0, L))
    rot("Body", 0, [(H - 44, 0), (H - 12, -9), (H - 6, -9), (H + 1, 3), (H + 18, -3), (H + 60, 0)], (1.2, 1, 1.4))
    rot("Body", 1, none, (1.8, 1, 0.6)); rot("Body", 2, none, (2.2, 3, 0))
    for i, (k, a) in enumerate((("Body2", 3.0), ("Tail1", 5.0), ("Tail2", 7.0), ("Tail3", 9.0))):
        rot(k, 2, none, (a, 3, -0.9 - 0.65 * i)); d = 2 * i
        rot(k, 0, [(H - 40, 0), (H - 12 + d, -2.5), (H - 5 + d, -2.5), (H + 3 + d, 4), (H + 18 + d, -1.5), (H + 50, 0)], (0.6, 1, 0.5 * i))
    rot("Head", 0, [(H - 40, 0), (H - 12, -7), (H - 6, -7), (H, 3), (H + 14, 0)], (1.0, 1, 2.0)); rot("Head", 2, none, (1.6, 3, 1.2))
    rot("Jaw", 0, [(H - 38, 0), (H - 10, 9), (H - 5, 9), (H, -31), (H + 8, -29), (H + 40, 0)], (1.6, 2, 0.5))
    for k, s in (("FinL", -1), ("FinR", 1)):                                                          # wings: only upwards, the tips are close to the plate
        P[k].obj.rotation_euler[1] = 0; bk.drive_keys(P[k].obj, "rotation_euler", 1, s * 0.07, [(H - 44, 0), (H - 12, s * 0.36), (H - 5, s * 0.36), (H + 3, s * 0.02), (H + 20, s * 0.3), (H + 64, 0)], c, idle=(s * 0.07, 2, 0, L))
        rot(k, 0, none, (3.0, 2, -1.4))
    for i in range(4): a = H + 2 + 6 * i; plates.glow_keys(M[f"ring{i}"], [(a - 5, 0), (a + 3, 1.6), (a + 12, 0.9), (a + 34, 0)], c, 0.2, idle=(0.25, 3, -0.9 * i, L))
    plates.glow_keys(M["eye"], [(H - 34, 0), (H - 10, 1.0), (H + 10, 0.8), (H + 44, 0)], c, 0.2, idle=(0.12, 2, 0, L))
    plates.glow_keys(M["glow"], [(H - 30, 0), (H - 2, 0.5), (H + 14, 0.5), (H + 44, 0)], c, 0.15, idle=(0.15, 3, 0.6, L))
    plates.ocean_water(PL, free=[(1.2, -0.95), (-1.2, -0.95), (1.1, 1.28), (-1.1, 1.28)])
    return plates.animate_ocean_shrine(PL, c, L, H)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=48.0, elevation=9.0, lens=85, res=1080, margin=0.76)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.92))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "walhai.blend")); print("BLEND saved")

def stage_clip(res=1080):
    """Square clip, the long body needs width."""
    import bpy
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=48.0, elevation=12.0, lens=85, res=res, margin=0.73); bpy.context.scene.camera.data.shift_x = -0.025

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
