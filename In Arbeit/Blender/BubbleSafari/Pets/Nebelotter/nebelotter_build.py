"""Nebelotter - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python nebelotter_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): brown otter, front half raised, faces -Y. body y -104..100 sloping from z 140 (chest) to z 54 (rump), +-64;
#   cream chest + face, head z 140..216 (y -144..-24) with black nose, 2 teeth, white whiskers to +-70, yellow eyes + stern brows;
#   moss patches + 3 sprouts on shoulders/back; thick tail lying on the ground y 96..162 bending to its LEFT (+x); cream claws.
COL = dict(brown="#B07E66", brown_l="#C4927A", brown_d="#7A5040", edge="#E8C8B0", cream="#F8E0CA", cream2="#EED0B6", lime="#98B828",
           lime_l="#B4CC3C", lime_d="#6E8A18", nose="#1E1410", whisk="#F2E2CC", claw="#F4ECDD", yel="#FFD21E", dark="#3A2418", tooth="#FFFFFF")
FUR = ("brown", "brown_l", "brown_d", "cream", "cream2")
brown = pk.mix("brown", "brown_l", "brown_d"); lime = pk.mix("lime", "lime_l", "lime_d")
BT = ((-104, 30, 142, 44), (-86, 16, 138, 58), (-52, 14, 126, 66), (-12, 14, 116, 64), (28, 14, 108, 60), (66, 16, 94, 52), (94, 22, 74, 38))

def _body():
    q, d = part("Body", (0, -10, 60))
    def mat(i, j):
        a = pk.ang(j, 18); sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if i <= 2 and sn < 0.2 and abs(c) < 0.75: return M["cream" if (i + j) % 3 else "cream2"]
        return brown(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=0.74, front="cream", back="brown")
    pk.limb(q, [(0, -92, 126, 40, 38), (0, -96, 142, 40, 38), (0, -94, 156, 38, 36)], lambda j: M["cream" if j in (5, 6, 7, 0) else "brown"])   # neck
    for s in (1, -1):
        for y, x, zl, fx, back in ((-90, 40, 60, 66, False), (54, 50, 50, 78, True)):
            L, ld = part(f"Leg{'B' if back else 'F'}{'L' if s > 0 else 'R'}", (s * x, y, zl), "Body")
            if back: pk.pillow(L, (s * 54, 50, 40), (18, 30, 26), lambda j: brown(1, j), (0, 1, 0))
            pk.limb(L, [(s * x, y, zl, 15, 16), (s * (fx - 4), y - 4, 14, 14, 15)], lambda j: brown(2, j))
            pk.pillow(L, (s * fx, y - 12, 7), (18, 20, 7.5), lambda j: M["brown_l" if j in (4, 5) else "brown_d"], (s * 0.3, -1, 0), ch=0.3)
            for k in (-11, -3, 5, 13):
                pk.pillow(ld, (s * fx + k + s * 9, y - 32, 5), (3.4, 5, 4), M["claw"], (s * 0.3, -1, -0.2), ch=0.4, taper=0.6)
    rnd = random.Random(5); pts = []                                             # moss drape over shoulders + back, dripping down
    for y in range(-84, 14, 9):
        for a in range(20, 165, 13):
            top = math.sin(math.radians(a)); lim = 0.2 + 0.4 * (1 - abs(y + 50) / 70)
            drip = (a + y // 9 * 7) % 39 < 10 and top > -0.1
            if top > 1 - lim or (drip and y < 20):
                p, n = pk.ysurf(BT, y + rnd.uniform(-2, 2), a, 0, 0.74); pts.append((tuple(p), tuple(n)))
    pk.moss(q, pts, 5, (7, 10), ("lime", "lime_l", "lime_d"), 0.15)
    for k, y in enumerate((-70, -52, -34, -16, 2)):                               # moss strands dripping down both flanks
        for s in (1, -1):
            a = 90 - s * 52; p, n = pk.ysurf(BT, y, a, 0, 0.74)
            pk.moss_drip(q, p, (s * 0.25, 0, -1), n, 22 + (k * 7) % 16, 6.5, ("lime", "lime_d", "lime_l"), seed=k * 2 + (s > 0))
    for y, a in ((-40, 80), (-4, 100), (26, 84)):
        p, n = pk.ysurf(BT, y, a, 0, 0.74); top = V(p) + V((0, 0, 16))
        pk.limb(q, [tuple(V(p) + V((0, 0, 6))) + (2.4, 2.4), tuple(top + V((0, 0, 6))) + (2.2, 2.2)], lambda j: M["lime_d"], up=(1, 0, 0))
        for k in (-1, 1): pk.pillow(q, tuple(top + V((k * 6, 0, 8))), (6, 4, 3), M["lime" if k > 0 else "lime_l"], (0, 0, 1), (0, 1, 0), 0.34)

def _tail():
    """Long tapering tail lying straight back on the ground (details-sumpf row 4 DETAIL B)."""
    q, d = part("Tail", (0, 92, 40), "Body")
    C = [(0, 76, 50, 32, 20), (2, 106, 36, 30, 15), (6, 136, 26, 26, 11), (14, 164, 19, 20, 8), (26, 188, 15, 13, 6), (40, 206, 13, 5, 4)]
    pk.tube(q, C, lambda i, j: brown(i % 3, j, j in (3, 4, 5, 6)), n=14, ex=0.7, seed=4)

EYE_X, EYE_Z = 28, 184
HT = ((142, -130, -48, 44), (154, -138, -38, 56), (172, -140, -36, 60), (190, -136, -38, 60), (204, -128, -42, 60), (214, -120, -48, 58), (221, -108, -58, 50))
def _head():
    q, d = part("Head", (0, -96, 170), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 172 and sn < -0.35: return M["cream" if (i + j) % 3 else "cream2"]
        return brown(i, j, z > 196)
    pk.zbody(q, HT, mat, ex=0.46, seed=8, top="brown")
    pk.pillow(q, (0, -150, 162), (30, 14, 16), lambda j: M["cream" if j % 2 else "cream2"], ch=0.38)                    # muzzle
    pk.pillow(q, (0, -164, 175), (13, 5, 7), M["nose"], ch=0.35)
    pk.line(d, [(-20, -161, 152), (-8, -163, 150), (0, -163.5, 150), (8, -163, 150), (20, -161, 152)], 2.0, 1.4, key="dark")
    for s in (1, -1):
        pk.pillow(q, (s * 6, -162.5, 145), (4.5, 2, 5.5), M["tooth"], ch=0.35)
        for k, dz in enumerate((-4, 3)):                                          # whiskers
            pk.bp.bar(q, p3(s * 26, -158, 162 + dz), p3(s * (94 - k * 6), -150, 162 + dz * 3), V((0, -1, 0)), 0.035, 0.035, M["whisk"])
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.6) for dx in (-10, 10) for dz in (-8, 8))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 12, 7.5, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4.5, 0.8, 6.5), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 12, 6, -0.02), E(s * 12, 15, -0.02), V((s * 0.35, -1, 0.3)), 0.09, 0.08, M["brown_d"])          # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -62, 202), "Head")
        pk.pillow(e, (s * 54, -78, 214), (10, 7, 9), lambda j: M["brown_d"], (s * 0.5, -1, 0.2), ch=0.4)
    pk.moss(q, [((x, y, 219), (0, 0, 1)) for x, y in ((-14, -100), (0, -104), (14, -98), (-6, -88), (8, -86))], 4, (6, 8), ("lime", "lime_l", "lime_d"), 0.2)   # small moss tuft

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Nebelotter", "sumpf", 3, COL, FUR, STEPS, HERE, passform=True, side_az=70, moves={"Head": (-10, 0, 0)},
        shots=[((0, -140, 172), 0, 3, 150), ((0, 10, 95), 90, 5, 300)])     # A: Gesicht von vorne, B: Moos + Schwanz von der Seite
