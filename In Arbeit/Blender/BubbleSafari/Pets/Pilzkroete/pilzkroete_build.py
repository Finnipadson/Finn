"""Pilzkroete - Bubble-Safari-Pet (Pilzwald), Blockfiguren-Bauweise, nach ansichten-pilzwald.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python pilzkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): chunky toad, faces -Y, +-96 wide, z 0..165 (+ toadstool to 195), y -114..+106.
#   orange-brown body + legs with toes, cream belly/jaw at the front, big yellow eyes x +-40 z 128 under a red cap brow;
#   red toadstool cap with big white dots over back + head top, moss rim all round, 7 small toadstools (top, shoulders, flanks, back).
COL = dict(org="#E07A2E", org_l="#F2944A", org_d="#B85A22", edge="#FFD9B0", cream="#F6E3C8", cream2="#E9CFAE", red="#E0342A", red_d="#B8241E",
           red_l="#F0503E", dot="#FFF6EE", stem="#F4E6D2", stem_l="#E2CDB0", yel="#FFC81E", eye="#1C0A05", mouth="#5A2A14", moss="#7FAF3A", moss_l="#A2C952", moss_d="#58882A")
FUR = ("org", "org_l", "org_d", "cream", "cream2")
org = pk.mix("org", "org_l", "org_d"); red = pk.mix("red", "red_l", "red_d")
BT = ((-100, 66, 128, 52), (-88, 30, 140, 62), (-60, 10, 144, 72), (-10, 10, 144, 74), (44, 12, 138, 74), (80, 20, 116, 66), (100, 42, 88, 44))
CT = ((-88, 80, 148, 74), (-66, 62, 160, 92), (-24, 56, 168, 98), (30, 56, 166, 98), (74, 60, 152, 92), (100, 70, 128, 72), (112, 86, 106, 40))

def _body():
    q, d = part("Body", (0, 0, 70))
    def mat(i, j):
        a = pk.ang(j, 18); sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if i < 3 and sn < 0.1 and abs(c) < 0.72: return M["cream" if (i + j) % 3 else "cream2"]
        return org(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=0.74, front="cream", back="org")
    for s in (1, -1):
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 58, -60, 40), "Body")
        pk.limb(L, [(s * 60, -56, 56, 18, 18), (s * 62, -60, 16, 15, 16)], lambda j: org(2, j))
        pk.pillow(L, (s * 64, -68, 7), (19, 17, 7.5), lambda j: M["org_l" if j in (4, 5) else "org"], ch=0.3); pk.toes(ld, s * 64, -85.6, 1, 10, (-9, -3, 3, 9))
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 66, 50, 40), "Body")
        pk.pillow(L, (s * 66, 46, 40), (20, 40, 34), lambda j: org(1, j), (0, 1, 0))                                # haunch
        pk.pillow(L, (s * 70, 6, 7), (20, 18, 7.5), lambda j: M["org_l" if j in (4, 5) else "org"], ch=0.3); pk.toes(ld, s * 70, -12.6, 1, 10, (-9, -3, 3, 9))

DOME = ((80, -80, 104, 76), (98, -88, 108, 80), (118, -88, 100, 78), (138, -80, 84, 72), (154, -62, 62, 62), (166, -40, 40, 44), (174, -16, 16, 22))
def _cap():
    q, d = part("Cap", (0, 0, 130), "Body")
    def mat(i, j):
        return red(i, j, 5 < j < 15)
    pk.zbody(q, DOME, mat, n=22, ex=0.8, seed=6, top="red")
    rnd = random.Random(5)
    for z, step, off, r in ((122, 40, 0, 15), (146, 60, 30, 14), (163, 120, 0, 12)):
        for a in range(0, 360, step):
            if 235 < (a + off) % 360 < 305 and z < 140: continue                   # keep the brow free
            p, n = pk.zsurf(DOME, z, a + off + rnd.uniform(-8, 8), 0.5, 0.8); up = 0.4 if z < 130 else 1.0 if z < 150 else 2.0
            pk.pillow(q, p, (r, 4.5, r), M["dot"], (n[0], n[1], up), (0, 0, 1) if up < 1.5 else (0, 1, 0), 0.36, 0.95)
    pk.pillow(q, (0, -10, 179), (12, 2.5, 12), M["dot"], (0, 0, 1), (0, 1, 0), 0.36, 0.95)
    pts = []                                                                     # thick blocky moss rim round the dome
    for z in (82, 92, 102, 110):
        for a in range(0, 360, 9):
            aa = a + rnd.uniform(-4, 4) + (4.5 if z % 20 else 0)
            if 236 < aa % 360 < 304: continue                          # face
            p, n = pk.zsurf(DOME, z + rnd.uniform(-3, 3), aa, -2, 0.8); pts.append((p, (n[0], n[1], 0.25)))
    for z, a in ((120, 20), (110, 150), (134, 200), (126, 330), (146, 100), (100, 60), (100, 120), (116, 80), (128, 170)):
        for da in (-6, 0, 6):
            p, n = pk.zsurf(DOME, z, a + da, -2, 0.8); pts.append((p, (n[0], n[1], 0.8)))
    pk.moss(q, pts, 4, (6, 9.5))
    pk.toadstool(q, (0, -6, 176), (0, -0.1, 1), 16, 20, 0)
    for i, (z, a, h, r) in enumerate(((140, 228, 9, 15), (140, 312, 9, 15), (132, 40, 9, 14), (132, 140, 9, 14))):
        p, n = pk.zsurf(DOME, z, a, -2, 0.8); pk.toadstool(q, p, (n[0] * 0.6, n[1] * 0.6, 1), h, r, i + 1)
    for i, s in enumerate((1, -1)):
        pk.toadstool(q, (s * 66, -40, 104), (s, -0.3, 0.45), 16, 18, 9 + i)

EYE_X, EYE_Z = 40, 144
def _head():
    q, d = part("Head", (0, -90, 110), "Body")
    for s in (1, -1):
        pk.pillow(q, (s * 40, -88, 142), (24, 14, 22), lambda j: org(1, j, j in (4, 5)), (s * 0.25, -1, 0.2), ch=0.34)   # eye bulge
        E = pk.eye(q, (s * EYE_X, -102.5, EYE_Z), (s * 0.25, -1, 0.15), 15, 15, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.06)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (6, 0.8, 10), M["eye"], (s * 0.25, -1, 0.15), ch=0.4, taper=0.9)          # pupil
        pk.bp.chunk(q, E(-s * 22, 15, -0.05), E(s * 22, 26, -0.05), V((s * 0.25, -1, 0.6)).normalized(), 0.16, 0.12, 0.16, 0.12, M["red"], 0.3)   # thick red cap brow, low at the nose
        for k in (-8, 8): pk.pillow(q, tuple(E(k, 26 + k * s * 0.25, 0.02) * 100), (4, 1.5, 4), M["dot"], (s * 0.25, -1, 0.6), ch=0.4)
        pk.pillow(q, (s * 10, -112, 122), (3, 2, 2.5), M["mouth"], ch=0.45)                                             # nostrils
    pk.pillow(q, (0, -104, 112), (50, 10, 10), lambda j: org(0, j, j in (4, 5)), ch=0.34)                                 # upper lip
    pk.line(d, [(-46, -112, 102), (-25, -114.5, 100), (0, -115.5, 99), (25, -114.5, 100), (46, -112, 102)], 2.6, 1.8, key="mouth")
    pk.pillow(q, (0, -100, 90), (48, 10, 12), lambda j: M["cream" if j % 2 else "cream2"], ch=0.34)                     # jaw

STEPS = [("body", _body), ("cap", _cap), ("head", _head)]
pk.main("Pilzkroete", "pilzwald", 1, COL, FUR, STEPS, HERE)
