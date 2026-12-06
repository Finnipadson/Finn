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
BT = ((-86, 54, 98, 24), (-72, 40, 110, 36), (-48, 38, 110, 42), (-12, 40, 106, 41), (24, 40, 104, 39), (50, 44, 102, 37), (64, 54, 96, 24))

def _body():
    q, d = part("Body", (0, -10, 80))
    def mat(i, j):
        a = pk.ang(j, 18); s = math.sin(math.radians(a))
        if (i < 2 and s < 0.2) or (i < 4 and s < -0.6): return M["white" if (i + j) % 3 else "white2"]      # white bib + chest
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, front="white", back="orange")
    pk.limb(q, [(0, -64, 98, 22, 22), (0, -70, 116, 22, 22), (0, -72, 128, 20, 20)], lambda j: M["orange" if j in (2, 3, 4, 5) else "white"])     # neck
    for s in (1, -1):
        f, b = -58 - s * 9, 42 + s * 9                                           # walking stance: near legs forward / back
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 24, f, 66), "Body")
        pk.limb(L, [(s * 24, -58, 74, 14, 15), (s * 24, f, 40, 12.5, 13.5)], lambda j: M["orange"])
        pk.limb(L, [(s * 24, f, 42, 12.5, 13.5), (s * 24, f - 1, 12, 12, 13)], lambda j: M["sock" if j % 3 else "sock_l"])
        pk.pillow(L, (s * 24, f - 5, 6), (13, 15, 6.5), lambda j: M["sock_l" if j in (4, 5) else "sock"], ch=0.3); pk.toes(ld, s * 24, f - 20.6, 1, 9, (-5, 0, 5))
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 28, b, 70), "Body")
        pk.pillow(L, (s * 30, 40, 76), (16, 26, 26), lambda j: fur(1, j), (0, 1, 0))                                     # haunch
        pk.limb(L, [(s * 29, 44, 60, 14, 15), (s * 28, b + 10, 34, 12.5, 13.5)], lambda j: M["orange"])
        pk.limb(L, [(s * 28, b + 10, 36, 12.5, 13.5), (s * 28, b + 6, 12, 12, 13)], lambda j: M["sock" if j % 3 else "sock_l"])
        pk.pillow(L, (s * 28, b + 2, 6), (13, 15, 6.5), lambda j: M["sock_l" if j in (4, 5) else "sock"], ch=0.3); pk.toes(ld, s * 28, b - 13.6, 1, 9, (-5, 0, 5))
        pk.flower(q, (s * 43, 10, 92), (s, -0.1, 0.3), 9, "petal", 0.4); pk.flower(q, (s * 44, -30, 98), (s, -0.2, 0.3), 10, "pink", 1.0)
        pk.tuft(q, [((s * 40, y, 104 - abs(y) * 0.05), (0, 1, 0), (s, 0, 0.6)) for y in (-40, -22, -4, 14, 30)], 7 + s, 10, 14)

TC = ((0, 50, 86, 16, 16), (0, 58, 100, 30, 32), (0, 60, 122, 40, 48), (0, 60, 148, 40, 48), (0, 62, 172, 34, 40), (0, 56, 194, 27, 30),
      (0, 42, 208, 18, 17), (0, 28, 212, 10, 9))
def _tail():
    """Big bushy comma tail: fat bulge low, curling up and forward, white tip; vine with leaves + 7 flowers wound round it."""
    q, d = part("Tail", (0, 56, 90), "Body")
    def mat(i, j):
        k = i / 2; a = pk.ang(j, 18)
        if k >= 4.6 or (k >= 4.0 and 60 < a < 300): return M["white" if (i + j) % 3 else "white2"]
        return fur(i, j, 30 < a < 150)
    pk.tube(q, TC, mat, n=18, ex=0.72, seed=5, cap0="orange", cap1="white")
    vine = []                                                                   # vine wound round the tail
    for i in range(16):
        k = 0.6 + i * 0.24; a = 200 + i * 38; p, n = pk.tube_surf(TC, k, a, 1, 0.72); p2, _ = pk.tube_surf(TC, k + 0.1, a + 16, 1, 0.72)
        vine.append((p, tuple((V(p2) - V(p)).normalized()), n))
    pk.tuft(q, vine, 6, 10, 14)
    for i, (k, a, r, kind) in enumerate(((1.4, 0, 11, "fpink"), (2.0, 80, 10, "petal"), (2.6, 330, 12, "fpink"), (3.2, 200, 11, "fpink"),
                                          (3.0, 120, 10, "petal"), (1.8, 160, 11, "fpink"), (3.8, 20, 10, "fpink"))):
        p, n = pk.tube_surf(TC, k, a, 3, 0.72); pk.flower(q, p, n, r, kind, i)

EYE_X, EYE_Z = 26, 156
HT = ((104, -90, -30, 32), (118, -102, -20, 48), (132, -106, -12, 56), (148, -106, -10, 60), (164, -104, -12, 60), (178, -98, -16, 58), (190, -88, -22, 52), (200, -76, -28, 42))
def _head():
    q, d = part("Head", (0, -60, 120), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 148 and sn < -0.2: return M["white" if (i + j) % 3 else "white2"]
        if z >= 166 and sn < -0.75 and abs(c) < 0.3: return M["yellow"]
        return fur(i, j, z > 180)
    pk.zbody(q, HT, mat, ex=0.7, seed=8, top="orange")
    pk.pillow(q, (0, -112, 128), (15, 14, 11), lambda j: M["white" if j % 3 else "white2"], ch=0.36)
    pk.pillow(q, (0, -106, 140), (11, 9, 5), M["orange"], ch=0.36)                                       # muzzle bridge                                   # snout
    pk.pillow(q, (0, -126, 133), (6.5, 3.5, 4.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -126.6, 128), (0, -126, 124), (s * 5, -125, 121), (s * 10, -123, 122), (s * 14, -120, 125)], 1.8, 1.4, key="nose")
        fp = [((s * (48 + k * 2), -74 + k * 6, 146 - k * 8), (s, -0.3, -0.1), (s * 0.5, 0.1, -1)) for k in range(4)]
        pk.fur(q, fp, ("white", "white2"), L=(18, 22), w=(12, 14), seed=4 + s, th=5.0)                       # white cheek tufts
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-11, 11) for dz in (-13, 13))
        E = pk.eye(q, (s * EYE_X, y0 - 0.5, EYE_Z), (s * 0.3, -1, 0.05), 10, 12, ("rim", "eye", "iris", "shine"))
        pk.brow(q, E, 13, "dark", 9, 2.5, 3)
    zf = lambda a: 172 + 14 * max(0.0, -math.sin(math.radians(a))) + 16 * max(0.0, math.sin(math.radians(a)))       # ivy band (front over the forehead)
    pk.garland(q, HT, zf, step=20, e=0, ex=0.7, w=8, L=11, seed=9, out=0.8)

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 34, -56, 190), "Head")
        A, B = p3(s * 38, -54, 188), p3(s * 48, -50, 234); n = V((s * 0.5, -0.86, 0.1)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.28, 0.15
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.0, 1.0), (0.3, 0.9), (0.5, 0.72))], lambda j: M["orange_l" if j in (3, 4) else "orange"])
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.5, 0.72), (0.8, 0.4), (1.0, 0.08))], lambda j: M["dtip" if j % 2 else "dark"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.1, 0.66), (0.35, 0.58), (0.62, 0.34), (0.75, 0.16))], lambda j: M["pink" if j in (3, 4) else "pink2"])

def _neck():
    q = pk.P["Body"]
    pk.wreath(q, (0, -68), 30, 26, 108, tilt=8, step=18, w=11, L=15, flowers=((215, "pink", 11), (325, "pink", 11), (0, "petal", 8), (180, "petal", 8)), seed=11)
    pk.bp.gem(q, p3(0, -94, 98), V((0, -1, -0.2)).normalized(), 0.11, 0.16, [M["gem_l"], M["gem"], M["gem2"]], sides=6, turn=0.5, waist=0.6)   # hex gem facing front

STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("ears", _ears), ("neck", _neck)]
pk.main("Loewenzahnfuchs", "wiese", 3, COL, FUR, STEPS, HERE)
