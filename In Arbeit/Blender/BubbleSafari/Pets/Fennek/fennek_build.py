"""Fennek - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python fennek_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): sand fennec on 4 legs, faces -Y. legs z 0..50 with dark brown paws, body y -84..62 z 38..108 +-40, cream bib;
#   head z 98..162 (nose y -126 z 102), cream cheeks, yellow eyes x +-22 z 128 + dark stern brows; two HUGE ears from z 150 to z 222
#   spreading to x +-84 (pink inside, dark tips); fluffy tail y 43..123 z 50..134 with cream tip; red X scars on its LEFT cheek + LEFT haunch.
COL = dict(sand="#E8B060", sand_l="#F2C67E", sand_d="#CC9446", edge="#FFE8C4", cream="#FBEBD2", cream2="#EED8B6", paw="#6B3A1E", paw_l="#874C28",
           pink="#E9A0A0", pink2="#D98888", scar="#C0392B", dark="#6B3A1E", dtip="#5A321C", nose="#2A1A0E", yel="#FFD21E")
FUR = ("sand", "sand_l", "sand_d", "cream", "cream2")
fur = pk.mix("sand", "sand_l", "sand_d")
BT = ((-84, 48, 100, 22), (-70, 36, 110, 34), (-44, 32, 112, 40), (-10, 34, 108, 39), (24, 36, 104, 37), (48, 40, 98, 32), (62, 50, 90, 22))

def xmark(d, c, n, r=6):
    n = V(n).normalized(); _, u, s = pk.frame(n); C = V(c)
    for k in (1, -1): pk.line(d, [tuple(C + (s * -r + u * (-r * k)) ), tuple(C + (s * r + u * (r * k)))], 2.4, 1.2, tuple(n), "scar")

def _body():
    q, d = part("Body", (0, -10, 70))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if (i < 2 and sn < 0.2) or (i < 4 and sn < -0.6): return M["cream" if (i + j) % 3 else "cream2"]
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, front="cream", back="sand")
    pk.limb(q, [(0, -66, 92, 20, 20), (0, -72, 108, 20, 20), (0, -74, 118, 18, 18)], lambda j: M["sand" if j in (2, 3, 4, 5) else "cream"])     # neck
    rnd = random.Random(3)
    for k in range(7):                                                            # bib fluff
        pk.pillow(q, (rnd.uniform(-20, 20), -84 - rnd.uniform(0, 4), 70 + k * 6), (8, 5, 7), M["cream" if k % 2 else "cream2"], (rnd.uniform(-0.3, 0.3), -1, -0.2), ch=0.38)
    for s in (1, -1):
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 26, -58, 60), "Body")
        pk.limb(L, [(s * 26, -58, 66, 11, 12), (s * 28, -58, 30, 10, 11)], lambda j: fur(2, j))
        pk.limb(L, [(s * 28, -58, 32, 10.5, 11.5), (s * 30, -59, 12, 10, 11)], lambda j: M["paw" if j % 3 else "paw_l"])
        pk.pillow(L, (s * 30, -63, 6), (12, 14, 6.5), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * 30, -77.6, 1, 9, (-4, 4))
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 30, 40, 66), "Body")
        pk.pillow(L, (s * 32, 38, 70), (15, 26, 26), lambda j: fur(1, j), (0, 1, 0))                                       # haunch
        pk.limb(L, [(s * 30, 44, 54, 11, 12), (s * 32, 52, 30, 10, 11)], lambda j: fur(2, j))
        pk.limb(L, [(s * 32, 52, 32, 10.5, 11.5), (s * 32, 50, 12, 10, 11)], lambda j: M["paw" if j % 3 else "paw_l"])
        pk.pillow(L, (s * 32, 46, 6), (12, 14, 6.5), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * 32, 31.4, 1, 9, (-4, 4))
        if s > 0: xmark(ld, (47.4, 38, 72), (1, 0, 0), 6)                                                                  # scar on its LEFT haunch
    for k in range(5):                                                            # shoulder fluff
        for s in (1, -1):
            p, n = pk.ysurf(BT, -50 + k * 8, 30 if s > 0 else 150, 0, 0.72)
            pk.pillow(q, p, (6, 4, 6), M["sand_l" if k % 2 else "sand"], (n[0], -0.3, n[2]), (0, 0, 1), 0.38)

TT = ((56, 50, 98, 16), (70, 46, 114, 24), (88, 48, 122, 29), (106, 58, 122, 28), (120, 72, 116, 21), (132, 86, 108, 12), (140, 96, 104, 4))
def _tail():
    q, d = part("Tail", (0, 60, 70), "Body")
    pk.limb(q, [(0, 56, 82, 12, 12), (0, 62, 70, 15, 15)], lambda j: M["sand"])
    pk.zbody(q, TT, lambda i, j: M["cream" if (i + j) % 3 else "cream2"] if TT[i][0] >= 100 else fur(i, j, 3 < j < 9), n=18, ex=0.66, seed=5, top="cream", bottom="sand")
    rnd = random.Random(4)
    for z in range(66, 132, 14):
        for a in range(0, 360, 60):
            p, n = pk.zsurf(TT, z, a + rnd.uniform(-15, 15) + (30 if (z // 14) % 2 else 0), -1, 0.66)
            pk.pillow(q, p, (6, 4, 7), M[(("cream", "cream2") if z >= 100 else ("sand", "sand_l", "sand_d"))[rnd.randrange(2)]], (n[0], n[1], 0.3), (0, 0, 1), 0.38)

EYE_X, EYE_Z = 22, 128
HT = ((98, -108, -42, 30), (110, -114, -36, 42), (124, -112, -32, 46), (138, -104, -32, 44), (150, -92, -38, 36), (160, -78, -46, 24))
def _head():
    q, d = part("Head", (0, -70, 120), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 122 and sn < -0.25: return M["cream" if (i + j) % 3 else "cream2"]
        return fur(i, j, z > 140)
    pk.zbody(q, HT, mat, ex=0.6, seed=8, top="sand")
    pk.pillow(q, (0, -118, 104), (12, 10, 8), lambda j: M["cream" if j % 2 else "cream2"], ch=0.38)                    # snout
    pk.pillow(q, (0, -128, 107), (5, 3, 3.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -128.6, 101), (0, -128, 98), (s * 4, -127, 96), (s * 8, -125, 97)], 1.6, 1.2)
        pk.pillow(q, (s * 42, -96, 110), (9, 8, 8), lambda j: M["cream" if j % 2 else "cream2"], (s * 0.6, -0.8, -0.2), ch=0.38)  # cheek fluff
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.6) for dx in (-9, 9) for dz in (-8, 8))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 10, 8.5, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 10, 13, -0.045), V((s * 0.35, -1, 0.3)), 0.07, 0.07, M["dark"])          # stern brow
    p = (34, pk.zfront(HT, 34, 112, 0.6) - 0.8, 112); xmark(d, p, (0.5, -1, 0), 5)                                     # scar on its LEFT cheek

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 26, -54, 148), "Head")
        A, B = p3(s * 26, -52, 144), p3(s * 74, -4, 220); n = V((s * 0.7, -0.75, 0.25)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.3, 0.08
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.0, 0.8), (0.2, 1.0), (0.5, 0.86), (0.72, 0.56))], lambda j: M["sand_l" if j in (3, 4) else "sand"])
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.72, 0.56), (0.88, 0.3), (1.0, 0.05))], lambda j: M["dtip" if j % 2 else "dark"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.1, 0.62), (0.3, 0.78), (0.55, 0.6), (0.78, 0.26))], lambda j: M["pink" if j in (3, 4) else "pink2"])

STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("ears", _ears)]
pk.main("Fennek", "wueste", 0, COL, FUR, STEPS, HERE)
