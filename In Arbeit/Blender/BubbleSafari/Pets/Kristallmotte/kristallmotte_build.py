"""Kristallmotte - Bubble-Safari-Pet (Kristall, selten), Blockfiguren-Bauweise, nach ansichten-kristall-selten.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python kristallmotte_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): hovering moth, faces -Y. fuzzy violet body upright: abdomen tip z 12 -> thorax z 110..152 -> head z 150..194
#   (y -88..-46); big glowing cyan square eyes x +-13 z 172 + small pale beak between them; pale lavender fur collar + chevron
#   down the chest; abdomen of downward fur scales. 2 segmented antennae up to z 216 with outward curls at x +-40 (y -84).
#   4 wings, fan-shaped from the roots: upper to (142, 206) / down to (100, 108); lower to (110, 58) / (100, 28).
#   wings: dark vein grid, violet cells -> blue -> cyan rim band, glowing cyan diamond windows in a ring; swept back a little (side view).
COL = dict(fur="#4D35C3", fur_l="#7446DC", fur_d="#3827A1", fur2="#916BF0", lav="#AC9DF5", pale="#C7E1F7", dark="#261471",
           vein="#22125E", wv="#5A3ED0", wv_l="#7E5AE6", wb="#366CE4", wb_l="#4CB2F5", wc="#78DFFB", wc_l="#B8F0FF",
           win="#5CF0FF", win_l="#D8FCFF", glow="#40E8FF", rim="#141040", shine="#FFFFFF", beak="#B8AEF0",
           pu="#7446DC", pu_l="#916BF0", pu_d="#4D35C3")
FUR = ("fur", "fur_l", "fur_d", "lav", "pale")
fur = pk.mix("fur", "fur_l", "fur_d", "fur2")
KR = 0.12              # wings cupped backwards: y grows with the distance from the wing root (sheet SIDE)
TILT = 0.36             # wings lean back with height (TOP view shows the wing surface)
SWEEP = 0.3            # wings swept back: y grows by SWEEP per px of x (side view shows the wing area)

BT = ((12, -26, -12, 5), (22, -34, -10, 10), (36, -42, -10, 16), (52, -52, -14, 23), (70, -60, -18, 27), (88, -66, -22, 28),
      (104, -72, -26, 27), (116, -78, -30, 26))
TT = ((110, -80, -28, 26), (124, -90, -30, 32), (136, -90, -34, 31), (146, -84, -40, 24))
def _body():
    q, d = part("Body", (0, -50, 100))
    pk.zbody(q, BT, lambda i, j: fur(i, j, i % 2 == 0), ex=0.7, seed=4, bottom="fur_d")
    pk.zbody(q, TT, lambda i, j: fur(i + 1, j, True), ex=0.7, seed=6, top="fur")
    # abdomen scales: rows of fur blades pointing down (concept: lavender spiky segments)
    for r, z in enumerate((100, 84, 68, 52, 36, 24)):
        pts = []
        for a in range(-80, 260, 34 if z > 40 else 48):
            (x, y, _), nn = pk.zsurf(BT, z, a + r * 11, 1.0, 0.7)
            pts.append(((x, y, z), nn, (0, 0.2, -1)))
        pk.fur(q, pts, ("lav", "fur2", "fur_l") if r % 2 else ("fur2", "fur_l", "lav"), L=(13, 18), w=(9, 12), seed=10 + r, th=4.0)
    # pale chevron collar on the chest (concept FACE / DETAIL B)
    pts = []
    for k in range(9):
        a = 200 + k * 17.5; z = 146 - abs(k - 4) * 5
        (x, y, _), nn = pk.zsurf(TT, z, a, 1.5, 0.7)
        pts.append(((x, y, z), nn, (0, -0.1, -1)))
    pk.fur(q, pts, ("pale", "lav"), L=(18, 24), w=(11, 14), seed=3, th=5.0)
    pts = []
    for k in range(7):
        a = 214 + k * 18.5; z = 128 - abs(k - 3) * 6
        (x, y, _), nn = pk.zsurf(TT, z, a, 1.5, 0.7)
        pts.append(((x, y, z), nn, (0, -0.1, -1)))
    pk.fur(q, pts, ("lav", "pale", "fur2"), L=(16, 22), w=(10, 13), seed=4, th=5.0)
    # pale fur chevron down the back (sheet BACK view)
    for r, (T, z0) in enumerate(((TT, 146), (TT, 132), (TT, 118), (BT, 104))):
        pts = []
        for k in range(-2, 3):
            z = z0 - abs(k) * 5; (x_, y, _), nn = pk.zsurf(T, z, 90 + k * 20, 1.5, 0.7)
            pts.append(((x_, y, z), nn, (0, 0.1, -1)))
        pk.fur(q, pts, ("lav", "pale") if r % 2 == 0 else ("fur2", "lav"), L=(15, 20), w=(10, 13), seed=20 + r, th=4.5)

def wing_pt(s, x, z, Y0, X0):
    return (s * x, Y0 + (x - X0) * SWEEP, z)
def wing(s, key, R, outline, TB, NC, windows, t0=0.12):
    """Fan-shaped wing from root R (front-view px). outline = points (x, z) around the free edge, ordered by angle.
    TB = radial band borders 0..1 (few big cells like the concept). Dark vein plate behind, inset coloured cells front + back;
    windows = {(band, column)} big glowing cyan diamonds with a dark rim."""
    W, wd = part(f"Wing{key}{'L' if s > 0 else 'R'}", (s * R[0], -40, R[1]), "Body")
    pol = [(math.atan2(z - R[1], x - R[0]), math.hypot(x - R[0], z - R[1])) for x, z in outline]
    def rad(a):
        for (a0, r0), (a1, r1) in zip(pol, pol[1:]):
            if a0 <= a <= a1: return r0 + (r1 - r0) * (a - a0) / (a1 - a0)
        return pol[0][1] if a < pol[0][0] else pol[-1][1]
    A0, A1 = pol[0][0], pol[-1][0]
    nrm = V((0, -1, 0))
    def P(t, u):
        a = A0 + (A1 - A0) * u; r = rad(a) * (t0 + (1 - t0) * t)
        dz = r * math.sin(a); return V((s * (R[0] + r * math.cos(a)), -40 + r * KR + abs(dz) * TILT, R[1] + dz)) / 100
    NR = len(TB) - 1
    def cellcol(i, j):
        h = (i * 3 + j * 5) % 4
        if i == NR - 1: return ("wc", "wc_l", "wc", "wc_l")[h]                       # broad pale cyan rim (concept)
        if i == NR - 2: return ("wb_l", "wc", "wb_l", "wb")[h]
        if i == NR - 3: return ("wb", "wv_l", "wb", "wv")[h]
        return ("wv", "fur_d", "wv", "wv_l")[h]                                    # deep violet towards the root
    TH, TV = 0.05, 0.03
    for i in range(NR):
        for j in range(NC):
            u0, u1, ti0, ti1 = j / NC, (j + 1) / NC, TB[i], TB[i + 1]
            sub = 2 if i == NR - 1 else 1                                                             # rim band: 2 cells per column
            c4 = [P(ti0, u0), P(ti0, u1), P(ti1, u1), P(ti1, u0)]
            nrm = (c4[2] - c4[0]).cross(c4[3] - c4[1]).normalized()
            if nrm.y > 0: nrm = -nrm
            for k in range(sub):
                ua, ub = u0 + (u1 - u0) * k / sub, u0 + (u1 - u0) * (k + 1) / sub
                c4 = [P(ti0, ua), P(ti0, ub), P(ti1, ub), P(ti1, ua)]
                pk.bp.hexa(W, [p - nrm * TV / 2 for p in c4], [p + nrm * TV / 2 for p in c4], M["dark"])      # thin seam plate (tile mosaic, no lead lines)
                cen = sum(c4, V()) / 4; ins = [cen + (p - cen) * 0.93 for p in c4]
                off = nrm * ((i + j + k) % 2) * 0.006
                pk.bp.hexa(W, [p - nrm * TH / 2 + off for p in ins], [p + nrm * TH / 2 + off for p in ins], M[cellcol(i, j + k)])
    for tm, um, h in windows:                                                                          # big glowing hex windows in an arc
        c = P(tm, um); a = (P(tm + 0.02, um) - P(tm - 0.02, um)).normalized(); b = (P(tm, um + 0.02) - P(tm, um - 0.02)).normalized()
        b = (b - a * a.dot(b)).normalized(); nn = a.cross(b).normalized()
        if nn.y > 0: nn = -nn
        hexa = lambda k: [c + (a * math.cos(t) * 1.55 + b * math.sin(t) * 0.95) * (h * k / 100) for t in [math.pi / 3 * q for q in range(6)]]   # pointy along the wing ray
        for k, key2, h0, h1 in ((1.32, "fur_d", 0.0, 0.02), (1.0, "win", 0.016, 0.016), (0.32, "win_l", 0.028, 0.014)):
            for sg in (1, -1):
                lo = [p_ + nn * sg * (TH / 2 + h0 - 0.006) for p_ in hexa(k)]
                pk.bp.loft(W, [lo, [p_ + nn * sg * h1 for p_ in lo]], M[key2])
    # thick dark root bar where the wing meets the body
    pk.pillow(W, (s * (R[0] + 4), -38, R[1]), (8, 9, 12), M["fur_d"], ch=0.4)

UPPER = ((62, 100), (100, 106), (108, 120), (118, 136), (126, 152), (132, 174), (140, 198), (112, 206), (82, 198), (52, 178))
LOWER = ((30, 56), (48, 42), (70, 32), (90, 22), (100, 28), (108, 44), (110, 58), (104, 72), (94, 88), (80, 102), (56, 108))
def _wings():
    for s in (1, -1):
        wing(s, "U", (24, 128), UPPER, (0, 0.2, 0.38, 0.56, 0.72, 0.87, 1.0), 7, [(0.46, 0.16, 11), (0.56, 0.42, 12.5), (0.6, 0.67, 12.5), (0.5, 0.9, 10), (0.82, 0.52, 8)])   # mosaic of small tiles,
        wing(s, "D", (22, 88), LOWER, (0, 0.28, 0.52, 0.76, 1.0), 5, [(0.5, 0.28, 10.5), (0.56, 0.68, 10.5), (0.82, 0.48, 7)])                             # windows in an arc

EYE = tuple((a * 1.15, b * 1.25) for a, b in ((-9, -6), (-8, 2), (4, 8), (11, 6), (11, -1), (2, -7)))   # almond eye, outer corner up
def eye(q, s, c, n):
    """Glowing almond eye (concept FACE): thin dark rim, cyan glow, light centre, white highlight - not a square goggle."""
    n, u, sd = pk.frame(n); C = p3(*c); sd = sd * s
    poly = lambda k, e, da=0, db=0: [C + sd * ((a * k + da) / 100) + u * ((b * k + db) / 100) + n * (e / 100) for a, b in EYE]
    pk.bp.loft(q, [poly(1.2, -2), poly(1.2, 0.8)], M["rim"])
    pk.bp.loft(q, [poly(1.0, 0.4), poly(1.0, 1.5)], M["glow"])
    pk.bp.loft(q, [poly(0.45, 1.0, 0, 0.5), poly(0.45, 2.0, 0, 0.5)], M["win_l"])
    pk.bp.loft(q, [poly(0.18, 1.4, -3, 2.5), poly(0.18, 2.4, -3, 2.5)], M["shine"])
EYE_X, EYE_Z = 13, 173
HT = ((150, -86, -48, 22), (160, -92, -46, 26), (172, -93, -45, 27), (182, -89, -47, 24), (190, -80, -52, 16))
def _head():
    q, d = part("Head", (0, -66, 170), "Body")
    pk.zbody(q, HT, lambda i, j: fur(i, j, i >= 3), ex=0.66, seed=7, top="fur")
    for s in (1, -1):
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-8, 8) for dz in (-7, 7))
        eye(q, s, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.3, -1, 0.05))
    pk.bp.chunk(q, p3(0, -96, 160), p3(0, -99, 151), V((0, -1, 0)), 0.07, 0.05, 0.025, 0.02, M["beak"], 0.3)   # pale beak-like proboscis
    # fur tufts on the crown + cheeks
    pts = [((s * 16, -70, 192), (s * 0.4, -0.2, 1), (s * 0.4, 0.3, 0.6)) for s in (1, -1)] + [((0, -60, 194), (0, 0.2, 1), (0, 1, 0.3))]
    pts += [((s * 22, -80, 156), (s, -0.4, -0.2), (s * 0.4, 0.2, -1)) for s in (1, -1)]
    pk.fur(q, pts, ("fur_l", "fur2"), L=(12, 16), w=(9, 11), seed=8, th=4.0)
    pts = []                                                                                    # fur ruff around the face (DETAIL B)
    for s in (1, -1):
        for k in range(5):
            z = 152 + k * 9; (x, y, _), nn = pk.zsurf(HT, z, 90 - s * 90 + s * 10, 1.0, 0.66)
            pts.append(((x, y, z), (nn[0], nn[1] - 0.3, 0), (s * 0.6, 0.5, -0.4)))
    pk.fur(q, pts, ("lav", "fur2", "fur_l"), L=(14, 19), w=(10, 12), seed=9, th=4.5)
    pts = []                                                                                    # fluffy head (concept FACE): fur blades all around
    for r, z in enumerate((160, 172, 184)):
        for a in range(-40, 221, 26):
            aa = a + (13 if r % 2 else 0)
            if 215 < aa % 360 < 325: continue                                                   # face stays free
            (x, y, _), nn = pk.zsurf(HT, z, aa, 0.5, 0.66)
            pts.append(((x, y, z), nn, (nn[0] * 0.6, 0.6, 0.5 - r * 0.4)))
    pk.fur(q, pts, ("fur_l", "fur2", "lav"), L=(13, 17), w=(10, 12), seed=12, th=4.0)
    # antennae: chains of blocks rising from the crown into an outward curl (front plane, slightly in front of the head)
    for s in (1, -1):
        A, _ = part(f"Antenne{'L' if s > 0 else 'R'}", (s * 8, -74, 190), "Head")
        path = [(s * 7, -72, 188), (s * 9, -75, 196), (s * 12, -78, 204), (s * 16, -81, 212), (s * 23, -83, 219)]
        C = (40, -86, 209)
        for k in range(12):
            phi = math.radians(135 - k * 29); r = 13 * (1 - 0.045 * k)
            path.append((s * (C[0] + r * math.cos(phi)), C[1], C[2] + r * math.sin(phi)))
        for k, p in enumerate(path):
            sz = 5.2 - k * 0.12
            pk.pillow(A, p, (sz, sz, sz), M["pu_l" if k % 2 else "pu"], ch=0.3, taper=0.9)

_build = pk.build
def build_thin(*a, **k):
    P = _build(*a, **k)
    import bpy
    for o in bpy.data.collections[f"BK_{pk.NAME}"].all_objects:
        m = o.modifiers.get("BK_Outline")
        if m and "_Wing" in o.name: m.thickness *= 0.45
    return P
pk.build = build_thin

STEPS = [("body", _body), ("wings", _wings), ("head", _head)]
pk.main("Kristallmotte", "kristall-selten", 1, COL, FUR, STEPS, HERE, passform=True, light=1.2, side_az=60, moves={"Head": (0, 0, -12)},
        glow={"win": 1.6, "win_l": 1.2, "glow": 1.6, "wc": 0.35, "wc_l": 0.3},
        shots=[((-88, -10, 120), 0, 5, 200), ((0, -70, 180), 0, 4, 120)])     # A: Fluegel (Bild links) von vorne, B: Gesicht
