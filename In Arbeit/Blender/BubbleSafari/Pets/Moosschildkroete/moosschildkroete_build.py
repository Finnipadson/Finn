"""Moosschildkroete - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python moosschildkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): grey-green turtle, faces -Y. domed shell y -90..136 z 40..168 +-112 with a flared rim, lime moss plates dripping down,
#   7 small sprouts on top; cream belly plate; head y -134..-60 z 40..122 with cream jaw, yellow eyes x +-26 z 100 + stern brows;
#   4 thick legs with moss patches and 3-4 cream claws each.
COL = dict(grey="#7C8670", grey_l="#98A288", grey_d="#5E6854", edge="#C8D2B8", lime="#A8D83A", lime_l="#C2EA5A", lime_d="#7DB02A",
           cream="#E8D8A8", cream2="#D6C290", claw="#F2E6C8", yel="#FFD21E", dark="#3E4636")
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
            for k in (-14, -4, 6, 16):
                pk.pillow(ld, (s * x + k, y - 36, 6), (4, 6, 5), M["claw"], (0, -1, -0.2), ch=0.4, taper=0.6)

def _shell():
    q, d = part("Shell", (0, 22, 100), "Body")
    rnd = random.Random(7); MOSS = {(i, j) for i in range(2, 8) for j in range(22) if rnd.random() < (0.35 + 0.08 * i)}
    def mat(i, j):
        if (i, j) in MOSS: return lime(i, j, i > 4)
        return grey(i, j, i > 4)
    pk.zbody(q, ST, mat, n=22, ex=0.82, seed=5, top="lime", bottom="grey_d")
    for a in range(0, 360, 16):                                                  # flared rim blocks
        p, n = pk.zsurf(ST, 52, a + rnd.uniform(-4, 4), 1, 0.82)
        pk.pillow(q, p, (12, 6, 7), lambda j: M["grey_l" if j % 2 else "grey"], (n[0], n[1], -0.15), (0, 0, 1), 0.3)
    for z, step in ((104, 52), (130, 60)):                             # raised moss clumps
        for a in range(0, 360, step):
            p, n = pk.zsurf(ST, z + rnd.uniform(-6, 6), a + rnd.uniform(-10, 10), 1, 0.82); r = rnd.uniform(9, 14)
            pk.pillow(q, p, (r, 6, r * 0.8), lambda j: lime(0, j, j in (4, 5)), (n[0], n[1], 0.9), (0, 0, 1) if z < 140 else (0, 1, 0), 0.36)
            if rnd.random() < 0.5:                                               # moss drip
                pk.pillow(q, pk.zsurf(ST, z - 14, a, 0.5, 0.82)[0], (5, 2.5, 8), M["lime_d"], (n[0], n[1], 0.2), (0, 0, 1), 0.36)
    for i, (z, a) in enumerate(((164, 90), (150, 30), (150, 150), (140, 260), (128, 330), (122, 210), (112, 100))):
        p, n = pk.zsurf(ST, z, a, -1, 0.82) if z < 160 else ((0, 30, 166), (0, 0, 1)); top = V(p) + V((n[0] * 0.3, n[1] * 0.3, 1)).normalized() * 16
        pk.limb(q, [tuple(p) + (2.5, 2.5), tuple(top) + (2.2, 2.2)], lambda j: M["lime_d"], up=(1, 0, 0))
        for k in (-1, 1):
            pk.pillow(q, tuple(top + V((k * 6, 0, 2))), (6, 4, 3), M["lime" if k > 0 else "lime_l"], (0, 0, 1), (0, 1, 0), 0.34)

HT = ((-140, 62, 102, 26), (-130, 50, 118, 38), (-110, 44, 128, 46), (-88, 46, 126, 44), (-66, 52, 116, 36))
def _head():
    q, d = part("Head", (0, -90, 80), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.25: return M["cream" if (i + j) % 3 else "cream2"]
        if sn > 0.7 and i in (2, 3): return lime(i, j)
        return grey(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.62, front="grey_l", back="grey")
    pk.line(d, [(-32, -131, 76), (-14, -137, 74), (0, -140, 74), (14, -137, 74), (32, -131, 76)], 2.4, 1.6, key="dark")       # mouth
    pk.pillow(q, (0, -134, 106), (24, 6, 7), lambda j: lime(1, j, True), (0, -0.6, 1), ch=0.34)                                 # moss on the snout
    for s in (1, -1):
        pk.pillow(q, (s * 8, -141, 94), (2.5, 1.5, 2), M["dark"], ch=0.45)
        y0 = min(pk.yfront(HT, s * 26 + dx, 110 + dz, 0.62) for dx in (-8, 8) for dz in (-6, 6))
        E = pk.eye(q, (s * 26, y0 - 0.6, 110), (s * 0.4, -1, 0.1), 9, 7.5, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 5.5), M["eye"], (s * 0.4, -1, 0.1), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 9, 12, -0.045), V((s * 0.4, -1, 0.3)), 0.07, 0.07, M["dark"])           # stern brow

STEPS = [("body", _body), ("shell", _shell), ("head", _head)]
pk.main("Moosschildkroete", "sumpf", 2, COL, FUR, STEPS, HERE)
