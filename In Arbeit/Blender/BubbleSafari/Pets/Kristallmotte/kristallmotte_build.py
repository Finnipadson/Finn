"""Kristallmotte - Bubble-Safari-Pet (Kristall, selten), Blockfiguren-Bauweise, nach ansichten-kristall-selten.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python kristallmotte_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): hovering moth, faces -Y. fuzzy violet body upright: abdomen tip z 12 -> thorax z 110..152 -> head z 150..194
#   (y -88..-46); big glowing cyan square eyes x +-13 z 172 + small pale beak between them; pale lavender fur collar + chevron
#   down the chest; abdomen of downward fur scales. 2 segmented antennae up to z 216 with outward curls at x +-40 (y -84).
#   4 wings, fan-shaped from the roots: upper to (142, 206) / down to (100, 108); lower to (110, 58) / (100, 28).
#   wings: dark vein grid, violet cells -> blue -> cyan rim band, glowing cyan diamond windows in a ring; swept back a little (side view).
COL = dict(fur="#4D35C3", fur_l="#7446DC", fur_d="#3827A1", fur2="#916BF0", lav="#AC9DF5", pale="#C7E1F7", dark="#261471",
           vein="#22125E", wv="#5A3ED0", wv_l="#7E5AE6", wb="#366CE4", wb_l="#4CB2F5", wc="#78DFFB", wc_l="#B8F0FF",
           win="#5CF0FF", win_l="#D8FCFF", glow="#40E8FF", rim="#141040", beak="#B8AEF0",
           pu="#7446DC", pu_l="#916BF0", pu_d="#4D35C3")
FUR = ("fur", "fur_l", "fur_d", "lav", "pale")
fur = pk.mix("fur", "fur_l", "fur_d", "fur2")
KR = 0.45              # wings cupped backwards: y grows with the distance from the wing root (sheet SIDE)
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
        return V((s * (R[0] + r * math.cos(a)), -40 + r * KR, R[1] + r * math.sin(a))) / 100
    NR = len(TB) - 1
    def cellcol(i, j):
        h = (i * 3 + j * 5) % 4
        if i == NR - 1: return ("wc", "wc_l", "wb_l", "wc")[h]
        if i == NR - 2: return ("wb", "wv_l", "wb_l", "wb")[h]
        return ("wv_l", "wv", "wb", "wv_l")[h]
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
                pk.bp.hexa(W, [p - nrm * TV / 2 for p in c4], [p + nrm * TV / 2 for p in c4], M["vein"])      # vein plate
                cen = sum(c4, V()) / 4; ins = [cen + (p - cen) * 0.86 for p in c4]
                off = nrm * ((i + j + k) % 2) * 0.006
                pk.bp.hexa(W, [p - nrm * TH / 2 + off for p in ins], [p + nrm * TH / 2 + off for p in ins], M[cellcol(i, j + k)])
            if (i, j) in windows:                                                                     # big glowing diamond window
                um, tm, dt, du = (u0 + u1) / 2, (ti0 + ti1) / 2, (ti1 - ti0) / 2, (u1 - u0) / 2
                for f, key2, h0, h1 in ((1.12, "vein", 0.0, 0.022), (0.94, "win", 0.018, 0.016), (0.4, "win_l", 0.03, 0.014)):
                    dia = [P(tm - dt * f, um), P(tm, um + du * f), P(tm + dt * f, um), P(tm, um - du * f)]
                    for sg in (1, -1):
                        lo = [p + nrm * sg * (TH / 2 + h0 - 0.006) for p in dia]
                        pk.bp.hexa(W, lo, [p + nrm * sg * h1 for p in lo], M[key2])
    # thick dark root bar where the wing meets the body
    pk.pillow(W, (s * (R[0] + 4), -38, R[1]), (8, 9, 12), M["fur_d"], ch=0.4)

UPPER = ((62, 100), (100, 106), (108, 120), (118, 136), (126, 152), (132, 174), (140, 198), (112, 206), (82, 198), (52, 178))
LOWER = ((30, 56), (48, 42), (70, 32), (90, 22), (100, 28), (108, 44), (110, 58), (104, 72), (94, 88), (80, 102), (56, 108))
def _wings():
    for s in (1, -1):
        wing(s, "U", (24, 128), UPPER, (0, 0.34, 0.62, 0.84, 1.0), 5, {(1, 1), (1, 3), (2, 0), (2, 2), (2, 4)})
        wing(s, "D", (22, 88), LOWER, (0, 0.38, 0.74, 1.0), 4, {(1, 1), (1, 3), (0, 2)})

EYE_X, EYE_Z = 13, 173
HT = ((150, -86, -48, 22), (160, -92, -46, 26), (172, -93, -45, 27), (182, -89, -47, 24), (190, -80, -52, 16))
def _head():
    q, d = part("Head", (0, -66, 170), "Body")
    pk.zbody(q, HT, lambda i, j: fur(i, j, i >= 3), ex=0.66, seed=7, top="fur")
    for s in (1, -1):
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-8, 8) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.8, EYE_Z), (s * 0.3, -1, 0.05), 9.5, 8.5, ("rim", "glow", "rim", "shine"), iris=False, e0=-0.05)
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

STEPS = [("body", _body), ("wings", _wings), ("head", _head)]
pk.main("Kristallmotte", "kristall-selten", 1, COL, FUR, STEPS, HERE, light=1.2, side_az=60, moves={"Head": (0, 0, -12)},
        glow={"win": 1.6, "win_l": 1.2, "glow": 1.6, "wc": 0.35, "wc_l": 0.3},
        shots=[((-88, -10, 120), 0, 5, 200), ((0, -70, 180), 0, 4, 120)])     # A: Fluegel (Bild links) von vorne, B: Gesicht
