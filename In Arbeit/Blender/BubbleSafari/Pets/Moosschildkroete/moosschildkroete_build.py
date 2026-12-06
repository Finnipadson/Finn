"""Moosschildkroete - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python moosschildkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): grey-green turtle, faces -Y. domed shell y -90..136 z 40..168 +-112 with a flared rim, lime moss plates dripping down,
#   7 small sprouts on top; cream belly plate; head y -134..-60 z 40..122 with cream jaw, yellow eyes x +-26 z 100 + stern brows;
#   4 thick legs with moss patches and 3-4 cream claws each.
COL = dict(grey="#8C8670", grey_l="#A49E84", grey_d="#6C6858", edge="#D8D2B8", lime="#98C020", lime_l="#B4D82C", lime_d="#78A01A",
           cream="#F0D89C", cream2="#E0C688", claw="#F2E6C8", yel="#FFD21E", dark="#3E4636")
FUR = ("grey", "grey_l", "grey_d", "cream", "cream2", "lime", "lime_l", "lime_d")
grey = pk.mix("grey", "grey_l", "grey_d"); lime = pk.mix("lime", "lime_l", "lime_d")
ST = ((42, -84, 128, 104), (54, -92, 138, 114), (70, -88, 134, 110), (92, -80, 124, 100), (114, -64, 110, 86), (134, -42, 90, 66), (152, -16, 68, 42), (164, 10, 50, 20))

def _body():
    q, d = part("Body", (0, 20, 50))
    pk.ybody(q, ((-80, 26, 60, 50), (-50, 20, 64, 80), (40, 20, 64, 84), (110, 26, 60, 60), (126, 34, 56, 24)), lambda i, j: M["cream" if (i + j) % 3 else "cream2"], n=18, front="cream", back="cream")
    for s in (1, -1):
        for y, x in ((-58, 84), (92, 88)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, 40), "Body")
            pk.limb(L, [(s * (x - 14), y, 56, 24, 26), (s * x, y - 4, 34, 26, 28), (s * x, y - 8, 12, 24, 26)], lambda j: grey(1, j, j in (2, 3, 4)))
            pk.pillow(L, (s * x, y - 10, 7), (25, 26, 7.5), lambda j: M["grey_l" if j in (4, 5) else "grey_d"], ch=0.3)
            pk.pillow(L, (s * (x + 6), y - 8, 44), (12, 12, 10), lambda j: lime(0, j), (s, -0.4, 0.4), ch=0.34)        # moss patch
            for k in (-13, 0, 13):                                               # 3 big cream claws
                pk.bp.chunk(L, p3(s * x + k, y - 30, 9), p3(s * x + k * 1.15, y - 47, 5), V((0, 0, 1)), 0.11, 0.12, 0.075, 0.07, M["cream" if k else "claw"], 0.3)

def _shell():
    """Rocky shell: separate grey stone slabs, each with a lime moss cushion on its upper part; sprouts on top (details-sumpf row 3)."""
    q, d = part("Shell", (0, 22, 100), "Body")
    pk.zbody(q, ST, lambda i, j: M["grey_d"], n=22, ex=0.82, seed=5, top="grey_d", bottom="grey_d")
    rnd = random.Random(7)
    for a in range(0, 360, 16):                                                  # flared rim blocks
        p, n = pk.zsurf(ST, 50, a + rnd.uniform(-4, 4), 2, 0.82)
        pk.pillow(q, p, (13, 7, 8), lambda j: M["grey_l" if j % 2 else "grey"], (n[0], n[1], -0.15), (0, 0, 1), 0.3)
    P = pk.plates(q, ST, ((72, 14, 0, 22, 15), (98, 12, 15, 22, 15), (122, 10, 0, 20, 14), (142, 7, 25, 18, 13)),
                  lambda r, k: M[("grey", "grey_l", "grey_d")[(r + k) % 3]], e=0, ex=0.82, th=8, seed=3, top=20)
    for i, (p, n, up, r) in enumerate(P):                                        # moss on top of each slab
        if rnd.random() < 0.95:
            c = V(p) + V(up) * (r * 0.25) + V(n) * 5
            pk.pillow(q, tuple(c), (r * 1.15, 5, r * 0.8), lambda j: lime(i, j, j in (4, 5)), n, up, 0.3, 0.9)
            pk.moss(q, [(tuple(c + V(n) * 3 + V(up) * rnd.uniform(-4, 4) + V(n).cross(V(up)) * rnd.uniform(-r * 0.6, r * 0.6)), n) for _ in range(2)], i, (4, 6), ("lime", "lime_l", "lime_d"), 0.3)
    for i, (z, a) in enumerate(((164, 90), (150, 30), (150, 150), (140, 260), (128, 330), (122, 210), (112, 100), (136, 70), (118, 280), (146, 200), (104, 10), (104, 170))):
        p, n = pk.zsurf(ST, z, a, 9, 0.82) if z < 160 else ((0, 30, 176), (0, 0, 1)); top = V(p) + V((n[0] * 0.3, n[1] * 0.3, 1)).normalized() * 16
        pk.limb(q, [tuple(p) + (2.5, 2.5), tuple(top) + (2.2, 2.2)], lambda j: M["lime_d"], up=(1, 0, 0))           # sprout with 2 leaves
        for k in (-1, 1):
            pk.pillow(q, tuple(top + V((k * 6, 0, 2))), (6, 4, 3), M["lime" if k > 0 else "lime_l"], (0, 0, 1), (0, 1, 0), 0.34)

HT = ((-146, 56, 108, 34), (-136, 46, 124, 46), (-116, 40, 134, 52), (-92, 42, 132, 50), (-66, 50, 120, 40))
def _head():
    q, d = part("Head", (0, -90, 80), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.25: return M["cream" if (i + j) % 3 else "cream2"]
        if sn > 0.7 and i in (2, 3): return lime(i, j)
        return grey(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.62, front="grey_l", back="grey")
    pk.line(d, [(-34, -148, 82), (-14, -151, 80), (0, -152, 80), (14, -151, 80), (34, -148, 82)], 2.4, 1.6, key="dark")       # mouth
    pk.pillow(q, (0, -140, 88), (36, 10, 16), lambda j: M["cream" if j % 3 else "cream2"], ch=0.3)                        # cream muzzle + jaw
    pk.pillow(q, (0, -112, 126), (30, 18, 7), lambda j: lime(1, j, True), (0, 0, 1), (0, 1, 0), ch=0.3)                        # moss cap on the head
    pk.moss(q, [((x, y, 132), (0, 0, 1)) for x, y in ((-16, -118), (0, -124), (16, -118), (-8, -102), (10, -100))], 5, (5, 7), ("lime", "lime_l", "lime_d"))
    for s in (1, -1):
        pk.pillow(q, (s * 8, -151, 96), (2.5, 1.5, 2), M["dark"], ch=0.45)
        y0 = min(pk.yfront(HT, s * 26 + dx, 110 + dz, 0.62) for dx in (-8, 8) for dz in (-6, 6))
        E = pk.eye(q, (s * 26, y0 - 0.6, 110), (s * 0.4, -1, 0.1), 11, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 5.5), M["eye"], (s * 0.4, -1, 0.1), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 10, 8, -0.02), E(s * 10, 16, -0.02), V((s * 0.4, -1, 0.3)), 0.09, 0.08, M["dark"])           # stern brow, low at the nose

STEPS = [("body", _body), ("shell", _shell), ("head", _head)]
pk.main("Moosschildkroete", "sumpf", 2, COL, FUR, STEPS, HERE, light=1.15, glow={"yel": 0.8})
