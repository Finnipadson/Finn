"""Polarfuchs - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python polarfuchs_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): fluffy white arctic fox with pale blue shading on 4 legs, faces -Y. legs z 0..56 with dark blue paws, body y -96..62 z 40..132
#   +-58 with fluff blocks and a ruff; head y -143..-34 z 92..196 (pointed snout, black nose z 104), blue eyes x +-26 z 146 + stern brows,
#   ears to z 212 with blue tips; ice crystals along the back (5) and on the bushy tail (y 60..146, z 50..150); tail has a pale blue tip.
COL = dict(white="#F4F8FC", white2="#E0EAF4", frost="#BCD6F0", frost_d="#8EB4E0", edge="#FFFFFF", paw="#2E4A8A", paw_l="#3E5EA6", ice="#6EB8F0",
           ice_l="#B8E2FF", ice_d="#3A88D0", eye="#0E1A2E", iris="#2EC4E8", nose="#141A2A", dark="#2E4A8A", inner="#3E5EA6")
FUR = ("white", "white2", "frost")
fur = lambda i, j, lit=False: M[("white", "white2", "white", "frost")[(i * 3 + j) % 4]] if not lit else M["white"]
GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]
BT = ((-96, 58, 116, 28), (-80, 44, 126, 44), (-50, 40, 132, 56), (-12, 42, 128, 56), (24, 44, 124, 54), (50, 48, 118, 46), (64, 58, 106, 30))

def _body():
    q, d = part("Body", (0, -14, 84))
    pk.ybody(q, BT, lambda i, j: fur(i, j, 4 < j < 13), n=18, ex=0.74, front="white", back="white")
    rnd = random.Random(3); pts = []
    for y in range(-90, 64, 12):
        for a in range(-30, 215, 26):
            aa = a + rnd.uniform(-10, 10) + (13 if (y // 12) % 2 else 0); p, n = pk.ysurf(BT, y + rnd.uniform(-3, 3), aa, -1.5, 0.74)
            pts.append((p, (n[0], -0.35, n[2])))
    pk.puffs(q, pts, (7, 10), ("white", "white2", "frost", "white"), 4, 0.5)
    for k in range(9):                                                            # chest ruff
        x = -28 + k * 7
        pk.pillow(q, (x, -100 - (k % 2) * 3, 92 + (k % 3) * 10), (9, 5, 11), M["white" if k % 2 else "white2"], (x * 0.01, -1, -0.3), ch=0.4, taper=0.6)
    for s in (1, -1):
        for y, x, back in ((-64, 30, False), (42, 34, True)):
            L, ld = part(f"Leg{'B' if back else 'F'}{'L' if s > 0 else 'R'}", (s * x, y, 64), "Body")
            if back: pk.pillow(L, (s * 38, 40, 74), (17, 28, 28), lambda j: M["white2" if j % 2 else "frost"], (0, 1, 0))
            pk.limb(L, [(s * x, y, 66, 13, 14), (s * x, y - 2, 30, 12, 13)], lambda j: M["white" if j % 3 else "frost"])
            pk.limb(L, [(s * x, y - 2, 32, 12.5, 13.5), (s * x, y - 3, 12, 12, 13)], lambda j: M["frost_d" if j % 2 else "frost"])
            pk.pillow(L, (s * x, y - 8, 7), (14, 16, 7), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * x, y - 24.6, 1, 10, (-5, 0, 5))
    for k, (y, h, r) in enumerate(((-56, 0.5, 0.14), (-30, 0.58, 0.15), (-4, 0.5, 0.14), (20, 0.42, 0.12), (42, 0.34, 0.11))):   # back crystals
        z = pk.lerp(BT, y)[1]
        for dx, f in ((0, 1.0), (-14, 0.6), (14, 0.6)):
            pk.bp.gem(q, p3(dx, y, z - 6), V((dx * 0.03, 0.25, 1)).normalized(), r * f, h * f, GEM(), sides=4, turn=0.5, waist=0.35)

def _tail():
    q, d = part("Tail", (0, 64, 90), "Body")
    T = ((56, 64, 100, 22), (72, 54, 126, 38), (92, 50, 144, 48), (114, 56, 152, 50), (132, 70, 148, 40), (146, 90, 132, 20))     # (y, zb, zt, hw) lying back
    pk.ybody(q, T, lambda i, j: M["frost" if i >= 4 and j in range(2, 7) else ("white", "white2")[(i + j) % 2]], n=18, ex=0.66, front="white", back="frost")
    rnd = random.Random(5); pts = []
    for y in range(64, 144, 11):
        for a in range(-20, 210, 30):
            p, n = pk.ysurf(T, y, a + rnd.uniform(-10, 10), -1.5, 0.66); pts.append((p, (n[0], 0.3, n[2])))
    pk.puffs(q, pts, (7, 10), ("white", "white2", "frost", "frost_d"), 6, 0.5)
    for y, a, h, r in ((84, 90, 0.4, 0.12), (104, 70, 0.34, 0.11), (104, 110, 0.34, 0.11), (124, 90, 0.32, 0.1), (96, 30, 0.26, 0.09), (96, 150, 0.26, 0.09)):
        p, n = pk.ysurf(T, y, a, -2, 0.66); pk.bp.gem(q, p3(*p), V((n[0], 0.3, n[2])).normalized(), r, h, GEM(), sides=4, turn=0.5, waist=0.35)

EYE_X, EYE_Z = 24, 150
HT = ((-146, 98, 116, 8), (-136, 92, 128, 16), (-118, 90, 146, 30), (-96, 92, 166, 44), (-74, 96, 182, 50), (-52, 102, 188, 48), (-36, 110, 182, 36))
def _head():
    q, d = part("Head", (0, -70, 140), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i >= 3 and sn > 0.5 and abs(c) < 0.4: return M["frost"]                 # pale blue stripe over the forehead
        return M["white" if (i + j) % 3 else "white2"]
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="white", back="white")
    pk.pillow(q, (0, -147, 110), (5, 3, 4), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -146, 103), (s * 6, -141, 100), (s * 14, -132, 99), (s * 24, -118, 103)], 1.6, 1.2)
        pk.pillow(q, (s * 52, -74, 118), (10, 8, 10), lambda j: M["white" if j % 2 else "frost"], (s * 0.7, -0.6, -0.2), ch=0.38)   # cheek fluff
        y0 = min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 10, 8, ("rim", "iris", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 7, 7, -0.05), E(s * 9, 12, -0.05), V((s * 0.35, -1, 0.3)), 0.06, 0.06, M["paw"])            # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 34, -56, 184), "Head")
        A, B = p3(s * 32, -58, 178), p3(s * 50, -52, 214); n = V((s * 0.35, -1, 0.1)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.2, 0.07
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(e, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.0, 1.0), (0.3, 0.9), (0.6, 0.62))], lambda j: M["white" if j in (3, 4) else "white2"])
        pk.bp.loft(e, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.6, 0.62), (0.82, 0.36), (1.0, 0.06))], lambda j: M["frost_d" if j % 2 else "paw_l"])
        pk.bp.loft(e, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.1, 0.66), (0.35, 0.58), (0.62, 0.34), (0.75, 0.16))], lambda j: M["inner" if j in (3, 4) else "paw"])
    pk.bp.gem(q, p3(0, -64, 192), V((0, 0.2, 1)).normalized(), 0.08, 0.26, GEM(), sides=4, turn=0.5, waist=0.35)                  # small crystal on the head

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Polarfuchs", "schnee", 2, COL, FUR, STEPS, HERE)
