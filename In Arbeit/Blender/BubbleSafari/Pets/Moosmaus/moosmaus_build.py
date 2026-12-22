"""Moosmaus - Bubble-Safari-Pet (Pilzwald), Blockfiguren-Bauweise, nach ansichten-pilzwald.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python moosmaus_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): chibi mouse on 4 short legs, faces -Y. Big head z 70..200 (face y -112), stern brows, cream muzzle + belly,
#   two huge round ears (x +-70, z 165, r 30) pink inside; moss + 2 toadstools on the head, moss + 3 toadstools on the back;
#   striped tail on its LEFT side (+x) curling up behind, toadstool on the tip (x 72, z 115..150); peach paws with toes.
COL = dict(fur="#A87050", fur_l="#C08A64", fur_d="#7E5238", moss="#8CA428", moss_l="#B0C040", moss_d="#62801A", edge="#E8D4C0", cream="#F6E0CC", cream2="#ECD0B6", pink="#F48C7C", pink2="#E07068", pink_l="#FFB4A0",
           paw="#F2C2A0", paw_l="#FFD8BC", nose="#4A2A22", dark="#3A2418", ring="#E98A40", ring_m="#8A5A36", ring_d="#4A3020",
           red="#E8452A", red_d="#B8241E", dot="#FFF6EE", stem="#F4E6D2", stem_l="#E2CDB0", iris="#5A3A22")
FUR = ("fur", "fur_l", "fur_d", "cream", "cream2")
fur = pk.mix("fur", "fur_l", "fur_d")
BT = ((-74, 22, 78, 36), (-56, 14, 96, 52), (-20, 12, 106, 60), (20, 14, 104, 58), (50, 20, 94, 50), (66, 34, 76, 30))


def _body():
    q, d = part("Body", (0, -4, 60))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i < 3 and sn < -0.1 and abs(c) < 0.75: return M["cream" if (i + j) % 3 else "cream2"]
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, front="cream", back="fur")
    for s in (1, -1):
        for y, x, zl in ((-56, 40, 40), (40, 46, 46)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, zl), "Body")
            if y > 0: pk.pillow(L, (s * 50, 34, 46), (14, 24, 24), lambda j: fur(1, j), (0, 1, 0))        # haunch
            pk.limb(L, [(s * x, y, zl, 13, 14), (s * x, y - 2, 14, 12, 13)], lambda j: fur(2, j))
            pk.pillow(L, (s * x, y - 6, 7), (15, 15, 7.5), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * x, y - 21.6, 1, 10, (-5, 0, 5))
    rnd = random.Random(2); pts = []                                            # blocky moss cushions on the back
    for y in range(-50, 66, 8):
        for a in range(6, 180, 11):
            aa = a + rnd.uniform(-6, 6) + (7 if (y // 10) % 2 else 0); pts.append(pk.ysurf(BT, y + rnd.uniform(-3, 3), aa, -2))
    pk.moss(q, pts, 3, (5.5, 8.5))
    for i, (y, a, h, r) in enumerate(((-6, 70, 16, 19), (30, 118, 13, 17), (-34, 135, 11, 15), (44, 52, 11, 14))):
        p, n = pk.ysurf(BT, y, a, 4); pk.toadstool(q, p, (n[0] * 0.5, 0, 1), h, r, i)

def _tail():
    q, d = part("Tail", (12, 60, 40), "Body")
    C = [(12, 60, 40), (36, 74, 42), (60, 86, 54), (76, 92, 74), (82, 94, 96), (82, 92, 116), (80, 88, 136)]
    for i in range(len(C) - 1):
        w0, w1 = 12 - i * 0.8, 12 - (i + 1) * 0.8
        pk.limb(q, [C[i] + (w0, w0), C[i + 1] + (w1, w1)], lambda j, i=i: M[("ring", "ring_m", "ring_d")[i % 3]], up=(0, 0, 1))
    pk.toadstool(q, C[-1], (0.05, -0.2, 1), 14, 19, 7)

EYE_X, EYE_Z = 28, 124
HT = ((70, -96, -34, 30), (84, -106, -26, 46), (100, -110, -20, 56), (118, -110, -18, 62), (138, -108, -16, 64), (158, -100, -18, 60), (176, -88, -24, 50), (190, -74, -32, 36), (198, -60, -42, 20))
def _head():
    q, d = part("Head", (0, -60, 90), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 112 and sn < -0.3: return M["cream" if (i + j) % 3 else "cream2"]
        if z < 132 and sn < -0.55 and abs(c) > 0.35: return M["cream"]
        return fur(i, j, z > 160)
    pk.zbody(q, HT, mat, ex=0.62, seed=6, top="fur")
    pk.pillow(q, (0, -116, 92), (17, 14, 12), lambda j: M["cream" if j % 2 else "cream2"], ch=0.38)     # muzzle
    pk.pillow(q, (0, -130, 98), (6.5, 3.5, 4.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -130.6, 93), (0, -130, 88), (s * 5, -129, 85), (s * 10, -126, 87), (s * 13, -123, 90)], 1.8, 1.4)
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-11, 11) for dz in (-13, 13))
        E = pk.eye(q, (s * EYE_X, y0 - 0.5, EYE_Z), (s * 0.3, -1, 0.05), 12, 14, ("rim", "eye", "iris", "shine"))
        pk.bp.bar(q, E(-s * 14, 15, -0.03), E(s * 14, 23, -0.03), V((s * 0.3, -1, 0.1)), 0.07, 0.06, M["dark"])   # stern brow: low at the nose
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 62, -42, 184), "Head")
        pk.ohr(e, (s * 56, -44, 158), (s * 80, -40, 224), (s * 0.45, -0.88, 0.1), 66, 12, ("fur", "fur_l"), ("pink2", "pink", "pink_l"), rows=11,
               shape=((0.0, 0.55), (0.18, 0.88), (0.45, 1.0), (0.75, 0.9), (0.92, 0.65), (1.0, 0.4)), seed=7 + s)     # big round stepped ear
    pts = []                                                                     # moss cushion on the head
    for z in (168, 180, 192):
        for a in range(0, 360, 20):
            p, n = pk.zsurf(HT, z, a + (10 if z == 180 else 0), -2, 0.62)
            if n[1] < -0.6 and z < 186: continue
            pts.append((p, (n[0] * 0.6, n[1] * 0.6, 1)))
    pts += [((x, y, 198), (0, 0, 1)) for x, y in ((-12, -60), (12, -58), (-20, -44), (20, -42), (0, -46), (-8, -30), (10, -30))]
    pk.moss(q, pts, 9, (6, 9))
    pk.toadstool(q, (0, -62, 196), (0, -0.25, 1), 18, 17, 2)
    pk.toadstool(q, (24, -38, 192), (0.3, 0.1, 1), 8, 10, 5)

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Moosmaus", "pilzwald", 0, COL, FUR, STEPS, HERE, passform=True, side_az=70,
        shots=[((48, -50, 178), 20, 5, 150), ((80, 88, 105), 90, 5, 150)])     # A: Ohr + Kopfmoos, B: Ringelschwanz mit Fliegenpilz
