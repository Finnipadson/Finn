"""Seerosenfrosch - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python seerosenfrosch_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): chunky sitting frog, faces -Y. pear body z 0..150 (+-90 low, +-60 at the head), y -110..100; big haunches +-110;
#   cream belly + jaw, wide mouth line z 96, square yellow eyes with black pupils x +-44 z 118 on bulges; front legs + splayed toes;
#   lily pad disc r 78 at z 148..158 (centre y +8) with a notch + veins, pink lotus (2 petal rings, yellow centre) on top to z 190.
COL = dict(green="#6CA838", green_l="#9CC438", green_d="#3E6A22", edge="#C8F0A0", cream="#F2E4C4", cream2="#E4D4B2", pad="#7CBA3A",
           pad_d="#4E7A26", pad_l="#9CC438", lotus="#EC6AA0", lotus2="#F8A8C8", toe="#A8D448", toe2="#C0E45C", yel="#FFD21E", mouth="#2E5A1E", eye="#141008")
FUR = ("green", "green_l", "green_d", "cream", "cream2", "toe", "toe2")
green = pk.mix("green", "green_l", "green_d")
BT = ((4, -92, 96, 78), (22, -102, 98, 86), (48, -106, 88, 84), (74, -106, 70, 74), (96, -104, 52, 64), (116, -100, 42, 62), (134, -90, 36, 58), (148, -70, 30, 48), (156, -40, 20, 30))

def _body():
    q, d = part("Body", (0, 0, 70))
    def mat(i, j):
        a = pk.ang(j, 20); z = BT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 104 and sn < -0.45 and abs(c) < 0.62: return M["cream" if (i + j) % 3 else "cream2"]
        return green(i, j, z > 110 or 3 < j < 8)
    pk.zbody(q, BT, mat, n=20, ex=0.74, seed=3, bottom="green_d")
    for s in (1, -1):
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 78, 30, 50), "Body")
        pk.pillow(L, (s * 68, 34, 44), (26, 46, 40), lambda j: green(1, j, j in (4, 5)), (0, 1, 0.1))                   # haunch
        pk.pillow(L, (s * 74, 26, 72), (18, 26, 16), lambda j: green(0, j, True), (0, 1, 0.5))                            # knee
        pk.pillow(L, (s * 80, -14, 22), (22, 30, 18), lambda j: green(2, j), (0, 1, 0))
        pk.pillow(L, (s * 86, -40, 7), (18, 18, 7), lambda j: M["green_l" if j in (4, 5) else "green"], ch=0.3)
        for k, (dx, dy) in enumerate(((-14, -22), (-2, -26), (10, -24), (18, -16))):                               # long toes
            pk.pillow(ld, (s * (86 + dx * 1.3), -46 + dy * 1.2, 5), (6.5, 15, 5), M["toe" if k % 2 else "toe2"], (s * dx * 0.03, -1, 0), ch=0.35)
            pk.pillow(ld, (s * (86 + dx * 1.55), -60 + dy * 1.4, 6), (8, 5, 6.5), M["toe2"], (s * dx * 0.03, -1, 0), ch=0.35)          # thick toe tip
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 56, -80, 60), "Body")
        pk.limb(L, [(s * 58, -78, 70, 15, 15), (s * 62, -86, 16, 13, 13)], lambda j: green(2, j))
        pk.pillow(L, (s * 64, -92, 6), (16, 14, 6), lambda j: M["green_l" if j in (4, 5) else "green"], ch=0.3)
        for k, dx in enumerate((-10, 2, 13)):
            pk.pillow(ld, (s * (64 + dx * 1.3), -116, 5), (6.5, 14, 5), M["toe" if k % 2 else "toe2"], (s * dx * 0.03, -1, 0), ch=0.35)
            pk.pillow(ld, (s * (64 + dx * 1.5), -130, 6), (8, 5, 6.5), M["toe2"], (s * dx * 0.03, -1, 0), ch=0.35)                    # thick toe tip
    rnd = random.Random(6)                                                       # darker skin spots
    for _ in range(14):
        z = rnd.uniform(30, 140); a = rnd.uniform(-20, 200); p, n = pk.zsurf(BT, z, a, 0.5, 0.74)
        if n[1] < -0.5: continue
        r = rnd.uniform(6, 10); pk.pillow(q, p, (r, 1.5, r * 0.8), M["green_d"], n, (0, 0, 1), 0.4, 0.95)

def _face():
    q, d = part("Face", (0, -100, 110), "Body")
    for s in (1, -1):
        pk.pillow(q, (s * 44, -90, 118), (22, 16, 18), lambda j: green(1, j, j in (4, 5)), (s * 0.2, -1, 0.1), ch=0.34)    # eye bulge
        pk.pillow(q, (s * 46, -105.5, 118), (15, 2, 12), M["yel"], (s * 0.2, -1, 0.1), ch=0.3, taper=0.95)
        pk.pillow(q, (s * 49, -107.4, 116), (8, 1.2, 10), M["eye"], (s * 0.2, -1, 0.1), ch=0.3, taper=0.95)
        pk.pillow(q, (s * 44, -108.4, 122), (3, 0.8, 3), M["shine"], (s * 0.2, -1, 0.1), ch=0.3, taper=0.95)
        pk.pillow(q, (s * 44, -92, 134), (22, 12, 6), lambda j: M["green_d"], (s * 0.2, -1, 0.1), ch=0.34)            # lid
        pk.pillow(q, (s * 9, -110, 110), (3, 2, 2.5), M["mouth"], ch=0.45)                                            # nostrils
    pk.pillow(q, (0, -104, 102), (60, 8, 7), lambda j: green(0, j, j in (4, 5)), ch=0.34)                            # upper lip
    pk.line(d, [(x, min(pk.zfront(BT, x, 94, 0.74), -104 if abs(x) < 50 else 0) - 8.6 if abs(x) < 50 else pk.zfront(BT, x, 94, 0.74) - 0.6, 94) for x in (-58, -44, -20, 0, 20, 44, 58)], 2.6, 1.8, key="mouth")
    pk.pillow(q, (0, -104, 86), (56, 8, 7), lambda j: M["cream" if j % 2 else "cream2"], ch=0.34)                    # jaw rim

def ring(C, r, z, k=20, notch=False):
    pts = []
    for i in range(k):
        t = 2 * math.pi * (i + 0.5) / k; rr = r * (0.55 if notch and abs(((t - 1.5 * math.pi + math.pi) % (2 * math.pi)) - math.pi) < 0.18 else 1.0)
        pts.append(p3(C[0] + pk.sg(math.cos(t), 0.9) * rr, C[1] + pk.sg(math.sin(t), 0.9) * rr, z))
    return pts

def _pad():
    q, d = part("Pad", (0, 8, 150), "Body")
    C = (0, 8)
    pk.bp.loft(q, [ring(C, 66, 144, notch=True), ring(C, 80, 148, notch=True), ring(C, 80, 157, notch=True), ring(C, 70, 161, notch=True)],
               lambda j: M[("pad", "pad_l", "pad", "pad_d")[j % 4]])                                              # thick pad, notch at the front
    rnd = random.Random(4)                                                       # stepped blocks on the pad (layered look)
    for k in range(26):
        t = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(24, 66)
        if abs(((t - 1.5 * math.pi + math.pi) % (2 * math.pi)) - math.pi) < 0.35 and rr > 30: continue
        w = rnd.uniform(8, 13); pk.pillow(q, (C[0] + math.cos(t) * rr, C[1] + math.sin(t) * rr, 160 + rnd.uniform(0, 2)), (w, 2.5, w), M[("pad_l", "pad", "pad_d")[k % 3]], (0, 0, 1), (0, 1, 0), 0.2, 0.95)
    pk.limb(q, [(0, 8, 140, 22, 22), (0, 8, 150, 20, 20)], lambda j: M["pad_d"])
    for k in range(10):                                                          # veins
        t = 2 * math.pi * (k + 0.5) / 10 + math.pi / 2
        if abs(((t - 1.5 * math.pi + math.pi) % (2 * math.pi)) - math.pi) < 0.3: continue
        pk.line(d, [(C[0] + math.cos(t) * 10, C[1] + math.sin(t) * 10, 161.4), (C[0] + math.cos(t) * 68, C[1] + math.sin(t) * 68, 161.4)], 2.4, 1.0, (0, 0, 1), "pad_d")
    c = V((0, 8, 163)); rnd = random.Random(2)                                   # lotus
    for ring_, (cnt, tilt, L, w, off) in enumerate(((8, 1.1, 44, 24, 0), (6, 0.55, 42, 22, 0.4), (4, 0.2, 30, 16, 0.9))):
        for k in range(cnt):
            t = 2 * math.pi * k / cnt + off; out = V((math.cos(t), math.sin(t), 0)); dv = (out * tilt + V((0, 0, 1))).normalized()
            a = p3(*c) + out * 0.04; b = a + dv * (L / 100)
            pk.leaf(q, a, b, out.cross(V((0, 0, 1))).cross(dv) * -1, w, ("lotus", "lotus2") if (k + ring_) % 2 else ("lotus2", "lotus"), 4.0, 2.5, 0.5, 0.5)
    pk.pillow(q, (0, 8, 170), (9, 8, 9), lambda j: M["yolk" if j % 2 else "yolk2"], (0, 0, 1), (0, 1, 0), 0.4)

STEPS = [("body", _body), ("face", _face), ("pad", _pad)]
pk.main("Seerosenfrosch", "sumpf", 0, COL, FUR, STEPS, HERE, passform=True,
        shots=[((0, 8, 165), 0, 89.9, 190), ((0, -80, 12), 0, 12, 200)])     # A: Seerosenblatt von oben, B: Vorderfuesse
