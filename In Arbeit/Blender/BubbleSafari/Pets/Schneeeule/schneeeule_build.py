"""Schneeeule - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python schneeeule_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): upright snowy owl, faces -Y. body z 20..204 (+-80 at z 80, head +-60), white with grey speckles, ice-blue lower chest;
#   yellow eyes x +-26 z 160 with dark stern brows, dark hooked beak y -112 z 128..150; ear tufts to z 216 at x +-(40..66), ice tips;
#   big folded wings on both sides from the shoulders down-back to the tips (y 100, z 24) with ice-blue tips; dark talons.
COL = dict(white="#F4F6FA", white2="#E2E6EE", edge="#FFFFFF", grey="#7A84A8", grey_l="#98A2C4", grey_d="#5C6688", ice="#6EB8F0", ice_l="#B8E2FF",
           ice_d="#3A88D0", beak="#3A3E50", talon="#4A4E5E", talon_l="#6A6E7E", yel="#FFC81E", dark="#2E3248")
FUR = ("white", "white2")
BT = ((22, -46, 40, 42), (42, -70, 56, 64), (68, -84, 60, 76), (94, -88, 56, 78), (118, -84, 48, 68), (140, -82, 36, 58), (160, -88, 30, 60),
      (180, -86, 26, 60), (196, -72, 16, 50), (206, -50, 0, 28))
rnd0 = random.Random(9); SPECK = {(rnd0.randrange(10), rnd0.randrange(22)) for _ in range(60)}

def _body():
    q, d = part("Body", (0, -10, 100))
    def mat(i, j):
        a = pk.ang(j, 22); z = BT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if 50 < z < 100 and sn < -0.5 and abs(c) < 0.42 - (z - 50) * 0.004: return M["ice_l" if (i + j) % 2 else "ice"]
        if (i, j) in SPECK and not (z > 130 and sn < -0.4): return M["grey_l" if (i + j) % 2 else "grey"]
        return M["white" if (i + j) % 3 else "white2"]
    pk.zbody(q, BT, mat, n=22, ex=0.74, seed=3, top="white", bottom="white2")
    rnd = random.Random(2); pts = []                                              # feather tips all over
    for z in range(36, 196, 14):
        for a in range(0, 360, 24):
            aa = a + rnd.uniform(-9, 9) + (12 if (z // 14) % 2 else 0); sn = math.sin(math.radians(aa))
            if sn < -0.3 and (z > 126 or 44 < z < 104): continue                     # keep face + ice chest clear
            p, n = pk.zsurf(BT, z, aa, -1.5, 0.74); pts.append((p, (n[0], n[1], -0.35)))
    pk.puffs(q, pts, (6, 9), ("white", "white2", "white", "grey_l"), 6, 0.45)
    for s in (1, -1):
        L, ld = part(f"Foot{'L' if s > 0 else 'R'}", (s * 26, -30, 14), "Body")
        pk.pillow(L, (s * 26, -32, 10), (15, 14, 9), lambda j: M["talon_l" if j in (4, 5) else "talon"], ch=0.32)
        for dx in (-9, 0, 9):
            pk.bp.chunk(ld, p3(s * 26 + dx, -40, 8), p3(s * 26 + dx, -58, 2), V((0, 0, 1)), 0.06, 0.05, 0.035, 0.02, M["talon"], 0.3)
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 66, 0, 130), "Body")
        pk.pillow(W, (s * 64, 18, 92), (52, 16, 50), lambda j: M["white2" if j % 2 else "grey_l"], (s, 0, 0), (0, 0, 1), 0.34)   # wing mass
        F = (((s * 70, -30, 146), (s * 80, 16, 66), 46, ("white", "grey_l")), ((s * 74, -8, 140), (s * 82, 50, 52), 42, ("grey_l", "white")),
             ((s * 76, 14, 132), (s * 82, 78, 40), 38, ("white2", "grey")), ((s * 76, 34, 122), (s * 78, 100, 28), 32, ("grey", "white2")),
             ((s * 82, 30, 80), (s * 84, 92, 30), 22, ("ice", "ice_l")), ((s * 84, 4, 84), (s * 86, 54, 30), 20, ("ice_l", "ice")))
        for k, (a, b, w, mats) in enumerate(F):
            pk.lf(W, a, b, (s, 0, 0.1), w, k, mats=mats, th=8, fold=3, wide=0.45, neck=0.75)
    for k, x in enumerate((-14, 0, 14)):                                           # tail
        pk.lf(q, (x, 30, 46), (x * 1.4, 70, 18), (0, 0.4, 1), 22, k, mats=("ice", "ice_l") if k % 2 else ("grey_l", "white"), th=6, fold=2, wide=0.5, neck=0.7)

def _head():
    q, d = part("Head", (0, -50, 170), "Body")
    pk.pillow(q, (0, -90, 148), (8, 7, 10), M["beak"], (0, -1, 0.1), ch=0.4, taper=0.7)                                    # beak
    pk.bp.chunk(q, p3(0, -94, 142), p3(0, -102, 128), V((0, -0.3, 1)), 0.1, 0.08, 0.04, 0.03, M["beak"], 0.3)             # hooked tip
    for s in (1, -1):
        y0 = min(pk.zfront(BT, s * 26 + dx, 160 + dz, 0.74) for dx in (-10, 10) for dz in (-8, 8))
        E = pk.eye(q, (s * 26, y0 - 0.6, 160), (s * 0.35, -1, 0.05), 11, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4.5, 0.8, 6.5), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 10, 8, -0.04), E(s * 13, 15, -0.04), V((s * 0.35, -1, 0.3)), 0.1, 0.09, M["dark"])               # stern brow
        for k, (a, b, w, mats) in enumerate((((s * 34, -46, 190), (s * 62, -36, 218), 20, ("grey_l", "white")), ((s * 42, -38, 186), (s * 70, -24, 206), 16, ("ice", "ice_l")),
                                              ((s * 26, -44, 194), (s * 46, -40, 216), 14, ("white", "grey_l")))):
            pk.lf(q, a, b, (s * 0.3, -1, 0.2), w, k, mats=mats, th=6, fold=2, wide=0.45, neck=0.6)          # ear tufts

STEPS = [("body", _body), ("head", _head)]
pk.main("Schneeeule", "schnee", 1, COL, FUR, STEPS, HERE)
