"""Loewenzahnfuchs - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise, nach ansichten-wiese.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python loewenzahnfuchs_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): stands on 4 legs, faces -Y. legs z 0..56 (dark socks), body y -84..62 z 50..110 x +-42, white bib;
#   head z 112..206, face y -108, nose tip y -124 z 134, white cheeks to x +-64, yellow forehead, amber eyes x +-26 z 160;
#   pointed ears with pink inside and dark tips up to z 236; ivy over the head; neck wreath with turquoise gem pendant;
#   big bushy tail y 15..120 z 40..215 curling up, white tip, leaves + 6 flowers on it; flowers on the flank.
COL = dict(orange="#F38A1E", orange_l="#FFA640", orange_d="#D9701A", edge="#FFE2B8", white="#FFF6EC", white2="#F2E2D2", yellow="#FFC24A",
           sock="#6B3A1E", sock_l="#874C28", dtip="#5A321C", pink="#F6A3B5", pink2="#E98AA0", nose="#3A1A0E", dark="#5A321C",
           iris="#C07428", gem="#3FC6D8", gem2="#2A9FB8", gem_l="#9BE9F2")
FUR = ("orange", "orange_l", "orange_d", "white", "white2")
fur = pk.mix("orange", "orange_l", "orange_d")
BT = ((-86, 60, 98, 24), (-72, 50, 110, 36), (-48, 50, 110, 41), (-12, 54, 106, 40), (24, 54, 104, 38), (50, 56, 102, 36), (64, 62, 96, 24))

def _body():
    q, d = part("Body", (0, -10, 80))
    def mat(i, j):
        a = pk.ang(j, 18); s = math.sin(math.radians(a))
        if (i < 2 and s < 0.2) or (i < 4 and s < -0.6): return M["white" if (i + j) % 3 else "white2"]      # white bib + chest
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, front="white", back="orange")
    pk.limb(q, [(0, -64, 98, 22, 22), (0, -70, 116, 22, 22), (0, -72, 128, 20, 20)], lambda j: M["orange" if j in (2, 3, 4, 5) else "white"])     # neck
    for s in (1, -1):
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 24, -58, 66), "Body")
        pk.limb(L, [(s * 24, -58, 70, 11, 12), (s * 24, -58, 36, 10, 11)], lambda j: M["orange"])
        pk.limb(L, [(s * 24, -58, 38, 10.5, 11.5), (s * 24, -59, 12, 10, 11)], lambda j: M["sock" if j % 3 else "sock_l"])
        pk.pillow(L, (s * 24, -62, 6), (11.5, 14, 6.5), lambda j: M["sock_l" if j in (4, 5) else "sock"], ch=0.3); pk.toes(ld, s * 24, -76.6, 1, 9, (-4, 4))
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 28, 42, 70), "Body")
        pk.pillow(L, (s * 30, 40, 74), (15, 26, 26), lambda j: fur(1, j), (0, 1, 0))                                     # haunch
        pk.limb(L, [(s * 28, 46, 56, 11, 12), (s * 28, 54, 32, 10, 11)], lambda j: M["orange"])
        pk.limb(L, [(s * 28, 54, 34, 10.5, 11.5), (s * 28, 52, 12, 10, 11)], lambda j: M["sock" if j % 3 else "sock_l"])
        pk.pillow(L, (s * 28, 48, 6), (11.5, 14, 6.5), lambda j: M["sock_l" if j in (4, 5) else "sock"], ch=0.3); pk.toes(ld, s * 28, 33.4, 1, 9, (-4, 4))
        pk.flower(q, (s * 43, 10, 92), (s, -0.1, 0.3), 9, "petal", 0.4); pk.flower(q, (s * 44, -30, 98), (s, -0.2, 0.3), 10, "pink", 1.0)
        pk.tuft(q, [((s * 40, y, 104 - abs(y) * 0.05), (0, 1, 0), (s, 0, 0.6)) for y in (-40, -22, -4, 14, 30)], 7 + s, 10, 14)

TT = ((54, 40, 92, 20), (68, 24, 106, 34), (88, 18, 116, 42), (114, 16, 118, 46), (140, 14, 116, 46), (164, 16, 106, 42), (180, 26, 114, 36), (194, 40, 112, 28), (206, 58, 100, 16))
def _tail():
    q, d = part("Tail", (0, 60, 70), "Body")
    pk.limb(q, [(0, 52, 78, 16, 16), (0, 64, 72, 20, 20)], lambda j: M["orange"])                               # root
    def mat(i, j):
        z = TT[i][0]
        if z >= 176 or (z >= 164 and 4 < j < 16): return M["white" if (i + j) % 3 else "white2"]
        return fur(i, j, 3 < j < 9)
    pk.zbody(q, TT, mat, n=20, ex=0.66, seed=5, top="white", bottom="orange")
    rnd = random.Random(3); pts = []
    for z in range(70, 200, 18):
        for a in range(0, 360, 40):
            aa = a + rnd.uniform(-14, 14) + (20 if (z // 18) % 2 else 0); p, n = pk.zsurf(TT, z, aa, -2, 0.66)
            pts.append((p, (n[0], n[1], 0.25)))
    pk.puffs(q, [(p, n) for p, n in pts if p[2] < 168], (7, 10), ("orange", "orange_l", "orange_d"), 4, 0.6)
    pk.puffs(q, [(p, n) for p, n in pts if p[2] >= 176], (7, 10), ("white", "white2"), 5, 0.6)
    for i, (z, a, r, kind) in enumerate(((156, 340, 11, "petal"), (118, 20, 13, "pink"), (84, 330, 10, "pink"), (132, 200, 10, "petal"), (150, 160, 12, "pink"), (96, 215, 10, "petal"), (168, 90, 11, "pink"))):
        p, n = pk.zsurf(TT, z, a, 3, 0.66); pk.flower(q, p, (n[0], n[1], 0.2), r, kind, i)
    tp = []
    for z, a0 in ((80, 0), (104, 25), (128, 5), (150, 30), (170, 10)):
        for a in (a0, a0 + 180, a0 + 90):
            p, n = pk.zsurf(TT, z, a, 1, 0.66); tp.append((p, (-n[1] * 0.3, n[0] * 0.3, 1), n))
    pk.tuft(q, tp, 6, 11, 15)

EYE_X, EYE_Z = 26, 160
HT = ((112, -94, -30, 30), (124, -104, -16, 44), (138, -108, -8, 52), (152, -108, -6, 55), (166, -102, -8, 53), (180, -94, -14, 47), (194, -82, -22, 37), (204, -70, -32, 24))
def _head():
    q, d = part("Head", (0, -60, 120), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 148 and sn < -0.2: return M["white" if (i + j) % 3 else "white2"]
        if z >= 166 and sn < -0.75 and abs(c) < 0.3: return M["yellow"]
        return fur(i, j, z > 180)
    pk.zbody(q, HT, mat, ex=0.62, seed=8, top="orange")
    pk.pillow(q, (0, -112, 132), (17, 12, 11), lambda j: M["white"], ch=0.36)                                   # snout
    pk.pillow(q, (0, -124, 136), (6.5, 3.5, 4.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -124.6, 128), (0, -124, 124), (s * 5, -123, 121), (s * 10, -121, 122), (s * 14, -119, 125)], 1.8, 1.4)
        pk.pillow(q, (s * 50, -84, 136), (11, 9, 9), lambda j: M["white" if j % 2 else "white2"], (s * 0.6, -0.8, -0.2), ch=0.38)   # cheek fluff
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-11, 11) for dz in (-13, 13))
        E = pk.eye(q, (s * EYE_X, y0 - 0.5, EYE_Z), (s * 0.3, -1, 0.05), 11, 13, ("rim", "eye", "iris", "shine"))
        pk.brow(q, E, 13, "dark", 9, 2.5, 3)
    pts = []                                                                   # ivy over the head
    for a in range(150, 395, 15):
        t = math.radians(a); p = (math.cos(t) * 48, -50 + math.sin(t) * 38, 192); p2 = (math.cos(t + 0.1) * 48, -50 + math.sin(t + 0.1) * 38, 192)
        pts.append((p, tuple((V(p2) - V(p)).normalized()), (math.cos(t), math.sin(t), 0.7)))
    pk.tuft(q, pts, 9, 11, 15)

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 30, -52, 196), "Head")
        A, B = p3(s * 30, -52, 190), p3(s * 50, -46, 238); n = V((s * 0.35, -1, 0.1)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.2, 0.07
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.0, 1.0), (0.3, 0.9), (0.6, 0.62))], lambda j: M["orange_l" if j in (3, 4) else "orange"])
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.6, 0.62), (0.82, 0.36), (1.0, 0.06))], lambda j: M["dtip" if j % 2 else "dark"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.1, 0.66), (0.35, 0.58), (0.62, 0.34), (0.75, 0.16))], lambda j: M["pink" if j in (3, 4) else "pink2"])

def _neck():
    q = pk.P["Body"]
    pk.wreath(q, (0, -68), 30, 26, 108, tilt=8, step=18, w=11, L=15, flowers=((215, "pink", 11), (325, "pink", 11), (0, "petal", 8), (180, "petal", 8)), seed=11)
    pk.bp.gem(q, p3(0, -96, 104), V((0, -0.35, -1)), 0.075, 0.2, [M["gem_l"], M["gem"], M["gem2"]], sides=4, turn=0.5, waist=0.4)

STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("ears", _ears), ("neck", _neck)]
pk.main("Loewenzahnfuchs", "wiese", 3, COL, FUR, STEPS, HERE)
