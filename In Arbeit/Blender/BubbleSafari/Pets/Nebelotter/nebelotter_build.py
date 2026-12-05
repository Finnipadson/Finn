"""Nebelotter - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python nebelotter_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): brown otter, front half raised, faces -Y. body y -104..100 sloping from z 140 (chest) to z 54 (rump), +-64;
#   cream chest + face, head z 140..216 (y -144..-24) with black nose, 2 teeth, white whiskers to +-70, yellow eyes + stern brows;
#   moss patches + 3 sprouts on shoulders/back; thick tail lying on the ground y 96..162 bending to its LEFT (+x); cream claws.
COL = dict(brown="#8A5A44", brown_l="#A6705A", brown_d="#6E4434", edge="#E8C8B0", cream="#F0D6BC", cream2="#DFC0A2", lime="#A8D83A",
           lime_l="#C2EA5A", lime_d="#7DB02A", nose="#1E1410", whisk="#F2E2CC", claw="#F4ECDD", yel="#FFD21E", dark="#3A2418", tooth="#FFFFFF")
FUR = ("brown", "brown_l", "brown_d", "cream", "cream2")
brown = pk.mix("brown", "brown_l", "brown_d"); lime = pk.mix("lime", "lime_l", "lime_d")
BT = ((-104, 30, 142, 44), (-86, 16, 138, 58), (-52, 14, 126, 66), (-12, 14, 116, 64), (28, 14, 102, 58), (66, 16, 84, 48), (94, 22, 66, 34))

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
    rnd = random.Random(5)                                                       # moss on shoulders + back, dripping down
    for y, a, r in ((-70, 30, 16), (-70, 150, 16), (-50, 90, 15), (-34, 40, 14), (-34, 140, 14), (-10, 90, 14), (14, 60, 13), (14, 120, 13), (40, 90, 12), (-60, 10, 12), (-60, 170, 12)):
        p, n = pk.ysurf(BT, y, a, 1, 0.74)
        pk.pillow(q, p, (r, 5, r * 0.8), lambda j: lime(0, j, j in (4, 5)), (n[0], 0.1, n[2] + 0.2), (0, 1, 0) if abs(n[0]) < 0.5 else (0, 0, 1), 0.36)
        for k in range(2):
            p2, _ = pk.ysurf(BT, y + rnd.uniform(-8, 8), a + (30 if a < 90 else -30 if a > 90 else rnd.choice((-30, 30))), 0.5, 0.74)
            if a != 90: pk.pillow(q, p2, (5, 2.5, 9), M["lime_d" if k else "lime"], (n[0], 0, 0.1), (0, 0, 1), 0.36)
    for y, a in ((-40, 80), (-4, 100), (26, 84)):
        p, n = pk.ysurf(BT, y, a, 0, 0.74); top = V(p) + V((0, 0, 16))
        pk.limb(q, [tuple(p) + (2.4, 2.4), tuple(top) + (2.2, 2.2)], lambda j: M["lime_d"], up=(1, 0, 0))
        for k in (-1, 1): pk.pillow(q, tuple(top + V((k * 6, 0, 2))), (6, 4, 3), M["lime" if k > 0 else "lime_l"], (0, 0, 1), (0, 1, 0), 0.34)

def _tail():
    q, d = part("Tail", (0, 92, 40), "Body")
    pk.limb(q, [(0, 84, 42, 28, 18), (14, 110, 34, 24, 15), (40, 132, 32, 19, 13), (68, 148, 36, 15, 11), (92, 156, 48, 10, 8), (104, 158, 62, 5, 5)], lambda j: brown(j % 3, j, j in (2, 3)), up=(0, 0, 1))

EYE_X, EYE_Z = 28, 184
HT = ((146, -128, -50, 40), (158, -136, -40, 50), (174, -138, -36, 54), (190, -132, -38, 52), (204, -116, -46, 42), (214, -96, -58, 26))
def _head():
    q, d = part("Head", (0, -96, 170), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 172 and sn < -0.35: return M["cream" if (i + j) % 3 else "cream2"]
        return brown(i, j, z > 196)
    pk.zbody(q, HT, mat, ex=0.6, seed=8, top="brown")
    pk.pillow(q, (0, -140, 164), (26, 10, 13), lambda j: M["cream" if j % 2 else "cream2"], ch=0.38)                    # muzzle
    pk.pillow(q, (0, -150, 172), (9, 4, 6), M["nose"], ch=0.45)
    pk.line(d, [(-16, -149, 156), (-8, -151, 155), (0, -151.5, 155), (8, -151, 155), (16, -149, 156)], 2.0, 1.4, key="dark")
    for s in (1, -1):
        pk.pillow(q, (s * 4, -150, 151), (3, 1.5, 4), M["tooth"], ch=0.4)
        for k, dz in enumerate((-4, 3)):                                          # whiskers
            pk.bp.bar(q, p3(s * 22, -144, 162 + dz), p3(s * (70 - k * 6), -138, 160 + dz * 2), V((0, -1, 0)), 0.02, 0.02, M["whisk"])
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.6) for dx in (-10, 10) for dz in (-8, 8))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 11, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4.5, 0.8, 6.5), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 8, -0.045), E(s * 10, 13, -0.045), V((s * 0.35, -1, 0.3)), 0.07, 0.07, M["dark"])          # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -62, 202), "Head")
        pk.pillow(e, (s * 44, -64, 202), (9, 6, 8), lambda j: M["brown_d"], (s * 0.5, -1, 0.2), ch=0.4)
    pk.pillow(q, (0, -96, 216), (20, 18, 5), lambda j: lime(0, j, True), (0, 0, 1), (0, 1, 0), 0.4)                        # moss tuft on the head
    pk.pillow(q, (10, -100, 220), (10, 8, 4), M["lime_l"], (0, 0, 1), (0, 1, 0), 0.4)

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Nebelotter", "sumpf", 3, COL, FUR, STEPS, HERE)
