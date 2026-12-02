"""Kraken - crowned kraken king (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/kraken_konzept.webp (4 views, top view, 5 boxes) and Konzept/kraken_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python kraken_build.py -- <ABSOLUTE Renders> [sheet|still|blend|all]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
bk.WELD = True
from mathutils import Vector

NAME = "Kraken"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, floats over a round shrine. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view, centre 242), y = column of the side
#   view - 647 (minus = front), z = row of the front view (ground of the figure plane = row 450).
# PARTS LIST: skull of 6 shingle courses + spikes, 3 crystals on the back, closed bowl underneath, 2 brows, 2 eyes, 4 runes, 2 cheek plates,
#   plum upper beak, 6 gold fangs + beak tip, lower beak with gold point, crown (band, diamond + gem, 2 spikes, 2 prongs, 3 crystals),
#   2 fin ears with 4 spines + 3 membranes; 8 tentacles (4 mirrored pairs A-D) each 12 segments, 9 suckers, seams, rivets, buckle, braces, crystals;
#   plate: 7 posts + trident, 8 wave panels, 2 glow rings, rock pile with 9 crystals, 4 + 4 corals, rocks, stepped foot
bk.PRESETS["deep"] = dict(bk.PRESETS["abyss"], bg_top=(0.008, 0.05, 0.1), bg_bottom=(0.05, 0.36, 0.46), bloom=0.35, key=(0.95, 0.97, 1.0))
PLAN = {"category": "boss", "preset": "deep"}
COL = dict(main="#33417A", edge="#5A6AAB", dark="#1D2550", magenta="#B23A9C", magdark="#4A1247", plum="#6A4590", gold="#DDA03A", gold2="#F0BC58", throat="#1A0B22", rivet="#8A97C8", brow="#3D4D8E", fore="#27326A")
LIGHT, G = 2.0, 450
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, (G - z) / 100))

def part(key, pivot, parent=None, **k):
    """Part + its decal part (eyes, runes, glow seams: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.48 if "gold" in k else 0.5) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#0A0C20"), studs=False, rough=0.9))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("glow", (0.02, 0.8, 1.0), 1.15, (0.0, 0.03, 0.05)); glow("eye", (0.05, 0.85, 1.0), 1.5, (0.0, 0.03, 0.05))
    for i in range(4): glow(f"seam{i}", (0.02, 0.8, 1.0), 1.15, (0.0, 0.03, 0.05))                 # one per tentacle part: light runs from the body to the tips
    glow("cry", (0.0, 0.62, 0.95), 0.6, (0.005, 0.35, 0.5)); glow("cry2", (0.12, 0.95, 1.0), 0.85, (0.05, 0.5, 0.6)); glow("cry3", (0.0, 0.36, 0.8), 0.55, (0.0, 0.2, 0.38))

def CRY(): return [M[c] for c in ("cry2", "cry", "cry3", "cry", "cry2", "cry")]
def gem(q, a, b, r, flat=1.0, mats=None, waist=0.6, sides=6, turn=0.5):
    """Crystal / fang from point a to point b (pixels), r = radius in pixels."""
    a, b = pf(*a), pf(*b); bp.gem(q, a, b - a, r / 100, (b - a).length, mats or CRY(), flat, sides=sides, turn=turn, waist=waist)

def pf(x, y, z):
    """Face coordinates: the upper face lies 8 px further back than the beak (side view)."""
    return p3(x, y + 8 * max(0.0, min(1.0, (150 - z) / 22)) * max(0.0, min(1.0, (-38 - y) / 14)), z)
def both(fn):
    for s in (1, -1): fn(s, lambda x, y, z: pf(s * x, y, z))

# ---------------------------------------------------------------- skull
RINGS = ((53, 12, -14, 24), (61, 33, -32, 43), (76, 50, -48, 56), (95, 57, -54, 61), (118, 60, -54, 59), (143, 62, -50, 56), (168, 58, -44, 50), (184, 47, -36, 42))       # row, half width, front y, back y
NA = 14
def skull(row, a, k=1.0, e=0.0):
    """Skull surface: a = degrees (0 = its left side, 90 = back, 270 = front), interpolated between RINGS."""
    for p, q in zip(RINGS, RINGS[1:]):
        if row <= q[0]: t = max(0.0, (row - p[0]) / (q[0] - p[0])); _, w, f, b = [p[i] + (q[i] - p[i]) * t for i in range(4)]; break
    else: _, w, f, b = RINGS[-1]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); ex = 2 / 2.35
    return p3((w * k + e) * math.copysign(abs(c) ** ex, c), (f + b) / 2 + ((b - f) / 2 * k + e) * math.copysign(abs(s) ** ex, s), row)

def _skull():
    q, d = part("Body", (0, 5, 150)); m = M["main"]
    for i, (r0, r1) in enumerate(zip(RINGS, RINGS[1:])):                                              # shingles: lower edge stands out over the next course
        off = 360 / NA / 2 * (i % 2)
        for j in range(NA):
            a, b = off + 360 * j / NA + 0.5, off + 360 * (j + 1) / NA - 0.5; mid = (a + b) / 2 % 360
            if i in (3, 4) and 222 < mid < 318: continue                                              # open front: face
            z0, z1 = r0[0] + 0.4, r1[0] + (3.5 if 20 < mid < 160 else 1.0); e = 3.4 if i < 6 else 1.0
            lo = [skull(z0, a, 0.86), skull(z0, b, 0.86), skull(r1[0], b, 0.86), skull(r1[0], a, 0.86)]; dz = V((0, 0, (r1[0] - z1) / 100))
            bp.hexa(q, lo, [skull(z0, a), skull(z0, b), skull(r1[0], b, 1, e) + dz, skull(r1[0], a, 1, e) + dz], m if (i * 5 + j * 3) % 7 else M["main"])
    bp.loft(q, [[skull(r[0], 360 * j / 16, 0.83) for j in range(16)] for r in RINGS], M["ink"])
    for k in range(10): a, b = 36 * k + 0.6, 36 * k + 35.4; bp.hexa(q, [p3(0, 6, 60), skull(58, a, 0.7), skull(58, b, 0.7), p3(0, 6, 60.2)], [p3(0, 6, 46), skull(54, a, 1.5), skull(54, b, 1.5), p3(0, 6, 46.2)], m)
    both(lambda s, f: [gem(q, (s * x * 0.82, y0, r0), (s * x, y1, r1), r, 0.75, [M["main"]], 0.36, 4) for x, y0, r0, y1, r1, r in
        ((27, -8, 78, -6, 47, 17), (26, 26, 78, 34, 49, 17), (50, -6, 92, -2, 64, 15), (49, 30, 92, 40, 63, 15), (62, 10, 100, 14, 72, 12),
         (28, 55, 110, 73, 78, 11), (55, 34, 128, 58, 98, 11), (30, 56, 142, 75, 112, 11), (57, 33, 160, 57, 132, 10))])
    gem(q, (0, 16, 66), (0, 14, 17), 13.5); [bp.loft(q, [[p3(x * k, y, z0 + (z1 - z0) * (0.5 + v * 0.5 * k)) for x, v in ((0, -1), (w, 0.15), (0, 1), (-w, 0.15))] for y, k in ((yy - 12, 1.0), (yy, 1.0), (yy + 8, 0.06))], lambda j: CRY()[j]) for yy, z0, z1, w in ((74, 84, 127, 12), (69, 131, 163, 9))]      # 3 crystals on the back line
    # closed underside: flat bowl of 2 shingle courses + cap plates (the concept hangs a tail blade here - removed, the user found it odd)
    bowl = ((178, 47, -36, 41), (201, 41, -31, 36), (217, 24, -15, 24), (223, 5, 1, 8)); pt = lambda c, t, k=1.0: p3(c[1] * k * math.cos(t), (c[2] + c[3]) / 2 + (c[3] - c[2]) / 2 * k * math.sin(t), c[0])
    bp.loft(q, [[pt(c, 2 * math.pi * k / 24, 0.9) + V((0, 0, 0.02)) for k in range(24)] for c in bowl], M["ink"])
    for i, (c0, c1) in enumerate(zip(bowl, bowl[1:])):
        for j in range(12): A, B = [2 * math.pi * (j + i / 2 + e) / 12 for e in (0.02, 0.98)]; up = V((0, 0, 0.09)); bp.hexa(q, [pt(c0, A, 0.8) + up, pt(c0, B, 0.8) + up, pt(c1, B, 0.8) + up, pt(c1, A, 0.8) + up], [pt(c0, A), pt(c0, B), pt(c1, B, 1.05), pt(c1, A, 1.05)], m)

# ---------------------------------------------------------------- face
def _face():
    q, d = P["Body"], D["Body"]; m = M["main"]
    bp.hexa(q, [p3(-44, -30, 98), p3(44, -30, 98), p3(44, -30, 160), p3(-44, -30, 160)], [p3(-40, -52, 98), p3(40, -52, 98), p3(40, -46, 160), p3(-40, -46, 160)], M["ink"])
    def side(s, f):
        x = lambda pts: [f(*p) for p in pts]; back = lambda pts, k=16: [f(a, b + k, c) for a, b, c in pts]
        def blk(pts, mat, k=16, where=q): bp.hexa(where, back(pts, k), x(pts), mat)
        # forehead: 2 plates, rune on it
        F = lambda u, r: (u, -71 + 0.0115 * u * u - (r - 96) * 0.1, r)
        blk([F(0.4, 94), F(24, 94), F(24, 119), F(0.4, 122)], M["fore"]); blk([F(24.6, 94), F(48, 94), F(48, 112), F(24.6, 119)], M["fore"])
        blk([(48.4, -50, 94), (61, -26, 94), (61, -24, 130), (48.4, -44, 130)], m, 14)
        n = (f(0, -1, 0) - f(0, 0, 0)) + V((s * 0.0035, 0, 0.001)); R = [(35, 96.5), (32, 102), (20, 109.5), (20, 104), (25, 101)]
        for a, b in zip(R, R[1:]): bp.bar(d, f(*F(*a)) + n * 0.6, f(*F(*b)) + n * 0.6, n, 0.026, 0.02, M["glow"])
        # brow: massive wedge, inner end low; outer part bends down around the eye
        blk([(0.8, -86, 118), (27, -78, 110), (27, -78, 121), (0.8, -92, 130)], M["brow"], 28); blk([(27.4, -78, 110), (54, -50, 99), (57, -48, 111), (27.4, -78, 121)], M["brow"], 28)
        blk([(45, -46, 112), (56, -38, 109), (55, -36, 134), (47, -42, 134)], M["brow"], 14)
        # socket, eye
        blk([(6, -60, 118), (44, -44, 112), (44, -44, 142), (6, -60, 142)], M["ink"], 12)
        E = [(11, -79, 129), (37, -62, 119), (40, -56, 129), (23, -72, 138)]; blk([(8, -76, 122), (42, -54, 114), (45, -48, 134), (20, -68, 142)], M["ink"], 10); blk(E, M["eye"], 8, d)
        # cheek: plum plate with a ridge + upper strip
        for a in ([(45, -46, 130), (58, -42, 126), (57, -44, 144), (46, -50, 146)], [(58, -42, 126), (66, -20, 130), (65, -20, 148), (57, -44, 144)], [(46, -50, 146), (57, -44, 144), (56, -34, 159), (49, -40, 158)], [(57, -44, 144), (65, -20, 148), (58, -18, 158), (56, -34, 159)]): blk(a, M["plum"], 12)
        blk([(50, -40, 106), (58, -32, 104), (59, -32, 128), (51, -42, 130)], M["plum"], 10)
        # upper beak: 3 plum facets from the nose to the fangs
        for a in ([(0.3, -82, 119), (13, -74, 126), (17, -90, 146), (0.3, -99, 143)], [(13, -74, 126), (30, -64, 136), (33, -74, 151), (17, -90, 146)], [(30, -64, 136), (46, -50, 141), (50, -54, 150), (33, -74, 151)]): blk(a, M["plum"], 14)
        gm = [M["gold2"], M["gold"], M["gold"], M["gold"]]
        for a, b, r in (((15, -91, 142), (19.5, -99, 183), 6.4), ((30, -76, 146), (36, -85, 179), 6.4), ((43, -58, 143), (53, -66, 164), 6.8)):
            A, B = pf(s * a[0], *a[1:]), pf(s * b[0], *b[1:]); v = (B - A).normalized(); x = V((1, 0, 0)); x = (x - v * x.dot(v)).normalized(); y = v.cross(x); rg = lambda t, k: [A + (B - A) * t + (x * i + y * jj) * r * k / 100 for i, jj in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            bp.loft(q, [rg(-0.05, 0.25), rg(0.3, 1.08), rg(1, 0.05)], lambda k: gm[k])
    both(side)
    # beak tip: ridge diamond + hook
    g = M["gold"]
    hk = lambda y, r, w, t: [pf(0, y - t, r), pf(w, y + 2, r), pf(0, y + t, r), pf(-w, y + 2, r)]
    bp.loft(q, [hk(-86, 127, 1.5, 3), hk(-92, 137, 8.5, 8), hk(-100, 150, 10, 9), hk(-105, 164, 6.5, 7), hk(-105, 184, 0.5, 0.6)], lambda k: (g, g, M["gold"], M["gold2"])[k])
    bp.hexa(q, [p3(-30, -42, 146), p3(30, -42, 146), p3(24, -36, 182), p3(-24, -36, 182)], [p3(-30, -70, 150), p3(30, -70, 150), p3(22, -56, 182), p3(-22, -56, 182)], M["throat"])
    # lower beak: plum spike, gold point
    j, _ = part("Beak", (0, -46, 158), "Body"); o = lambda row, w, f, b: [p3(*t) for t in ((0, f, row), (w, (f * 2 + b) / 3, row), (w * 0.75, b, row), (-w * 0.75, b, row), (-w, (f * 2 + b) / 3, row))]
    bp.loft(j, [o(154, 9, -66, -44), o(172, 14, -80, -50), o(194, 13, -88, -58)], M["plum"])
    kt = lambda row, w, f, b: [p3(0, f, row), p3(w, (f + b) / 2 + 2, row), p3(0, b, row), p3(-w, (f + b) / 2 + 2, row)]
    bp.loft(j, [kt(176, 1.5, -85, -80), kt(199, 13.5, -97, -62), kt(236, 0.5, -88, -87)], lambda k: (g, g, g, M["gold2"])[k])

# ---------------------------------------------------------------- crown, ears
def bar3(q, a, b, w, h, mat, n=None, w1=None, h1=None):
    """Square beam a -> b (pixels; w = thickness along n, h = height), mitre-free with a small overlap."""
    a, b = p3(*a) if not isinstance(a, V) else a, p3(*b) if not isinstance(b, V) else b; u = (b - a).normalized(); n = V(n or (0, -1, 0)); n = (n - u * n.dot(u)).normalized(); v = u.cross(n)
    r = lambda c, w, h: [c + n * (i * w / 200) + v * (k * h / 200) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bp.hexa(q, r(a, w, h), r(b, w1 or w, h1 or h), mat)

def _crown():
    q, d = P["Body"], D["Body"]; g, g2 = M["gold"], M["gold2"]
    def side(s, f):
        B = [(6, -80, 92), (26, -74, 84), (58, -52, 96), (64, 0, 99), (57, 50, 99), (0.0, 69, 99)]                         # band: zigzag in front, level at the back
        ring = [(12, -81, 90), (30, -74, 87), (59, -50, 97), (65, 0, 99), (58, 48, 99), (30, 66, 99), (0, 70, 99)]
        for a, b in zip(ring, ring[1:]):
            A, Bq = f(*a), f(*b); n = (A + Bq) / 2; n = V((n.x, n.y, 0)).normalized(); e = (Bq - A).normalized() * 0.02
            bar3(q, A - e, Bq + e, 7, 10, g, n)
        # prong: outward arm, upright, spear tip
        bar3(q, f(58, -42, 96), f(79, 14, 83), 8, 9, g, (s, 0.2, 0)); bar3(q, f(79, 14, 87), f(75, 14, 55), 8, 8, g, (s, 0, 0)); bar3(q, f(60, 16, 100), f(80, 10, 84), 7, 8, g, (0, -1, 0))
        gem(q, (s * 72, 14, 59), (s * 61, 14, 32), 8.5, 1, [g2, g, g, g], 0.3, 4, 0.0)
        gem(q, (s * 24, -70, 88), (s * 22, -70, 60), 6, 1, [g2, g, g, g], 0.25, 4, 0.0); bar3(q, f(24, -71, 78), f(9, -77, 73), 5, 5, g, (0, -1, 0.3))
        gem(q, (s * 43, -20, 92), (s * 43, -16, 52), 8.5)
        # diamond half frame (mitred)
        H = [(0, 64), (16, 90), (0, 115)]; I = [(0, 75), (9, 90), (0, 104)]; Y = lambda r: -83 + (r - 90) * -0.12
        for i in (0, 1): bp.hexa(q, [f(H[i][0], Y(H[i][1]) + 12, H[i][1]), f(H[i + 1][0], Y(H[i + 1][1]) + 12, H[i + 1][1]), f(I[i + 1][0], Y(I[i + 1][1]) + 12, I[i + 1][1]), f(I[i][0], Y(I[i][1]) + 12, I[i][1])],
                                  [f(H[i][0] * 0.94, Y(H[i][1]), H[i][1] + (1 - i) * 1.5 - i * 0), f(H[i + 1][0] * 0.94, Y(H[i + 1][1]), H[i + 1][1]), f(I[i + 1][0], Y(I[i + 1][1]) - 1, I[i + 1][1]), f(I[i][0], Y(I[i][1]) - 1, I[i][1])], g2 if (s > 0) == (i == 0) else g)
        # fin ear: 4 spines, 3 membranes
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 54, -20, 124), "Body")
        roots = [(54, -20, 106), (55, -18, 119), (56, -18, 131), (56, -18, 143)]; tips = [(112, 46, 84), (118, 44, 117), (102, 30, 147), (80, 12, 160)]; bend = [(84, 10, 89), (86, 12, 113), (80, 8, 136), (68, -2, 150)]
        pn = (f(*tips[0]) - f(*roots[0])).cross(f(*tips[2]) - f(*roots[0])).normalized()
        for a, b, c, w in zip(roots, bend, tips, (6, 5.5, 5, 4.2)):
            bar3(e, f(*a), f(*b), w, w * 1.15, M["main"], pn, w * 0.8, w * 0.95); bar3(e, f(*b), f(*c), w * 0.8, w * 0.95, M["main"], pn, 0.8, 0.8)
        for i in range(3):
            L = lambda k, t: (f(*roots[k]) * (1 - 2 * t) + f(*bend[k]) * 2 * t) if t < 0.5 else (f(*bend[k]) * (2 - 2 * t) + f(*tips[k]) * (2 * t - 1))
            A, Bb = [L(i, t) for t in (0.04, 0.5, 0.93)], [L(i + 1, t) for t in (0.04, 0.5, 0.9)]; mid = [(x + y) / 2 for x, y in zip(A, Bb)]; mid[2] = mid[1] + (mid[2] - mid[1]) * 0.42
            for U, W in ((A, mid), (mid, Bb)):
                for k in (0, 1): c = [U[k], U[k + 1], W[k + 1], W[k]]; bp.hexa(e, [x - pn * 0.011 for x in c], [x + pn * 0.011 for x in c], M["magenta"])
    both(side)
    gem(q, (0, -42, 92), (0, -38, 22), 13)
    bp.loft(q, [[pf(x * k, y, 89.8 + v * k) for x, v in ((0, 15), (9.6, 0), (0, -15), (-9.6, 0))] for y, k in ((-76, 1.0), (-84, 1.0), (-92, 0.05))], lambda j: CRY()[j])

# ---------------------------------------------------------------- tentacles
# path = (x, y, row), width; under = direction of the suckers (x outward, y, z up); items: (kind, t, size)
TENT = {
 "A": dict(path=[(28, 14, 176), (60, 34, 178), (82, 48, 172), (104, 62, 161), (132, 84, 149), (160, 103, 134), (183, 114, 112), (191, 120, 88), (184, 116, 63), (162, 100, 43), (139, 80, 37), (120, 62, 49), (111, 48, 77)],
           w=[34, 34, 34, 34, 35, 36, 35, 33, 31, 26, 22, 17, 2], under=[(0, 0, -1), (0, 0, -1), (0, -0.2, -1), (0, -0.4, -1), (-0.1, -1, -0.5), (-0.6, -1, 0.5), (-1, -0.5, 0.4), (-1, -0.25, 0), (-1, -0.3, -0.7), (-0.5, -0.2, -1), (0, 0, -1), (0.6, 0.3, -0.8), (1, 0.5, 0)],
           items=[("seam", 0.2), ("buckle", 0.27), ("seam", 0.35), ("cry", 0.385, 0.75), ("seam", 0.5), ("cry", 0.53, 0.65), ("brace", 0.69, 1.0), ("buckle", 0.83)]),
 "B": dict(path=[(28, 20, 176), (60, 28, 184), (92, 40, 189), (120, 48, 187), (142, 52, 181), (162, 53, 177), (182, 50, 178), (202, 43, 188), (216, 32, 204), (221, 19, 222), (215, 6, 239), (201, -8, 254)],
           w=[28, 26, 24, 22, 22, 23, 24, 25, 24, 21, 14, 2], under=[(0, 0, -1)] * 6 + [(-0.3, 0, -1), (-0.7, 0, -1), (-1, 0, -0.5), (-1, 0, -0.1), (-1, 0, 0.3), (-1, 0, 0.6)],
           items=[("seam", 0.3), ("cry", 0.36, 0.5), ("buckle", 0.43), ("seam", 0.52), ("brace", 0.72, 0.95)]),
 "C": dict(path=[(26, -8, 170), (52, -14, 176), (76, -25, 195), (101, -40, 214), (126, -57, 225), (148, -74, 233), (167, -90, 246), (181, -103, 263), (186, -110, 282), (179, -108, 301), (163, -97, 320)],
           w=[34, 34, 32, 29, 27, 27, 27, 27, 25, 18, 2], under=[(0, 0.3, -1)] * 4 + [(0, 0.2, -1), (-0.1, 0.2, -1), (-0.6, 0.2, -1), (-1, 0.3, -0.5), (-1, 0.3, 0), (-1, 0.3, 0.4), (-1, 0.3, 0.6)],
           items=[("seam", 0.09), ("buckle", 0.2), ("brace", 0.365, 1.0), ("seam", 0.49), ("brace", 0.74, 1.05)]),
 "D": dict(path=[(24, -18, 172), (35, -34, 187), (42, -60, 209), (48, -92, 234), (56, -120, 256), (71, -141, 273), (91, -153, 284), (109, -161, 294), (117, -164, 308), (113, -161, 324), (98, -150, 341)],
           w=[36, 36, 36, 35, 33, 30, 28, 26, 22, 15, 2], under=[(-1, 0.6, -0.4), (-1, 0.7, -0.5), (-0.9, 0.8, -0.6), (-0.9, 0.8, -0.7), (-0.8, 0.8, -0.9), (-0.5, 0.6, -1), (-0.3, 0.4, -1), (-0.7, 0.4, -0.7), (-1, 0.3, 0), (-1, 0.3, 0.4), (-1, 0.3, 0.6)],
           items=[("seam", 0.17), ("buckle", 0.3), ("seam", 0.535), ("brace", 0.73, 0.9)])}
SEG, SUCK = 12, 9

class Tube:
    """Moving frame along a tentacle: pos, tangent u, outside n (opposite of the suckers), side s, width."""
    def __init__(self, T, s):
        key = [p3(s * x, y, z) for x, y, z in T["path"]]; self.f = bp.polyline(bp.resample(key, 160)); L = [0.0]
        for a, b in zip(key, key[1:]): L.append(L[-1] + (b - a).length)
        self.k = [x / L[-1] for x in L]; self.w_, self.d_ = T["w"], [V((s * a, b, c)).normalized() for a, b, c in T["under"]]
    def _i(self, arr, t):
        t = max(0.0, min(1.0, t))
        for i in range(len(self.k) - 1):
            if t <= self.k[i + 1] + 1e-9: e = (t - self.k[i]) / (self.k[i + 1] - self.k[i]); return arr[i] * (1 - e) + arr[i + 1] * e
        return arr[-1]
    def w(self, t): return self._i(self.w_, t) / 100
    def at(self, t):
        c = self.f(t); u = (self.f(min(1, t + 0.025)) - self.f(max(0, t - 0.025))).normalized(); n = -self._i(self.d_, t); n = (n - u * n.dot(u)).normalized(); return c, u, n, u.cross(n), self.w(t)
    def pt(self, t, a, h):
        """a = -1..1 across (1 = edge), h = height over the outer face in units of the width."""
        c, u, n, s, w = self.at(t); return c + s * (a * w / 2) + n * (w * (0.46 + h))
    def ring(self, t, k=1.0):
        c, u, n, s, w = self.at(t); x, y, e = w / 2 * k, w * 0.46 * k, w * 0.2 * k
        return [c + s * p + n * q for p, q in ((-x + e, -y), (x - e, -y), (x, -y + e), (x, y - e), (x - e, y), (-x + e, y), (-x, y - e), (-x, -y + e))]

JOINT = {}
def _tentacle(key, s):
    T = TENT[key]; tb = Tube(T, s); nm = f"{key}{'L' if s > 0 else 'R'}"; N = 4
    ts = [1 - (1 - i / SEG) ** 1.12 for i in range(SEG + 1)]; cut = [ts[3 * i] for i in range(N)] + [1.01]
    for i in range(N):
        c = tb.f(ts[3 * i]); part(f"{nm}{i + 1}", (c.x * 100, c.y * 100, G - c.z * 100), f"{nm}{i}" if i else "Body"); JOINT[f"{nm}{i + 1}"] = (tb.at(ts[3 * i])[3], tb.at(ts[3 * i])[2])
    def where(t): i = max(k for k in range(N) if t >= cut[k] - 1e-6); return P[f"{nm}{i + 1}"], D[f"{nm}{i + 1}"]
    for i in range(SEG):                                                                               # armour segments, mitred at the joints
        q, _ = where(ts[i]); a, b = ts[i] + 0.0022, ts[i + 1] - 0.0022; m = M["main"]
        if i == SEG - 1: bp.loft(q, [tb.ring(a, 1.02), tb.ring((a + 1) / 2, 0.96), tb.ring(1.0, 0.25)], m)
        else: bp.loft(q, [tb.ring(a, 1.03), tb.ring((a + b) / 2, 1.03), tb.ring(b, 0.985)], m)
    for i in range(N): bp.loft(P[f"{nm}{i + 1}"], [tb.ring(ts[3 * i] + (ts[min(3 * i + 3, 11)] - ts[3 * i]) * k / 9 - (0.012 if k == 0 and i else 0), 0.88) for k in range(10)], M["ink"])
    for i in range(SUCK):                                                                              # square rings with a hole through the sides
        t = 0.2 + 0.68 * (i / (SUCK - 1)) ** 0.93; q, _ = where(t); c, u, n, sd, w = tb.at(t); z = max(0.055, min(0.18, w * 0.54)); c = c - n * (w * 0.46 + z * 0.3); h = w * 0.3
        cr = lambda k, o: [c + u * (x * z / 2 * k) + n * (y * z / 2 * k) + sd * o for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        O, I = cr(1.0, -h), cr(0.46, -h); O2, I2 = cr(1.0, h), cr(0.46, h)
        for k in range(4): j = (k + 1) % 4; bp.hexa(q, [O[k], O[j], I[j], I[k]], [O2[k], O2[j], I2[j], I2[k]], M["magenta"])
        bp.hexa(q, cr(0.5, -h * 0.72), cr(0.5, h * 0.72), M["magdark"]); e = [c - n * (z * 0.5) + u * x * z * 0.24 + sd * y * h * 0.5 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bp.hexa(D[q.name.split("_")[1]], [x + n * 0.01 for x in e], [x - n * 0.006 for x in e], M["magdark"])
    for k, t in enumerate((0.14, 0.31, 0.42, 0.57, 0.64, 0.8)):                                        # flat square rivets on the outside and on both flanks
        q, _ = where(t); c, u, n, sd, w = tb.at(t); r = 0.026 * (0.8 if t > 0.6 else 1)
        for d_, v, off in ((n, sd, 0.474), (sd, n, 0.516), (-sd, n, 0.516)):
            b = c + d_ * (w * off) + (u * 0.02 * (-1) ** k if d_ is not n else V()); e = [b + u * x * r + v * y * r for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(q, [x - d_ * 0.02 for x in e], [x + d_ * 0.012 for x in e], M["rivet"])
    g, g2 = M["gold"], M["gold2"]
    for it in T["items"]:
        kind, t = it[:2]; q, d = where(t); c, u, n, sd, w = tb.at(t); L = (tb.f(1) - tb.f(0)).length; dt = lambda px: px / 100 / tb_len(tb)
        if kind == "seam": bp.loft(d, [tb.ring(t - dt(1.5), 1.05), tb.ring(t + dt(1.5), 1.05)], M[f"seam{int(q.name[-1]) - 1}"])
        elif kind == "buckle":
            z = w * 0.4; top = c + n * (w * 0.46); cr = lambda k, o: [top + u * x * z * k + sd * y * z * 1.02 * k + n * o for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            O, I, O2, I2 = cr(1, -0.03), cr(0.5, -0.03), cr(0.94, 0.05), cr(0.5, 0.045)
            for k in range(4): j = (k + 1) % 4; bp.hexa(q, [O[k], O[j], I[j], I[k]], [O2[k], O2[j], I2[j], I2[k]], g2 if k in (2,) else g)
            bp.hexa(q, cr(0.5, -0.03), cr(0.5, 0.012), M["dark"]); e = cr(0.36, 0.01); bp.loft(q, [[top + u * x * z * 0.4 + sd * y * z * 0.4 + n * 0.0 for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))], [top + u * x * 0.004 + sd * y * 0.004 + n * 0.055 for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]], lambda k: CRY()[k])
            for a in (1, -1):                                                                          # strap around the flanks
                k = z * 0.42; e = [(0.46, 1.03), (0.3, 1.07), (-0.34, 1.07)]
                for (h0, x0), (h1, x1) in zip(e, e[1:]): o = lambda h, x, p: [c + n * (w * h) + sd * (a * w / 2 * x + a * p) + u * y * k for y in (-1, 1)]; A, B = o(h0, x0, 0.026), o(h1, x1, 0.026); A0, B0 = o(h0, x0, -0.02), o(h1, x1, -0.02); bp.hexa(q, [A0[0], A0[1], B0[1], B0[0]], [A[0], A[1], B[1], B[0]], g)
        elif kind == "cry":
            k = it[2]; b = c + n * (w * 0.4); bp.gem(q, b, n + V((0, 0, 0.5)), 0.085 * k, 0.3 * k, CRY(), waist=0.6); bp.gem(q, b + u * 0.1 * k, n + u * 0.4, 0.05 * k, 0.17 * k, CRY(), waist=0.6)
        elif kind == "brace":                                                                          # open gold frame: two side beams, prow towards the tip, cross beam behind
            k = it[2]; R = lambda px, a, h: tb.pt(t + dt(px * k), a, h)
            for a in (1, -1):                                                                          # mitred outline: (px along, outer a, inner a, bottom, top)
                o = [(-20, 1.12, 0.7), (4, 1.2, 0.78), (31, 0.0, 0.0)]; i_ = [(-20, 0.7), (1, 0.78), (16, 0.0)]; hb, ht = (-0.26, -0.26, -0.12), (0.12, 0.08, 0.1)
                for e in (0, 1):
                    A = [R(o[e][0], a * o[e][1], hb[e]), R(o[e + 1][0], a * o[e + 1][1], hb[e + 1]), R(i_[e + 1][0], a * i_[e + 1][1], hb[e + 1]), R(i_[e][0], a * i_[e][1], hb[e])]
                    T2 = [R(o[e][0], a * o[e][1] * 0.95, ht[e]), R(o[e + 1][0] - 2 * e, a * o[e + 1][1] * 0.95, ht[e + 1]), R(i_[e + 1][0], a * i_[e + 1][1], ht[e + 1]), R(i_[e][0], a * i_[e][1], ht[e])]
                    bp.hexa(q, A, T2, g2 if e and a > 0 else g)
                bp.hexa(q, [R(-27, a * 1.12, -0.26), R(-20.3, a * 1.12, -0.26), R(-20.3, a * 0.3, -0.05), R(-27, a * 0.3, -0.05)], [R(-27, a * 1.06, 0.14), R(-20.3, a * 1.06, 0.12), R(-20.3, a * 0.3, 0.14), R(-27, a * 0.3, 0.16)], g)
            b = R(-5, 0, -0.1); bp.gem(q, b, n * 0.5 - u * 0.3 + V((0, 0, 0.7)), 0.105 * k, 0.36 * k, CRY(), waist=0.6); bp.gem(q, R(-12, 0.25, -0.08), n * 0.6 - u * 0.35 + V((0, 0, 0.6)), 0.058 * k, 0.2 * k, CRY(), waist=0.6)

def tb_len(tb):
    if not hasattr(tb, "L"): tb.L = sum((tb.f((i + 1) / 60) - tb.f(i / 60)).length for i in range(60))
    return tb.L

def _tentacles():
    for k in "ABCD":
        for s in (1, -1): _tentacle(k, s)

STEPS = [("materials", _materials), ("skull", _skull), ("face", _face), ("crown + ears", _crown), ("tentacles", _tentacles)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["dark"], M["brow"], M["fore"]), M["edge"], 0.01)
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.trident_shrine(NAME, 1.57))
    return P

FRAMES, HIT = 180, 104
# beat per tentacle pair in degrees per joint (root .. tip): wind-up (+ = opens away from the suckers), strike (- = curls in); phase of the idle wave
BEAT = {"A": ((5, 9, 9, 8), (-3, -7, -9, -9), 0.0), "B": ((8, 7, 8, 8), (-2, -5, -8, -10), 1.5), "C": ((8, 7, 7, 8), (0, -4, -8, -6), 3.0), "D": ((8, 6, 6, 8), (1, -4, -8, -5), 4.4)}
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: floats, waves run down the eight tentacles; it rises, spreads them and opens the beak, strikes at HIT - the shrine answers with a pulse of light."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; none = [(1, 0), (2, 0)]; b = P["Body"].obj
    rot = lambda k, ax, keys, idle: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L))
    bk.drive_keys(b, "location", 2, b.location[2] + 0.07, [(H - 46, 0), (H - 12, 0.2), (H - 5, 0.2), (H + 3, 0.05), (H + 18, 0.17), (H + 64, 0)], c, idle=(0.05, 2, 0, L))
    rot("Body", 0, [(H - 46, 0), (H - 12, -7), (H - 5, -7), (H + 2, 5), (H + 20, -2), (H + 56, 0)], (1.2, 2, 1.2)); rot("Body", 1, none, (1.6, 1, 0.4)); rot("Body", 2, none, (3.0, 1, 1.6))
    rot("Beak", 0, [(H - 40, 0), (H - 12, 13), (H - 4, 13), (H + 1, -15), (H + 8, -12), (H + 36, 0)], (2.2, 2, 0.4))
    for k, s in (("EarL", 1), ("EarR", -1)): rot(k, 2, [(H - 40, 0), (H - 12, s * 13), (H - 5, s * 13), (H + 3, s * -9), (H + 40, 0)], (4.0, 4, 0.3 if s > 0 else 0.3 + math.pi))
    for key, (op, st, ph) in BEAT.items():
        for s in (1, -1):
            for i in range(4):
                k = f"{key}{'L' if s > 0 else 'R'}{i + 1}"; sd, n = JOINT[k]; d = 2.5 * i; p = ph + (0.7 if s < 0 else 0) - 0.85 * i
                for ax in range(3):                                                                    # curl (around sd) + sideways sway (around n) as one sine per axis
                    A, B = sd[ax] * (1.6, 3.2, 4.8, 4.8)[i], s * n[ax] * (1.2, 2.0, 3.2, 3.6)[i]; x, y = A * math.cos(p) + B * math.cos(p + 1.3), A * math.sin(p) + B * math.sin(p + 1.3)
                    rot(k, ax, [(H - 46 + d, 0), (H - 14 + d, op[i] * sd[ax]), (H - 5 + d, op[i] * sd[ax]), (H + 3 + d, st[i] * sd[ax]), (H + 12 + d, st[i] * sd[ax]), (H + 50 + d, 0)], (math.hypot(x, y), 2, math.atan2(y, x)))
    for i in range(4): a = H - 2 + 5 * i; plates.glow_keys(M[f"seam{i}"], [(a - 5, 0), (a + 2, 1.5), (a + 12, 0.9), (a + 36, 0)], c, 0.2, idle=(0.3, 3, -1.0 * i, L))
    plates.glow_keys(M["eye"], [(H - 34, 0), (H - 10, 1.0), (H + 10, 0.8), (H + 44, 0)], c, 0.2, idle=(0.12, 2, 0, L)); plates.glow_keys(M["glow"], [(H - 34, 0), (H - 8, 1.2), (H + 12, 1.0), (H + 44, 0)], c, 0.2, idle=(0.2, 3, 0.6, L))
    for k, v in (("cry2", 0.35), ("cry", 0.35), ("cry3", 0.3)): plates.glow_keys(M[k], [(H - 4, 0), (H + 6, v), (H + 18, v * 0.6), (H + 46, 0)], c, 0.15, idle=(0.05, 3, -1.5, L))
    return plates.animate_trident_shrine(PL, c, L, H + 2)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=20.0, elevation=9.0, lens=85, res=1080, margin=0.74)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.8))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kraken.blend")); print("BLEND saved")

def stage_clip(res=1080):
    """Square clip with room for the spread tentacles."""
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=20.0, elevation=11.0, lens=85, res=res, margin=0.8)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
